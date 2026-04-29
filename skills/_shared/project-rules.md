# Project Rules

Rules that apply to all roles working in this project instance.

## Skill Editing
- **技能源文件在 `skills/` 目录**（不是 `.claude/skills/`）
- 修改技能后必须运行 `python tools/sync-skills.py` 同步到各平台
- `.claude/skills/`、`.cursor/rules/`、`.codebuddy/rules/` 和 `CODEBUDDY.md` 均为 **自动生成文件**，不要直接编辑

## Documentation Sync
- If you modify any Skill file, tool, or workflow, update `docs/WORKFLOW_GUIDE.md` accordingly.
- If this is the template repository (check: does `TEMPLATE_DEV.md` exist?), also follow rules in `TEMPLATE_DEV.md`.

## File Ownership
- `tasks/PROJECT_STATE.md` is maintained by the **Architect**（规划变更）and **Merge Coordinator**（合并完成后更新任务状态、解除阻塞）
- `staffList.json` is maintained by `tools/register-staff.py` only — do not edit manually
- Task files (`tasks/task-*.md`) follow the template at `tasks/templates/task-template.md`
- `project.config.json` is configured during setup and maintained by project admin
- `skills/` source files are the single source of truth for all AI role skills

## Directory Conventions
- 设计文档放 `docs/specs/`
- 实施计划放 `docs/plans/`
- 项目资产（UI 参考图等）放 `docs/assets/`
- 测试截图放 `tests/screenshots/task-XXX/`
