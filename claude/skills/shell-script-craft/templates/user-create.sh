#!/usr/bin/env bash
# Create a local user with a home directory and bash as login shell.
# Dry run by default. The password is never set here: the script prints the
# `passwd` command to run, so no password passes through this script.
# Usage: user-create.sh <username> [--apply]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || die "usage: $0 <username> [--apply]"
username=$1
apply=${2:-}
[ -z "$apply" ] || [ "$apply" = "--apply" ] || die "unknown option: $apply"
printf '%s' "$username" | grep -Eq '^[a-z_][a-z0-9_-]{0,31}$' || die "invalid user name: $username"

if id -- "$username" > /dev/null 2>&1; then
    echo "User $username already exists."
    exit 0
fi

if [ "$apply" != "--apply" ]; then
    echo "Would run: useradd -m -s /bin/bash $username"
    echo "Dry run. Add --apply to create the user."
    exit 0
fi

[ "$(id -u)" -eq 0 ] || die "run as root to create users"
useradd -m -s /bin/bash -- "$username"
echo "User $username created. Set the password with: passwd $username"
