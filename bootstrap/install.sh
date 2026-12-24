#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${AGENT_SKILLS_HOME:-$HOME/.agents/skills}"
BUNDLE="$REPO_ROOT/skills-bundle.tar.gz"
if [[ ! -f "$BUNDLE" ]]; then echo "missing $BUNDLE" >&2; exit 1; fi
mkdir -p "$(dirname "$TARGET")"
if [[ -e "$TARGET" && ! -L "$TARGET" ]]; then
  backup="${TARGET}.backup.$(date +%Y%m%d%H%M%S)"
  echo "existing skills directory found; moving to $backup"
  mv "$TARGET" "$backup"
fi
if [[ -L "$TARGET" ]]; then rm "$TARGET"; fi
mkdir -p "$TARGET"
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
tar -xzf "$BUNDLE" -C "$tmpdir"
cp -R "$tmpdir/skills/." "$TARGET/"
printf 'installed skills into %s\n' "$TARGET"
# ZCode uses a local skills directory; link portable packages when ZCode is installed.
ZCODE_TARGET="${ZCODE_SKILLS_HOME:-$HOME/.zcode/skills}"
if [[ -d "$(dirname "$ZCODE_TARGET")" ]]; then
  mkdir -p "$ZCODE_TARGET"
  for skill_dir in "$TARGET"/*; do
    [[ -d "$skill_dir" ]] || continue
    name="$(basename "$skill_dir")"
    case "$name" in jt-effort-estimator|web-debug|tabbit|ego-browser) continue;; esac
    link="$ZCODE_TARGET/$name"
    [[ -e "$link" || -L "$link" ]] && continue
    ln -s "$skill_dir" "$link"
  done
  printf 'linked portable Skills into %s\n' "$ZCODE_TARGET"
fi
printf 'credentials, browser sessions, connector logins, and host paths are intentionally not synced.\n'
