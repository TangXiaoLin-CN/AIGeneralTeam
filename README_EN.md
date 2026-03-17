# GeneralAITeam

> Manage AI like a real team — A generalized multi-role AI collaboration framework

## Origin

Through practical experience using Large Language Models (LLMs) for programming, we discovered a core truth:

**Every AI conversation is essentially a brilliant but completely memoryless temp worker.**

They have broad knowledge and strong coding abilities, but they never become "senior employees" — they won't remember your project conventions, won't maintain consistent code style, and will lose information and go in circles on bugs once their context is exhausted.

Existing AI programming tools (CLAUDE.md, Memory, Skills, etc.) are essentially **optimizing the onboarding process for this "perpetual new hire."**

So why not take it further — **manage AI using the same methods we use to manage real engineering teams?**

That's how this project was born.

## What Is This

GeneralAITeam is a **template repository** that defines a standardized multi-role AI collaboration workflow:

- **Architect**: Global planning, task decomposition, interface design, risk assessment
- **Engineer**: Implements a single task on an isolated branch, writes unit tests
- **Tester**: Designs acceptance criteria, creates user-friendly test cases, guides human testing
- **Reviewer**: Code review, test coverage checking, quality assurance
- **Merge Coordinator**: Branch merging and conflict resolution

Each role is an independent AI session, collaborating through **standardized task files** and **Git branches**.

## Problems Solved

| Problem | Traditional AI Coding | GeneralAITeam Solution |
|---------|---|---|
| Inconsistent code style | Style varies per conversation | CLAUDE.md standards + signed work |
| Context loss | AI forgets and loops on long conversations | Task decomposition, one task per session |
| No traceability | Can't tell which conversation produced which code | Staff identity system + work records |
| Difficult handoff | New conversation can't inherit previous progress | Structured work summaries + denoised logs |
| Uncontrolled quality | No review process | Reviewer role + standardized review flow |
| Testing & debugging out of control | AI loops on bugs, debug history lost with context | Tester role + persistent test logs + stuck protocol |
| Unfamiliar technical domains | User can't judge if AI's fix direction is correct | Tester writes plain-language acceptance criteria + Architect risk warnings |
| Non-reusable workflow | Configure from scratch for every project | Templated, copy and go |

## Core Philosophy

```
You are no longer "the person who writes code"
You are a tech lead managing a team of "extremely capable but memoryless temp workers"

Core competencies shift from "coding speed" to:
├── Architecture design — modules must be independent enough for AI to work efficiently
├── Task decomposition — each task must be clear and self-contained
├── Quality control — review AI output, ensure global consistency
└── Domain knowledge — knowing "what to build" matters more than "how to build"
```

## Usage

### 1. Copy the template
Copy this repository to your project directory.

### 2. First launch
Launch Claude Code in the project directory. The Architect will automatically perform first-time initialization (clean template files, install dependencies, initialize Git).

### 3. Start working
```bash
/architect "your requirement description"    # Plan and decompose tasks
/engineer task-001                           # New session, implement task
/tester task-001                             # New session, design tests + human testing
/reviewer task-001                           # New session, review code
/merge-coordinator task-001                  # New session, merge branch
```

See [docs/WORKFLOW_GUIDE.md](docs/WORKFLOW_GUIDE.md) for the detailed guide.

## Project Structure

```
GeneralAITeam/
├── CLAUDE.md                         ← Project standards (customize your rules)
├── .claude/skills/
│   ├── _shared/
│   │   ├── onboarding.md             ← Shared onboarding protocol
│   │   └── project-rules.md          ← Project-level rules
│   ├── architect/SKILL.md            ← Architect role definition
│   ├── engineer/SKILL.md             ← Engineer role definition
│   ├── tester/SKILL.md               ← Tester role definition
│   ├── reviewer/SKILL.md             ← Reviewer role definition
│   └── merge-coordinator/SKILL.md    ← Merge Coordinator role definition
├── tools/
│   ├── setup.py                      ← First-time environment setup
│   ├── register-staff.py             ← Staff registration tool
│   ├── denoise_md.py                 ← Conversation log denoiser
│   ├── export_conversation.py        ← Session export tool
│   ├── test_denoise.py               ← Denoiser integration test
│   └── session-end-log.py            ← Session-end auto-logging script
├── tasks/
│   ├── PROJECT_STATE.md              ← Global status board
│   └── templates/task-template.md    ← Standardized task template
├── staff/                            ← Staff work records
├── tests/
│   ├── test_denoise_md.py            ← Denoiser unit tests
│   └── test_export_conversation.py   ← Export script unit tests
├── staffList.json                    ← Staff registry
└── docs/WORKFLOW_GUIDE.md            ← Usage guide
```

## Use Cases

This is a **tech-stack agnostic** generalized framework, suitable for:
- Unity game development
- Web frontend/backend development
- Mobile development
- Any software project requiring multi-module collaboration

Adapt to different tech stacks by customizing the coding standards in `CLAUDE.md`.

## License

MIT
