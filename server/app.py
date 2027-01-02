"""Main entry point for KaKa Filter Studio (Web Server, Stop Control & One-Click CLI Updater)."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

_HAS_CONSOLE = sys.stdout is not None
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

if not getattr(sys, "frozen", False):
    _src_root = pathlib.Path(__file__).resolve().parent.parent
    if str(_src_root) not in sys.path:
        sys.path.insert(0, str(_src_root))

from core.runtime_paths import get_app_root, get_bundle_root, is_frozen
from core.service import KaKaFilterService, RateLimitExceededError
from server.web_server import create_server

PROJECT_ROOT = get_app_root(pathlib.Path(__file__).resolve().parent.parent)
BUNDLE_ROOT = get_bundle_root(PROJECT_ROOT)

PID_FILE = PROJECT_ROOT / "data" / "server.pid"
LOG_FILE = PROJECT_ROOT / "data" / "server.log"
DEFAULT_IDLE_TIMEOUT_SECONDS = 30 * 60  # 30 minutes


def _show_error_dialog(title: str, message: str) -> None:
    """Display a native Windows error dialog when running as a windowless frozen EXE."""
    if sys.platform.startswith("win") and is_frozen() and not _HAS_CONSOLE:
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(None, str(message), str(title), 0x10)
        except Exception:
            pass


def _local_opener() -> urllib.request.OpenerDirector:
    """Bypass system HTTP proxies when communicating with 127.0.0.1."""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _clean_subprocess_env() -> dict[str, str]:
    """Build a child-process environment stripped of PyInstaller _MEIPASS paths and markers."""
    env = os.environ.copy()
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        mei_norm = os.path.normcase(os.path.normpath(str(meipass)))
        for path_key in ("PATH", "Path"):
            if path_key in env:
                parts = [
                    p
                    for p in env[path_key].split(os.pathsep)
                    if p and os.path.normcase(os.path.normpath(p)) != mei_norm
                ]
                env[path_key] = os.pathsep.join(parts)
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        for pyi_key in (
            "_MEIPASS2",
            "_PYI_APPLICATION_HOME_DIR",
            "_PYI_ARCHIVE_FILE",
            "_PYI_PARENT_PROCESS_LEVEL",
        ):
            env.pop(pyi_key, None)
    return env


def _open_url_in_browser(url: str) -> None:
    """Reliably open the web UI URL in the default browser without inheriting PyInstaller _MEI handles."""
    if sys.platform.startswith("win"):
        try:
            subprocess.Popen(
                ["cmd", "/c", "start", "", url],
                cwd=str(PROJECT_ROOT),
                env=_clean_subprocess_env(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                close_fds=True,
                creationflags=(
                    getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                    | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
                ),
            )
            return
        except OSError:
            pass
        try:
            if hasattr(os, "startfile"):
                os.startfile(url)  # type: ignore[attr-defined]
                return
        except OSError:
            pass
    try:
        webbrowser.open(url, new=2)
    except Exception:
        pass


def _probe_running_server(host: str, port: int) -> dict | None:
    """Check whether KaKa Filter web server is already serving on host:port."""
    try:
        with _local_opener().open(f"http://{host}:{port}/api/health", timeout=0.6) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict) and data.get("app") == "kaka_filter":
                    return data
    except Exception:
        pass
    return None


def _read_pid_record() -> dict | None:
    if not PID_FILE.exists():
        return None
    try:
        data = json.loads(PID_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return None


def _write_pid_record(host: str, port: int, pid: int) -> None:
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "pid": pid,
        "host": host,
        "port": port,
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
    }
    PID_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _clear_pid_record(expected_pid: int | None = None) -> None:
    if not PID_FILE.exists():
        return
    if expected_pid is not None:
        rec = _read_pid_record()
        if rec and int(rec.get("pid") or -1) != expected_pid:
            return
    try:
        PID_FILE.unlink()
    except OSError:
        pass


def run_serve(host: str, port: int, open_browser: bool, idle_timeout: float | None) -> int:
    # 1. If a PID file exists, quickly check if that instance is already serving
    existing_rec = _read_pid_record()
    if existing_rec and existing_rec.get("port"):
        eh = str(existing_rec.get("host") or host)
        ep = int(existing_rec["port"])
        health = _probe_running_server(eh, ep)
        if health is not None:
            url = f"http://{eh}:{ep}"
            print("=" * 60)
            print(f"  卡卡过滤 (KaKa Filter Studio) 网页服务已在运行中")
            print(f"  网页地址: {url} (PID: {health.get('pid')})")
            print(f"  如需关闭，请运行“停止网页服务.bat”")
            print("=" * 60)
            if open_browser:
                _open_url_in_browser(url)
            return 0
        _clear_pid_record()

    # 2. Try binding requested port directly (0ms startup); if busy, check if it's KaKa or fallback
    server = None
    actual_port = port
    last_err: Exception | None = None
    for candidate_port in range(port, port + 15):
        try:
            server = create_server(
                PROJECT_ROOT,
                host=host,
                port=candidate_port,
                idle_timeout_seconds=idle_timeout,
                bundle_root=BUNDLE_ROOT,
            )
            actual_port = candidate_port
            break
        except OSError as exc:
            last_err = exc
            if candidate_port == port:
                health = _probe_running_server(host, port)
                if health is not None:
                    url = f"http://{host}:{port}"
                    print("=" * 60)
                    print(f"  卡卡过滤 (KaKa Filter Studio) 网页服务已在运行中")
                    print(f"  网页地址: {url} (PID: {health.get('pid')})")
                    print("=" * 60)
                    if open_browser:
                        _open_url_in_browser(url)
                    return 0

    if server is None:
        print(f"[启动失败] 无法监听端口 {port}~{port + 14}: {last_err}")
        return 1

    url = f"http://{host}:{actual_port}"
    _write_pid_record(host, actual_port, os.getpid())

    eff_timeout = float(getattr(server, "idle_monitor", None).timeout_seconds) if hasattr(server, "idle_monitor") else float(idle_timeout or 0)
    mins = int(round(eff_timeout / 60.0)) if eff_timeout > 0 else 0
    idle_hint = f"无操作 {mins} 分钟后将自动关闭服务" if mins > 0 else "已禁用自动超时关闭"
    print("=" * 60)
    print(f"  卡卡过滤 (KaKa Filter Studio) 已启动")
    print(f"  网页配置地址: {url}")
    print(f"  自动保护策略: {idle_hint}")
    print(f"  手动停止方式: 运行“停止网页服务.bat”或按 Ctrl+C")
    print("=" * 60)

    if open_browser:
        threading.Timer(0.5, lambda: _open_url_in_browser(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[卡卡过滤] 收到 Ctrl+C，服务已停止。")
    finally:
        if hasattr(server, "stop_watchdog_event"):
            server.stop_watchdog_event.set()  # type: ignore[attr-defined]
        server.server_close()
        _clear_pid_record(expected_pid=os.getpid())
        print("[卡卡过滤] 网页服务已完全退出。")
    return 0


def run_launch(host: str, port: int, open_browser: bool, idle_timeout: float | None) -> int:
    """Start the web server detached in the background, verify health, open browser, and exit 0."""
    # 1. Reuse existing running server if present
    existing_rec = _read_pid_record()
    check_targets: list[tuple[str, int]] = []
    if existing_rec and existing_rec.get("port"):
        check_targets.append((str(existing_rec.get("host") or host), int(existing_rec["port"])))
    if (host, port) not in check_targets:
        check_targets.append((host, port))

    for h, p in check_targets:
        if _probe_running_server(h, p) is not None:
            if open_browser:
                _open_url_in_browser(f"http://{h}:{p}")
            return 0

    _clear_pid_record()
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    log_handle = open(LOG_FILE, "w", encoding="utf-8", errors="replace")

    idle_args = ["--idle-timeout", str(idle_timeout)] if idle_timeout is not None else []
    if is_frozen():
        cmd = [
            sys.executable,
            "serve",
            "--host",
            host,
            "--port",
            str(port),
            *idle_args,
            "--no-browser",
        ]
    else:
        cmd = [
            sys.executable,
            str(pathlib.Path(__file__).resolve()),
            "serve",
            "--host",
            host,
            "--port",
            str(port),
            *idle_args,
            "--no-browser",
        ]

    child_env = _clean_subprocess_env()

    popen_kwargs: dict = {
        "cwd": str(PROJECT_ROOT),
        "env": child_env,
        "stdin": subprocess.DEVNULL,
        "stdout": log_handle,
        "stderr": subprocess.STDOUT,
        "close_fds": True,
    }
    if sys.platform.startswith("win"):
        popen_kwargs["creationflags"] = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        )
    else:
        popen_kwargs["start_new_session"] = True

    try:
        proc = subprocess.Popen(cmd, **popen_kwargs)
    except Exception as exc:
        log_handle.close()
        err_msg = f"无法创建后台服务进程: {exc}"
        print(f"[启动失败] {err_msg}")
        _show_error_dialog("卡卡过滤 - 启动失败", err_msg)
        return 1
    finally:
        log_handle.close()

    # Wait for server.pid & /api/health to become ready (extra time for --onefile unpack)
    wait_seconds = 18.0 if is_frozen() else 6.0
    deadline = time.monotonic() + wait_seconds
    ready_url: str | None = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            break
        rec = _read_pid_record()
        probe_h = str((rec or {}).get("host") or host)
        probe_p = int((rec or {}).get("port") or port)
        if _probe_running_server(probe_h, probe_p) is not None:
            ready_url = f"http://{probe_h}:{probe_p}"
            break
        time.sleep(0.15)

    if ready_url is None:
        log_tail = ""
        if LOG_FILE.exists():
            log_tail = LOG_FILE.read_text(encoding="utf-8", errors="replace").strip()
        print("[启动失败] 网页服务未能正常启动，详细日志如下：")
        if log_tail:
            print(log_tail)
        _show_error_dialog(
            "卡卡过滤 - 启动失败",
            f"网页服务未能正常启动，请检查日志：\n\n{log_tail[-1200:] if log_tail else str(LOG_FILE)}",
        )
        if proc.poll() is None:
            proc.terminate()
        return 1

    if open_browser:
        _open_url_in_browser(ready_url)
    print(f"[卡卡过滤] 网页服务已启动: {ready_url}")
    return 0


def run_stop(host: str, port: int) -> int:
    print("=" * 60)
    print("  卡卡过滤 (KaKa Filter Studio) - 停止网页服务")
    print("=" * 60)

    rec = _read_pid_record()
    targets: list[tuple[str, int, int | None]] = []
    if rec and rec.get("port"):
        targets.append((str(rec.get("host") or host), int(rec["port"]), int(rec.get("pid") or 0) or None))
    if not any(t[1] == port for t in targets):
        targets.append((host, port, None))

    stopped_any = False
    for h, p, pid in targets:
        health = _probe_running_server(h, p)
        if health is None:
            continue
        running_pid = int(health.get("pid") or pid or 0)
        try:
            req = urllib.request.Request(
                f"http://{h}:{p}/api/shutdown",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _local_opener().open(req, timeout=3) as resp:
                resp.read()
            print(f"[已发送停止信号] http://{h}:{p} (PID: {running_pid})")
        except Exception as exc:
            print(f"[提示] 优雅关闭请求失败 ({exc})，尝试结束进程...")

        # Wait up to 3 seconds for clean exit
        for _ in range(15):
            if _probe_running_server(h, p) is None:
                stopped_any = True
                break
            time.sleep(0.2)

        if not stopped_any and running_pid > 0 and sys.platform.startswith("win"):
            subprocess.run(
                ["taskkill", "/PID", str(running_pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            stopped_any = True

    _clear_pid_record()
    if stopped_any:
        print("[完成] 卡卡过滤网页服务已成功停止。")
    else:
        print("[提示] 当前没有正在运行的卡卡过滤网页服务。")
    return 0


def run_update(output_dir: str | None = None) -> int:
    service = KaKaFilterService(PROJECT_ROOT, bundle_root=BUNDLE_ROOT)
    if output_dir:
        service.save_config({"output_dir": output_dir})
    print("=" * 60)
    print("  卡卡过滤 (KaKa Filter) 一键行情更新与过滤生成")
    print("=" * 60)
    try:
        result = service.update_prices_and_generate()
    except RateLimitExceededError as exc:
        wait_s = int(exc.remaining_seconds) + 1
        print(f"[频控提示] 每 5 秒仅允许更新物价一次，请在 {wait_s} 秒后重试。")
        print(f"上次更新时间: {exc.status.get('last_fetch_iso') or '未知'}")
        return 2
    except Exception as exc:
        print(f"[更新失败] {exc}")
        return 1

    prices = result["prices"]
    gen = result["generation"]
    rate = prices.get("divine_to_exalted")
    chaos_rate = prices.get("chaos_to_exalted")
    sh = prices.get("source_health") or {}
    wt_h = sh.get("cn_whole_tablets") or {}
    af_h = sh.get("cn_tablet_affixes") or {}
    intl_h = sh.get("intl_fallback") or {}
    print(f"[行情成功] 抓取时间: {prices.get('fetched_at_iso')}")
    print(f"[国服主源] 共 {prices.get('item_count', 0)} 项物品 | 汇率: 1神圣(D) = {rate}崇高(E) | 1混沌(C) = {chaos_rate}崇高(E)")
    print(
        f"[专用碑牌] 整件/暗金: {wt_h.get('status','-')} "
        f"(整件:{wt_h.get('whole_count',0)}, 暗金:{wt_h.get('unique_count',0)}) | "
        f"词缀(server=cn): {af_h.get('status','-')} ({af_h.get('count',0)}条)"
    )
    print(
        f"[国际补缺] 状态: {intl_h.get('status','-')} "
        f"(赛季:{intl_h.get('league','-')}, 新增补缺:{intl_h.get('added_new',0)}, "
        f"补齐空价:{intl_h.get('filled_missing_price',0)}, 保留国服未覆盖:{intl_h.get('skipped_existing_cn',0)})"
    )
    print(f"[输出目录] {gen['output_dir']}")
    sfx = gen["sound_sync"]
    sfx_mode = "覆盖替换" if sfx.get("replace_existing") else "仅补全缺失"
    print(
        f"[同级音效] {sfx['target_dir']} (模式:{sfx_mode}, 共 {sfx['total']} 个, "
        f"新增补全:{sfx.get('added', 0)}, 覆盖替换:{sfx.get('replaced', 0)}, 保留已有:{sfx.get('kept', 0)})"
    )
    print("-" * 60)
    for f in gen["files"]:
        st = f["stats"]
        print(
            f"  [已生成] {f['filename']} "
            f"(动态显示:{st['dynamic_shown']}, 动态隐藏:{st['dynamic_hidden']}, "
            f"碑牌规则:{st.get('tablet_rules',0)}, 固定单品:{st['pinned_items']}, 基础规则:{st['base_rules']})"
        )
    print("=" * 60)
    print(f"全部过滤文件已更新完成 ({time.strftime('%H:%M:%S')})！")
    return 0


def run_generate_only(output_dir: str | None = None) -> int:
    service = KaKaFilterService(PROJECT_ROOT, bundle_root=BUNDLE_ROOT)
    if output_dir:
        service.save_config({"output_dir": output_dir})
    result = service.regenerate_filters_only()
    gen = result["generation"]
    print(f"[卡卡过滤] 已使用本地缓存重新生成 {len(gen['files'])} 个过滤文件 -> {gen['output_dir']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="卡卡过滤 (KaKa Filter Studio) - POE2 国服动态物价过滤器")
    sub = parser.add_subparsers(dest="command")

    p_serve = sub.add_parser("serve", help="启动网页配置服务并自动打开浏览器")
    p_serve.add_argument("--host", default="127.0.0.1", help="监听地址 (默认 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8765, help="监听端口 (默认 8765)")
    p_serve.add_argument("--no-browser", action="store_true", help="启动时不自动打开浏览器")
    p_serve.add_argument(
        "--idle-timeout",
        type=float,
        default=None,
        help="无操作自动关闭秒数 (默认读取设置中的 30 分钟，0 表示不自动关闭)",
    )

    p_launch = sub.add_parser("launch", help="后台启动网页服务并自动打开浏览器，成功后立即返回")
    p_launch.add_argument("--host", default="127.0.0.1", help="监听地址 (默认 127.0.0.1)")
    p_launch.add_argument("--port", type=int, default=8765, help="监听端口 (默认 8765)")
    p_launch.add_argument("--no-browser", action="store_true", help="启动时不自动打开浏览器")
    p_launch.add_argument(
        "--idle-timeout",
        type=float,
        default=None,
        help="无操作自动关闭秒数 (默认读取设置中的 30 分钟，0 表示不自动关闭)",
    )

    p_stop = sub.add_parser("stop", help="停止正在运行的网页配置服务")
    p_stop.add_argument("--host", default="127.0.0.1", help="监听地址 (默认 127.0.0.1)")
    p_stop.add_argument("--port", type=int, default=8765, help="监听端口 (默认 8765)")

    p_update = sub.add_parser("update", help="拉取最新物价(每5秒限1次)并自动更新生成全部过滤文件")
    p_update.add_argument("--output-dir", default=None, help="手动指定过滤文件输出目录并保存配置")

    p_gen = sub.add_parser("generate", help="仅根据当前配置与缓存物价重新生成过滤文件")
    p_gen.add_argument("--output-dir", default=None, help="手动指定过滤文件输出目录并保存配置")

    args = parser.parse_args()
    # Frozen 卡卡过滤.exe is already --noconsole: run `serve` directly in-process
    # instead of spawning a second --onefile EXE (avoids double unpack & _MEI temp cleanup races).
    cmd = args.command or "serve"
    host = getattr(args, "host", "127.0.0.1")
    port = getattr(args, "port", 8765)
    if cmd == "serve":
        log_fp = None
        if is_frozen() and not _HAS_CONSOLE:
            try:
                LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
                log_fp = open(LOG_FILE, "w", encoding="utf-8", errors="replace", buffering=1)
                sys.stdout = log_fp
                sys.stderr = log_fp
            except OSError:
                log_fp = None
        try:
            raw_idle = getattr(args, "idle_timeout", None)
            return run_serve(
                host,
                port,
                not getattr(args, "no_browser", False),
                float(raw_idle) if raw_idle is not None else None,
            )
        finally:
            if log_fp is not None:
                try:
                    sys.stdout = open(os.devnull, "w", encoding="utf-8")
                    sys.stderr = sys.stdout
                    log_fp.close()
                except Exception:
                    pass
    if cmd == "launch":
        raw_idle = getattr(args, "idle_timeout", None)
        return run_launch(
            host,
            port,
            not getattr(args, "no_browser", False),
            float(raw_idle) if raw_idle is not None else None,
        )
    if cmd == "stop":
        return run_stop(host, port)
    if cmd == "update":
        return run_update(getattr(args, "output_dir", None))
    if cmd == "generate":
        return run_generate_only(getattr(args, "output_dir", None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
