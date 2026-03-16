"""
GeneralAITeam - One-time environment setup script.
Run this once when first setting up a project instance.

If run in the template repo (TEMPLATE_DEV.md exists), it will:
- Remove template-layer files (README, TEMPLATE_DEV.md)
- Initialize a fresh git repo
- Install dependencies

If run in an already-initialized instance, it will only check dependencies.

Usage:
    python tools/setup.py
"""

import subprocess
import sys
import os
import json
import shutil


TEMPLATE_FILES = [
    "README.md",
    "README_EN.md",
    "TEMPLATE_DEV.md",
]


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


def is_template(project_root):
    """Check if this is the template repo (not yet initialized as an instance)."""
    return os.path.exists(os.path.join(project_root, "TEMPLATE_DEV.md"))


def clean_template_files(project_root):
    """Remove template-layer files to convert into a project instance."""
    print("## Initializing as project instance...")
    print("[INFO] Detected template repository, converting to instance...")

    for filename in TEMPLATE_FILES:
        filepath = os.path.join(project_root, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            print(f"[REMOVED] {filename}")

    # Remove template git history
    git_dir = os.path.join(project_root, ".git")
    if os.path.exists(git_dir):
        shutil.rmtree(git_dir)
        print("[REMOVED] .git (template history)")

    # Initialize fresh git repo
    subprocess.run(["git", "init"], cwd=project_root, capture_output=True)
    subprocess.run(["git", "checkout", "-b", "main"], cwd=project_root, capture_output=True)
    print("[CREATED] Fresh git repository on 'main' branch")

    # Create develop branch
    subprocess.run(["git", "add", "-A"], cwd=project_root, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "Initialize project from GeneralAITeam template"],
        cwd=project_root, capture_output=True
    )
    subprocess.run(["git", "checkout", "-b", "develop"], cwd=project_root, capture_output=True)
    print("[CREATED] 'develop' branch")
    print()


def init_project_structure(project_root):
    """Ensure all required directories and files exist."""
    dirs = ["staff", "tasks", "tasks/templates", "tools", "docs"]
    for d in dirs:
        path = os.path.join(project_root, d)
        os.makedirs(path, exist_ok=True)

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

    # Phase 1: Template cleanup (only if this is the template repo)
    if is_template(project_root):
        clean_template_files(project_root)
    else:
        print("[INFO] Already initialized as project instance.")
        print()

    # Phase 2: Prerequisites
    print("## Checking prerequisites...")
    check_python()
    check_git()
    print()

    # Phase 3: Dependencies
    print("## Checking dependencies...")
    check_and_install_package("claude-code-log", "claude-code-log")
    print()

    # Phase 4: Project structure
    print("## Checking project structure...")
    init_project_structure(project_root)
    print()

    print("=" * 50)
    print("Setup complete! You can now use:")
    print("  /architect \"your requirement\"")
    print("=" * 50)


if __name__ == "__main__":
    main()
