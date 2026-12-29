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
    <img src="https://img.shields.io/badge/License-Non--Commercial%20%7C%20No%20Redistribution-orange?style=flat-square" alt="License" />
  </p>
</div>

---

> **License Notice**: This project is source-available and free for personal use. Commercial use, paid distribution, unauthorized reposting, and repackaging are strictly prohibited. See [LICENSE](./LICENSE) for full terms.

## ✨ Highlights

- **1-Click Daily Filter Updates**: Tune your colors once, then simply double-click **`一键更新卡卡过滤.exe`** (or `一键更新过滤.bat`) before playing — live market prices are fetched and all enabled `.filter` stages are generated directly into your game directory in seconds.
- **Visual, Hassle-Free Web Customizer**: No filter syntax knowledge required — customize colors with swatch/color-wheel pickers, `0–100` font sizes, light beams, interactive radar minimap icon previews, and in-browser sound previews. Every dropdown supports instant keyword/initial search, and every change auto-saves.
- **Conflict-Free Design**:
  - **Price Tiers** handle styling & sounds only; **Stage Cutoffs** are the sole show/hide authority; **Pinned Items** always win at top priority.
  - **5 Built-In Stages + Up to 10 Custom Stages**: Clone any existing stage as a template with live toggle sync across all rules.
  - **Unified Mixed AND / OR Condition Builder**: Searchable full item & unique catalog across 19 POE2 condition types, auto-compiled into 100% valid POE2 `.filter` blocks.
  - **Per-Rule Reset & Custom Sound Protection**: Move / Reset / Delete any individual rule via `⋯`; updates preserve your custom voices by default while auto-filling missing audio files.
- **Lightweight & Zero Dependencies**: Pure Python standard library backend; closing all browser tabs automatically shuts down the local server in ~6 seconds.

---

## 🖼️ Web UI Preview

### 1. Live Economy & Single-Item Overrides
![Live Economy Table](./assets/preview_market.png)

### 2. Price Tier Colors, Beams, Minimap Icons & Sound Preview
![Price Tiers Customizer](./assets/preview_tiers.png)

### 3. Gear & Base Rules (Mixed AND/OR Conditions, Visual Minimap Picker & Per-Rule Reset)
![Gear & Base Rules](./assets/preview_rules.png)

### 4. Filter Stages & Cutoffs (5 Built-In + Up to 10 Custom Stages)
![Filter Stages & Cutoffs](./assets/preview_stages.png)

---

## 📦 Option 1: Standalone EXE Guide (Recommended, Zero Setup)

Download the pre-built release archive from GitHub **Releases** — no Python installation required:

1. **Extract**: Unzip into any regular folder (e.g. `D:\KaKaFilter\`). Do **not** run directly inside a ZIP archive or `C:\Program Files`, and keep **`卡卡过滤.exe`** and **`一键更新卡卡过滤.exe`** in the same folder so they share `data\`.
2. **Customize (Optional)**: Double-click **`卡卡过滤.exe`** to open the local Web UI. After adjusting colors, item locks, or custom rules, click **Update & Generate**. Closing all browser tabs auto-exits the background server after ~6s (or click **Stop** anytime).
3. **Daily 1-Click Update**: Double-click **`一键更新卡卡过滤.exe`** before launching the game — no need to open the browser.
4. **Backup / Migration**: Copy the sibling **`data\`** folder alongside the EXEs to preserve all settings on a new PC.

---

## 🛠️ Option 2: Source Deployment & Build Guide

Backend uses **Python 3.10+ standard library only** (zero third-party runtime packages); frontend is vanilla HTML / CSS / JS.

1. **Clone Repository**:
   ```bash
   git clone <repo-url>
   cd kaka_filter
   ```
2. **Run via Batch Scripts or CLI**:
   | Script / Command | Purpose |
   | :--- | :--- |
   | **`一键更新过滤.bat`** (`python server/app.py update`) | Fetch live prices and regenerate all enabled filter stages without opening the browser. |
   | **`启动卡卡过滤网页服务.bat`** (`python server/app.py launch`) | Launch the local Web UI studio and open your browser. |
   | **`停止网页服务.bat`** (`python server/app.py stop`) | Stop the background Web UI server immediately. |
   | **`build\build.bat`** (requires `pip install pyinstaller`) | Build standalone `dist\卡卡过滤.exe` and `dist\一键更新卡卡过滤.exe`. |
3. **Run Tests**:
   ```powershell
   python -m unittest discover -s build/tests -v
   ```

---

## 🔊 Customizing & Replacing Alert Sounds

Supported formats: `.mp3` (recommended), `.wav`, `.ogg` (1–3s crisp clips recommended):

1. **Replace an Existing Item's Voice**: Open `Documents\My Games\Path of Exile 2\WeGameFilters\卡卡过滤\卡卡音效\` and overwrite the target file with the exact same filename (e.g. `神圣石.mp3`). Keep **"Overwrite existing alert sound files"** unchecked (default) in Settings / Update dialog so future updates keep your custom audio while auto-filling missing files.
2. **Add New Sounds for the Web UI**: Put audio files into a `卡卡音效\` folder next to the project root (or next to `卡卡过滤.exe`), refresh the page, then search, preview, and assign them in any dropdown.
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
