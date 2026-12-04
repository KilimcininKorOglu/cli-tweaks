#!/usr/bin/env bash
# Exit 1 when the file system that holds a path is fuller than a threshold.
# The path can be any directory, so the script does not depend on a device
# name such as /dev/sda1.
# Usage: monitor-disk.sh <path> [threshold-percent]   (default 90)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || die "usage: $0 <path> [threshold-percent]"
path=$1
threshold=${2:-90}
[ -e "$path" ] || die "no such path: $path"
case $threshold in '' | *[!0-9]*) die "threshold must be a whole number" ;; esac

usage=$(df -P -- "$path" | awk 'NR == 2 { sub(/%/, "", $5); print $5 }')
case $usage in '' | *[!0-9]*) die "cannot read disk usage for $path" ;; esac

if [ "$usage" -gt "$threshold" ]; then
    echo "ALERT: high disk usage on $path: ${usage}% (threshold ${threshold}%)"
    exit 1
fi
echo "OK: disk usage on $path is ${usage}%"
