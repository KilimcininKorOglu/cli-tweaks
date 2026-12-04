#!/usr/bin/env bash
# Append one timestamped CPU usage line to a log file. Run it from cron to
# build a history. The value is measured over one second from /proc/stat.
# Usage: log-cpu.sh <log-file>
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -eq 1 ] || die "usage: $0 <log-file>"
log_file=$1
[ -d "$(dirname -- "$log_file")" ] || die "log directory does not exist: $(dirname -- "$log_file")"

# Prints "<idle> <total>" jiffies summed over all CPUs.
read_cpu() {
    awk '/^cpu / { total = 0; for (i = 2; i <= NF; i++) total += $i; print $5 + $6, total }' /proc/stat
}

read -r idle1 total1 < <(read_cpu)
sleep 1
read -r idle2 total2 < <(read_cpu)

delta_total=$((total2 - total1))
[ "$delta_total" -gt 0 ] || die "no CPU time elapsed between samples"
usage=$((100 * (delta_total - (idle2 - idle1)) / delta_total))

printf '%s - CPU Usage: %s%%\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$usage" >> "$log_file"
echo "CPU usage logged: ${usage}%"
