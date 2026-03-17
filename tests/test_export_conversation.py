"""
tests/test_export_conversation.py
Task-002 测试用例 — 验证 tools/export_conversation.py 的所有功能和边界情况。

运行方式：
    python -m pytest tests/test_export_conversation.py -v

依赖：仅 Python 标准库 + pytest（不需要真实的 claude-code-log）
"""

import json
import os
import subprocess
import sys
import textwrap

import pytest

# ── 让 import 找到 tools/ ──
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TESTS_DIR)
sys.path.insert(0, PROJECT_ROOT)

from tools.export_conversation import (
    check_claude_code_log_installed,
    export_session,
    find_session_file,
    get_project_sessions_dir,
    list_sessions,
    validate_staff,
)


# ════════════════════════════════════════════════
# Fixtures
# ════════════════════════════════════════════════

@pytest.fixture
def tmp_project(tmp_path):
    """创建一个模拟项目环境，包含 staffList.json 和 staff 目录。"""
    staff_list = tmp_path / "staffList.json"
    staff_list.write_text(json.dumps({
        "employees": [
            {"nickname": "测试员", "role": "engineer", "task": "test", "motto": "test", "status": "active"},
            {"nickname": "码匠", "role": "engineer", "task": "task-002", "motto": "代码即工艺", "status": "active"},
        ]
    }, ensure_ascii=False), encoding="utf-8")

    staff_dir = tmp_path / "staff"
    staff_dir.mkdir()
    (staff_dir / "测试员").mkdir()
    (staff_dir / "码匠").mkdir()

    return tmp_path


@pytest.fixture
def fake_sessions_dir(tmp_path):
    """创建模拟的 ~/.claude/projects/<encoded>/ 会话目录，含若干 .jsonl 文件。"""
    sessions_dir = tmp_path / "sessions"
    sessions_dir.mkdir()

    # Session 1: 有效 JSONL，内容为字符串类型
    s1 = sessions_dir / "aaaa-bbbb-cccc.jsonl"
    s1.write_text(json.dumps({
        "message": {"content": "Hello, this is the first user message in session 1"}
    }) + "\n", encoding="utf-8")

    # Session 2: 有效 JSONL，内容为 list 类型（含 text block）
    s2 = sessions_dir / "dddd-eeee-ffff.jsonl"
    s2.write_text(json.dumps({
        "message": {"content": [{"type": "text", "text": "Session 2 content block"}]}
    }) + "\n", encoding="utf-8")

    # Session 3: 无效 JSON（测试容错）
    s3 = sessions_dir / "gggg-hhhh-iiii.jsonl"
    s3.write_text("this is not json\n", encoding="utf-8")

    # 非 .jsonl 文件（应被忽略）
    (sessions_dir / "notes.txt").write_text("ignored", encoding="utf-8")

    # 设置不同的 mtime 以测试排序
    import time
    os.utime(s1, (time.time() - 300, time.time() - 300))  # 5 分钟前
    os.utime(s2, (time.time() - 60, time.time() - 60))    # 1 分钟前
    os.utime(s3, (time.time(), time.time()))                # 最新

    return sessions_dir


# ════════════════════════════════════════════════
# 1. get_project_sessions_dir — 路径编码
# ════════════════════════════════════════════════

class TestGetProjectSessionsDir:

    def test_encodes_windows_path(self):
        """Windows 风格路径应将 \\、: 等替换为 -"""
        result = get_project_sessions_dir("D:\\AI Project\\MyProject")
        # 不应包含 \ 或 :
        basename = os.path.basename(result)
        assert "\\" not in basename
        assert ":" not in basename

    def test_encodes_unix_path(self):
        """Unix 风格路径应将 / 替换为 -"""
        result = get_project_sessions_dir("/home/user/project")
        basename = os.path.basename(result)
        assert "/" not in basename

    def test_no_leading_trailing_dashes(self):
        """编码后路径首尾不应有多余的 -"""
        result = get_project_sessions_dir("/some/path/")
        basename = os.path.basename(result)
        assert not basename.startswith("-")
        assert not basename.endswith("-")

    def test_consecutive_special_chars_not_merged(self):
        """连续特殊字符应逐个替换为 -，不合并（如 D:\\ → D--）"""
        # 模拟 Windows 绝对路径 D:\AI Project
        result = get_project_sessions_dir("D:\\AI Project")
        basename = os.path.basename(result)
        # D: 和 \ 应各自变成 -，即 "D--AI-Project-..."
        assert "D--AI-Project" in basename

    def test_returns_under_claude_projects(self):
        """结果应在 ~/.claude/projects/ 下"""
        result = get_project_sessions_dir(".")
        from pathlib import Path
        expected_parent = os.path.join(str(Path.home()), ".claude", "projects")
        assert result.startswith(expected_parent)


# ════════════════════════════════════════════════
# 2. list_sessions — 会话列表
# ════════════════════════════════════════════════

class TestListSessions:

    def test_returns_empty_when_dir_not_exists(self, tmp_path):
        """目录不存在时返回空列表"""
        result = list_sessions(str(tmp_path / "nonexistent"))
        assert result == []

    def test_lists_only_jsonl_files(self, fake_sessions_dir, monkeypatch):
        """只列出 .jsonl 文件，忽略其他文件"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        ids = [s["session_id"] for s in sessions]
        assert "aaaa-bbbb-cccc" in ids
        assert "dddd-eeee-ffff" in ids
        assert "gggg-hhhh-iiii" in ids
        assert "notes" not in ids  # .txt 被忽略

    def test_sorted_by_mtime_newest_first(self, fake_sessions_dir, monkeypatch):
        """按 mtime 降序排列（最新在前）"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        assert sessions[0]["session_id"] == "gggg-hhhh-iiii"  # 最新
        assert sessions[-1]["session_id"] == "aaaa-bbbb-cccc"  # 最旧

    def test_extracts_string_summary(self, fake_sessions_dir, monkeypatch):
        """从 content 为字符串的 JSONL 中提取摘要"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        s1 = next(s for s in sessions if s["session_id"] == "aaaa-bbbb-cccc")
        assert "Hello" in s1["summary"]

    def test_extracts_list_summary(self, fake_sessions_dir, monkeypatch):
        """从 content 为 list[{type:text}] 的 JSONL 中提取摘要"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        s2 = next(s for s in sessions if s["session_id"] == "dddd-eeee-ffff")
        assert "Session 2" in s2["summary"]

    def test_handles_invalid_json_gracefully(self, fake_sessions_dir, monkeypatch):
        """无效 JSON 不应崩溃，summary 为空字符串"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        s3 = next(s for s in sessions if s["session_id"] == "gggg-hhhh-iiii")
        assert s3["summary"] == ""

    def test_each_session_has_required_keys(self, fake_sessions_dir, monkeypatch):
        """每个 session dict 应包含必要字段"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        required_keys = {"session_id", "date", "mtime", "size_kb", "summary", "filepath"}
        for s in sessions:
            assert required_keys.issubset(s.keys()), f"Missing keys in {s}"

    def test_summary_truncated_to_80_chars(self, fake_sessions_dir, monkeypatch):
        """摘要应截断到 80 字符以内"""
        # 写一个超长内容的 session
        long_session = fake_sessions_dir / "long-session.jsonl"
        long_session.write_text(json.dumps({
            "message": {"content": "A" * 200}
        }) + "\n", encoding="utf-8")
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        sessions = list_sessions(".")
        s = next(s for s in sessions if s["session_id"] == "long-session")
        assert len(s["summary"]) == 80


# ════════════════════════════════════════════════
# 3. validate_staff — 员工校验
# ════════════════════════════════════════════════

class TestValidateStaff:

    def test_existing_staff_with_dir(self, tmp_project, monkeypatch):
        """员工已注册且目录存在 → 返回路径"""
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        result = validate_staff("测试员")
        assert os.path.isdir(result)
        assert result.endswith("测试员")

    def test_registered_but_no_dir_creates_dir(self, tmp_project, monkeypatch):
        """员工已注册但目录不存在 → 自动创建目录"""
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        # 删除目录
        import shutil
        shutil.rmtree(tmp_project / "staff" / "测试员")
        result = validate_staff("测试员")
        assert os.path.isdir(result)

    def test_unregistered_staff_exits(self, tmp_project, monkeypatch):
        """未注册员工 → sys.exit(1)"""
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        with pytest.raises(SystemExit) as exc_info:
            validate_staff("不存在")
        assert exc_info.value.code == 1

    def test_missing_staff_list_exits(self, tmp_path, monkeypatch):
        """staffList.json 不存在 → sys.exit(1)"""
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_path / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_path / "no_such_file.json"))
        with pytest.raises(SystemExit) as exc_info:
            validate_staff("任何人")
        assert exc_info.value.code == 1


# ════════════════════════════════════════════════
# 4. find_session_file — 会话文件查找
# ════════════════════════════════════════════════

class TestFindSessionFile:

    def test_finds_existing_session(self, fake_sessions_dir, monkeypatch):
        """存在的 session ID 应返回完整路径"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        result = find_session_file("aaaa-bbbb-cccc", ".")
        assert result.endswith("aaaa-bbbb-cccc.jsonl")
        assert os.path.isfile(result)

    def test_missing_session_exits(self, fake_sessions_dir, monkeypatch):
        """不存在的 session ID → sys.exit(1)"""
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        with pytest.raises(SystemExit) as exc_info:
            find_session_file("xxxx-not-exist", ".")
        assert exc_info.value.code == 1


# ════════════════════════════════════════════════
# 5. check_claude_code_log_installed — 工具检测
# ════════════════════════════════════════════════

class TestCheckClaudeCodeLogInstalled:

    def test_returns_true_when_in_path(self, monkeypatch):
        """claude-code-log 在 PATH 中时返回 True"""
        monkeypatch.setattr("shutil.which", lambda cmd: "/usr/local/bin/claude-code-log")
        assert check_claude_code_log_installed() is True

    def test_falls_back_to_pip_show(self, monkeypatch):
        """PATH 中没有但 pip show 成功时返回 True"""
        monkeypatch.setattr("shutil.which", lambda cmd: None)
        monkeypatch.setattr(
            "subprocess.run",
            lambda *a, **kw: type("R", (), {"returncode": 0})()
        )
        assert check_claude_code_log_installed() is True

    def test_returns_false_when_not_installed(self, monkeypatch):
        """PATH 和 pip 都找不到时返回 False"""
        monkeypatch.setattr("shutil.which", lambda cmd: None)
        monkeypatch.setattr(
            "subprocess.run",
            lambda *a, **kw: type("R", (), {"returncode": 1})()
        )
        assert check_claude_code_log_installed() is False


# ════════════════════════════════════════════════
# 6. export_session — 导出逻辑
# ════════════════════════════════════════════════

class TestExportSession:

    def test_exits_when_tool_not_installed(self, monkeypatch):
        """claude-code-log 未安装 → sys.exit(1)"""
        monkeypatch.setattr(
            "tools.export_conversation.check_claude_code_log_installed",
            lambda: False
        )
        with pytest.raises(SystemExit) as exc_info:
            export_session("any-id", "any-staff")
        assert exc_info.value.code == 1

    def test_exports_md_and_html(self, tmp_project, fake_sessions_dir, monkeypatch):
        """正常导出应生成 conversation.md 和 conversation.html"""
        monkeypatch.setattr("tools.export_conversation.check_claude_code_log_installed", lambda: True)
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )

        call_log = []

        def mock_subprocess_run(cmd, **kwargs):
            call_log.append(cmd)
            # 模拟 claude-code-log 写入文件
            if "-o" in cmd:
                out_idx = cmd.index("-o") + 1
                with open(cmd[out_idx], "w") as f:
                    f.write("mock content")
            return type("R", (), {"returncode": 0, "stderr": ""})()

        monkeypatch.setattr("subprocess.run", mock_subprocess_run)

        result = export_session("aaaa-bbbb-cccc", "测试员", ".")
        assert result.endswith("conversation.md")

        # 应调用两次 claude-code-log（MD + HTML）
        claude_calls = [c for c in call_log if c[0] == "claude-code-log"]
        assert len(claude_calls) == 2
        formats = [c[c.index("--format") + 1] for c in claude_calls]
        assert "md" in formats
        assert "html" in formats

    def test_denoise_calls_denoise_script(self, tmp_project, fake_sessions_dir, monkeypatch, tmp_path):
        """--denoise 应调用 denoise_md.py 并传入 -o 参数覆盖原文件"""
        monkeypatch.setattr("tools.export_conversation.check_claude_code_log_installed", lambda: True)
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )

        # 创建假的 denoise_md.py
        tools_dir = tmp_path / "tools"
        tools_dir.mkdir()
        denoise_script = tools_dir / "denoise_md.py"
        denoise_script.write_text("# mock denoise", encoding="utf-8")
        monkeypatch.setattr("tools.export_conversation.SCRIPT_DIR", str(tools_dir))

        call_log = []

        def mock_subprocess_run(cmd, **kwargs):
            call_log.append(cmd)
            if "-o" in cmd:
                out_idx = cmd.index("-o") + 1
                with open(cmd[out_idx], "w") as f:
                    f.write("mock content")
            return type("R", (), {"returncode": 0, "stderr": ""})()

        monkeypatch.setattr("subprocess.run", mock_subprocess_run)

        export_session("aaaa-bbbb-cccc", "测试员", ".", denoise=True)

        # 找到 denoise 调用
        denoise_calls = [c for c in call_log if any("denoise_md.py" in str(arg) for arg in c)]
        assert len(denoise_calls) == 1
        # 验证传了 -o 参数
        dc = denoise_calls[0]
        assert "-o" in dc, "denoise 调用应包含 -o 参数以覆盖原文件"

    def test_denoise_skipped_when_script_missing(self, tmp_project, fake_sessions_dir, monkeypatch, capsys):
        """denoise_md.py 不存在时应跳过并警告"""
        monkeypatch.setattr("tools.export_conversation.check_claude_code_log_installed", lambda: True)
        monkeypatch.setattr("tools.export_conversation.STAFF_DIR", str(tmp_project / "staff"))
        monkeypatch.setattr("tools.export_conversation.STAFF_LIST_PATH", str(tmp_project / "staffList.json"))
        monkeypatch.setattr(
            "tools.export_conversation.get_project_sessions_dir",
            lambda p: str(fake_sessions_dir)
        )
        monkeypatch.setattr("tools.export_conversation.SCRIPT_DIR", str(tmp_project / "nonexistent_tools"))

        def mock_subprocess_run(cmd, **kwargs):
            if "-o" in cmd:
                out_idx = cmd.index("-o") + 1
                with open(cmd[out_idx], "w") as f:
                    f.write("mock content")
            return type("R", (), {"returncode": 0, "stderr": ""})()

        monkeypatch.setattr("subprocess.run", mock_subprocess_run)

        export_session("aaaa-bbbb-cccc", "测试员", ".", denoise=True)
        captured = capsys.readouterr()
        assert "[WARN] Denoise script not found" in captured.out


# ════════════════════════════════════════════════
# 7. main() — CLI 集成测试
# ════════════════════════════════════════════════

class TestMainCLI:

    def test_no_args_shows_help(self):
        """无参数时应显示帮助信息"""
        result = subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "tools", "export_conversation.py")],
            capture_output=True, text=True
        )
        assert "usage:" in result.stdout.lower() or "usage:" in result.stderr.lower()

    def test_list_no_sessions(self):
        """--list 无会话时应输出提示信息"""
        result = subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "tools", "export_conversation.py"),
             "--list", "--project", "/tmp/nonexistent_project_12345"],
            capture_output=True, text=True
        )
        assert "No sessions found" in result.stdout or "No sessions" in result.stdout

    def test_session_without_staff_errors(self):
        """--session 缺少 --staff 时应报错"""
        result = subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "tools", "export_conversation.py"),
             "--session", "fake-id"],
            capture_output=True, text=True
        )
        assert result.returncode == 1
        assert "--staff is required" in result.stdout

    def test_latest_without_staff_errors(self):
        """--latest 缺少 --staff 时应报错"""
        result = subprocess.run(
            [sys.executable, os.path.join(PROJECT_ROOT, "tools", "export_conversation.py"),
             "--latest"],
            capture_output=True, text=True
        )
        assert result.returncode == 1
        assert "--staff is required" in result.stdout
