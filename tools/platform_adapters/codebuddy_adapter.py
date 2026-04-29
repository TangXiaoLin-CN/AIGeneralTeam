"""Codebuddy 平台适配器：生成 .codebuddy/rules/ + CODEBUDDY.md。"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

from .base import PlatformAdapter
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sync_skills_utils import (
    AUTO_HEADER, read_text, write_text,
    format_frontmatter_lines,
)


def _replace_refs(text: str) -> str:
    return text.replace(".claude/skills/", ".codebuddy/rules/")


def _build_from_claude(claude_md: str) -> str:
    """由 CLAUDE.md 生成 CODEBUDDY.md。"""
    text = claude_md.replace(".claude/skills/", ".codebuddy/rules/")
    token = "__CLAUDE_CODE_TOKEN__"
    text = text.replace("Claude Code", token)
    text = re.sub(r"\bClaude\b", "Codebuddy", text)
    text = text.replace(token, "Claude Code")
    return text


class CodebuddyAdapter(PlatformAdapter):

    @property
    def name(self) -> str:
        return "codebuddy"

    def output_paths(self, root: Path) -> List[Path]:
        return [root / ".codebuddy" / "rules", root / "CODEBUDDY.md"]

    def sync_shared(self, root, shared_dir, dry_run, actions):
        out_base = root / ".codebuddy" / "rules" / "_shared"
        for md in sorted(shared_dir.glob("*.md")):
            raw = read_text(md)
            write_text(out_base / md.name, AUTO_HEADER + _replace_refs(raw), dry_run, actions)

    def sync_role(self, root, role_name, frontmatter, body, dry_run, actions):
        out_base = root / ".codebuddy" / "rules"
        fm_str = format_frontmatter_lines(
            frontmatter,
            ["name", "aliases", "description", "argument-hint"],
            omit_aliases=False,
        )
        final = _replace_refs(fm_str) + AUTO_HEADER + _replace_refs(body)
        write_text(out_base / role_name / "RULE.md", final, dry_run, actions)

    def post_sync(self, root, dry_run, actions):
        claude_md_path = root / "CLAUDE.md"
        if claude_md_path.is_file():
            cb = _build_from_claude(read_text(claude_md_path))
            write_text(root / "CODEBUDDY.md", AUTO_HEADER + cb, dry_run, actions)
