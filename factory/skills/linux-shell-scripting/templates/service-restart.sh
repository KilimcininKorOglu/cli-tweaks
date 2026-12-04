#!/usr/bin/env bash
# Restart a systemd service, or start it when it is stopped, and check that it
# is active afterwards. Dry run by default.
# Usage: service-restart.sh <unit> [--apply]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -ge 1 ] && [ "$#" -le 2 ] || die "usage: $0 <unit> [--apply]"
unit=$1
apply=${2:-}
[ -z "$apply" ] || [ "$apply" = "--apply" ] || die "unknown option: $apply"
systemctl cat -- "$unit" > /dev/null 2>&1 || die "unknown unit: $unit"

if systemctl is-active --quiet -- "$unit"; then
    action=restart
else
    action=start
fi

if [ "$apply" != "--apply" ]; then
    echo "Would run: systemctl $action $unit"
    echo "Dry run. Add --apply to run it."
    exit 0
fi

[ "$(id -u)" -eq 0 ] || die "run as root to manage services"
systemctl "$action" -- "$unit"
systemctl is-active --quiet -- "$unit" || die "$unit is not active after $action"
echo "Service $unit: $action done, now active."
