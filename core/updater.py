"""GitHub Release version checker and archive downloader for KaKa Filter (zero third-party deps)."""

from __future__ import annotations

import base64
import ctypes
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from typing import Any

from .models import (
    APP_VERSION,
    GITHUB_LATEST_API_URL,
    GITHUB_RELEASES_URL,
    GITHUB_REPO_NAME,
    GITHUB_REPO_OWNER,
)

_ALLOWED_DOWNLOAD_HOSTS = frozenset(
    {
        "github.com",
        "api.github.com",
        "codeload.github.com",
        "objects.githubusercontent.com",
        "release-assets.githubusercontent.com",
        "github-releases.githubusercontent.com",
    }
)
_ARCHIVE_EXTS = (".zip", ".7z", ".rar", ".tar.gz")
_VER_NUM_RE = re.compile(r"\d+")
_PICKER_LOCK = threading.Lock()


def parse_version_tuple(raw: str) -> tuple[int, ...]:
    """Parse a semver-like version string (e.g. 'v0.3.2', '0.10.1-beta') into an integer tuple."""
    cleaned = str(raw or "").strip().lstrip("vV")
    core = cleaned.split("-", 1)[0].split("+", 1)[0]
    nums = [int(x) for x in _VER_NUM_RE.findall(core)]
    return tuple(nums) if nums else (0,)


def is_newer_version(latest: str, current: str = APP_VERSION) -> bool:
    """Return True strictly when latest > current by numeric semver components."""
    a = parse_version_tuple(latest)
    b = parse_version_tuple(current)
    max_len = max(len(a), len(b))
    a_pad = a + (0,) * (max_len - len(a))
    b_pad = b + (0,) * (max_len - len(b))
    return a_pad > b_pad


def resolve_update_download_dir(raw_dir: str | None, project_root: pathlib.Path) -> pathlib.Path:
    """Resolve the target folder for downloaded release archives."""
    val = str(raw_dir or "").strip()
    if not val or val.lower() == "auto":
        home_dl = pathlib.Path.home() / "Downloads"
        if home_dl.exists() and home_dl.is_dir():
            return home_dl
        return (project_root / "downloads").resolve()
    p = pathlib.Path(val).expanduser()
    if not p.is_absolute():
        return (project_root / p).resolve()
    return p


def detect_download_dir_presets(project_root: pathlib.Path) -> list[dict[str, Any]]:
    """Return convenient download folder presets for the Settings UI."""
    home = pathlib.Path.home()
    downloads = home / "Downloads"
    desktop = home / "Desktop"
    local_dl = (project_root / "downloads").resolve()

    def _exists(path: pathlib.Path) -> bool:
        try:
            return path.exists()
        except OSError:
            return False

    return [
        {
            "label_zh": "系统下载目录 (默认)",
            "label_en": "System Downloads (Default)",
            "path": "auto",
            "resolved": str(downloads if _exists(downloads) else local_dl),
            "exists": _exists(downloads),
        },
        {
            "label_zh": "桌面 (Desktop)",
            "label_en": "Desktop",
            "path": str(desktop),
            "resolved": str(desktop),
            "exists": _exists(desktop),
        },
        {
            "label_zh": "程序同级 downloads",
            "label_en": "App Folder ./downloads",
            "path": "./downloads",
            "resolved": str(local_dl),
            "exists": _exists(local_dl),
        },
    ]


def pick_release_download_assets(payload: dict[str, Any]) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Extract downloadable assets from a GitHub Release JSON payload and select the best archive."""
    tag = str(payload.get("tag_name") or "").strip() or "latest"
    raw_assets = payload.get("assets") or []
    assets: list[dict[str, Any]] = []
    for a in raw_assets:
        if not isinstance(a, dict):
            continue
        name = str(a.get("name") or "").strip()
        dl_url = str(a.get("browser_download_url") or "").strip()
        if not name or not dl_url:
            continue
        raw_digest = str(a.get("digest") or a.get("sha256") or "").strip().lower()
        sha256_hex = ""
        m_sha = re.search(r"(?:sha256:)?([0-9a-f]{64})", raw_digest)
        if m_sha:
            sha256_hex = m_sha.group(1)
        assets.append(
            {
                "name": name,
                "size": int(a.get("size") or 0),
                "download_url": dl_url,
                "content_type": str(a.get("content_type") or ""),
                "sha256": sha256_hex,
            }
        )

    # Always offer source zipball as fallback if no uploaded release archive exists
    zipball = str(payload.get("zipball_url") or "").strip()
    if not assets and zipball:
        assets.append(
            {
                "name": f"{GITHUB_REPO_NAME}-{tag}.zip",
                "size": 0,
                "download_url": zipball,
                "content_type": "application/zip",
                "is_source_archive": True,
            }
        )

    if not assets:
        return None, []

    def _score(asset: dict[str, Any]) -> tuple[int, int]:
        low = asset["name"].lower()
        is_archive = any(low.endswith(ext) for ext in _ARCHIVE_EXTS)
        is_win = any(k in low for k in ("win", "kaka", "exe", "x64", "64"))
        if is_archive and is_win:
            return (0, -asset["size"])
        if is_archive:
            return (1, -asset["size"])
        if low.endswith(".exe"):
            return (2, -asset["size"])
        return (3, -asset["size"])

    recommended = sorted(assets, key=_score)[0]
    return recommended, assets


def _is_allowed_download_url(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("https", "http"):
        return False
    host = (parsed.hostname or "").lower()
    return host in _ALLOWED_DOWNLOAD_HOSTS or host.endswith(".githubusercontent.com")


def _sanitize_download_filename(name: str, fallback: str = "KaKaFilter-update.zip") -> str:
    base = str(name or "").replace("\\", "/").split("/")[-1].strip()
    cleaned = re.sub(r'[<>:"|?*\x00-\x1f]', "_", base).strip(". ")
    return cleaned or fallback


def _parse_human_size_bytes(text: str) -> int:
    m = re.search(r"(\d+(?:\.\d+)?)\s*(Bytes?|B|KB|MB|GB)\b", text, re.IGNORECASE)
    if not m:
        return 0
    val = float(m.group(1))
    unit = m.group(2).upper()
    if unit == "GB":
        return int(val * 1024 * 1024 * 1024)
    if unit == "MB":
        return int(val * 1024 * 1024)
    if unit == "KB":
        return int(val * 1024)
    return int(val)


def _fetch_expanded_assets_from_web(owner: str, repo: str, tag: str, timeout: int = 15) -> list[dict[str, Any]]:
    """Fetch uploaded Release asset download URLs and official SHA-256 digests from GitHub expanded_assets."""
    url = f"https://github.com/{owner}/{repo}/releases/expanded_assets/{urllib.parse.quote(tag)}"
    html = ""
    for attempt in range(4):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) KaKaFilter/{APP_VERSION}",
                "Accept": "text/html, */*",
                "Connection": "close",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                html = resp.read().decode("utf-8", errors="replace")
                if html:
                    break
        except Exception:
            if attempt < 3:
                time.sleep(0.5 * (attempt + 1))
    if not html:
        return []

    assets: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    # Parse each <li> block so we can associate href with displayed size and official sha256 digest
    li_blocks = re.findall(r"<li\b[^>]*>([\s\S]*?)</li>", html, re.IGNORECASE)
    blocks_to_scan = li_blocks if li_blocks else [html]
    for blk in blocks_to_scan:
        m = re.search(r'href="(/[^"]+/releases/download/[^"]+)"', blk)
        if not m:
            continue
        rel_href = m.group(1)
        full_url = f"https://github.com{rel_href}"
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)
        raw_name = urllib.parse.unquote(rel_href.rstrip("/").split("/")[-1])
        size_bytes = _parse_human_size_bytes(re.sub(r"<[^>]+>", " ", blk))
        m_sha = re.search(r"sha256:([0-9a-fA-F]{64})", blk)
        sha256_hex = m_sha.group(1).lower() if m_sha else ""
        assets.append(
            {
                "name": raw_name,
                "size": size_bytes,
                "browser_download_url": full_url,
                "content_type": "application/octet-stream",
                "digest": f"sha256:{sha256_hex}" if sha256_hex else "",
                "sha256": sha256_hex,
            }
        )
    return assets


def _fetch_latest_via_web_json(owner: str, repo: str, timeout: int = 12) -> tuple[dict[str, Any] | None, bool, str]:
    """Query github.com/<owner>/<repo>/releases/latest with Accept: application/json (zero API rate limit).

    Returns (payload_or_none, no_release_yet, error_msg).
    """
    latest_url = f"https://github.com/{owner}/{repo}/releases/latest"
    final_url = latest_url
    raw = ""
    last_err = ""
    for attempt in range(3):
        req = urllib.request.Request(
            latest_url,
            headers={
                "Accept": "application/json",
                "User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) KaKaFilter/{APP_VERSION}",
                "Connection": "close",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                final_url = resp.geturl() if hasattr(resp, "geturl") else latest_url
                raw = resp.read().decode("utf-8", errors="replace")
                last_err = ""
                break
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None, True, ""
            last_err = f"GitHub 返回 HTTP {exc.code}"
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
        except Exception as exc:
            last_err = f"无法连接 GitHub ({exc})"
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
    if last_err:
        return None, False, last_err

    data: dict[str, Any] = {}
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            data = parsed
    except Exception:
        data = {}

    tag = str(data.get("tag_name") or "").strip()
    if not tag:
        m = re.search(r"/releases/tag/([^/?#]+)", str(final_url or ""))
        if m:
            tag = urllib.parse.unquote(m.group(1))
    if not tag:
        # GitHub redirects /releases/latest to /releases when no public release exists yet
        if str(final_url or "").rstrip("/").endswith("/releases"):
            return None, True, ""
        return None, False, "未解析到最新 Release 版本号"

    assets = data.get("assets")
    if not isinstance(assets, list):
        assets = _fetch_expanded_assets_from_web(owner, repo, tag, timeout=timeout)

    html_url = str(data.get("html_url") or "").strip()
    if not html_url:
        html_url = f"https://github.com/{owner}/{repo}/releases/tag/{urllib.parse.quote(tag)}"
    zipball_url = str(data.get("zipball_url") or "").strip()
    if not zipball_url:
        zipball_url = f"https://github.com/{owner}/{repo}/archive/refs/tags/{urllib.parse.quote(tag)}.zip"

    payload = {
        "tag_name": tag,
        "name": str(data.get("name") or f"Release {tag}").strip(),
        "html_url": html_url,
        "published_at": str(data.get("published_at") or "").strip(),
        "body": str(data.get("body") or "").strip(),
        "assets": assets,
        "zipball_url": zipball_url,
    }
    return payload, False, ""


def _fetch_latest_via_github_api(owner: str, repo: str, current_version: str, timeout: int = 10) -> tuple[dict[str, Any] | None, bool, str]:
    """Fallback check using api.github.com (subject to 60 req/hr unauthenticated IP limit)."""
    api_url = (
        GITHUB_LATEST_API_URL
        if (owner == GITHUB_REPO_OWNER and repo == GITHUB_REPO_NAME)
        else f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    )
    req = urllib.request.Request(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"KaKaFilter/{current_version}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            data = json.loads(raw)
            if isinstance(data, dict) and data.get("tag_name"):
                return data, False, ""
            return None, False, "GitHub API 返回数据格式异常"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None, True, ""
        return None, False, f"GitHub API 返回 HTTP {exc.code}"
    except Exception as exc:
        return None, False, f"无法连接 GitHub ({exc})"


def check_latest_github_release(
    owner: str = GITHUB_REPO_OWNER,
    repo: str = GITHUB_REPO_NAME,
    current_version: str = APP_VERSION,
    timeout: int = 10,
) -> dict[str, Any]:
    """Query GitHub for the latest published release (rate-limit-free web JSON primary, API fallback)."""
    now_iso = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    # Primary: github.com/<owner>/<repo>/releases/latest (Accept: application/json) + expanded_assets
    # Completely avoids api.github.com's 60 req/hr shared-IP 403 rate limit!
    payload, no_release, err_msg = _fetch_latest_via_web_json(owner, repo, timeout=timeout)
    if no_release:
        return {
            "ok": True,
            "no_release_yet": True,
            "current_version": current_version,
            "latest_version": current_version,
            "tag_name": "",
            "release_name": "",
            "published_at": "",
            "html_url": GITHUB_RELEASES_URL,
            "body": "",
            "has_update": False,
            "recommended_asset": None,
            "assets": [],
            "checked_at_iso": now_iso,
            "error": "",
        }

    # Secondary fallback: api.github.com if web JSON failed transiently
    if payload is None:
        api_payload, api_no_release, api_err = _fetch_latest_via_github_api(owner, repo, current_version, timeout=timeout)
        if api_no_release:
            return {
                "ok": True,
                "no_release_yet": True,
                "current_version": current_version,
                "latest_version": current_version,
                "tag_name": "",
                "release_name": "",
                "published_at": "",
                "html_url": GITHUB_RELEASES_URL,
                "body": "",
                "has_update": False,
                "recommended_asset": None,
                "assets": [],
                "checked_at_iso": now_iso,
                "error": "",
            }
        payload = api_payload
        if payload is None:
            return {
                "ok": False,
                "current_version": current_version,
                "has_update": False,
                "html_url": GITHUB_RELEASES_URL,
                "checked_at_iso": now_iso,
                "error": err_msg or api_err or "无法连接 GitHub",
            }

    tag_name = str(payload.get("tag_name") or "").strip()
    latest_ver = tag_name.lstrip("vV")
    recommended, assets = pick_release_download_assets(payload)
    has_upd = is_newer_version(latest_ver, current_version)
    return {
        "ok": True,
        "no_release_yet": False,
        "current_version": current_version,
        "latest_version": latest_ver,
        "tag_name": tag_name,
        "release_name": str(payload.get("name") or tag_name).strip(),
        "published_at": str(payload.get("published_at") or "").strip(),
        "html_url": str(payload.get("html_url") or GITHUB_RELEASES_URL).strip(),
        "body": str(payload.get("body") or "").strip(),
        "has_update": has_upd,
        "recommended_asset": recommended,
        "assets": assets,
        "checked_at_iso": now_iso,
        "error": "",
    }


def compute_file_hashes(path: pathlib.Path) -> tuple[str, str]:
    """Return (sha256_hex_lower, md5_base64) for a file on disk."""
    h_sha256 = hashlib.sha256()
    h_md5 = hashlib.md5()
    with open(path, "rb") as fp:
        while True:
            chunk = fp.read(131072)
            if not chunk:
                break
            h_sha256.update(chunk)
            h_md5.update(chunk)
    return h_sha256.hexdigest().lower(), base64.b64encode(h_md5.digest()).decode("ascii")


def verify_downloaded_archive(
    part_path: pathlib.Path,
    *,
    expected_bytes: int = 0,
    expected_sha256: str = "",
    expected_content_md5: str = "",
    filename: str = "",
) -> dict[str, Any]:
    """Strictly verify downloaded file completeness, SHA-256 / Content-MD5 hash, and ZIP CRC-32 integrity."""
    actual_size = part_path.stat().st_size if part_path.exists() else 0
    if actual_size <= 0:
        raise ValueError("下载的文件为空，可能被网络中断。")
    if expected_bytes > 0 and actual_size != expected_bytes:
        raise ValueError(
            f"文件大小不完整（已下载 {actual_size} 字节，预期 {expected_bytes} 字节），请重试下载。"
        )

    actual_sha256, actual_md5_b64 = compute_file_hashes(part_path)
    checks: list[str] = []

    exp_sha = str(expected_sha256 or "").strip().lower()
    if exp_sha.startswith("sha256:"):
        exp_sha = exp_sha[len("sha256:") :]
    if exp_sha:
        if actual_sha256 != exp_sha:
            raise ValueError(
                f"SHA-256 哈希校验失败（实际 {actual_sha256[:12]}...，官方 {exp_sha[:12]}...），压缩包已损坏。"
            )
        checks.append("SHA-256")

    exp_md5 = str(expected_content_md5 or "").strip()
    if exp_md5:
        if actual_md5_b64 != exp_md5:
            raise ValueError("Content-MD5 校验失败，压缩包在传输过程中已损坏。")
        checks.append("MD5")

    check_name = (filename or part_path.name).lower()
    if check_name.endswith(".zip"):
        try:
            with zipfile.ZipFile(part_path, "r") as zf:
                bad_member = zf.testzip()
                if bad_member is not None:
                    raise ValueError(f"ZIP 压缩包 CRC 校验失败（损坏文件：{bad_member}）。")
        except zipfile.BadZipFile as exc:
            raise ValueError(f"ZIP 压缩包结构损坏（{exc}）。") from exc
        checks.append("ZIP CRC")

    if expected_bytes > 0 and not checks:
        checks.append("文件大小")

    return {
        "size": actual_size,
        "sha256": actual_sha256,
        "verified": True,
        "checks": checks,
    }


def download_release_archive(
    download_url: str,
    dest_dir: pathlib.Path,
    filename: str,
    *,
    expected_sha256: str = "",
    expected_size: int = 0,
    progress_cb: Any = None,
    timeout: int = 45,
    max_retries: int = 5,
) -> tuple[pathlib.Path, dict[str, Any]]:
    """Stream-download a release archive with HTTP Range resume, SHA-256/MD5 & ZIP CRC verification, and atomic rename."""
    if not _is_allowed_download_url(download_url):
        raise ValueError("仅允许从 GitHub 官方地址下载更新压缩包。")

    safe_name = _sanitize_download_filename(filename)
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / safe_name
    tmp_part = dest_dir / f"{safe_name}.part"
    if tmp_part.exists():
        try:
            tmp_part.unlink()
        except OSError:
            pass

    # Display estimate may come from rounded UI text (e.g. 25.7 MB), while exact_total ONLY comes from HTTP headers!
    display_total = int(expected_size or 0)
    exact_total = 0
    last_err: Exception | None = None

    for attempt in range(max(1, int(max_retries))):
        existing_offset = tmp_part.stat().st_size if tmp_part.exists() else 0
        headers = {
            "User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) KaKaFilter/{APP_VERSION}",
            "Accept": "application/octet-stream, application/zip, */*",
            "Accept-Encoding": "identity",
            "Connection": "close",
        }
        use_resume = existing_offset > 0
        if use_resume:
            headers["Range"] = f"bytes={existing_offset}-"

        req = urllib.request.Request(download_url, headers=headers)
        content_md5 = ""
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status_code = getattr(resp, "status", 200) or 200
                cl_hdr = resp.headers.get("Content-Length")
                cl_val = int(cl_hdr) if (cl_hdr and cl_hdr.isdigit()) else 0
                cr_hdr = str(resp.headers.get("Content-Range") or "")

                if use_resume and status_code == 206:
                    # Resuming from existing_offset
                    m_cr = re.search(r"/(\d+)\s*$", cr_hdr)
                    if m_cr:
                        exact_total = int(m_cr.group(1))
                    elif cl_val > 0:
                        exact_total = existing_offset + cl_val
                    open_mode = "ab"
                    downloaded = existing_offset
                else:
                    # Fresh full transfer (200 OK or server ignored Range)
                    if cl_val > 0:
                        exact_total = cl_val
                    content_md5 = str(resp.headers.get("Content-MD5") or "").strip()
                    open_mode = "wb"
                    downloaded = 0

                eff_total = exact_total or display_total
                if progress_cb:
                    progress_cb(downloaded, eff_total)

                with open(tmp_part, open_mode) as fp:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        fp.write(chunk)
                        downloaded += len(chunk)
                        if progress_cb:
                            progress_cb(downloaded, eff_total)

            # Check completeness against exact HTTP Content-Length before full hash/ZIP verification
            if exact_total > 0 and downloaded < exact_total:
                raise IOError(f"连接提前中断（已下载 {downloaded}/{exact_total} 字节）")

            verify_info = verify_downloaded_archive(
                tmp_part,
                expected_bytes=exact_total,
                expected_sha256=expected_sha256,
                expected_content_md5=content_md5,
                filename=safe_name,
            )
            tmp_part.replace(target)
            return target, verify_info
        except ValueError as exc:
            # Hash or ZIP corruption: wipe partial file completely so next retry starts clean
            last_err = exc
            try:
                if tmp_part.exists():
                    tmp_part.unlink()
            except OSError:
                pass
            if attempt + 1 < max_retries:
                time.sleep(0.8)
        except Exception as exc:
            # Transient network / SSL EOF: keep valid partial bytes for Range resume unless last attempt
            last_err = exc
            if attempt + 1 < max_retries:
                time.sleep(0.8)
            else:
                try:
                    if tmp_part.exists():
                        tmp_part.unlink()
                except OSError:
                    pass

    try:
        if tmp_part.exists():
            tmp_part.unlink()
    except OSError:
        pass
    assert last_err is not None
    raise last_err


def _clean_child_env() -> dict[str, str]:
    env = os.environ.copy()
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        mei_norm = os.path.normcase(os.path.normpath(str(meipass)))
        for k in ("PATH", "Path"):
            if k in env:
                env[k] = os.pathsep.join(
                    p for p in env[k].split(os.pathsep)
                    if p and os.path.normcase(os.path.normpath(p)) != mei_norm
                )
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        for k in ("_MEIPASS2", "_PYI_APPLICATION_HOME_DIR", "_PYI_ARCHIVE_FILE", "_PYI_PARENT_PROCESS_LEVEL"):
            env.pop(k, None)
    return env


def _bring_window_to_front(hwnd: int, keep_topmost: bool = False) -> None:
    """Force a Win32 window to the foreground (and optionally keep HWND_TOPMOST)."""
    if os.name != "nt" or not hwnd:
        return
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.AttachThreadInput.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.BringWindowToTop.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.IsIconic.argtypes = [wintypes.HWND]

    SW_RESTORE = 9
    HWND_TOPMOST = wintypes.HWND(-1)
    HWND_NOTOPMOST = wintypes.HWND(-2)
    SWP_NOSIZE = 0x0001
    SWP_NOMOVE = 0x0002
    SWP_SHOWWINDOW = 0x0040

    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)

    fg = user32.GetForegroundWindow()
    fg_tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
    cur_tid = kernel32.GetCurrentThreadId()
    target_tid = user32.GetWindowThreadProcessId(hwnd, None)

    attached_fg = False
    attached_target = False
    try:
        if fg_tid and fg_tid != cur_tid:
            attached_fg = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
        if target_tid and target_tid != cur_tid:
            attached_target = bool(user32.AttachThreadInput(cur_tid, target_tid, True))

        user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
        user32.BringWindowToTop(hwnd)
        user32.SetForegroundWindow(hwnd)
        if not keep_topmost:
            user32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
    except Exception:
        pass
    finally:
        if attached_target:
            try:
                user32.AttachThreadInput(cur_tid, target_tid, False)
            except Exception:
                pass
        if attached_fg:
            try:
                user32.AttachThreadInput(cur_tid, fg_tid, False)
            except Exception:
                pass


def _list_explorer_hwnds() -> set[int]:
    if os.name != "nt":
        return set()
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    found: set[int] = set()
    buf = ctypes.create_unicode_buffer(64)

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def _enum_cb(hwnd: int, _lparam: int) -> bool:
        if user32.IsWindowVisible(hwnd):
            if user32.GetClassNameW(hwnd, buf, 64) > 0 and buf.value == "CabinetWClass":
                found.add(int(hwnd))
        return True

    try:
        user32.EnumWindows(_enum_cb, 0)
    except Exception:
        pass
    return found


def open_folder_in_explorer(folder: pathlib.Path, select_file: pathlib.Path | None = None) -> None:
    """Open the target folder (or highlight the downloaded archive) in Windows Explorer on top of the browser."""
    folder.mkdir(parents=True, exist_ok=True)
    safe_cwd = str(folder.resolve())
    before_hwnds = _list_explorer_hwnds()
    if os.name == "nt":
        try:
            ctypes.windll.user32.AllowSetForegroundWindow(0xFFFFFFFF)
        except Exception:
            pass
    flags = (
        getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
    )
    cmd = (
        ["explorer", f"/select,{str(select_file.resolve())}"]
        if (select_file is not None and select_file.exists())
        else ["explorer", safe_cwd]
    )
    subprocess.Popen(
        cmd,
        cwd=safe_cwd,
        env=_clean_child_env(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        close_fds=True,
        creationflags=flags,
    )
    if os.name == "nt":
        def _boost_new_explorer() -> None:
            deadline = time.monotonic() + 2.0
            while time.monotonic() < deadline:
                time.sleep(0.1)
                after = _list_explorer_hwnds()
                new_wins = after - before_hwnds
                if new_wins:
                    for h in new_wins:
                        _bring_window_to_front(h, keep_topmost=False)
                    return

        threading.Thread(target=_boost_new_explorer, daemon=True, name="KaKaExplorerFocus").start()


def _pick_folder_win32_com(initial_dir: pathlib.Path | None = None, title: str = "选择卡卡过滤更新压缩包下载目录") -> str:
    """Open the modern native Windows IFileOpenDialog folder picker in-process via Win32 COM (zero subprocesses)."""
    if os.name != "nt":
        return ""

    from ctypes import wintypes

    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", ctypes.c_uint32),
            ("Data2", ctypes.c_uint16),
            ("Data3", ctypes.c_uint16),
            ("Data4", ctypes.c_ubyte * 8),
        ]

    ole32 = ctypes.windll.ole32
    shell32 = ctypes.windll.shell32

    ole32.CLSIDFromString.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(_GUID)]
    ole32.CLSIDFromString.restype = ctypes.c_long
    ole32.CoInitializeEx.argtypes = [ctypes.c_void_p, wintypes.DWORD]
    ole32.CoInitializeEx.restype = ctypes.c_long
    ole32.CoUninitialize.argtypes = []
    ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
    ole32.CoCreateInstance.argtypes = [
        ctypes.POINTER(_GUID),
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(_GUID),
        ctypes.POINTER(ctypes.c_void_p),
    ]
    ole32.CoCreateInstance.restype = ctypes.c_long
    shell32.SHCreateItemFromParsingName.argtypes = [
        wintypes.LPCWSTR,
        ctypes.c_void_p,
        ctypes.POINTER(_GUID),
        ctypes.POINTER(ctypes.c_void_p),
    ]
    shell32.SHCreateItemFromParsingName.restype = ctypes.c_long

    def _parse_guid(guid_str: str) -> _GUID:
        g = _GUID()
        if ole32.CLSIDFromString(guid_str, ctypes.byref(g)) != 0:
            raise OSError(f"Invalid COM GUID: {guid_str}")
        return g

    COINIT_APARTMENTTHREADED = 0x2
    CLSCTX_INPROC_SERVER = 0x1
    FOS_NOCHANGEDIR = 0x00000008
    FOS_PICKFOLDERS = 0x00000020
    FOS_FORCEFILESYSTEM = 0x00000040
    FOS_PATHMUSTEXIST = 0x00000800
    SIGDN_FILESYSPATH = 0x80058000
    HRESULT_CANCELLED = -2147023673  # 0x800704C7

    hr_init = ole32.CoInitializeEx(None, COINIT_APARTMENTTHREADED)
    need_uninit = hr_init in (0, 1)
    p_dlg = ctypes.c_void_p()
    p_init_item = ctypes.c_void_p()
    p_res_item = ctypes.c_void_p()
    owner_hwnd = 0
    stop_boost = threading.Event()
    chosen_path = ""

    user32 = ctypes.windll.user32
    user32.CreateWindowExW.argtypes = [
        wintypes.DWORD,
        wintypes.LPCWSTR,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.HWND,
        wintypes.HMENU,
        wintypes.HINSTANCE,
        wintypes.LPVOID,
    ]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.DestroyWindow.argtypes = [wintypes.HWND]
    user32.DestroyWindow.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL

    try:
        # Create an invisible WS_EX_TOPMOST owner window on our own STA thread so IFileOpenDialog
        # strictly inherits TopMost z-order above the browser without cross-process input deadlock.
        WS_EX_TOPMOST = 0x00000008
        WS_EX_TOOLWINDOW = 0x00000080
        WS_POPUP = 0x80000000
        owner_hwnd = int(
            user32.CreateWindowExW(
                WS_EX_TOPMOST | WS_EX_TOOLWINDOW,
                "STATIC",
                "",
                WS_POPUP,
                0,
                0,
                0,
                0,
                None,
                None,
                None,
                None,
            )
            or 0
        )
        if owner_hwnd:
            user32.SetWindowPos(owner_hwnd, wintypes.HWND(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        try:
            user32.AllowSetForegroundWindow(0xFFFFFFFF)
        except Exception:
            pass

        clsid_open = _parse_guid("{DC1C5A9C-E88A-4dde-A5A1-60F82A20AEF7}")
        iid_open = _parse_guid("{D57C7288-D4AD-4768-BE02-9D969532D960}")
        iid_item = _parse_guid("{43826D1E-E718-42EE-BC55-A1E261C37BFE}")

        hr = ole32.CoCreateInstance(
            ctypes.byref(clsid_open),
            None,
            CLSCTX_INPROC_SERVER,
            ctypes.byref(iid_open),
            ctypes.byref(p_dlg),
        )
        if hr != 0 or not p_dlg.value:
            raise OSError(f"CoCreateInstance(IFileOpenDialog) failed: 0x{hr & 0xFFFFFFFF:08X}")

        vt = ctypes.cast(
            ctypes.cast(p_dlg, ctypes.POINTER(ctypes.c_void_p))[0],
            ctypes.POINTER(ctypes.c_void_p),
        )
        dlg_show = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.HWND)(vt[3])
        dlg_set_options = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD)(vt[9])
        dlg_get_options = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD))(vt[10])
        dlg_set_folder = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p)(vt[12])
        dlg_set_title = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.LPCWSTR)(vt[17])
        dlg_get_result = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(vt[20])

        opts = wintypes.DWORD()
        if dlg_get_options(p_dlg, ctypes.byref(opts)) == 0:
            dlg_set_options(
                p_dlg,
                opts.value | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM | FOS_PATHMUSTEXIST | FOS_NOCHANGEDIR,
            )
        dlg_set_title(p_dlg, title)

        if initial_dir and initial_dir.exists():
            hr_i = shell32.SHCreateItemFromParsingName(
                str(initial_dir.resolve()),
                None,
                ctypes.byref(iid_item),
                ctypes.byref(p_init_item),
            )
            if hr_i == 0 and p_init_item.value:
                dlg_set_folder(p_dlg, p_init_item)

        # Actively promote the newly shown #32770 folder picker dialog to topmost & focused
        my_pid = os.getpid()

        def _boost_dialog_topmost() -> None:
            cls_buf = ctypes.create_unicode_buffer(64)
            pid_val = wintypes.DWORD()
            deadline = time.monotonic() + 2.5
            while not stop_boost.is_set() and time.monotonic() < deadline:
                found_dlg = 0

                @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                def _cb(hwnd: int, _lp: int) -> bool:
                    nonlocal found_dlg
                    if int(hwnd) != owner_hwnd and user32.IsWindowVisible(hwnd):
                        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid_val))
                        if pid_val.value == my_pid:
                            if user32.GetClassNameW(hwnd, cls_buf, 64) > 0 and cls_buf.value == "#32770":
                                found_dlg = int(hwnd)
                                return False
                    return True

                try:
                    user32.EnumWindows(_cb, 0)
                except Exception:
                    pass
                if found_dlg:
                    _bring_window_to_front(found_dlg, keep_topmost=True)
                    return
                time.sleep(0.05)

        threading.Thread(target=_boost_dialog_topmost, daemon=True, name="KaKaPickerTopMost").start()

        hr_show = dlg_show(p_dlg, wintypes.HWND(owner_hwnd) if owner_hwnd else None)
        stop_boost.set()
        if hr_show == 0:
            if dlg_get_result(p_dlg, ctypes.byref(p_res_item)) == 0 and p_res_item.value:
                ivt = ctypes.cast(
                    ctypes.cast(p_res_item, ctypes.POINTER(ctypes.c_void_p))[0],
                    ctypes.POINTER(ctypes.c_void_p),
                )
                get_display_name = ctypes.WINFUNCTYPE(
                    ctypes.c_long,
                    ctypes.c_void_p,
                    wintypes.DWORD,
                    ctypes.POINTER(wintypes.LPWSTR),
                )(ivt[5])
                psz = wintypes.LPWSTR()
                if get_display_name(p_res_item, SIGDN_FILESYSPATH, ctypes.byref(psz)) == 0 and psz.value:
                    chosen_path = str(psz.value).strip()
                    ole32.CoTaskMemFree(psz)
        elif hr_show != HRESULT_CANCELLED:
            raise OSError(f"IFileOpenDialog::Show failed: 0x{hr_show & 0xFFFFFFFF:08X}")
        return chosen_path
    finally:
        stop_boost.set()
        if owner_hwnd:
            try:
                user32.DestroyWindow(wintypes.HWND(owner_hwnd))
            except Exception:
                pass
        for ptr in (p_res_item, p_init_item):
            if ptr.value:
                try:
                    ivt = ctypes.cast(
                        ctypes.cast(ptr, ctypes.POINTER(ctypes.c_void_p))[0],
                        ctypes.POINTER(ctypes.c_void_p),
                    )
                    ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(ivt[2])(ptr)
                except Exception:
                    pass
        if p_dlg.value:
            try:
                vt = ctypes.cast(
                    ctypes.cast(p_dlg, ctypes.POINTER(ctypes.c_void_p))[0],
                    ctypes.POINTER(ctypes.c_void_p),
                )
                ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vt[2])(p_dlg)
            except Exception:
                pass
        if need_uninit:
            try:
                ole32.CoUninitialize()
            except Exception:
                pass


def pick_folder_via_windows_dialog(initial_dir: pathlib.Path | None = None) -> str:
    """Open the native Windows folder picker on a clean STA thread (zero child processes, safe with PyInstaller)."""
    if os.name != "nt":
        return ""
    if not _PICKER_LOCK.acquire(blocking=False):
        return ""
    result: dict[str, Any] = {"path": "", "error": None}

    def _run_sta() -> None:
        try:
            result["path"] = _pick_folder_win32_com(initial_dir=initial_dir)
        except Exception as exc:
            result["error"] = exc

    try:
        t = threading.Thread(target=_run_sta, daemon=True, name="KaKaWin32FolderPicker")
        t.start()
        t.join()
        if result["error"] is not None:
            raise RuntimeError(f"打开文件夹选择器失败：{result['error']}")
        return str(result["path"] or "").strip()
    finally:
        _PICKER_LOCK.release()


class AppUpdateManager:
    """Thread-safe coordinator for GitHub Release checks and background archive downloads."""

    def __init__(self, current_version: str = APP_VERSION) -> None:
        self.current_version = current_version
        self._lock = threading.RLock()
        self._latest_check: dict[str, Any] | None = None
        self._download: dict[str, Any] = {
            "status": "idle",
            "filename": "",
            "dest_dir": "",
            "dest_path": "",
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "percent": 0.0,
            "sha256": "",
            "verified": False,
            "verify_checks": [],
            "error": "",
        }

    def get_state(self) -> dict[str, Any]:
        with self._lock:
            return {
                "current_version": self.current_version,
                "release": dict(self._latest_check) if self._latest_check else None,
                "download": dict(self._download),
            }

    def check_now(self, timeout: int = 10) -> dict[str, Any]:
        res = check_latest_github_release(
            owner=GITHUB_REPO_OWNER,
            repo=GITHUB_REPO_NAME,
            current_version=self.current_version,
            timeout=timeout,
        )
        with self._lock:
            self._latest_check = res
        return res

    def start_download(
        self,
        download_url: str,
        dest_dir: pathlib.Path,
        filename: str,
        expected_size: int = 0,
        expected_sha256: str = "",
    ) -> dict[str, Any]:
        if not _is_allowed_download_url(download_url):
            raise ValueError("仅允许从 GitHub 官方地址下载更新压缩包。")
        safe_name = _sanitize_download_filename(filename)

        with self._lock:
            if self._download.get("status") == "downloading":
                return dict(self._download)
            self._download = {
                "status": "downloading",
                "filename": safe_name,
                "dest_dir": str(dest_dir),
                "dest_path": str(dest_dir / safe_name),
                "downloaded_bytes": 0,
                "total_bytes": int(expected_size or 0),
                "percent": 0.0,
                "sha256": "",
                "verified": False,
                "verify_checks": [],
                "error": "",
            }
            snapshot = dict(self._download)

        def _on_progress(done: int, total: int) -> None:
            with self._lock:
                eff_total = total or self._download.get("total_bytes") or 0
                pct = round((done / eff_total) * 100.0, 1) if eff_total > 0 else 0.0
                self._download["downloaded_bytes"] = done
                if eff_total > 0:
                    self._download["total_bytes"] = eff_total
                self._download["percent"] = min(100.0, pct)

        def _worker() -> None:
            try:
                saved, verify_info = download_release_archive(
                    download_url,
                    dest_dir,
                    safe_name,
                    expected_sha256=expected_sha256,
                    expected_size=int(expected_size or 0),
                    progress_cb=_on_progress,
                )
                size_final = verify_info.get("size") or (saved.stat().st_size if saved.exists() else 0)
                with self._lock:
                    self._download["status"] = "done"
                    self._download["dest_path"] = str(saved)
                    self._download["downloaded_bytes"] = size_final
                    self._download["total_bytes"] = size_final
                    self._download["percent"] = 100.0
                    self._download["sha256"] = str(verify_info.get("sha256") or "")
                    self._download["verified"] = bool(verify_info.get("verified"))
                    self._download["verify_checks"] = list(verify_info.get("checks") or [])
                    self._download["error"] = ""
            except Exception as exc:
                with self._lock:
                    self._download["status"] = "error"
                    self._download["verified"] = False
                    self._download["error"] = str(exc)

        threading.Thread(target=_worker, daemon=True, name="KaKaReleaseDownload").start()
        return snapshot
