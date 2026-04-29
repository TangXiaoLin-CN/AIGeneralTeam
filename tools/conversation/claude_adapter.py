#!/usr/bin/env python3
"""
Claude Code 对话记录适配器。
从 Claude Code 的会话历史中导出和降噪对话记录。
"""
import json
import os
import re
from pathlib import Path
from typing import Optional

from .base import ConversationAdapter


class ClaudeAdapter(ConversationAdapter):
    """Claude Code 平台的对话记录适配器。"""

    @property
    def platform_name(self) -> str:
        return "Claude Code"

    def detect(self) -> bool:
        """检测是否在 Claude Code 环境中（通过检查 .claude/ 目录是否存在）。"""
        return Path(".claude").is_dir()

    def export_conversation(self, output_dir: Path, session_id: Optional[str] = None) -> Optional[Path]:
        """
        导出 Claude Code 对话记录。

        Claude Code 的对话历史通常存储在系统目录中，
        此方法尝试定位并复制相关记录。
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "conversation.md"

        # Claude Code 对话通常通过 claude-code-log 命令导出
        # 此处提供基础的文件定位逻辑
        # 实际实现可能需要根据 Claude Code 版本调整

        # 尝试从环境变量或已知路径定位会话文件
        home = Path.home()
        claude_dir = home / ".claude" / "projects"

        if not claude_dir.is_dir():
            print(f"[{self.platform_name}] 未找到 Claude Code 项目目录: {claude_dir}")
            print(f"[{self.platform_name}] 请手动运行: claude-code-log export > {output_file}")
            return None

        # 写一个占位说明
        output_file.write_text(
            "# Claude Code 对话记录\n\n"
            "此文件由对话适配器生成。\n"
            "如需完整导出，请在 Claude Code 会话中运行导出命令。\n",
            encoding="utf-8"
        )
        return output_file

    def denoise(self, input_path: Path, output_path: Path) -> bool:
        """
        降噪 Claude Code 对话记录。
        移除工具调用输出、系统提示等冗余内容。
        """
        if not input_path.is_file():
            return False

        text = input_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        filtered = []
        skip = False

        for line in lines:
            # 跳过工具调用块
            if re.match(r'^<tool_call>', line) or re.match(r'^<function_results>', line):
                skip = True
                continue
            if skip and (re.match(r'^</tool_call>', line) or re.match(r'^</function_results>', line)):
                skip = False
                continue
            if skip:
                continue
            # 保留用户消息和助手回复
            filtered.append(line)

        output_path.write_text("\n".join(filtered), encoding="utf-8")
        return True
