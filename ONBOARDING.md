# Agent Brain Onboarding

这是 MOSS 与本地 Agent 共用的持久上下文入口。先读本文件，再按当前任务渐进式读取相关内容，不要全量加载。

## 启动
1. 读 AGENTS.md，了解共享脑读写规则。
2. 读 workspace-index.md，定位项目或任务。
3. 只读当前任务相关的 facts.md、decisions/、handoffs/ 和 validation/。
4. 报告已读取条目与缺失上下文。

## 收尾
1. 只记录可复用事实、已确认决策、验证证据或交接。
2. 不写聊天流水账、猜测或未核实结论。
3. 复杂任务必须写 handoffs/<task-id>.md。
4. 遇到冲突停下，引用冲突条目，交给主 Agent 或用户裁决。

## Portable host setup

For a new computer, run `bootstrap/install.sh`, then read `policies/shared-behavior.md`, `policies/agent-ownership.md`, and `adapters/STARTUP.md`. The repository is the canonical portable source; credentials, browser sessions, connector logins, worktrees, caches, and absolute host paths stay local.
