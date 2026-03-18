# GeneralAITeam Workflow Guide

## Quick Start

### 1. Start a new project
Copy this template to your project directory, then customize:
- `CLAUDE.md` - Add your project-specific coding standards
- `tasks/PROJECT_STATE.md` - Fill in project name and description

### 2. Plan the work
```
/architect "Your requirement description here"
```
The architect will:
- Register as a staff member (create identity in `staff/`)
- Analyze the requirement
- Decompose into tasks
- Create task files in `tasks/`
- Update `PROJECT_STATE.md`
- Write work summary before signing off

### 3. Implement tasks
Start a **new Claude session** for each task:
```
/engineer task-001
```
The engineer will:
- Register as a staff member with a unique nickname
- Read the task file and create a feature branch
- Implement the requirements
- Commit and mark for review
- Write work summary for handoff

### 4. Review completed work
```
/reviewer task-001
```
The reviewer will:
- Register as a staff member
- Read the engineer's work summary (not just the diff)
- Check the code against requirements
- Write review comments in the task file
- Mark as `approved` or `changes_requested`

### 5. Merge approved work
```
/merge-coordinator task-001
```
The coordinator will:
- Register as a staff member
- Merge the feature branch to develop
- Resolve any conflicts
- Update project state

### 6. Check progress
```
/architect "status"
```

## Staff System

### How it works
Every AI session creates a unique identity (2-5 character Chinese nickname) and registers in the `staff/` folder. This provides:

- **Traceability**: Every action is signed, you know who did what
- **Handoff**: When a new employee takes over, they read the previous employee's work summary
- **Debugging**: If something went wrong, you can trace back to the specific session

### Staff folder structure
```
staff/
├── 云舟/                    ← An architect session
│   ├── identity.md          ← Who they are, what role
│   ├── work-summary.md      ← Structured summary (KEY handoff document)
│   ├── conversation.html    ← Full conversation log (archive)
│   └── conversation.md      ← Full conversation log (archive)
│   └── conversation_denoised.md      ← Denoised conversation log
├── 铁锤/                    ← An engineer session
│   ├── identity.md
│   ├── work-summary.md
│   ├── conversation.html
│   └── conversation.md
│   └── conversation_denoised.md
└── ...
```

### What to use for handoff
```
work-summary.md             ← READ THIS FIRST (concise, structured, actionable)
conversation_denoised.md    ← Only if work-summary lacks specific details (verbose, noisy)
conversation.md             ← Only if conversation_denoised lacks specific details (verbose, noisy)
```

### Conversation log export
Conversation logs are exported using `claude-code-log` (https://github.com/daaain/claude-code-log).
This tool converts Claude Code's internal JSONL transcripts into readable HTML/MD format.

Note: Full export may need to be run manually after the session ends, since the
transcript file may still be locked during the session. The employee will note
this in their work-summary if manual export is needed.

## Key Principles

### Why separate sessions?
Each AI session is like a new employee with limited memory. By using separate sessions:
- Each session has a focused, clean context
- No risk of context overflow causing information loss
- Tasks can be parallelized

### Why work summaries instead of raw logs?
Raw conversation logs are 80%+ noise (tool calls, file reads, intermediate output).
Work summaries are structured, concise, and contain only actionable information.
Full logs are kept as archival backup for when you need to dig deeper.

### Why strict boundaries?
Engineers working in isolation might accidentally break other modules.
Boundaries prevent this by explicitly defining what's off-limits.

### Why interfaces first?
Defining interfaces before implementation means:
- Engineers can work in parallel without coordination
- Modules will connect correctly when merged
- Changes to one module don't cascade to others

## Customization

### For Unity Projects
Add to `CLAUDE.md`:
```markdown
## Unity Specific Rules
- Use _camelCase for private fields
- Inherit SingletonMono<T> for managers
- Use UniTask instead of coroutines
- No GC Alloc in Update loops
```

### For Web Projects
Add to `CLAUDE.md`:
```markdown
## Web Specific Rules
- Use TypeScript strict mode
- Components follow atomic design pattern
- API follows RESTful conventions
```

### For any other project type
Customize `CLAUDE.md` with your specific tech stack, conventions, and rules.

## 对话记录管理

项目使用 `claude-code-log` 将 Claude Code 的 JSONL 对话记录转为可读的 MD/HTML 格式，并通过降噪脚本去除噪音，便于员工交接和归档。

### 导出会话记录

使用 `tools/export_conversation.py` 导出会话：

**列出可用会话：**
```bash
python tools/export_conversation.py --list
```

**导出指定会话到员工目录：**
```bash
python tools/export_conversation.py --session <session-id> --staff <昵称>
```

**导出最新会话：**
```bash
python tools/export_conversation.py --latest --staff <昵称>
```

**导出并自动降噪：**
```bash
python tools/export_conversation.py --session <session-id> --staff <昵称> --denoise
```

**指定项目路径：**
```bash
python tools/export_conversation.py --list --project /path/to/project
```

导出结果保存在 `staff/<昵称>/` 目录下：
- `conversation.md` — Markdown 格式（可降噪）
- `conversation.html` — HTML 格式（完整归档）

### 降噪处理

导出的 MD 文件包含大量工具调用细节（Read、Glob、Grep 等），占原文 60%+ 内容。使用 `tools/denoise_md.py` 去除噪音，保留核心对话内容。

**基本用法：**
```bash
python tools/denoise_md.py input.md
```
输出文件默认为 `{原文件名}_denoised.md`。

**指定输出路径：**
```bash
python tools/denoise_md.py input.md -o output.md
```

**保留的内容：**
- 用户输入消息（`### 🤷 User:` / `### 🤷 Command`）
- AI 文字回复（`### 🤖 Assistant:` 中的 blockquote）
- Write 工具的文件内容（`#### ✍️  Write`）
- Edit 工具的 diff（`#### ✏️  Edit`）
- Bash 工具的命令和输出（`#### 💻 Bash:`）
- 会话标题（`## 📋 Session`）
- Task 子代理标题（仅标题行，不含详情）

**去除的内容：**
- Read / Glob / Grep / WebSearch / WebFetch 工具调用及结果
- Thinking 内容（折叠块和独立段落）
- 系统消息（System Info / Warning / Error / Hook）
- Todo List
- 生成注释行

### 留痕策略

项目采用三层留痕方案，确保对话记录既有完整归档，又有高可读性的精简版本，同时支持 AI 自主总结关键信息。

#### 三层留痕方案

| 层级 | 内容 | 生成方式 | 用途 |
|------|------|----------|------|
| 第一层 | 原始对话记录 | `claude-code-log` 导出，自动生成 | 完整归档，事后追溯 |
| 第二层 | 降噪后的记录 | `denoise_md.py` 脚本处理 | 去除工具噪音，保留核心对话 |
| 第三层 | AI 工作总结 | AI 员工撰写 `work-summary.md` | 结构化交接，最高可读性 |

#### 推荐做法

- **每次对话结束** → 自动执行导出 + 降噪（第一层 + 第二层，可通过 hook 实现自动化）
- **任务做一半要交接** → AI 主动写工作总结（第三层，此时上下文还在，总结质量最高）
- **用户明确要求时** → AI 写工作总结
- **事后追溯** → 查看原始记录（第一层）或降噪记录（第二层）

#### 自动化：Hook 自动留痕

项目支持通过 Claude Code 的 **Stop hook** 在每次 AI 完成回复时自动导出并降噪对话记录。脚本内置去重逻辑（默认 5 分钟间隔），不会造成性能问题。

**工作原理：**
1. Claude Code 的 `Stop` 事件在 AI 完成每次回复时触发
2. `tools/session-end-log.py` 被自动调用
3. 脚本读取 `staffList.json` 找到所有 `status=active` 的员工
4. 对每位活跃员工调用 `export_conversation.py --latest --staff <name> --denoise`
5. 去重机制：同一员工 5 分钟内不会重复导出

**安装 hook（推荐通过 setup）：**
```bash
python tools/setup.py
```
setup 会自动安装 hook。也可以单独安装：
```bash
python tools/setup_steps/05_install_hooks.py
```

**卸载 hook：**
```bash
python tools/setup_steps/05_install_hooks.py --uninstall
```

**手动运行自动留痕脚本：**
```bash
python tools/session-end-log.py [--project <path>]
```

**退出码说明：**

| 退出码 | 含义 |
|--------|------|
| 0 | 成功导出，或已跳过（去重） |
| 1 | 无活跃员工 |
| 2 | 导出失败 |

**手动配置 hook（如不使用 setup）：**

在 `.claude/settings.json` 中添加：
```json
{
  "hooks": {
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "python \"$CLAUDE_PROJECT_DIR/tools/session-end-log.py\" --project \"$CLAUDE_PROJECT_DIR\"",
            "timeout": 120
          }
        ]
      }
    ]
  }
}
```

> **注意**：Hook 配置是可选的。不启用 hook 时，仍可手动运行 `session-end-log.py` 或直接使用 `export_conversation.py`。

### 完整交接流程

员工交接遵循以下标准流程：

1. **注册身份** — 新员工使用 `register-staff.py` 注册
   ```bash
   python tools/register-staff.py --name "昵称" --role engineer --task "任务描述" --motto "个性签名"
   ```

2. **执行工作** — 在 feature 分支上完成任务，签名提交

3. **导出对话** — 会话结束后导出对话记录
   ```bash
   python tools/export_conversation.py --latest --staff <昵称>
   ```

4. **降噪处理** — 对导出的 MD 进行降噪（或导出时加 `--denoise`）
   ```bash
   python tools/denoise_md.py staff/<昵称>/conversation.md
   ```

5. **归档交接** — 员工目录中的文件结构：
   ```
   staff/<昵称>/
   ├── identity.md              ← 身份信息
   ├── work-summary.md          ← 工作总结（交接首选）
   ├── conversation.md          ← 完整对话记录
   ├── conversation.html        ← HTML 归档
   └── conversation_denoised.md ← 降噪后的对话（可读性更好）
   ```

6. **交接阅读顺序**：
   - 先读 `work-summary.md`（结构化、简洁）
   - 需要细节时读 `conversation_denoised.md`（降噪后的对话）
   - 最后才看 `conversation.md`（原始完整记录）

### 命令速查

| 操作 | 命令 |
|------|------|
| 注册员工 | `python tools/register-staff.py --name "昵称" --role <角色> --task "描述" --motto "签名"` |
| 更新员工状态 | `python tools/register-staff.py --name "昵称" --update-status completed` |
| 列出会话 | `python tools/export_conversation.py --list` |
| 导出指定会话 | `python tools/export_conversation.py --session <id> --staff <昵称>` |
| 导出最新会话 | `python tools/export_conversation.py --latest --staff <昵称>` |
| 导出并降噪 | `python tools/export_conversation.py --latest --staff <昵称> --denoise` |
| 降噪 MD 文件 | `python tools/denoise_md.py <input.md> [-o <output.md>]` |
| 自动留痕（手动触发） | `python tools/session-end-log.py [--project <path>]` |
| 安装 hook | `python tools/setup_steps/05_install_hooks.py [--project <path>]` |
| 卸载 hook | `python tools/setup_steps/05_install_hooks.py --uninstall` |
| 运行降噪测试 | `python tools/test_denoise.py` |
