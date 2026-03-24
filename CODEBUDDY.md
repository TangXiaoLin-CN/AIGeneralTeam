# GeneralAITeam - AI Team Workflow

## First Time Setup
If `TEMPLATE_DEV.md` exists in the project root, this is an uninitialized template copy.
Run `python tools/setup.py` to initialize as a project instance before doing anything else.

## Overview
This project uses a multi-role AI team workflow to manage software development tasks.
Each AI session acts as a specific role (Architect, Engineer, Reviewer) with clear responsibilities.

## Roles
- **Architect**: Plans, decomposes tasks, designs interfaces, assesses risks
- **Engineer**: Implements a single task on an isolated branch, writes unit tests
- **Tester**: Designs acceptance criteria and test cases, guides human through testing
- **Reviewer**: Reviews code quality, test coverage, and correctness
- **Merge Coordinator**: Handles branch merging and conflict resolution

## Workflow
Use the following skills (via CodeBuddy skill system) to trigger each role:
1. `architect` skill - Create task decomposition and plan
2. `engineer` skill with task-id argument - Implement a specific task on a new branch
3. `tester` skill with task-id argument - Design test cases and guide human testing
4. `reviewer` skill with task-id argument - Review code and test quality
5. `merge-coordinator` skill with task-id argument - Merge approved work

> **How to use skills in CodeBuddy**: In the chat panel, type `/` to open the skill list,
> select the skill you want to activate, then provide the required arguments.
> Alternatively, you can copy the content of `.codebuddy/skills/<role>/SKILL.md` and
> paste it as a system prompt at the start of a new conversation.

## Task File Convention
- All tasks are stored in `tasks/` directory
- Global state is tracked in `tasks/PROJECT_STATE.md`
- Each task follows the template in `tasks/templates/task-template.md`
- Task status flow: `pending` -> `in_progress` -> `review` -> `testing` -> `approved` / `changes_requested` -> `done`
- Test logs are stored as `tasks/task-XXX-test-log.md`

## Git Convention
- Main branch: `main` (stable, merged code only)
- Dev branch: `develop` (integration branch)
- Feature branches: `feature/task-XXX` (one per task)
- Worktrees: `.worktrees/task-XXX/` (isolated working directory per task)
- Commit message format: `[task-XXX] brief description`
- **Git safety rules**: ALL roles MUST read `.codebuddy/skills/_shared/git-safety.md`
- **Parallel work**: Multiple engineers can work simultaneously — each uses a separate worktree

## Project Rules
When making structural changes, read and follow `.codebuddy/skills/_shared/project-rules.md`.

## Code Style (customize per project)
<!-- Add your project-specific coding standards below -->

## Language
- **All conversation, task files, comments, documentation, and commit messages MUST be in Chinese (中文)**
- Code identifiers (variable names, function names, etc.) use English
- Code comments: Chinese
