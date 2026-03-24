#!/usr/bin/env python3
"""
GeneralAITeam - Session End Reminder (CodeBuddy Version).

In CodeBuddy, there is no automatic Stop hook. This script serves as a
manual reminder tool to check if active staff members have written their
work summaries.

Usage:
    python tools/session-end-log.py [--project <path>]

Run this manually at the end of a session to check session logging status.
"""

import argparse
import json
import os
import sys
from datetime import datetime


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)


def get_project_root(project_arg=None):
    """Determine project root from --project arg or script location."""
    if project_arg:
        return os.path.abspath(project_arg)
    return DEFAULT_PROJECT_ROOT


def get_active_staff(project_root):
    """Get list of active staff nicknames from staffList.json."""
    staff_list_path = os.path.join(project_root, "staffList.json")
    if not os.path.exists(staff_list_path):
        return []
    try:
        with open(staff_list_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return []
    return [
        emp
        for emp in data.get("employees", [])
        if emp.get("status") == "active"
    ]


def check_work_summary(project_root, staff_name):
    """Check if a staff member has written a work summary."""
    summary_path = os.path.join(project_root, "staff", staff_name, "work-summary.md")
    if not os.path.isfile(summary_path):
        return False, None
    mtime = os.path.getmtime(summary_path)
    mod_time = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
    return True, mod_time


def main():
    parser = argparse.ArgumentParser(
        description="Check session logging status for active staff (CodeBuddy version)."
    )
    parser.add_argument(
        "--project", type=str, default=None,
        help="Project root path (default: auto-detect from script location)",
    )
    args = parser.parse_args()

    project_root = get_project_root(args.project)

    print(f"\n{'='*60}")
    print("Session End Check - GeneralAITeam (CodeBuddy)")
    print(f"{'='*60}")
    print(f"Project: {project_root}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    active_staff = get_active_staff(project_root)
    if not active_staff:
        print("[INFO] No active employees found.")
        print("[INFO] All sessions appear to be completed.")
        sys.exit(0)

    print(f"Active employees: {len(active_staff)}")
    print()

    needs_summary = []
    for emp in active_staff:
        name = emp["nickname"]
        role = emp.get("role", "unknown")
        has_summary, mod_time = check_work_summary(project_root, name)

        if has_summary:
            print(f"  [OK] {name} ({role}) — work-summary.md 已存在 (更新于 {mod_time})")
        else:
            print(f"  [!!] {name} ({role}) — 尚未写 work-summary.md")
            needs_summary.append(name)

    print()

    if needs_summary:
        print("=" * 60)
        print("提醒：以下员工尚未写工作总结：")
        for name in needs_summary:
            print(f"  - {name}")
        print()
        print("请在 CodeBuddy 对话中要求 AI 执行以下操作：")
        print()
        for name in needs_summary:
            print(f'  "请将你的工作总结写入 staff/{name}/work-summary.md"')
        print()
        print("[NOTE] CodeBuddy 不支持自动会话导出。")
        print("[NOTE] 工作总结是唯一的交接文档，请确保在会话结束前完成。")
        sys.exit(1)
    else:
        print("[OK] 所有活跃员工均已有工作总结。")
        print("[INFO] 如需更新，请在对话中要求 AI 更新 work-summary.md。")
        sys.exit(0)


if __name__ == "__main__":
    main()
