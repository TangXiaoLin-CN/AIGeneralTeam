# GeneralAITeam - AI Team Workflow

## First Time Setup
If `TEMPLATE_DEV.md` exists in the project root, this is an uninitialized template copy.
Run `python tools/setup.py` to initialize as a project instance before doing anything else.

## Overview
This project uses a multi-role AI team workflow to manage software development tasks.
Each AI session acts as a specific role (Architect, Engineer, Reviewer) with clear responsibilities.

## Roles
- **Architect**: Plans, decomposes tasks, designs interfaces, reviews completed work
- **Engineer**: Implements a single task on an isolated branch
- **Reviewer**: Reviews code quality, consistency, and correctness
- **Merge Coordinator**: Handles branch merging and conflict resolution

## Workflow
1. `/architect` - Create task decomposition and plan
2. `/engineer [task-id]` - Implement a specific task on a new branch
3. `/reviewer [task-id]` - Review completed work
4. `/merge-coordinator [task-id]` - Merge approved work

## Task File Convention
- All tasks are stored in `tasks/` directory
- Global state is tracked in `tasks/PROJECT_STATE.md`
- Each task follows the template in `tasks/templates/task-template.md`
- Task status flow: `pending` -> `in_progress` -> `review` -> `approved` / `changes_requested` -> `done`

## Git Convention
- Main branch: `main` (stable, merged code only)
- Dev branch: `develop` (integration branch)
- Feature branches: `feature/task-XXX` (one per task)
- Commit message format: `[task-XXX] brief description`

## Project Rules
When making structural changes, read and follow `.claude/skills/_shared/project-rules.md`.

## Code Style (customize per project)
<!-- Add your project-specific coding standards below -->

## Language
- **All conversation, task files, comments, documentation, and commit messages MUST be in Chinese (中文)**
- Code identifiers (variable names, function names, etc.) use English
- Code comments: Chinese
