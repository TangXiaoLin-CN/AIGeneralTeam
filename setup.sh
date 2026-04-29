#!/bin/bash
echo "============================================"
echo " GeneralAITeam - 首次初始化"
echo "============================================"
echo

if command -v python3 &>/dev/null; then
    python3 tools/setup.py
    exit $?
fi

if command -v python &>/dev/null; then
    python tools/setup.py
    exit $?
fi

echo "[错误] 未检测到 Python 环境。"
echo
echo "请选择以下方式之一安装 Python："
echo "  macOS:   brew install python3"
echo "  Ubuntu:  sudo apt install python3"
echo "  Arch:    sudo pacman -S python"
echo
echo "安装后重新运行此脚本。"

if [ -f "dist/setup" ]; then
    echo
    echo "检测到预编译版本 dist/setup，是否使用？[y/N]"
    read -r choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        ./dist/setup
        exit $?
    fi
fi

exit 1
