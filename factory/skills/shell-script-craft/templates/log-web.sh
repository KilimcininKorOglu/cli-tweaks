#!/usr/bin/env bash
# Summarize a web server access log in the common or combined format:
# top client addresses, top requested paths and the status code counts.
# Usage: log-web.sh <access-log> [top-n]   (default top 10)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || die "usage: $0 <access-log> [top-n]"
log_file=$1
top_n=${2:-10}
[ -r "$log_file" ] || die "cannot read: $log_file"
case $top_n in '' | *[!0-9]*) die "top-n must be a whole number" ;; esac

# Count field $1 of the log, largest first, and keep the first N lines.
# The last awk reads all of its input. `head -n` would close the pipe early,
# and `sort` would then die with SIGPIPE, which pipefail turns into exit 141.
top() {
    awk -v field="$1" '{ count[$field]++ } END { for (key in count) print count[key], key }' "$log_file" \
        | sort -rn \
        | awk -v n="$2" 'NR <= n'
}

echo "Web Server Log Analysis: $log_file"
echo "=================================="
echo
echo "Top $top_n client addresses:"
top 1 "$top_n"
echo
echo "Top $top_n requested paths:"
top 7 "$top_n"
echo
echo "HTTP status code distribution:"
top 9 1000
