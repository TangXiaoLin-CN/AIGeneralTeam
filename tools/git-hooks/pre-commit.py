#!/usr/bin/env python3
"""
Git pre-commit hook for GeneralAITeam.
分支保护 + 热点文件异常删除检测。

Rules:
- main 分支：禁止直接提交
- develop 分支（半保护）：仅允许修改 tasks/、staff/、docs/ 下的文件
- feature 分支：允许所有操作，但检测异常大规模删除
"""

import subprocess
import sys
import os


def get_current_branch():
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        capture_output=True, text=True
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def get_staged_files():
    """获取暂存区中被修改的文件列表及其状态。"""
    result = subprocess.run(
        ["git", "-c", "core.quotePath=false", "diff", "--cached", "--name-status"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        return []
    files = []
    for line in result.stdout.strip().split("\n"):
        if line:
            parts = line.split("\t", 1)
            if len(parts) == 2:
                filepath = parts[1].strip('"')
                files.append((parts[0], filepath))
    return files


ALLOWED_DEVELOP_PREFIXES = ("tasks/", "staff/", "docs/", "tests/")


def main():
    branch = get_current_branch()

    if not branch:
        sys.exit(0)

    # main 分支：禁止直接提交
    if branch == "main" or branch == "master":
        print()
        print("=" * 60)
        print("[COMMIT BLOCKED] 禁止在 main 分支上直接提交")
        print("=" * 60)
        print()
        print("main 分支仅接受通过 merge 合入的代码。")
        print("请切换到 feature 分支或 develop 分支操作。")
        print()
        sys.exit(1)

    staged = get_staged_files()
    if not staged:
        sys.exit(0)

    # develop 分支：半保护
    if branch == "develop":
        forbidden = []
        for status, filepath in staged:
            if not any(filepath.startswith(p) for p in ALLOWED_DEVELOP_PREFIXES):
                # 允许根目录的文档文件
                if filepath in ("CLAUDE.md", "CODEBUDDY.md", "README.md", ".gitignore",
                                "project.config.json", "staffList.json"):
                    continue
                forbidden.append(filepath)

        if forbidden:
            print()
            print("=" * 60)
            print("[COMMIT BLOCKED] develop 分支不允许直接修改代码文件")
            print("=" * 60)
            print()
            print("以下文件不在 develop 分支允许直接修改的范围内：")
            for f in forbidden:
                print(f"  - {f}")
            print()
            print("代码修改请在 feature 分支上操作（使用 worktree 隔离）。")
            print(f"develop 分支仅允许直接修改：{', '.join(ALLOWED_DEVELOP_PREFIXES)} 等管理文件。")
            print()
            sys.exit(1)

    # 所有分支：检测异常大规模删除
    deleted_files = [f for status, f in staged if status == "D"]
    if len(deleted_files) > 5:
        print()
        print("=" * 60)
        print(f"[WARNING] 检测到大规模文件删除（{len(deleted_files)} 个文件）")
        print("=" * 60)
        print()
        print("被删除的文件：")
        for f in deleted_files[:20]:
            print(f"  - {f}")
        if len(deleted_files) > 20:
            print(f"  ... 还有 {len(deleted_files) - 20} 个")
        print()
        print("如果这是预期操作，请使用 git commit --no-verify 跳过此检查。")
        print("如果不是预期操作，请检查是否误删了其他人的文件。")
        print()
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
