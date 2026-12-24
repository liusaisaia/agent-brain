# Agent adapters

This repository is the portable source for shared Agent Brain rules and Skills. Each host must add a small startup hook for its agent runtime:

1. Clone this private repository.
2. Read `ONBOARDING.md` before the first task.
3. Run `bootstrap/install.sh` to install the bundled Skills into `~/.agents/skills` (or set `AGENT_SKILLS_HOME`).
4. Keep credentials, cookies, browser profiles, connector logins, worktrees, and absolute host paths local to that computer.
5. After a meaningful task, record reusable facts/decisions/validation evidence in this repository, not in a host-only scratch file.

Runtime-specific launchers (MOSS, Orca, Pi, ZCode, etc.) should call the same onboarding and installer steps rather than maintain separate copies.
