#!/usr/bin/env bash
# Measure CPU usage over one second from /proc/stat and exit 1 when it is above
# a threshold. `top -bn1` is not used: its first sample is the average since
# boot, not the current load.
# Usage: monitor-cpu.sh [threshold-percent]   (default 90)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

threshold=${1:-90}
case $threshold in '' | *[!0-9]*) die "threshold must be a whole number" ;; esac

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

if [ "$usage" -gt "$threshold" ]; then
    echo "ALERT: high CPU usage: ${usage}% (threshold ${threshold}%)"
    exit 1
fi
echo "OK: CPU usage ${usage}%"
