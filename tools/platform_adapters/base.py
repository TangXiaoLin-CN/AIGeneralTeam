"""
平台适配器抽象基类。
每个 AI 平台（Claude Code、Cursor、Codebuddy 等）需实现此接口。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List


class PlatformAdapter(ABC):
    """技能文件生成的平台适配器基类。"""

    @property
    @abstractmethod
    def name(self) -> str:
        """平台标识符，用于 CLI --platform 参数。"""
        ...

    @abstractmethod
    def output_paths(self, root: Path) -> List[Path]:
        """返回此平台生成的所有顶级输出路径（用于 --clean 删除）。"""
        ...

    @abstractmethod
    def sync_shared(
        self,
        root: Path,
        shared_dir: Path,
        dry_run: bool,
        actions: List[str],
    ) -> None:
        """同步 _shared/ 目录下的共享协议文件。"""
        ...

    @abstractmethod
    def sync_role(
        self,
        root: Path,
        role_name: str,
        frontmatter: Dict[str, Any],
        body: str,
        dry_run: bool,
        actions: List[str],
    ) -> None:
        """同步单个角色技能文件（含别名生成）。"""
        ...

    def post_sync(
        self,
        root: Path,
        dry_run: bool,
        actions: List[str],
    ) -> None:
        """同步完成后的额外操作（如生成 CODEBUDDY.md）。默认无操作。"""
        pass
