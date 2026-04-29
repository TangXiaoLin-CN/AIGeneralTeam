"""Cursor 平台适配器：生成 .cursor/rules/ 目录。"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Set

from .base import PlatformAdapter
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sync_skills_utils import (
    AUTO_HEADER, read_text, write_text, first_line_title,
)


def _yaml_quote(s: str) -> str:
    escaped = s.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _replace_refs(body: str) -> str:
    """将 .claude/skills/ 引用替换为 .cursor/rules/，.md → .mdc。"""
    body = body.replace(".claude/skills/", ".cursor/rules/")
    body = re.sub(
        r"\.cursor/rules/([^\s`)\]'\"`]+)\.md\b",
        r".cursor/rules/\1.mdc",
        body,
    )
    return body


class CursorAdapter(PlatformAdapter):

    @property
    def name(self) -> str:
        return "cursor"

    def output_paths(self, root: Path) -> List[Path]:
        return [root / ".cursor" / "rules"]

    def sync_shared(self, root, shared_dir, dry_run, actions):
        out_base = root / ".cursor" / "rules" / "_shared"
        for md in sorted(shared_dir.glob("*.md")):
            raw = read_text(md)
            title = first_line_title(raw)
            fm = f"---\ndescription: {_yaml_quote(title)}\nglobs: \nalwaysApply: true\n---\n"
            write_text(out_base / (md.stem + ".mdc"), fm + AUTO_HEADER + raw, dry_run, actions)

    def sync_role(self, root, role_name, frontmatter, body, dry_run, actions):
        out_base = root / ".cursor" / "rules"
        desc = str(frontmatter.get("description") or "")
        aliases = frontmatter.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]

        trig_parts = [role_name] + [str(a).strip() for a in aliases if str(a).strip() != role_name]
        seen: Set[str] = set()
        triggers: List[str] = []
        for t in trig_parts:
            if t not in seen:
                seen.add(t)
                triggers.append(t)
        trig_str = " or ".join(f"/{t}" for t in triggers)
        desc_line = f"{desc} — Trigger: {trig_str}"

        fm = f"---\ndescription: {_yaml_quote(desc_line)}\nglobs: \nalwaysApply: false\n---\n"
        body_out = _replace_refs(body)
        write_text(out_base / f"{role_name}.mdc", fm + AUTO_HEADER + body_out, dry_run, actions)
