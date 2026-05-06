@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo  GeneralAITeam - 首次初始化
echo ============================================
echo.

where python >nul 2>&1
if %ERRORLEVEL% == 0 (
    python tools/setup.py
    goto :end
)

where python3 >nul 2>&1
if %ERRORLEVEL% == 0 (
    python3 tools/setup.py
    goto :end
)

where py >nul 2>&1
if %ERRORLEVEL% == 0 (
    py tools/setup.py
    goto :end
)

echo [错误] 未检测到 Python 环境。
echo.
echo 请选择以下方式之一安装 Python：
echo   1. 从 https://www.python.org/downloads/ 下载安装
echo   2. 使用 winget: winget install Python.Python.3.11
echo   3. 使用 scoop:  scoop install python
echo.
echo 安装后重新运行此脚本。
echo 或者使用预编译版本: dist/setup.exe （如果存在）
echo.

if exist "dist\setup.exe" (
    echo 检测到预编译版本，是否使用？[Y/N]
    set /p choice=
    if /i "%choice%"=="Y" (
        dist\setup.exe
        goto :end
    )
)

:end
pause
