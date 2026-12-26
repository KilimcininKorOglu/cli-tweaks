#!/usr/bin/env bash
# Dump one MySQL or MariaDB database to a gzip file. Credentials come from an
# option file, never from the command line, because `ps` shows command lines
# to every user. The option file looks like this and must be mode 600:
#   [client]
#   user=backup
#   password=...
# Usage: backup-mysql.sh <database> <output-dir>
# Environment: MYSQL_DEFAULTS_FILE (default: $HOME/.my-backup.cnf)
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ "$#" -eq 2 ] || die "usage: $0 <database> <output-dir>"
database=$1
output_dir=$2
credentials=${MYSQL_DEFAULTS_FILE:-$HOME/.my-backup.cnf}

case $database in '' | *[!A-Za-z0-9_]*) die "database name may hold only letters, digits and _" ;; esac
[ -d "$output_dir" ] || die "not a directory: $output_dir"
[ -f "$credentials" ] || die "option file not found: $credentials"
[ -z "$(find "$credentials" -maxdepth 0 -perm /077)" ] || die "option file must be mode 600: $credentials"

output="$output_dir/${database}_$(date +%Y%m%d_%H%M%S).sql.gz"
tmp=$(mktemp "$output_dir/.${database}.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT

# pipefail makes a mysqldump failure fail the whole pipeline.
mysqldump --defaults-extra-file="$credentials" --single-transaction --routines -- "$database" \
    | gzip > "$tmp"
mv -- "$tmp" "$output"
trap - EXIT
echo "Database backup created: $output"
