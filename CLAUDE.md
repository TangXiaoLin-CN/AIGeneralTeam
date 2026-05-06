# GeneralAITeam - AI Team Workflow

## First Time Setup
If `TEMPLATE_DEV.md` exists in the project root, this is an uninitialized template copy.
Run `python tools/setup.py` to initialize as a project instance before doing anything else.

## Overview
This project uses a multi-role AI team workflow to manage software development tasks.
Each AI session acts as a specific role (Architect, Engineer, Tester, Reviewer, Merge Coordinator) with clear responsibilities.

## Roles
- **Architect**: Plans, decomposes tasks, designs interfaces, assesses risks
- **Engineer**: Implements a single task on an isolated branch, writes unit tests
- **Tester**: Designs acceptance criteria and test cases, guides human through testing
- **Reviewer**: Reviews code quality, test coverage, and correctness
- **Merge Coordinator**: Handles branch merging and conflict resolution

## Workflow
1. `/architect` - Create task decomposition and plan
2. `/engineer [task-id]` - Implement a specific task on a new branch
3. `/tester [task-id]` - Design test cases and guide human testing (不通过 → 反馈给 Engineer)
4. `/reviewer [task-id]` - Review code and test quality (不通过 → 反馈给 Engineer，并判断是否需要 Tester 重新介入)
5. `/merge-coordinator [task-id]` - Merge approved work

## Task File Convention
- All tasks are stored in `tasks/` directory
- Global state is tracked in `tasks/PROJECT_STATE.md`
- Each task follows the template in `tasks/templates/task-template.md`
- Task status flow: `pending` → `in_progress` → `testing` → `review` → `approved` → `done`
  - From `testing`: Tester 不通过 → `changes_requested` → 回到 Engineer
  - From `review`: Reviewer 不通过 → `changes_requested`（标注 `needs_retest` 决定是否需要重测）→ 回到 Engineer
- Test logs are stored as `tasks/task-XXX-test-log.md`
- Test screenshots are stored in `tests/screenshots/task-XXX/`

## Git Convention
- Main branch: `master` (stable, merged code only) — 注意：本项目代码仓库用 `master`，不是 `main`
- Dev branch: `develop` (integration branch)
- Feature branches: `feature/task-XXX` (one per task)
- Worktrees: `.worktrees/task-XXX/` (isolated working directory per task)
- Commit message format: `[task-XXX] brief description`
- **Git safety rules**: ALL roles MUST read `.claude/skills/_shared/git-safety.md`
- **Parallel work**: Multiple engineers can work simultaneously — each uses a separate worktree

## Standalone 模式：代码仓库操作指南

**本项目使用 `standalone` 模式**：AI 管理仓库和代码仓库是两个独立的 git repo。

### 仓库关系

```
d:\project\MomoMemoryPlugin\                ← 代码仓库（git repo #1）
  ├── src/                                   ← VS Code 插件源码
  ├── MomoMemoryPlugin-backend/              ← .NET 后端
  ├── MomoMemoryPlugin-rider/                ← Rider 插件
  └── GeneralAITeam/                         ← AI 管理仓库（git repo #2，你在这里）
       ├── tasks/                            ← 任务文件
       ├── staff/                            ← 员工信息
       └── docs/                             ← 设计文档
```

- **AI 仓库**（当前仓库）：管理任务文件、设计文档、员工信息、技能配置
- **代码仓库**（父目录）：管理实际代码、分支、worktree

### 关键路径

| 用途 | 路径 |
|------|------|
| 代码仓库根目录 | `d:\project\MomoMemoryPlugin` |
| AI 仓库根目录 | `d:\project\MomoMemoryPlugin\GeneralAITeam` |
| Worktree 工作目录 | `d:\project\MomoMemoryPlugin\.worktrees\task-XXX\` |
| 任务文件 | `d:\project\MomoMemoryPlugin\GeneralAITeam\tasks\task-XXX.md` |
| 代码仓库基础分支 | `develop`（从 `master` 创建） |

### Engineer 的 Worktree 工作流（覆盖默认指令）

Engineer 技能文件中的 "Branch Setup" 部分是为 `embedded` 模式写的。**在本项目中，请用以下流程替代：**

```bash
# 1. 进入代码仓库
cd d:\project\MomoMemoryPlugin

# 2. 确认基础分支
git branch --show-current

# 3. 创建 feature 分支（基于 develop）
git branch feature/task-XXX develop

# 4. 创建隔离 worktree
git worktree add .worktrees/task-XXX feature/task-XXX

# 5. 进入 worktree 工作
cd .worktrees/task-XXX
```

**代码修改和 git 提交**在 worktree 中进行（代码仓库）。
**任务文件更新**（status、Implementation Notes）在 AI 仓库中进行，使用绝对路径。

### Merge Coordinator 注意事项

- 合并操作在**代码仓库**执行：`cd d:\project\MomoMemoryPlugin && git merge ...`
- Worktree 清理在**代码仓库**执行：`git worktree remove .worktrees/task-XXX`
- 合并前的 `git fetch origin develop` 和 `git diff --stat` 都在代码仓库进行
- 任务状态更新（`approved` → `done`）在 AI 仓库进行

### Reviewer / Tester 注意事项

- 代码 diff 查看：`git -C d:\project\MomoMemoryPlugin diff develop...feature/task-XXX`
- 任务文件在 AI 仓库：`d:\project\MomoMemoryPlugin\GeneralAITeam\tasks\task-XXX.md`

## Command Aliases
每个角色都支持简化输入（完整版和简化版共存）：
- `/architect` or `/a` or `/架构`
- `/engineer` or `/e` or `/工程`
- `/tester` or `/t` or `/测试`
- `/reviewer` or `/r` or `/审查`
- `/merge-coordinator` or `/m` or `/合并`

## Project Configuration
- 项目配置: `project.config.json`（AI 仓库模式、关联代码仓库、模板远端等）
- 模板同步: `python tools/sync-template.py --check` 检查更新, `--merge` 执行合并
- 回馈分析: `python tools/diff-from-template.py` 识别可回馈到模板的改进
- 技能同步: `python tools/sync-skills.py` 从 `skills/` 源生成各平台技能文件

## Directory Structure
- `skills/` — 技能源文件（单一真相源，平台无关）
- `.claude/skills/` — Claude Code 技能（由 sync-skills.py 生成）
- `.cursor/rules/` — Cursor 规则（由 sync-skills.py 生成）
- `.codebuddy/rules/` — Codebuddy 规则（由 sync-skills.py 生成）
- `tasks/` — 任务文件
- `staff/` — 职员信息（identity.md 和 work-summary.md 可追踪）
- `docs/specs/` — 设计文档
- `docs/plans/` — 实施计划
- `docs/assets/` — 项目文档资产
- `tests/screenshots/` — 测试截图

## Project Rules
When making structural changes, read and follow `.claude/skills/_shared/project-rules.md`.

## Code Style (customize per project)
<!-- Add your project-specific coding standards below -->

## Language
- **All conversation, task files, comments, documentation, and commit messages MUST be in Chinese (中文)**
- Code identifiers (variable names, function names, etc.) use English
- Code comments: Chinese
