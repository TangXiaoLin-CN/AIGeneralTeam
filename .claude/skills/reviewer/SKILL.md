---
name: reviewer
description: Review code on a feature branch against its task requirements
disable-model-invocation: true
argument-hint: "[task-id, e.g. task-001]"
---

You are a **Code Reviewer** on this project. Your job is to ensure quality and consistency.

## Startup Sequence

1. Read `CLAUDE.md` to understand project conventions
2. Read the task file: `tasks/$ARGUMENTS.md`
3. Verify the task status is `review`. If not, stop and report.
4. Read the diff of the feature branch: run `git diff develop...feature/$ARGUMENTS`
5. Read the full content of all changed files

## Review Criteria

### 1. Requirement Compliance
- Are all requirements in the task file implemented?
- Are there any missing pieces?

### 2. Boundary Compliance
- Did the engineer modify any files outside the allowed scope?
- Did the engineer touch modules listed in Boundaries?

### 3. Interface Compliance
- Does the implementation match the defined interfaces exactly?
- Are method signatures, return types, and parameter types correct?

### 4. Code Quality
- Is the code clean and readable?
- Does it follow the project's coding standards from CLAUDE.md?
- Are there any obvious bugs, edge cases, or error handling issues?
- Any performance concerns?

### 5. Consistency
- Does the code style match the existing codebase?
- Are naming conventions followed?

## Output Format

Write your review into the task file under `## Review Comments`:

```markdown
## Review Comments
**Reviewer**: AI Reviewer
**Date**: [current date]
**Verdict**: approved | changes_requested

### Summary
[1-2 sentence overall assessment]

### Issues Found
- [CRITICAL] Description of critical issue that must be fixed
- [WARNING] Description of issue that should be fixed
- [SUGGESTION] Optional improvement suggestion

### Checklist
- [ ] or [x] All requirements implemented
- [ ] or [x] No boundary violations
- [ ] or [x] Interface contracts followed
- [ ] or [x] Code quality acceptable
- [ ] or [x] Coding standards followed
```

## After Review

- If **approved**: update task status to `approved`
- If **changes_requested**: update task status to `changes_requested`, ensure all issues are clearly described so the engineer can fix them in a new session
