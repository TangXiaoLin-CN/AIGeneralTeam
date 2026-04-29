#!/usr/bin/env python3
"""
模板同步工具：从 template 远端拉取更新并合并到当前实例。

用法:
    python tools/sync-template.py [--check] [--merge]

工作流程:
    1. git fetch template
    2. 显示 template/main 与当前分支的差异
    3. --merge 时执行合并，并按文件类型提供冲突解决指导
"""
import argparse
import json
import subprocess
from pathlib import Path


def repo_root() -> Path:
    """获取仓库根目录。"""
    return Path(__file__).resolve().parent.parent


def run_git(*args: str, cwd: Path = None) -> subprocess.CompletedProcess:
    """执行 git 命令。"""
    if cwd is None:
        cwd = repo_root()
    return subprocess.run(
        ["git"] + list(args),
        capture_output=True, text=True, cwd=str(cwd), encoding="utf-8"
    )


def load_config() -> dict:
    """加载项目配置。"""
    config_path = repo_root() / "project.config.json"
    if config_path.is_file():
        return json.loads(config_path.read_text(encoding="utf-8"))
    return {}


def check_template_remote(config: dict) -> bool:
    """检查 template 远端是否已配置。"""
    remote_name = config.get("template_remote", "template")
    result = run_git("remote", "get-url", remote_name)
    if result.returncode != 0:
        template_source = config.get("template_source", "")
        print(f"错误: 未找到远端 '{remote_name}'。")
        if template_source:
            print(f"请运行: git remote add {remote_name} {template_source}")
        else:
            print(f"请在 project.config.json 中设置 template_source，然后运行:")
            print(f"  git remote add {remote_name} <template-repo-url>")
        return False
    print(f"模板远端: {remote_name} -> {result.stdout.strip()}")
    return True


def fetch_template(config: dict) -> bool:
    """从 template 远端拉取最新代码。"""
    remote_name = config.get("template_remote", "template")
    print(f"正在从 {remote_name} 拉取更新...")
    result = run_git("fetch", remote_name)
    if result.returncode != 0:
        print(f"拉取失败: {result.stderr}")
        return False
    print("拉取成功。")
    return True


def show_diff(config: dict) -> None:
    """显示模板与当前分支的差异。"""
    remote_name = config.get("template_remote", "template")
    ref = f"{remote_name}/main"

    # 文件变更统计
    result = run_git("diff", "--stat", f"HEAD...{ref}")
    if result.returncode == 0 and result.stdout.strip():
        print(f"\n与 {ref} 的差异:")
        print(result.stdout)
    else:
        print(f"\n当前分支与 {ref} 没有差异。")
        return

    # 按类别分组
    result = run_git("diff", "--name-status", f"HEAD...{ref}")
    if result.returncode != 0:
        return

    categories = {
        "框架文件（建议接受模板更新）": [],
        "技能文件（需要审查合并）": [],
        "工具脚本（建议接受模板更新）": [],
        "项目特定文件（保留实例版本）": [],
        "其他": [],
    }

    for line in result.stdout.strip().splitlines():
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) < 2:
            continue
        status, filepath = parts[0], parts[1]

        if filepath.startswith("skills/") or filepath.startswith(".claude/skills/"):
            categories["技能文件（需要审查合并）"].append(f"  {status}\t{filepath}")
        elif filepath.startswith("tools/"):
            categories["工具脚本（建议接受模板更新）"].append(f"  {status}\t{filepath}")
        elif filepath in ("CLAUDE.md", "CODEBUDDY.md", "TEMPLATE_DEV.md", ".gitignore"):
            categories["框架文件（建议接受模板更新）"].append(f"  {status}\t{filepath}")
        elif filepath.startswith("tasks/") or filepath == "project.config.json":
            categories["项目特定文件（保留实例版本）"].append(f"  {status}\t{filepath}")
        else:
            categories["其他"].append(f"  {status}\t{filepath}")

    print("\n文件分类指导:")
    for cat, file_lines in categories.items():
        if file_lines:
            print(f"\n{cat}:")
            for entry in file_lines:
                print(entry)


MERGE_GUIDANCE = """
合并冲突解决指导:

1. 框架文件（CLAUDE.md, .gitignore 等）:
   - 通常接受模板版本（theirs）
   - 如果实例有自定义的 Code Style 段落，手动保留

2. 技能文件（skills/, .claude/skills/ 等）:
   - 合并后运行 python tools/sync-skills.py 重新生成
   - 保留实例的自定义技能，接受模板的框架改进

3. 工具脚本（tools/）:
   - 通常接受模板版本
   - 如果实例有自定义修改，需手动合并

4. 项目特定文件（tasks/, project.config.json 等）:
   - 保留实例版本（ours）
   - 这些文件不应该从模板更新

解决冲突后:
  git add <resolved-files>
  git commit
  python tools/sync-skills.py  # 重新生成平台技能文件
"""


def merge_template(config: dict) -> bool:
    """执行模板合并。"""
    remote_name = config.get("template_remote", "template")
    ref = f"{remote_name}/main"

    print(f"\n正在合并 {ref}...")
    result = run_git(
        "merge", ref,
        "--no-ff",
        "-m", f"[template-sync] 从模板同步更新"
    )

    if result.returncode != 0:
        if "CONFLICT" in result.stdout or "CONFLICT" in result.stderr:
            print("\n合并产生冲突，需要手动解决。")
            print(MERGE_GUIDANCE)
            return False
        print(f"合并失败: {result.stderr}")
        return False

    print("合并成功！")
    print("\n建议运行以下命令重新生成平台文件:")
    print("  python tools/sync-skills.py")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="从模板远端同步更新")
    parser.add_argument("--check", action="store_true", help="仅检查差异，不合并")
    parser.add_argument("--merge", action="store_true", help="执行合并")
    args = parser.parse_args()

    config = load_config()

    if not check_template_remote(config):
        return 1

    if not fetch_template(config):
        return 1

    show_diff(config)

    if args.merge:
        if not merge_template(config):
            return 1
    elif not args.check:
        print("\n使用 --merge 执行合并，或 --check 仅查看差异。")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
