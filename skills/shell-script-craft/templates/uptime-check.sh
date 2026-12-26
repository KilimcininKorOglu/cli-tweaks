#!/usr/bin/env bash
# Request each URL and report whether it answers with a success status.
# Exit 1 when any URL fails. Set UPTIME_LOG to append every result to a file.
# Usage: uptime-check.sh <url> [url...]
# Environment: UPTIME_LOG (optional log file), UPTIME_TIMEOUT (default 10 s)
set -euo pipefail

[ "$#" -ge 1 ] || { echo "usage: $0 <url> [url...]" >&2; exit 1; }
timeout=${UPTIME_TIMEOUT:-10}
log_file=${UPTIME_LOG:-}

report() {
    echo "$1"
    [ -z "$log_file" ] || printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$1" >> "$log_file"
}

failed=0
for url in "$@"; do
    # -f turns HTTP 4xx and 5xx into a failure. A GET is used because some
    # servers reject HEAD requests; the body is discarded.
    if code=$(curl -sS -f -L -o /dev/null -w '%{http_code}' --max-time "$timeout" -- "$url" 2> /dev/null); then
        report "[UP] $url ($code)"
    else
        report "[DOWN] $url"
        failed=$((failed + 1))
    fi
done

[ "$failed" -eq 0 ]
