<div align="center">

# Publicity Studio

**零剪辑、配置驱动的产品宣传片与抖音标准封面图生成工坊——既是独立 CLI 工具，也是即装即用的 AI Agent Skill。**

[English](./README.md) · [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Ready-8b5cf6.svg)](./SKILL.md)

</div>

---

**Publicity Studio**（`publicity-studio`）将任意软件、App、SaaS、CLI 或开源项目的文档、代码与界面截图，全自动渲染为**可直接发布的产品宣传视频**（1080p 30fps MP4）与**抖音/B站/小红书/YouTube 标准封面图**（4:3 横图 + 3:4 竖图）。

内置 **5 套截然不同的视觉风格** × **横竖双画幅（16:9 / 9:16）** × **4 首无版权原创配乐** × **AI 口播配音与双语毛玻璃字幕（BGM 自动闪避）** × **生成前交互式风格选择器**，基于无头 Chrome + `ffmpeg` 渲染，兼容 **Antigravity、Claude Code、Cursor、Codex** 等主流 AI Agent。

---

## 目录

- [1. 环境要求](#1-环境要求)
- [2. 安装方式](#2-安装方式)
  - [方式一：`npx` 一键安装 Skill（推荐）](#方式一npx-一键安装-skill推荐)
  - [方式二：AI Agent 提示词一句话安装](#方式二ai-agent-提示词一句话安装)
  - [方式三：手动安装 / 独立 Python CLI 安装](#方式三手动安装--独立-python-cli-安装)
- [3. 安装完成后如何调用](#3-安装完成后如何调用)
  - [A. 斜杠命令 / 显式指名调用](#a-斜杠命令--显式指名调用)
  - [B. 自然语言提示词自动触发（直接复制可用）](#b-自然语言提示词自动触发直接复制可用)
  - [C. 独立 CLI 命令行调用与交互式选风格](#c-独立-cli-命令行调用与交互式选风格)
- [4. 需要提供给 Skill 什么素材](#4-需要提供给-skill-什么素材)
- [5. 会产出什么样的视频与封面](#5-会产出什么样的视频与封面)
  - [5 套视觉风格对比](#5-套视觉风格对比)
  - [AI 口播配音、双语字幕与 BGM 自动闪避](#ai-口播配音双语字幕与-bgm-自动闪避)
  - [105-BPM 卡点分镜时间轴](#105-bpm-卡点分镜时间轴)
  - [成品规格与产出文件示例](#成品规格与产出文件示例)
- [6. 目录结构与配置规范](#6-目录结构与配置规范)

---

## 1. 环境要求

| 依赖项 | 说明 | 安装示例（macOS） |
|---|---|---|
| Python | 3.8 及以上 | 系统自带或 `brew install python` |
| `ffmpeg` & `ffprobe` | 负责视频编码、音画混流与响度母带处理 | `brew install ffmpeg` |
| 浏览器 | Google Chrome（或 Playwright 内置 Chromium） | 已安装 Chrome 或 `playwright install chromium` |
| Python 依赖 | `playwright`、`numpy`（可选 `edge-tts`） | `pip install playwright numpy edge-tts` |

安装完成后可随时一键自检环境：

```bash
publicity-studio check
# 未执行 pip install 时也可直接运行内置脚本：
./scripts/publicity-studio.sh check
```

---

## 2. 安装方式

### 方式一：`npx` 一键安装 Skill（推荐）

使用标准 Skills CLI（`skills.sh`），一条命令即可把 `publicity-studio` 安装到你的 AI Agent 中：

```bash
# 安装到当前项目
npx skills add v5note/publicity-studio

# 或全局安装（所有项目可用）
npx skills add v5note/publicity-studio -g
```

> 若已下载到本地，也可直接传入本地路径：`npx skills add /path/to/publicity-studio`。

随后确认本地 Python 依赖与 `ffmpeg` 已就绪：

```bash
pip install playwright numpy
brew install ffmpeg   # macOS（Linux 使用 apt install ffmpeg）
```

---

### 方式二：AI Agent 提示词一句话安装

直接把下面这段提示词复制发给 **Antigravity / Claude Code / Cursor / Codex**，让 Agent 全自动完成克隆、依赖安装、全局 Skill 挂载与环境验收：

```text
请帮我安装 publicity-studio 这个 Agent Skill（仓库地址：https://github.com/v5note/publicity-studio）：
1. 克隆到本地 ~/tools/publicity-studio（或用 npx skills add v5note/publicity-studio -g 安装）。
2. 将它软链接到我的全局 Skills 目录（例如 ~/.gemini/config/skills/publicity-studio）。
3. 检查并安装 Python 依赖（playwright、numpy）与 ffmpeg，然后运行 scripts/publicity-studio.sh check 确认 ready 为 true。
```

---

### 方式三：手动安装 / 独立 Python CLI 安装

如果你想在终端直接运行 `publicity-studio` 命令，或手动挂载给 Antigravity：

```bash
git clone https://github.com/v5note/publicity-studio.git
cd publicity-studio

# 1. 安装 Python 包并注册 publicity-studio 命令
pip install -e .

# 2. （可选）挂载为 Antigravity 全局 Skill
ln -sfn "$(pwd)" ~/.gemini/config/skills/publicity-studio

# 3. 环境自检
publicity-studio check
```

---

## 3. 安装完成后如何调用

装好 Skill 之后，**你不需要自己手写 JSON，也不需要打开剪映/PR**，直接在你的任意项目目录里向 AI Agent 提需求即可。

### A. 斜杠命令 / 显式指名调用

- **斜杠命令触发**（支持 Skill `/` 命令的 Agent 客户端）：
  ```text
  /publicity-studio 读取当前项目的文档和 images/ 截图，生成 24 秒深色电影风宣传片和横竖屏抖音封面，放到 promo/ 目录
  ```
- **显式点名调用**（所有 Agent 通用）：
  ```text
  请使用 publicity-studio skill，为当前项目生成一套产品宣传视频和封面图。
  ```

### B. 自然语言提示词自动触发（直接复制可用）

`SKILL.md` 已注册完整的中英文触发词（如「做个宣传片」「生成产品宣传视频」「出横屏/竖屏视频」「做一张抖音封面」「promo video」「product launch video」等），直接用自然语言提问即可自动触发：

1. **一键全套出片（最常用）**
   > 「参考当前项目的 README、代码和 `images/` 里的截图，帮我做一套产品宣传片（横屏 + 竖屏）以及抖音 4:3 和 3:4 封面图，输出到 `promo/` 目录。」
2. **破晓发布会风 + AI 口播配音 + 双语毛玻璃字幕（推荐旗舰发布）**
   > 「用 `dawn-keynote` 破晓发布会风为项目做一条带中文口播配音和双语毛玻璃字幕的产品发布片，明暗交替展示核心模块，片尾放核心数据落版。」
3. **生成前先交互式选风格**
   > 「先列出 5 套视频风格和口播选项让我选，确认后再开始渲染。」
4. **一次出多套不同风格做对比**
   > 「用 5 种不同视觉风格（`--style all`）各出一版横屏宣传片，让我挑最合适的一版。」
5. **同时出 24 秒紧凑版 + 48 秒舒缓版**
   > 「给这个产品出两款宣传视频：一个 24 秒快节奏紧凑版，一个 48 秒舒缓演示版，横竖屏都要。」
6. **指定自己的背景音乐或预录口播**
   > 「用深色科技电影风给项目做个 24 秒宣传片，背景音乐用 `./assets/bgm.mp3`。」
7. **纯 CLI / SDK 项目（没有界面截图也能做）**
   > 「这是一个纯命令行工具，没有 UI 截图。请用终端命令动画卡片，帮我做一版 24 秒瑞士撞色杂志风的宣传片。」
8. **只做封面图**
   > 「根据 `README.md` 和 `images/` 主界面截图，帮我做一张 1440×1080 横屏封面（4:3）和一张 1080×1440 竖屏小红书爆款封面（3:4）。」

> **内置交互选型 & 视觉质检闭环**：通过 Agent 调用时，可先以交互式选项让用户选择风格、画幅与口播配音；随后渲染**封面图 + 关键帧静帧**并自动读图检查（确认无裂图、无文字溢出、无遮挡），确认版式完美后才启动 30fps 完整视频渲染。

### C. 独立 CLI 命令行调用与交互式选风格

```bash
# 1. 环境自检（含 edge-tts 口播依赖检测）
publicity-studio check

# 2. 查看内置全部 5 套视觉风格与推荐口播音色
publicity-studio styles
publicity-studio voices

# 3. 生成一份空白产品配置模板
publicity-studio init my-product.json

# 4. 交互式渲染向导（生成前依次选择风格 / 画幅 / 口播音色 / BGM 并确认）
#    提示：在交互终端中省略 --style 也会自动弹出该向导；传 --yes/-y 可跳过交互
publicity-studio video --config examples/dawn-keynote-demo.json -i --out ./dist

# 5. 直接渲染「破晓发布会风 + AI 口播配音 + 双语毛玻璃字幕 + dawn 配乐」
publicity-studio video --config examples/dawn-keynote-demo.json \
  --style dawn-keynote --voiceover --voice zh-CN-YunxiNeural --out ./dist

# 6. 仅渲染 4:3 横屏 + 3:4 竖屏高清封面图（支持 xhs-viral / xhs-clean / dark-impact / editorial-bold / all）
publicity-studio cover --config my-product.json --out ./dist --mode both --style xhs-viral

# 7. 抽取关键帧静帧快速检查构图、文案与字幕
publicity-studio video --config examples/dawn-keynote-demo.json --style dawn-keynote \
  --stills 2.0,6.5,14.0,17.5,25.0,29.5 --out ./dist/preview

# 8. 渲染 24 秒 1080p 深色科技风横屏宣传片（配内置 synthwave 电子乐）
publicity-studio video --config my-product.json --style dark-cinema \
  --aspect landscape --duration 24 --bgm synthwave --out ./dist

# 9. 一次性输出全部 5 套视觉风格
publicity-studio video --config my-product.json --style all --aspect landscape --out ./dist

# 10. 一键产出封面 + 横竖屏双版视频（同样支持 -i 交互式选型与 --voiceover）
publicity-studio all --config my-product.json --style kinetic-editorial --aspect both --out ./dist

# 11. 单独导出无版权原创配乐（dawn / groove / synthwave / upbeat）
publicity-studio bgm --style dawn --duration 24 --out ./dist/dawn.wav
```

---

## 4. 需要提供给 Skill 什么素材

你只需要在项目工作区里唤起 Skill，Agent 会自动扫描文档和代码；如果能补充高质量截图，成品会更具发布会质感：

| 素材类型 | 是否必需 | 建议提供的内容 | 说明 |
|---|---|---|---|
| **项目文档 / 代码** | 必需（或在对话中口述卖点） | `README.md`、Release Notes、官网或几句话介绍 | Agent 自动提炼产品名、版本号、用户痛点、核心卖点、支持平台与仓库链接。 |
| **产品界面截图** | 推荐（CLI 项目可省略） | 1 张浅色/主界面图 + 1 张深色/辅视图 + 2–6 张核心功能截图（PNG/JPG/WebP） | 建议 1080p 或 Retina 高清图。**没有 UI 截图？** 纯 CLI/SDK 项目会自动使用带语法高亮的 `terminal` 终端打字动画卡片出片。 |
| **品牌 Logo** | 可选 | 透明底 PNG 或 SVG | 不提供时模板会自动优雅隐藏 Logo 位，不会出现裂图。 |
| **自定义背景音乐 / 口播** | 可选 | 本地 `.mp3`、`.wav`、`.m4a` 或 `.mp4` | BGM 自动循环/裁剪并淡出，不提供时使用内置 4 首原创曲（`dawn` / `groove` / `synthwave` / `upbeat`）；口播支持 `edge-tts` AI 合成、macOS 离线 `say` 或导入预录人声。 |
| **风格与规格偏好** | 可选 | 风格（5 选 1 或 `all`）、画幅（横/竖/双版）、口播开关与音色、时长（24s/48s 或 `autoTiming`） | CLI 可通过 `-i` 在渲染前交互式选择；不指定时默认使用配置风格 + 4:3/3:4 封面图。 |

---

## 5. 会产出什么样的视频与封面

### 5 套视觉风格对比

| 风格 (`--style`) | 画面风格与动效语言 | 默认配乐 | 适用产品 |
|---|---|---|---|
| **`dawn-keynote`** | **破晓发布会风**：暖米白与深邃黑明暗交替 + 底部暖橙地平线光晕 + `NEW #1` 暗黑章节过场卡 + 左标右窗暗黑剧场 + 全屏天光宣言 + 橙色数据落版片尾 + 双语毛玻璃口播字幕 | `dawn` | 旗舰产品发布片、设计系统/UI 库、需要口播解说的高级感产品片 |
| **`clean-workflow`** | **极简白工作流风**：极简白画布 + 打字机开场 + 四步总览卡片钻取转场 + 顶部 Stepper + 自动隐退解说卡 + 局部推镜/拟真光标/UI 微音效 | `groove` | AI Agent、B 端 SaaS、研发平台与端到端工作流演示 |
| **`dark-cinema`** | **深色科技电影风**：深色科技光晕 + 3D 透视景深舞台 + 苹果发布会级暗调质感 | `synthwave` | AI 产品、开发者工具、云原生/安全、硬核开源项目 |
| **`pastel-island`** | **柔和灵动岛风**：柔和渐变底色 + 顶部灵动岛动态胶囊字幕 + 大圆角玻璃质感截屏卡片 | `upbeat` | 效率工具、桌面应用、独立开发产品、轻量软件 |
| **`kinetic-editorial`** | **瑞士撞色杂志风**：暖米白纸感网格 + 瑞士撞色 Bento 信息卡片 + 杂志级大字排版 | `upbeat` | 设计工具、SaaS、内容创作产品、年轻化品牌 |

### AI 口播配音、双语字幕与 BGM 自动闪避

所有 5 套风格均支持一键开启口播与字幕（在 JSON 中配置 `video.voiceover` 与各段 `narration` / `narrationEn`，或 CLI 传入 `--voiceover`）：

- **多引擎合成与离线兜底**：默认使用免费的微软神经网络语音 **`edge-tts`**（推荐音色：`zh-CN-YunxiNeural` 沉稳男声、`zh-CN-XiaoxiaoNeural` 自然女声、`zh-CN-YunjianNeural` 磁性男声、`zh-CN-XiaoyiNeural` 轻快女声，运行 `publicity-studio voices` 查看完整列表），离线时自动回退至 macOS 本地 `say`，也支持按片段或整条导入预录人声。
- **声画自动对齐（`autoTiming`）**：自动测量每段口播实际时长并弹性适配对应画面停留时间，确保每句旁白从容说完不被截断。
- **双语毛玻璃字幕胶囊**：固定在底部安全区，同步显示中文主字幕与英文译文副字幕，帧级精准卡点。
- **BGM 自动闪避（Ducking）**：说话时自动将背景音乐平滑压低（默认 `-14 dB`），停顿与片尾柔和回升，口播人声经 `-16 LUFS` 响度标准化清晰透亮。

### 105-BPM 卡点分镜时间轴

无口播模式下，各风格严格对齐 **105-BPM 音乐节拍**（当设为 `48s` 等其他时长时自动等比拉伸；开启口播且启用 `autoTiming` 时自动按口播节奏编排）：

1. **`0.00s – 3.43s` · Hook 痛点开场**：3–6 张痛点卡片依次入场，在首个重拍处瞬间收拢抛出你的产品方案。
2. **`3.43s – 18.60s` · 核心功能轮播**：界面截图与终端卡片按乐句小节精准切换，配合丝滑缓动缩放与透视运镜。
3. **`18.60s – 21.30s` · 节奏闪切爆发**：4 个高记忆点短词精准踩在鼓点上高速快切，拉满情绪张力。
4. **`21.30s – 24.00s` · 品牌落版收尾**：展示 Logo、产品名、一句话定位、项目地址与支持平台，配乐柔和淡出。

### 成品规格与产出文件示例

- **视频规格**：MP4（H.264 `libx264` CRF 16、`yuv420p`、BT.709 色彩空间、`+faststart` 网络秒播），**30 fps**，`1920×1080`（16:9 横屏）或 `1080×1920`（9:16 竖屏）
- **音频规格**：AAC **48 kHz 立体声** 192 kbps，`-14 LUFS` 商业平台响度标准（内置 4 首无版权原创曲：`dawn` 破晓环境钢琴 / `groove` 现代律动 Funk / `synthwave` 暗黑合成波电子 / `upbeat` 轻快电钢律动，支持 AI 口播混音与 BGM 自动闪避）
- **封面规格**：符合抖音 / 小红书 / B站优质封面规范（比例 3:4–4:3、无黑边、文字不遮挡主体、构图完整）的高清 PNG，内置 4 套视觉风格（`xhs-viral` 小红书爆款大字报 / `xhs-clean` 清新治愈杂志 / `dark-impact` 深色科技高反差 / `editorial-bold` 瑞士撞色报刊）：
  - 横版 4:3：`1440×1080`
  - 竖版 3:4：`1080×1440`
  - 方版 1:1（可选 `--mode square`）：`1080×1080`

执行 `all` 后的典型输出目录：

```text
dist/
├── my-app-cover-landscape.png                       # 1440×1080 抖音/小红书高清横封 (4:3)
├── my-app-cover-portrait.png                        # 1080×1440 抖音/小红书高清竖封 (3:4)
├── my-app-24s-dark-cinema-landscape-synthwave.mp4   # 1920×1080 24秒 30fps 横屏成片
└── my-app-24s-dark-cinema-portrait-synthwave.mp4    # 1080×1920 24秒 30fps 竖屏成片
```

---

## 6. 目录结构与配置规范

```text
publicity-studio/
├── SKILL.md                    # Agent Skill 主指令与标准工作流
├── README.md                   # 英文使用说明
├── README.zh-CN.md             # 简体中文使用说明
├── pyproject.toml              # Python 包与 CLI 入口定义
├── LICENSE                     # MIT 开源协议
├── publicity_studio/           # 核心 Python 包
│   ├── cli.py                  # CLI 命令（check / styles / voices / init / cover / video / bgm / all）与交互式选型向导
│   ├── bgm.py                  # 纯 NumPy 105-BPM 无版权原创 BGM（dawn/groove/synthwave/upbeat）与 UI 微音效合成引擎
│   ├── voiceover.py            # AI 口播合成（edge-tts / macOS say / 预录音频）、声画对齐与 BGM 自动闪避混音
│   └── templates/
│       ├── cover.html          # 4:3 & 3:4 & 1:1 高清封面渲染模板
│       └── video.html          # 5 风格 × 横竖屏 + 双语字幕通用视频渲染引擎
├── scripts/
│   └── publicity-studio.sh     # 免安装启动脚本（兼容软链接调用）
├── references/
│   ├── config-schema.md        # 完整 JSON 配置字段、口播规范、颜色令牌与时间轴说明
│   └── xiaohongshu-compliance.md # 小红书与多平台发布合规规范
└── examples/
    ├── demo-product.json       # 通用示例配置
    └── dawn-keynote-demo.json  # 破晓发布会风 + AI 口播 + 双语字幕完整示例配置
```

- 完整 JSON 配置字段说明：[references/config-schema.md](./references/config-schema.md)
- 通用示例配置：[examples/demo-product.json](./examples/demo-product.json)
- 破晓发布会风 + 口播示例：[examples/dawn-keynote-demo.json](./examples/dawn-keynote-demo.json)

## License

MIT
