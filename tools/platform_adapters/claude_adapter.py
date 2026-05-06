"""Claude Code 平台适配器：生成 .claude/skills/ 目录。"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .base import PlatformAdapter
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sync_skills_utils import (
    AUTO_HEADER, read_text, write_text,
    format_frontmatter_lines,
)


def _key_order() -> List[str]:
    return ["name", "description", "disable-model-invocation", "argument-hint"]


class ClaudeAdapter(PlatformAdapter):

    @property
    def name(self) -> str:
        return "claude"

    def output_paths(self, root: Path) -> List[Path]:
        return [root / ".claude" / "skills"]

    def sync_shared(self, root, shared_dir, dry_run, actions):
        out_base = root / ".claude" / "skills" / "_shared"
        for md in sorted(shared_dir.glob("*.md")):
            raw = read_text(md)
            write_text(out_base / md.name, AUTO_HEADER + raw, dry_run, actions)

    def sync_role(self, root, role_name, frontmatter, body, dry_run, actions):
        out_base = root / ".claude" / "skills"

        fm_out = dict(frontmatter)
        fm_out["disable-model-invocation"] = True
        aliases = fm_out.pop("aliases", []) or []
        if isinstance(aliases, str):
            aliases = [aliases]

        fm_str = format_frontmatter_lines(fm_out, _key_order(), omit_aliases=True)
        main_file = out_base / role_name / "SKILL.md"
        write_text(main_file, fm_str + AUTO_HEADER + body, dry_run, actions)

        arg_hint = str(frontmatter.get("argument-hint") or "")
        for alias in aliases:
            alias = str(alias).strip()
            if not alias or alias == role_name:
                continue
            alias_fm = {
                "name": alias,
                "description": f"→ Alias for /{role_name}",
                "disable-model-invocation": True,
                "argument-hint": arg_hint,
            }
            alias_front = format_frontmatter_lines(alias_fm, _key_order(), omit_aliases=True)
            alias_body = (
                f"This is an alias for `/{role_name}`. Please read and follow "
                f"`.claude/skills/{role_name}/SKILL.md` instead, passing through all arguments.\n"
            )
            write_text(
                out_base / alias / "SKILL.md",
                alias_front + AUTO_HEADER + alias_body,
                dry_run, actions,
            )
