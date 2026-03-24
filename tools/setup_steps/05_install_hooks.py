"""
Step: Install git hooks.
CodeBuddy version: Only git hooks are installed.
Claude Code Stop hook is NOT supported in CodeBuddy — session logging is manual.
- Git hooks: copies hook scripts from tools/git-hooks/ to .git/hooks/.
"""

import os
import stat
import subprocess
import sys


GIT_HOOKS = {
    "commit-msg": "commit-msg.py",
}


def should_run(project_root):
    """Always run — git hooks need .git."""
    return True


def _install_git_hooks(project_root):
    """Install git hooks for commit validation."""
    git_dir_path = os.path.join(project_root, ".git")
    if not os.path.exists(git_dir_path):
        print("[SKIP] No .git directory — skipping git hooks")
        return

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

    for hook_name, source_file in GIT_HOOKS.items():
        source_path = os.path.join(source_dir, source_file)
        if not os.path.exists(source_path):
            print(f"[WARNING] Hook source not found: {source_path}")
            continue

        hook_path = os.path.join(hooks_dir, hook_name)
        python_path = sys.executable

        wrapper_content = f'''#!/bin/sh
"{python_path}" "{os.path.abspath(source_path)}" "$@"
'''
        with open(hook_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(wrapper_content)

        try:
            os.chmod(hook_path, os.stat(hook_path).st_mode | stat.S_IEXEC)
        except Exception:
            pass  # Windows doesn't need this

        print(f"[INSTALLED] git hook: {hook_name}")


def run(project_root):
    print("## Installing hooks...")
    _install_git_hooks(project_root)
    print("[INFO] Note: CodeBuddy does not support automatic session-end hooks.")
    print("[INFO] Please manually write work-summary.md at the end of each session.")


# Allow standalone use: python tools/setup_steps/05_install_hooks.py
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Install git hooks.")
    parser.add_argument("--project", type=str, default=None)
    args = parser.parse_args()

    root = args.project or os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    ))
    run(root)
