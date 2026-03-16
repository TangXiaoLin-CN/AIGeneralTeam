"""
GeneralAITeam - One-time environment setup script.
Run this once when first setting up the project.

Usage:
    python tools/setup.py
"""

import subprocess
import sys
import os
import json


def check_python():
    print(f"[OK] Python {sys.version.split()[0]}")


def check_and_install_package(package_name, pip_name=None):
    pip_name = pip_name or package_name
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", pip_name],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            # Extract version from pip show output
            for line in result.stdout.splitlines():
                if line.startswith("Version:"):
                    version = line.split(":")[1].strip()
                    print(f"[OK] {pip_name} {version}")
                    return True
        print(f"[MISSING] {pip_name} - installing...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", pip_name],
            check=True
        )
        print(f"[INSTALLED] {pip_name}")
        return True
    except subprocess.CalledProcessError:
        print(f"[ERROR] Failed to install {pip_name}")
        return False


def check_git():
    try:
        result = subprocess.run(
            ["git", "--version"], capture_output=True, text=True
        )
        print(f"[OK] {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("[ERROR] git not found")
        return False


def init_project_structure(project_root):
    """Ensure all required directories and files exist."""
    dirs = ["staff", "tasks", "tasks/templates", "tools", "docs"]
    for d in dirs:
        path = os.path.join(project_root, d)
        os.makedirs(path, exist_ok=True)

    # Initialize staffList.json if not exists
    staff_list_path = os.path.join(project_root, "staffList.json")
    if not os.path.exists(staff_list_path):
        with open(staff_list_path, "w", encoding="utf-8") as f:
            json.dump({"employees": []}, f, ensure_ascii=False, indent=2)
        print("[CREATED] staffList.json")
    else:
        print("[OK] staffList.json exists")


def main():
    print("=" * 50)
    print("GeneralAITeam - Environment Setup")
    print("=" * 50)
    print()

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    print("## Checking prerequisites...")
    check_python()
    check_git()
    print()

    print("## Checking dependencies...")
    check_and_install_package("claude-code-log", "claude-code-log")
    print()

    print("## Checking project structure...")
    init_project_structure(project_root)
    print()

    print("=" * 50)
    print("Setup complete!")
    print("=" * 50)


if __name__ == "__main__":
    main()
