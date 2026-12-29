# Linux: Processes & Services -- Notes and a /proc Snapshot Tool

Day 3 of my daily practice (2026-12-27). Topic: how to see what is running
on a Linux machine, stop things safely, and check services and their logs.
Notes are in my own words; the small Python tool at the end reads the same
`/proc` files that `uptime` and `free` use.

## 1. Seeing what is running

```bash
ps aux                 # every process: user, PID, %CPU, %MEM, command
ps aux --sort=-%cpu | head   # top CPU users first
pgrep -a sshd          # PIDs (and command lines) matching a name
pidof nginx            # just the PID(s) of a program
top                    # live view; press q to quit, M to sort by memory
```

Things worth understanding in `ps aux` output:

- **PID** -- the process ID. This is what you pass to `kill`.
- **STAT** -- state: `R` running, `S` sleeping (waiting for something),
  `D` uninterruptible sleep (usually disk I/O -- killing won't help),
  `Z` zombie (finished, but its parent hasn't collected its exit status).
- **%CPU / %MEM** -- a snapshot average, not an instant reading.

## 2. Stopping a process safely

`kill` sends a *signal*, it doesn't directly "kill":

```bash
kill 1234              # SIGTERM (15): "please shut down cleanly"
kill -TERM 1234        # same thing, written out
kill -KILL 1234        # SIGKILL (9): kernel ends it immediately, no cleanup
pkill -f "python3 app.py"   # SIGTERM everything matching the full command
```

Rule I want to remember: **try SIGTERM first, wait, and only use SIGKILL
if the process ignores it.** SIGKILL gives the program no chance to save
files or close connections, so it can leave corrupted state behind.
Also check *whose* process it is before killing anything on a shared
machine -- and never kill PID 1.

Other useful signals: `SIGINT` (2, what Ctrl+C sends), `SIGHUP` (1,
often used to make a daemon reload its config), `SIGSTOP`/`SIGCONT`
(pause and resume a process).

## 3. Foreground, background, jobs

```bash
sleep 100 &            # run in the background, shell prints the job + PID
jobs                   # list this shell's background jobs
fg %1                  # bring job 1 back to the foreground
bg %1                  # resume a stopped job in the background
nohup ./script.sh > out.log 2>&1 &   # keep running after I log out
```

Ctrl+Z stops (pauses) the foreground job instead of ending it -- `fg`
resumes it. This is different from Ctrl+C, which interrupts it.

## 4. Services with systemd

Most modern distros run services (SSH, web servers, databases) under
systemd, managed with `systemctl`:

```bash
systemctl status ssh          # is it running? recent log lines too
systemctl start ssh           # start now (needs sudo for system services)
systemctl stop ssh            # stop now
systemctl restart ssh         # stop + start
systemctl reload ssh          # re-read config without dropping connections
systemctl enable ssh          # start automatically at boot
systemctl disable ssh         # don't start at boot
systemctl is-enabled ssh      # check the boot setting
systemctl --failed            # list units that failed -- great first check
```

Key distinction: **start/stop affects right now; enable/disable affects
boot time.** A service can be enabled but not running (it failed), or
running but not enabled (it won't come back after a reboot).

## 5. Logs with journalctl

systemd collects service logs in the journal:

```bash
journalctl -u ssh                  # all logs for the ssh service
journalctl -u ssh -f               # follow live (like tail -f)
journalctl -u ssh --since "1 hour ago"
journalctl -p err -b               # errors only, since this boot
journalctl --disk-usage            # how much space logs are taking
```

When a service fails to start, my order is: `systemctl status <name>`
first (it shows the last few log lines), then `journalctl -u <name>`
for the full story. The actual error is almost always in there.

## 6. Which process is using a port?

```bash
ss -tulpn              # listening TCP/UDP sockets with process names
ss -tlnp | grep :22    # who is listening on port 22?
lsof -i :8080          # alternative: what has port 8080 open
```

(`ss` replaces the older `netstat`.) Very handy when a server says
"address already in use" -- this tells me what already owns the port.

## 7. Load average, briefly

`uptime` shows three numbers: average load over 1, 5 and 15 minutes.
Load roughly counts processes that are running or waiting for CPU/disk.
Compare against the number of CPU cores (`nproc`): load 4.0 on a 4-core
machine means fully busy; load 4.0 on a 1-core machine means a queue.
If the 1-minute number is much higher than the 15-minute one, load is
rising; the reverse means it is calming down.

## 8. My troubleshooting checklist

When something on a Linux box feels broken or slow:

1. `uptime` -- load rising or falling? How long since boot?
2. `free -h` -- memory: look at **available**, not free (cache is fine).
3. `df -h` -- is a disk full? (A full disk breaks logging and services.)
4. `ps aux --sort=-%cpu | head` and `--sort=-%mem` -- who is hogging?
5. `systemctl --failed` -- did a service die?
6. `journalctl -p err -b` -- what errors since boot?

## 9. The tool: system_snapshot.py

`uptime` and `free` read `/proc/loadavg`, `/proc/meminfo` and
`/proc/uptime`. I wrote a small Python script that reads the same files
directly, to understand what those commands are showing:

```bash
python3 system_snapshot.py
python3 -m unittest -v     # 7 tests, parsers tested with sample text
```

What I learned writing it:

- `/proc` files are generated by the kernel on read; they aren't real
  files on disk, which is why their size often shows as 0.
- `MemAvailable` is the honest "how much can I still allocate" figure;
  `MemFree` ignores reclaimable cache and looks scary for no reason.
- Keeping parsers as pure text-in/value-out functions makes them easy
  to unit-test without a real `/proc`.
