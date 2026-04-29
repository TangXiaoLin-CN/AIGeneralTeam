# AI 泛化公司（GeneralAITeam）

> 用软件工程的方式管理 AI —— 一套泛化的多角色 AI 协作框架

## 起源

在使用大语言模型（LLM）辅助编程的实践中，我们发现了一个核心事实：

**每次 AI 对话，本质上都是一个能力极强但完全没有记忆的临时工。**

它知识面广、代码能力强，但永远不会变成"老员工"——不会记住你的项目规范，不会保持代码风格一致，上下文用尽后会丢失信息然后在 Bug 上转圈。

既然如此，为什么不更彻底一点——**直接用管理真实团队的方法来管理 AI？**

这就是这个项目的由来。

## 这个项目是什么

GeneralAITeam 是一个**模板仓库**，它定义了一套多角色 AI 协作的标准化工作流：

- **Architect（架构师）**：需求探索 → 方案对比 → 任务拆分 → 接口设计 → 设计文档产出
- **Engineer（工程师）**：在隔离 worktree 上实现单个任务，遵循 TDD 纪律和验证闭环
- **Tester（测试员）**：设计验收标准，编写通俗的测试用例，引导人工测试
- **Reviewer（审核员）**：代码审查，测试覆盖率检查，决定是否需要重测
- **Merge Coordinator（合并协调员）**：Pre-merge 验证 → 合并 → Post-merge 热点文件检查

每个角色是一个独立的 AI 会话，通过**标准化的任务文件**和 **Git 分支**进行协作。

## 支持的 AI 平台

| 平台 | 状态 | 配置目录 |
|------|------|---------|
| Claude Code | 完整支持 | `.claude/skills/` |
| Cursor | 完整支持 | `.cursor/rules/` |
| Codebuddy | 完整支持 | `.codebuddy/rules/` + `CODEBUDDY.md` |

所有平台的技能文件由 `skills/` 统一源目录通过 `python tools/sync-skills.py` 自动生成，保证一致性。新增平台只需添加一个适配器文件。

## 要解决的问题

| 问题 | 传统 AI 编程方式 | GeneralAITeam 的解决方案 |
|------|---|---|
| 代码风格不一致 | 每次对话风格随机 | CLAUDE.md 统一规范 + 签名留痕 |
| 上下文丢失 | 对话过长后 AI 开始遗忘和转圈 | 任务拆分，每个会话只做一件事 |
| 无法追溯 | 不知道哪段代码是哪次对话产出的 | 员工身份系统 + 工作留痕 |
| 交接困难 | 新对话无法继承上次的进度 | 结构化工作摘要 + 降噪对话记录 |
| 质量不可控 | 没有审核环节 | Reviewer 角色 + 标准化审核流程 |
| 测试与调试失控 | AI 在 Bug 上转圈 | Tester 角色 + 持久化测试日志 + 卡住协议 |
| Git 隐式回退 | 合并时意外覆盖他人代码 | 三层防御：热点文件检测 + pre-merge 验证 + Git hooks |
| 跨平台不兼容 | 每个 AI 平台配置格式不同 | 统一技能源 + 自动生成各平台配置 |
| 模板无法更新 | 实例项目脱离模板后无法同步改进 | template 远端 + sync-template 双向同步 |
| 需求理解浅薄 | AI 直接开始编码，缺少深入提问 | Architect 四阶段流程：探索 → 设计 → 分解 → 文档 |

## 核心理念

```
你不再是"写代码的人"
你是带着一群"极其能干但没有记忆的临时工"的技术负责人

核心竞争力从"写代码的速度"变为：
├── 架构设计 —— 让模块足够独立，AI 才能高效工作
├── 任务拆解 —— 让每个任务单足够清晰和自包含
├── 质量把控 —— 审查 AI 的产出，确保全局一致性
└── 领域知识 —— 知道"该做什么"比"怎么做"更重要
```

---

## 使用方法

### 第一步：获取模板

将本仓库复制（或 clone）到你的项目目录下。建议放在项目代码仓库旁边作为平级子目录：

```
MyProject/
├── ProjectCode/          ← 你的代码仓库
└── GeneralAITeam/        ← AI 协作仓库（本模板）
```

### 第二步：首次初始化

**有 Python 环境：**
```bash
python tools/setup.py
```

**没有 Python 环境：**
```bash
# Windows: 双击 setup.bat
# macOS/Linux: bash setup.sh
```

**使用预编译可执行文件（如已构建）：**
```bash
# Windows
dist\setup.exe

# macOS/Linux
./dist/setup
```

初始化会自动完成：检查依赖 → 清理模板标记 → 初始化目录结构 → 安装 Git hooks。

> 如需构建可执行文件，请运行 `pip install pyinstaller && python tools/build_executables.py`

### 第三步：配置项目

编辑 `project.config.json`：
```json
{
  "project_name": "你的项目名",
  "ai_repo_mode": "standalone",
  "related_repos": [
    {
      "name": "代码仓库",
      "path": "../ProjectCode",
      "branch": "develop",
      "description": "项目主代码仓库"
    }
  ]
}
```

编辑 `CLAUDE.md` 的 Code Style 段落，添加项目的技术栈规范。

### 第四步：提出需求

启动一个 AI 会话，输入：

```
/architect "你的需求描述"
```

或使用简写：

```
/a "实现一个用户登录系统，支持邮箱和手机号登录"
```

Architect 会：
1. **提问探索**：逐个问你关键问题（每次只问一个，不会一次列一堆）
2. **方案对比**：给出 2-3 个技术方案，对比优劣，请你选择
3. **任务拆分**：确认方案后，拆分为独立可测试的子任务
4. **设计文档**：输出到 `docs/specs/`，包含接口定义和模块关系
5. **生成任务文件**：每个子任务生成 `tasks/task-XXX.md`，包含需求、边界、接口、风险评估

### 第五步：实现任务

**每个任务开一个新的 AI 会话**（这是关键——不要在同一个会话里做多个任务）：

```
/e task-001
```

Engineer 会自动：
- 注册身份（生成昵称 + 签名）
- 创建隔离 worktree（`.worktrees/task-001/`）
- 在 feature 分支上实现需求
- 写单元测试
- 完成后将状态设为 `testing`

> 多个任务可以并行：不同 AI 会话各自在独立 worktree 中工作，互不干扰。

### 第六步：测试验收

```
/t task-001
```

Tester 会：
- 阅读需求和实现代码
- 编写通俗的验收标准（非专业人员也能看懂的步骤）
- 逐条引导你进行人工测试
- 记录每个测试结果到 `tasks/task-001-test-log.md`
- 通过 → 状态改为 `review`；不通过 → 状态改为 `changes_requested`，写反馈给 Engineer

> 测试截图存放在 `tests/screenshots/task-001/`

### 第七步：代码审查

```
/r task-001
```

Reviewer 会：
- 读取 `git diff develop...feature/task-001`
- 逐条对照需求清单检查
- 检查边界遵守、接口合规、代码质量、测试覆盖
- 通过 → `approved`；不通过 → `changes_requested`
- 如果不通过，还会判断 `needs_retest`（修复后是否需要 Tester 重测）

### 第八步：合并

```
/m task-001
```

Merge Coordinator 执行三阶段合并：
1. **Pre-merge**：在 feature 分支中同步 develop 最新代码 → 确认提交和文件范围 → 检查热点文件
2. **Execute**：切到 develop → merge --no-ff → 解决冲突
3. **Post-merge**：`git diff HEAD~1 --stat` 验证 → 热点文件逐行检查 → 清理 worktree

### 工作流状态图

```
pending → in_progress → testing → review → approved → done
                ↑                    |
                └── changes_requested ←
                      (needs_retest?)
```

### 命令速查

| 角色 | 完整命令 | 简写 | 中文 |
|------|---------|------|------|
| 架构师 | `/architect "需求"` | `/a "需求"` | `/架构 "需求"` |
| 工程师 | `/engineer task-001` | `/e task-001` | `/工程 task-001` |
| 测试员 | `/tester task-001` | `/t task-001` | `/测试 task-001` |
| 审核员 | `/reviewer task-001` | `/r task-001` | `/审查 task-001` |
| 合并员 | `/merge-coordinator task-001` | `/m task-001` | `/合并 task-001` |
| 查状态 | `/architect "status"` | `/a "status"` | — |

### 工具命令速查

| 操作 | 命令 |
|------|------|
| 首次初始化 | `python tools/setup.py` 或双击 `setup.bat` |
| 同步技能到各平台 | `python tools/sync-skills.py` |
| 检查模板更新 | `python tools/sync-template.py --check` |
| 合并模板更新 | `python tools/sync-template.py --merge` |
| 分析可回馈的改进 | `python tools/diff-from-template.py` |
| 导出对话记录 | `python tools/conversation/export.py --platform auto` |
| 构建可执行文件 | `pip install pyinstaller && python tools/build_executables.py` |

---

## 项目结构

```
GeneralAITeam/
├── CLAUDE.md                            ← 项目规范（Claude Code 入口）
├── CODEBUDDY.md                         ← 项目规范（Codebuddy 入口，自动生成）
├── project.config.json                  ← 项目配置（仓库模式、模板远端等）
├── setup.bat / setup.sh                 ← 免 Python 启动脚本
│
├── skills/                              ← 技能源文件（单一真相源）
│   ├── _shared/
│   │   ├── onboarding.md                ← 入职协议
│   │   ├── git-safety.md                ← Git 安全规则 + 热点文件防护 + Worktree 安全验证
│   │   ├── project-rules.md             ← 项目级规则
│   │   ├── verification-protocol.md     ← 验证闭环协议
│   │   ├── tdd-discipline.md            ← TDD 纪律
│   │   ├── stuck-protocol.md            ← 卡住协议（系统性排查）
│   │   ├── receiving-review-protocol.md ← 接收审查协议（反表演式沟通）
│   │   ├── writing-plans.md             ← 可执行实施计划格式
│   │   └── parallel-dispatch.md         ← 并行排障协议
│   ├── architect/SKILL.md
│   ├── engineer/SKILL.md
│   ├── tester/SKILL.md
│   ├── reviewer/SKILL.md
│   └── merge-coordinator/SKILL.md
│
├── .claude/skills/                      ← Claude Code 技能（自动生成）
├── .cursor/rules/                       ← Cursor 规则（自动生成）
├── .codebuddy/rules/                    ← Codebuddy 规则（自动生成）
│
├── tools/
│   ├── sync-skills.py                   ← 技能同步入口
│   ├── sync_skills_utils.py             ← 同步共享工具函数
│   ├── platform_adapters/               ← 平台适配器（可扩展）
│   │   ├── base.py
│   │   ├── claude_adapter.py
│   │   ├── cursor_adapter.py
│   │   └── codebuddy_adapter.py
│   ├── conversation/                    ← 对话记录适配器（可扩展）
│   │   ├── base.py
│   │   ├── claude_adapter.py
│   │   ├── cursor_adapter.py
│   │   ├── codebuddy_adapter.py
│   │   └── export.py
│   ├── sync-template.py                 ← 模板同步工具
│   ├── diff-from-template.py            ← 模板回馈分析工具
│   ├── build_executables.py             ← PyInstaller 打包脚本
│   ├── setup.py                         ← 首次环境配置
│   ├── register-staff.py                ← 员工注册工具
│   └── git-hooks/
│       ├── commit-msg.py                ← 提交信息校验
│       ├── pre-commit.py                ← 分支保护 + 删除检测
│       └── post-merge.py                ← 合并后变更审查
│
├── tasks/
│   ├── PROJECT_STATE.md                 ← 全局状态看板
│   └── templates/task-template.md       ← 标准化任务模板
├── staff/                               ← 员工信息（identity.md 可追踪）
├── docs/
│   ├── specs/                           ← 设计文档
│   ├── plans/                           ← 实施计划
│   └── assets/                          ← 项目资产
├── tests/screenshots/                   ← 测试截图
└── staffList.json                       ← 员工注册表
```

## 内置方法论

从 [superpowers](https://github.com/cursor-ai/superpowers) 等先进实践中内化的设计模式：

- **验证闭环**：无新鲜验证证据，不得宣称完成（Iron Law）
- **卡住协议**：四阶段排查 + 3 次上限规则，避免在 Bug 上转圈
- **TDD 纪律**：红-绿-重构循环，回归测试必须验证红绿两态
- **Git 三层防御**：架构层（热点文件拆分）+ 流程层（pre-merge 验证）+ 工具层（hooks）
- **接收审查协议**：禁止表演式附和，要求复述→验证→再实施，YAGNI 检查
- **可执行实施计划**：面向零上下文执行者的计划格式，禁止占位符，每步 2-5 分钟
- **并行排障**：多个独立失败时按域拆分并行调查，汇总后冲突检查
- **Red Flags 表**：每个协议都包含「危险想法识别表」，帮助 AI 自我纠偏
- **CSO 原则**：技能 description 只写触发条件，防止 AI 读摘要走捷径

## 扩展新平台

```bash
# 1. 创建适配器
tools/platform_adapters/windsurf_adapter.py

# 2. 在 __init__.py 中注册
from .windsurf_adapter import WindsurfAdapter
ADAPTERS["windsurf"] = WindsurfAdapter

# 3. 生成
python tools/sync-skills.py --platform windsurf
```

---

## Q&A：苏格拉底式自问自答

### 关于核心理念

**Q：你说 AI 是"没有记忆的临时工"，但 AI 不是有记忆功能了吗？比如 Claude 的 Memory、Cursor 的 Notepad？**

这些"记忆"本质上是持久化的 system prompt 片段，容量极其有限（通常几千字），只能记住"这个项目用 TypeScript"这种粒度的信息。它无法记住"task-003 的 CSS 第 47 行上周被张三改过，是为了修复移动端适配"。GeneralAITeam 通过任务文件、测试日志、工作摘要来做**结构化的外部记忆**，粒度细得多。

**Q：如果 AI 足够强，一个会话能把整个项目做完，还需要这套框架吗？**

如果有一天 AI 的上下文窗口足够大、推理能力足够稳定、不会因为上下文过长而退化——那确实不需要。但目前的现实是：超过 10 万 token 后 AI 的注意力会显著下降，开始遗忘早期对话中的约定，在 Bug 上反复尝试已经失败的方案。这个框架的本质是**用工程管理来弥补 AI 当前的能力缺陷**。如果哪天这些缺陷不存在了，框架自然退役。

**Q：这个框架的管理开销值得吗？5 个角色轮流上，会不会比直接让 AI 写代码还慢？**

对于小任务（改个按钮颜色、修个 typo），直接让 AI 做最快，不需要这套框架。框架适用于**多模块、多文件、需要并行开发、有持续迭代需求的中大型项目**。在这种场景下，"快速但频繁返工"远比"稍慢但一次做对"更耗时。我们在实际 GameJam 项目中验证过，没有框架时频繁出现的 Git 隐式回退、测试遗漏、合并冲突，累计造成的返工时间远超框架本身的管理开销。

### 关于工作流

**Q：为什么 Engineer 完成后是 `testing` 而不是直接 `review`？让 Reviewer 直接审不行吗？**

因为 Reviewer 审的是代码质量，不是功能正确性。代码可以写得很优雅但功能是错的——Reviewer 看 diff 看不出来，只有真人操作了才知道。Tester 先验证功能→Reviewer 再审代码，两层过滤比一层有效。如果让 Reviewer 既审代码又测功能，Reviewer 的 prompt 就会很臃肿，什么都做但什么都做不好。

**Q：`needs_retest` 是 Reviewer 判断的，但 Reviewer 不是测试人员，判断准吗？**

Reviewer 看的是代码 diff 的性质而不是测试结果。如果 Engineer 只改了变量命名和注释，Reviewer 可以很确定不需要重测。如果 Engineer 改了业务逻辑或 API 接口，那显然需要重测。这个判断基于变更类型，不需要测试专业知识。

**Q：一个任务被打回 3 次怎么办？框架有防止无限循环的机制吗？**

有。卡住协议规定：同一问题尝试修复 3 次仍未解决，必须立即停止，记录排查过程到测试日志，建议开新会话或换技术方案。Tester 也有对应的升级机制：如果同一个 bug 在不同工程师手里连续失败 3 次，会标记为 `BLOCKED - 需要人工介入或更换方案`。

### 关于 Git 安全

**Q：Git 隐式回退到底是怎么发生的？听起来像是 Git 的 bug。**

不是 Git 的 bug，是使用方式的问题。典型场景：工程师 A 和 B 同时修改 `main.css`。A 基于版本 v1 修改并提交了 v2。B 也基于 v1 修改（不知道 A 的改动），提交了 v3。合并时如果不仔细处理，v3 会完整覆盖 v2——A 的所有改动就"隐式"消失了。Git 不会告诉你这是个问题，因为 B 的文件确实是"完整的新版本"。

**Q：pre-commit hook 会拦截所有可疑操作，会不会导致正常操作也被误拦？**

pre-commit hook 的设计是宽松的：main 分支完全禁止（应该通过 merge 进入）、develop 只限制代码文件（tasks/staff/docs 可以直接提交）、其他分支只在删除超过 5 个文件时才警告（且可以 `--no-verify` 跳过）。日常工作完全不受影响。

**Q：热点文件检测目前是靠人工和 AI 遵守流程，没有自动化工具？**

是的，这是一个已知的不足。目前热点文件检测依赖：Architect 在任务拆分时标注 `shared_files`、Engineer 在提交前手动检查、Merge Coordinator 在合并前手动排查。一个自动化的 `hot-file-detector.py` 工具可以扫描所有 feature 分支的 diff 来自动识别，但目前还没有实现。

### 关于跨平台

**Q：`sync-skills.py` 做路径替换（.claude/skills/ → .cursor/rules/）会不会有遗漏？**

目前是全文字符串替换 + 正则修正，覆盖了正文和 frontmatter 中的路径引用。理论上如果有人在代码注释里用了 `.claude/skills/` 这种路径字符串（比如错误消息），也会被替换。但由于技能文件全是 Markdown 文档而非可执行代码，这种误替换的实际影响为零。如果未来技能文件中嵌入了可执行代码段，就需要更精确的替换策略。

**Q：Cursor 不支持 `/command` 触发 skill 的方式，那简写别名在 Cursor 里有用吗？**

Cursor 的 rules 文件通过 `description` 字段中的触发词来匹配。生成的 `.cursor/rules/engineer.mdc` 的 description 包含 `Trigger: /engineer or /e or /工程`，用户在 Cursor 中 @mention 或描述中提到这些词时，对应的 rule 会被激活。工作方式不同，但效果相同。

### 关于诚实的不足

**Q：对话记录系统目前到底能用吗？**

坦率地说，**只是搭好了架构骨架**。`tools/conversation/` 的 Claude 和 Cursor 适配器有基本实现，Codebuddy 适配器是纯占位。Claude 适配器依赖 `claude-code-log` 外部工具来获取 JSONL 文件，而这个工具本身不够稳定。Cursor 适配器能读 agent-transcripts 的 JSONL，但解析逻辑比较简单。降噪功能只是过滤了基本的工具调用块，远没有达到生产质量。如果你对对话记录有强需求，目前建议手动复制重要对话。

**Q：模板自举（sync-template / diff-from-template）实际测试过吗？**

设计了完整的工作流，但**尚未在真实的多仓库场景中端到端验证**。setup.py 的初始化流程也还没有更新为新方案（保留 .git、将 origin 重命名为 template）——目前仍然是旧的 .git 删除逻辑。这意味着自举能力的代码是写好了，但初始化入口还没有对接，需要用户手动配置 template 远端。

**Q：WORKFLOW_GUIDE.md 和 README 的关系是什么？**

两者内容保持同步。README 是快速入门参考，`docs/WORKFLOW_GUIDE.md` 提供更详细的工作流说明（包括每个角色的内部机制、状态流转细节、Git 分支策略等）。如果发现两者有出入，以 README 为准并同步更新 WORKFLOW_GUIDE。

**Q：框架自身有测试吗？**

**没有。** 旧的测试文件（`test_denoise_md.py`、`test_export_conversation.py`）引用的是已删除的模块，已经被清理。新的 `tools/` 代码（sync-skills.py、platform_adapters/、conversation/、git hooks）没有配套的单元测试。这是一个讽刺——一个强调 TDD 的框架自己没有测试。后续应该补上，至少覆盖 frontmatter 解析、路径替换、hook 逻辑。

**Q：setup.py 初始化完成后，Git hooks 是安装了，但 hooks 还是需要 Python 来运行——不是说要支持无 Python 环境吗？**

好问题。`setup.bat/sh` 和 `build_executables.py` 解决的是**初始化时**无 Python 的问题。但 Git hooks（pre-commit、commit-msg、post-merge）是 Python 脚本，每次 `git commit` / `git merge` 都需要 Python。如果使用环境没有 Python，hooks 会静默失败（不阻塞操作，但也不提供保护）。真正的无 Python 方案需要把 hooks 也编译为可执行文件并在安装时复制进去，这个工作还没做。

**Q：中文只读是否限制了国际化？**

是的。所有文档、任务文件、提交信息强制中文，这对中文团队很友好，但完全排除了非中文用户。如果要国际化，`CLAUDE.md` 中的 Language 段落需要改为可配置（已在 `project.config.json` 中预留了 `language` 字段），各种 Skill 中的硬编码中文提示也需要模板化。这是一个系统性的改造，当前版本没有实现。

**Q：说到底，这个框架的核心风险是什么？**

三个：
1. **AI 不遵守 Skill 指令**。所有协议、Red Flags 表、验证闭环都依赖 AI "读了并遵守"。但 AI 有概率忽略 system prompt 的某些部分，尤其是上下文变长之后。目前没有硬性强制机制（除了 Git hooks），完全靠软性引导。
2. **管理开销与项目规模不匹配**。对于单人、短周期、几百行代码的小项目，5 角色流程是过度工程化。框架需要用户自己判断何时值得使用。
3. **框架本身的维护成本**。随着 AI 平台的快速演进，各平台的配置格式可能频繁变化。`sync-skills.py` 的适配器需要跟着更新，而这个更新依赖有人持续维护。

---

## 适用场景

这是一个**与技术栈无关**的泛化框架，适用于：
- Unity 游戏开发
- Web 前后端开发
- 移动端开发
- 任何需要多模块协作的软件项目

通过自定义 `CLAUDE.md` 中的代码规范来适配不同技术栈。

**不适用于**：
- 单文件修改、快速 fix 等小任务（直接让 AI 做更快）
- 不涉及代码的纯文档/创意项目
- 团队不熟悉 Git 基本操作的场景

## License

MIT
