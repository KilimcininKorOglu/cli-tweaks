#!/usr/bin/env bash
# Collect hostname, kernel, CPU, memory, disk, network and login information
# into one report file. The file appears only after every section was written.
# Usage: sysinfo.sh [output-file]   (default: system_info_<host>_<date>.txt)
set -euo pipefail

output=${1:-system_info_$(hostname)_$(date +%Y%m%d).txt}
tmp=$(mktemp "$(dirname -- "$output")/.sysinfo.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

{
    echo "System Information Report"
    echo "Generated: $(date)"
    echo "========================="
    echo
    echo "Hostname: $(hostname)"
    echo "OS: $(uname -a)"
    echo
    echo "CPU Info:"
    lscpu | grep -E 'Model name|^CPU\(s\)|Thread' || true
    echo
    echo "Memory:"
    free -h
    echo
    echo "Disk Space:"
    df -h
    echo
    echo "Network Interfaces:"
    ip -br addr
    echo
    echo "Logged In Users:"
    who
} > "$tmp"

mv -- "$tmp" "$output"
trap - EXIT
echo "System info saved to $output"
