"""
GeneralAITeam - Conversation Export Tool.
Wraps claude-code-log CLI to export session conversations to staff directories.

Usage:
    python tools/export_conversation.py --list [--project <path>]
    python tools/export_conversation.py --session <id> --staff <name> [--denoise] [--project <path>]
    python tools/export_conversation.py --latest --staff <name> [--denoise] [--project <path>]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
STAFF_LIST_PATH = os.path.join(PROJECT_ROOT, "staffList.json")
STAFF_DIR = os.path.join(PROJECT_ROOT, "staff")


def check_claude_code_log_installed() -> bool:
    """Check if claude-code-log is installed and available."""
    if shutil.which("claude-code-log"):
        return True
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", "claude-code-log"],
            capture_output=True, text=True
        )
        return result.returncode == 0
    except Exception:
        return False


def get_project_sessions_dir(project_path: str = ".") -> str:
    """Get the claude sessions directory for a given project path.

    The path encoding rule: path separators and special characters are replaced with '-'.
    Sessions are stored at: ~/.claude/projects/<encoded-project-path>/
    """
    abs_path = os.path.abspath(project_path)
    # Encode the project path: replace path separators and special chars with '-'
    encoded = re.sub(r"[/\\:. ]", "-", abs_path)
    # Remove leading/trailing dashes
    encoded = encoded.strip("-")
    claude_dir = os.path.join(Path.home(), ".claude", "projects", encoded)
    return claude_dir


def list_sessions(project_path: str = ".") -> list[dict]:
    """列出指定项目的所有可用会话。

    Returns:
        list of dict, 每个 dict 包含 session_id, date, summary 等信息
    """
    sessions_dir = get_project_sessions_dir(project_path)

    if not os.path.isdir(sessions_dir):
        print(f"[WARN] No sessions directory found: {sessions_dir}")
        print(f"[INFO] This may mean no Claude sessions exist for project: {os.path.abspath(project_path)}")
        return []

    sessions = []
    for filename in sorted(os.listdir(sessions_dir)):
        if filename.endswith(".jsonl"):
            session_id = filename[:-6]  # Remove .jsonl extension
            filepath = os.path.join(sessions_dir, filename)
            stat = os.stat(filepath)
            size_kb = stat.st_size / 1024

            # Try to read first line for summary info
            summary = ""
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    first_line = f.readline().strip()
                    if first_line:
                        data = json.loads(first_line)
                        # Extract summary from first message if available
                        if isinstance(data, dict):
                            msg = data.get("message", {})
                            content = msg.get("content", "")
                            if isinstance(content, str):
                                summary = content[:80]
                            elif isinstance(content, list):
                                for block in content:
                                    if isinstance(block, dict) and block.get("type") == "text":
                                        summary = block.get("text", "")[:80]
                                        break
            except (json.JSONDecodeError, UnicodeDecodeError, KeyError):
                pass

            mod_time = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")

            sessions.append({
                "session_id": session_id,
                "date": mod_time,
                "mtime": stat.st_mtime,
                "size_kb": round(size_kb, 1),
                "summary": summary,
                "filepath": filepath,
            })

    # Sort by modification time (raw timestamp), newest first
    sessions.sort(key=lambda s: s["mtime"], reverse=True)
    return sessions


def validate_staff(staff_name: str) -> str:
    """Validate that a staff member exists. Returns the staff directory path."""
    staff_folder = os.path.join(STAFF_DIR, staff_name)
    if not os.path.isdir(staff_folder):
        # Check if staff is registered
        if not os.path.exists(STAFF_LIST_PATH):
            print(f"[ERROR] Staff list not found: {STAFF_LIST_PATH}")
            print(f"[INFO] Run setup first or register a staff member.")
            sys.exit(1)
        with open(STAFF_LIST_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        names = [emp["nickname"] for emp in data.get("employees", [])]
        if staff_name not in names:
            print(f"[ERROR] Staff '{staff_name}' is not registered.")
            print(f"[INFO] Registered staff: {', '.join(names) if names else '(none)'}")
            print(f"[INFO] Register first: python tools/register-staff.py --name \"{staff_name}\" --role <role> --task <task> --motto <motto>")
            sys.exit(1)
        # Directory missing but registered - create it
        os.makedirs(staff_folder, exist_ok=True)
    return staff_folder


def find_session_file(session_id: str, project_path: str = ".") -> str:
    """Find the .jsonl file for a given session ID."""
    sessions_dir = get_project_sessions_dir(project_path)
    filepath = os.path.join(sessions_dir, f"{session_id}.jsonl")
    if not os.path.isfile(filepath):
        print(f"[ERROR] Session file not found: {filepath}")
        print(f"[INFO] Use --list to see available sessions.")
        sys.exit(1)
    return filepath


def export_session(session_id: str, staff_name: str,
                   project_path: str = ".",
                   denoise: bool = False) -> str:
    """导出指定会话到员工目录。

    Returns:
        导出的文件路径
    """
    if not check_claude_code_log_installed():
        print("[ERROR] claude-code-log is not installed.")
        print("[INFO] Install it with: pip install claude-code-log")
        sys.exit(1)

    staff_folder = validate_staff(staff_name)
    session_file = find_session_file(session_id, project_path)

    md_output = os.path.join(staff_folder, "conversation.md")
    html_output = os.path.join(staff_folder, "conversation.html")

    # Export as MD
    print(f"[INFO] Exporting session {session_id} as Markdown...")
    md_result = subprocess.run(
        ["claude-code-log", session_file, "--format", "md", "-o", md_output],
        capture_output=True, text=True
    )
    if md_result.returncode != 0:
        print(f"[ERROR] Failed to export MD: {md_result.stderr.strip()}")
        sys.exit(1)
    print(f"[OK] Exported MD to {md_output}")

    # Export as HTML
    print(f"[INFO] Exporting session {session_id} as HTML...")
    html_result = subprocess.run(
        ["claude-code-log", session_file, "--format", "html", "-o", html_output],
        capture_output=True, text=True
    )
    if html_result.returncode != 0:
        print(f"[ERROR] Failed to export HTML: {html_result.stderr.strip()}")
        sys.exit(1)
    print(f"[OK] Exported HTML to {html_output}")

    # Optional denoise
    if denoise:
        denoise_script = os.path.join(SCRIPT_DIR, "denoise_md.py")
        if not os.path.isfile(denoise_script):
            print(f"[WARN] Denoise script not found: {denoise_script}")
            print(f"[INFO] Skipping denoise. It may not be implemented yet (task-001).")
        else:
            denoise_output = os.path.join(staff_folder, "conversation_denoised.md")
            print(f"[INFO] Running denoise on {md_output}...")
            denoise_result = subprocess.run(
                [sys.executable, denoise_script, md_output, "-o", denoise_output],
                capture_output=True, text=True
            )
            if denoise_result.returncode != 0:
                print(f"[WARN] Denoise failed: {denoise_result.stderr.strip()}")
            else:
                print(f"[OK] Denoise completed: {denoise_output}")

    return md_output


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="Export Claude Code conversations to staff directories."
    )
    parser.add_argument("--list", action="store_true",
                        help="List all available sessions for the project")
    parser.add_argument("--session", type=str,
                        help="Session ID to export")
    parser.add_argument("--latest", action="store_true",
                        help="Export the latest session")
    parser.add_argument("--staff", type=str,
                        help="Staff nickname (target directory)")
    parser.add_argument("--denoise", action="store_true",
                        help="Run denoise after export")
    parser.add_argument("--project", type=str, default=".",
                        help="Project path (default: current directory)")

    args = parser.parse_args()

    # Mode: --list
    if args.list:
        sessions = list_sessions(args.project)
        if not sessions:
            print("[INFO] No sessions found.")
            return
        print(f"\n{'Session ID':<40} {'Date':<18} {'Size':<10} {'Summary'}")
        print("-" * 100)
        for s in sessions:
            summary = s["summary"][:40] + "..." if len(s["summary"]) > 40 else s["summary"]
            print(f"{s['session_id']:<40} {s['date']:<18} {s['size_kb']:>6.1f} KB  {summary}")
        print(f"\nTotal: {len(sessions)} session(s)")
        return

    # Mode: --session or --latest (requires --staff)
    if args.session or args.latest:
        if not args.staff:
            print("[ERROR] --staff is required when exporting a session.")
            sys.exit(1)

        if args.latest:
            sessions = list_sessions(args.project)
            if not sessions:
                print("[ERROR] No sessions found for this project.")
                sys.exit(1)
            session_id = sessions[0]["session_id"]
            print(f"[INFO] Latest session: {session_id}")
        else:
            session_id = args.session

        output = export_session(session_id, args.staff, args.project, args.denoise)
        print(f"\n[DONE] Export complete: {output}")
        return

    # No valid mode specified
    parser.print_help()


if __name__ == "__main__":
    main()
