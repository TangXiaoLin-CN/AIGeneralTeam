"""
Step: Install git hooks for commit validation.
Copies hook scripts from tools/git-hooks/ to .git/hooks/.
"""

import os
import stat
import shutil
import subprocess
import sys


HOOKS = {
    "commit-msg": "commit-msg.py",
}


def should_run(project_root):
    """Run if .git directory exists (i.e., git is initialized)."""
    git_dir = os.path.join(project_root, ".git")
    return os.path.exists(git_dir)


def run(project_root):
    print("## Installing git hooks...")

    # Find the git hooks directory
    # Use git rev-parse to handle worktrees correctly
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        capture_output=True, text=True, cwd=project_root
    )
    if result.returncode != 0:
        print("[ERROR] Could not determine .git directory")
        return

    git_dir = os.path.join(project_root, result.stdout.strip())
    hooks_dir = os.path.join(git_dir, "hooks")
    os.makedirs(hooks_dir, exist_ok=True)

    source_dir = os.path.join(project_root, "tools", "git-hooks")

    for hook_name, source_file in HOOKS.items():
        source_path = os.path.join(source_dir, source_file)
        if not os.path.exists(source_path):
            print(f"[WARNING] Hook source not found: {source_path}")
            continue

        # Create a wrapper shell script that calls the Python hook
        hook_path = os.path.join(hooks_dir, hook_name)
        python_path = sys.executable

        # Write a cross-platform wrapper
        wrapper_content = f'''#!/bin/sh
"{python_path}" "{os.path.abspath(source_path)}" "$@"
'''
        with open(hook_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(wrapper_content)

        # Make executable (Unix)
        try:
            os.chmod(hook_path, os.stat(hook_path).st_mode | stat.S_IEXEC)
        except Exception:
            pass  # Windows doesn't need this

        print(f"[INSTALLED] git hook: {hook_name}")
