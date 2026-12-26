#!/usr/bin/env bash
# Copy the lines that mention error, fail or critical from a log file into a
# dated report file, then print how many lines matched.
# Usage: log-errors.sh <log-file> [output-file]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || die "usage: $0 <log-file> [output-file]"
log_file=$1
output=${2:-error_log_$(date +%Y%m%d).txt}
[ -r "$log_file" ] || die "cannot read: $log_file"

tmp=$(mktemp "$(dirname -- "$output")/.errors.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

# grep exits 1 when nothing matches. That is a valid result, so only exit
# status 2 (a real grep error) stops the script.
status=0
grep -Ei 'error|fail|critical' -- "$log_file" > "$tmp" || status=$?
[ "$status" -le 1 ] || die "grep failed on $log_file"

mv -- "$tmp" "$output"
trap - EXIT
echo "Error log created: $output"
echo "Total matching lines: $(wc -l < "$output")"
