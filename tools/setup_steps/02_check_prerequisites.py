"""
Step: Check prerequisites (Python, Git).
"""

import subprocess
import sys


def should_run(project_root):
    return True


def run(project_root):
    print("## Checking prerequisites...")

    # Python
    print(f"[OK] Python {sys.version.split()[0]}")

    # Git
    try:
        result = subprocess.run(
            ["git", "--version"], capture_output=True, text=True
        )
        print(f"[OK] {result.stdout.strip()}")
    except FileNotFoundError:
        print("[ERROR] git not found - please install git first")
