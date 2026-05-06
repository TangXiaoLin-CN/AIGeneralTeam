"""
GeneralAITeam - Staff Registration Tool.
Handles nickname uniqueness check, registration, and directory creation in one call.

Usage:
    python tools/register-staff.py --name "昵称" --role architect --task "任务描述" --motto "个性签名"
    python tools/register-staff.py --list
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


def load_staff_list():
    if not os.path.exists(STAFF_LIST_PATH):
        return {"employees": []}
    with open(STAFF_LIST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_staff_list(data):
    with open(STAFF_LIST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def list_staff():
    data = load_staff_list()
    if not data["employees"]:
        print("No employees registered yet.")
        return
    print(f"{'Nickname':<10} {'Role':<20} {'Task':<30} {'Status':<12}")
    print("-" * 72)
    for emp in data["employees"]:
        print(f"{emp['nickname']:<10} {emp['role']:<20} {emp['task']:<30} {emp['status']:<12}")


def register(name, role, task, motto):
    data = load_staff_list()

    # Check uniqueness
    existing_names = [emp["nickname"] for emp in data["employees"]]
    if name in existing_names:
        print(f"[ERROR] Nickname '{name}' is already taken.")
        print(f"[INFO] Existing nicknames: {', '.join(existing_names)}")
        sys.exit(1)

    # Validate nickname length (2-5 characters)
    if len(name) < 2 or len(name) > 5:
        print(f"[ERROR] Nickname must be 2-5 characters, got {len(name)}.")
        sys.exit(1)

    # Register in staffList.json
    employee = {
        "nickname": name,
        "role": role,
        "task": task,
        "motto": motto,
        "status": "active",
        "created": datetime.now().isoformat()
    }
    data["employees"].append(employee)
    save_staff_list(data)

    # Create staff directory
    staff_folder = os.path.join(STAFF_DIR, name)
    os.makedirs(staff_folder, exist_ok=True)

    # Create identity card
    identity_path = os.path.join(staff_folder, "identity.md")
    identity_content = f"""# {name}
- **Role**: {role}
- **Motto**: {motto}
- **Task**: {task}
- **Session Start**: {datetime.now().strftime("%Y-%m-%d %H:%M")}
- **Status**: active
"""
    with open(identity_path, "w", encoding="utf-8") as f:
        f.write(identity_content)

    print(f"[OK] Registered '{name}' as {role}")
    print(f"[OK] Created staff/{name}/")
    print(f"[OK] Created staff/{name}/identity.md")


def update_status(name, status):
    data = load_staff_list()
    for emp in data["employees"]:
        if emp["nickname"] == name:
            emp["status"] = status
            save_staff_list(data)
            print(f"[OK] Updated '{name}' status to '{status}'")
            return
    print(f"[ERROR] Employee '{name}' not found.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Staff Registration Tool")
    parser.add_argument("--name", type=str, help="Chinese nickname (2-5 chars)")
    parser.add_argument("--role", type=str, help="Role: architect/engineer/reviewer/merge-coordinator")
    parser.add_argument("--task", type=str, help="Current task description")
    parser.add_argument("--motto", type=str, help="Personal motto/signature phrase")
    parser.add_argument("--list", action="store_true", help="List all registered staff")
    parser.add_argument("--update-status", type=str, help="Update status of a staff member (use with --name)")

    args = parser.parse_args()

    if args.list:
        list_staff()
    elif args.update_status and args.name:
        update_status(args.name, args.update_status)
    elif args.name and args.role and args.task and args.motto:
        register(args.name, args.role, args.task, args.motto)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
