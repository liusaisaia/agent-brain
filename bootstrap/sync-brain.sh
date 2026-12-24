#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
MESSAGE="${1:-Sync Agent Brain}"
SKILLS_SOURCE="${AGENT_SKILLS_HOME:-$HOME/.agents/skills}"

# Rebase first so local work never silently overwrites remote Brain updates.
git pull --rebase origin main

# Refresh the portable Skills snapshot when the local installed Skills changed.
if [[ -d "$SKILLS_SOURCE" ]]; then
  tmpdir="$(mktemp -d)"
  trap 'rm -rf "$tmpdir"' EXIT
  find "$SKILLS_SOURCE" -type f ! -path '*/.git/*' ! -name '.DS_Store' ! -name '*.bak-*' \
    | sed "s#^$HOME/.agents/##" | sort > "$tmpdir/skills-manifest.txt"
  tar -C "$HOME/.agents" \
    --exclude='skills/jt-effort-estimator' \
    --exclude='skills/web-debug' \
    --exclude='skills/tabbit' \
    --exclude='skills/ego-browser' \
    --exclude='*/.git' --exclude='*/.git/*' \
    --exclude='*/.DS_Store' --exclude='*.bak-*' \
    -czf "$tmpdir/skills-bundle.tar.gz" skills
  cp "$tmpdir/skills-bundle.tar.gz" "$REPO_ROOT/skills/skills-bundle.tar.gz"
  cp "$tmpdir/skills-manifest.txt" "$REPO_ROOT/manifests/skills-manifest.txt"
  python3 - "$REPO_ROOT/skills/skills-bundle.tar.gz" "$REPO_ROOT/manifests/skills-manifest.txt" "$REPO_ROOT/manifests/skills.lock.json" <<'PY'
import datetime, hashlib, json, pathlib, sys
bundle, manifest, lock = map(pathlib.Path, sys.argv[1:])
files = manifest.read_text().splitlines()
prefix = 'skills/'
skills = sorted({p[len(prefix):].split('/', 1)[0] for p in files if p.startswith(prefix)})
lock.write_text(json.dumps({
  'schema_version': 1,
  'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'source': '~/.agents/skills',
  'skill_file_count': len(files),
  'archive': 'skills/skills-bundle.tar.gz',
  'archive_sha256': hashlib.sha256(bundle.read_bytes()).hexdigest(),
  'excluded': ['symlinked host skills', 'nested .git metadata', '.DS_Store', '*.bak-*'],
  'skills': skills,
}, ensure_ascii=False, indent=2) + '\n')
PY
  echo "Refreshed Skills snapshot from $SKILLS_SOURCE"
fi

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
