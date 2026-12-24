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
printf 'credentials, browser sessions, connector logins, and host paths are intentionally not synced.\n'
