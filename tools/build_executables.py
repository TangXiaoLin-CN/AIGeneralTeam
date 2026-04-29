#!/usr/bin/env python3
"""
将关键工具脚本打包为独立可执行文件（无需 Python 环境即可运行）。
依赖 PyInstaller：pip install pyinstaller

用法:
    python tools/build_executables.py [--targets all|setup|sync-skills|sync-template]

输出目录: dist/
"""
import argparse
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent

TARGETS = {
    "setup": {
        "script": "tools/setup.py",
        "name": "setup",
        "description": "项目首次初始化",
        "extra_data": ["tools/setup_steps"],
    },
    "sync-skills": {
        "script": "tools/sync-skills.py",
        "name": "sync-skills",
        "description": "技能文件跨平台同步",
        "extra_data": ["tools/platform_adapters", "tools/sync_skills_utils.py"],
    },
    "sync-template": {
        "script": "tools/sync-template.py",
        "name": "sync-template",
        "description": "模板同步工具",
        "extra_data": [],
    },
    "diff-from-template": {
        "script": "tools/diff-from-template.py",
        "name": "diff-from-template",
        "description": "模板回馈分析",
        "extra_data": [],
    },
}


def check_pyinstaller():
    try:
        import PyInstaller  # noqa: F401
        return True
    except ImportError:
        return False


def build_target(name: str, info: dict) -> bool:
    script = REPO_ROOT / info["script"]
    if not script.is_file():
        print(f"[SKIP] {name}: 脚本不存在 {script}")
        return False

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--name", info["name"],
        "--distpath", str(REPO_ROOT / "dist"),
        "--workpath", str(REPO_ROOT / "build"),
        "--specpath", str(REPO_ROOT / "build"),
    ]

    for extra in info.get("extra_data", []):
        src = REPO_ROOT / extra
        if src.is_dir():
            cmd.extend(["--add-data", f"{src}{os.pathsep}{Path(extra).name}"])
        elif src.is_file():
            cmd.extend(["--add-data", f"{src}{os.pathsep}."])

    cmd.append(str(script))

    print(f"\n{'='*50}")
    print(f"打包: {name} ({info['description']})")
    print(f"{'='*50}")

    result = subprocess.run(cmd, cwd=str(REPO_ROOT))
    if result.returncode == 0:
        print(f"[OK] {name} -> dist/{info['name']}")
        return True
    else:
        print(f"[FAIL] {name} 打包失败")
        return False


def main():
    import os  # noqa: used in build_target for os.pathsep
    globals()["os"] = os

    parser = argparse.ArgumentParser(description="打包工具脚本为独立可执行文件")
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=list(TARGETS.keys()) + ["all"],
        default=["all"],
        help="要打包的目标（默认 all）",
    )
    args = parser.parse_args()

    if not check_pyinstaller():
        print("错误: 未安装 PyInstaller")
        print("请运行: pip install pyinstaller")
        return 1

    targets = list(TARGETS.keys()) if "all" in args.targets else args.targets
    (REPO_ROOT / "dist").mkdir(exist_ok=True)

    success, fail = 0, 0
    for name in targets:
        if build_target(name, TARGETS[name]):
            success += 1
        else:
            fail += 1

    print(f"\n打包完成: {success} 成功, {fail} 失败")
    print(f"输出目录: {REPO_ROOT / 'dist'}")

    if success > 0:
        print("\n使用方式:")
        print("  Windows: dist\\setup.exe")
        print("  macOS/Linux: ./dist/setup")

    return 0 if fail == 0 else 1


if __name__ == "__main__":
    import os
    raise SystemExit(main())
