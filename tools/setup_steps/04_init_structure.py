"""
Step: Ensure all required project directories and files exist.
"""

import os
import json


REQUIRED_DIRS = [
    "staff",
    "tasks",
    "tasks/templates",
    "tools",
    "docs",
    "tests",
]


def should_run(project_root):
    return True


def run(project_root):
    print("## Checking project structure...")

    # Ensure directories
    for d in REQUIRED_DIRS:
        path = os.path.join(project_root, d)
        os.makedirs(path, exist_ok=True)

    # Ensure staffList.json
    staff_list_path = os.path.join(project_root, "staffList.json")
    if not os.path.exists(staff_list_path):
        with open(staff_list_path, "w", encoding="utf-8") as f:
            json.dump({"employees": []}, f, ensure_ascii=False, indent=2)
        print("[CREATED] staffList.json")
    else:
        print("[OK] staffList.json exists")
