# GeneralAITeam Workflow Guide

## Quick Start

### 1. Start a new project
Copy this template to your project directory, then customize:
- `CLAUDE.md` - Add your project-specific coding standards
- `tasks/PROJECT_STATE.md` - Fill in project name and description

### 2. Plan the work
```
/architect "Your requirement description here"
```
The architect will:
- Register as a staff member (create identity in `staff/`)
- Analyze the requirement
- Decompose into tasks
- Create task files in `tasks/`
- Update `PROJECT_STATE.md`
- Write work summary before signing off

### 3. Implement tasks
Start a **new Claude session** for each task:
```
/engineer task-001
```
The engineer will:
- Register as a staff member with a unique nickname
- Read the task file and create a feature branch
- Implement the requirements
- Commit and mark for review
- Write work summary for handoff

### 4. Review completed work
```
/reviewer task-001
```
The reviewer will:
- Register as a staff member
- Read the engineer's work summary (not just the diff)
- Check the code against requirements
- Write review comments in the task file
- Mark as `approved` or `changes_requested`

### 5. Merge approved work
```
/merge-coordinator task-001
```
The coordinator will:
- Register as a staff member
- Merge the feature branch to develop
- Resolve any conflicts
- Update project state

### 6. Check progress
```
/architect "status"
```

## Staff System

### How it works
Every AI session creates a unique identity (2-5 character Chinese nickname) and registers in the `staff/` folder. This provides:

- **Traceability**: Every action is signed, you know who did what
- **Handoff**: When a new employee takes over, they read the previous employee's work summary
- **Debugging**: If something went wrong, you can trace back to the specific session

### Staff folder structure
```
staff/
├── 云舟/                    ← An architect session
│   ├── identity.md          ← Who they are, what role
│   ├── work-summary.md      ← Structured summary (KEY handoff document)
│   ├── conversation.html    ← Full conversation log (archive)
│   └── conversation.md      ← Full conversation log (archive)
├── 铁锤/                    ← An engineer session
│   ├── identity.md
│   ├── work-summary.md
│   ├── conversation.html
│   └── conversation.md
└── ...
```

### What to use for handoff
```
work-summary.md    ← READ THIS FIRST (concise, structured, actionable)
conversation.md    ← Only if work-summary lacks specific details (verbose, noisy)
```

### Conversation log export
Conversation logs are exported using `claude-code-log` (https://github.com/daaain/claude-code-log).
This tool converts Claude Code's internal JSONL transcripts into readable HTML/MD format.

Note: Full export may need to be run manually after the session ends, since the
transcript file may still be locked during the session. The employee will note
this in their work-summary if manual export is needed.

## Key Principles

### Why separate sessions?
Each AI session is like a new employee with limited memory. By using separate sessions:
- Each session has a focused, clean context
- No risk of context overflow causing information loss
- Tasks can be parallelized

### Why work summaries instead of raw logs?
Raw conversation logs are 80%+ noise (tool calls, file reads, intermediate output).
Work summaries are structured, concise, and contain only actionable information.
Full logs are kept as archival backup for when you need to dig deeper.

### Why strict boundaries?
Engineers working in isolation might accidentally break other modules.
Boundaries prevent this by explicitly defining what's off-limits.

### Why interfaces first?
Defining interfaces before implementation means:
- Engineers can work in parallel without coordination
- Modules will connect correctly when merged
- Changes to one module don't cascade to others

## Customization

### For Unity Projects
Add to `CLAUDE.md`:
```markdown
## Unity Specific Rules
- Use _camelCase for private fields
- Inherit SingletonMono<T> for managers
- Use UniTask instead of coroutines
- No GC Alloc in Update loops
```

### For Web Projects
Add to `CLAUDE.md`:
```markdown
## Web Specific Rules
- Use TypeScript strict mode
- Components follow atomic design pattern
- API follows RESTful conventions
```

### For any other project type
Customize `CLAUDE.md` with your specific tech stack, conventions, and rules.
