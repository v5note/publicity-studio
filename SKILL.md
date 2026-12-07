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

将任意项目的文档、代码与界面截图，转化为**可直接发布**的产品宣传片（1080p 30fps MP4）与符合抖音/小红书优质封面规范的高清封面图（4:3 `1440×1080` + 3:4 `1080×1440` + 可选 1:1 `1080×1080`，内置 4 套爆款封面风格）。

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
2. 截图/图片目录（如 `images/`、`assets/`、`docs/`）→ 挑出 1 张主界面浅色或高辨识度图、1 张深色或辅视图，以及 3–6 张核心功能截图（尽量选择清晰、无敏感信息的截图；**若目标平台包含小红书，必须剔除或裁剪/打码所有浏览器地址栏 URL、外部平台 Logo/水印、二维码、邮箱、联系方式及不明字符**）。
3. CLI 或核心工作流 → 如产品有命令行/SDK 能力，可安排 1 张 `terminal` 类型幻灯片展示真实命令与输出。

### 第 3 步：选定视觉风格与配乐
与用户确认或按产品气质推荐风格（详见 [references/config-schema.md](./references/config-schema.md)）：

| 风格 (`--style`) | 视觉调性 | 推荐配乐 (`--bgm`) | 适用产品 |
|---|---|---|---|
| `pastel-island` | 柔和渐变底 + 顶部灵动岛字幕 + 大圆角截屏 | `upbeat` | 效率工具、桌面应用、独立开发产品 |
| `dark-cinema` | 深色科技光晕 + 3D 透视景深 + 发布会质感 | `synthwave` | AI 工具、开发者平台、云/安全/硬核开源项目 |
| `kinetic-editorial` | 暖米白纸感 + 瑞士撞色 Bento 网格 + 杂志排版 | `upbeat` | 设计工具、内容产品、SaaS、年轻化品牌 |
| `clean-workflow` | 极简白科技画布 + 打字机开场 + 总览卡片钻取转场 + 顶部 Stepper + 自动隐退解说卡 | `groove` | AI Agent、B 端 SaaS、工作流/研发平台端到端演示 |

- 想要多风格对照时，可传 `--style all` 一次性输出四套风格。
- 支持 4 种幻灯片类型：`screenshot`（支持 `focus` 局部推镜与 `cursor` 模拟光标点击）、`scroll`（长图平滑滚动）、`terminal`（命令行打字动画）与 `clip`（真实录屏 MP4/WebM/GIF 嵌入）。
- 时长常用 `24` 秒（紧凑卡点，默认）或 `48` 秒（舒缓展示）。
- 配乐可用内置无版权 105-BPM 原创曲（`synthwave` / `upbeat` / `groove`），或直接传入本地 `.mp3`/`.wav`/`.mp4` 路径；`clean-workflow` 默认自动混入打字机/点击/转场微音效（可用 `--no-sfx` 关闭）。

### 第 4 步：编写产品 JSON 配置
生成一份 `<slug>.json` 配置文件（可用 `init` 生成骨架，字段规范见 [references/config-schema.md](./references/config-schema.md)）：

```bash
<skill_dir>/scripts/publicity-studio.sh init ./promo/<slug>.json
```

**文案与封面规范铁律（对齐抖音 + 小红书优质封面标准）**：
- **封面比例与清晰度**：默认输出 4:3 横封（`1440×1080`）与 3:4 竖封（`1080×1440`），可选 1:1 方封（`1080×1080`），严格落在 3:4–4:3 优质区间内，确保关键信息不被裁切且无黑边。
- **封面标题构图位置**（`--layout` 或 `cover.layout`，对齐抖音官方 3 种推荐版式）：`auto`（默认：3:4 竖版自动采用「顶部标题 `top`」，4:3 横版自动采用「左文右图 `left`」），也可显式指定 `top`、`left` 或 `bottom`（底部标题）；实拍照片/非软件图可配 `cover.frameless: true` 去除窗口顶栏。
- **封面风格选择**（`--style` 或 `cover.style`）：`xhs-viral`（默认，小红书爆款大字报 + 亮黄贴纸高亮 + 干货勾选条）、`xhs-clean`（清新治愈低饱和渐变）、`dark-impact`（深色科技高反差）、`editorial-bold`（瑞士撞色报刊风），或 `all` 一次输出四套对比。
- **封面文案尽量凝练**：主标题控制在 6–12 个汉字以内，颜色与背景强区分、不遮挡主体，用 `<span class="hl">关键词</span>` 高亮 1 个核心词；竖版及左栏标题用 `<br />` 主动断行；无需堆砌冗余文字，副标题/标签按需精简保留。
- **开场痛点（Hook）**3–6 个短卡片，每项 1 个短标签 + 1 个 2 字痛点词（如「耗时」「重复」「割裂」）。
- **每张 Slide**标题不超过两行（每行 6–10 字），副标题一句话说明价值，避免堆砌长段落。
- **片尾闪切词（flashWords）**恰好 4 个短动词/短语（如 `["接入", "聚合", "洞察", "加速交付"]`），卡点效果最佳。

**小红书合规红线（防限流 / 防封号，生成小红书视频、封面图、标题与描述时强制遵守，详见 [references/xiaohongshu-compliance.md](./references/xiaohongshu-compliance.md)）**：
- **严禁站外导流与外部平台信息**：画面（封面/视频/截图/录屏/终端）及文案（标题/描述/标签）中，禁止出现其他平台名称、Logo、水印、账号名（如 GitHub、微信、QQ、公众号、B站、抖音、淘宝、网盘、个人网站等），禁止以"免费活动/福利优惠/测评推广"诱导前往第三方平台。
- **严禁联系方式与外链**：禁止出现网址/域名/短链（如 `github.com/...`、`https://...`）、二维码、小程序码、微信号、QQ号、手机号、邮箱、邀请码、房间口令，以及"地址放评论区/链接在主页/置顶"等导流话术。
- **严禁不明字符或隐蔽搜索暗号**：禁止出现含义不明的数字/字母串、仓库代号或"某平台搜 xxx"（如违规反例：`GitHub 搜 v5xs 就能找到，地址放评论区啦～`）。
- **JSON 强制脱敏配置**：面向小红书出图/出片时，**`brand.url` 必须留空 `""`**（避免封面右下角与视频片尾自动渲染网址），**`cover.footerText`** 留空或仅填纯产品属性（如 `macOS 原生应用`）；`terminal` 幻灯片禁止出现 `git clone https://...`、`curl https://...` 等含 URL 或平台代号的命令；原始截图如含地址栏、水印、二维码或外部平台元素，必须先裁剪或打码。
- **标题与描述站内合规**：标题与描述聚焦真实痛点、使用场景与体验价值；若有交流需求，仅引导使用小红书站内原生功能（如站内评论讨论体验、站内私信、薯店等）。

### 第 5 步：先渲染封面与关键帧做视觉验收
**在渲染完整视频前，务必先出封面和关键帧静态图检查排版**，避免全量渲染后才发现文字溢出或图片路径错误：

```bash
# 1. 生成抖音/小红书高清封面（1440×1080 横屏 4:3 + 1080×1440 竖屏 3:4）
<skill_dir>/scripts/publicity-studio.sh cover --config ./promo/<slug>.json --out ./promo --mode both --style xhs-viral

# 2. 快速抽取 5 个关键时刻静帧（Hook / Slide 1 / Slide 2 / Flash / Finale）
<skill_dir>/scripts/publicity-studio.sh video --config ./promo/<slug>.json --style dark-cinema --aspect landscape --stills 1.5,5.0,10.0,18.8,22.0 --out ./promo/preview
```

用 `read_file` 查看生成的封面和静帧图，确认：
- 画面高清无黑边，截图或终端预览卡片完整展示（无裂图、无切边残缺）
- 主旨信息突出，标题/标签/角标与展示区严格分离、互不遮挡
- 构图和谐、色彩舒适且对比度足够
- **小红书合规目视终检**（面向小红书时必查）：封面图与全部视频关键帧（含片尾）中无任何 URL/域名、外部平台名/Logo/水印、二维码、联系方式、地址栏或不明数字字母串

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

### 多平台发布标题、描述与置顶首评规范（生成发布文案时强制遵守）

同步为 **抖音 / B站 / 小红书 / YouTube** 生成发布文案时，需配套输出 **标题 + 正文描述 + 置顶首评**，并严格遵守各平台字数上限与合规要求（交付前逐条核验）：

| 平台 | 标题字数上限 | 描述与合规要点 | 置顶首评要点 |
|---|---|---|---|
| **小红书** | **≤ 20 字**（硬性上限，含标点与 Emoji） | 严格遵守 [references/xiaohongshu-compliance.md](./references/xiaohongshu-compliance.md)：零外链、零外部平台名、零联系方式、零不明搜索代号、零评论区/主页导流话术 | **同样严格受小红书合规红线约束**（零外链/零外部平台名/零搜 xxx/零联系方式）；用于补充使用小技巧、回答常见疑问或抛痛点话题引导站内评论/私信交流 |
| **抖音** | **≤ 30 字**（硬性上限，含标点与 Emoji） | 痛点直给 + 短句节奏 + 精准话题标签，避免堆砌无意义符号 | 抛互动问题拉评论率，或补充 1–2 条核心 FAQ/适用场景；避免直接放外链、二维码或联系方式 |
| **B站** | **≤ 80 字**（建议 15–30 字突出核心看点） | 简介可补充功能亮点、章节时间戳与项目信息 | 补充项目亮点、常见 FAQ、使用说明或互动提问，引导一键三连与反馈 |
| **YouTube** | **≤ 100 字符**（建议 ≤ 60 字符避免移动端截断） | Description 可包含功能摘要、章节时间轴、关键词与项目链接 | Pinned Comment 补充核心卖点、项目链接与互动提问，引导留言反馈与订阅 |
