#!/usr/bin/env bash
# Add one job to the current user's crontab. It does nothing when the same
# line is already there, so running it twice is safe. Dry run by default.
# Usage: cron-add.sh "<m h dom mon dow>" "<command>" [--apply]
# Example: cron-add.sh "0 2 * * *" "/opt/jobs/backup.sh" --apply
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 2 ] && [ "$#" -le 3 ] || die "usage: $0 \"<m h dom mon dow>\" \"<command>\" [--apply]"
schedule=$1
command_line=$2
apply=${3:-}
[ -z "$apply" ] || [ "$apply" = "--apply" ] || die "unknown option: $apply"
[ "$(printf '%s' "$schedule" | wc -w)" -eq 5 ] || die "schedule needs exactly 5 fields"
[ -n "$command_line" ] || die "command is empty"

line="$schedule $command_line"
current=$(crontab -l 2> /dev/null || true)

if printf '%s\n' "$current" | grep -Fxq -- "$line"; then
    echo "Already scheduled: $line"
    exit 0
fi

if [ "$apply" != "--apply" ]; then
    echo "Would add: $line"
    echo "Dry run. Add --apply to install the job."
    exit 0
fi

tmp=$(mktemp)
trap 'rm -f -- "$tmp"' EXIT
{
    [ -z "$current" ] || printf '%s\n' "$current"
    printf '%s\n' "$line"
} > "$tmp"
crontab "$tmp"
echo "Scheduled: $line"
