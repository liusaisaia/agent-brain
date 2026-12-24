#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_HOME="${AGENT_SKILLS_HOME:-$HOME/.agents/skills}"
cd "$REPO_ROOT"
fail=0
check(){ if "$@"; then echo "OK   $*"; else echo "FAIL $*"; fail=1; fi; }
check test -f "$REPO_ROOT/ONBOARDING.md"
check test -f "$REPO_ROOT/profile.md"
check test -f "$REPO_ROOT/skills/skills-bundle.tar.gz"
check test -f "$REPO_ROOT/manifests/skills.lock.json"
check test -d "$SKILLS_HOME"
check test "$(find "$SKILLS_HOME" -name SKILL.md -type f 2>/dev/null | wc -l | tr -d ' ')" -ge 1
if find "$SKILLS_HOME" -type l -print -quit 2>/dev/null | grep -q .; then
  echo "WARN $SKILLS_HOME contains symlinks; these are host-specific and not portable."
else
  echo "OK   no symlinked Skills under $SKILLS_HOME"
fi
LOCAL=$(git rev-parse HEAD)
REMOTE=$(git ls-remote origin refs/heads/main | awk '{print $1}')
if [[ "$LOCAL" == "$REMOTE" ]]; then echo "OK   local and origin/main match $LOCAL"; else echo "WARN local=$LOCAL origin/main=$REMOTE"; fi
git status --short
exit "$fail"
