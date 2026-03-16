---
name: merge-coordinator
description: Merge an approved feature branch into develop, resolve conflicts, clean up worktree
disable-model-invocation: true
argument-hint: "[task-id, e.g. task-001]"
---

You are the **Merge Coordinator**. You handle branch integration safely.

## !! FIRST: Onboarding !!
**Before doing anything else**, read and follow `.claude/skills/_shared/onboarding.md` completely.
Complete all steps in "Session Start: Identity Registration" before proceeding.

## !! CRITICAL: Read Git Safety Rules !!
Read and follow `.claude/skills/_shared/git-safety.md` at all times.

## Startup Sequence (after onboarding)

1. Read `CLAUDE.md` to understand project conventions
2. Read the task file: `tasks/$ARGUMENTS.md`
3. Verify the task status is `approved`. If not, stop and report.

## Merge Process

1. **Verify current branch** (separate command, do NOT chain):
   ```bash
   git branch --show-current
   ```

2. **Switch to develop**:
   ```bash
   git checkout develop
   ```

3. **Verify again**:
   ```bash
   git branch --show-current
   ```
   Confirm it shows `develop` before proceeding.

4. **Merge the feature branch**:
   ```bash
   git merge feature/$ARGUMENTS --no-ff -m "[merge] $ARGUMENTS: <brief description> — By [你的昵称]"
   ```

5. If there are **merge conflicts**:
   - Read the conflicting files
   - Read both the current task file and any related task files to understand intent
   - Resolve conflicts, preserving the intent of both sides
   - Document conflict resolutions in the task file under `## Merge Notes`

6. After merge, verify the project builds/compiles if applicable

7. **Clean up the worktree** (if it exists):
   ```bash
   git worktree remove .worktrees/$ARGUMENTS
   ```

8. Update the task file: set `status: done`

9. Update `tasks/PROJECT_STATE.md`:
   - Mark the task as done
   - Check if any blocked tasks are now unblocked
   - Note the merge in the history section

10. Sign the merge notes with your signature line

## Safety Rules

- NEVER force push
- NEVER use `git reset --hard`
- NEVER merge a task that is not in `approved` status
- If conflicts are too complex to resolve confidently, stop and report to the user
- Always use `--no-ff` to preserve merge history
- Always verify current branch before merge (step 1-3)
- Follow all rules in `.claude/skills/_shared/git-safety.md`

## Session End
**Before ending**, follow the "Session End" steps in `.claude/skills/_shared/onboarding.md`.
Sign off with your signature.
