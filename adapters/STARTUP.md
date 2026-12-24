# Agent startup contract

This is the one-time host setup for MOSS, Orca, Pi, and ZCode. It intentionally separates portable source from host-only credentials and sessions.

## On every new computer

```bash
git clone https://github.com/liusaisaia/agent-brain.git ~/.agents/agent-brain
cd ~/.agents/agent-brain
./bootstrap/install.sh
```

Then make the local agent runtime read these files before its first task:

1. `ONBOARDING.md`
2. `AGENTS.md`
3. `policies/shared-behavior.md`
4. `policies/agent-ownership.md`
5. `workspace-index.md`

## Runtime adapters

- **Codex CLI/Desktop**: Codex keeps its managed Skills in `~/.codex`; this Agent Brain is connected through the global `~/.codex/AGENTS.md` pointer. Read the relevant local `SKILL.md` directly when the task needs one.
- **MOSS / ChatGPT Dot**: built-in and cloud Skills remain managed by ChatGPT. This repository supplies the portable user-agent Skills and brain documents; it does not replace ChatGPT's managed catalog.
- **Orca**: configure its Skills search path to `~/.agents/skills`, then read `ONBOARDING.md` at session start. Keep Orca browser profiles and credentials local.
- **Pi**: configure Pi's Skills path to `~/.agents/skills`; keep Pi MCP login state and project worktrees local.
- **ZCode**: configure ZCode's local Skills path to `~/.agents/skills`; use `policies/agent-ownership.md` for delegation routing. Keep browser sessions and scheduled-task state local.

## Never sync

Cookies, tokens, API keys, password-manager exports, browser profiles, connector auth state, local worktrees, absolute project paths, and generated caches.

## First-run verification

```bash
find ~/.agents/skills -name SKILL.md | wc -l
python3 -m py_compile bootstrap/sync-shared-behavior.py
sha256sum skills/skills-bundle.tar.gz
```

If a runtime cannot configure a Skills search path, it can still use the repository by reading the relevant `SKILL.md` directly, but it is not considered fully integrated until the host runtime points at `~/.agents/skills`.

## Updating the Brain safely

After changing portable rules, profile, handoffs, validation, or the bundle:

```bash
./bootstrap/doctor.sh
./bootstrap/sync-brain.sh "Describe the change"
```

The sync script rebases first, stages only portable Brain paths, blocks obvious credentials, warns on absolute paths, commits, and pushes. It does not run in the background and it stops on conflicts.
