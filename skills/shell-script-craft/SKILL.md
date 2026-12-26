---
name: shell-script-craft
description: >
  Writes, reviews and hardens bash scripts for Linux system administration:
  backups, resource monitoring, user and service management, log analysis,
  network checks and scheduled jobs. It ships tested script templates, and its
  scan mode checks a script with shellcheck and against the failure modes that
  break scripts in production.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: devops
argument-hint: "[new <task> | scan <script> | fix <script>]"
---

# Shell script craft

Builds and audits bash scripts for Linux hosts. The templates assume bash (not POSIX `sh`), the GNU userland, `/proc` and systemd. They do not run on macOS or the BSDs.

Modes:

- `new <task>` copies the closest template, adapts it and checks it.
- `scan <script>` reads a script and reports problems. It changes nothing. It is the default when the argument is a path.
- `fix <script>` applies the findings of `scan` to that script.

## Rules for every script

These rules apply to templates and to scripts you write from scratch.

- Start with `set -euo pipefail`. A failed command then stops the script instead of letting it print a success line.
- Print a success message only after the command it reports has succeeded.
- Never put a password or token on a command line. `ps` shows command lines to every user. Use an option file with mode 600, a file read by the tool, or a secret manager.
- Write output files atomically: create a temp file in the same directory with `mktemp`, remove it in a `trap ... EXIT`, then `mv` it over the target.
- Validate every argument before use: whole numbers with `case $n in ''|*[!0-9]*)`, names with an allow-list pattern, paths with `-d` or `-f`. Reject bad input with a message on stderr and exit status 1.
- Give every command that changes the system a dry run as its default and an explicit `--apply`.
- Ask the user before you add a cron job, restart a production service, run a script on a remote server, install packages, create users, or delete files outside a scratch directory.
- Take hosts, paths and thresholds from arguments or environment variables. Do not hard-code device names (`/dev/sda1`), interface names (`eth0`) or real domains.

## Templates

Each template is one self-contained file. Copy the file out and edit the copy. Templates never source another file. The files are in `templates/`, relative to the directory that holds this `SKILL.md`, not to the current directory. Use the absolute path when you copy one.

| Template             | What it does                                                                | Changes the system           |
|----------------------|-----------------------------------------------------------------------------|------------------------------|
| `backup-dir.sh`      | Timestamped tar.gz of a directory                                           | writes one archive           |
| `backup-rsync.sh`    | Copy a directory to a remote server over SSH                                | writes on the remote         |
| `backup-rotate.sh`   | Keep the newest N files of a backup directory                               | deletes with `--apply`       |
| `backup-mysql.sh`    | Gzip dump of one MySQL or MariaDB database, credentials from an option file | writes one file              |
| `monitor-cpu.sh`     | CPU usage from `/proc/stat`, exit 1 above a threshold                       | no                           |
| `monitor-disk.sh`    | Disk usage of the file system that holds a path, exit 1 above a threshold   | no                           |
| `log-cpu.sh`         | Append a timestamped CPU usage line to a log                                | appends to a log             |
| `health-check.sh`    | Uptime, load, memory, disk and top processes in one report                  | writes one report            |
| `user-create.sh`     | Create a local user                                                         | creates with `--apply`       |
| `password-expiry.sh` | Password expiry date of every login user                                    | writes one report            |
| `password-gen.sh`    | Random password from openssl                                                | no                           |
| `file-crypt.sh`      | Encrypt or decrypt a file with AES-256-CBC                                  | writes one file              |
| `log-errors.sh`      | Copy error, fail and critical lines from a log                              | writes one report            |
| `log-web.sh`         | Top clients, top paths and status codes of an access log                    | no                           |
| `net-check.sh`       | Ping hosts, exit 1 when one is down                                         | no                           |
| `uptime-check.sh`    | Request URLs, exit 1 when one fails                                         | optional log                 |
| `net-iface.sh`       | Addresses and routes of one interface                                       | no                           |
| `pkg-install.sh`     | Install the missing packages on a Debian-based system                       | installs with `--apply`      |
| `cron-add.sh`        | Add one crontab line, never twice                                           | edits crontab with `--apply` |
| `service-restart.sh` | Restart or start a systemd unit and check it is active                      | restarts with `--apply`      |
| `sync-dir.sh`        | rsync one directory into another, `--delete` only on request                | copies with `--apply`        |
| `cleanup-old.sh`     | Delete files older than N days, system directories refused                  | deletes with `--apply`       |
| `dir-size.sh`        | Largest entries under a directory, hidden ones included                     | no                           |
| `sysinfo.sh`         | Host, kernel, CPU, memory, disk, network and login report                   | writes one report            |
| `git-update.sh`      | Fast-forward the current branch of several repositories                     | updates the work tree        |
| `remote-exec.sh`     | Run a local script on a remote host over SSH                                | runs on the remote           |

The templates use `grep`, `awk`, `find` and `sort` on purpose. Those tools exist on every Linux host, so do not replace them with tools that may be missing.

## Mode: new

1. Match the task to one row of the table. When no template fits, write the script from the rules above and use the closest template as the style reference.
2. Copy the template to the place the user named. Keep its header comment and update it when the behavior changes.
3. Change only what the task needs. Keep the argument checks, the temp file with `trap`, and the dry run.
4. Run `bash -n <script>` and `shellcheck -s bash <script>`. Fix every finding.
5. Run the script in a scratch directory with sample input. Run the dry run first, then the real run. Show the output.
6. State what you did not run and why, for example "systemd restart: not run on this machine".

## Mode: scan

Read the whole script, then run `shellcheck -s bash <script>`. Check these failure modes, which shellcheck does not report in full.

- Missing strict mode, or `set -e` that is switched off for the part that matters. `set -e` does not stop on a failure inside `if`, `&&`, `||` or a `while` condition.
- A pipeline that ends in `head`, `grep -q` or `awk '... exit'`. The producer receives SIGPIPE and `pipefail` turns it into exit 141. Count in `awk`, then cut with `awk 'NR <= n'`.
- `grep` that exits 1 when nothing matches, which stops a script under `set -e`. Handle status 1 as a valid result and status 2 as an error.
- `local x=$(cmd)` or `export x=$(cmd)`. The status of `cmd` is lost. Declare first, assign on the next line.
- Output written straight to its final name. A crash leaves a half-written file that looks complete.
- Secrets on a command line, in `echo` output, or in a world-readable file.
- Unquoted variables, `for f in $(ls)`, `for f in $(find ...)`, `ls | wc -l` for counting files, `cd dir` without a failure check, `rm -rf "$dir/"*` when `$dir` can be empty.
- Parsing `top`, `ps` or `ifconfig` text when `/proc` or a machine-readable option exists. The first sample of `top -bn1` is the average since boot, not the current load.
- Arithmetic or `[ -gt ]` on a value that was not validated as a number.
- A state change that is not idempotent, such as appending a crontab line on every run.
- `sudo` inside the script, or a script that needs root and does not check `id -u`.
- Hard-coded device names, interface names, hosts or paths.
- `echo` for data that may start with `-` or hold backslashes. Use `printf '%s\n'`.

Report each finding with the file and line, why it fails, and the change. End with the list of what you did not check.

## Mode: fix

1. Run `scan` first and keep its findings.
2. Change only what a finding names. Keep the behavior, the output format and the argument order.
3. Run `bash -n` and `shellcheck -s bash` again until both are clean.
4. Run the script in a scratch directory and compare its output with the output before the change.
5. List the findings you did not fix and the reason.

## Safe testing

- Test in a scratch directory made with `mktemp -d`. Delete only inside it.
- Replace commands you must not run for real (`crontab`, `systemctl`, `ssh`, `mysqldump`) with small stub scripts placed first in `PATH`, and say that you used stubs.
- On a machine that is not Linux, run Linux-only scripts in a container.
- Use `bash -x script.sh` to trace a failure.
