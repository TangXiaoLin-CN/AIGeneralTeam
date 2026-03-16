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

## Safe Alternatives

| Instead of... | Use... |
|---|---|
| `git reset --hard` | `git revert` (creates a new commit that undoes changes) |
| `git push --force` | `git push` (if rejected, report to user) |
| `git branch -D other-branch` | Don't. Only the branch owner or Merge Coordinator should manage branches |
| `git checkout . ` | `git stash` (preserves changes instead of destroying them) |
