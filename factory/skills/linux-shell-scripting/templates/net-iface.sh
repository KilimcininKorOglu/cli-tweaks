#!/usr/bin/env bash
# Show addresses and routes of one network interface. Without an argument it
# uses the interface of the default route.
# Usage: net-iface.sh [interface]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

iface=${1:-}
if [ -z "$iface" ]; then
    iface=$(ip -o route show default | awk '{ for (i = 1; i < NF; i++) if ($i == "dev") { print $(i + 1); exit } }')
    [ -n "$iface" ] || die "no default route; pass an interface name"
fi
ip link show dev "$iface" > /dev/null 2>&1 || die "no such interface: $iface"

echo "Network Interface Information: $iface"
echo "====================================="
ip -br addr show dev "$iface"
echo
echo "Routes:"
ip route show dev "$iface"
