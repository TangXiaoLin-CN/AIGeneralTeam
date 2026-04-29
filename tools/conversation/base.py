#!/usr/bin/env python3
"""
对话记录适配器基类。
所有平台适配器需实现此接口。
"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional


class ConversationAdapter(ABC):
    """对话记录导出适配器的抽象基类。"""

    @abstractmethod
    def detect(self) -> bool:
        """检测当前环境是否适用此适配器。"""
        ...

    @abstractmethod
    def export_conversation(self, output_dir: Path, session_id: Optional[str] = None) -> Optional[Path]:
        """
        导出对话记录到指定目录。

        Args:
            output_dir: 输出目录路径
            session_id: 可选的会话ID，用于定位特定会话

        Returns:
            导出文件的路径，如果导出失败返回 None
        """
        ...

    @abstractmethod
    def denoise(self, input_path: Path, output_path: Path) -> bool:
        """
        对导出的对话记录进行降噪处理。
        移除工具调用的冗余输出、系统消息等，保留核心对话内容。

        Args:
            input_path: 原始对话记录路径
            output_path: 降噪后输出路径

        Returns:
            是否成功
        """
        ...

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """平台名称，用于日志和UI显示。"""
        ...
