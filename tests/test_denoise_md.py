#!/usr/bin/env python3
"""
denoise_md.py 测试用例

运行方式:
    python -m pytest tests/test_denoise_md.py -v
    或
    python tests/test_denoise_md.py
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

# tools/ 不是 Python package，直接通过路径导入
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
_MODULE_PATH = os.path.join(_PROJECT_ROOT, "tools", "denoise_md.py")

spec = importlib.util.spec_from_file_location("denoise_md", _MODULE_PATH)
denoise_md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(denoise_md)
denoise_markdown = denoise_md.denoise_markdown


# ════════════════════════════════════════════════════════════
#  一、保留内容测试
# ════════════════════════════════════════════════════════════

class TestKeepContent(unittest.TestCase):
    """验证应当保留的内容确实被保留。"""

    def test_keep_document_title(self):
        """保留文档标题 # Claude Transcript"""
        md = "# Claude Transcript\n\nsome text"
        result = denoise_markdown(md)
        self.assertIn("# Claude Transcript", result)

    def test_keep_session_title(self):
        """保留会话标题 ## 📋 Session"""
        md = "## 📋 Session `abc123`: 项目初始化\n\ncontent"
        result = denoise_markdown(md)
        self.assertIn("## 📋 Session `abc123`: 项目初始化", result)

    def test_keep_user_message(self):
        """保留用户消息 ### 🤷 User: 及其代码围栏内容"""
        md = (
            "### 🤷 User: *初始化项目*\n"
            "\n"
            "```\n"
            "请帮我初始化项目\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertIn("### 🤷 User: *初始化项目*", result)
        self.assertIn("请帮我初始化项目", result)

    def test_keep_user_command(self):
        """保留 Slash 命令 ### 🤷 Command"""
        md = "### 🤷 Command `/init`\n\n```\n/init --template ts\n```\n"
        result = denoise_markdown(md)
        self.assertIn("### 🤷 Command `/init`", result)
        self.assertIn("/init --template ts", result)

    def test_keep_assistant_blockquote(self):
        """保留 AI 回复 ### 🤖 Assistant: 段落中的 blockquote"""
        md = (
            "### 🤖 Assistant: *回复摘要*\n"
            "\n"
            "> 这是 AI 的回复内容。\n"
            "> 第二行回复。\n"
        )
        result = denoise_markdown(md)
        self.assertIn("### 🤖 Assistant: *回复摘要*", result)
        self.assertIn("> 这是 AI 的回复内容。", result)
        self.assertIn("> 第二行回复。", result)

    def test_keep_bash_tool(self):
        """保留 Bash 工具 #### 💻 Bash: 的命令和输出"""
        md = (
            "#### 💻 Bash: *安装依赖*\n"
            "\n"
            "```bash\n"
            "$ npm install\n"
            "```\n"
            "\n"
            "```\n"
            "added 150 packages\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertIn("#### 💻 Bash: *安装依赖*", result)
        self.assertIn("$ npm install", result)
        self.assertIn("added 150 packages", result)

    def test_keep_write_tool_with_details(self):
        """保留 Write 工具 #### ✍️  Write 及其 <details> 折叠块"""
        md = (
            "#### ✍️  Write `src/config.ts`\n"
            "\n"
            "<details><summary>Content of src/config.ts</summary>\n"
            "\n"
            "```typescript\n"
            "export const x = 1;\n"
            "```\n"
            "\n"
            "</details>\n"
        )
        result = denoise_markdown(md)
        self.assertIn("#### ✍️  Write `src/config.ts`", result)
        self.assertIn("<details>", result)
        self.assertIn("export const x = 1;", result)
        self.assertIn("</details>", result)

    def test_keep_edit_tool_with_diff(self):
        """保留 Edit 工具 #### ✏️  Edit 及其 diff 代码块"""
        md = (
            "#### ✏️  Edit `src/index.ts`\n"
            "\n"
            "```diff\n"
            '- console.log("old");\n'
            '+ console.log("new");\n'
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertIn("#### ✏️  Edit `src/index.ts`", result)
        self.assertIn('- console.log("old");', result)
        self.assertIn('+ console.log("new");', result)


# ════════════════════════════════════════════════════════════
#  二、去除内容测试
# ════════════════════════════════════════════════════════════

class TestRemoveContent(unittest.TestCase):
    """验证应当去除的内容确实被去除。"""

    def test_remove_read_tool(self):
        """去除 Read 工具 #### 👀 Read 及其 <details> 块（后接新标题）"""
        md = (
            "### 🤖 Assistant: *reading*\n"
            "\n"
            "#### 👀 Read `package.json`\n"
            "\n"
            "<details><summary>Content of package.json</summary>\n"
            "\n"
            "```json\n"
            '{"name": "test"}\n'
            "```\n"
            "\n"
            "</details>\n"
            "\n"
            "#### 💻 Bash: *next tool*\n"
            "\n"
            "```bash\n"
            "$ echo ok\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 👀 Read", result)
        self.assertNotIn('"name": "test"', result)
        # 后续工具应保留
        self.assertIn("#### 💻 Bash: *next tool*", result)

    @unittest.expectedFailure
    def test_remove_read_tool_trailing_blockquote(self):
        """[已知问题] Read section 后无新标题时，后续 blockquote 会被误吞

        原因: section 跳过靠"遇到同级/更高级标题"来终止，
        如果 Read 是最后一个工具调用且后面直接跟 blockquote（无标题间隔），
        blockquote 会被一起跳过。
        """
        md = (
            "### 🤖 Assistant: *reading*\n"
            "\n"
            "#### 👀 Read `package.json`\n"
            "\n"
            "<details><summary>Content</summary>\n"
            "\n"
            "```json\n"
            '{"name": "test"}\n'
            "```\n"
            "\n"
            "</details>\n"
            "\n"
            "> 读完了。\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn('"name": "test"', result)
        # 这条断言当前会失败：blockquote 被误吞
        self.assertIn("> 读完了。", result)

    def test_remove_glob_tool(self):
        """去除 Glob 工具 #### 📂 Glob"""
        md = (
            "#### 📂 Glob `src/**/*.ts`\n"
            "\n"
            "```\n"
            "src/index.ts\n"
            "src/utils.ts\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 📂 Glob", result)
        self.assertNotIn("src/index.ts", result)

    def test_remove_grep_tool(self):
        """去除 Grep 工具 #### 🔎 Grep"""
        md = (
            "#### 🔎 Grep `import.*React`\n"
            "\n"
            "```\n"
            "src/App.tsx:1:import React\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 🔎 Grep", result)
        self.assertNotIn("import React", result)

    def test_remove_websearch_tool(self):
        """去除 WebSearch 工具 #### 🔎 WebSearch"""
        md = (
            "#### 🔎 WebSearch `best practices 2026`\n"
            "\n"
            "```\n"
            "Result 1: Some article\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 🔎 WebSearch", result)
        self.assertNotIn("Result 1", result)

    def test_remove_webfetch_tool(self):
        """去除 WebFetch 工具 #### 🌐 WebFetch"""
        md = (
            "#### 🌐 WebFetch `https://example.com`\n"
            "\n"
            "```\n"
            "Page content\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 🌐 WebFetch", result)
        self.assertNotIn("Page content", result)

    def test_remove_thinking_details(self):
        """去除 Thinking 折叠块 <details><summary>Thinking...</summary>"""
        md = (
            "### 🤖 Assistant: *thinking*\n"
            "\n"
            "<details><summary>Thinking...</summary>\n"
            "\n"
            "> Let me think about this...\n"
            "> I need to consider...\n"
            "\n"
            "</details>\n"
            "\n"
            "> 这是实际回复。\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("Thinking...", result)
        self.assertNotIn("Let me think about this", result)
        # 实际回复应保留
        self.assertIn("> 这是实际回复。", result)

    def test_remove_standalone_thinking(self):
        """去除独立 Thinking 段落 ### 💭 Thinking:"""
        md = (
            "### 💭 Thinking: *规划下一步...*\n"
            "\n"
            "> 我需要考虑一下...\n"
            "> 也许应该先添加测试。\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("### 💭 Thinking:", result)
        self.assertNotIn("我需要考虑一下", result)

    def test_remove_system_info(self):
        """去除 ### System Info"""
        md = "### System Info\n\n```\nSession started\n```\n"
        result = denoise_markdown(md)
        self.assertNotIn("### System Info", result)
        self.assertNotIn("Session started", result)

    def test_remove_system_warning(self):
        """去除 ### System Warning"""
        md = "### System Warning\n\nRate limit approaching\n"
        result = denoise_markdown(md)
        self.assertNotIn("### System Warning", result)

    def test_remove_system_error(self):
        """去除 ### System Error"""
        md = "### System Error\n\nConnection timeout\n"
        result = denoise_markdown(md)
        self.assertNotIn("### System Error", result)

    def test_remove_system_hook(self):
        """去除 ### System Hook"""
        md = "### System Hook\n\nPre-commit output\n"
        result = denoise_markdown(md)
        self.assertNotIn("### System Hook", result)

    def test_remove_html_comment(self):
        """去除生成注释行 <!-- Generated by claude-code-log ... -->"""
        md = (
            "# Claude Transcript\n"
            "\n"
            "<!-- Generated by claude-code-log v1.2.3 -->\n"
            "\n"
            "## 📋 Session `a`: test\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("<!-- Generated by claude-code-log", result)
        self.assertIn("# Claude Transcript", result)
        self.assertIn("## 📋 Session", result)

    def test_remove_todo_list(self):
        """去除 #### ✅ Todo List"""
        md = (
            "#### ✅ Todo List\n"
            "\n"
            "- [x] 完成任务A\n"
            "- [ ] 任务B\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### ✅ Todo List", result)
        self.assertNotIn("完成任务A", result)

    def test_task_subagent_keep_title_remove_details(self):
        """Task subagent: 保留标题行，去除 <details> 块"""
        md = (
            "#### 🤖 Task (subagent): *分析代码*\n"
            "\n"
            "<details><summary>Task prompt</summary>\n"
            "\n"
            "> Please analyze the code structure...\n"
            "\n"
            "</details>\n"
            "\n"
            "> 分析完成，结构良好。\n"
        )
        result = denoise_markdown(md)
        # 标题保留
        self.assertIn("#### 🤖 Task (subagent): *分析代码*", result)
        # <details> 内容去除
        self.assertNotIn("Task prompt", result)
        self.assertNotIn("Please analyze the code structure", result)
        # 结果摘要保留
        self.assertIn("> 分析完成，结构良好。", result)


# ════════════════════════════════════════════════════════════
#  三、Grep 与 WebSearch 区分测试（两者都用 🔎）
# ════════════════════════════════════════════════════════════

class TestGrepWebSearchDistinction(unittest.TestCase):
    """验证 🔎 Grep 和 🔎 WebSearch 都被正确去除，互不干扰。"""

    def test_grep_and_websearch_both_removed(self):
        md = (
            "#### 🔎 Grep `TODO`\n"
            "\n"
            "```\n"
            "file.py:10:# TODO fix\n"
            "```\n"
            "\n"
            "#### 🔎 WebSearch `python best practices`\n"
            "\n"
            "```\n"
            "Search result 1\n"
            "```\n"
            "\n"
            "#### 💻 Bash: *test*\n"
            "\n"
            "```bash\n"
            "$ echo ok\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 🔎 Grep", result)
        self.assertNotIn("TODO fix", result)
        self.assertNotIn("#### 🔎 WebSearch", result)
        self.assertNotIn("Search result 1", result)
        # Bash 在两者之后，应正常保留
        self.assertIn("#### 💻 Bash:", result)
        self.assertIn("$ echo ok", result)


# ════════════════════════════════════════════════════════════
#  四、代码围栏边界测试
# ════════════════════════════════════════════════════════════

class TestCodeFenceBoundary(unittest.TestCase):
    """验证代码围栏内的伪标题/伪结构标记不被误判。"""

    def test_heading_inside_code_fence_not_interpreted(self):
        """代码围栏内的 #### 和 ### 不应被当作标题"""
        md = (
            "### 🤷 User: *test*\n"
            "\n"
            "```\n"
            "#### 👀 Read `fake.py`\n"
            "### System Info\n"
            "```\n"
        )
        result = denoise_markdown(md)
        # 围栏内的 "假标题" 应原样保留
        self.assertIn("#### 👀 Read `fake.py`", result)
        self.assertIn("### System Info", result)

    def test_nested_code_fence_5_backtick(self):
        """5-backtick 围栏可以包含 3-backtick 围栏"""
        md = (
            "### 🤖 Assistant: *嵌套示例*\n"
            "\n"
            "`````markdown\n"
            "这里有嵌套围栏：\n"
            "```python\n"
            "print('hello')\n"
            "```\n"
            "还有 #### 假标题\n"
            "`````\n"
            "\n"
            "> 嵌套处理完毕。\n"
        )
        result = denoise_markdown(md)
        self.assertIn("```python", result)
        self.assertIn("print('hello')", result)
        self.assertIn("#### 假标题", result)
        self.assertIn("> 嵌套处理完毕。", result)

    def test_code_fence_inside_removed_section(self):
        """被跳过的 section 中的代码围栏不应影响状态机"""
        md = (
            "#### 👀 Read `test.py`\n"
            "\n"
            "<details><summary>Content</summary>\n"
            "\n"
            "```python\n"
            "#### 💻 Bash: *这是代码里的假标题*\n"
            "```\n"
            "\n"
            "</details>\n"
            "\n"
            "#### 💻 Bash: *真正的 Bash*\n"
            "\n"
            "```bash\n"
            "$ ls\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 👀 Read", result)
        self.assertNotIn("这是代码里的假标题", result)
        # 真正的 Bash 不受影响
        self.assertIn("#### 💻 Bash: *真正的 Bash*", result)
        self.assertIn("$ ls", result)

    def test_code_fence_with_language_specifier_not_close(self):
        """带语言标识的 ``` 不应被视为围栏关闭"""
        md = (
            "```python\n"
            "x = 1\n"
            "```ruby\n"      # 这不是关闭！这是围栏内的文本
            "y = 2\n"
            "```\n"           # 这才是关闭
        )
        result = denoise_markdown(md)
        # 如果 ```ruby 被误判为关闭，y = 2 会在围栏外
        # 正确行为：所有内容都在围栏内，全部保留
        self.assertIn("x = 1", result)
        self.assertIn("```ruby", result)
        self.assertIn("y = 2", result)


# ════════════════════════════════════════════════════════════
#  五、连续空行压缩测试
# ════════════════════════════════════════════════════════════

class TestBlankLineCollapse(unittest.TestCase):
    """验证连续空行最多保留两个。"""

    def test_collapse_many_blank_lines(self):
        """5 个连续空行应压缩为 2 个"""
        md = "line1\n\n\n\n\n\nline2"
        result = denoise_markdown(md)
        # 最多两个连续空行 = 最多两个连续 \n\n
        parts = result.split("line1")
        after = parts[1].split("line2")[0]
        newline_count = after.count("\n")
        self.assertLessEqual(newline_count, 3)  # 2 blank lines = \n\n\n

    def test_two_blank_lines_preserved(self):
        """2 个连续空行应原样保留"""
        md = "line1\n\n\nline2"
        result = denoise_markdown(md)
        self.assertIn("line1\n\n\nline2", result)

    def test_removal_creates_excess_blanks(self):
        """去除 section 后产生的多余空行应被压缩"""
        md = (
            "### 🤷 User: *a*\n"
            "\n"
            "```\n"
            "hello\n"
            "```\n"
            "\n"
            "### System Info\n"
            "\n"
            "removed content\n"
            "\n"
            "\n"
            "\n"
            "\n"
            "### 🤷 User: *b*\n"
            "\n"
            "```\n"
            "world\n"
            "```\n"
        )
        result = denoise_markdown(md)
        # System Info 被移除后，不应出现超过 2 个连续空行
        lines = result.split("\n")
        blank_run = 0
        for line in lines:
            if line.strip() == "":
                blank_run += 1
                self.assertLessEqual(blank_run, 2,
                    f"发现 {blank_run} 个连续空行，超过上限 2")
            else:
                blank_run = 0


# ════════════════════════════════════════════════════════════
#  六、鲁棒性测试
# ════════════════════════════════════════════════════════════

class TestRobustness(unittest.TestCase):
    """验证畸形输入的容错能力。"""

    def test_unclosed_thinking_details(self):
        """未闭合的 Thinking <details> 不应吞噬后续内容"""
        md = (
            "### 🤖 Assistant: *thinking*\n"
            "\n"
            "<details><summary>Thinking...</summary>\n"
            "\n"
            "> Thinking without closing tag...\n"
            "\n"
            "### 🤷 User: *这条应该保留*\n"
            "\n"
            "```\n"
            "重要内容\n"
            "```\n"
        )
        result = denoise_markdown(md)
        # Thinking 内容被去除
        self.assertNotIn("Thinking without closing tag", result)
        # 后续 User 消息因 level≤3 标题重置而保留
        self.assertIn("### 🤷 User: *这条应该保留*", result)
        self.assertIn("重要内容", result)

    def test_unclosed_thinking_details_at_eof(self):
        """文件末尾的未闭合 Thinking <details>：不报错，跳过剩余内容"""
        md = (
            "### 🤖 Assistant: *test*\n"
            "\n"
            "<details><summary>Thinking...</summary>\n"
            "\n"
            "> Unclosed at EOF\n"
        )
        result = denoise_markdown(md)
        self.assertIn("### 🤖 Assistant: *test*", result)
        self.assertNotIn("Unclosed at EOF", result)

    def test_empty_input(self):
        """空文件输入不报错"""
        result = denoise_markdown("")
        self.assertEqual(result, "")

    def test_no_headings(self):
        """没有任何标题的纯文本输入应原样保留"""
        md = "line1\nline2\nline3"
        result = denoise_markdown(md)
        self.assertEqual(result, md)

    def test_nested_details_in_thinking(self):
        """Thinking 内嵌套 <details> 应全部移除"""
        md = (
            "<details><summary>Thinking...</summary>\n"
            "\n"
            "> outer thinking\n"
            "<details><summary>Inner</summary>\n"
            "> inner content\n"
            "</details>\n"
            "> more outer thinking\n"
            "\n"
            "</details>\n"
            "\n"
            "> Actual response\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("outer thinking", result)
        self.assertNotIn("inner content", result)
        self.assertNotIn("more outer thinking", result)
        self.assertIn("> Actual response", result)


# ════════════════════════════════════════════════════════════
#  七、Section 跳过边界测试
# ════════════════════════════════════════════════════════════

class TestSectionSkipBoundary(unittest.TestCase):
    """验证 section 跳过的起止边界。"""

    def test_h4_skip_ends_at_next_h4(self):
        """Level-4 跳过在下一个 level-4 标题处结束"""
        md = (
            "#### 👀 Read `a.py`\n"
            "\n"
            "removed content\n"
            "\n"
            "#### 💻 Bash: *kept*\n"
            "\n"
            "```bash\n"
            "$ echo yes\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("removed content", result)
        self.assertIn("#### 💻 Bash: *kept*", result)
        self.assertIn("$ echo yes", result)

    def test_h4_skip_ends_at_h3(self):
        """Level-4 跳过在 level-3 标题处结束"""
        md = (
            "#### 📂 Glob `*.ts`\n"
            "\n"
            "```\n"
            "file1.ts\n"
            "```\n"
            "\n"
            "### 🤷 User: *next message*\n"
            "\n"
            "```\n"
            "user input\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("file1.ts", result)
        self.assertIn("### 🤷 User: *next message*", result)
        self.assertIn("user input", result)

    def test_h3_skip_does_not_end_at_h4(self):
        """Level-3 跳过不会在 level-4 标题处结束"""
        md = (
            "### 💭 Thinking: *深度思考*\n"
            "\n"
            "> thinking content\n"
            "\n"
            "#### 💻 Bash: *这也应该被跳过*\n"
            "\n"
            "```bash\n"
            "$ secret\n"
            "```\n"
            "\n"
            "### 🤷 User: *这里恢复*\n"
            "\n"
            "```\n"
            "visible\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("thinking content", result)
        self.assertNotIn("$ secret", result)
        self.assertIn("### 🤷 User: *这里恢复*", result)
        self.assertIn("visible", result)

    def test_consecutive_remove_sections(self):
        """连续多个被去除的 section"""
        md = (
            "#### 👀 Read `a.py`\n"
            "\n"
            "read content\n"
            "\n"
            "#### 📂 Glob `*.py`\n"
            "\n"
            "glob content\n"
            "\n"
            "#### 🔎 Grep `test`\n"
            "\n"
            "grep content\n"
            "\n"
            "#### 💻 Bash: *survived*\n"
            "\n"
            "```bash\n"
            "$ echo alive\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("read content", result)
        self.assertNotIn("glob content", result)
        self.assertNotIn("grep content", result)
        self.assertIn("$ echo alive", result)


# ════════════════════════════════════════════════════════════
#  八、CLI 测试
# ════════════════════════════════════════════════════════════

class TestCLI(unittest.TestCase):
    """验证命令行接口的行为。"""

    def setUp(self):
        self.script = os.path.join(
            os.path.dirname(__file__), "..", "tools", "denoise_md.py"
        )
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write_tmp(self, name, content):
        path = os.path.join(self.tmpdir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_default_output_filename(self):
        """默认输出文件名为 {原文件名}_denoised.md"""
        inp = self._write_tmp("sample.md", "# Claude Transcript\n")
        subprocess.run(
            [sys.executable, self.script, inp],
            check=True, capture_output=True,
        )
        expected = os.path.join(self.tmpdir, "sample_denoised.md")
        self.assertTrue(os.path.exists(expected),
            f"期望生成 {expected}，但文件不存在")

    def test_custom_output_flag(self):
        """使用 -o 指定输出文件路径"""
        inp = self._write_tmp("input.md", "# Claude Transcript\n")
        out = os.path.join(self.tmpdir, "custom_out.md")
        subprocess.run(
            [sys.executable, self.script, inp, "-o", out],
            check=True, capture_output=True,
        )
        self.assertTrue(os.path.exists(out))

    def test_missing_input_file(self):
        """输入文件不存在时应 exit(1)"""
        result = subprocess.run(
            [sys.executable, self.script, "/nonexistent/file.md"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ERROR", result.stderr)

    def test_output_contains_stats(self):
        """输出文件末尾包含降噪统计信息"""
        inp = self._write_tmp("stats.md", "# Claude Transcript\n\ntest\n")
        out = os.path.join(self.tmpdir, "stats_out.md")
        subprocess.run(
            [sys.executable, self.script, inp, "-o", out],
            check=True, capture_output=True,
        )
        with open(out, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("降噪统计", content)
        self.assertIn("压缩比", content)


# ════════════════════════════════════════════════════════════
#  九、综合场景测试
# ════════════════════════════════════════════════════════════

class TestIntegration(unittest.TestCase):
    """模拟真实对话记录的综合测试。"""

    FULL_TRANSCRIPT = """\
# Claude Transcript

<!-- Generated by claude-code-log v1.0.0 -->

## 📋 Session `abc123`: 初始化项目

### 🤷 User: *初始化*

```
请帮我初始化
```

### 🤖 Assistant: *开始工作*

<details><summary>Thinking...</summary>

> Let me think about this...

</details>

> 好的，我来初始化。

#### 👀 Read `package.json`

<details><summary>Content</summary>

```json
{"name": "test"}
```

</details>

#### 📂 Glob `src/**`

```
src/index.ts
```

#### 🔎 Grep `import`

```
src/index.ts:1:import x
```

#### 🔎 WebSearch `setup guide`

```
Guide found
```

#### 🌐 WebFetch `https://docs.example.com`

```
Documentation content
```

#### 💻 Bash: *安装*

```bash
$ npm install
```

```
done
```

#### ✍️  Write `config.ts`

<details><summary>Content</summary>

```typescript
export default {};
```

</details>

#### ✏️  Edit `index.ts`

```diff
- old
+ new
```

#### 🤖 Task (subagent): *分析*

<details><summary>Prompt</summary>

> Analyze everything

</details>

> 分析完成。

#### ✅ Todo List

- [x] task A
- [ ] task B

### System Info

```
session info
```

### 💭 Thinking: *planning*

> Internal planning...

### 🤷 Command `/commit`

```
/commit -m "init"
```

### 🤖 Assistant: *完成*

> 项目已初始化。
"""

    def test_full_transcript_keep(self):
        """综合：应保留的内容全部存在"""
        result = denoise_markdown(self.FULL_TRANSCRIPT)
        keeps = [
            "# Claude Transcript",
            "## 📋 Session `abc123`: 初始化项目",
            "### 🤷 User: *初始化*",
            "请帮我初始化",
            "### 🤖 Assistant: *开始工作*",
            "> 好的，我来初始化。",
            "#### 💻 Bash: *安装*",
            "$ npm install",
            "#### ✍️  Write `config.ts`",
            "export default {};",
            "#### ✏️  Edit `index.ts`",
            "- old",
            "+ new",
            "#### 🤖 Task (subagent): *分析*",
            "> 分析完成。",
            "### 🤷 Command `/commit`",
            '/commit -m "init"',
            "> 项目已初始化。",
        ]
        for text in keeps:
            self.assertIn(text, result, f"应保留但缺失: {text!r}")

    def test_full_transcript_remove(self):
        """综合：应去除的内容全部消失"""
        result = denoise_markdown(self.FULL_TRANSCRIPT)
        removes = [
            "<!-- Generated by claude-code-log",
            "#### 👀 Read",
            '"name": "test"',
            "#### 📂 Glob",
            "src/index.ts",
            "#### 🔎 Grep",
            "import x",
            "#### 🔎 WebSearch",
            "Guide found",
            "#### 🌐 WebFetch",
            "Documentation content",
            "Thinking...",
            "Let me think about this",
            "Analyze everything",
            "#### ✅ Todo List",
            "task A",
            "### System Info",
            "session info",
            "### 💭 Thinking:",
            "Internal planning",
        ]
        for text in removes:
            self.assertNotIn(text, result, f"应去除但残留: {text!r}")

    def test_full_transcript_no_excessive_blanks(self):
        """综合：去除后无超过 2 个连续空行"""
        result = denoise_markdown(self.FULL_TRANSCRIPT)
        lines = result.split("\n")
        blank_run = 0
        for i, line in enumerate(lines):
            if line.strip() == "":
                blank_run += 1
                self.assertLessEqual(blank_run, 2,
                    f"第 {i+1} 行附近出现 {blank_run} 个连续空行")
            else:
                blank_run = 0


# ════════════════════════════════════════════════════════════
#  十、Bug 1 修复测试 — 多行 Thinking <details> 块
# ════════════════════════════════════════════════════════════

class TestBug1MultiLineThinkingDetails(unittest.TestCase):
    """Bug 1: <details> 和 <summary>Thinking...</summary> 分布在不同行。"""

    def test_multiline_thinking_details_removed(self):
        """<details> 和 Thinking 分两行的情况应被正确移除"""
        md = (
            "### 🤖 Assistant: *thinking*\n"
            "\n"
            "<details>\n"
            "<summary>Thinking...</summary>\n"
            "\n"
            "> The user is working on a game project...\n"
            "> Let me analyze the code structure.\n"
            "\n"
            "</details>\n"
            "\n"
            "> 分析完成，结构良好。\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("Thinking...", result)
        self.assertNotIn("game project", result)
        self.assertNotIn("analyze the code", result)
        self.assertIn("> 分析完成，结构良好。", result)

    def test_multiline_thinking_with_blank_between(self):
        """<details> 和 <summary>Thinking 之间有空行也应被移除"""
        md = (
            "<details>\n"
            "\n"
            "<summary>Thinking...</summary>\n"
            "\n"
            "> Some thinking content.\n"
            "\n"
            "</details>\n"
            "\n"
            "> Actual response.\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("Some thinking content", result)
        self.assertIn("> Actual response.", result)

    def test_singleline_thinking_still_works(self):
        """单行 <details><summary>Thinking... 仍然正常工作"""
        md = (
            "<details><summary>Thinking...</summary>\n"
            "\n"
            "> Inline thinking.\n"
            "\n"
            "</details>\n"
            "\n"
            "> Response.\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("Inline thinking", result)
        self.assertIn("> Response.", result)

    def test_non_thinking_details_preserved(self):
        """非 Thinking 的 <details> 块（如 Write 工具）应保留"""
        md = (
            "#### ✍️  Write `config.ts`\n"
            "\n"
            "<details>\n"
            "<summary>Content of config.ts</summary>\n"
            "\n"
            "```typescript\n"
            "export const x = 1;\n"
            "```\n"
            "\n"
            "</details>\n"
        )
        result = denoise_markdown(md)
        self.assertIn("<details>", result)
        self.assertIn("export const x = 1;", result)
        self.assertIn("</details>", result)

    def test_multiple_multiline_thinking_blocks(self):
        """多个多行 Thinking <details> 块都被移除"""
        md = (
            "### 🤖 Assistant: *first*\n"
            "\n"
            "<details>\n"
            "<summary>Thinking...</summary>\n"
            "\n"
            "> First thinking block.\n"
            "\n"
            "</details>\n"
            "\n"
            "> First response.\n"
            "\n"
            "### 🤖 Assistant: *second*\n"
            "\n"
            "<details>\n"
            "<summary>Thinking...</summary>\n"
            "\n"
            "> Second thinking block.\n"
            "\n"
            "</details>\n"
            "\n"
            "> Second response.\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("First thinking block", result)
        self.assertNotIn("Second thinking block", result)
        self.assertIn("> First response.", result)
        self.assertIn("> Second response.", result)


# ════════════════════════════════════════════════════════════
#  十一、Bug 2 修复测试 — 子代理内部工具调用过滤
# ════════════════════════════════════════════════════════════

class TestBug2SubAgentToolRemoval(unittest.TestCase):
    """Bug 2: 子代理内部 level 5-6 的 Read/Glob/Grep 等工具应被过滤。"""

    def test_level6_read_removed(self):
        """###### 👀 Read 应被移除"""
        md = (
            "#### Agent\n"
            "\n"
            "##### 🔗 Sub-assistant: *分析代码*\n"
            "\n"
            "###### 👀 Read `ArtTestScene.unity`\n"
            "\n"
            "<details><summary>Content</summary>\n"
            "\n"
            "```yaml\n"
            "m_ObjectHideFlags: 0\n"
            "```\n"
            "\n"
            "</details>\n"
            "\n"
            "###### 💻 Bash: *next*\n"
            "\n"
            "```bash\n"
            "$ echo done\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("###### 👀 Read", result)
        self.assertNotIn("m_ObjectHideFlags", result)
        # Sub-assistant heading and Bash should survive
        self.assertIn("##### 🔗 Sub-assistant: *分析代码*", result)
        self.assertIn("###### 💻 Bash: *next*", result)

    def test_level6_glob_removed(self):
        """###### 📂 Glob 应被移除"""
        md = (
            "###### 📂 Glob `src/**/*.cs`\n"
            "\n"
            "```\n"
            "src/Player.cs\n"
            "src/Enemy.cs\n"
            "```\n"
            "\n"
            "###### 💻 Bash: *kept*\n"
            "\n"
            "```bash\n"
            "$ echo yes\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("###### 📂 Glob", result)
        self.assertNotIn("Player.cs", result)
        self.assertIn("###### 💻 Bash: *kept*", result)

    def test_level6_grep_removed(self):
        """###### 🔎 Grep 应被移除"""
        md = (
            "###### 🔎 Grep `OnCollision`\n"
            "\n"
            "```\n"
            "Player.cs:42:void OnCollisionEnter\n"
            "```\n"
            "\n"
            "###### 💻 Bash: *kept*\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("###### 🔎 Grep", result)
        self.assertNotIn("OnCollisionEnter", result)
        self.assertIn("###### 💻 Bash: *kept*", result)

    def test_level5_read_removed(self):
        """##### 👀 Read 也应被移除（level 5）"""
        md = (
            "##### 👀 Read `readme.md`\n"
            "\n"
            "```\n"
            "# README\n"
            "```\n"
            "\n"
            "##### 💻 Bash: *kept*\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("##### 👀 Read", result)
        self.assertIn("##### 💻 Bash: *kept*", result)

    def test_level4_still_works(self):
        """#### 👀 Read (原有 level 4) 仍然正常移除"""
        md = (
            "#### 👀 Read `file.py`\n"
            "\n"
            "```\n"
            "content\n"
            "```\n"
            "\n"
            "#### 💻 Bash: *kept*\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("#### 👀 Read", result)
        self.assertIn("#### 💻 Bash: *kept*", result)

    def test_mixed_levels_all_removed(self):
        """混合 level 4/5/6 的工具调用都应被移除"""
        md = (
            "#### 👀 Read `a.py`\n"
            "\n"
            "level 4 read content\n"
            "\n"
            "#### Agent\n"
            "\n"
            "##### 🔗 Sub-assistant: *test*\n"
            "\n"
            "###### 📂 Glob `*.py`\n"
            "\n"
            "level 6 glob content\n"
            "\n"
            "###### 🔎 Grep `test`\n"
            "\n"
            "level 6 grep content\n"
            "\n"
            "###### 👀 Read `b.py`\n"
            "\n"
            "level 6 read content\n"
            "\n"
            "### 🤷 User: *next*\n"
            "\n"
            "```\n"
            "visible\n"
            "```\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("level 4 read content", result)
        self.assertNotIn("level 6 glob content", result)
        self.assertNotIn("level 6 grep content", result)
        self.assertNotIn("level 6 read content", result)
        self.assertIn("### 🤷 User: *next*", result)
        self.assertIn("visible", result)

    def test_level5_thinking_heading_removed(self):
        """##### 💭 Thinking: (level 5 独立 Thinking 标题) 应被移除"""
        md = (
            "##### 💭 Thinking: *子代理思考*\n"
            "\n"
            "> Sub-agent internal planning...\n"
            "\n"
            "##### 🔗 Sub-assistant: *结果*\n"
            "\n"
            "> 分析完成。\n"
        )
        result = denoise_markdown(md)
        self.assertNotIn("##### 💭 Thinking:", result)
        self.assertNotIn("Sub-agent internal planning", result)
        self.assertIn("##### 🔗 Sub-assistant: *结果*", result)
        self.assertIn("> 分析完成。", result)


if __name__ == "__main__":
    unittest.main()
