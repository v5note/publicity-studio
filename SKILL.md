---
name: publicity-studio
description: >-
  通用产品宣传片与抖音标准封面图生成工坊（Publicity Studio）。当用户要为任意软件、App、SaaS、CLI 或开源项目制作产品宣传视频、发布演示片、抖音/B站/小红书/YouTube 封面图，或说「做个宣传片」「生成产品宣传视频」「出横屏/竖屏视频」「做一张抖音封面」「给项目配个宣传片/BGM」「publicity video」「promo video」「product launch video」「generate cover」时使用。基于一份 JSON 配置文件 + 产品截图，通过无头 Chrome + ffmpeg 渲染 1080p 30fps 视频与 4:3/3:4 封面图，内置 3 套视觉风格（pastel-island 柔和灵动岛 / dark-cinema 深色科技电影 / kinetic-editorial 瑞士撞色杂志风）× 横竖屏（16:9 / 9:16）× 2 首 105-BPM 无版权原创电子/律动配乐（synthwave / upbeat，亦支持自定义音频）。
metadata:
  version: "0.1.0"
  homepage: "https://github.com/v5note/publicity-studio"
  repository: "https://github.com/v5note/publicity-studio"
  license: "MIT"
---

# Publicity Studio — 产品宣传片与封面图生成工坊

将任意项目的文档、代码与界面截图，转化为**可直接发布**的产品宣传片（1080p 30fps MP4）与抖音规范封面图（4:3 横图 + 3:4 竖图）。

## 工具入口

优先使用内置启动脚本（自动定位包路径，无需提前 `pip install`）：

```bash
<skill_dir>/scripts/publicity-studio.sh <command> [args...]
```

如果系统已通过 `pip install -e .` 安装，也可直接运行 `publicity-studio <command> [args...]`。

## 标准工作流（按顺序执行）

### 第 1 步：环境自检
先确认运行环境（Python 3.8+、Playwright、Chrome/Chromium、ffmpeg、ffprobe、numpy）：

```bash
<skill_dir>/scripts/publicity-studio.sh check
```

若 `ready` 为 `false`，按返回结果提示用户安装缺失依赖（`pip install playwright numpy` / `brew install ffmpeg`）。

### 第 2 步：提炼产品素材与卖点
不要凭空编造功能或数据。先阅读目标项目的：
1. `README` / Release Notes / 官网文案 → 提取产品名、版本号、一句话定位、开源协议、仓库地址、支持平台。
2. 截图/图片目录（如 `images/`、`assets/`、`docs/`）→ 挑出 1 张主界面浅色或高辨识度图、1 张深色或辅视图，以及 3–6 张核心功能截图（尽量选择清晰、无敏感信息的截图）。
3. CLI 或核心工作流 → 如产品有命令行/SDK 能力，可安排 1 张 `terminal` 类型幻灯片展示真实命令与输出。

### 第 3 步：选定视觉风格与配乐
与用户确认或按产品气质推荐风格（详见 [references/config-schema.md](./references/config-schema.md)）：

| 风格 (`--style`) | 视觉调性 | 推荐配乐 (`--bgm`) | 适用产品 |
|---|---|---|---|
| `pastel-island` | 柔和渐变底 + 顶部灵动岛字幕 + 大圆角截屏 | `upbeat` | 效率工具、桌面应用、独立开发产品 |
| `dark-cinema` | 深色科技光晕 + 3D 透视景深 + 发布会质感 | `synthwave` | AI 工具、开发者平台、云/安全/硬核开源项目 |
| `kinetic-editorial` | 暖米白纸感 + 瑞士撞色 Bento 网格 + 杂志排版 | `upbeat` | 设计工具、内容产品、SaaS、年轻化品牌 |

- 想要多风格对照时，可传 `--style all` 一次性输出三套风格。
- 时长常用 `24` 秒（紧凑卡点，默认）或 `48` 秒（舒缓展示）。
- 配乐可用内置无版权 105-BPM 原创曲（`synthwave` / `upbeat`），或直接传入本地 `.mp3`/`.wav`/`.mp4` 路径（自动循环/裁剪并做结尾淡出）。

### 第 4 步：编写产品 JSON 配置
生成一份 `<slug>.json` 配置文件（可用 `init` 生成骨架，字段规范见 [references/config-schema.md](./references/config-schema.md)）：

```bash
<skill_dir>/scripts/publicity-studio.sh init ./promo/<slug>.json
```

**文案撰写铁律**：
- **封面标题**控制在 10–14 个汉字以内，用 `<span class="hl">关键词</span>` 高亮 1 个核心词；竖版标题用 `<br />` 主动断行。
- **开场痛点（Hook）**3–6 个短卡片，每项 1 个短标签 + 1 个 2 字痛点词（如「耗时」「重复」「割裂」）。
- **每张 Slide**标题不超过两行（每行 6–10 字），副标题一句话说明价值，避免堆砌长段落。
- **片尾闪切词（flashWords）**恰好 4 个短动词/短语（如 `["接入", "聚合", "洞察", "加速交付"]`），卡点效果最佳。

### 第 5 步：先渲染封面与关键帧做视觉验收
**在渲染完整视频前，务必先出封面和关键帧静态图检查排版**，避免全量渲染后才发现文字溢出或图片路径错误：

```bash
# 1. 生成抖音标准封面（1200×900 横屏 + 900×1200 竖屏）
<skill_dir>/scripts/publicity-studio.sh cover --config ./promo/<slug>.json --out ./promo --mode both

# 2. 快速抽取 5 个关键时刻静帧（Hook / Slide 1 / Slide 2 / Flash / Finale）
<skill_dir>/scripts/publicity-studio.sh video --config ./promo/<slug>.json --style dark-cinema --aspect landscape --stills 1.5,5.0,10.0,18.8,22.0 --out ./promo/preview
```

用 `read_file` 查看生成的封面和静帧图，确认：
- 所有截图正常加载（无裂图、无空白占位）
- 标题/标签/悬浮角标无互相遮挡或超出画布边界
- 字体清晰、对比度足够

确认无误后删除临时预览目录，进入正式渲染。

### 第 6 步：正式渲染视频并验收
```bash
# 单风格横屏
<skill_dir>/scripts/publicity-studio.sh video --config ./promo/<slug>.json --style dark-cinema --aspect landscape --bgm synthwave --out ./promo

# 封面 + 视频一键全量产出（横竖屏双版）
<skill_dir>/scripts/publicity-studio.sh all --config ./promo/<slug>.json --style dark-cinema --aspect both --out ./promo

# 单独导出无版权 BGM 音轨
<skill_dir>/scripts/publicity-studio.sh bgm --style upbeat --duration 24 --out ./promo/bgm-upbeat.wav
```

**成品验收命令**：
```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate -of compact ./promo/*.mp4
```

确认：视频为 `h264` 30fps（`1920x1080` 或 `1080x1920`）、音频为 `aac` 48000Hz、时长与设定一致，且工作区无残留临时文件。
