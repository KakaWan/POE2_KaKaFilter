<div align="center">
  <img src="./assets/logo.svg" alt="KaKa Filter Logo" width="112" height="112" />
  <h1>KaKa Filter · 卡卡过滤</h1>
  <p><strong>Live-Economy Dynamic Loot Filter Studio for Path of Exile 2 (CN Server)</strong></p>

  <p>
    <a href="./README.md">简体中文</a> &nbsp;|&nbsp; <a href="./README_EN.md"><strong>English</strong></a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/POE2-CN%20Live%20Economy-e5b84b?style=flat-square" alt="POE2 CN" />
    <img src="https://img.shields.io/badge/Platform-Windows-0078d4?style=flat-square" alt="Windows" />
    <img src="https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-3776ab?style=flat-square" alt="Zero Dependencies" />
    <img src="https://img.shields.io/badge/License-Non--Commercial%20%7C%20No%20Redistribution-orange?style=flat-square" alt="License" />
  </p>
</div>

---

> **License Notice**: This project is source-available and free for personal use. Commercial use, paid distribution, unauthorized reposting, and repackaging are strictly prohibited. See [LICENSE](./LICENSE) for full terms.

## ✨ Key Features

- **Live CN Market Pricing & Tier Styling**: Integrates `poecurrency.top`, the CN POE2 Tablet/Affix market, and `poe.ninja` fallback to automatically style currency, materials, and tablets across 8 value-graded color tiers (switchable between Divine / Chaos / Exalted units).
- **Conflict-Free Architecture**:
  - **Price Tiers** control visual & audio styling ONLY (colors, `0–100` font size, beams, minimap icons, alert sounds).
  - **Stage Cutoffs** are the sole authority for hiding items below a price threshold per stage.
  - Strict 4-layer priority emission (`Pinned Items > Fixed Rules > Detached Stage Rules > Stack Rules > Dynamic Price Tiers > Base Gear Rules`) guarantees zero rule conflicts.
- **5 Built-In Stages + Up to 10 Custom Stages**: Ships with Campaign, Endgame, Late, Speed, and Magic Find (`[1]`–`[5]`), plus custom stage creation cloned from any existing stage with real-time toggle sync across the entire UI.
- **Unified Mixed AND / OR Condition Builder**: Searchable 4-source verified CN catalog (**2,900+ base items** & **500+ uniques**, supporting Chinese, Pinyin initials, and English) with 19 POE2 condition types and mixed `AND` / `OR` rows that automatically compile into 100% valid POE2 `.filter` blocks.
- **Visual Minimap Icon Picker & Single-Rule Reset**: Interactive dark radar preview for all 4 sizes × 11 colors × 12 shapes; per-rule `⋯ → Move / Reset (single rule only) / Delete` plus bulk editing with two-step confirmation.
- **Custom Sound Protection**: Updates preserve your customized sound files by default and only auto-fill missing audio files; opt-in overwrite toggle is synced between Settings and the Update confirmation modal.
- **Zero-Dependency Standalone EXEs**: Built on Python standard library only; packages cleanly into single-file Windows executables via `build\build.bat`. Closing all browser tabs automatically shuts down the local server after ~6 seconds.

---

## 📦 Quick Start

### Option A: Standalone EXEs (Recommended)
Extract both EXEs from `dist\` into the **same regular folder** (do not run directly inside a ZIP archive or `C:\Program Files`):
- **`卡卡过滤.exe`** — Launches the local Web UI studio without a console window (auto-exits ~6s after closing all tabs or after 30 min idle).
- **`一键更新卡卡过滤.exe`** — One-click console updater to fetch live prices and regenerate all enabled stage `.filter` files.

### Option B: Source Scripts & Building EXEs
| Script | Purpose |
| :--- | :--- |
| **`一键更新过滤.bat`** | Fetch live prices and regenerate all enabled filter stages without opening the browser. |
| **`启动卡卡过滤网页服务.bat`** | Start the local Web UI server and open your browser. |
| **`停止网页服务.bat`** (or `卡卡过滤.exe stop`) | Stop the background Web UI server immediately. |
| **`build\build.bat`** | Build `dist\卡卡过滤.exe` and `dist\一键更新卡卡过滤.exe` from source (requires `pyinstaller`). |

Default output directory: `Documents\My Games\Path of Exile 2\WeGameFilters\卡卡过滤\` (sibling `卡卡音效\` folder synced automatically with clean relative paths).

---

## 🔊 Customizing & Replacing Alert Sounds

Supported formats: `.mp3` (recommended), `.wav`, `.ogg` (1–3s crisp clips recommended):

1. **Replace an Existing Item's Voice**
   - Open `Documents\My Games\Path of Exile 2\WeGameFilters\卡卡过滤\卡卡音效\`.
   - Replace the target file using the exact same filename (e.g., `神圣石.mp3`).
   - Keep **"Overwrite existing alert sound files when updating & generating"** **unchecked** (default) in Settings / Update confirmation modal — future updates will preserve your custom audio while auto-filling any missing files.
2. **Add Brand-New Sound Files to the UI**
   - Place new audio files into the `卡卡音效\` folder next to the project root (or next to `卡卡过滤.exe`), refresh the page, and select/preview them from any sound dropdown.
3. **Restore Bundled Sounds**
   - Temporarily check **"Overwrite existing alert sound files"** in Settings or the Update confirmation modal and run an update.

---

## 🌐 Data Sources

- **Live Economy**: [poecurrency.top](https://poecurrency.top/), [POE2 Tablets](http://125.122.32.215:2083/), [poe.ninja](https://poe.ninja/poe2/economy)
- **CN Item Catalog (4-source cross-validated, zero CC BY-NC-SA wiki data)**: [RePoE2 (MIT)](https://github.com/repoe-fork/repoe), Official CN Trade2 API, Official EN Trade2 API, and live CN market calibration.

---

## 🧪 Development & Testing

```powershell
# Run full automated test suite
python -m unittest discover -s tests -v

# Build standalone Windows EXEs into dist\
build\build.bat
```

---

## 📜 License

See [LICENSE](./LICENSE) for full terms:
- Free & source-available for personal use; **strictly non-commercial, no paid distribution, no unauthorized reposting or repackaging**.
- Provided "AS IS" without warranty of any kind; prior explicit written authorization from the author is required for commercial use, redistribution, or public distribution of modified versions.
