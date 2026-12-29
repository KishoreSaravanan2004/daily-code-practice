# SSH failed-login analyser (2026-12-26)

Cybersecurity practice for today: read an SSH auth log and spot possible
brute-force attempts without scrolling through it by eye.

## What I built

`ssh_failed_login_analyser.py` reads a log file line by line and picks out
the sshd lines that matter:

- `Failed password for [invalid user] <name> from <ip> port <n>` -- counted
  per source IP and per attempted username.
- `Accepted password/publickey for <name> from <ip> port <n>` -- counted per
  source IP, so I can compare failures against real successful logins.

Any IP whose failed attempts reach a threshold (default 5) is flagged as a
possible brute-force source. Unrelated lines are ignored, and the tool only
reads the log -- it never changes anything on the system.

## Why this matters

On any Linux server with SSH open, `/var/log/auth.log` (or
`/var/log/secure` on RHEL-family systems) fills up with automated password
guessing. The pattern to recognise is: many failures, from one IP, trying
common usernames like `admin`, `root`, `ubuntu`. Tools like fail2ban
automate the response (banning the IP), but first I want to understand the
raw signal myself -- that is what this script practices.

Things this exercise taught me:

- `invalid user` in the log means the username does not even exist on the
  system, which is a strong sign of automated guessing.
- Counting per IP and per username separately shows two different things:
  one noisy attacker versus which accounts are being targeted.
- A threshold turns raw counts into a decision: below it is probably a
  typo, above it deserves a look.

## Approach and complexity

One pass over the file, two regular expressions, and `collections.Counter`
for the tallies. For `n` log lines, `u` distinct usernames and `i` distinct
IPs: **O(n)** time and **O(u + i)** extra space.

## How to run

```bash
python3 ssh_failed_login_analyser.py sample_auth.log
python3 ssh_failed_login_analyser.py sample_auth.log --threshold 3
python3 ssh_failed_login_analyser.py sample_auth.log --json
python3 -m unittest -v   # run the tests
```

`sample_auth.log` is synthetic practice data using documentation-range IPs
(203.0.113.x, 198.51.100.x) -- not a real server's log.

## Next steps I could try

- Also parse `Invalid user <name> from <ip>` lines (sshd logs these before
  the password failure on some configurations).
- Group failures by hour to see whether attempts come in bursts.
- Compare with what fail2ban would ban at the same threshold.
