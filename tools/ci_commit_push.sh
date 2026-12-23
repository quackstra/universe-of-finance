#!/usr/bin/env bash
# Commit staged changes and push, retrying if another workflow pushed first.
# Usage: tools/ci_commit_push.sh "commit message"
set -euo pipefail
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
if git diff --cached --quiet; then
  echo "Nothing to commit"
  exit 0
fi
git commit -m "$1"
branch=$(git rev-parse --abbrev-ref HEAD)
for attempt in 1 2 3 4 5; do
  if git push origin "HEAD:$branch"; then
    exit 0
  fi
  echo "Push $attempt rejected, rebasing on $branch"
  sleep $((RANDOM % 5 + attempt))
  git pull --rebase --autostash origin "$branch"
done
echo "Could not push after 5 attempts" >&2
exit 1
