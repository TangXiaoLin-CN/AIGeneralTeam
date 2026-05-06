# Git Safety Rules

All AI roles MUST follow these rules. No exceptions.

## Forbidden Operations

- **NEVER** use `git reset --hard`
- **NEVER** use `git push --force` or `git push --force-with-lease`
- **NEVER** use `git clean -f`
- **NEVER** delete branches created by other employees (`git branch -D`)
- **NEVER** chain destructive git commands with `&&`

## Branch Verification

Before ANY git operation that modifies state (commit, merge, rebase, checkout), you MUST first run:

```bash
git branch --show-current
```

as a **separate, standalone command** — NOT chained with `&&`. Read the output and verify it matches the branch you expect to be on.

## If Branch Mismatch Detected

If you discover you are on a different branch than expected:

1. **STOP all git operations immediately**
2. **Do NOT attempt to fix it** with cherry-pick, reset, or rebase
3. **Report to the user**: "检测到分支异常：预期在 [branch-A]，实际在 [branch-B]。可能有另一个会话在同一目录下操作。请确认是否有其他 Claude Code 会话在运行。"
4. **Wait for user instructions** before proceeding

## Worktree Usage

When working on feature branches, use git worktree for isolation:

```bash
# Create a worktree for your task (run from project root)
git worktree add .worktrees/$TASK_ID feature/$TASK_ID

# Work inside the worktree directory
cd .worktrees/$TASK_ID

# When done, the Merge Coordinator will clean up the worktree
```

Each worktree has its own HEAD pointer, so concurrent work on different branches is safe.

### Worktree 安全验证（创建前必做）

创建项目内 worktree 目录前，**必须**验证该目录已被 `.gitignore` 忽略：

```bash
git check-ignore -q .worktrees 2>/dev/null
echo $?   # 0 = 已忽略（安全），1 = 未忽略（危险）
```

**如果未被忽略（返回 1）**：
1. 立即将 `.worktrees/` 添加到 `.gitignore`
2. 提交这个变更
3. 然后再创建 worktree

**为什么关键**：未忽略的 worktree 目录会导致其内容被 git 追踪，污染 `git status`，甚至被误提交到仓库。

### Worktree 目录选择优先级

1. 检查 `.worktrees/` 是否已存在 → 优先使用
2. 检查 `worktrees/` 是否已存在 → 备选
3. 如果都不存在，检查 `CLAUDE.md` 中是否有约定
4. 如果仍无约定 → 默认使用 `.worktrees/`（隐藏目录）

## Safe Alternatives

| Instead of... | Use... |
|---|---|
| `git reset --hard` | `git revert` (creates a new commit that undoes changes) |
| `git push --force` | `git push` (if rejected, report to user) |
| `git branch -D other-branch` | Don't. Only the branch owner or Merge Coordinator should manage branches |
| `git checkout . ` | `git stash` (preserves changes instead of destroying them) |

## 合并前强制验证（Pre-merge Verification）

Merge Coordinator 在执行合并前 **必须** 完成以下检查清单：

### Step 1: 同步最新 develop
```bash
# 在 feature 分支的 worktree 中
git fetch origin develop
git merge origin/develop
```
如果有冲突，先解决冲突再继续。这确保 feature 分支包含 develop 上的所有最新改动，防止合并时覆盖他人代码。

### Step 2: 确认提交范围
```bash
git log --oneline develop..feature/$TASK_ID
```
逐条确认：所有提交都属于当前任务，没有混入无关提交。

### Step 3: 确认文件变更范围
```bash
git diff --stat develop..feature/$TASK_ID
```
逐文件确认：
- 所有变更文件都在任务的 Boundaries 允许范围内
- 没有意外修改其他模块的文件
- 没有大规模删除（如果某文件删除行数远大于新增行数，需要逐行检查）

### Step 4: 合并后验证
```bash
# 合并完成后立即执行
git diff HEAD~1 --stat
```
确认合并结果与预期一致，没有意外丢失文件或内容。

## 热点文件防护（Hot File Protection）

**热点文件**：被多个并行任务修改的文件。这是隐式回退的头号原因。

### Engineer 的责任
每次提交前，检查你修改的文件是否被其他人也修改过：
```bash
git fetch origin develop
git diff origin/develop -- <你修改的文件路径>
```
如果输出不为空，说明 develop 上该文件有新改动。**必须先执行**：
```bash
git merge origin/develop
```
解决冲突后再提交，确保你的改动基于最新版本。

### Merge Coordinator 的责任
对每个被 feature 分支修改的文件，检查它在 develop 上自分支点以来是否也被其他提交修改过：
```bash
git log develop --oneline -- <file-path>
```
如果该文件是热点文件（被其他分支也修改过），合并后必须**逐行检查**该文件内容，确认没有内容丢失。

## Red Flags 表

以下想法意味着你正在理性化危险操作——**立即停下来**：

| 想法 | 现实 |
|------|------|
| "这个 merge conflict 我选右边就行" | 必须理解双方改动意图后再选择 |
| "文件变更太多了，应该没问题" | 变更越多越需要逐文件检查 |
| "只是改了个样式，不影响别人" | main.css 类热点文件牵一发动全身 |
| "我 rebase 一下就好了" | rebase 可能导致更难追踪的问题，优先用 merge |
| "先提交再说，有问题再改" | 提交前验证比事后修复成本低 10 倍 |
| "这个文件只有我在改" | 你确认过吗？先 `git fetch && git diff` |
| "反正有 git history 可以恢复" | 发现回退通常滞后很久，恢复代价极高 |
