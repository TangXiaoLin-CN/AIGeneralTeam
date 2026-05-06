"""
平台适配器注册表。
新增平台只需在此文件注册即可，sync-skills.py 无需修改。
"""
from .claude_adapter import ClaudeAdapter
from .cursor_adapter import CursorAdapter
from .codebuddy_adapter import CodebuddyAdapter

ADAPTERS = {
    "claude": ClaudeAdapter,
    "cursor": CursorAdapter,
    "codebuddy": CodebuddyAdapter,
}


def get_adapter(name):
    cls = ADAPTERS.get(name)
    if not cls:
        raise ValueError(f"未知平台: {name}。可用: {', '.join(ADAPTERS.keys())}")
    return cls()


def all_adapter_names():
    return list(ADAPTERS.keys())
