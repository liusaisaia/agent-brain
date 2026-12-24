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
