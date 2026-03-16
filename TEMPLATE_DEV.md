# Template Development Rules

This file only exists in the **template repository**. It is automatically deleted when creating a project instance.

If you are an AI modifying this template repository, you MUST follow these rules.

## When to Update README

Any of the following changes require updating BOTH `README.md` and `README_EN.md`:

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

- Keep both language versions in sync (README.md = Chinese, README_EN.md = English)
- Update the project structure diagram if files were added/removed
- Update the "Problems Solved" table if new problems are addressed
- Keep the tone and style consistent with the existing content

## Template vs Instance Files

Files marked as **template-layer** are removed during instance initialization:

| File | Layer | Removed on init? |
|------|-------|-------------------|
| `README.md` | Template | Yes |
| `README_EN.md` | Template | Yes |
| `TEMPLATE_DEV.md` | Template | Yes |
| Everything else | Instance | No |

If you add new template-layer files, update `tools/setup.py` to include them in the cleanup list.
