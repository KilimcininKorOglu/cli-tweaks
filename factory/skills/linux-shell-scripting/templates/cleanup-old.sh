#!/usr/bin/env bash
# Delete regular files older than N days under one directory. Dry run by
# default. It stays on one file system and refuses system directories.
# Usage: cleanup-old.sh <directory> <days> [--apply]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 2 ] && [ "$#" -le 3 ] || die "usage: $0 <directory> <days> [--apply]"
directory=$1
days=$2
apply=${3:-}
[ -z "$apply" ] || [ "$apply" = "--apply" ] || die "unknown option: $apply"
case $days in '' | *[!0-9]*) die "days must be a whole number" ;; esac
[ -d "$directory" ] || die "not a directory: $directory"

real=$(cd -- "$directory" && pwd -P)
case $real in
    / | /bin | /boot | /dev | /etc | /home | /lib | /lib64 | /proc | /root | /sbin | /sys | /usr | /var)
        die "refusing to clean a system directory: $real" ;;
esac

if [ "$apply" = "--apply" ]; then
    find "$real" -xdev -type f -mtime +"$days" -print -delete
    echo "Cleanup completed in $real"
else
    find "$real" -xdev -type f -mtime +"$days" -print
    echo "Dry run: the files above are older than $days days. Add --apply to delete them."
fi
