#!/usr/bin/env python3
"""
Git pre-commit hook for GeneralAITeam.
Ensures that the committer is registered in staffList.json.

This hook checks:
1. The commit message contains "By [nickname]"
2. The nickname exists in staffList.json

If either check fails, the commit is rejected with a clear error message.

Installation: This hook is automatically installed by tools/setup.py
"""

import subprocess
import json
import os
import sys
import re


def get_project_root():
    """Find the project root by looking for staffList.json."""
    # In a worktree, we need to find the main project root
    result = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        git_common = result.stdout.strip()
        # git-common-dir returns the shared .git directory
        # Project root is its parent
        project_root = os.path.dirname(os.path.abspath(git_common))
        if os.path.exists(os.path.join(project_root, "staffList.json")):
            return project_root

    # Fallback: walk up from current directory
    current = os.getcwd()
    while current != os.path.dirname(current):
        if os.path.exists(os.path.join(current, "staffList.json")):
            return current
        current = os.path.dirname(current)

    return None


def get_commit_message():
    """Read the commit message from the file passed by git."""
    # For pre-commit hook, we need to check staged changes
    # The commit message is not available in pre-commit hook,
    # so we use commit-msg hook instead
    msg_file = sys.argv[1] if len(sys.argv) > 1 else None
    if msg_file and os.path.exists(msg_file):
        with open(msg_file, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def load_staff_list(project_root):
    staff_list_path = os.path.join(project_root, "staffList.json")
    if not os.path.exists(staff_list_path):
        return []
    with open(staff_list_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [emp["nickname"] for emp in data.get("employees", [])]


def extract_nickname(commit_message):
    """Extract nickname from 'By [nickname]' pattern in commit message."""
    # Match patterns like "By 云舟" or "— By 云舟"
    match = re.search(r'By\s+([^\s。.]+)', commit_message)
    if match:
        return match.group(1)
    return None


def main():
    commit_message = get_commit_message()
    if not commit_message:
        # If we can't read the message, don't block (graceful degradation)
        sys.exit(0)

    # Skip merge commits and initial commits
    if commit_message.startswith("Merge ") or commit_message.startswith("Initial ") or commit_message.startswith("Initialize "):
        sys.exit(0)

    project_root = get_project_root()
    if not project_root:
        # Can't find project root, don't block
        sys.exit(0)

    # Check for nickname in commit message
    nickname = extract_nickname(commit_message)
    if not nickname:
        print()
        print("=" * 60)
        print("[COMMIT REJECTED] 提交信息中缺少员工签名")
        print("=" * 60)
        print()
        print("提交信息必须包含 'By [你的昵称]' 格式的签名。")
        print("格式示例: [task-001] 实现功能 — By 云舟")
        print()
        print("如果你还没有注册，请先运行:")
        print('  python tools/register-staff.py --name "昵称" --role "角色" --task "任务" --motto "签名"')
        print()
        sys.exit(1)

    # Check if nickname is registered
    registered_names = load_staff_list(project_root)
    if registered_names and nickname not in registered_names:
        print()
        print("=" * 60)
        print(f"[COMMIT REJECTED] 员工 '{nickname}' 未注册")
        print("=" * 60)
        print()
        print(f"提交信息中的签名 '{nickname}' 不在 staffList.json 中。")
        print(f"已注册的员工: {', '.join(registered_names)}")
        print()
        print("请先注册:")
        print(f'  python tools/register-staff.py --name "{nickname}" --role "角色" --task "任务" --motto "签名"')
        print()
        sys.exit(1)

    # Warning for commits without task prefix (non-blocking)
    if not re.match(r'\[(task-|merge|fix|feat|docs|refactor)', commit_message, re.IGNORECASE):
        print()
        print("[WARNING] 提交信息建议以 [task-XXX]、[merge]、[fix] 等前缀开头。")
        print(f"当前提交信息: {commit_message[:80].strip()}")
        print()

    # All checks passed
    sys.exit(0)


if __name__ == "__main__":
    main()
