"""
GeneralAITeam - Work Summary Helper (CodeBuddy Version).

In the CodeBuddy environment, automatic conversation export is not supported.
This tool helps manage staff work summaries manually.

Usage:
    python tools/export_conversation.py --list [--project <path>]
    python tools/export_conversation.py --summary --staff <name> [--project <path>]
    python tools/export_conversation.py --init-summary --staff <name> [--project <path>]

Note:
    For conversation logging in CodeBuddy, please manually copy important
    conversation content and save it to staff/<nickname>/work-summary.md.
"""

import argparse
import json
import os
import sys
from datetime import datetime


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
STAFF_LIST_PATH = os.path.join(PROJECT_ROOT, "staffList.json")
STAFF_DIR = os.path.join(PROJECT_ROOT, "staff")


def list_staff(project_root: str) -> list:
    """列出所有已注册员工及其工作总结状态。"""
    staff_list_path = os.path.join(project_root, "staffList.json")
    if not os.path.exists(staff_list_path):
        print(f"[WARN] staffList.json not found: {staff_list_path}")
        return []

    with open(staff_list_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    employees = data.get("employees", [])
    result = []
    for emp in employees:
        name = emp.get("nickname", "")
        staff_dir = os.path.join(project_root, "staff", name)
        summary_path = os.path.join(staff_dir, "work-summary.md")
        has_summary = os.path.isfile(summary_path)
        result.append({
            "nickname": name,
            "role": emp.get("role", ""),
            "task": emp.get("task", ""),
            "status": emp.get("status", ""),
            "has_summary": has_summary,
        })
    return result


def validate_staff(staff_name: str, project_root: str) -> str:
    """Validate that a staff member exists. Returns the staff directory path."""
    staff_folder = os.path.join(project_root, "staff", staff_name)
    staff_list_path = os.path.join(project_root, "staffList.json")

    if not os.path.exists(staff_list_path):
        print(f"[ERROR] Staff list not found: {staff_list_path}")
        sys.exit(1)

    with open(staff_list_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    names = [emp["nickname"] for emp in data.get("employees", [])]
    if staff_name not in names:
        print(f"[ERROR] Staff '{staff_name}' is not registered.")
        print(f"[INFO] Registered staff: {', '.join(names) if names else '(none)'}")
        sys.exit(1)

    os.makedirs(staff_folder, exist_ok=True)
    return staff_folder


def show_summary(staff_name: str, project_root: str):
    """显示员工的工作总结内容。"""
    staff_folder = validate_staff(staff_name, project_root)
    summary_path = os.path.join(staff_folder, "work-summary.md")

    if not os.path.isfile(summary_path):
        print(f"[INFO] No work summary found for '{staff_name}'.")
        print(f"[INFO] Expected path: {summary_path}")
        print(f"[INFO] Ask the AI to write a work summary at the end of the session.")
        return

    print(f"\n{'='*60}")
    print(f"Work Summary: {staff_name}")
    print(f"{'='*60}")
    with open(summary_path, "r", encoding="utf-8") as f:
        print(f.read())


def init_summary(staff_name: str, project_root: str):
    """为员工创建工作总结模板文件（如果不存在）。"""
    staff_folder = validate_staff(staff_name, project_root)
    summary_path = os.path.join(staff_folder, "work-summary.md")

    if os.path.isfile(summary_path):
        print(f"[INFO] Work summary already exists: {summary_path}")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    template = f"""# 工作总结 - {staff_name}

**创建时间**: {now}
**角色**: （由 AI 填写）
**任务**: （由 AI 填写）

## 已完成工作

（由 AI 在会话结束时填写）

## 关键决策

（由 AI 填写重要的设计决策和原因）

## 遗留问题

（由 AI 填写未解决的问题和建议）

## 交接信息

（由 AI 填写，供下一个员工参考）
"""
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(template)

    print(f"[OK] Created work summary template: {summary_path}")
    print(f"[INFO] Ask the AI to fill in this template at the end of the session.")


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="Work Summary Helper for CodeBuddy environment."
    )
    parser.add_argument("--list", action="store_true",
                        help="List all staff members and their summary status")
    parser.add_argument("--summary", action="store_true",
                        help="Show work summary for a staff member")
    parser.add_argument("--init-summary", action="store_true",
                        help="Create work summary template for a staff member")
    parser.add_argument("--staff", type=str,
                        help="Staff nickname")
    parser.add_argument("--project", type=str, default=".",
                        help="Project path (default: current directory)")

    args = parser.parse_args()
    project_root = os.path.abspath(args.project)

    # Mode: --list
    if args.list:
        staff_list = list_staff(project_root)
        if not staff_list:
            print("[INFO] No staff registered.")
            return
        print(f"\n{'昵称':<12} {'角色':<20} {'状态':<12} {'工作总结':<10} 任务")
        print("-" * 80)
        for s in staff_list:
            has_summary = "✓ 有" if s["has_summary"] else "✗ 无"
            task_short = s["task"][:30] + "..." if len(s["task"]) > 30 else s["task"]
            print(f"{s['nickname']:<12} {s['role']:<20} {s['status']:<12} {has_summary:<10} {task_short}")
        print(f"\nTotal: {len(staff_list)} staff member(s)")
        print("\n[NOTE] In CodeBuddy, conversation export is manual.")
        print("[NOTE] Ask the AI to write work-summary.md at the end of each session.")
        return

    # Mode: --summary or --init-summary (requires --staff)
    if args.summary or args.init_summary:
        if not args.staff:
            print("[ERROR] --staff is required.")
            sys.exit(1)

        if args.summary:
            show_summary(args.staff, project_root)
        else:
            init_summary(args.staff, project_root)
        return

    # No valid mode specified
    parser.print_help()


if __name__ == "__main__":
    main()
