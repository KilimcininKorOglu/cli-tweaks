#!/usr/bin/env bash
# Create a timestamped tar.gz of a directory. The archive appears under its
# final name only after tar succeeded.
# Usage: backup-dir.sh <source-dir> <backup-dir>
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -eq 2 ] || die "usage: $0 <source-dir> <backup-dir>"
source_dir=$1
backup_dir=$2
[ -d "$source_dir" ] || die "not a directory: $source_dir"
[ -d "$backup_dir" ] || die "not a directory: $backup_dir"

name="backup_$(date +%Y%m%d_%H%M%S).tar.gz"
[ ! -e "$backup_dir/$name" ] || die "archive already exists: $backup_dir/$name"

tmp=$(mktemp "$backup_dir/.${name}.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

tar -czf "$tmp" -C "$(dirname -- "$source_dir")" -- "$(basename -- "$source_dir")"
mv -- "$tmp" "$backup_dir/$name"
trap - EXIT
echo "Backup completed: $backup_dir/$name"
