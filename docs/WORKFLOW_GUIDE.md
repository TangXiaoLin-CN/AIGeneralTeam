# GeneralAITeam 工作流指南

## 快速开始

### 1. 初始化项目
```bash
python tools/setup.py       # 有 Python 环境
setup.bat                    # Windows 无 Python 环境
bash setup.sh                # macOS/Linux 无 Python 环境
```

### 2. 配置项目
- 编辑 `project.config.json`：填写项目名、关联代码仓库路径
- 编辑 `CLAUDE.md` 的 Code Style 段落：添加项目技术栈规范
- 编辑 `tasks/PROJECT_STATE.md`：填写项目名和描述

### 3. 标准工作流

每个步骤开一个**新的 AI 会话**：

```bash
/a "你的需求描述"          # 架构师：需求探索 → 方案设计 → 任务拆分
/e task-001                # 工程师：在隔离 worktree 中实现
/t task-001                # 测试员：设计测试用例 → 引导人工测试
/r task-001                # 审核员：代码审查 → 判断是否需要重测
/m task-001                # 合并员：pre-merge 验证 → 合并 → post-merge 检查
```

### 4. 查看进度
```bash
/a "status"                # 查看全局状态和团队活动
```

## 工作流状态流

```
pending → in_progress → testing → review → approved → done
                ↑                    |
                └── changes_requested ←
                      (needs_retest?)
```

| 状态 | 含义 | 谁设置 |
|------|------|--------|
| `pending` | 等待实现 | Architect |
| `in_progress` | 工程师正在实现 | Engineer |
| `testing` | 等待人工测试 | Engineer（完成时设置） |
| `review` | 等待代码审查 | Tester（测试通过时设置） |
| `approved` | 审查通过，等待合并 | Reviewer |
| `changes_requested` | 需要返工 | Tester 或 Reviewer |
| `done` | 已合并完成 | Merge Coordinator |

**返工流程**：
- Tester 不通过 → `changes_requested` → Engineer 修复 → 重新 `testing`
- Reviewer 不通过 → `changes_requested` + 设置 `needs_retest` 字段 → Engineer 修复：
  - `needs_retest: true` → 回到 `testing`（功能变更需重测）
  - `needs_retest: false` → 直接回到 `review`（仅代码风格修改）

## 各角色详解

### Architect（架构师）

**触发**：`/a "需求描述"` 或 `/architect "需求描述"`

**四阶段流程**：
1. **需求探索**：逐个问关键问题（每次只问一个），直到满足硬性门控条件
2. **方案设计**：给出 2-3 个方案对比，等用户确认
3. **任务分解**：识别热点文件 → 拆分任务 → 设置依赖 → 填写 `shared_files`
4. **设计文档**：输出到 `docs/specs/`，包含架构概览、接口定义、热点文件防护策略

### Engineer（工程师）

**触发**：`/e task-001` 或 `/engineer task-001`

**工作流程**：
1. 入职注册（自动生成昵称和签名）
2. 创建隔离 worktree：`.worktrees/task-001/`
3. 在 feature 分支上实现需求，遵循 TDD 纪律
4. 提交前执行验证闭环协议
5. 完成后设置 `status: testing`

**内置纪律**：
- 验证闭环：提交前必须运行验证命令，无证据不可宣称完成
- TDD：有测试框架时遵循红-绿-重构循环
- 卡住协议：同一问题 3 次失败后停止，记录日志，建议换人或换方案

### Tester（测试员）

**触发**：`/t task-001` 或 `/tester task-001`

**职责**：
- 编写通俗的验收标准（非专业人员也能执行的步骤）
- 创建测试日志：`tasks/task-001-test-log.md`
- 逐条引导用户进行人工测试，立即记录结果
- 通过 → `status: review`；不通过 → `status: changes_requested` + 写反馈

**测试截图**存放在 `tests/screenshots/task-001/`

### Reviewer（审核员）

**触发**：`/r task-001` 或 `/reviewer task-001`

**审查内容**：
- 需求合规、边界遵守、接口合规
- 代码质量、编码规范、测试覆盖
- 逐条对照需求清单（验证闭环）

**审查结果**：
- `approved` → 可以合并
- `changes_requested` → 需要返工，同时判断 `needs_retest`

### Merge Coordinator（合并协调员）

**触发**：`/m task-001` 或 `/merge-coordinator task-001`

**三阶段合并**：
1. **Pre-merge**：在 feature 分支中 `git merge origin/develop` → 确认提交范围 → 检查热点文件
2. **Execute**：切到 develop → `git merge --no-ff` → 解决冲突
3. **Post-merge**：`git diff HEAD~1 --stat` → 热点文件逐行检查 → 清理 worktree

## 员工系统

每个 AI 会话创建一个唯一身份（2-5 字中文昵称），注册到 `staff/` 目录。

### 员工目录结构
```
staff/<昵称>/
├── identity.md              ← 身份信息（角色、任务、签名）
└── work-summary.md          ← 工作总结（交接首选，仅需要时撰写）
```

对话记录（`conversation.md` 等）由 `tools/conversation/export.py` 导出，存放在 `conversation-exports/` 或指定目录。

### 交接阅读顺序
1. **任务文件** `tasks/task-XXX.md` — 看需求、状态、Implementation Notes、Test Feedback、Review Comments
2. **work-summary.md** — 如果前任员工写了总结
3. **对话记录** — 最后手段，需要细节时

### 员工注册
```bash
python tools/register-staff.py --name "昵称" --role engineer --task "任务描述" --motto "个性签名"
python tools/register-staff.py --name "昵称" --update-status completed   # 更新状态
python tools/register-staff.py --list                                      # 列出所有员工
```

## 对话记录管理

### 导出对话
```bash
python tools/conversation/export.py --platform auto                       # 自动检测平台
python tools/conversation/export.py --platform claude --output-dir ./out  # 指定平台和输出
python tools/conversation/export.py --platform cursor --session-id <id>   # 指定会话
```

### 留痕策略

| 层级 | 内容 | 生成方式 | 用途 |
|------|------|----------|------|
| 第一层 | 原始对话记录 | 平台适配器导出 | 完整归档，事后追溯 |
| 第二层 | 降噪后的记录 | 适配器自动降噪 | 去除工具噪音，保留核心对话 |
| 第三层 | AI 工作总结 | AI 员工撰写 `work-summary.md` | 结构化交接，最高可读性 |

## 并行工作

多个任务可以同时开发——每个 AI 会话在独立的 worktree 中工作：

```
.worktrees/
├── task-001/     ← 工程师 A 的工作目录
├── task-002/     ← 工程师 B 的工作目录
└── task-003/     ← 工程师 C 的工作目录
```

**注意**：修改相同文件的任务（`shared_files` 有重叠）不应并行，Architect 会通过 `depends_on` 串行化它们。

## Git 安全

所有角色必须遵守 `skills/_shared/git-safety.md`，核心规则：
- 禁止 `git reset --hard`、`git push --force`、`git clean -f`
- 任何修改操作前先 `git branch --show-current` 确认分支
- 分支异常立即停止并报告用户
- 合并前必须在 feature 分支中先 `git merge origin/develop`

### Git Hooks（自动安装）

| Hook | 功能 |
|------|------|
| `pre-commit` | main 禁止直接提交；develop 限制代码文件修改；检测大规模删除 |
| `commit-msg` | 校验提交签名（By 昵称）；建议任务前缀（非阻塞） |
| `post-merge` | 显示合并 diff stat；大规模删除警告 |

## 跨平台同步

技能源文件在 `skills/` 目录（单一真相源），通过 `sync-skills.py` 生成各平台配置：

```bash
python tools/sync-skills.py                    # 同步到所有平台
python tools/sync-skills.py --platform cursor   # 只同步 Cursor
python tools/sync-skills.py --clean --platform all  # 清理后重新生成
python tools/sync-skills.py --dry-run           # 预览操作，不写入文件
```

**编辑技能的正确流程**：编辑 `skills/` 下的源文件 → 运行 `sync-skills.py` → 提交生成的文件。

## 模板同步（实例项目）

```bash
python tools/sync-template.py --check    # 查看模板有哪些更新
python tools/sync-template.py --merge    # 合并模板更新
python tools/diff-from-template.py       # 分析可回馈模板的改进
```

## 项目定制

### Unity 项目
在 `CLAUDE.md` 的 Code Style 段落添加：
```markdown
## Code Style
- 私有字段用 _camelCase
- Manager 类继承 SingletonMono<T>
- 用 UniTask 替代协程
- Update 循环禁止 GC Alloc
```

### Web 项目
```markdown
## Code Style
- TypeScript strict mode
- 组件遵循 atomic design
- API 遵循 RESTful 规范
```

### 其他技术栈
在 `CLAUDE.md` 中自定义你的编码规范即可。框架本身与技术栈无关。

## 命令速查

| 操作 | 命令 |
|------|------|
| 初始化 | `python tools/setup.py` 或 `setup.bat` |
| 架构师 | `/a "需求"` |
| 工程师 | `/e task-001` |
| 测试员 | `/t task-001` |
| 审核员 | `/r task-001` |
| 合并员 | `/m task-001` |
| 查状态 | `/a "status"` |
| 同步技能 | `python tools/sync-skills.py` |
| 模板同步 | `python tools/sync-template.py --merge` |
| 导出对话 | `python tools/conversation/export.py` |
| 构建可执行 | `python tools/build_executables.py` |
