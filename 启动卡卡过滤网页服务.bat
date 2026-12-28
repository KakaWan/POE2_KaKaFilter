@echo off
chcp 65001 >nul
setlocal EnableExtensions
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
title KaKa Filter Studio
cd /d "%~dp0"

set "PY_EXE="
set "PY_ARGS="
if exist "%~dp0runtime\python\python.exe" (
    set "PY_EXE=%~dp0runtime\python\python.exe"
)
if not defined PY_EXE (
    python -c "import sys" >nul 2>nul
    if not errorlevel 1 set "PY_EXE=python"
)
if not defined PY_EXE (
    py -3 -c "import sys" >nul 2>nul
    if not errorlevel 1 (
        set "PY_EXE=py"
        set "PY_ARGS=-3"
    )
)

if not defined PY_EXE (
    echo ============================================================
    echo [错误] 未找到内置运行环境 runtime\python\python.exe，且系统未安装 Python。
    echo        请确保完整解压了整个 kaka_filter 文件夹（含 runtime 目录）。
    echo ============================================================
    echo.
    pause
    exit /b 1
)

"%PY_EXE%" %PY_ARGS% server\app.py launch --host 127.0.0.1 --port 8765 --idle-timeout 1800
if errorlevel 1 (
    echo.
    echo ============================================================
    echo [启动失败] 请查看上方错误信息，按任意键关闭窗口。
    echo ============================================================
    pause
    exit /b 1
)

exit /b 0
