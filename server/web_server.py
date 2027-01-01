"""Zero-dependency local HTTP server & REST API for KaKa Filter Studio."""

from __future__ import annotations

import json
import mimetypes
import os
import pathlib
import threading
import time
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from core.service import KaKaFilterService, RateLimitExceededError


class IdleMonitor:
    """Tracks user activity timestamp and triggers graceful shutdown after idle timeout."""

    def __init__(self, timeout_seconds: float = 1800.0) -> None:
        self.timeout_seconds = max(0.0, float(timeout_seconds))
        self._lock = threading.Lock()
        self._last_activity = time.monotonic()
        self.timed_out = False

    def touch(self) -> None:
        with self._lock:
            self._last_activity = time.monotonic()

    def idle_seconds(self) -> float:
        with self._lock:
            return max(0.0, time.monotonic() - self._last_activity)

    def remaining_seconds(self) -> float:
        if self.timeout_seconds <= 0:
            return -1.0
        return max(0.0, self.timeout_seconds - self.idle_seconds())


class ClientTracker:
    """Tracks open browser tabs via heartbeat/leave so closing all tabs stops the local server.

    - A short `leave_grace_seconds` (default 6s) ensures F5 / page reloads never kill the server.
    - `stale_timeout_seconds` (default 20s) catches abrupt browser crashes where sendBeacon did not fire.
    - Until at least one browser tab registers a client_id, auto-close stays dormant.
    """

    def __init__(
        self,
        leave_grace_seconds: float = 6.0,
        stale_timeout_seconds: float = 20.0,
    ) -> None:
        self.leave_grace_seconds = max(0.1, float(leave_grace_seconds))
        self.stale_timeout_seconds = max(1.0, float(stale_timeout_seconds))
        self._lock = threading.Lock()
        self._clients: dict[str, float] = {}
        self._seen_any = False
        self._empty_since: float | None = None
        self.closed_all = False

    def heartbeat(self, client_id: str) -> int:
        cid = str(client_id or "").strip()
        if not cid:
            return len(self._clients)
        now = time.monotonic()
        with self._lock:
            self._seen_any = True
            self._clients[cid] = now
            self._empty_since = None
            return len(self._clients)

    def leave(self, client_id: str) -> int:
        cid = str(client_id or "").strip()
        now = time.monotonic()
        with self._lock:
            if cid:
                self._clients.pop(cid, None)
            if self._seen_any and not self._clients and self._empty_since is None:
                self._empty_since = now
            return len(self._clients)

    def should_shutdown_reason(self) -> str | None:
        now = time.monotonic()
        with self._lock:
            if not self._seen_any:
                return None
            expired = [
                cid
                for cid, ts in self._clients.items()
                if (now - ts) > self.stale_timeout_seconds
            ]
            for cid in expired:
                self._clients.pop(cid, None)
            if self._clients:
                self._empty_since = None
                return None
            if self._empty_since is None:
                self.closed_all = True
                return "所有网页标签已断开连接，网页服务已自动关闭。"
            if (now - self._empty_since) >= self.leave_grace_seconds:
                self.closed_all = True
                return "所有网页标签已关闭，网页服务已自动关闭。"
            return None


def create_server(
    project_root: pathlib.Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    idle_timeout_seconds: float = 1800.0,
    bundle_root: pathlib.Path | None = None,
    auto_shutdown_on_close: bool = True,
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer bound to KaKaFilterService with idle & tab-close auto-shutdown."""
    service = KaKaFilterService(project_root, bundle_root=bundle_root)
    ext_web = (project_root / "web").resolve()
    bundled_web = (service.storage.bundle_root / "web").resolve()
    web_dir = ext_web if (ext_web / "index.html").is_file() else bundled_web
    sound_dir = service.storage.sound_dir.resolve()
    idle_monitor = IdleMonitor(timeout_seconds=idle_timeout_seconds)
    client_tracker = ClientTracker()
    stop_event = threading.Event()
    server_ref: dict[str, ThreadingHTTPServer | None] = {"server": None}

    def _trigger_shutdown(reason: str) -> None:
        srv = server_ref.get("server")
        if srv is not None:
            print(f"[卡卡过滤] {reason}")
            threading.Thread(target=srv.shutdown, daemon=True).start()

    class KaKaRequestHandler(BaseHTTPRequestHandler):
        server_version = "KaKaFilterStudio/1.0"

        def log_message(self, format: str, *args: Any) -> None:
            msg = format % args
            if "/api/client-heartbeat" in msg:
                return
            print(f"[KaKaWeb] {self.address_string()} - {msg}")

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0:
                return {}
            if length > 20 * 1024 * 1024:
                raise ValueError("请求体过大 (最大 20MB)。")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON 请求体必须是对象。")
            return data

        def _serve_file(self, base_dir: pathlib.Path, rel_path: str) -> None:
            cleaned = urllib.parse.unquote(rel_path).lstrip("/")
            if not cleaned:
                cleaned = "index.html"
            target = (base_dir / cleaned).resolve()
            if base_dir not in target.parents and target != base_dir:
                self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                return
            if not target.exists() or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
                return

            audio_mimes = {
                ".mp3": "audio/mpeg",
                ".wav": "audio/wav",
                ".ogg": "audio/ogg",
                ".flac": "audio/flac",
                ".m4a": "audio/mp4",
                ".aac": "audio/aac",
                ".wma": "audio/x-ms-wma",
            }
            ctype = audio_mimes.get(target.suffix.lower()) or mimetypes.guess_type(str(target))[0]
            if not ctype:
                ctype = "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                ctype = f"{ctype}; charset=utf-8"

            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            query = urllib.parse.parse_qs(parsed.query)

            # /api/health checks liveness without resetting the idle auto-shutdown timer
            if path == "/api/health":
                srv = server_ref.get("server")
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "app": "kaka_filter",
                        "pid": os.getpid(),
                        "port": srv.server_address[1] if srv else port,
                        "idle_timeout_seconds": idle_monitor.timeout_seconds,
                        "idle_remaining_seconds": round(idle_monitor.remaining_seconds(), 1),
                    },
                )
                return

            idle_monitor.touch()

            try:
                if path == "/api/state":
                    self._send_json(HTTPStatus.OK, service.get_bootstrap_state())
                    return
                if path == "/api/rate-limit":
                    self._send_json(HTTPStatus.OK, service.storage.rate_limiter.status())
                    return
                if path == "/api/license":
                    self._send_json(HTTPStatus.OK, {"ok": True, "text": service.storage.load_license_text()})
                    return
                if path == "/api/base-items":
                    self._send_json(HTTPStatus.OK, service.storage.load_base_items_catalog())
                    return
                if path == "/api/app-update/status":
                    self._send_json(HTTPStatus.OK, service.get_app_update_status())
                    return
                if path == "/api/preview":
                    stage_id = (query.get("stage") or ["campaign"])[0]
                    self._send_json(HTTPStatus.OK, service.preview_stage(stage_id))
                    return
                if path.startswith("/sounds/"):
                    self._serve_file(sound_dir, path[len("/sounds/") :])
                    return
                if path == "/" or path.startswith("/"):
                    self._serve_file(web_dir, path)
                    return
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path == "/api/shutdown":
                self._send_json(HTTPStatus.OK, {"ok": True, "message": "正在停止卡卡过滤网页服务..."})
                stop_event.set()
                _trigger_shutdown("收到停止指令，正在关闭网页服务...")
                return

            # Tab lifecycle endpoints do NOT reset the 30-min user idle timer
            if path == "/api/client-heartbeat":
                try:
                    body = self._read_json_body()
                except Exception:
                    body = {}
                active = client_tracker.heartbeat(str(body.get("client_id") or ""))
                self._send_json(HTTPStatus.OK, {"ok": True, "active_clients": active})
                return

            if path == "/api/client-leave":
                try:
                    body = self._read_json_body()
                except Exception:
                    body = {}
                active = client_tracker.leave(str(body.get("client_id") or ""))
                self._send_json(HTTPStatus.OK, {"ok": True, "active_clients": active})
                return

            idle_monitor.touch()

            if path == "/api/ping":
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "idle_remaining_seconds": round(idle_monitor.remaining_seconds(), 1)},
                )
                return

            try:
                if path == "/api/config":
                    body = self._read_json_body()
                    saved = service.save_config(body)
                    self._send_json(HTTPStatus.OK, {"ok": True, "config": saved})
                    return

                if path == "/api/reset":
                    fresh = service.reset_to_defaults()
                    self._send_json(HTTPStatus.OK, {"ok": True, "config": fresh})
                    return

                if path == "/api/reset-tiers":
                    tiers = service.reset_tiers_only()
                    self._send_json(HTTPStatus.OK, {"ok": True, "price_tiers": tiers})
                    return

                if path == "/api/reset-rule":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    rule_id = str(body.get("rule_id") or "")
                    result = service.reset_rule_by_id(rule_id)
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/stages/create":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    result = service.create_stage(
                        name=str(body.get("name") or ""),
                        template_stage_id=str(body.get("template_stage_id") or ""),
                        short_label=str(body.get("short_label") or ""),
                        min_price=body.get("min_price"),
                        min_price_unit=body.get("min_price_unit"),
                        hide_below_min=body.get("hide_below_min"),
                        name_en=str(body.get("name_en") or ""),
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/stages/delete":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    stage_id = str(body.get("stage_id") or "")
                    result = service.delete_stage(stage_id)
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/stages/batch-delete":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    stage_ids = body.get("stage_ids") or []
                    result = service.delete_stages_batch(list(stage_ids))
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/import-filter":
                    body = self._read_json_body()
                    content = str(body.get("content") or "")
                    result = service.import_filter_content(content)
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/sync-base-items":
                    result = service.sync_base_items()
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/refresh-prices":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    result = service.refresh_prices_only()
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/update-prices":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    replace_sounds = body.get("replace_sounds")
                    if replace_sounds is not None:
                        replace_sounds = bool(replace_sounds)
                    result = service.update_prices_and_generate(replace_sounds=replace_sounds)
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/generate":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    replace_sounds = body.get("replace_sounds")
                    if replace_sounds is not None:
                        replace_sounds = bool(replace_sounds)
                    result = service.regenerate_filters_only(replace_sounds=replace_sounds)
                    self._send_json(HTTPStatus.OK, {"ok": True, **result})
                    return

                if path == "/api/app-update/check":
                    result = service.check_app_update()
                    self._send_json(HTTPStatus.OK, result)
                    return

                if path == "/api/app-update/download":
                    body = self._read_json_body()
                    if isinstance(body.get("config"), dict):
                        service.save_config(body["config"])
                    result = service.start_app_update_download(
                        download_url=body.get("download_url"),
                        filename=body.get("filename"),
                        download_dir=body.get("download_dir"),
                        expected_size=body.get("expected_size"),
                    )
                    self._send_json(HTTPStatus.OK, result)
                    return

                if path == "/api/app-update/open-dir":
                    body = self._read_json_body()
                    result = service.open_update_download_dir(
                        download_dir=body.get("download_dir"),
                        select_downloaded=bool(body.get("select_downloaded")),
                    )
                    self._send_json(HTTPStatus.OK, result)
                    return

                if path == "/api/app-update/pick-dir":
                    body = self._read_json_body()
                    result = service.pick_update_download_dir(
                        current_dir=body.get("download_dir"),
                    )
                    self._send_json(HTTPStatus.OK, result)
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown API endpoint: {path}"})
            except RateLimitExceededError as exc:
                self._send_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {
                        "ok": False,
                        "error": str(exc),
                        "code": "RATE_LIMITED",
                        "remaining_seconds": exc.remaining_seconds,
                        "rate_limit": exc.status,
                    },
                )
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
            except RuntimeError as exc:
                self._send_json(HTTPStatus.BAD_GATEWAY, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": str(exc)})

    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer((host, port), KaKaRequestHandler)
    server_ref["server"] = server
    server.idle_monitor = idle_monitor  # type: ignore[attr-defined]
    server.client_tracker = client_tracker  # type: ignore[attr-defined]
    server.stop_watchdog_event = stop_event  # type: ignore[attr-defined]

    if idle_timeout_seconds > 0 or auto_shutdown_on_close:
        check_interval = (
            min(0.5, max(0.05, idle_timeout_seconds / 10.0))
            if idle_timeout_seconds > 0
            else 0.5
        )

        def _watchdog() -> None:
            while not stop_event.wait(check_interval):
                if auto_shutdown_on_close:
                    close_reason = client_tracker.should_shutdown_reason()
                    if close_reason:
                        stop_event.set()
                        _trigger_shutdown(close_reason)
                        break
                if idle_timeout_seconds > 0 and idle_monitor.idle_seconds() >= idle_monitor.timeout_seconds:
                    idle_monitor.timed_out = True
                    stop_event.set()
                    mins = max(1, round(idle_monitor.timeout_seconds / 60.0))
                    _trigger_shutdown(f"已连续无操作超过 {mins} 分钟，网页服务已自动关闭。")
                    break

        threading.Thread(target=_watchdog, daemon=True, name="KaKaIdleWatchdog").start()

    return server
