"""Configuration, cache, sound pack, and Windows POE2 path storage for KaKa Filter."""

from __future__ import annotations

import copy
import json
import os
import pathlib
import shutil
from typing import Any

from .filter_parser import parse_multistage_reference_filters
from .models import (
    BRAND_NAME_ZH,
    DEFAULT_DATA_SOURCES,
    DEFAULT_PRICE_TIERS,
    DEFAULT_STAGES,
    PRICE_API_URL,
    PRICE_COOLDOWN_SECONDS,
    SOUND_DIR_NAME,
)
from .rate_limit import PriceUpdateRateLimiter
from .runtime_paths import get_bundle_root


def _dir_has_audio_files(d: pathlib.Path) -> bool:
    try:
        if not d.is_dir():
            return False
        return any(
            p.is_file() and p.suffix.lower() in (".mp3", ".wav", ".ogg")
            for p in d.iterdir()
        )
    except OSError:
        return False


class KaKaStorage:
    """Manages project data files, sound assets, and config persistence."""

    def __init__(
        self,
        project_root: pathlib.Path,
        bundle_root: pathlib.Path | None = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.bundle_root = (
            bundle_root.resolve()
            if bundle_root is not None
            else get_bundle_root(self.project_root)
        )
        self.data_dir = self.project_root / "data"
        ext_sound_dir = self.project_root / SOUND_DIR_NAME
        bundled_sound_dir = self.bundle_root / SOUND_DIR_NAME
        if _dir_has_audio_files(ext_sound_dir) or not _dir_has_audio_files(bundled_sound_dir):
            self.sound_dir = ext_sound_dir
        else:
            self.sound_dir = bundled_sound_dir
        self.local_output_dir = self.project_root / "output"
        self.default_output_dir = self.resolve_output_dir("auto")

        self.config_file = self.data_dir / "config.json"
        ext_tpl = self.data_dir / "default_template.json"
        bundled_tpl = self.bundle_root / "data" / "default_template.json"
        self.default_template_file = ext_tpl if ext_tpl.exists() else (
            bundled_tpl if bundled_tpl.exists() else ext_tpl
        )
        self.price_cache_file = self.data_dir / "price_cache.json"
        self.rate_limit_file = self.data_dir / "rate_limit.json"
        self.discovery_log_file = self.data_dir / "discovery_log.json"

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.rate_limiter = PriceUpdateRateLimiter(
            self.rate_limit_file, cooldown_seconds=PRICE_COOLDOWN_SECONDS
        )

    @staticmethod
    def _resolve_windows_documents_dir() -> pathlib.Path:
        """Locate the current Windows user's Documents folder (respects custom/OneDrive paths)."""
        if os.name == "nt":
            try:
                import ctypes

                buf = ctypes.create_unicode_buffer(260)
                # CSIDL_PERSONAL = 5 (My Documents)
                if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                    return pathlib.Path(buf.value)
            except Exception:
                pass
        user_profile = os.environ.get("USERPROFILE") or str(pathlib.Path.home())
        return pathlib.Path(user_profile) / "Documents"

    @classmethod
    def _resolve_user_poe2_wegame_dir(cls) -> pathlib.Path:
        """Dynamically locate the current Windows user's POE2 WeGameFilters directory without hardcoding usernames."""
        return cls._resolve_windows_documents_dir() / "My Games" / "Path of Exile 2" / "WeGameFilters"

    def _ensure_kaka_subfolder_for_external(self, target: pathlib.Path) -> pathlib.Path:
        """Place external outputs neatly inside a dedicated '卡卡过滤' folder (no double nesting)."""
        resolved = target.resolve()
        # Keep local project output folder as-is
        if resolved == self.local_output_dir.resolve() or self.project_root in resolved.parents:
            return resolved
        if resolved.name == BRAND_NAME_ZH:
            return resolved
        return resolved / BRAND_NAME_ZH

    def resolve_output_dir(self, raw_value: str | None = None) -> pathlib.Path:
        """Resolve output_dir ('auto', relative path, or manual absolute path) at runtime.

        When set to 'auto' (or blank):
        1. If this project folder is inside 'WeGameFilters', sync to '<parent>\\卡卡过滤'.
        2. If this project folder is inside 'Path of Exile 2', sync to '<parent>\\WeGameFilters\\卡卡过滤'.
        3. Otherwise, dynamically resolve to '{USERPROFILE}\\Documents\\My Games\\Path of Exile 2\\WeGameFilters\\卡卡过滤'.
        Both .filter files and the sibling '卡卡音效\\' folder are placed together inside '卡卡过滤\\',
        and every .filter file references sounds via clean relative paths ('卡卡音效/xxx.mp3').
        """
        val = str(raw_value or "").strip()
        if not val or val.lower() == "auto":
            self_low = self.project_root.name.lower()
            if self_low == "wegamefilters":
                return self.project_root / BRAND_NAME_ZH
            if "path of exile 2" in self_low:
                return self.project_root / "WeGameFilters" / BRAND_NAME_ZH
            parent = self.project_root.parent
            parent_low = parent.name.lower()
            if parent_low == "wegamefilters":
                return parent / BRAND_NAME_ZH
            if "path of exile 2" in parent_low:
                return parent / "WeGameFilters" / BRAND_NAME_ZH
            return self._resolve_user_poe2_wegame_dir() / BRAND_NAME_ZH

        p = pathlib.Path(val).expanduser()
        if not p.is_absolute():
            p = (self.project_root / p).resolve()
        return self._ensure_kaka_subfolder_for_external(p)

    def detect_poe2_filter_dirs(self) -> list[dict[str, Any]]:
        """Provide portable relative presets and detected Windows POE2 WeGameFilters directory."""
        wegame_kaka = self._resolve_user_poe2_wegame_dir() / BRAND_NAME_ZH
        parent_low = self.project_root.parent.name.lower()
        if parent_low == "wegamefilters":
            rel_preset = f"../{BRAND_NAME_ZH}"
        elif "path of exile 2" in parent_low:
            rel_preset = f"../WeGameFilters/{BRAND_NAME_ZH}"
        else:
            rel_preset = f"../WeGameFilters/{BRAND_NAME_ZH}"
        rel_resolved = self.resolve_output_dir(rel_preset)

        def _safe_exists(p: pathlib.Path) -> bool:
            try:
                return p.exists()
            except OSError:
                return False

        auto_resolved = self.resolve_output_dir("auto")
        return [
            {
                "label_zh": "自动（推荐）",
                "label_en": "Auto",
                "path": "auto",
                "resolved": str(auto_resolved),
                "exists": _safe_exists(auto_resolved),
            },
            {
                "label_zh": f"相对路径 ({rel_preset})",
                "label_en": f"Relative ({rel_preset})",
                "path": rel_preset,
                "resolved": str(rel_resolved),
                "exists": _safe_exists(rel_resolved),
            },
            {
                "label_zh": "WeGameFilters/卡卡过滤",
                "label_en": "WeGameFilters/KaKa",
                "path": str(wegame_kaka),
                "resolved": str(wegame_kaka),
                "exists": _safe_exists(wegame_kaka),
            },
            {
                "label_zh": "本地 output",
                "label_en": "Local output",
                "path": "./output",
                "resolved": str(self.local_output_dir),
                "exists": _safe_exists(self.local_output_dir),
            },
        ]

    def list_sound_files(self) -> list[str]:
        """Return sorted list of .mp3 sound files available in 卡卡音效/."""
        if not self.sound_dir.exists():
            return []
        return sorted(
            p.name for p in self.sound_dir.iterdir() if p.is_file() and p.suffix.lower() in (".mp3", ".wav", ".ogg")
        )

    def load_license_text(self) -> str:
        """Read full LICENSE text from project root or PyInstaller bundle root."""
        for candidate in (self.project_root / "LICENSE", self.bundle_root / "LICENSE"):
            try:
                if candidate.is_file():
                    return candidate.read_text(encoding="utf-8").strip()
            except OSError:
                continue
        return ""

    def load_base_items_catalog(self) -> dict[str, Any]:
        """Load the freshest bilingual POE2 equipment & item catalog across writable data_dir and bundle_root."""
        best: dict[str, Any] | None = None
        best_rank: tuple[int, str, int] = (-1, "", -1)
        for candidate in (
            self.data_dir / "poe2_base_items.json",
            self.bundle_root / "data" / "poe2_base_items.json",
        ):
            try:
                if candidate.is_file():
                    data = json.loads(candidate.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and isinstance(data.get("items"), list):
                        rank = (
                            int(data.get("version") or 0),
                            str(data.get("updated_at") or ""),
                            len(data.get("items") or []) + len(data.get("uniques") or []),
                        )
                        if rank > best_rank:
                            best = data
                            best_rank = rank
            except (OSError, json.JSONDecodeError):
                continue
        return best if best is not None else {"version": 1, "classes": [], "items": [], "uniques": []}

    def save_base_items_catalog(self, catalog: dict[str, Any]) -> None:
        """Persist updated POE2 equipment & item catalog atomically under writable data_dir."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        target = self.data_dir / "poe2_base_items.json"
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        tmp.replace(target)

    def seed_from_workspace(self, workspace_root: pathlib.Path, known_market_basetypes: set[str] | None = None) -> dict[str, Any]:
        """One-time seeding of default_template.json and 卡卡音效/ from unpacked reference files."""
        # 1. Copy sound directory into 卡卡音效/
        src_sfx = workspace_root / "音效"
        copied_sfx = 0
        if src_sfx.exists() and src_sfx.is_dir():
            self.sound_dir.mkdir(parents=True, exist_ok=True)
            for f in src_sfx.iterdir():
                if f.is_file():
                    dst = self.sound_dir / f.name
                    if not dst.exists():
                        shutil.copy2(f, dst)
                        copied_sfx += 1

        # 2. Parse unpacked stage filter files into clean KaKa default template (zero third-party branding)
        ref_files = {
            "campaign": workspace_root / "剑心过滤[1].剧情.filter",
            "endgame": workspace_root / "剑心过滤[2].异界.filter",
            "late": workspace_root / "剑心过滤[3].进阶.filter",
            "speed": workspace_root / "剑心过滤[4].速刷.filter",
            "mf": workspace_root / "剑心过滤[5].打宝.filter",
        }
        rules: list[dict[str, Any]] = []
        if ref_files["campaign"].exists():
            rules = parse_multistage_reference_filters(
                ref_files,
                known_market_basetypes=known_market_basetypes,
            )
            self.default_template_file.write_text(
                json.dumps({"version": 1, "rules": rules}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        return {"copied_sounds": copied_sfx, "seeded_rules": len(rules)}

    def load_default_rules(self) -> list[dict[str, Any]]:
        if self.default_template_file.exists():
            try:
                data = json.loads(self.default_template_file.read_text(encoding="utf-8"))
                return copy.deepcopy(data.get("rules") or [])
            except (OSError, json.JSONDecodeError):
                pass
        return []

    def build_default_config(self) -> dict[str, Any]:
        return {
            "version": 4,
            "language": "zh",
            "api_url": PRICE_API_URL,
            "display_unit": "d",
            "output_dir": "auto",
            "replace_sounds_on_update": False,
            "data_sources": copy.deepcopy(DEFAULT_DATA_SOURCES),
            "stages": copy.deepcopy(DEFAULT_STAGES),
            "price_tiers": copy.deepcopy(DEFAULT_PRICE_TIERS),
            "rules": self.load_default_rules(),
            "item_overrides": {},
            "tablet_overrides": {},
        }

    def _migrate_config_for_late_stage(self, data: dict[str, Any]) -> bool:
        """Idempotently upgrade legacy 5-stage configs to include the 'late' (后期) stage."""
        changed = False
        stages = data.get("stages")
        if isinstance(stages, list) and not any(s.get("id") == "late" for s in stages if isinstance(s, dict)):
            late_def = copy.deepcopy(next(s for s in DEFAULT_STAGES if s["id"] == "late"))
            insert_idx = len(stages)
            for idx, st in enumerate(stages):
                if isinstance(st, dict) and st.get("id") == "endgame":
                    insert_idx = idx + 1
                    break
            stages.insert(insert_idx, late_def)

            legacy_filenames = {
                "speed": ("卡卡过滤[3].速刷.filter", "卡卡过滤[4].速刷.filter"),
                "mf": ("卡卡过滤[4].打宝.filter", "卡卡过滤[5].打宝.filter"),
            }
            for order_idx, st in enumerate(stages, start=1):
                if not isinstance(st, dict):
                    continue
                st["order"] = order_idx
                sid = st.get("id")
                if sid in legacy_filenames:
                    old_fn, new_fn = legacy_filenames[sid]
                    if st.get("filename") == old_fn:
                        st["filename"] = new_fn
            changed = True

        # Remove deprecated 'price_only' stage (superseded by [5].打宝 which keeps high-value uniques & bases)
        if isinstance(stages, list) and any(isinstance(s, dict) and s.get("id") == "price_only" for s in stages):
            data["stages"] = [s for s in stages if not (isinstance(s, dict) and s.get("id") == "price_only")]
            for order_idx, st in enumerate(data["stages"], start=1):
                if isinstance(st, dict):
                    st["order"] = order_idx
            changed = True

        rules = data.get("rules")
        if isinstance(rules, list):
            for r in rules:
                if not isinstance(r, dict):
                    continue
                sa = r.get("stage_actions")
                if isinstance(sa, dict) and "price_only" in sa:
                    sa.pop("price_only", None)
                    changed = True
                sc = r.get("stage_conditions")
                if isinstance(sc, dict) and "price_only" in sc:
                    sc.pop("price_only", None)
                    changed = True

            needs_late = any(
                isinstance(r, dict)
                and (not isinstance(r.get("stage_actions"), dict) or "late" not in r["stage_actions"])
                for r in rules
            )
            if needs_late:
                default_map: dict[tuple[str, str], dict[str, Any]] = {}
                for dr in self.load_default_rules():
                    key = (str(dr.get("section") or ""), str(dr.get("title") or ""))
                    if key not in default_map:
                        default_map[key] = dr
                for r in rules:
                    if not isinstance(r, dict):
                        continue
                    sa = r.get("stage_actions")
                    if not isinstance(sa, dict):
                        sa = {}
                        r["stage_actions"] = sa
                    if "late" not in sa:
                        key = (str(r.get("section") or ""), str(r.get("title") or ""))
                        dr = default_map.get(key)
                        if dr and isinstance(dr.get("stage_actions"), dict) and "late" in dr["stage_actions"]:
                            sa["late"] = dr["stage_actions"]["late"]
                            dr_sc = dr.get("stage_conditions") or {}
                            if "late" in dr_sc:
                                sc = r.get("stage_conditions")
                                if not isinstance(sc, dict):
                                    sc = {}
                                    r["stage_conditions"] = sc
                                sc.setdefault("late", copy.deepcopy(dr_sc["late"]))
                        else:
                            sa["late"] = sa.get("endgame", r.get("action", "Show"))
                        changed = True

        if changed and int(data.get("version") or 0) < 4:
            data["version"] = 4
        return changed

    def load_config(self) -> dict[str, Any]:
        if not self.config_file.exists():
            cfg = self.build_default_config()
            self.save_config(cfg)
            return cfg
        try:
            data = json.loads(self.config_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                # Fill any newly added keys gracefully
                defaults = self.build_default_config()
                for k, v in defaults.items():
                    if k == "data_sources" and isinstance(data.get(k), dict):
                        merged_ds = copy.deepcopy(v)
                        merged_ds.update(data[k])
                        data[k] = merged_ds
                    else:
                        data.setdefault(k, v)
                if self._migrate_config_for_late_stage(data):
                    try:
                        self.save_config(data)
                    except OSError:
                        pass
                return data
        except (OSError, json.JSONDecodeError):
            pass
        cfg = self.build_default_config()
        self.save_config(cfg)
        return cfg

    def save_config(self, config: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.config_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.config_file)

    def load_price_cache(self) -> dict[str, Any] | None:
        if not self.price_cache_file.exists():
            return None
        try:
            data = json.loads(self.price_cache_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return None

    def save_price_cache(self, snapshot: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.price_cache_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.price_cache_file)

    def load_discovery_log(self) -> dict[str, Any] | None:
        if not self.discovery_log_file.exists():
            return None
        try:
            data = json.loads(self.discovery_log_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return None

    def save_discovery_log(self, log: dict[str, Any]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.discovery_log_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.discovery_log_file)
