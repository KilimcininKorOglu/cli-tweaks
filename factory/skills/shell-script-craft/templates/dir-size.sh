#!/usr/bin/env bash
# List the largest entries directly under a directory, hidden ones included.
# Usage: dir-size.sh [directory] [count]   (default: current directory, 20)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

directory=${1:-.}
count=${2:-20}
[ -d "$directory" ] || die "not a directory: $directory"
case $count in '' | *[!0-9]*) die "count must be a whole number" ;; esac

echo "Folder Size Analysis: $directory"
echo "================================"
# du -a lists files as well as directories. Sizes are in KiB; sort orders
# them; awk keeps the first N+1 lines (the total comes first). awk reads all
# input, so no stage gets SIGPIPE.
du -xka --max-depth=1 -- "$directory" 2> /dev/null \
    | sort -rn \
    | awk -v n="$((count + 1))" 'NR <= n { printf "%10.1f MiB  %s\n", $1 / 1024, substr($0, index($0, $2)) }'
