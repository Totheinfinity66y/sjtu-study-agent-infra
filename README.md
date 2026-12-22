# SJTU Study Agent Infra

![Agents](https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Cherry%20Studio-6B4FBB)
![Platform](https://img.shields.io/badge/platform-Windows%2011-0078D6?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Node](https://img.shields.io/badge/Node.js-%E2%89%A522-339933?logo=node.js&logoColor=white)
![Canvas](https://img.shields.io/badge/SJTU-Canvas%20LMS-E2231A)
![Last commit](https://img.shields.io/github/last-commit/Totheinfinity66y/sjtu-study-agent-infra)
![Stars](https://img.shields.io/github/stars/Totheinfinity66y/sjtu-study-agent-infra?style=flat&label=stars)

> 由本人亲手配置、在交大学习生活中真正跑起来的 **AGENTS 基础设施**：把「查作业、下课件、整资料、做实验图、交作业」交给 AI Agent 按固定规则完成。

这不是一份玩具模板。它来自一个真实运行了一个学期的大学课程资料库（Bachelor3）：`AGENTS.md` 是单一权威入口，配合 skills、编辑器规则和少量本地脚本，让 Claude Code / Cursor / Codex / Cherry Studio 等不同 Agent 在同一套工作区里**知道该做什么、不该做什么、做完怎么验证**。

## English Overview

**SJTU Study Agent Infra** is a personally configured, real-world AGENTS infrastructure for managing university coursework at Shanghai Jiao Tong University. `AGENTS.md` is the single source of truth; skills, editor rules and small local scripts teach AI agents (Claude Code, Cursor, Codex, Cherry Studio) how to check deadlines, archive slides, inspect grades, submit assignments on Canvas — always with human confirmation and Canvas read-back — and turn lecture material into mind maps, Prism figures and signed PDFs.

- **Guarded assignment submission** — restate course / assignment / files / due date, get explicit confirmation, upload, then read back from Canvas.
- **Read-only by default** — DDL briefs and file scans never write to disk; missing results distinguish network, auth and empty states.
- **No-overwrite downloads** — temp file + size check + atomic publish into a week-based archive layout.
- **One rule set, many agents** — shared by Claude Code skills, Cursor rules, Codex-style docs and a Cherry Studio prompt.
- **Portable** — every local path is a placeholder (`<WORKSPACE>`, `<OPENCLAW_SJTU>`, `<SJTU_PYTHON>`, `<OBSIDIAN_EXE>`) or an environment variable; see [配置](#配置).

## 它解决什么问题

大学一学期往往有 8–10 门课、几十份课件、十几个不同格式的作业和不断变化的 DDL。人肉管理的问题是：

- **信息分散**：课件、作业说明、附件、DDL 散落在 Canvas 不同页面，容易漏交。
- **重复劳动**：每周都要手动检查有没有新课件、要不要下载、该放哪个目录。
- **Agent 不可控**：直接让 AI 操作 Canvas，容易误提交、覆盖文件、编造"已完成"。
- **换工具就重来**：Claude、Cursor、Codex 各有一套规则，每次都要重新解释工作区。

这套基础设施把上面的东西固化成 Agent 可执行的规则：

| 场景 | 你能说什么 | Agent 会做什么 |
| --- | --- | --- |
| **作业提交** | "帮我提交生统第三次作业" | 先核对课程 / 作业 / 文件 / 截止时间并复述给你确认 → 上传 → **回读 Canvas** 验证提交状态 |
| **DDL 巡检** | "这周有什么要交的" | 只读扫描全部课程，按 UTC+8 列出待交与已交 |
| **课件归档** | "看看有没有新课件" / "下载并归档" | 只读扫描列出候选 → 确认后增量下载 → 临时文件校验 → 原子发布到 `slides/Week_NN/`，绝不覆盖已有文件 |
| **成绩与状态** | "查一下这门课的成绩" | 读取课程成绩、作业分值和提交状态，给出计算分析 |
| **课程资料整理** | "把这章讲稿整理成导图" | 按 `vault/CLAUDE.md` 约定提取知识点 → 生成 Markdown 大纲 → Markmap 导出 HTML/SVG/PNG |
| **实验数据出图** | "把这批数据用 Prism 批量画图" | 驱动本机 GraphPad Prism 8 CLI：写 `.pzc` 脚本、灌数据、导出图表与统计表 |
| **notebook 结对** | "帮我运行这个 marimo cell" | 发现运行中的 marimo server、执行代码、回读输出 |
| **PDF 签名** | "把签名插到这份 PDF 右下角" | 用 PyMuPDF 按原比例插入透明 PNG，另存为新 PDF，不修改原件 |

## 为什么好用

- **提交作业有安全护栏。** 任何向 Canvas 提交的动作都必须先向你复述对象并得到逐次确认；提交后必须回读服务器状态，不以"调用没报错"为准。这是整套设计里最重要的一条铁律。
- **只读就是真的只读。** 巡检模式强制 `--no-download`，不落盘、不下载、不改写任何文件；空结果必须区分网络失败、认证失败和真的没有作业。
- **不覆盖、不丢失。** 下载走临时文件 + 校验 + 原子改名；冲突时保留两份并报告；批量移动/删除前先列清单等确认。
- **一个入口，多个 Agent 复用。** `AGENTS.md` 是权威；`.agents/skills/` 同时被 Claude Code 识别，`.cursor/` 给 Cursor，`.skills/` 与 `.cherry-agent-prompt.md` 覆盖其他工具。换 Agent 不用重写规则。
- **规则与工具分离。** 规则和 skill 在本仓库；Canvas 交互脚本复用了公开的上游工具仓库 [xhh678876/openclaw-sjtu](https://github.com/xhh678876/openclaw-sjtu)；两者各自独立版本管理。
- **可迁移。** 所有个人目录都已替换为占位符，按文末「配置」改几个路径和环境变量即可搭出自己的版本。

## 仓库结构

```text
.
├── AGENTS.md                     # 工作区操作手册（当前权威入口）
├── agent.md                      # 旧版手册（已废弃，仅作历史参考）
├── architecture.md               # 课程目录规范与增量下载架构
├── .cherry-agent-prompt.md       # Cherry Studio 系统提示词
├── canvas.cmd                    # Canvas 管理脚本 Windows 启动器（环境变量可配）
├── skills-lock.json              # 第三方 skill 版本锁定
├── .agents/skills/
│   ├── canvas-operations/        # Canvas 只读巡检 / 下载归档 / 提交确认与回读
│   ├── prism-automation/         # GraphPad Prism 8 脚本化技能
│   ├── marimo-pair/              # marimo notebook 结对（第三方）
│   └── retro-marimo-pair/        # marimo-pair 会话复盘（第三方）
├── .claude/settings.local.json   # Claude Code 权限设置
├── .cursor/                      # Cursor 规则与技能（旧版，保留参考）
├── .skills/                      # 旧版 Codex 风格技能文档
└── ai-workflows/                 # Markmap + Obsidian–Claudian 学习工作流
    ├── scripts/                  # render.mjs 等
    ├── tools/                    # pdf_signature.py、@markmap/cli 锁文件
    └── vault/                    # 学习库约定与整理模板
```

> 本地使用时 `.claude/skills/` 是指向 `.agents/skills/` 的符号链接，仓库中未重复收录。

## 快速开始

1. **准备目录**：把本仓库放进你的课程资料库根目录 `<WORKSPACE>`（或任选一个目录作为工作区）。
2. **接入 Canvas 工具**：把 [openclaw-sjtu](https://github.com/xhh678876/openclaw-sjtu) 克隆到 `<OPENCLAW_SJTU>`（默认 `<WORKSPACE>/openclaw-sjtu`），按它的说明生成 `config.json` 并配置 Canvas API Token。
3. **按文末「配置」** 替换占位符、设置环境变量。
4. **告诉 Agent 先读 `AGENTS.md`**：无论用 Claude Code、Cursor 还是其他支持 skills 的工具，开场一句"先读 AGENTS.md"即可进入工作流。
5. 从最小场景开始：先说"看看这周有什么要交的"（只读），熟悉后再用"下载并归档课件"，最后再启用提交类操作。

## 设计原则

1. **外部写操作必须人工确认**——提交作业前复述对象、等待确认，提交后回读验证。
2. **只读模式零写入**——扫描输出只列候选，不假装已经下载。
3. **失败就报失败**——网络失败、认证失败、解析失败分开报告，不确定的状态标"待核对"。
4. **凭证只写路径**——配置文件和私用素材放在被忽略的路径，文档与日志不出现密钥值。
5. **先复用再新建**——已有 skill 和脚本优先，写新代码要说明理由。

## 配置

仓库内的文档统一使用以下占位符与环境变量，复制到本地后按你的环境替换即可。

### 文档占位符

| 占位符 | 含义 | 示例 / 默认值 |
| --- | --- | --- |
| `<WORKSPACE>` | 你的课程资料库根目录，本仓库内容放在该目录下 | 例如 `D:\MyCourses` 或 `~/university` |
| `<OPENCLAW_SJTU>` | `openclaw-sjtu` 工具仓库的克隆位置 | 默认 `<WORKSPACE>\openclaw-sjtu` |
| `<SJTU_PYTHON>` | 装有 `requests`（以及 `pymupdf`）的 Python 解释器 | 例如 Conda 环境 `sjtu` 的 `python.exe` |
| `<OBSIDIAN_EXE>` | Obsidian 可执行文件路径 | 默认 `%LOCALAPPDATA%\Programs\Obsidian\Obsidian.exe` |

### 环境变量

| 变量 | 用于 | 默认值 |
| --- | --- | --- |
| `CANVAS_PYTHON` | `canvas.cmd` 调用的 Python | `python`（PATH 中） |
| `OPENCLAW_SJTU` | `canvas.cmd` 使用的工具仓库路径 | `.\openclaw-sjtu`（相对仓库根） |
| `NODE_EXE` | `ai-workflows/Generate-Mindmap.cmd` | `node`（需要 Node.js ≥ 22） |
| `OBSIDIAN_EXE` | `ai-workflows/Open-Study-Vault.cmd` | `%LOCALAPPDATA%\Programs\Obsidian\Obsidian.exe` |
| `PRISM_EXE` | `prism-automation` 技能查找 `prism.exe` | 依次尝试常见安装路径 |
| `PRISM_MSI` | `fetch_official_templates.py` 提取官方模板库所用的 Prism 安装包 | 无，需显式指定 |

在 Windows 上可在「系统环境变量」或当前终端设置，例如：

```powershell
$env:CANVAS_PYTHON = 'C:\Users\<you>\.conda\envs\sjtu\python.exe'
$env:OPENCLAW_SJTU = 'D:\MyCourses\openclaw-sjtu'
```

### Python 依赖

```bash
# 在 <SJTU_PYTHON> 对应的环境中
pip install requests pymupdf
```

### 工具仓库与凭证文件

- 克隆并配置 `openclaw-sjtu` 后，它会在自身根目录读取 `config.json`（Canvas 的 `base_url` 与 API Token 等）。该文件已在 `.gitignore` 中，请勿提交。
- `canvas-operations` 技能中的命令直接使用 `<SJTU_PYTHON>` 和 `<OPENCLAW_SJTU>`；按你的实际路径替换后即可运行。
- 若使用 `prism-automation`，用 `PRISM_EXE` 指向你的 `prism.exe`；官方模板库可用 `python scripts/fetch_official_templates.py --msi <InstallPrism9.msi>` 或 `--from-dir` 自行提取（模板二进制未随仓库分发）。
- 若使用 Markmap 工作流，先运行 `npm ci --prefix ai-workflows/tools` 安装依赖。
- PDF 手写签名需要自备透明 PNG 放在 `<WORKSPACE>/secrets/` 下，并调整 `AGENTS.md` 中的文件名与坐标。

## 许可

- `marimo-pair`、`retro-marimo-pair` 来自 [marimo-team/marimo-pair](https://github.com/marimo-team/marimo-pair)，遵循其原许可。
- 其余文件为个人学习工作流配置，未声明许可证。
