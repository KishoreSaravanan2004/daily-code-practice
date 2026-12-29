"""Tests for ssh_failed_login_analyser. Run: python3 -m unittest -v"""

import unittest

from ssh_failed_login_analyser import analyse_lines, format_text

# Documentation-range IPs (RFC 5737) and invented usernames only -- this is
# synthetic practice data, not anyone's real log.
SAMPLE_LINES = [
    "Dec 26 10:15:01 myhost sshd[1234]: Failed password for invalid user "
    "admin from 203.0.113.10 port 51234 ssh2",
    "Dec 26 10:15:04 myhost sshd[1234]: Failed password for invalid user "
    "admin from 203.0.113.10 port 51240 ssh2",
    "Dec 26 10:15:09 myhost sshd[1235]: Failed password for kishore from "
    "198.51.100.7 port 41022 ssh2",
    "Dec 26 10:16:00 myhost sshd[1236]: Accepted publickey for kishore "
    "from 198.51.100.7 port 41030 ssh2",
    "Dec 26 10:17:00 myhost CRON[999]: unrelated line that must be ignored",
    "Dec 26 10:18:00 myhost sshd[1237]: Failed password for invalid user "
    "root from 203.0.113.10 port 51255 ssh2",
]


class AnalyseLinesTest(unittest.TestCase):
    def test_counts_failures_by_ip_and_user(self):
        report = analyse_lines(SAMPLE_LINES)
        self.assertEqual(report.total_failed, 4)
        self.assertEqual(report.failed_by_ip["203.0.113.10"], 3)
        self.assertEqual(report.failed_by_ip["198.51.100.7"], 1)
        self.assertEqual(report.failed_by_user["admin"], 2)
        self.assertEqual(report.failed_by_user["root"], 1)

    def test_counts_accepted_and_ignores_unrelated_lines(self):
        report = analyse_lines(SAMPLE_LINES)
        self.assertEqual(report.total_accepted, 1)
        self.assertEqual(report.accepted_by_ip["198.51.100.7"], 1)

    def test_flagged_ips_respects_threshold_and_order(self):
        report = analyse_lines(SAMPLE_LINES)
        self.assertEqual(report.flagged_ips(3), [("203.0.113.10", 3)])
        self.assertEqual(report.flagged_ips(4), [])
        self.assertEqual(
            report.flagged_ips(1),
            [("203.0.113.10", 3), ("198.51.100.7", 1)],
        )

    def test_empty_input_gives_empty_report(self):
        report = analyse_lines([])
        self.assertEqual(report.total_failed, 0)
        self.assertEqual(report.total_accepted, 0)
        self.assertEqual(report.flagged_ips(1), [])

    def test_format_text_mentions_flagged_ip(self):
        text = format_text(analyse_lines(SAMPLE_LINES), threshold=3)
        self.assertIn("Failed password attempts: 4", text)
        self.assertIn("203.0.113.10", text)
        self.assertIn("possible brute force", text)


if __name__ == "__main__":
    unittest.main()
