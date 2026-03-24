# AI 泛化公司（GeneralAITeam）

> 用软件工程的方式管理 AI —— 一套泛化的多角色 AI 协作框架
>
> **当前分支：`codebuddy`** — 适配 [腾讯云 CodeBuddy](https://www.codebuddy.ai/) 的版本

## 起源

在使用大语言模型（LLM）辅助编程的实践中，我们发现了一个核心事实：

**每次 AI 对话，本质上都是一个能力极强但完全没有记忆的临时工。**

它知识面广、代码能力强，但永远不会变成"老员工"——不会记住你的项目规范，不会保持代码风格一致，上下文用尽后会丢失信息然后在 Bug 上转圈。

现有的各种 AI 编程工具（CODEBUDDY.md、Memory、Skills 等），本质上都是在**优化这个"永远的新员工"的入职流程**。

既然如此，为什么不更彻底一点——**直接用管理真实团队的方法来管理 AI？**

这就是这个项目的由来。

## 这个项目是什么

GeneralAITeam 是一个**模板仓库**，它定义了一套多角色 AI 协作的标准化工作流：

- **Architect（架构师）**：全局规划，任务拆分，接口设计，风险评估
- **Engineer（工程师）**：在隔离分支上实现单个任务，编写单元测试
- **Tester（测试员）**：设计验收标准，编写通俗的测试用例，引导人工测试
- **Reviewer（审核员）**：代码审查，测试覆盖率检查，质量把控
- **Merge Coordinator（合并协调员）**：分支合并，冲突解决

每个角色是一个独立的 AI 会话，通过**标准化的任务文件**和 **Git 分支**进行协作。

## 要解决的问题

| 问题 | 传统 AI 编程方式 | GeneralAITeam 的解决方案 |
|------|---|---|
| 代码风格不一致 | 每次对话风格随机 | CODEBUDDY.md 统一规范 + 签名留痕 |
| 上下文丢失 | 对话过长后 AI 开始遗忘和转圈 | 任务拆分，每个会话只做一件事 |
| 无法追溯 | 不知道哪段代码是哪次对话产出的 | 员工身份系统 + 工作留痕 |
| 交接困难 | 新对话无法继承上次的进度 | 结构化工作摘要（work-summary.md） |
| 质量不可控 | 没有审核环节 | Reviewer 角色 + 标准化审核流程 |
| 测试与调试失控 | AI 在 Bug 上转圈，调试历史随上下文丢失 | Tester 角色 + 持久化测试日志 + 卡住协议 |
| 不熟悉的技术领域 | 用户无法判断 AI 的修复方向是否正确 | Tester 编写通俗验收标准 + Architect 风险预警 |
| 工作流不可复用 | 每个项目从零开始配置 | 模板化，复制即用 |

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

## 使用方法（CodeBuddy 版本）

### 1. 复制模板
将本仓库复制到你的项目目录。

### 2. 首次初始化
在项目目录下运行：
```bash
python tools/setup.py
```
这会清理模板文件、初始化 Git 仓库、安装 git hooks。

### 3. 配置项目规范
编辑 `CODEBUDDY.md`，添加你的项目特定编码规范。

### 4. 激活角色（使用 CodeBuddy Skill）

在 CodeBuddy 对话框中，输入 `/` 打开 skill 列表，选择对应角色：

```
architect skill  → 规划和拆分任务（提供需求描述作为参数）
engineer skill   → 新会话，实现任务（提供 task-id 作为参数）
tester skill     → 新会话，设计测试用例 + 人工测试
reviewer skill   → 新会话，审核代码
merge-coordinator skill → 新会话，合并分支
```

> **如果 skill 系统不可用**，可以直接将 `.codebuddy/skills/<角色>/SKILL.md` 的内容
> 复制粘贴到新对话的开头作为系统提示，效果完全相同。

详细使用指南见 [docs/WORKFLOW_GUIDE.md](docs/WORKFLOW_GUIDE.md)。

## 项目结构

```
GeneralAITeam/
├── CODEBUDDY.md                      ← 项目规范（自定义你的代码规则）
├── .codebuddy/skills/                ← CodeBuddy Skill 定义目录
│   ├── _shared/
│   │   ├── onboarding.md             ← 所有角色共享的入职协议
│   │   ├── git-safety.md             ← Git 安全规则
│   │   └── project-rules.md          ← 项目级规则
│   ├── architect/SKILL.md            ← 架构师角色定义
│   ├── engineer/SKILL.md             ← 工程师角色定义
│   ├── tester/SKILL.md               ← 测试员角色定义
│   ├── reviewer/SKILL.md             ← 审核员角色定义
│   └── merge-coordinator/SKILL.md    ← 合并协调员角色定义
├── tools/
│   ├── setup.py                      ← 首次环境配置
│   ├── register-staff.py             ← 员工注册工具
│   ├── denoise_md.py                 ← 对话记录降噪脚本
│   ├── export_conversation.py        ← 工作总结辅助工具（CodeBuddy 版）
│   ├── test_denoise.py               ← 降噪集成测试
│   └── session-end-log.py            ← 会话结束检查工具（手动触发）
├── tasks/
│   ├── PROJECT_STATE.md              ← 全局状态看板
│   └── templates/task-template.md    ← 标准化任务模板
├── staff/                            ← 员工工作留痕
├── tests/
│   ├── test_denoise_md.py            ← 降噪脚本单元测试
│   └── test_export_conversation.py   ← 工具脚本单元测试
├── staffList.json                    ← 员工注册表
└── docs/WORKFLOW_GUIDE.md            ← 使用指南
```

## 与 Claude Code 版本的差异

| 功能 | Claude Code 版（develop 分支） | CodeBuddy 版（codebuddy 分支） |
|------|------|------|
| Skill 目录 | `.claude/skills/` | `.codebuddy/skills/` |
| 主配置文件 | `CLAUDE.md` | `CODEBUDDY.md` |
| 角色激活方式 | `/architect "需求"` 斜杠命令 | CodeBuddy skill 系统 或 手动粘贴 prompt |
| 会话自动导出 | Stop hook 自动触发 | **手动**：每次会话结束写 work-summary.md |
| 对话记录格式 | claude-code-log（JSONL → MD/HTML） | 不适用（无自动导出） |
| 交接文档 | work-summary + 降噪对话记录 | **仅 work-summary**（更重要） |

## 适用场景

这是一个**与技术栈无关**的泛化框架，适用于：
- Unity 游戏开发
- Web 前后端开发
- 移动端开发
- 任何需要多模块协作的软件项目

通过自定义 `CODEBUDDY.md` 中的代码规范来适配不同技术栈。

## License

MIT
