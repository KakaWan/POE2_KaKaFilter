@echo off
chcp 65001 >nul
setlocal EnableExtensions
title KaKa Filter - Build Standalone EXE
cd /d "%~dp0.."
python build\build_exe.py
if errorlevel 1 (
    echo.
    echo [打包失败] 请检查上方错误信息。
    pause
    exit /b 1
)
echo.
pause
