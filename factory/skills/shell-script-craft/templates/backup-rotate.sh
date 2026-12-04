#!/usr/bin/env bash
# Keep the newest N regular files in a backup directory and remove the rest.
# Dry run by default: it prints what it would remove and changes nothing.
# Usage: backup-rotate.sh <backup-dir> <keep> [--apply]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 2 ] && [ "$#" -le 3 ] || die "usage: $0 <backup-dir> <keep> [--apply]"
dir=$1
keep=$2
apply=${3:-}
[ -d "$dir" ] || die "not a directory: $dir"
case $keep in '' | *[!0-9]*) die "keep must be a whole number" ;; esac
[ "$keep" -ge 1 ] || die "keep must be at least 1"
[ -z "$apply" ] || [ "$apply" = "--apply" ] || die "unknown option: $apply"

# Newest first. NUL separators keep any file name intact.
mapfile -d '' -t entries < <(
    find "$dir" -mindepth 1 -maxdepth 1 -type f -printf '%T@ %p\0' | sort -z -rn
)

if [ "${#entries[@]}" -le "$keep" ]; then
    echo "Nothing to remove: ${#entries[@]} file(s), keeping $keep."
    exit 0
fi

for entry in "${entries[@]:keep}"; do
    path=${entry#* }
    if [ "$apply" = "--apply" ]; then
        rm -f -- "$path"
        echo "Removed old backup: $path"
    else
        echo "Would remove: $path"
    fi
done
[ "$apply" = "--apply" ] || echo "Dry run. Add --apply to remove."
