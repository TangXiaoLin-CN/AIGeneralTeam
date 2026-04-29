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

## Supported AI Platforms

| Platform | Support Level |
|----------|--------------|
| Claude Code | Full (native skills) |
| Cursor | Full (auto-generated rules) |
| Codebuddy | Full (auto-generated rules) |

All platforms are synchronized from a single source of truth (`skills/`) via `python tools/sync-skills.py`.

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
| Git implicit rollbacks | Merges silently lose code | Hot file protection + pre-commit/post-merge hooks + pre-merge checklist |
| Non-reusable workflow | Configure from scratch for every project | Templated, copy and go + self-bootstrapping sync tools |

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

### 2. Initialize
```bash
# Windows
setup.bat

# macOS / Linux
./setup.sh

# Or directly
python tools/setup.py
```

### 3. Sync skills to your platform
```bash
python tools/sync-skills.py
```

### 4. Start working
Each role supports full name, single-letter alias, and Chinese alias:
```bash
/architect "your requirement"    # or /a or /架构
/engineer task-001               # or /e or /工程
/tester task-001                 # or /t or /测试
/reviewer task-001               # or /r or /审查
/merge-coordinator task-001      # or /m or /合并
```

### 5. Workflow status flow
```
pending → in_progress → testing → review → approved → done
                ↑           |         |
                └───────────┘         |
                (test failed)         |
                ↑                     |
                └─────────────────────┘
                (review failed, may set needs_retest)
```

See [docs/WORKFLOW_GUIDE.md](docs/WORKFLOW_GUIDE.md) for the detailed guide.

## Project Structure

```
GeneralAITeam/
├── CLAUDE.md                         ← Project standards (customize your rules)
├── CODEBUDDY.md                      ← Codebuddy context (auto-generated)
├── project.config.json               ← Project configuration
├── setup.bat / setup.sh              ← Platform-agnostic initialization scripts
├── skills/                           ← Skill source files (single source of truth)
│   ├── _shared/
│   │   ├── onboarding.md             ← Shared onboarding protocol
│   │   ├── project-rules.md          ← Project-level rules
│   │   ├── git-safety.md             ← Git safety rules + hot file protection + worktree safety
│   │   ├── verification-protocol.md  ← Verification discipline
│   │   ├── tdd-discipline.md         ← Test-driven development
│   │   ├── stuck-protocol.md         ← Systematic debugging protocol
│   │   ├── receiving-review-protocol.md ← Code review reception (anti-performative)
│   │   ├── writing-plans.md          ← Executable implementation plans
│   │   └── parallel-dispatch.md      ← Parallel failure investigation
│   ├── architect/SKILL.md
│   ├── engineer/SKILL.md
│   ├── tester/SKILL.md
│   ├── reviewer/SKILL.md
│   └── merge-coordinator/SKILL.md
├── .claude/skills/                   ← Claude Code skills (auto-generated)
├── .cursor/rules/                    ← Cursor rules (auto-generated)
├── .codebuddy/rules/                 ← Codebuddy rules (auto-generated)
├── tools/
│   ├── setup.py                      ← First-time environment setup
│   ├── sync-skills.py                ← Sync skills/ → platform-specific formats
│   ├── sync-template.py              ← Pull updates from template repo
│   ├── diff-from-template.py         ← Identify improvements to feed back to template
│   ├── register-staff.py             ← Staff registration tool
│   ├── build_executables.py          ← Package tools as standalone executables
│   ├── platform_adapters/            ← Platform-specific sync adapters
│   ├── conversation/                 ← Conversation export adapters (pluggable)
│   ├── git-hooks/                    ← Git hook scripts (pre-commit, commit-msg, post-merge)
│   └── setup_steps/                  ← Modular setup steps
├── tasks/
│   ├── PROJECT_STATE.md              ← Global status board
│   └── templates/task-template.md    ← Standardized task template
├── staff/                            ← Staff identity and work records
├── docs/
│   ├── WORKFLOW_GUIDE.md             ← Detailed workflow guide
│   ├── specs/                        ← Design documents
│   ├── plans/                        ← Implementation plans
│   └── assets/                       ← Project documentation assets
├── tests/
│   └── screenshots/                  ← Test screenshots
└── staffList.json                    ← Staff registry
```

## Built-in Methodologies

| Methodology | Source | Integration Point |
|-------------|--------|-------------------|
| Brainstorming (single question + hard gates) | superpowers | Architect |
| TDD (red-green-refactor) | superpowers | Engineer (_shared/tdd-discipline.md) |
| Verification Protocol (Iron Law + Gate Function) | superpowers | All roles (_shared/verification-protocol.md) |
| Stuck Protocol (3-attempt limit + handoff) | superpowers | Engineer/Tester (_shared/stuck-protocol.md) |
| Receiving Review Protocol (anti-performative) | superpowers | Engineer (_shared/receiving-review-protocol.md) |
| Executable Plans (zero-context, no placeholders) | superpowers | Architect (_shared/writing-plans.md) |
| Parallel Dispatch (domain-based investigation) | superpowers | All roles (_shared/parallel-dispatch.md) |
| Hot File Protection + Worktree Safety | Original | Git Safety + Merge Coordinator |
| CSO Principle (trigger-only descriptions) | superpowers | All skill frontmatter |

## Extending to New Platforms

1. Create `tools/platform_adapters/your_platform_adapter.py` implementing `PlatformAdapter`
2. Register in `tools/platform_adapters/__init__.py`
3. Run `python tools/sync-skills.py`

## Use Cases

This is a **tech-stack agnostic** generalized framework, suitable for:
- Unity game development
- Web frontend/backend development
- Mobile development
- Any software project requiring multi-module collaboration

Adapt to different tech stacks by customizing the coding standards in `CLAUDE.md`.

**Not suitable for:**
- Single-file edits, quick fixes (just ask AI directly)
- Non-code creative/documentation projects
- Teams unfamiliar with basic Git operations

## License

MIT
