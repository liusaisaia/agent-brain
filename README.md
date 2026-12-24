# Agent Brain

A private, versioned shared context layer for MOSS and local coding agents.

## Layers
- Memory: facts, profile and task preferences.
- Skills: one canonical skills source, managed outside this repository.
- Workspace: decisions, handoffs and validation evidence.

## Start here
Read ONBOARDING.md first, then AGENTS.md. Load only the entries relevant to the current task.

## Safety
- Do not store secrets, tokens or private credentials.
- Keep policies read-only unless the owner approves a change.
- Treat validation evidence separately from agent claims.
- Keep code changes isolated in the appropriate repository/worktree.

## Complete portable layout

- `policies/`: shared behavior and Pi/ZCode ownership rules
- `skills/skills-bundle.tar.gz`: portable Skills source snapshot
- `manifests/`: file inventory and bundle checksum
- `bootstrap/install.sh`: installs Skills into `~/.agents/skills`
- `bootstrap/sync-shared-behavior.py`: existing local sync utility
- `adapters/STARTUP.md`: one-time setup contract for MOSS, Orca, Pi, and ZCode

This repository synchronizes source and rules. It does not synchronize credentials, browser sessions, connector login state, worktrees, or host-specific absolute paths.
