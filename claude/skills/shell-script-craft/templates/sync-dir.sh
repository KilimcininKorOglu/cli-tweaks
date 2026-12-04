#!/usr/bin/env bash
# Synchronize one directory into another with rsync. Dry run by default.
# Files that exist only in the destination are kept unless --delete is given.
# Usage: sync-dir.sh <source-dir> <destination-dir> [--apply] [--delete]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 2 ] || die "usage: $0 <source-dir> <destination-dir> [--apply] [--delete]"
source_dir=$1
destination_dir=$2
shift 2

apply=0
flags=(-a --itemize-changes)
for option in "$@"; do
    case $option in
        --apply) apply=1 ;;
        --delete) flags+=(--delete) ;;
        *) die "unknown option: $option" ;;
    esac
done
[ -d "$source_dir" ] || die "not a directory: $source_dir"
[ -d "$destination_dir" ] || die "not a directory: $destination_dir"
[ "$apply" -eq 1 ] || flags+=(--dry-run)

# The trailing slash copies the contents of the source, not the directory.
rsync "${flags[@]}" -- "${source_dir%/}/" "${destination_dir%/}/"
[ "$apply" -eq 1 ] || echo "Dry run. Add --apply to copy."
