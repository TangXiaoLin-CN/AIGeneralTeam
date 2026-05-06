"""
Step: Detect code repository and configure project.config.json.

For standalone mode (AI repo separate from code repo):
- Detects the code repository location (parent dir, sibling dirs)
- Identifies branch structure (main/master, develop)
- Optionally creates a develop branch
- Prepares .gitignore in the code repo (.worktrees/, AI repo dir)
- Updates project.config.json with real values
- Sets initialized = True

Supports --non-interactive for CI/automation (uses auto-detected defaults).
"""

import json
import os
import subprocess
import sys


def should_run(project_root):
    config_path = os.path.join(project_root, "project.config.json")
    if not os.path.exists(config_path):
        return True
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        return not config.get("initialized", False)
    except (json.JSONDecodeError, IOError):
        return True


def _is_git_repo(path):
    """检查路径是否为 git 仓库根目录。"""
    return os.path.isdir(os.path.join(path, ".git"))


def _git_branches(repo_path):
    """获取仓库的本地分支列表。"""
    result = subprocess.run(
        ["git", "branch", "--format=%(refname:short)"],
        capture_output=True, text=True, cwd=repo_path
    )
    if result.returncode != 0:
        return []
    return [b.strip() for b in result.stdout.strip().split("\n") if b.strip()]


def _detect_main_branch(branches):
    """识别主分支名称。"""
    for candidate in ("main", "master"):
        if candidate in branches:
            return candidate
    return branches[0] if branches else None


def _detect_code_repo(project_root):
    """自动探测代码仓库位置。

    搜索策略：
    1. 父目录是否为 git repo（最常见的 standalone 布局）
    2. 当前目录是否同时包含代码文件（embedded 模式）
    """
    parent_dir = os.path.dirname(project_root)

    if _is_git_repo(parent_dir):
        return parent_dir, "standalone"

    if _is_git_repo(project_root):
        return project_root, "embedded"

    return None, None


def _prompt(message, default=""):
    """交互式提示，支持默认值。"""
    if default:
        raw = input(f"{message} [{default}]: ").strip()
        return raw if raw else default
    return input(f"{message}: ").strip()


def _confirm(message, default=True):
    """Y/n 确认提示。"""
    suffix = "[Y/n]" if default else "[y/N]"
    raw = input(f"{message} {suffix}: ").strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes")


def _ensure_gitignore_entry(file_path, entry, comment=None):
    """确保 .gitignore 中包含指定条目。"""
    content = ""
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

    if entry in content.split("\n"):
        return False

    with open(file_path, "a", encoding="utf-8") as f:
        if content and not content.endswith("\n"):
            f.write("\n")
        if comment:
            f.write(f"\n# {comment}\n")
        f.write(f"{entry}\n")
    return True


def _configure_interactive(project_root):
    """交互式项目配置。"""
    config_path = os.path.join(project_root, "project.config.json")
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    # 1. 探测代码仓库
    code_repo, mode = _detect_code_repo(project_root)

    if code_repo:
        repo_name = os.path.basename(code_repo)
        branches = _git_branches(code_repo)
        main_branch = _detect_main_branch(branches)

        print(f"\n  检测到{'父目录' if mode == 'standalone' else '当前目录'}"
              f" {code_repo} 是一个 git 仓库")
        print(f"  分支: {', '.join(branches[:10])}")
        if main_branch:
            print(f"  主分支: {main_branch}")

        if not _confirm(f"\n  确认这是你的代码仓库吗？"):
            code_repo = None

    if not code_repo:
        custom_path = _prompt("  请输入代码仓库路径")
        if custom_path and os.path.isdir(custom_path):
            code_repo = os.path.abspath(custom_path)
            mode = "standalone" if code_repo != project_root else "embedded"
            branches = _git_branches(code_repo)
            main_branch = _detect_main_branch(branches)
            repo_name = os.path.basename(code_repo)
        else:
            print("  [SKIP] 未找到代码仓库，跳过项目配置")
            return

    # 2. 项目名称
    project_name = _prompt("  项目名称", repo_name)

    # 3. develop 分支
    has_develop = "develop" in branches
    if has_develop:
        print(f"  [OK] develop 分支已存在")
    elif main_branch:
        if _confirm(f"  是否基于 {main_branch} 创建 develop 分支？"):
            result = subprocess.run(
                ["git", "branch", "develop", main_branch],
                capture_output=True, text=True, cwd=code_repo
            )
            if result.returncode == 0:
                print(f"  [CREATED] develop 分支（基于 {main_branch}）")
                has_develop = True
            else:
                print(f"  [ERROR] 创建 develop 失败: {result.stderr.strip()}")

    base_branch = "develop" if has_develop else (main_branch or "main")

    # 4. 准备代码仓库 .gitignore
    code_gitignore = os.path.join(code_repo, ".gitignore")
    if _ensure_gitignore_entry(code_gitignore, ".worktrees/",
                               "Git worktrees for isolated development"):
        print("  [UPDATED] 代码仓库 .gitignore: 添加 .worktrees/")

    if mode == "standalone":
        ai_dir_name = os.path.basename(project_root)
        rel_check = os.path.relpath(project_root, code_repo)
        is_nested = not rel_check.startswith("..")
        if is_nested:
            if _ensure_gitignore_entry(code_gitignore, f"{ai_dir_name}/",
                                       "AI management repo"):
                print(f"  [UPDATED] 代码仓库 .gitignore: 添加 {ai_dir_name}/")

    # 5. 更新 project.config.json
    relative_path = os.path.relpath(code_repo, project_root)
    config["project_name"] = project_name
    config["ai_repo_mode"] = mode
    config["initialized"] = True

    if config.get("related_repos"):
        config["related_repos"][0]["path"] = relative_path
        config["related_repos"][0]["branch"] = base_branch
        config["related_repos"][0]["description"] = f"{project_name} 主代码仓库"
    else:
        config["related_repos"] = [{
            "name": "代码仓库",
            "path": relative_path,
            "branch": base_branch,
            "description": f"{project_name} 主代码仓库"
        }]

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"\n  [OK] project.config.json 已更新")
    print(f"       项目名称: {project_name}")
    print(f"       仓库模式: {mode}")
    print(f"       代码仓库: {relative_path}")
    print(f"       基础分支: {base_branch}")


def _configure_non_interactive(project_root):
    """非交互式配置（CI/自动化），使用自动探测的默认值。"""
    config_path = os.path.join(project_root, "project.config.json")
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    code_repo, mode = _detect_code_repo(project_root)
    if not code_repo:
        print("  [SKIP] 未找到代码仓库，跳过自动配置")
        return

    repo_name = os.path.basename(code_repo)
    branches = _git_branches(code_repo)
    main_branch = _detect_main_branch(branches)
    has_develop = "develop" in branches

    if not has_develop and main_branch:
        subprocess.run(
            ["git", "branch", "develop", main_branch],
            capture_output=True, text=True, cwd=code_repo
        )
        has_develop = True
        print(f"  [CREATED] develop 分支（基于 {main_branch}）")

    base_branch = "develop" if has_develop else (main_branch or "main")

    code_gitignore = os.path.join(code_repo, ".gitignore")
    _ensure_gitignore_entry(code_gitignore, ".worktrees/",
                            "Git worktrees for isolated development")

    if mode == "standalone":
        ai_dir_name = os.path.basename(project_root)
        rel_check = os.path.relpath(project_root, code_repo)
        if not rel_check.startswith(".."):
            _ensure_gitignore_entry(code_gitignore, f"{ai_dir_name}/",
                                    "AI management repo")

    relative_path = os.path.relpath(code_repo, project_root)
    config["project_name"] = repo_name
    config["ai_repo_mode"] = mode
    config["initialized"] = True
    if config.get("related_repos"):
        config["related_repos"][0]["path"] = relative_path
        config["related_repos"][0]["branch"] = base_branch
        config["related_repos"][0]["description"] = f"{repo_name} 主代码仓库"
    else:
        config["related_repos"] = [{
            "name": "代码仓库",
            "path": relative_path,
            "branch": base_branch,
            "description": f"{repo_name} 主代码仓库"
        }]

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"  [OK] project.config.json 已自动配置 ({mode}, {base_branch})")


def run(project_root):
    print("## Configuring project...")

    non_interactive = "--non-interactive" in sys.argv

    if non_interactive:
        _configure_non_interactive(project_root)
    else:
        _configure_interactive(project_root)
