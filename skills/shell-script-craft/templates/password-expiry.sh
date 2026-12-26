#!/usr/bin/env bash
# Report the password expiry date of every local user that can log in
# (UID of 1000 or more with a real shell). Needs root to read `chage` data.
# Usage: password-expiry.sh [output-file]   (default: password_expiry_report.txt)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "run as root: chage -l needs access to /etc/shadow"
output=${1:-password_expiry_report.txt}
tmp=$(mktemp "$(dirname -- "$output")/.expiry.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

{
    echo "Password Expiry Report - $(date)"
    echo "================================="
    getent passwd | while IFS=: read -r user _ uid _ _ _ shell; do
        [ "$uid" -ge 1000 ] || continue
        case $shell in */nologin | */false) continue ;; esac
        expires=$(chage -l "$user" | awk -F': ' '/^Password expires/ { print $2 }')
        echo "User: $user - Password Expires: $expires"
    done
} > "$tmp"

mv -- "$tmp" "$output"
trap - EXIT
echo "Password expiry report saved to $output"
