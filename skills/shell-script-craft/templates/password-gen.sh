#!/usr/bin/env bash
# Print a random password from a cryptographically secure source (openssl).
# Characters are letters, digits and a few symbols that survive most shells.
# Usage: password-gen.sh [length]   (default 16, allowed 8 to 128)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

length=${1-16}
case $length in '' | *[!0-9]*) die "length must be a whole number" ;; esac
[ "$length" -ge 8 ] && [ "$length" -le 128 ] || die "length must be between 8 and 128"

# Base64 holds about 62 of the 70 allowed characters, so 4x the length is
# always enough. The value is cut with bash instead of `head -c`: `head`
# closing the pipe early would make `tr` fail under pipefail.
raw=$(openssl rand -base64 "$((length * 4))" | tr -dc 'A-Za-z0-9!@#%^&*')
[ "${#raw}" -ge "$length" ] || die "not enough random characters, try again"
printf '%s\n' "${raw:0:length}"
