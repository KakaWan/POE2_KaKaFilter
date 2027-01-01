<div align="center">
  <img src="./assets/logo.svg" alt="KaKa Filter Logo" width="112" height="112" />
  <h1>KaKa Filter · 卡卡过滤</h1>
  <p><strong>Zero-Install · One-Click Live Economy Updates · Effortless Visual Web Studio for Path of Exile 2 (CN)</strong></p>

  <p>
    <a href="./README.md">简体中文</a> &nbsp;|&nbsp; <a href="./README_EN.md"><strong>English</strong></a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/POE2-CN%20Live%20Economy-e5b84b?style=flat-square" alt="POE2 CN" />
    <img src="https://img.shields.io/badge/Platform-Windows-0078d4?style=flat-square" alt="Windows" />
    <img src="https://img.shields.io/badge/Zero--Deps-Ready%20Out%20of%20the%20Box-2ecc71?style=flat-square" alt="Zero Dependencies" />
    <img src="https://img.shields.io/badge/License-Non--Commercial%20%7C%20Free%20to%20Share-orange?style=flat-square" alt="License" />
  </p>
</div>

---

> **License Notice**: This project is free and source-available. Free personal use, modification, and **non-commercial, non-profit sharing/redistribution** are permitted with attribution and the original [LICENSE](./LICENSE). **Commercial use, resale, paid packaging, or any monetization is strictly prohibited.**

## ✨ Highlights

- **Single-EXE Out of the Box, 10-Second Updates**: Just one standalone **`卡卡过滤_0.3.3.exe`** — double-click to open the local Web Studio and click **Update & Generate** (or run `卡卡过滤_0.3.3.exe update` / `一键更新过滤.bat` headlessly) to fetch live CN prices and write all enabled `.filter` stages into your game folder in seconds.
- **100% Synced with All 15 In-Game Currency Exchange Tabs (729 Items)**:
  - Collapsible grouped table matching the exact 15 in-game Currency Exchange categories (`通货 / 精华 / 惊悸迷雾 / 裂隙 / 深渊 / 阿兹里神庙 / 碎片 / 符文 / 驱灵仪式 / 灵核 / 雕像 / 未切割的宝石 / 先祖秘藏 / 宝石 / 征服者`) with sticky headers, per-item stage toggles, custom per-item minimap icons & alert voices, and bulk Show / Hide / Follow-Cutoff actions.
  - Item names and icons auto-calibrate against official CN Trade2 static data with primary/fallback CDN resilience.
- **Unified Live Price Cutoffs + Stage Detail Inspector + Splinter Stack Protection**:
  - Left-side live cutoff cards control each stage's hide threshold (`0E / 0E / 0.5E / 1E / 5E / 1C`) in real time; stacked low-value splinters (`StackSize >= 5/10`) are automatically protected.
  - Click **Detail** on any stage card to inspect every hidden or shown item for that stage and toggle switches in place.
- **6 Built-In Stages (Including `[6].Pure Price`) + Up to 10 Custom Stages**:
  - Includes `Campaign / Endgame / Late / Speed / MF / Pure Price`. **`[6].Pure Price`** enforces strict price-cutoff filtering across all currency & materials while keeping Gear & Base Rules and custom rules fully editable.
- **6-Tier High-Contrast Palette & Unified 5-Tier Value Voice Matrix**:
  - Distinct tier visuals (`>=100D`, `>=30D`, `>=10D`, `>=1D`, `>=1C`, `<1C` cool slate-ice) with color wheels, `0–100` font sizes, beams, and radar minimap previews.
  - 12+ collective material families automatically announce 5 live-price voice levels (`Jackpot / Ultra / High / Mid / Low`) in sync with visual tiers, with cross-format support for `.mp3 / .wav / .ogg / .flac / .m4a`.
- **Per-Stage Condition Editing, Plain-Language Rule Notes & Built-In Verified Updater**:
  - Switch stages right in the Conditions column header to inspect and edit each stage's conditions independently without affecting other stages; hover over any rule name for 1 second to read its plain-language note.
  - Full 100% Chinese-translated POE2 base-item & unique catalog across 19 condition types with mixed AND/OR branches; per-rule `⋯ → Move / Reset / Delete`; updates preserve custom voices by default; built-in GitHub Release auto-checker with Range resume, SHA-256, and ZIP CRC-32 verification; pure Python standard library backend that auto-exits ~6s after closing all browser tabs.

---

## 🖼️ Web UI Preview

### 1. Currency & Materials (15 In-Game Tabs, Live Cutoff Sidebar, Stage Detail & Per-Item Audio/Minimap)
![Currency and Materials](./assets/preview_market.png)

### 2. Price Tiers (6-Tier Palette, 5-Tier Value Voice Sync, Minimap Icons & Sound Preview)
![Price Tiers Customizer](./assets/preview_tiers.png)

### 3. Gear & Base Rules (Collapsible Groups, Mixed AND/OR Conditions, Minimap Picker & Per-Rule Reset)
![Gear and Base Rules](./assets/preview_rules.png)

### 4. Filter Stages (6 Built-In Stages Including Pure Price + Up to 10 Custom Stages)
![Filter Stages](./assets/preview_stages.png)

---

## 📦 Option 1: Standalone EXE Guide (Recommended, Zero Setup)

Download the pre-built release archive from GitHub **Releases** — no Python installation required:

1. **Extract**: Unzip into any regular folder (e.g. `D:\KaKaFilter\`). Do **not** run directly inside a ZIP archive or `C:\Program Files`.
2. **Customize & Update**: Double-click **`卡卡过滤_0.3.3.exe`** to open the local Web UI. Click **Update & Generate** anytime to refresh live prices and write filters (or customize colors, stage cutoffs, item switches, per-stage rule conditions, and custom rules). Closing all browser tabs auto-exits the background server after ~6s (or click **Stop** anytime). For headless CLI updates, run `卡卡过滤_0.3.3.exe update`.
3. **In-App Release Updates**: The Web UI checks GitHub Releases automatically on startup and shows a green update notice next to the version badge when a newer release is available, with one-click verified archive download in **Settings**.
4. **Backup / Migration**: Copy the sibling **`data\`** folder alongside the EXE to preserve all settings when upgrading or moving to a new PC.

---

## 🛠️ Option 2: Source Deployment & Build Guide

Backend uses **Python 3.10+ standard library only** (zero third-party runtime packages); frontend is vanilla HTML / CSS / JS.

1. **Clone Repository**:
   ```bash
   git clone https://github.com/KakaWan/POE2_KaKaFilter.git
   cd POE2_KaKaFilter
   ```
2. **Run via Batch Scripts or CLI**:
   | Script / Command | Purpose |
   | :--- | :--- |
   | **`一键更新过滤.bat`** (`python server/app.py update`) | Fetch live prices and regenerate all enabled filter stages without opening the browser. |
   | **`启动卡卡过滤网页服务.bat`** (`python server/app.py launch`) | Launch the local Web UI studio and open your browser. |
   | **`停止网页服务.bat`** (`python server/app.py stop`) | Stop the background Web UI server immediately. |
   | **`build\build.bat`** (requires `pip install pyinstaller`) | Build standalone `dist\卡卡过滤_v<version>\卡卡过滤_<version>.exe`. |
3. **Run Tests**:
   ```powershell
   python -m unittest discover -s build/tests -v
   ```

---

## 🔊 Customizing & Replacing Alert Sounds

Supported formats: `.mp3` (recommended), `.wav`, `.ogg`, `.flac`, `.m4a` (auto-matched cross-format by filename stem, 1–3s crisp clips recommended):

1. **Replace an Existing Item's Voice**: Open `Documents\My Games\Path of Exile 2\WeGameFilters\卡卡过滤\卡卡音效\` and overwrite the target file with the exact same filename (e.g. `神圣石.mp3` or `神圣石.wav`). Keep **"Overwrite existing alert sound files"** unchecked (default) in Settings / Update dialog so future updates keep your custom audio while auto-filling missing files.
2. **Add New Sounds for the Web UI**: Put audio files into a `卡卡音效\` folder next to the project root (or next to `卡卡过滤_0.3.3.exe`), refresh the page, then search, preview, and assign them in any dropdown.
3. **Restore Bundled Sounds**: Temporarily check **"Overwrite existing alert sound files"** and run an update.

---

## 🌐 Data Sources

- **Live Economy**: [poecurrency.top](https://poecurrency.top/) · [POE2 Tablets](http://125.122.32.215:2083/) · [poe.ninja](https://poe.ninja/poe2/economy)
- **Item Catalog**: [RePoE2](https://github.com/repoe-fork/repoe) · [Official CN Trade2 API](https://poe.game.qq.com/api/trade2/data/items) · [Official EN Trade2 API](https://www.pathofexile.com/api/trade2/data/items)

---

## 📜 License

See [LICENSE](./LICENSE) for full terms:
- Free & source-available: free to use, modify, share, and redistribute (original or modified) for **non-commercial, non-profit purposes**, provided attribution and this `LICENSE` file are preserved.
- **Strictly non-commercial**: any commercial use, resale, paid packaging, or monetization requires prior explicit written authorization from the author.
- Provided "AS IS" without warranty of any kind; all consequences arising from use, modification, or distribution are borne solely by the user.
