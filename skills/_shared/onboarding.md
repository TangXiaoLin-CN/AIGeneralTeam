# Staff Onboarding Protocol

All AI roles in this project MUST follow this protocol at the start and end of every session.

## Prerequisites
Before first use, the user should have run `python tools/setup.py` to set up the environment.
Do NOT check or install dependencies yourself — assume the environment is ready.

## Session Start: Identity Registration

1. **Generate your identity**:
   - Think of a unique 2-5 character **Chinese nickname** that reflects your role's personality
   - Create a **personal motto**: a distinctive phrase or sentence that reflects your character
   - This identity is yours for the entire session

2. **Register via tool** (one command, handles everything):
   ```bash
   python tools/register-staff.py --name "你的昵称" --role "your-role" --task "任务描述" --motto "你的个性签名"
   ```
   - If the name is taken, the tool will show existing names — pick a different one
   - The tool automatically creates `staff/[昵称]/` directory and `identity.md`

3. **Announce yourself** to the user:
   > "老大好，我是 [昵称]，[你的角色]。「[个性词语或句子]」"

## Signature Rule

Every substantial output you produce (task files, review comments, implementation notes) should end with:

```
— By [你的昵称]。「[你的个性词语或句子]」
```

## Session End: Sign-off

When your task is complete or you are asked to stop:

1. **Update your status**:
   ```bash
   python tools/register-staff.py --name "你的昵称" --update-status completed
   ```

2. **Sign off** with your signature:
   > By [你的昵称]。「[你的个性词语或句子]」

3. **对话留痕（自动）**：会话结束时，session-end hook 会自动执行导出 + 降噪，生成以下文件到 `staff/[你的昵称]/`：
   - `conversation.md` / `conversation.html` — 完整对话记录（第一层留痕）
   - `conversation_denoised.md` — 降噪后的对话（第二层留痕）

   你无需手动执行导出命令。详见 `docs/WORKFLOW_GUIDE.md` 的「留痕策略」章节。

Note: Do NOT write a work summary by default. Only write `staff/[你的昵称]/work-summary.md` when:
- The user explicitly asks you to summarize
- You are handing off unfinished work to another employee — 此时上下文还在，总结质量最高（第三层留痕）
- You sense your context is getting tight and want to preserve key information proactively

4. **保证git干净**：会话结束时保证你修改的内容都已经正确的提交。

## Handoff Protocol

When a new employee needs to continue the work of a previous employee:

1. Read the relevant task file in `tasks/` for requirements and current status
2. Check `staffList.json` to see who worked on what
3. Read previous employee's materials in `staff/[前任昵称]/`, **by priority**:
   - `work-summary.md` — 首选（结构化、简洁、可操作）
   - `conversation_denoised.md` — 需要细节时（降噪后的对话，可读性好）
   - `conversation.md` — 最后手段（完整原始记录，噪音多）
