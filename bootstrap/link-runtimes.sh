#!/usr/bin/env bash
set -euo pipefail
SKILLS_HOME="${AGENT_SKILLS_HOME:-$HOME/.agents/skills}"
ZCODE_HOME="${ZCODE_SKILLS_HOME:-$HOME/.zcode/skills}"
[[ -d "$SKILLS_HOME" ]] || { echo "missing Skills source: $SKILLS_HOME" >&2; exit 1; }

linked=0
if [[ -d "$(dirname "$ZCODE_HOME")" ]]; then
  mkdir -p "$ZCODE_HOME"
  for skill_dir in "$SKILLS_HOME"/*; do
    [[ -d "$skill_dir" ]] || continue
    name="$(basename "$skill_dir")"
    case "$name" in jt-effort-estimator|web-debug|tabbit|ego-browser) continue;; esac
    link="$ZCODE_HOME/$name"
    if [[ -e "$link" || -L "$link" ]]; then continue; fi
    ln -s "$skill_dir" "$link"
    linked=$((linked+1))
  done
  echo "ZCode links created: $linked"
else
  echo "ZCode not detected; skipped"
fi

[[ -f "$HOME/.orca/bots/moss/SOUL.md" ]] && echo "Orca: central Skills path is referenced"
[[ -f "$HOME/.pi/agent/settings.json" ]] && echo "Pi: local settings found; shared path is ~/.agents/skills"
[[ -f "$HOME/.codex/AGENTS.md" ]] && echo "Codex: Agent Brain pointer is installed"
echo "Central Skills: $SKILLS_HOME"
