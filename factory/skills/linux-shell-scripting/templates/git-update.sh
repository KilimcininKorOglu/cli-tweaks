#!/usr/bin/env bash
# Fast-forward the current branch of each repository from its upstream. It
# never merges, rebases or discards local work: a diverged branch is reported
# and left alone. Exit 1 when any repository could not be updated.
# Usage: git-update.sh <repo-dir> [repo-dir...]
set -euo pipefail

[ "$#" -ge 1 ] || { echo "usage: $0 <repo-dir> [repo-dir...]" >&2; exit 1; }

failed=0
for repo in "$@"; do
    if ! git -C "$repo" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
        echo "[SKIP] not a git repository: $repo"
        failed=$((failed + 1))
        continue
    fi
    branch=$(git -C "$repo" branch --show-current)
    if [ -z "$branch" ]; then
        echo "[SKIP] detached HEAD: $repo"
        failed=$((failed + 1))
        continue
    fi
    if git -C "$repo" fetch --all --prune --quiet && git -C "$repo" merge --ff-only --quiet '@{upstream}'; then
        echo "[OK] $repo ($branch) is up to date"
    else
        echo "[FAIL] $repo ($branch) could not fast-forward"
        failed=$((failed + 1))
    fi
done

[ "$failed" -eq 0 ]
