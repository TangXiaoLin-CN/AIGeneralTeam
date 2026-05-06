#!/usr/bin/env python3
"""
对话记录导出入口。
自动检测当前 AI 平台并执行导出 + 降噪。

用法:
    python tools/conversation/export.py [--output-dir DIR] [--session-id ID] [--platform NAME]
"""
import argparse
import sys
from pathlib import Path
from typing import List

# 作为脚本直接运行时，将 tools 加入 sys.path，以便解析 conversation 包
if __name__ == "__main__" and __package__ in (None, ""):
    _tools_dir = Path(__file__).resolve().parent.parent
    if str(_tools_dir) not in sys.path:
        sys.path.insert(0, str(_tools_dir))

# 脚本直接运行时须先调整 sys.path，再导入包内模块
from conversation.base import ConversationAdapter
from conversation.claude_adapter import ClaudeAdapter
from conversation.cursor_adapter import CursorAdapter
from conversation.codebuddy_adapter import CodebuddyAdapter


def get_all_adapters() -> List[ConversationAdapter]:
    """返回所有可用的适配器实例。"""
    return [ClaudeAdapter(), CursorAdapter(), CodebuddyAdapter()]


def auto_detect_adapter() -> ConversationAdapter:
    """自动检测当前环境适用的适配器。"""
    for adapter in get_all_adapters():
        if adapter.detect():
            return adapter
    raise RuntimeError(
        "无法自动检测 AI 平台。请使用 --platform 参数指定平台名称。\n"
        "可用平台: claude, cursor, codebuddy"
    )


def get_adapter_by_name(name: str) -> ConversationAdapter:
    """根据名称获取适配器。"""
    mapping = {
        "claude": ClaudeAdapter,
        "cursor": CursorAdapter,
        "codebuddy": CodebuddyAdapter,
    }
    cls = mapping.get(name.lower())
    if not cls:
        raise ValueError(f"未知平台: {name}。可用平台: {', '.join(mapping.keys())}")
    return cls()


def main() -> int:
    parser = argparse.ArgumentParser(description="导出并降噪 AI 对话记录")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="输出目录（默认: staff/[当前员工昵称]/）",
    )
    parser.add_argument(
        "--session-id",
        type=str,
        default=None,
        help="指定会话 ID",
    )
    parser.add_argument(
        "--platform",
        type=str,
        default=None,
        help="指定平台 (claude/cursor/codebuddy)，不指定则自动检测",
    )
    args = parser.parse_args()

    try:
        if args.platform:
            adapter = get_adapter_by_name(args.platform)
        else:
            adapter = auto_detect_adapter()
    except (RuntimeError, ValueError) as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1

    print(f"使用适配器: {adapter.platform_name}")

    output_dir = args.output_dir or Path("conversation-exports")

    # 导出
    exported = adapter.export_conversation(output_dir, session_id=args.session_id)
    if not exported:
        print("导出失败或无可用记录。")
        return 1

    print(f"对话记录已导出到: {exported}")

    # 降噪
    denoised_path = exported.parent / f"{exported.stem}_denoised{exported.suffix}"
    if adapter.denoise(exported, denoised_path):
        print(f"降噪版本已生成: {denoised_path}")
    else:
        print("降噪处理失败，仅保留原始导出。")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
