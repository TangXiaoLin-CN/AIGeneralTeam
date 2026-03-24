import subprocess
import os

project_root = r"d:\AI Project\GeneralAITeam"

# Stage all new/modified files
result = subprocess.run(
    ["git", "add", "-A"],
    cwd=project_root,
    capture_output=True,
    text=True
)
print("git add:", result.returncode, result.stdout, result.stderr)

# Commit
result = subprocess.run(
    ["git", "commit", "-m", "feat: adapt template for CodeBuddy\n\n- Add .codebuddy/skills/ with all 5 roles (architect/engineer/tester/reviewer/merge-coordinator)\n- Add CODEBUDDY.md as main config (replaces CLAUDE.md)\n- Remove claude-code-log dependency from tools/\n- Replace Stop hook with manual work-summary workflow\n- Update README.md and docs/WORKFLOW_GUIDE.md for CodeBuddy\n- Update TEMPLATE_DEV.md with branch strategy docs"],
    cwd=project_root,
    capture_output=True,
    text=True
)
print("git commit:", result.returncode)
print("stdout:", result.stdout)
print("stderr:", result.stderr)
