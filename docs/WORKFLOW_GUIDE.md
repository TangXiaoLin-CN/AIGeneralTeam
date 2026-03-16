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
- Analyze the requirement
- Decompose into tasks
- Create task files in `tasks/`
- Update `PROJECT_STATE.md`

### 3. Implement tasks
Start a **new Claude session** for each task:
```
/engineer task-001
```
The engineer will:
- Read the task file
- Create a feature branch
- Implement the requirements
- Commit and mark for review

### 4. Review completed work
```
/reviewer task-001
```
The reviewer will:
- Check the code against requirements
- Verify boundaries and interfaces
- Write review comments in the task file
- Mark as `approved` or `changes_requested`

### 5. Merge approved work
```
/merge-coordinator task-001
```
The coordinator will:
- Merge the feature branch to develop
- Resolve any conflicts
- Update project state

### 6. Check progress
```
/architect "status"
```

## Key Principles

### Why separate sessions?
Each AI session is like a new employee with limited memory. By using separate sessions:
- Each session has a focused, clean context
- No risk of context overflow causing information loss
- Tasks can be parallelized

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
