"""Persistent 60-second rate limiter shared by the Web UI and CLI update script."""

from __future__ import annotations

import json
import pathlib
import threading
import time
from typing import Any


class PriceUpdateRateLimiter:
    """Enforces at most one remote market-price fetch per cooldown window."""

    def __init__(self, state_file: pathlib.Path, cooldown_seconds: int = 5) -> None:
        self.state_file = state_file
        self.cooldown_seconds = max(1, int(cooldown_seconds))
        self._lock = threading.Lock()

    def _read_state(self) -> dict[str, Any]:
        if not self.state_file.exists():
            return {"last_fetch_epoch": 0.0, "last_fetch_iso": ""}
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return {"last_fetch_epoch": 0.0, "last_fetch_iso": ""}

    def _write_state(self, epoch: float) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "last_fetch_epoch": epoch,
            "last_fetch_iso": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(epoch)),
            "cooldown_seconds": self.cooldown_seconds,
        }
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.state_file)

    def status(self, now: float | None = None) -> dict[str, Any]:
        """Inspect cooldown status without consuming a slot."""
        with self._lock:
            current = time.time() if now is None else now
            state = self._read_state()
            last_epoch = float(state.get("last_fetch_epoch") or 0.0)
            elapsed = max(0.0, current - last_epoch) if last_epoch > 0 else float(self.cooldown_seconds)
            remaining = max(0.0, self.cooldown_seconds - elapsed) if last_epoch > 0 else 0.0
            return {
                "allowed": remaining <= 0.0,
                "remaining_seconds": round(remaining, 1),
                "cooldown_seconds": self.cooldown_seconds,
                "last_fetch_epoch": last_epoch,
                "last_fetch_iso": state.get("last_fetch_iso", ""),
            }

    def try_acquire(self, now: float | None = None) -> tuple[bool, dict[str, Any]]:
        """Atomically verify cooldown and stamp the fetch slot if allowed."""
        with self._lock:
            current = time.time() if now is None else now
            state = self._read_state()
            last_epoch = float(state.get("last_fetch_epoch") or 0.0)
            if last_epoch > 0:
                elapsed = current - last_epoch
                if elapsed < self.cooldown_seconds:
                    remaining = max(0.1, self.cooldown_seconds - elapsed)
                    return False, {
                        "allowed": False,
                        "remaining_seconds": round(remaining, 1),
                        "cooldown_seconds": self.cooldown_seconds,
                        "last_fetch_epoch": last_epoch,
                        "last_fetch_iso": state.get("last_fetch_iso", ""),
                    }
            self._write_state(current)
            return True, {
                "allowed": True,
                "remaining_seconds": float(self.cooldown_seconds),
                "cooldown_seconds": self.cooldown_seconds,
                "last_fetch_epoch": current,
                "last_fetch_iso": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(current)),
            }
