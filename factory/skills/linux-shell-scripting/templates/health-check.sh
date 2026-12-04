#!/usr/bin/env bash
# Write a system health report (uptime, load, memory, disk, top processes).
# The report appears under its final name only after every section was written.
# Usage: health-check.sh [output-file]   (default: system_health_check.txt)
set -euo pipefail

output=${1:-system_health_check.txt}
tmp=$(mktemp "$(dirname -- "$output")/.health.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

{
    echo "System Health Check - $(date)"
    echo "================================"
    echo
    echo "Uptime:"
    uptime
    echo
    echo "Load Average:"
    cat /proc/loadavg
    echo
    echo "Memory Usage:"
    free -h
    echo
    echo "Disk Usage:"
    df -h
    echo
    echo "Top Processes by CPU:"
    # awk stops reading only at end of input, so ps never receives SIGPIPE.
    ps aux --sort=-%cpu | awk 'NR <= 11'
} > "$tmp"

mv -- "$tmp" "$output"
trap - EXIT
echo "System health check saved to $output"
