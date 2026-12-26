#!/usr/bin/env bash
# Encrypt or decrypt one file with AES-256-CBC and a key derived by PBKDF2.
# openssl asks for the passphrase on the terminal, so it never appears on a
# command line. For unattended runs, set CRYPT_PASSPHRASE_FILE to a mode 600
# file that holds the passphrase. CBC does not detect tampering: for data that
# an attacker can modify, use `age` or `gpg`, which authenticate the data.
# Usage: file-crypt.sh <encrypt|decrypt> <file>
# Environment: CRYPT_PASSPHRASE_FILE (optional)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -eq 2 ] || die "usage: $0 <encrypt|decrypt> <file>"
action=$1
file=$2
[ -f "$file" ] || die "not a file: $file"

case $action in
    encrypt) output="$file.enc"; flags=(-salt) ;;
    decrypt)
        case $file in *.enc) ;; *) die "decrypt input must end in .enc" ;; esac
        output=${file%.enc}
        flags=(-d)
        ;;
    *) die "action must be encrypt or decrypt" ;;
esac
[ ! -e "$output" ] || die "refusing to overwrite: $output"

passphrase_file=${CRYPT_PASSPHRASE_FILE:-}
if [ -n "$passphrase_file" ]; then
    [ -f "$passphrase_file" ] || die "passphrase file not found: $passphrase_file"
    [ -z "$(find "$passphrase_file" -maxdepth 0 -perm /077)" ] || die "passphrase file must be mode 600"
    flags+=(-pass "file:$passphrase_file")
fi

tmp=$(mktemp "$(dirname -- "$output")/.crypt.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

openssl enc -aes-256-cbc -pbkdf2 -iter 600000 "${flags[@]}" -in "$file" -out "$tmp"
mv -- "$tmp" "$output"
trap - EXIT
echo "Done: $output"
