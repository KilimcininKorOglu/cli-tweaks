#!/usr/bin/env bash
# Install missing packages on a Debian-based system. Dry run by default: it
# lists what is missing and changes nothing.
# Usage: pkg-install.sh [--apply] <package> [package...]
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

apply=0
if [ "${1:-}" = "--apply" ]; then
    apply=1
    shift
fi
[ "$#" -ge 1 ] || die "usage: $0 [--apply] <package> [package...]"
command -v dpkg-query > /dev/null || die "this template needs a Debian-based system (dpkg-query)"

missing=()
for package in "$@"; do
    if dpkg-query -W -f='${Status}' -- "$package" 2> /dev/null | grep -q '^install ok installed$'; then
        echo "[SKIP] $package is already installed"
    else
        missing+=("$package")
    fi
done

if [ "${#missing[@]}" -eq 0 ]; then
    echo "All packages are installed."
    exit 0
fi

if [ "$apply" -ne 1 ]; then
    echo "Would install: ${missing[*]}"
    echo "Dry run. Add --apply to install."
    exit 0
fi

[ "$(id -u)" -eq 0 ] || die "run as root to install packages"
apt-get install -y -- "${missing[@]}"
echo "Installed: ${missing[*]}"
