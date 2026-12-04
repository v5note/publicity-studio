<div align="center">

# Publicity Studio

**Turn any software repository, app, SaaS, or CLI into studio-grade launch videos & social covers — zero video editing required.**

[English](./README.md) · [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Ready-8b5cf6.svg)](./SKILL.md)

</div>

---

**Publicity Studio** (`publicity-studio`) is both a **standalone CLI** and a **ready-to-use AI Agent Skill** (compatible with Antigravity, Claude Code, Cursor, Codex, and any `SKILL.md`-aware agent).

Give it your project's docs, code, and screenshots (or even zero screenshots for pure CLI tools), and it renders **1080p 30fps beat-synced MP4 videos** across **3 distinct visual styles**, **2 aspect ratios (16:9 & 9:16)**, **2 royalty-free 105-BPM original soundtracks**, plus **4:3 & 3:4 platform-standard cover images** using headless Chrome + `ffmpeg`.

---

## Table of Contents

- [1. Prerequisites](#1-prerequisites)
- [2. Installation](#2-installation)
  - [Option A: Install as an Agent Skill via `npx`](#option-a-install-as-an-agent-skill-via-npx)
  - [Option B: One-Prompt Installation via Your AI Agent](#option-b-one-prompt-installation-via-your-ai-agent)
  - [Option C: Manual / Standalone Python CLI Installation](#option-c-manual--standalone-python-cli-installation)
- [3. How to Use After Installation](#3-how-to-use-after-installation)
  - [A. Slash Command / Explicit Skill Invocation](#a-slash-command--explicit-skill-invocation)
  - [B. Natural Language Prompt Triggers (Copy & Paste)](#b-natural-language-prompt-triggers-copy--paste)
  - [C. Direct CLI Usage](#c-direct-cli-usage)
- [4. What Materials to Provide to the Skill](#4-what-materials-to-provide-to-the-skill)
- [5. What Videos & Covers You Get](#5-what-videos--covers-you-get)
  - [3 Visual Styles](#3-visual-styles)
  - [Beat-Synced Storyboard Timeline](#beat-synced-storyboard-timeline)
  - [Output Technical Specs & Example Files](#output-technical-specs--example-files)
- [6. Project Structure & Config Reference](#6-project-structure--config-reference)

---

## 1. Prerequisites

| Dependency | Requirement | Install Example (macOS) |
|---|---|---|
| Python | 3.8+ | Pre-installed or `brew install python` |
| `ffmpeg` & `ffprobe` | Required for video/audio encoding | `brew install ffmpeg` |
| Browser | Google Chrome (or Playwright Chromium) | Chrome installed or `playwright install chromium` |
| Python packages | `playwright`, `numpy` | `pip install playwright numpy` |

Verify everything at any time with:

```bash
publicity-studio check
# or without pip install:
./scripts/publicity-studio.sh check
```

---

## 2. Installation

### Option A: Install as an Agent Skill via `npx`

If you use the standard Skills CLI (`skills.sh`), install `publicity-studio` into your AI agent in one command:

```bash
# Install into the current project
npx skills add v5note/publicity-studio

# Or install globally for all projects
npx skills add v5note/publicity-studio -g
```

> You can also install from a local clone: `npx skills add /path/to/publicity-studio`.

Then ensure Python dependencies and `ffmpeg` are ready:

```bash
pip install playwright numpy
brew install ffmpeg   # macOS (or apt install ffmpeg on Linux)
```

---

### Option B: One-Prompt Installation via Your AI Agent

Copy and paste the following prompt directly into **Antigravity**, **Claude Code**, **Cursor**, or **Codex**:

```text
Please install the `publicity-studio` Agent Skill from https://github.com/v5note/publicity-studio:
1. Clone it to ~/tools/publicity-studio (or install via `npx skills add v5note/publicity-studio -g`).
2. Symlink it into my agent's global skills directory (e.g. ~/.gemini/config/skills/publicity-studio).
3. Install Python dependencies (`playwright`, `numpy`) and verify `ffmpeg` / Chrome by running `scripts/publicity-studio.sh check`.
4. Confirm when `ready: true`.
```

---

### Option C: Manual / Standalone Python CLI Installation

```bash
git clone https://github.com/v5note/publicity-studio.git
cd publicity-studio

# 1. Install the Python package & `publicity-studio` CLI
pip install -e .

# 2. (Optional) Mount as a global Antigravity Skill
ln -sfn "$(pwd)" ~/.gemini/config/skills/publicity-studio

# 3. Verify environment
publicity-studio check
```

---

## 3. How to Use After Installation

Once installed as a Skill, **you don't need to write JSON or edit video timelines by hand**. Just talk to your AI Agent inside any project workspace.

### A. Slash Command / Explicit Skill Invocation

Depending on your agent client, invoke the skill explicitly using:

- **Slash command** (in agents supporting skill slash commands):
  ```text
  /publicity-studio Generate a 24s dark-cinema launch video and 4:3 + 3:4 covers for this project into ./promo
  ```
- **Direct skill mention** (works in all agents):
  ```text
  Use the publicity-studio skill to create a product launch video and Douyin/YouTube covers for this repo.
  ```

### B. Natural Language Prompt Triggers (Copy & Paste)

Because `SKILL.md` registers bilingual trigger keywords (`publicity video`, `promo video`, `product launch video`, `generate cover`, `做个宣传片`, `生成产品宣传视频`, `做一张抖音封面`, etc.), natural prompts automatically activate the skill:

1. **Full launch kit (default recommended)**
   > "Read this repo's README, code, and `images/` screenshots, then generate a 24s landscape + portrait product launch video and 4:3 / 3:4 covers in `./promo`."
2. **Compare all 3 visual styles at once**
   > "Generate 3 different visual styles (`pastel-island`, `dark-cinema`, `kinetic-editorial`) of a 24s launch video for this project so I can pick my favorite."
3. **Compact 24s + Relaxed 48s versions**
   > "Create two promo videos for this app: a punchy 24-second cut and a relaxed 48-second walkthrough, in both 16:9 and 9:16."
4. **Use your own background music**
   > "Make a dark-cinema promo video for this project using `./assets/my-track.mp3` as the background music."
5. **Zero-screenshot CLI / SDK project**
   > "This is a CLI tool with no GUI screenshots. Use terminal slides to showcase the install & core commands in a 24s `kinetic-editorial` promo video."
6. **Covers only**
   > "Generate high-CTR 4:3 landscape (1440×1080) and 3:4 portrait (1080×1440) Douyin/Xiaohongshu covers for this project based on `README.md` and `images/`."

> **Built-in Quality Gate**: When invoked via Agent, the skill automatically renders **covers + 5 keyframe preview stills first**, inspects them visually for text overflow or broken images, and only starts full 30fps MP4 rendering once the layout looks clean.

### C. Direct CLI Usage

```bash
# 1. Check dependencies
publicity-studio check

# 2. Scaffold a starter JSON config
publicity-studio init my-product.json

# 3. Render 4:3 & 3:4 HD covers (styles: xhs-viral | xhs-clean | dark-impact | editorial-bold | all)
publicity-studio cover --config my-product.json --out ./dist --mode both --style xhs-viral

# 4. Preview 5 keyframe stills before full video render
publicity-studio video --config my-product.json --style dark-cinema \
  --stills 1.5,5.0,10.0,18.8,22.0 --out ./dist/preview

# 5. Render a 24s 1080p video with built-in synthwave BGM
publicity-studio video --config my-product.json --style dark-cinema \
  --aspect landscape --duration 24 --bgm synthwave --out ./dist

# 6. Render all 3 styles in one command
publicity-studio video --config my-product.json --style all --aspect landscape --out ./dist

# 7. Render both covers and videos (landscape + portrait)
publicity-studio all --config my-product.json --style kinetic-editorial --aspect both --out ./dist

# 8. Export standalone royalty-free 105-BPM BGM track
publicity-studio bgm --style upbeat --duration 24 --out ./dist/upbeat.wav
```

---

## 4. What Materials to Provide to the Skill

You can give as little as a repository folder — the agent will read your docs and code automatically. Providing clean screenshots makes the result shine:

| Material | Required? | What to Provide | Notes |
|---|---|---|---|
| **Project Docs / Code** | Required (or describe in chat) | `README.md`, release notes, landing page, or a 3-sentence pitch | Agent extracts product name, version, pain points, selling points, platforms, and repo URL. |
| **Product Screenshots** | Recommended (Optional for CLIs) | 1 main light/hero UI shot + 1 dark/secondary shot + 2–6 feature PNG/JPG/WebP shots | High-res (`1920×1080` or Retina) preferred. **No screenshots?** Pure CLI/SDK projects automatically use animated `terminal` slides! |
| **Brand Logo** | Optional | Transparent PNG or SVG | Automatically hidden cleanly if omitted (no broken image icon). |
| **Custom BGM** | Optional | Local `.mp3`, `.wav`, or `.mp4` (extracts audio track) | Auto-loops/trims to exact duration with smooth fade-out. If omitted, uses built-in royalty-free 105-BPM `synthwave` or `upbeat`. |
| **Style / Format Preferences** | Optional | Style (`pastel-island` / `dark-cinema` / `kinetic-editorial` / `all`), aspect (`landscape` / `portrait` / `both`), duration (`24` / `48`), output folder | Defaults to `dark-cinema`, 24s, landscape + 4:3/3:4 covers. |

---

## 5. What Videos & Covers You Get

### 4 Visual Styles

| Style (`--style`) | Visual Language | Default BGM | Best For |
|---|---|---|---|
| **`pastel-island`** | Soft pastel gradient canvas + Dynamic Island animated pill captions + rounded glass UI cards | `upbeat` | Productivity tools, desktop apps, indie products |
| **`dark-cinema`** | Deep dark ambient glow + 3D perspective stage + Apple/keynote launch film aesthetic | `synthwave` | AI products, dev tools, cloud/infra, open-source flagship releases |
| **`kinetic-editorial`** | Warm archival paper grid + Swiss bold-color Bento cards + punchy magazine typography | `upbeat` | Design tools, SaaS, creative apps, modern tech brands |
| **`clean-workflow`** | Studio-white canvas + typewriter reveal + overview-to-detail zoom cards + top Stepper + auto-fade callouts + focus zoom / cursor / UI SFX | `groove` | AI agents, B2B SaaS, workflow & developer platform demos |

### Beat-Synced Storyboard Timeline

All styles lock to an exact **105-BPM beat grid** (automatically scaled when `duration` is 48s or custom):

1. **`0.00s – 3.43s` · Hook**: Introduces 3–6 relatable pain-point cards that collapse into your solution on the first drop.
2. **`3.43s – 18.60s` · Feature Showcase**: Cycles through your screenshot & terminal slides, switching precisely on musical bars with smooth parallax/zoom motion.
3. **`18.60s – 21.30s` · Rapid Flash**: 4 high-impact rhythmic flash words synchronized to drum hits.
4. **`21.30s – 24.00s` · Brand Finale**: Logo, product name, tagline, URL, supported platforms, and gentle audio fade-out.

### Output Technical Specs & Example Files

- **Video**: MP4 (`libx264`, CRF 16, `yuv420p`, BT.709 color profile, `+faststart`), **30 fps**, `1920×1080` (16:9 landscape) or `1080×1920` (9:16 portrait)
- **Audio**: AAC **48 kHz stereo**, 192 kbps, mastered to **-14 LUFS** commercial loudness (original royalty-free `synthwave` in F#m or `upbeat` in C major, or your custom track)
- **Covers**: Crisp HD PNGs compliant with Douyin & Xiaohongshu guidelines (3:4–4:3 aspect ratios, zero black bars, non-overlapping safe-zone layout, 4 styles: `xhs-viral`, `xhs-clean`, `dark-impact`, `editorial-bold`):
  - Landscape 4:3: `1440×1080`
  - Portrait 3:4: `1080×1440`
  - Square 1:1 (optional `--mode square`): `1080×1080`

Example output directory after running `all`:

```text
dist/
├── my-app-cover-landscape.png                  # 1440×1080 (4:3)
├── my-app-cover-portrait.png                   # 1080×1440 (3:4)
├── my-app-24s-dark-cinema-landscape-synthwave.mp4   # 1920×1080, 24s, 30fps
└── my-app-24s-dark-cinema-portrait-synthwave.mp4    # 1080×1920, 24s, 30fps
```

---

## 6. Project Structure & Config Reference

```text
publicity-studio/
├── SKILL.md                    # Agent Skill instructions & workflow
├── README.md                   # English documentation
├── README.zh-CN.md             # Chinese documentation
├── pyproject.toml              # Python package & CLI definition
├── LICENSE                     # MIT License
├── publicity_studio/           # Core Python package
│   ├── cli.py                  # CLI commands (check / init / cover / video / bgm / all)
│   ├── bgm.py                  # Pure-NumPy 105-BPM royalty-free BGM synthesizer
│   └── templates/
│       ├── cover.html          # 4:3 & 3:4 cover template
│       └── video.html          # 3-style × 16:9/9:16 video rendering engine
├── scripts/
│   └── publicity-studio.sh     # Zero-install launcher (symlink-safe)
├── references/
│   └── config-schema.md        # Full JSON config schema & timeline spec
└── examples/
    └── demo-product.json       # Ready-to-run example config
```

- Full JSON configuration schema: [references/config-schema.md](./references/config-schema.md)
- Example configuration: [examples/demo-product.json](./examples/demo-product.json)

## License

MIT
