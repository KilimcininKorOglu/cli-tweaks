#!/usr/bin/env bash
# Ping each host once and report whether it answers. Exit 1 when any host is
# down, so cron or a monitor can alert on the exit status.
# Usage: net-check.sh <host> [host...]
set -euo pipefail

[ "$#" -ge 1 ] || { echo "usage: $0 <host> [host...]" >&2; exit 1; }

down=0
for host in "$@"; do
    if ping -c 1 -W 2 -- "$host" > /dev/null 2>&1; then
        echo "[UP] $host is reachable"
    else
        echo "[DOWN] $host is unreachable"
        down=$((down + 1))
    fi
done

[ "$down" -eq 0 ]
