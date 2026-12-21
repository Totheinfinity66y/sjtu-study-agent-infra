# AGENTS.md

适用根目录：`<WORKSPACE>`。这是对现有 AGENTS.md 的推荐整合稿；先审阅，再决定是否替换现有操作手册。

## 工作边界

- 以本文件、用户本轮指令和 [architecture.md](architecture.md) 作为资料库流程说明。除本文件明确指派的 `canvas-operations` skill 外，不要依赖旧的 `agent.md`、`.skills/`、`.cursor/` 或项目内部 skill 来决定当前对话怎么做。
- 两个 `openclaw-sjtu` 均为独立 Git 仓库；父仓库禁止跟踪或提交其内部内容。
- 保留用户已有文件和未提交改动。批量移动、删除、改名前先给出准确清单并等待确认；下载流程不得覆盖已有文件。
- 对于涉及学号和学生姓名的作业，一律使用‘’郭佳熹‘’ & ‘’524080910034‘’.

## 子会话与子代理

- 本环境中，“子代理（subagent）”指用 `Agent` 工具启动的进程内代理（含 Explore、general-purpose、fork），“子会话（subsession）”指用 `spawn_session` 创建的独立会话，两者不是一回事。
- 只要用户提到可以开 subsession（例如“开个子会话”“另开一个 session”“并行开几个会话”），一律用 `spawn_session`，不要用 `Agent` 工具。
- 用户说“子代理”时，也按 subsession 理解；只有用户点名要用 `Agent` 工具时才使用它。
- 创建子会话时按用途选择参数：同一任务的协作者，省略 `isolated` 和 `besideCaller`，并设 `reporting: "final"`；与当前任务无关的独立工作，设 `isolated: true`、`reporting: "none"`；交接给后续会话，设 `besideCaller: true`、`reporting: "none"`。除非用户要求，不设 `useWorktree`。

## Canvas 操作

- 统一通过 skill `canvas-operations` 执行，入口：`.agents/skills/canvas-operations/SKILL.md`。
- 调用情形：查询课程/作业/成绩、只读巡检、增量下载课件、提交作业、回读提交结果。
- 作业提交是外部写操作：每次提交前必须向用户复述对象并取得明确确认；未确认时只允许只读。
- 连通性判断、脚本路径、下载与归档规则、提交回读步骤均以该 skill 为准，不在本文件重复。

## 凭证与 Git

- 不输出、记录或提交 Token、Cookie、密码、Authorization header；引用凭证文件时只写路径。
- 保持 `config.json`、`.env*`、`auth.json`、`token.json` 等处于 Git 忽略状态。只提交脱敏示例配置。
- Git 操作按仓库逐一进行。避免 `git add -A`；提交前检查状态、暂存差异、忽略规则与 secret 扫描结果。
- 不把课件下载结果与脚本源码混在一个提交里。关键脚本、skill 说明、脱敏配置样例和架构文档需要由其所属仓库 Git 跟踪。

## 运行环境

- Python 网络脚本使用 `<SJTU_PYTHON>`；先核对 Python 与 `requests`，不得默认使用 base 环境或自行安装依赖。
- 每次脚本改动后，执行最小只读扫描，并验证下载路径/无覆盖行为；依赖变化需先核对声明文件和实际环境。
- 不确定或未实测的状态标记为“待核对”，不要声称下载或提交成功，除非检查磁盘文件或 Canvas 回读。

## PDF 手写签名

- 私用签名素材为 `secrets/郭佳熹-手写签名.png`，含原始透明通道。`secrets/` 已被 Git 忽略。
- 插入工具为 [pdf_signature.py](ai-workflows/tools/pdf_signature.py)，使用 `sjtu` Conda 环境中的 PyMuPDF。先核对解释器和 `pymupdf` 版本。
- 从工作区根目录运行。坐标以页面可见左上角为原点，单位为 PDF 点，向右、向下递增。页码从 1 开始，省略 `--page` 时使用末页。下面的坐标适用于 A4 页面右下方的一处示例签名区，实际坐标按待签 PDF 的留白调整。工具按原比例插入透明 PNG，并另存为新 PDF。

```powershell
$sjtuPython = '<SJTU_PYTHON>'
& $sjtuPython -c "import pymupdf; print(pymupdf.__version__)"
& $sjtuPython '.\ai-workflows\tools\pdf_signature.py' '.\待签署.pdf' '.\secrets\郭佳熹-手写签名.png' '.\已签署.pdf' --page 1 --x 408 --y 720 --width 97
```

- 打开生成的 PDF，核对签名所在页、清晰度和留白，确认签名与正文、日期没有重叠。
