#!/usr/bin/env python3
"""
Codebuddy 对话记录适配器。
占位实现，待 Codebuddy 对话导出接口明确后完善。
"""
from pathlib import Path
from typing import Optional

from .base import ConversationAdapter


class CodebuddyAdapter(ConversationAdapter):
    """Codebuddy 平台的对话记录适配器（占位实现）。"""

    @property
    def platform_name(self) -> str:
        return "Codebuddy"

    def detect(self) -> bool:
        """检测是否在 Codebuddy 环境中。"""
        return Path(".codebuddy").is_dir()

    def export_conversation(self, output_dir: Path, session_id: Optional[str] = None) -> Optional[Path]:
        """
        导出 Codebuddy 对话记录。

        TODO: Codebuddy 的对话导出接口尚未明确，
        待确认后实现具体逻辑。
        """
        print(f"[{self.platform_name}] 对话导出功能尚未实现")
        print(f"[{self.platform_name}] 请手动保存对话内容到 {output_dir / 'conversation.md'}")
        return None

    def denoise(self, input_path: Path, output_path: Path) -> bool:
        """降噪处理（占位实现）。"""
        if not input_path.is_file():
            return False
        # 占位：直接复制
        output_path.write_text(input_path.read_text(encoding="utf-8"), encoding="utf-8")
        return True
