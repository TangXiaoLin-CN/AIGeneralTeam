"""
Step: Check and install Python package dependencies.
"""

import subprocess
import sys


# List of required packages: (display_name, pip_name)
REQUIRED_PACKAGES = [
    ("claude-code-log", "claude-code-log"),
]


def should_run(project_root):
    return True


def run(project_root):
    print("## Checking dependencies...")
    for display_name, pip_name in REQUIRED_PACKAGES:
        _check_and_install(pip_name)


def _check_and_install(pip_name):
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
