#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 skills/ 同步技能源文件到各 AI 平台格式。

用法:
    python tools/sync-skills.py [--platform all|claude|cursor|codebuddy] [--clean] [--dry-run]

新增平台只需在 tools/platform_adapters/ 中添加适配器并注册到 __init__.py。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_skills_utils import (
    ROLE_SKILL_NAME, read_text, split_frontmatter, remove_path,
)
from platform_adapters import get_adapter, all_adapter_names


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main() -> int:
    platforms = all_adapter_names()
    parser = argparse.ArgumentParser(description="同步 skills/ 到各 IDE 技能格式")
    parser.add_argument(
        "--platform",
        choices=["all"] + platforms,
        default="all",
        help="目标平台（默认 all）",
    )
    parser.add_argument("--clean", action="store_true", help="生成前删除已生成的输出目录/文件")
    parser.add_argument("--dry-run", action="store_true", help="只打印将要执行的操作，不写盘")
    args = parser.parse_args()

    root = repo_root()
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        sys.stderr.write(f"错误: 源目录不存在: {skills_dir}\n")
        return 1

    target_platforms = platforms if args.platform == "all" else [args.platform]
    adapters = [get_adapter(p) for p in target_platforms]
    actions: List[str] = []

    if args.clean:
        for adapter in adapters:
            for p in adapter.output_paths(root):
                remove_path(p, args.dry_run, actions)

    shared_dir = skills_dir / "_shared"
    role_dirs = sorted(
        p for p in skills_dir.iterdir()
        if p.is_dir() and p.name != "_shared" and (p / ROLE_SKILL_NAME).is_file()
    )

    for adapter in adapters:
        if shared_dir.is_dir():
            adapter.sync_shared(root, shared_dir, args.dry_run, actions)

        for role_dir in role_dirs:
            full = read_text(role_dir / ROLE_SKILL_NAME)
            fm, body = split_frontmatter(full)
            if not fm:
                sys.stderr.write(f"警告: {role_dir / ROLE_SKILL_NAME} 缺少 YAML frontmatter，已跳过\n")
                continue
            adapter.sync_role(root, role_dir.name, fm, body, args.dry_run, actions)

        adapter.post_sync(root, args.dry_run, actions)

    print("同步完成。" if not args.dry_run else "干运行（未写入）。")
    print(f"操作数: {len(actions)}")
    for a in actions:
        print(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
