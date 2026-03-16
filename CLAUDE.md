# GeneralAITeam - AI Team Workflow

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
3. `/reviewer [branch-name]` - Review completed work
4. `/merge-coordinator [branch-name]` - Merge approved work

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

## Code Style (customize per project)
- Follow the coding standards defined in the specific project's CLAUDE.md
- When this template is used for a specific project, add project-specific rules below

## Language
- Task files, comments, and documentation: use the language preferred by the team
- Code: follow the project's existing language conventions
