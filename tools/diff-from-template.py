#!/usr/bin/env python3
"""
模板回馈工具：分析实例与模板的差异，帮助识别可以回馈到模板的改进。

用法:
    python tools/diff-from-template.py [--category CATEGORY]

分析流程:
    1. 对比当前实例与 template/main 的差异
    2. 将差异按文件类型分类
    3. 标记哪些是「通用改进」（可回馈）vs「项目特定改动」（不可回馈）
"""
import argparse
import subprocess
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def run_git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + list(args),
        capture_output=True, text=True,
        cwd=str(repo_root()), encoding="utf-8"
    )


TEMPLATE_CATEGORIES = {
    "framework": {
        "label": "框架文件",
        "description": "模板核心文件，改进通常可以回馈",
        "patterns": ["CLAUDE.md", "CODEBUDDY.md", ".gitignore", "TEMPLATE_DEV.md"],
    },
    "skills": {
        "label": "技能文件",
        "description": "AI 角色技能定义，通用改进可回馈",
        "patterns": ["skills/"],
    },
    "tools": {
        "label": "工具脚本",
        "description": "自动化工具，bug 修复和新功能可回馈",
        "patterns": ["tools/"],
    },
    "templates": {
        "label": "任务模板",
        "description": "任务模板结构改进可回馈",
        "patterns": ["tasks/templates/"],
    },
    "docs": {
        "label": "文档",
        "description": "通用文档改进可回馈",
        "patterns": ["docs/"],
    },
    "project-specific": {
        "label": "项目特定",
        "description": "项目特定内容，不应回馈到模板",
        "patterns": ["tasks/task-", "tasks/PROJECT_STATE.md", "staff/", "project.config.json"],
    },
}


def categorize_file(filepath: str) -> str:
    """将文件路径归类到模板分类。"""
    for cat_id, cat in TEMPLATE_CATEGORIES.items():
        for pattern in cat["patterns"]:
            if filepath.startswith(pattern) or filepath == pattern:
                return cat_id
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser(description="分析可回馈到模板的改进")
    parser.add_argument(
        "--category",
        choices=list(TEMPLATE_CATEGORIES.keys()) + ["all"],
        default="all",
        help="只显示特定分类的差异",
    )
    args = parser.parse_args()

    # 检查 template 远端
    result = run_git("remote", "get-url", "template")
    if result.returncode != 0:
        print("错误: 未找到 template 远端。")
        print("请运行: git remote add template <template-repo-url>")
        return 1

    # 获取最新模板
    run_git("fetch", "template")

    # 获取实例相对于模板的改动（实例做了什么模板没有的）
    result = run_git("diff", "--name-status", "template/main...HEAD")
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return 1

    if not result.stdout.strip():
        print("当前实例与模板没有差异。")
        return 0

    categorized = {}
    for line in result.stdout.strip().splitlines():
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) < 2:
            continue
        status, filepath = parts[0], parts[1]
        cat = categorize_file(filepath)
        if cat not in categorized:
            categorized[cat] = []
        categorized[cat].append((status, filepath))

    print("=" * 60)
    print("实例改进分析（相对于模板）")
    print("=" * 60)

    for cat_id, cat_info in TEMPLATE_CATEGORIES.items():
        if args.category != "all" and args.category != cat_id:
            continue
        files = categorized.get(cat_id, [])
        if not files:
            continue

        feedbackable = cat_id != "project-specific"
        marker = "可回馈" if feedbackable else "不可回馈"

        print(f"\n[{marker}] {cat_info['label']}（{cat_info['description']}）:")
        for status, filepath in files:
            print(f"  {status}\t{filepath}")

    # 显示 other 类别
    others = categorized.get("other", [])
    if others and (args.category == "all"):
        print(f"\n[待分类]:")
        for status, filepath in others:
            print(f"  {status}\t{filepath}")

    print("\n" + "=" * 60)
    print("回馈流程:")
    print("1. 查看上面标记为「可回馈」的文件改动")
    print("2. 使用 git diff template/main -- <file> 查看具体差异")
    print("3. 在模板仓库中手动应用通用改进")
    print("4. 提交到模板仓库并推送")
    print("5. 其他实例通过 python tools/sync-template.py --merge 获取更新")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
