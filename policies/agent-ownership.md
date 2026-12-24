# pi / zcode 任务分工表（owner 表）

> 状态：**v0.4**（2026-11-07 新增「派活触发规则」一节并固化 3 个实战型子代理；v0.3 同日加「模型档位」行；v0.2 增补「交接协议」与「委派卡片模板」；v0.1 于 2026-10-25 由 zcode 依据两侧配置证据起草，分工归口仍待用户逐项拍板）。
> 依据：Anthropic 多智能体原则——按"独立上下文可丢弃的并行任务"分配子智能体；按工具独占性分配 agent，避免同一任务两边重复做（电话游戏）。
> 用法：新任务类型出现时先查本表归口；表未覆盖的默认任选，事后补记。

## 独占能力（只有这个 agent 能干）

| 能力 | 归属 | 依据 |
|---|---|---|
| 内置浏览器 / browser-use 操作网页 | zcode | iab 后端仅在 zcode |
| docx/pdf/pptx/xlsx 四类文档查看与读写 | zcode | documents/pdf/presentations/spreadsheets 插件 |
| 定时任务（Cron）与后台常驻 | zcode | CronCreate/后台任务机制 |
| 动态工作流编排（多子 agent 并发） | zcode | CreateWorkflow |
| JMS/Multica 17 个领域技能（页面开发、评审、测试编排等） | pi | 技能全在 pi skills 目录 |
| ones 工单 MCP、xhs-mcp 小红书 | pi | mcp.json 服务器归属 |
| hermes-memory / projects-memory 会话记忆 | pi | pi 扩展生态 |
| pi-subagents（reviewer/researcher/scout 等模板） | pi | pi-subagents 包 |

## 任务归口（按任务类型）

| 任务类型 | 默认 owner | 说明 |
|---|---|---|
| 日常编码（JMS/Multica 各仓） | pi | 技能主场；zcode 仅在用户直接在 zcode 会话指名时接手 |
| 浏览网页 / 抓取页面信息 / 网页验证 | zcode | iab 独占 |
| 看/改 Word、PDF、PPT、Excel 文件 | zcode | 查看器独占 |
| 定时巡检、自动化、周报/整理类后台任务 | zcode | Cron 独占 |
| 飞书文档读写 | pi（默认）| feishu-doc-helper + lark-cli 登录态在 pi；zcode 侧有 lark-cli 技能可兜底 |
| Obsidian 定时整理与每周复盘 | zcode | CLAUDE.md 明确指定 |
| Obsidian 会话内即时写入 | 谁在会话谁写 | 按记忆指南规则 |
| 接续上次任务 | 上次做的人接 | 先查交接文件/记忆/Git 状态，不换手重做 |
| 通用问答、临时文件操作 | 任选 | 事后不必补记 |

## 派活触发规则（v0.4 新增，源自 2026-11-07 子代理使用审计）

满足任一条即应考虑派子代理，而不是主会话 inline 硬扛：

1. **并行可独立**：≥3 路互不依赖的实测/检查/测试（如 UI 多域质检、多角度分测）→ Agent 并发或动态工作流 fan-out；子代理按「模型档位」行配低档。
2. **读多写少**：大范围侦察（预计 >10 文件或 >5 轮搜索）→ 派只读 agent（Explore / adversarial-reviewer），结论回传，不占主会话上下文。
3. **变更后复核**：配置/脚本/代码改动落地后 → 派 adversarial-reviewer 做对抗性复核（变更执行与验收分离）。

zcode 侧实战型子代理（2026-11-07 固化自真实用例）：`ui-probe`（IAB 页面实测）、`angle-tester`（分角度测试）、`adversarial-reviewer`（对抗/只读审查）。调用时按「委派卡片模板」给足五要素；零使用的旧规划类定义已封存于 `~/.agents/backup/agents-unused-20261107/`，需要时移回 `~/.zcode/agents/` 即可。

## 交接协议（v0.2 新增，源自掘金《Super-agent 设计与工程实践》对齐）

- **三环节确认**：跨 agent/跨会话交接产物时，「文件已写入、引用已传递、对方可读到」是三个独立环节，必须分别确认——只做到前一个不算交接完成。
- **失败公约**：任务被打回、依赖变化或权限不足时——失败原因与证据留在原任务/原会话记录；上游结论变化时重新检查受影响的下游工作；缺权限先报告阻塞，不擅自扩权。
- 产物落点：报告类进 Obsidian 库或任务文件；代码变更进 Git/PR；复核结论写回发起处；所有链接必须可点开验证。

## 委派卡片模板（给 pi-subagents / zcode 子 agent 派活用）

| 要素 | 说明 |
|---|---|
| 目标 | 一句话说清要什么 |
| 输入材料 | 文件路径、链接、前置结论（含基线 commit/分支） |
| 允许范围 | 可改哪些文件、可执行哪些动作（如：可提 PR，不合并不发布） |
| 验收要求 | 判定点/检查项，能独立核对 |
| 交付物 | 摘要 + 实际执行的命令与结果 + 产出链接；未验证项必须写明 |
| 模型档位 | 子代理按任务性质配模型：探索/搜索/整理类用低档或 Flash 档，难点攻坚才用高档；主会话保持高档（「主强子弱」惯例，源自小红书 182 赞 zcode workflow 帖） |

## 维护

- 本表改动视为 agent 生态变更，记入 `~/.agents/evals/change-log.md`。
- 用户对任何归口有不同意见，直接改表并在 change-log 记一行。
