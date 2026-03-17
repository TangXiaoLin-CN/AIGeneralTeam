#!/usr/bin/env python3
"""
MD 对话记录降噪脚本 - 去除 claude-code-log 导出的 MD 文件中的噪音内容。

Usage:
    python tools/denoise_md.py input.md [-o output.md]
"""

import argparse
import os
import re
import sys


# ── Section heading prefixes to REMOVE entirely ──

# Tool prefixes — level-agnostic (match after stripping leading #'s)
# Handles both direct calls (####) and sub-agent nested calls (######)
REMOVE_TOOL_PREFIXES = [
    "👀 Read",
    "📂 Glob",
    "🔎 Grep",
    "🔎 WebSearch",
    "🌐 WebFetch",
    "✅ Todo List",
]

# Level-3 only removals
REMOVE_H3_PREFIXES = [
    "### System Info",
    "### System Warning",
    "### System Error",
    "### System Hook",
]

# Special: Task subagent — keep heading line, remove <details> blocks inside
TASK_SUBAGENT_PREFIX = "🤖 Task (subagent):"


def _heading_level(line: str) -> int:
    """Return markdown heading level (1-6), or 0 if not a heading."""
    m = re.match(r"^(#{1,6})\s", line)
    return len(m.group(1)) if m else 0


def _fence_tick_count(line: str) -> int:
    """If line starts a backtick code fence, return the backtick count; else 0."""
    m = re.match(r"^(`{3,})", line.strip())
    return len(m.group(1)) if m else 0


def _is_fence_close(line: str, open_ticks: int) -> bool:
    """Check if line closes a code fence opened with *open_ticks* backticks."""
    m = re.match(r"^(`{3,})\s*$", line.strip())
    return m is not None and len(m.group(1)) >= open_ticks


def _matches_prefix(line: str, prefixes: list) -> bool:
    """Check if the stripped line starts with any of *prefixes*."""
    s = line.strip()
    return any(s.startswith(p) for p in prefixes)


def denoise_markdown(content: str) -> str:
    """
    对 claude-code-log 导出的 MD 内容进行降噪处理。

    Args:
        content: 原始 MD 文件内容字符串
    Returns:
        降噪后的 MD 内容字符串
    """
    lines = content.split("\n")
    out: list[str] = []

    # ── state ──
    in_fence = False            # inside a code fence
    fence_ticks = 0             # backtick count of the opening fence
    skipping_section = False    # skipping a heading-delimited section
    skip_level = 0              # heading level that triggered the skip
    skip_details = 0            # depth of <details> blocks being removed
    task_subagent = False       # inside Task (subagent) section
    pending_details: list[str] | None = None  # buffered lines for multi-line <details> check

    for line in lines:
        stripped = line.strip()

        # ── 1. Code fence tracking (highest priority) ──
        if in_fence:
            if _is_fence_close(stripped, fence_ticks):
                in_fence = False
                fence_ticks = 0
            # keep or skip the line based on outer state
            if skip_details > 0 or skipping_section:
                continue
            if pending_details is not None:
                pending_details.append(line)
            else:
                out.append(line)
            continue

        ticks = _fence_tick_count(stripped)
        if ticks:
            in_fence = True
            fence_ticks = ticks
            if skip_details > 0 or skipping_section:
                continue
            if pending_details is not None:
                pending_details.append(line)
            else:
                out.append(line)
            continue

        # ── 2. <details> block removal ──

        # 2a. Resolve pending <details>: is it a Thinking block?
        if pending_details is not None:
            if "Thinking" in stripped:
                # Confirmed multi-line Thinking <details> — start skipping
                skip_details += 1
                pending_details = None
                continue
            elif stripped == "":
                # Blank line between <details> and <summary>, keep buffering
                pending_details.append(line)
                continue
            else:
                # Not a Thinking block — flush buffered lines to output
                out.extend(pending_details)
                pending_details = None
                # Fall through to process current line normally

        # 2b. Single-line Thinking <details>
        if "<details>" in stripped and "Thinking" in stripped:
            skip_details += 1
            continue

        # 2c. Standalone <details> — might be multi-line Thinking
        if (
            "<details>" in stripped
            and "Thinking" not in stripped
            and skip_details == 0
            and not skipping_section
            and not task_subagent
        ):
            pending_details = [line]
            continue

        # 2d. Inside a <details> skip
        if skip_details > 0:
            # A major heading (level ≤ 3) resets unclosed <details> —
            # malformed input should not swallow the rest of the file.
            lvl = _heading_level(stripped)
            if lvl and lvl <= 3:
                skip_details = 0
                task_subagent = False
                # fall through to normal heading processing
            else:
                if "<details>" in stripped:
                    skip_details += 1
                if "</details>" in stripped:
                    skip_details -= 1
                continue

        # Task subagent: strip <details> blocks inside, keep other content
        if task_subagent and "<details>" in stripped:
            skip_details += 1
            continue

        # ── 3. Section skipping ──
        if skipping_section:
            lvl = _heading_level(stripped)
            if lvl and lvl <= skip_level:
                # new heading at same/higher level ends the skip — fall through
                skipping_section = False
                skip_level = 0
            else:
                continue

        # ── 4. Heading classification ──
        lvl = _heading_level(stripped)
        if lvl:
            # Extract content after heading markers for level-agnostic matching
            heading_content = stripped.lstrip("#").strip()

            # leaving any level-≤4 heading resets task_subagent
            if lvl <= 4:
                task_subagent = False

            # Level 3: System messages
            if lvl == 3 and _matches_prefix(stripped, REMOVE_H3_PREFIXES):
                skipping_section = True
                skip_level = 3
                continue

            # Any level ≥ 3: standalone Thinking heading
            if lvl >= 3 and heading_content.startswith("💭 Thinking:"):
                skipping_section = True
                skip_level = lvl
                continue

            # Any level ≥ 4: tool call removals (handles sub-agent nesting)
            if lvl >= 4 and _matches_prefix(heading_content, REMOVE_TOOL_PREFIXES):
                skipping_section = True
                skip_level = lvl
                continue

            # Task subagent — keep title, mark for <details> removal
            if lvl >= 4 and heading_content.startswith(TASK_SUBAGENT_PREFIX):
                task_subagent = True
                out.append(line)
                continue

            # everything else (session titles, user, assistant, bash, write, edit…): keep
            out.append(line)
            continue

        # ── 5. HTML comment removal ──
        if stripped.startswith("<!-- Generated by claude-code-log"):
            continue

        # ── 6. Regular content — keep ──
        out.append(line)

    # Flush any remaining pending <details> buffer
    if pending_details is not None:
        out.extend(pending_details)

    # ── Post-processing: collapse consecutive blank lines to at most 2 ──
    result: list[str] = []
    blank_run = 0
    for line in out:
        if line.strip() == "":
            blank_run += 1
            if blank_run <= 2:
                result.append(line)
        else:
            blank_run = 0
            result.append(line)

    return "\n".join(result)


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="对 claude-code-log 导出的 MD 文件进行降噪处理",
    )
    parser.add_argument("input", help="输入的 MD 文件路径")
    parser.add_argument(
        "-o", "--output",
        help="输出文件路径（默认: {原文件名}_denoised.md）",
    )
    args = parser.parse_args()

    # Validate input
    if not os.path.exists(args.input):
        print(f"[ERROR] 文件不存在: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        base, ext = os.path.splitext(args.input)
        output_path = f"{base}_denoised{ext}"

    # Read input
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        print(
            f"[ERROR] 文件编码错误，请确保文件为 UTF-8 编码: {args.input}",
            file=sys.stderr,
        )
        sys.exit(1)
    except OSError as e:
        print(f"[ERROR] 读取文件失败: {e}", file=sys.stderr)
        sys.exit(1)

    original_lines = len(content.split("\n"))

    # Denoise
    result = denoise_markdown(content)

    denoised_lines = len(result.split("\n"))
    ratio = (1 - denoised_lines / original_lines) * 100 if original_lines else 0

    # Append statistics
    stats = (
        f"\n\n---\n"
        f"*降噪统计: 原始 {original_lines} 行 → {denoised_lines} 行, "
        f"压缩比 {ratio:.1f}%*\n"
    )
    result += stats

    # Write output
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)
    except OSError as e:
        print(f"[ERROR] 写入文件失败: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] 降噪完成: {args.input} → {output_path}")
    print(
        f"[OK] 原始 {original_lines} 行 → {denoised_lines} 行 "
        f"(压缩 {ratio:.1f}%)"
    )


if __name__ == "__main__":
    main()
