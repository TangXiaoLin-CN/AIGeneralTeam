# Template Development Rules

This file only exists in the **template repository**. It is automatically deleted when creating a project instance.

If you are an AI modifying this template repository, you MUST follow these rules.

## Branch Strategy

This template maintains two branches:
- `develop` — Claude Code version (`.claude/skills/`, `CLAUDE.md`)
- `codebuddy` — CodeBuddy version (`.codebuddy/skills/`, `CODEBUDDY.md`)

When making changes, decide which branch(es) to update:
- **Workflow/role logic changes** → Update both branches (keep in sync)
- **Tool script changes** → Update both branches (keep in sync)
- **Claude Code-specific changes** (hooks, claude-code-log) → `develop` only
- **CodeBuddy-specific changes** (skill format, work-summary emphasis) → `codebuddy` only

## When to Update README

Any of the following changes require updating `README.md` (and `README_EN.md` on develop):

- Adding, removing, or renaming a role (Skill)
- Adding, removing, or renaming a tool (in `tools/`)
- Changing the workflow or process
- Changing the project directory structure
- Modifying the onboarding protocol in significant ways

Changes that do NOT require README updates:
- Bug fixes in existing scripts
- Minor wording improvements in Skills
- Internal refactoring that doesn't change the user-facing structure

## How to Update README

- On `develop` branch: Keep both `README.md` (Chinese) and `README_EN.md` (English) in sync
- On `codebuddy` branch: Update `README.md` only (no English version required)
- Update the project structure diagram if files were added/removed
- Update the "Problems Solved" table if new problems are addressed
- Keep the tone and style consistent with the existing content

## Template vs Instance Files

Files marked as **template-layer** are removed during instance initialization:

| File | Layer | Removed on init? |
|------|-------|-------------------|
| `README.md` | Template | Yes |
| `README_EN.md` | Template | Yes (develop only) |
| `TEMPLATE_DEV.md` | Template | Yes |
| Everything else | Instance | No |

If you add new template-layer files, update `tools/setup_steps/01_init_instance.py` to include them in the cleanup list.

## Key Differences: CodeBuddy vs Claude Code

| Aspect | Claude Code (develop) | CodeBuddy (codebuddy) |
|--------|----------------------|----------------------|
| Skill directory | `.claude/skills/` | `.codebuddy/skills/` |
| Config file | `CLAUDE.md` | `CODEBUDDY.md` |
| Session export | Automatic (Stop hook) | Manual (work-summary.md) |
| Dependencies | `claude-code-log` pip package | None |
| Skill format | YAML frontmatter with `disable-model-invocation` | YAML frontmatter (simplified) |
