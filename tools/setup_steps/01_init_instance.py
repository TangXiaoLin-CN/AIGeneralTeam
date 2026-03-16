"""
Step: Initialize instance from template.
Removes template-layer files and creates a fresh git repo.
Only runs when TEMPLATE_DEV.md is detected (first use from template copy).
"""

import os
import stat
import subprocess
import shutil


TEMPLATE_FILES = [
    "README.md",
    "README_EN.md",
    "TEMPLATE_DEV.md",
]


def should_run(project_root):
    """Only run if this is still a template (not yet initialized as instance)."""
    return os.path.exists(os.path.join(project_root, "TEMPLATE_DEV.md"))


def run(project_root):
    print("## Initializing as project instance...")
    print("[INFO] Detected template repository, converting to instance...")

    # Remove template-layer files
    for filename in TEMPLATE_FILES:
        filepath = os.path.join(project_root, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            print(f"[REMOVED] {filename}")

    # Remove template git history
    git_dir = os.path.join(project_root, ".git")
    if os.path.exists(git_dir):
        # On Windows, .git files may be read-only; fix permissions before removing
        def on_rm_error(func, path, exc_info):
            os.chmod(path, stat.S_IWRITE)
            func(path)
        shutil.rmtree(git_dir, onexc=on_rm_error)
        print("[REMOVED] .git (template history)")

    # Initialize fresh git repo
    subprocess.run(["git", "init"], cwd=project_root, capture_output=True)
    subprocess.run(["git", "checkout", "-b", "main"], cwd=project_root, capture_output=True)
    print("[CREATED] Fresh git repository on 'main' branch")

    # Initial commit + develop branch
    subprocess.run(["git", "add", "-A"], cwd=project_root, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "Initialize project from GeneralAITeam template"],
        cwd=project_root, capture_output=True
    )
    subprocess.run(["git", "checkout", "-b", "develop"], cwd=project_root, capture_output=True)
    print("[CREATED] 'develop' branch")
