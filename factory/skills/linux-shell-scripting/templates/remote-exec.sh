#!/usr/bin/env bash
# Run a local script on a remote server over SSH. The script is syntax-checked
# locally first and then streamed to `bash -s`, so nothing is copied to the
# remote disk. SSH never asks for a password.
# Usage: remote-exec.sh <user@host> <script.sh> [script-arg...]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 2 ] || die "usage: $0 <user@host> <script.sh> [script-arg...]"
remote=$1
script=$2
shift 2
[ -f "$script" ] || die "not a file: $script"
bash -n "$script" || die "syntax error in $script"

# Each argument is quoted for the remote shell.
quoted=()
for arg in "$@"; do
    quoted+=("$(printf '%q' "$arg")")
done

ssh -o BatchMode=yes -- "$remote" "bash -s -- ${quoted[*]:-}" < "$script"
echo "Remote script executed on $remote"
