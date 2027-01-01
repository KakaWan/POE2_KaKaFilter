"""Build standalone zero-dependency Windows EXEs for KaKa Filter via PyInstaller.

Outputs to <project_root>/dist/卡卡过滤_v{APP_VERSION}/:
  1. 卡卡过滤.exe           (--onefile --noconsole, Web UI studio + bundled web & sounds)
  2. 一键更新卡卡过滤.exe   (--onefile --console, one-click market price update & filter build)
"""

from __future__ import annotations

import pathlib
import shutil
import struct
import subprocess
import sys
import zlib

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.models import APP_VERSION  # noqa: E402

BUILD_DIR = PROJECT_ROOT / "build_exe_tmp"
DIST_DIR = PROJECT_ROOT / "dist" / f"卡卡过滤_v{APP_VERSION}"
ICON_PATH = BUILD_DIR / "kaka_icon.ico"


def _make_png_rgba(width: int, height: int, pixels: bytes) -> bytes:
    """Encode an RGBA pixel buffer into a minimal valid PNG image (pure stdlib)."""
    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


def _generate_kaka_icon(target: pathlib.Path) -> pathlib.Path:
    """Generate a crisp 64x64 dark-crimson & gold KaKa emblem .ico file (pure stdlib)."""
    w = h = 64
    buf = bytearray(w * h * 4)

    def set_px(x: int, y: int, r: int, g: int, b: int, a: int = 255) -> None:
        if 0 <= x < w and 0 <= y < h:
            idx = (y * w + x) * 4
            buf[idx : idx + 4] = bytes((r, g, b, a))

    # Rounded square badge: obsidian dark + gold border + bold gold 'K'
    rad = 12
    for y in range(h):
        for x in range(w):
            dx = max(rad - x, 0, x - (w - 1 - rad))
            dy = max(rad - y, 0, y - (h - 1 - rad))
            dist2 = dx * dx + dy * dy
            if dist2 > rad * rad:
                continue
            if dist2 >= (rad - 3) * (rad - 3) or x < 3 or x >= w - 3 or y < 3 or y >= h - 3:
                # Warm gold border
                set_px(x, y, 232, 186, 68, 255)
            else:
                # Deep obsidian-crimson subtle vertical gradient
                t = y / (h - 1)
                r = int(34 + 26 * (1 - t))
                g = int(16 + 10 * (1 - t))
                b = int(20 + 10 * (1 - t))
                set_px(x, y, r, g, b, 255)

    # Draw bold geometric gold 'K'
    gold = (255, 224, 112, 255)
    for y in range(15, 50):
        for x in range(17, 25):
            set_px(x, y, *gold)
    # Upper diagonal arm
    for step in range(20):
        cx = 25 + step
        cy = 32 - step
        for ox in range(-3, 4):
            for oy in range(-3, 4):
                if 15 <= cy + oy <= 34 and 24 <= cx + ox <= 48:
                    set_px(cx + ox, cy + oy, *gold)
    # Lower diagonal leg
    for step in range(21):
        cx = 25 + step
        cy = 31 + step
        for ox in range(-3, 4):
            for oy in range(-3, 4):
                if 30 <= cy + oy <= 49 and 24 <= cx + ox <= 49:
                    set_px(cx + ox, cy + oy, *gold)

    png_bytes = _make_png_rgba(w, h, bytes(buf))
    # Wrap single 64x64 PNG inside standard Windows ICO container
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(png_bytes), 6 + 16)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(header + entry + png_bytes)
    return target


def _run_pyinstaller(args: list[str]) -> None:
    cmd = [sys.executable, "-m", "PyInstaller", *args]
    print("[Build]", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(PROJECT_ROOT))
    if res.returncode != 0:
        raise SystemExit(f"PyInstaller failed with exit code {res.returncode}")


def main() -> int:
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("[错误] 当前 Python 未安装 PyInstaller，请先运行: python -m pip install pyinstaller")
        return 1

    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR, ignore_errors=True)
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    icon_file = _generate_kaka_icon(ICON_PATH)

    sep = ";" if sys.platform.startswith("win") else ":"
    tpl_arg = f"{PROJECT_ROOT / 'data' / 'default_template.json'}{sep}data"
    base_items_arg = f"{PROJECT_ROOT / 'data' / 'poe2_base_items.json'}{sep}data"
    sfx_arg = f"{PROJECT_ROOT / '卡卡音效'}{sep}卡卡音效"
    web_arg = f"{PROJECT_ROOT / 'web'}{sep}web"
    lic_arg = f"{PROJECT_ROOT / 'LICENSE'}{sep}."

    common = [
        "--noconfirm",
        "--clean",
        "--onefile",
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR / "work"),
        "--specpath",
        str(BUILD_DIR / "spec"),
        "--paths",
        str(PROJECT_ROOT),
        "--icon",
        str(icon_file),
        "--exclude-module",
        "tkinter",
        "--exclude-module",
        "unittest",
        "--exclude-module",
        "pydoc",
        "--exclude-module",
        "test",
    ]

    # 1. 卡卡过滤.exe (windowless web studio launcher + background server + bundled web/sounds/template/LICENSE/base_items)
    print("\n=== [1/2] 正在打包 卡卡过滤.exe ===")
    _run_pyinstaller(
        [
            *common,
            "--noconsole",
            "--name",
            "卡卡过滤",
            "--add-data",
            tpl_arg,
            "--add-data",
            base_items_arg,
            "--add-data",
            sfx_arg,
            "--add-data",
            web_arg,
            "--add-data",
            lic_arg,
            str(PROJECT_ROOT / "server" / "app.py"),
        ]
    )

    # 2. 一键更新卡卡过滤.exe (console one-click updater + bundled sounds/template)
    print("\n=== [2/2] 正在打包 一键更新卡卡过滤.exe ===")
    _run_pyinstaller(
        [
            *common,
            "--console",
            "--name",
            "一键更新卡卡过滤",
            "--add-data",
            tpl_arg,
            "--add-data",
            sfx_arg,
            str(PROJECT_ROOT / "server" / "updater_entry.py"),
        ]
    )

    # Copy companion user guide & LICENSE into the versioned release folder
    for doc_name in ("使用教程.txt", "LICENSE"):
        src_doc = PROJECT_ROOT / doc_name
        if src_doc.is_file():
            shutil.copy2(src_doc, DIST_DIR / doc_name)

    # Clean up temporary build workspace
    shutil.rmtree(BUILD_DIR, ignore_errors=True)

    print("\n" + "=" * 60)
    print(f"  独立单文件 EXE 打包完成！（v{APP_VERSION}）")
    print(f"  输出目录: {DIST_DIR}")
    for exe_name in ("卡卡过滤.exe", "一键更新卡卡过滤.exe"):
        p = DIST_DIR / exe_name
        mb = p.stat().st_size / (1024 * 1024) if p.exists() else 0.0
        print(f"  -> {p}  ({mb:.2f} MB)")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
