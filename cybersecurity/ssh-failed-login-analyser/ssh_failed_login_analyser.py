"""Summarise failed SSH password logins from an auth log.

Today's cybersecurity practice: instead of scrolling through
``/var/log/auth.log`` by eye, parse the sshd lines, count failed password
attempts per source IP and per attempted username, and flag any IP that
crosses a threshold -- the first simple signal of a brute-force attempt.

Only lines in the classic sshd format are recognised, for example::

    Dec 26 10:15:01 myhost sshd[1234]: Failed password for invalid user
    admin from 203.0.113.10 port 51234 ssh2
    Dec 26 10:15:09 myhost sshd[1234]: Failed password for kishore from
    198.51.100.7 port 41022 ssh2

Lines that do not match are ignored, so the tool is safe to run on a mixed
log file. It never modifies the log; it only reads and reports.

Usage:
    python3 ssh_failed_login_analyser.py auth.log
    python3 ssh_failed_login_analyser.py auth.log --threshold 3 --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field

# "Failed password for [invalid user] <name> from <ip> port <n>"
FAILED_PASSWORD_RE = re.compile(
    r"Failed password for (?:invalid user )?(?P<user>\S+) "
    r"from (?P<ip>\S+) port \d+"
)
# "Accepted password/publickey for <name> from <ip> port <n>"
ACCEPTED_RE = re.compile(
    r"Accepted (?:password|publickey) for (?P<user>\S+) "
    r"from (?P<ip>\S+) port \d+"
)


@dataclass
class LoginReport:
    """Counts collected from one pass over a log."""

    failed_by_ip: Counter = field(default_factory=Counter)
    failed_by_user: Counter = field(default_factory=Counter)
    accepted_by_ip: Counter = field(default_factory=Counter)

    @property
    def total_failed(self) -> int:
        return sum(self.failed_by_ip.values())

    @property
    def total_accepted(self) -> int:
        return sum(self.accepted_by_ip.values())

    def flagged_ips(self, threshold: int) -> list[tuple[str, int]]:
        """IPs with at least ``threshold`` failures, worst first."""
        return [
            (ip, count)
            for ip, count in self.failed_by_ip.most_common()
            if count >= threshold
        ]


def analyse_lines(lines) -> LoginReport:
    """Parse an iterable of log lines into a :class:`LoginReport`.

    Runs in O(n) time for n lines and O(u + i) extra space for u distinct
    usernames and i distinct IPs.
    """
    report = LoginReport()
    for line in lines:
        failed = FAILED_PASSWORD_RE.search(line)
        if failed:
            report.failed_by_ip[failed["ip"]] += 1
            report.failed_by_user[failed["user"]] += 1
            continue
        accepted = ACCEPTED_RE.search(line)
        if accepted:
            report.accepted_by_ip[accepted["ip"]] += 1
    return report


def format_text(report: LoginReport, threshold: int) -> str:
    lines = [
        f"Failed password attempts: {report.total_failed}",
        f"Accepted logins:          {report.total_accepted}",
        "",
        "Failures by source IP:",
    ]
    if report.failed_by_ip:
        lines += [
            f"  {ip:<18} {count}"
            for ip, count in report.failed_by_ip.most_common()
        ]
    else:
        lines.append("  (none)")

    lines += ["", "Failures by attempted username:"]
    if report.failed_by_user:
        lines += [
            f"  {user:<18} {count}"
            for user, count in report.failed_by_user.most_common()
        ]
    else:
        lines.append("  (none)")

    lines += ["", f"IPs with >= {threshold} failures (possible brute force):"]
    flagged = report.flagged_ips(threshold)
    if flagged:
        lines += [f"  {ip:<18} {count} failures" for ip, count in flagged]
    else:
        lines.append("  (none)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Summarise failed SSH password logins in an auth log."
    )
    parser.add_argument("logfile", help="path to the auth log to read")
    parser.add_argument(
        "--threshold",
        type=int,
        default=5,
        help="flag IPs with at least this many failures (default: 5)",
    )
    parser.add_argument(
        "--json", action="store_true", help="print the report as JSON"
    )
    args = parser.parse_args(argv)

    if args.threshold < 1:
        parser.error("--threshold must be at least 1")

    try:
        with open(args.logfile, encoding="utf-8", errors="replace") as handle:
            report = analyse_lines(handle)
    except OSError as exc:
        print(f"error: cannot read {args.logfile}: {exc.strerror}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "total_failed": report.total_failed,
                    "total_accepted": report.total_accepted,
                    "failed_by_ip": dict(report.failed_by_ip.most_common()),
                    "failed_by_user": dict(report.failed_by_user.most_common()),
                    "accepted_by_ip": dict(report.accepted_by_ip.most_common()),
                    "flagged_ips": [
                        {"ip": ip, "failures": count}
                        for ip, count in report.flagged_ips(args.threshold)
                    ],
                },
                indent=2,
            )
        )
    else:
        print(format_text(report, args.threshold))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
