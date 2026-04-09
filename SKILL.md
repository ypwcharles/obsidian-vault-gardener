---
name: obsidian-vault-gardener
description: Systematically organize and maintain an Obsidian vault into a structured, networked knowledge base using classification/taxonomy, MOCs (index notes), consistent naming and properties, and high-signal bidirectional wikilinks. Use when the user asks to 整理/分类/梳理/重构 Obsidian 知识库、建立双向链接、创建索引/MOC、处理孤儿笔记/断链/重复笔记、统一命名与属性、或需要生成 vault 审计报告与整理计划。
---

# Obsidian Vault Gardener（知识库园丁）

## Overview

为 Obsidian vault 提供“审计 → 分类 → 建索引 → 建双向链接 → 重构 → 维护”的可重复流程，并附带脚本与模板，帮助把散乱笔记整理成结构化的网状知识库。

## Quick start（怎么用）

### 1) 触发技能（在对话里直接说）

在 Codex 里直接点名或描述任务即可触发，例如：
- “`$obsidian-vault-gardener` 请先审计我的 vault：`/path/to/vault`，然后给我一个 3 批次可回滚的整理计划”
- “帮我把 `Knowledge_Base/00_Index/Home.md` 做成真正的 Home（含各领域入口 MOC），并建立必要的双向链接（不要移动文件）”

### 2) 先跑审计脚本（推荐）

从终端生成报告（Markdown + JSON），再基于报告决定怎么整理：
- `python3 scripts/vault_audit.py --vault "<VAULT_PATH>" --out-md "<REPORT>.md" --out-json "<REPORT>.json"`

提示：如果你在技能目录内运行，也可以用相对路径：`python3 scripts/vault_audit.py ...`

### 3) 让 Codex基于报告执行小步重构

把你希望的约束说清楚（越具体越安全）：
- 是否允许改名/移动文件（建议默认：不移动，只加索引与链接）
- 是否用 Obsidian GUI 批量重命名来自动更新链接
- “每批次最多改 X 个文件”“先处理断链/孤儿/重复哪一类”

## Workflow

### 0) Intake（先问清楚再动手）

在改任何东西之前，收集约束并明确“完成标准”：
- vault 根目录路径、是否用 Git、是否允许批量改名/移动文件
- 主要使用习惯：文件夹优先还是标签/属性优先（或混合）
- 目标形态：PARA / 领域主题树 / Zettelkasten（见 `references/taxonomy-patterns.md`）
- 优先级：先做“结构”还是先做“链接”（建议先结构后链接）
- 语言与命名规范：中英文混用规则、标题大小写、日期格式等

输出一个简短的“整理计划”（分批次、每批可回滚）。

### 1) Audit（先生成全局地图）

优先跑审计脚本，拿到“现状报告”（再决定怎么分层/怎么链接）：
- 运行：`python3 scripts/vault_audit.py --vault "<VAULT_PATH>" --out-md "<REPORT>.md" --out-json "<REPORT>.json"`
- 关注：笔记数量、文件夹分布、热门 hub、孤儿笔记、断链、歧义链接（同名文件）

如果用户只要“快速变好”，就先处理：
- 断链最多的链接目标
- 孤儿笔记（先挂到 1–2 个合适的索引/MOC 下）
- 同名/近似名笔记（先合并或建立别名策略）

### 2) Taxonomy & MOCs（先搭骨架）

做最小可用的骨架，避免一次性大手术：
- 创建顶层索引（Home / Index / Map of Content），并把“领域入口”链接进去
- 为每个领域创建一个 MOC（模板见 `assets/templates/moc.md`）
- 约定一套属性（properties）最小集合（见 `references/linking-quality-bar.md`）
- 把“收件箱/未处理（Inbox）”显式化：新笔记先进 Inbox，定期归档/链接

原则：
- 文件夹负责“粗分层”，链接负责“语义关系”，标签/属性负责“可检索切面”
- MOC 不是目录树复刻；MOC 是“可读的路径 + 关键关系”

### 3) Linking Pass（建立高信号双向链接）

以“上下文链接”为主，避免批量灌链接：
- 从 MOC 出发：把领域内关键笔记挂上去，并在笔记里回链到该 MOC（形成可走的路径）
- 在笔记尾部加一个小节（例如 `## See also`），放 3–8 个最相关链接
- 对于概念型笔记：把“定义/例子/反例/常见误区/相关概念”结构化，并链到相应概念
- 对于项目/主题型笔记：把“目标/决策/里程碑/资源/复盘”结构化，并链到资源与复盘

需要“找可链接对象”时：
- 先用脚本报告里的候选（孤儿笔记建议、hub 列表）
- 再用检索（`rg` / Obsidian 搜索）确认语义匹配后再加链接

### 4) Refactor（小步重构，随时可停）

常见重构动作：
- 合并重复笔记：保留一个主笔记；其余做“软重定向”（只保留一句指向主笔记的链接）
- 拆分过长笔记：按“概念/结论/方法/案例”拆成原子笔记，并在原文放索引链接
- 统一命名：优先“改文件名不改标题”或使用 `aliases`（减少链接断裂风险）

改名/移动文件时的护栏：
- 优先用 Obsidian 自带重命名/移动（会自动更新 wikilinks）
- 如果必须在终端批量改，先做“计划 → 小批次 → 再审计”，并用 `rg` 检查残留断链

### 5) Maintenance（把整理变成例行）

建议例行节奏：
- 每天：Inbox 清零（归档到 MOC + 加 1–3 条关键链接）
- 每周：跑一次审计；处理新增孤儿/断链；更新 1–2 个 MOC
- 每月：复盘 taxonomy 是否需要调整（不要频繁大改结构）

## 协同使用（与现有 Obsidian skills 联动）

把本技能当作“编排器”：负责决策、顺序、质量门槛与回滚策略；把具体输出格式交给对应技能。

### 与 `obsidian-markdown` 联动

- 在任何需要创建/改写 `.md` 笔记时，按 Obsidian Flavored Markdown 规范生成：properties、wikilinks、callouts、embed、别名等。
- 在批量建立双向链接时，优先输出“少而精”的 `## See also`，并确保每个新链接都落在明确的语义关系上（参考 `references/linking-quality-bar.md`）。

### 与 `obsidian-bases` 联动

- 把审计与整理产物做成 `.base` 仪表盘，驱动日常维护（例如：`broken links`、`orphans`、`duplicates`、`inbox`）。
- 在你决定“先修什么”之后，用 Base 的 `filters/groupBy/summaries` 做优先级队列（按 folder/type/status 或按问题规模聚合）。

### 与 `json-canvas` 联动

- 把“骨架（Home → Domain MOC → Sub MOC）”和关键 hub 可视化成 `.canvas`：用于导航与复盘，而不是替代链接本身。
- 需要给用户一个“从哪开始读/整理”的路径时，用 Canvas 做路线图（从 Home 出发，连接到当前最高价值的 10–30 个节点）。

### 常见组合输出（推荐）

- Audit → 产出 `report.md/report.json`（脚本）→ 生成一个 `.base` 看板（持续维护）
- Taxonomy → 创建/更新 MOCs（模板）→ 生成一个 `.canvas` 结构图（可视化导航）

## Bundled Resources

### scripts/
- `scripts/vault_audit.py`：扫描 vault，输出 Markdown/JSON 报告（链接图、孤儿、断链、同名歧义、hub）。

### references/
- `references/taxonomy-patterns.md`：PARA/领域主题/ZK 等落地方案对比与选择建议。
- `references/linking-quality-bar.md`：链接与 MOC 的“质量门槛”（什么值得链、如何写“可被链接”的笔记）。

### assets/
- `assets/templates/moc.md`：MOC 模板（索引笔记骨架）。
- `assets/templates/atomic-note.md`：原子笔记模板（含属性建议与“See also”区）。
