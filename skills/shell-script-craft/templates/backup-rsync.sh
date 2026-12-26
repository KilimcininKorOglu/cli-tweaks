#!/usr/bin/env bash
# Copy a directory to a remote server with rsync over SSH. Nothing is deleted
# on the remote side. SSH never asks for a password, so the job fails instead
# of hanging when the key is missing.
# Usage: backup-rsync.sh <source-dir> <user@host:/remote/path>
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -eq 2 ] || die "usage: $0 <source-dir> <user@host:/remote/path>"
source_dir=$1
target=$2
[ -d "$source_dir" ] || die "not a directory: $source_dir"
case $target in *:*) ;; *) die "target must look like user@host:/path" ;; esac

rsync -az --partial --info=stats1 -e "ssh -o BatchMode=yes" -- "$source_dir" "$target"
echo "Files backed up to $target"
