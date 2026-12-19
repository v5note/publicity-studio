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

Give it your project's docs, code, and screenshots (or even zero screenshots for pure CLI tools), and it renders **1080p 30fps MP4 videos** across **5 distinct visual styles**, **2 aspect ratios (16:9 & 9:16)**, **4 royalty-free original soundtracks**, **AI voiceover narration with bilingual frosted subtitles & automatic BGM ducking**, an **interactive pre-render style picker**, plus **4:3 & 3:4 platform-standard cover images** using headless Chrome + `ffmpeg`.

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
  - [C. Direct CLI Usage & Interactive Style Picker](#c-direct-cli-usage--interactive-style-picker)
- [4. What Materials to Provide to the Skill](#4-what-materials-to-provide-to-the-skill)
- [5. What Videos & Covers You Get](#5-what-videos--covers-you-get)
  - [5 Visual Styles](#5-visual-styles)
  - [AI Voiceover, Bilingual Subtitles & Auto BGM Ducking](#ai-voiceover-bilingual-subtitles--auto-bgm-ducking)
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
| Python packages | `playwright`, `numpy` (optional `edge-tts`) | `pip install playwright numpy edge-tts` |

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
   > "Read this repo's README, code, and `images/` screenshots, then generate a landscape + portrait product launch video and 4:3 / 3:4 covers in `./promo`."
2. **Dawn Keynote style + AI Voiceover + Bilingual Subtitles**
   > "Use the `dawn-keynote` style to create a flagship launch film with Chinese voiceover narration, bilingual frosted subtitles, dark chapter cards, and a KPI stats outro."
3. **Interactive style selection before rendering**
   > "Show me the 5 available video styles and voiceover options first so I can pick one before rendering."
4. **Compare all 5 visual styles at once**
   > "Generate all 5 visual styles (`--style all`) of a launch video for this project so I can pick my favorite."
5. **Compact 24s + Relaxed 48s versions**
   > "Create two promo videos for this app: a punchy 24-second cut and a relaxed 48-second walkthrough, in both 16:9 and 9:16."
6. **Use your own background music or pre-recorded voiceover**
   > "Make a dark-cinema promo video for this project using `./assets/my-track.mp3` as the background music."
7. **Zero-screenshot CLI / SDK project**
   > "This is a CLI tool with no GUI screenshots. Use terminal slides to showcase the install & core commands in a 24s `kinetic-editorial` promo video."
8. **Covers only**
   > "Generate high-CTR 4:3 landscape (1440×1080) and 3:4 portrait (1080×1440) Douyin/Xiaohongshu covers for this project based on `README.md` and `images/`."

> **Interactive Selection & Built-in Quality Gate**: When invoked via Agent, the skill can present an interactive style & voiceover picker before rendering, then renders **covers + keyframe preview stills first** to inspect visually before starting full 30fps MP4 rendering.

### C. Direct CLI Usage & Interactive Style Picker

```bash
# 1. Check dependencies (including optional edge-tts neural voiceover)
publicity-studio check

# 2. List all 5 built-in visual styles & recommended voiceover voices
publicity-studio styles
publicity-studio voices

# 3. Scaffold a starter JSON config
publicity-studio init my-product.json

# 4. Interactive pre-render wizard (choose style, aspect, voiceover/voice, and BGM before rendering)
#    Tip: omitting --style in an interactive TTY also launches this wizard; pass -y/--yes to skip.
publicity-studio video --config examples/dawn-keynote-demo.json -i --out ./dist

# 5. Render Dawn Keynote style with AI voiceover, bilingual subtitles & ambient dawn BGM
publicity-studio video --config examples/dawn-keynote-demo.json \
  --style dawn-keynote --voiceover --voice zh-CN-YunxiNeural --out ./dist

# 6. Render 4:3 & 3:4 HD covers (styles: xhs-viral | xhs-clean | dark-impact | editorial-bold | all)
publicity-studio cover --config my-product.json --out ./dist --mode both --style xhs-viral

# 7. Preview keyframe stills (including bilingual subtitles) before full video render
publicity-studio video --config examples/dawn-keynote-demo.json --style dawn-keynote \
  --stills 2.0,6.5,14.0,17.5,25.0,29.5 --out ./dist/preview

# 8. Render a 24s 1080p video with built-in synthwave BGM
publicity-studio video --config my-product.json --style dark-cinema \
  --aspect landscape --duration 24 --bgm synthwave --out ./dist

# 9. Render all 5 styles in one command
publicity-studio video --config my-product.json --style all --aspect landscape --out ./dist

# 10. Render both covers and videos (landscape + portrait; also supports -i and --voiceover)
publicity-studio all --config my-product.json --style kinetic-editorial --aspect both --out ./dist

# 11. Export standalone royalty-free BGM track (dawn | groove | synthwave | upbeat)
publicity-studio bgm --style dawn --duration 24 --out ./dist/dawn.wav
```

---

## 4. What Materials to Provide to the Skill

You can give as little as a repository folder — the agent will read your docs and code automatically. Providing clean screenshots makes the result shine:

| Material | Required? | What to Provide | Notes |
|---|---|---|---|
| **Project Docs / Code** | Required (or describe in chat) | `README.md`, release notes, landing page, or a 3-sentence pitch | Agent extracts product name, version, pain points, selling points, platforms, and repo URL. |
| **Product Screenshots** | Recommended (Optional for CLIs) | 1 main light/hero UI shot + 1 dark/secondary shot + 2–6 feature PNG/JPG/WebP shots | High-res (`1920×1080` or Retina) preferred. **No screenshots?** Pure CLI/SDK projects automatically use animated `terminal` slides! |
| **Brand Logo** | Optional | Transparent PNG or SVG | Automatically hidden cleanly if omitted (no broken image icon). |
| **Custom BGM / Voiceover** | Optional | Local `.mp3`, `.wav`, `.m4a`, or `.mp4` | BGM auto-loops/trims with smooth fade-out; defaults to built-in `dawn`, `groove`, `synthwave`, or `upbeat`. Voiceover supports `edge-tts`, offline macOS `say`, or pre-recorded audio. |
| **Style / Format Preferences** | Optional | Style (5 choices or `all`), aspect (`landscape` / `portrait` / `both`), voiceover & voice, duration (`24` / `48` / `autoTiming`) | Use `-i` in CLI to pick interactively before rendering. |

---

## 5. What Videos & Covers You Get

### 5 Visual Styles

| Style (`--style`) | Visual Language | Default BGM | Best For |
|---|---|---|---|
| **`dawn-keynote`** | Light alabaster & deep obsidian contrast + warm amber dawn horizon glow + `NEW #1` dark chapter cards + dark split-deck theater + poetic statement + orange KPI stats outro + bilingual frosted subtitles | `dawn` | Flagship product launches, design systems, narrated keynote films |
| **`clean-workflow`** | Studio-white canvas + typewriter reveal + overview-to-detail zoom cards + top Stepper + auto-fade callouts + focus zoom / cursor / UI SFX | `groove` | AI agents, B2B SaaS, workflow & developer platform demos |
| **`dark-cinema`** | Deep dark ambient glow + 3D perspective stage + Apple/keynote launch film aesthetic | `synthwave` | AI products, dev tools, cloud/infra, open-source flagship releases |
| **`pastel-island`** | Soft pastel gradient canvas + Dynamic Island animated pill captions + rounded glass UI cards | `upbeat` | Productivity tools, desktop apps, indie products |
| **`kinetic-editorial`** | Warm archival paper grid + Swiss bold-color Bento cards + punchy magazine typography | `upbeat` | Design tools, SaaS, creative apps, modern tech brands |

### AI Voiceover, Bilingual Subtitles & Auto BGM Ducking

All 5 styles support synchronized narration & subtitles via `video.voiceover` + per-scene `narration` / `narrationEn` (or CLI `--voiceover`):

- **Neural TTS & Offline Fallback**: Uses free Microsoft Neural TTS (`edge-tts`) by default (recommended voices: `zh-CN-YunxiNeural`, `zh-CN-XiaoxiaoNeural`, `zh-CN-YunjianNeural`, `en-US-AndrewNeural`, `en-US-AvaNeural`; run `publicity-studio voices` to list all), automatically falls back to macOS `say` when offline, and also accepts pre-recorded WAV/MP3/M4A clips.
- **Auto-Timing (`autoTiming`)**: Measures every synthesized clip's exact duration and fits each scene cleanly so speech is never truncated.
- **Bilingual Frosted Subtitle Pill**: Anchored in the bottom safe area with frame-accurate Chinese + English dual-line captions.
- **Smooth BGM Ducking**: Automatically ducks background music (`-14 dB` default) while speaking and swells gently back up during pauses and outro, with speech normalized to `-16 LUFS`.

### Beat-Synced Storyboard Timeline

Without voiceover, styles lock to an exact **105-BPM beat grid** (automatically scaled for 48s or custom durations; with `voiceover.autoTiming`, scene durations adapt seamlessly to the narration):

1. **`0.00s – 3.43s` · Hook**: Introduces 3–6 relatable pain-point cards that collapse into your solution on the first drop.
2. **`3.43s – 18.60s` · Feature Showcase**: Cycles through your screenshot & terminal slides, switching precisely on musical bars with smooth parallax/zoom motion.
3. **`18.60s – 21.30s` · Rapid Flash**: 4 high-impact rhythmic flash words synchronized to drum hits.
4. **`21.30s – 24.00s` · Brand Finale**: Logo, product name, tagline, URL, supported platforms, and gentle audio fade-out.

### Output Technical Specs & Example Files

- **Video**: MP4 (`libx264`, CRF 16, `yuv420p`, BT.709 color profile, `+faststart`), **30 fps**, `1920×1080` (16:9 landscape) or `1080×1920` (9:16 portrait)
- **Audio**: AAC **48 kHz stereo**, 192 kbps, mastered to **-14 LUFS** commercial loudness (4 original royalty-free tracks: `dawn`, `groove`, `synthwave`, `upbeat`, plus optional AI voiceover mixing with automatic BGM ducking)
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
│   ├── cli.py                  # CLI commands (check / styles / voices / init / cover / video / bgm / all) & interactive wizard
│   ├── bgm.py                  # Pure-NumPy 105-BPM royalty-free BGM (dawn/groove/synthwave/upbeat) & UI SFX synthesizer
│   ├── voiceover.py            # AI voiceover synthesis (edge-tts / macOS say / custom audio), timing sync & BGM ducking
│   └── templates/
│       ├── cover.html          # 4:3, 3:4 & 1:1 HD cover template
│       └── video.html          # 5-style × 16:9/9:16 + bilingual subtitle video rendering engine
├── scripts/
│   └── publicity-studio.sh     # Zero-install launcher (symlink-safe)
├── references/
│   ├── config-schema.md        # Full JSON config schema, voiceover spec & timeline guide
│   └── xiaohongshu-compliance.md # Multi-platform & Xiaohongshu publishing compliance rules
└── examples/
    ├── demo-product.json       # Ready-to-run general example config
    └── dawn-keynote-demo.json  # Dawn Keynote + AI voiceover + bilingual subtitles example
```

- Full JSON configuration schema: [references/config-schema.md](./references/config-schema.md)
- General example configuration: [examples/demo-product.json](./examples/demo-product.json)
- Dawn Keynote + voiceover example: [examples/dawn-keynote-demo.json](./examples/dawn-keynote-demo.json)

## License

MIT
