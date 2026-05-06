#!/usr/bin/env python3
"""
Git post-merge hook for GeneralAITeam.
合并后自动显示变更范围，帮助发现意外覆盖。
"""

import subprocess
import sys


def main():
    print()
    print("=" * 60)
    print("[POST-MERGE] 合并完成，变更范围如下：")
    print("=" * 60)
    print()

    # 显示合并带来的文件变更
    result = subprocess.run(
        ["git", "diff", "HEAD~1", "--stat"],
        capture_output=True, text=True
    )
    if result.returncode == 0 and result.stdout.strip():
        print(result.stdout)
    else:
        print("（无文件变更）")

    # 检查是否有大规模删除
    result = subprocess.run(
        ["git", "-c", "core.quotePath=false", "diff", "HEAD~1", "--numstat"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        large_deletes = []
        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split("\t")
                if len(parts) == 3:
                    added, deleted, filepath = parts
                    filepath = filepath.strip('"')
                    try:
                        if added != "-" and deleted != "-":
                            del_count = int(deleted)
                            add_count = int(added)
                            if del_count > 50 and del_count > add_count * 3:
                                large_deletes.append((filepath, add_count, del_count))
                    except ValueError:
                        pass

        if large_deletes:
            print()
            print("!" * 60)
            print("[WARNING] 以下文件有大规模删除，可能是隐式回退：")
            print("!" * 60)
            for filepath, added, deleted in large_deletes:
                print(f"  {filepath}: +{added} -{deleted}")
            print()
            print("请逐行检查这些文件，确认没有意外丢失其他人的改动。")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
