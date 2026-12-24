#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
MESSAGE="${1:-Sync Agent Brain}"

# Keep local edits safe: rebase first, then stage only portable Brain paths.
git pull --rebase origin main

git add \
  AGENTS.md ONBOARDING.md README.md profile.md facts.md workspace-index.md \
  policies adapters bootstrap manifests facts decisions handoffs validation skills

if git diff --cached --quiet; then
  echo "No portable Brain changes to sync."
  exit 0
fi

# Block obvious credential material before it can enter the commit.
if git diff --cached --binary -- . | grep -Eiq 'api[_-]?key|access[_-]?token|password[[:space:]]*[:=]|-----BEGIN .*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}'; then
  echo "Refusing to commit: possible credential material found in staged changes." >&2
  git diff --cached --stat >&2
  exit 2
fi

# Absolute host paths are warnings, not automatic blockers, because some project docs need them.
if git diff --cached --binary -- . | grep -Eq '/(Users|Volumes/data/Users|home)/'; then
  echo "WARNING: staged changes contain absolute host paths. Review before continuing:" >&2
  git diff --cached -- . | grep -E '/(Users|Volumes/data/Users|home)/' | head -20 >&2 || true
fi

git diff --cached --stat
git commit -m "$MESSAGE"
git push origin main
echo "Agent Brain synced to origin/main."
