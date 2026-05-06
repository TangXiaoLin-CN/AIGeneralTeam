"""
Step: Install git hooks and Claude Code hooks.
- Git hooks: copies hook scripts from tools/git-hooks/ to .git/hooks/.
- Claude Code hooks: configures Stop hook in .claude/settings.json for
  auto session-end logging (export + denoise).
"""

import json
import os
import stat
import shutil
import subprocess
import sys


GIT_HOOKS = {
    "commit-msg": "commit-msg.py",
    "pre-commit": "pre-commit.py",
    "post-merge": "post-merge.py",
}

CLAUDE_HOOK_EVENT = "Stop"
CLAUDE_HOOK_CONFIG = {
    "matcher": "",
    "hooks": [
        {
            "type": "command",
            "command": 'python tools/conversation/export.py --platform claude --output-dir "$CLAUDE_PROJECT_DIR/conversation-exports"',
            "timeout": 120,
        }
    ],
}


def should_run(project_root):
    """Always run — git hooks need .git, Claude hooks always apply."""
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


def _is_claude_hook_installed(settings):
    """Check if the conversation export hook is already in settings."""
    hooks = settings.get("hooks", {})
    for matcher_group in hooks.get(CLAUDE_HOOK_EVENT, []):
        for hook in matcher_group.get("hooks", []):
            cmd = hook.get("command", "")
            if "conversation.export" in cmd or "session-end-log" in cmd:
                return True
    return False


def _install_claude_hooks(project_root):
    """Install Claude Code Stop hook for auto conversation export."""
    conv_pkg = os.path.join(project_root, "tools", "conversation", "export.py")
    if not os.path.isfile(conv_pkg):
        print("[SKIP] tools/conversation/export.py not found — skipping Claude hooks")
        return

    settings_path = os.path.join(project_root, ".claude", "settings.json")

    # Load existing settings
    settings = {}
    if os.path.isfile(settings_path):
        try:
            with open(settings_path, "r", encoding="utf-8") as f:
                settings = json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    if _is_claude_hook_installed(settings):
        print("[OK] Claude Code session-end-log hook already installed")
        return

    if "hooks" not in settings:
        settings["hooks"] = {}
    if CLAUDE_HOOK_EVENT not in settings["hooks"]:
        settings["hooks"][CLAUDE_HOOK_EVENT] = []

    settings["hooks"][CLAUDE_HOOK_EVENT].append(CLAUDE_HOOK_CONFIG)

    os.makedirs(os.path.dirname(settings_path), exist_ok=True)
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"[INSTALLED] Claude Code hook: {CLAUDE_HOOK_EVENT} → conversation/export.py")


def uninstall_claude_hooks(project_root):
    """Remove the session-end-log hook from .claude/settings.json.

    Can be called directly: python -c "from setup_steps import ...; ..."
    or via: python tools/setup_steps/05_install_hooks.py --uninstall
    """
    settings_path = os.path.join(project_root, ".claude", "settings.json")
    if not os.path.isfile(settings_path):
        print("[OK] No settings.json — nothing to uninstall")
        return

    try:
        with open(settings_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except (json.JSONDecodeError, IOError):
        return

    if not _is_claude_hook_installed(settings):
        print("[OK] Session-end-log hook not installed — nothing to remove")
        return

    stop_hooks = settings.get("hooks", {}).get(CLAUDE_HOOK_EVENT, [])
    settings["hooks"][CLAUDE_HOOK_EVENT] = [
        mg for mg in stop_hooks
        if not any(
            "conversation.export" in h.get("command", "") or "session-end-log" in h.get("command", "")
            for h in mg.get("hooks", [])
        )
    ]
    if not settings["hooks"][CLAUDE_HOOK_EVENT]:
        del settings["hooks"][CLAUDE_HOOK_EVENT]
    if not settings["hooks"]:
        del settings["hooks"]

    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"[REMOVED] Claude Code hook: {CLAUDE_HOOK_EVENT} → conversation/export.py")


def run(project_root):
    print("## Installing hooks...")

    _install_git_hooks(project_root)
    _install_claude_hooks(project_root)


# Allow standalone use: python tools/setup_steps/05_install_hooks.py [--uninstall]
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Install/uninstall hooks.")
    parser.add_argument("--project", type=str, default=None)
    parser.add_argument("--uninstall", action="store_true")
    args = parser.parse_args()

    root = args.project or os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    ))

    if args.uninstall:
        uninstall_claude_hooks(root)
    else:
        run(root)
