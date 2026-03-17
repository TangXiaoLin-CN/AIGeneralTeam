#!/usr/bin/env python3
"""
GeneralAITeam - Session Auto-Logging Script.
Triggered by Claude Code hook (Stop event) or manually to export and denoise
the latest conversation for all active staff members.

Usage:
    python tools/session-end-log.py [--project <path>]

Exit codes:
    0 - Success (exported) or skipped (already exported / dedup)
    1 - No active employees found
    2 - Export failed for all active employees
"""

import argparse
import json
import os
import sys
import subprocess
import time


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

# Minimum seconds between auto-exports for the same staff member.
# Prevents redundant exports when Stop hook fires frequently.
DEDUP_INTERVAL_SECONDS = 300


def log(msg):
    """Print to stderr (hook stdout is reserved for JSON responses)."""
    print(msg, file=sys.stderr)


def get_project_root(project_arg=None):
    """Determine project root from --project arg, env var, or script location."""
    if project_arg:
        return os.path.abspath(project_arg)
    env_root = os.environ.get("CLAUDE_PROJECT_DIR")
    if env_root:
        return os.path.abspath(env_root)
    return DEFAULT_PROJECT_ROOT


def read_hook_stdin():
    """Read hook JSON context from stdin if available.

    Returns dict with hook context, or empty dict if not running as a hook.
    """
    if sys.stdin.isatty():
        return {}
    try:
        raw = sys.stdin.read()
        if raw.strip():
            return json.loads(raw)
    except (json.JSONDecodeError, IOError):
        pass
    return {}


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
        emp["nickname"]
        for emp in data.get("employees", [])
        if emp.get("status") == "active"
    ]


def should_export(project_root, staff_name):
    """Check if export should run (dedup: skip if recently exported).

    Uses a marker file `.last_auto_export` in the staff directory to track
    when the last auto-export was performed.
    """
    staff_dir = os.path.join(project_root, "staff", staff_name)
    marker_file = os.path.join(staff_dir, ".last_auto_export")

    if not os.path.exists(marker_file):
        return True

    try:
        with open(marker_file, "r", encoding="utf-8") as f:
            last_export_time = float(f.read().strip())
        return (time.time() - last_export_time) > DEDUP_INTERVAL_SECONDS
    except (ValueError, IOError):
        return True


def mark_exported(project_root, staff_name):
    """Write export timestamp marker for dedup tracking."""
    staff_dir = os.path.join(project_root, "staff", staff_name)
    marker_file = os.path.join(staff_dir, ".last_auto_export")
    os.makedirs(staff_dir, exist_ok=True)
    try:
        with open(marker_file, "w", encoding="utf-8") as f:
            f.write(str(time.time()))
    except IOError:
        pass


def run_export(project_root, staff_name):
    """Run export_conversation.py --latest --staff <name> --denoise.

    Returns (success: bool, message: str).
    """
    export_script = os.path.join(project_root, "tools", "export_conversation.py")
    if not os.path.isfile(export_script):
        return False, f"Export script not found: {export_script}"

    cmd = [
        sys.executable, export_script,
        "--latest", "--staff", staff_name, "--denoise",
        "--project", project_root,
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=project_root,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return False, "Export timed out after 120s"
    except OSError as e:
        return False, f"Failed to run export: {e}"

    if result.returncode == 0:
        return True, result.stdout.strip()
    return False, result.stderr.strip() or result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(
        description="Auto-export and denoise conversations for active staff."
    )
    parser.add_argument(
        "--project", type=str, default=None,
        help="Project root path (default: auto-detect from script location)",
    )
    args = parser.parse_args()

    project_root = get_project_root(args.project)

    # ── Read hook context from stdin ──
    hook_input = read_hook_stdin()

    # If called from a Stop hook with stop_hook_active=true,
    # exit immediately to avoid infinite loop.
    if hook_input.get("stop_hook_active"):
        sys.exit(0)

    # ── Find active staff ──
    active_staff = get_active_staff(project_root)
    if not active_staff:
        log("[session-end-log] No active employees found. Skipping.")
        sys.exit(1)

    # ── Export for each active staff member ──
    exported_count = 0
    skipped_count = 0
    failed_count = 0

    for name in active_staff:
        if not should_export(project_root, name):
            log(f"[session-end-log] SKIP {name}: recently exported (dedup)")
            skipped_count += 1
            continue

        log(f"[session-end-log] Exporting for {name}...")
        success, message = run_export(project_root, name)

        if success:
            mark_exported(project_root, name)
            exported_count += 1
            log(f"[session-end-log] OK {name}: exported and denoised")
        else:
            failed_count += 1
            log(f"[session-end-log] FAIL {name}: {message}")

    # ── Summary ──
    total = len(active_staff)
    log(
        f"[session-end-log] Done: {exported_count} exported, "
        f"{skipped_count} skipped, {failed_count} failed (of {total} active)"
    )

    if exported_count == 0 and skipped_count == 0:
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
