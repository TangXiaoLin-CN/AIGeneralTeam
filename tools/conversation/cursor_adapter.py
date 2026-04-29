#!/usr/bin/env python3
"""
Cursor 对话记录适配器。
从 Cursor 的 agent-transcripts 或 .specstory/ 中导出和降噪对话记录。
"""
import json
import os
from pathlib import Path
from typing import Optional

from .base import ConversationAdapter


class CursorAdapter(ConversationAdapter):
    """Cursor 平台的对话记录适配器。"""

    @property
    def platform_name(self) -> str:
        return "Cursor"

    def detect(self) -> bool:
        """检测是否在 Cursor 环境中。"""
        # Cursor 通常有 .cursor/ 目录或 agent-transcripts
        return Path(".cursor").is_dir() or Path(".specstory").is_dir()

    def _find_transcripts_dir(self) -> Optional[Path]:
        """定位 agent-transcripts 目录。"""
        # 检查常见位置
        candidates = [
            Path(os.environ.get("CURSOR_TRANSCRIPTS_DIR", "")),
            Path.home() / ".cursor" / "projects",
        ]
        for c in candidates:
            if c.is_dir():
                return c
        return None

    def export_conversation(self, output_dir: Path, session_id: Optional[str] = None) -> Optional[Path]:
        """
        导出 Cursor 对话记录。

        Cursor 的对话记录存储在 agent-transcripts/ 目录中，
        格式为 JSONL 文件。
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "conversation.md"

        transcripts_dir = self._find_transcripts_dir()
        if not transcripts_dir:
            # 尝试 .specstory/
            specstory = Path(".specstory")
            if specstory.is_dir():
                # .specstory 包含 Markdown 格式的对话
                md_files = sorted(specstory.glob("**/*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
                if md_files:
                    latest = md_files[0]
                    output_file.write_text(latest.read_text(encoding="utf-8"), encoding="utf-8")
                    return output_file

            print(f"[{self.platform_name}] 未找到对话记录目录")
            return None

        # 读取 JSONL transcript
        if session_id:
            jsonl_path = transcripts_dir / f"{session_id}.jsonl"
        else:
            # 找最新的 jsonl 文件
            jsonl_files = sorted(transcripts_dir.glob("**/*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
            if not jsonl_files:
                print(f"[{self.platform_name}] 未找到 JSONL 对话文件")
                return None
            jsonl_path = jsonl_files[0]

        if not jsonl_path.is_file():
            print(f"[{self.platform_name}] 文件不存在: {jsonl_path}")
            return None

        # 转换 JSONL 到 Markdown
        lines = jsonl_path.read_text(encoding="utf-8").splitlines()
        md_parts = ["# Cursor 对话记录\n"]
        for line_str in lines:
            if not line_str.strip():
                continue
            try:
                entry = json.loads(line_str)
                role = entry.get("role", "unknown")
                content = entry.get("content", "")
                if role and content:
                    md_parts.append(f"## {role.capitalize()}\n{content}\n")
            except json.JSONDecodeError:
                continue

        output_file.write_text("\n".join(md_parts), encoding="utf-8")
        return output_file

    def denoise(self, input_path: Path, output_path: Path) -> bool:
        """
        降噪 Cursor 对话记录。
        移除系统消息、工具调用细节等。
        """
        if not input_path.is_file():
            return False

        text = input_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        filtered = []
        for line in lines:
            # 跳过系统提示和工具调用输出
            if line.startswith("## System") or line.startswith("## Tool"):
                continue
            filtered.append(line)

        output_path.write_text("\n".join(filtered), encoding="utf-8")
        return True
