# Daily Code Practice

My daily learning practice as an MCA final-year student. Each day I work on
one genuine topic and commit the result here:

- **DSA / coding practice** -- a problem solved with an explanation of the
  approach, time/space complexity, and tests I actually run.
- **Linux & cybersecurity notes** -- commands and concepts in my own words,
  with examples.
- **Project improvements** -- small, useful fixes or features in my other
  repositories.

No empty commits: everything here is work I can explain and learn from.

## Log

| Date | Topic | What I did |
|------|-------|------------|
| 2026-12-25 | DSA: sliding window | Longest substring without repeating characters -- O(n) window with a last-seen map, cross-checked against an O(n^2) brute force on 500 random inputs. |
| 2026-12-26 | Cybersecurity: SSH log analysis | Python analyser that counts failed SSH password logins per IP and username in an auth log and flags IPs over a threshold as possible brute-force sources, with unit tests and a synthetic sample log. |
| 2026-12-27 | Linux: processes & services | Notes on ps/top, signals (SIGTERM before SIGKILL), jobs, systemctl, journalctl and checking listening ports, plus a Python tool that reads /proc/loadavg, /proc/meminfo and /proc/uptime directly, with unit tests. |
| 2026-12-28 | DSA: binary search | First/last position of a target and search in a rotated sorted array, both O(log n), cross-checked against brute force on 500 random inputs each. |
