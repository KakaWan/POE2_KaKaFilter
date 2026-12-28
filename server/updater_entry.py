"""Standalone console entry point for 一键更新卡卡过滤.exe."""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

# Ensure UTF-8 console output on Windows
if sys.platform.startswith("win"):
    try:
        import ctypes

        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        ctypes.windll.kernel32.SetConsoleCP(65001)
    except Exception:
        pass
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

if not getattr(sys, "frozen", False):
    _root = pathlib.Path(__file__).resolve().parent.parent
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))

from server.app import run_update


def main() -> int:
    parser = argparse.ArgumentParser(description="卡卡过滤 - 一键行情更新与过滤生成")
    parser.add_argument("--output-dir", default=None, help="手动指定过滤文件输出目录并保存配置")
    parser.add_argument("--no-pause", action="store_true", help="完成后直接退出，不等待按键")
    args = parser.parse_args()

    rc = run_update(args.output_dir)

    if not args.no_pause and sys.stdin is not None and os.environ.get("KAKA_NO_PAUSE") != "1":
        try:
            input("\n按回车键关闭窗口...")
        except (EOFError, KeyboardInterrupt):
            pass
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
