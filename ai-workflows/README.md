# Markmap 与 Obsidian–Claudian 学习工作流

把 Markdown 大纲转成可交互的思维导图（HTML / SVG / PNG），并提供一套 Obsidian + Claudian 学习库的目录约定、AI 整理规范和 PDF 透明签名工具。

## 目录

- `scripts/render.mjs` — Markmap 渲染入口，输出到 `vault/20-Exports/`
- `scripts/inspect-electron.mjs` — Electron 应用调试辅助
- `tools/package.json` / `package-lock.json` — 锁定 `@markmap/cli@1.1.1`
- `tools/pdf_signature.py` — 把透明 PNG 手写签名按原比例插入 PDF 的指定坐标
- `vault/` — 学习库约定：`CLAUDE.md`、`.claude/commands/mindmap.md`、`90-Templates/课程资料整理规范.md`
- `Generate-Mindmap.cmd` / `Open-Study-Vault.cmd` — Windows 启动器

## 安装

1. Node.js ≥ 22（`node` 在 PATH 中，或通过环境变量 `NODE_EXE` 指定）。
2. 安装 Markmap 依赖：

   ```bash
   npm ci --prefix tools
   ```

   不需要全局安装 Markmap。
3. （可选）Obsidian 1.15.1，以及 [YishenTu/claudian](https://github.com/YishenTu/claudian/releases) 插件（放入 `vault/.obsidian/plugins/realclaudian/`）。
4. 路径占位符按主 README 的「配置」一节替换。

## 马上使用 Markmap

1. 双击 `Generate-Mindmap.cmd`，或在终端运行：

   ```bash
   node "<WORKSPACE>/ai-workflows/scripts/render.mjs" "<你的 Markdown 文件>" --open
   ```

2. 加 `--open` 会在默认浏览器打开 HTML；不加则只导出。
3. 输出位于 `vault/20-Exports/`；同名结果自动加数字后缀，不覆盖旧导出。

渲染器只负责把大纲转成导图；资料提取和知识整理由当前 AI 会话或 Claudian 完成。

## Obsidian 与 Claudian

- 学习库位于 `vault/`；`Open-Study-Vault.cmd` 使用独立的 `obsidian-profile` 目录启动 Obsidian，不改写已有笔记库列表。
- 在 vault 内可用 `/mindmap 00-Inbox/<原文>.md` 调用已安装的资料整理命令，也可以直接让 AI 读取指定资料并按 [课程资料整理规范](vault/90-Templates/课程资料整理规范.md) 整理。
- `vault/CLAUDE.md` 规定原文保护、来源核对与不自动外发等约定。
- Claudian 复用本机 Claude Code CLI 的登录状态与模型配置，不额外保存凭证。

## 日常资料流程

1. 将原件或原文副本放入 `00-Inbox/`。
2. 让 AI 按整理规范整理到 `10-Mindmaps/`。
3. 核对来源、定义、模型假设、公式和适用条件。
4. 调用生成器，得到 `20-Exports/` 下的 HTML / SVG / PNG。

扫描版 PDF 的 OCR 不是 Markmap 的功能，需另行处理。

## PDF 手写签名

`tools/pdf_signature.py` 的用法见主 README 与 `AGENTS.md`「PDF 手写签名」一节。依赖 PyMuPDF（`pip install pymupdf`）。

## 版本与依赖

- Markmap 固定 `@markmap/cli@1.1.1`，清单与锁文件在 `tools/`。
- 下载包、`node_modules`、Obsidian 配置、Claudian 会话与私有设置均已列入本目录 `.gitignore`。
