# GeneralAITeam Workflow Guide（CodeBuddy 版）

> 本文档为 CodeBuddy 适配版本。与 Claude Code 版本的主要差异：
> - Skill 目录：`.codebuddy/skills/`（而非 `.claude/skills/`）
> - 主配置文件：`CODEBUDDY.md`（而非 `CLAUDE.md`）
> - 无自动会话导出：请在每次会话结束时手动写 `work-summary.md`

## Quick Start

### 1. 新建项目
将此模板复制到你的项目目录，然后自定义：
- `CODEBUDDY.md` — 添加项目特定的编码规范
- `tasks/PROJECT_STATE.md` — 填写项目名称和描述

### 2. 初始化环境
```bash
python tools/setup.py
```

### 3. 规划工作
在 CodeBuddy 中激活 **architect** skill，提供需求描述。

Architect 会：
- 注册为员工（在 `staff/` 中创建身份）
- 分析需求
- 拆分为任务
- 在 `tasks/` 中创建任务文件
- 更新 `PROJECT_STATE.md`
- 会话结束前写工作总结

### 4. 实现任务
为每个任务**开启新的 CodeBuddy 会话**，激活 **engineer** skill，提供 task-id。

Engineer 会：
- 注册为员工（唯一昵称）
- 读取任务文件并创建 feature 分支
- 实现需求
- 提交并标记为 review
- 写工作总结用于交接

### 5. 审查完成的工作
新会话，激活 **reviewer** skill，提供 task-id。

Reviewer 会：
- 注册为员工
- 读取工程师的工作总结
- 对照需求检查代码
- 在任务文件中写审查意见
- 标记为 `approved` 或 `changes_requested`

### 6. 合并已批准的工作
新会话，激活 **merge-coordinator** skill，提供 task-id。

Coordinator 会：
- 注册为员工
- 将 feature 分支合并到 develop
- 解决冲突
- 更新项目状态

### 7. 查看进度
新会话，激活 **architect** skill，参数填 `status`。

---

## 如何在 CodeBuddy 中激活 Skill

### 方法一：使用 CodeBuddy Skill 系统（推荐）
1. 在对话框中输入 `/`
2. 从弹出列表中选择对应的 skill（architect / engineer / tester / reviewer / merge-coordinator）
3. 提供所需参数（需求描述 或 task-id）

### 方法二：手动粘贴 Prompt（备用）
如果 skill 系统不可用，直接将以下文件内容复制粘贴到新对话开头：
- `.codebuddy/skills/architect/SKILL.md`
- `.codebuddy/skills/engineer/SKILL.md`
- `.codebuddy/skills/tester/SKILL.md`
- `.codebuddy/skills/reviewer/SKILL.md`
- `.codebuddy/skills/merge-coordinator/SKILL.md`

---

## Staff System（员工系统）

### 工作原理
每个 AI 会话创建唯一身份（2-5 字中文昵称）并注册到 `staff/` 文件夹。这提供了：

- **可追溯性**：每个操作都有签名，知道是谁做的
- **交接能力**：新员工接手时读取前任的工作总结
- **调试能力**：出问题时可以追溯到具体会话

### Staff 文件夹结构
```
staff/
├── 云舟/                    ← 某次 architect 会话
│   ├── identity.md          ← 身份信息（角色、格言、任务、状态）
│   └── work-summary.md      ← 工作总结（交接核心文档）
├── 铁锤/                    ← 某次 engineer 会话
│   ├── identity.md
│   └── work-summary.md
└── ...
```

> **CodeBuddy 版本说明**：由于 CodeBuddy 暂不支持自动会话导出，
> `conversation.md` / `conversation_denoised.md` 不会自动生成。
> **`work-summary.md` 是唯一的交接文档，每次会话结束必须写。**

### 交接文档优先级
```
work-summary.md     ← 首选（结构化、简洁、可操作）
任务文件中的各章节  ← 次选（Implementation Notes / Review Comments 等）
```

---

## Key Principles（核心原则）

### 为什么要分离会话？
每个 AI 会话就像一个记忆有限的新员工。通过分离会话：
- 每个会话有专注、干净的上下文
- 不会因上下文溢出而丢失信息
- 任务可以并行化

### 为什么要写工作总结？
工作总结是结构化的、简洁的，只包含可操作信息。
在 CodeBuddy 环境中，这是唯一的交接文档，比原始对话记录更有价值。

### 为什么要严格边界？
在隔离环境中工作的工程师可能意外破坏其他模块。
边界通过明确定义禁止修改的范围来防止这种情况。

### 为什么要接口优先？
在实现之前定义接口意味着：
- 工程师可以并行工作，无需协调
- 模块合并时能正确连接
- 一个模块的变更不会级联影响其他模块

---

## Customization（自定义）

### For Unity Projects
在 `CODEBUDDY.md` 中添加：
```markdown
## Unity Specific Rules
- Use _camelCase for private fields
- Inherit SingletonMono<T> for managers
- Use UniTask instead of coroutines
- No GC Alloc in Update loops
```

### For Web Projects
在 `CODEBUDDY.md` 中添加：
```markdown
## Web Specific Rules
- Use TypeScript strict mode
- Components follow atomic design pattern
- API follows RESTful conventions
```

### For any other project type
根据你的技术栈、规范和规则自定义 `CODEBUDDY.md`。

---

## 对话记录管理（CodeBuddy 版）

### 留痕策略

CodeBuddy 版本采用**简化留痕方案**（相比 Claude Code 版本）：

| 层级 | 内容 | 生成方式 | 用途 |
|------|------|----------|------|
| 核心层 | AI 工作总结 | AI 员工手动撰写 `work-summary.md` | 结构化交接，最高可读性 |
| 可选层 | 降噪对话记录 | 用户手动复制对话内容后运行 `denoise_md.py` | 需要细节时参考 |

### 推荐做法

- **每次会话结束** → 要求 AI 写 `work-summary.md`（必须）
- **任务做一半要交接** → AI 主动写工作总结（此时上下文还在，总结质量最高）
- **用户明确要求时** → AI 写工作总结
- **需要保存对话细节** → 手动复制对话内容到文件，再用 `denoise_md.py` 降噪

### 会话结束检查

手动运行以检查哪些员工还没写工作总结：
```bash
python tools/session-end-log.py [--project <path>]
```

### 工作总结辅助工具

```bash
# 列出所有员工及其工作总结状态
python tools/export_conversation.py --list

# 查看某员工的工作总结
python tools/export_conversation.py --summary --staff <昵称>

# 为员工创建工作总结模板
python tools/export_conversation.py --init-summary --staff <昵称>
```

### 降噪处理（可选）

如果你手动保存了对话内容，可以用降噪脚本去除噪音：

```bash
# 基本用法
python tools/denoise_md.py input.md

# 指定输出路径
python tools/denoise_md.py input.md -o output.md
```

---

## 完整交接流程

1. **注册身份** — 新员工使用 `register-staff.py` 注册
   ```bash
   python tools/register-staff.py --name "昵称" --role engineer --task "任务描述" --motto "个性签名"
   ```

2. **执行工作** — 在 feature 分支上完成任务，签名提交

3. **写工作总结** — 会话结束前写 `staff/<昵称>/work-summary.md`
   - 在 CodeBuddy 对话中说："请将你的工作总结写入 staff/[昵称]/work-summary.md"

4. **更新状态** — 标记员工为 completed
   ```bash
   python tools/register-staff.py --name "昵称" --update-status completed
   ```

5. **交接阅读顺序**（下一个员工）：
   - 先读 `work-summary.md`（结构化、简洁）
   - 需要细节时读任务文件中的各章节
   - 检查 `staffList.json` 了解团队历史

---

## 命令速查

| 操作 | 命令 |
|------|------|
| 初始化项目 | `python tools/setup.py` |
| 注册员工 | `python tools/register-staff.py --name "昵称" --role <角色> --task "描述" --motto "签名"` |
| 更新员工状态 | `python tools/register-staff.py --name "昵称" --update-status completed` |
| 列出所有员工 | `python tools/register-staff.py --list` |
| 查看工作总结状态 | `python tools/export_conversation.py --list` |
| 查看员工工作总结 | `python tools/export_conversation.py --summary --staff <昵称>` |
| 创建工作总结模板 | `python tools/export_conversation.py --init-summary --staff <昵称>` |
| 会话结束检查 | `python tools/session-end-log.py [--project <path>]` |
| 降噪 MD 文件 | `python tools/denoise_md.py <input.md> [-o <output.md>]` |
| 安装 git hook | `python tools/setup_steps/05_install_hooks.py` |
| 运行降噪测试 | `python tools/test_denoise.py` |
