"""
GeneralAITeam - Environment Setup Dispatcher.
Run this once when first setting up a project instance.

This script discovers and runs all setup steps in tools/setup_steps/.
Each step module must implement:
  - should_run(project_root) -> bool
  - run(project_root) -> None

Steps are executed in alphabetical order by filename.

Usage:
    python tools/setup.py
"""

import importlib
import os
import sys


def get_project_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def discover_steps(steps_dir):
    """Find all step modules in setup_steps/, sorted alphabetically."""
    steps = []
    for filename in sorted(os.listdir(steps_dir)):
        if filename.endswith(".py") and not filename.startswith("_"):
            module_name = filename[:-3]
            steps.append(module_name)
    return steps


def main():
    print("=" * 50)
    print("GeneralAITeam - Environment Setup")
    print("=" * 50)
    print()

    project_root = get_project_root()
    steps_dir = os.path.join(project_root, "tools", "setup_steps")

    # Add project root to path so imports work
    sys.path.insert(0, os.path.join(project_root, "tools"))

    steps = discover_steps(steps_dir)

    for step_name in steps:
        module = importlib.import_module(f"setup_steps.{step_name}")

        if module.should_run(project_root):
            module.run(project_root)
            print()
        else:
            print(f"[SKIP] {step_name}")
            print()

    print("=" * 50)
    print("Setup complete! You can now use:")
    print("  /architect \"your requirement\"")
    print("=" * 50)


if __name__ == "__main__":
    main()
