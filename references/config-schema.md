# Publicity Studio 配置规范（Config Schema）

本文档说明 `publicity-studio` 所使用的产品 JSON 配置文件格式、路径解析规则、颜色主题令牌与时间轴结构。

## 路径解析规则

配置中所有图片/音频路径（`brand.logo`、`cover.mainShot`、`cover.subShot`、`video.slides[].image`、`video.bgm`）均支持：
- **相对路径**：相对于**该 JSON 配置文件所在目录**解析（推荐，便于迁移）。
- **绝对路径**：直接转为 `file://` URI。
- **URL / Data URI**：`http://`、`https://`、`file://`、`data:` 原样透传。

---

## 完整字段说明

### 顶层字段
| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `slug` | string | 是 | 输出文件名前缀（小写字母/数字/连字符），如 `pulse-board` |
| `brand` | object | 是 | 品牌基础信息 |
| `cover` | object | 覆盖封面时必填 | 4:3 & 3:4 封面图文配置 |
| `video` | object | 渲染视频时必填 | 视频风格、痛点 Hook、功能 Slide 与片尾配置 |

### `brand`（品牌信息）
| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 产品英文/主名称（如 `PulseBoard`） |
| `cnName` | string | 可选中文副名（如 `脉搏看板`） |
| `version` | string | 版本号标签（如 `v2.0.0`） |
| `tagline` | string | 一句话定位，用于片尾品牌页 |
| `badge` | string | 顶部/底部徽章文案（如 `免费开源 · MIT`） |
| `url` | string | 项目官网或仓库短链接（如 `github.com/org/repo`）。**注意：发布小红书时必须留空 `""`**，否则会被渲染到封面右下角与视频片尾触发站外导流限流（详见 [xiaohongshu-compliance.md](./xiaohongshu-compliance.md)） |
| `platforms` | string | 支持平台（如 `macOS · Windows · Linux`） |
| `logo` | string | 品牌 Logo 图片路径（PNG/SVG，留空则显示首字母/纯文字） |

### `cover`（抖音 & 小红书高清封面：4:3 `1440×1080` / 3:4 `1080×1440` / 1:1 `1080×1080`）

所有比例严格控制在抖音与小红书优质封面推荐的 **3:4 至 4:3** 区间内（1080p 级高清无黑边），采用文字区与展示区严格分离的安全区排版，确保文字不遮挡主体、画面完整不裁切。

| 字段 | 类型 | 说明 |
|---|---|---|
| `style` | string | 可选封面视觉风格：`xhs-viral`（默认，小红书爆款大字报风） \| `xhs-clean`（清新治愈杂志风） \| `dark-impact`（深色科技高反差风） \| `editorial-bold`（瑞士撞色干货风） \| `all`（四风格全出） |
| `layout` | string | 可选标题构图位置（对齐抖音官方规范）：`auto`（默认：3:4 竖版用 `top`，4:3 横版用 `left`） \| `top`（顶部标题） \| `left`（左文右图） \| `bottom`（底部标题） |
| `frameless` | boolean | 可选，设为 `true` 时隐藏截图窗口顶栏，适合实拍照片/美食/评测/设计作品全幅展示 |
| `kicker` | string | 可选顶部引导贴纸/情绪钩子短标（如 `实测推荐 · 效率神器`） |
| `badge` | string | 可选右上角徽章文案（不填时自动复用 `brand.badge`） |
| `titleLandscape` | string (HTML) | 4:3 横屏主标题，可用 `<span class="hl">高亮词</span>` 突出 1 个核心卖点 |
| `titlePortrait` | string (HTML) | 3:4 竖屏 / 1:1 方形主标题，建议用 `<br />` 控制 2 行断行 |
| `subtitle` | string | 副标题，补充核心场景与受众价值 |
| `tags` | array | 3 个卖点/干货勾选胶囊：`[{"text": "卖点", "color": "#10b981"}, ...]` |
| `chipHtml` | string (HTML) | 底部安全区亮点角标，可用 `<k>重点词</k>` 高亮 |
| `footerText` | string | 可选右下角品牌/仓库补充文字（不填时自动复用 `brand.url` 或 `brand.platforms`）。**发布小红书时禁止填 URL、域名、外部平台名或不明代号**，应留空 `""` 或填纯产品属性（如 `macOS 原生应用`） |
| `mainShot` | string | 主展示截图路径（完整呈现在窗口框内，不切边；留空时自动回退为终端/特性预览卡片） |
| `subShot` | string | 可选辅视图截图路径（并排完整展示，绝不遮挡主视图） |
| `mainShotFit` | string | 可选主图填充方式：默认 `"cover"`（靠上对齐无黑边），或 `"contain"`（完整留白展示） |
| `mainLabel` / `subLabel` | string | 可选展示窗口顶部标题栏文案 |
| `previewLines` | string[] | 可选无截图时的终端预览行 HTML（不填时自动复用 `video.slides` 中首个 `terminal` 卡片） |
| `bgGradient` | string | 可选自定义 CSS 背景色或渐变 |

### `video`（视频配置）
| 字段 | 类型 | 说明 |
|---|---|---|
| `style` | string | 默认视觉风格：`dawn-keynote`（破晓发布会风，明暗交替 + 口播字幕） \| `clean-workflow`（极简白工作流风） \| `dark-cinema` \| `pastel-island` \| `kinetic-editorial` |
| `duration` | number | 默认时长（秒），推荐 `24`（紧凑）或 `48`（舒缓）；开启口播且 `voiceover.autoTiming` 为 `true` 时会按口播长度自动适配 |
| `bgm` | string | `dawn`（破晓环境钢琴，最适配口播） \| `groove`（现代律动 Funk） \| `synthwave` \| `upbeat` \| 本地音频/视频路径 |
| `sfx` | boolean | 可选，是否混入合成 UI 微音效（打字机/点击/转场 Whoosh；`clean-workflow` 默认开启，可用 `--no-sfx` 关闭） |
| `voiceover` | object | 可选，AI 口播配音、双语毛玻璃字幕与 BGM 自动闪避配置（见下方 `video.voiceover`） |
| `workflowTitle` | string | 可选，`clean-workflow` 总览卡片墙主标题（如 `PulseBoard 如何完成一次交付`） |
| `workflowSubtitle` | string | 可选，`clean-workflow` 总览卡片墙副标题 |
| `accent` | string | 可选，`clean-workflow` / `dawn-keynote` 品牌高亮色（`clean-workflow` 默认 `#10b981`，`dawn-keynote` 默认 `#ea580c`） |
| `hook` | object | 开场引入段配置（支持痛点卡片或打字机品牌开场） |
| `slides` | array | 中段核心功能展示页列表（推荐 2–6 页，自动均分时间轴） |
| `finale` | object | 片尾闪切与品牌落版配置 |

#### `video.voiceover`（AI 口播配音与双语字幕）
| 字段 | 类型 | 说明 |
|---|---|---|
| `enabled` | boolean | 是否开启口播配音（配置了任意 `narration` 时默认自动开启；CLI 可用 `--voiceover` / `--no-voiceover` 覆盖） |
| `engine` | string | 语音合成引擎：`edge-tts`（默认，免费微软神经网络语音，离线时自动回退至 `macos-say`） \| `macos-say`（macOS 离线系统语音） |
| `voice` | string | 音色 ID（默认 `zh-CN-YunxiNeural` 沉稳男声；可选 `zh-CN-XiaoxiaoNeural` / `zh-CN-YunjianNeural` / `zh-CN-XiaoyiNeural` / `Tingting`，运行 `publicity-studio voices` 查看完整列表） |
| `rate` / `pitch` | string | 可选，`edge-tts` 语速与音调微调，如 `"+5%"`、`"-5%"`、`"+0Hz"` |
| `bgmDuckDb` | number | 口播说话时 BGM 自动闪避衰减分贝（默认 `-14`，人声清晰突出） |
| `subtitles` | boolean | 是否在底部渲染毛玻璃双语口播字幕胶囊（默认 `true`） |
| `autoTiming` | boolean | 是否根据每段口播实际音频时长自动适配画面停留时间，避免人声被截断（默认 `true`） |
| `audio` | string | 可选，整条预录口播音频路径（MP3/WAV/M4A），可搭配 `cues: [{"start": 0.5, "end": 3.2, "text": "...", "textEn": "..."}]` 同步字幕 |

#### `video.hook`
| 字段 | 类型 | 说明 |
|---|---|---|
| `mode` | string | 可选，设为 `"typewriter"` 时启用极简品牌打字机开场（`clean-workflow` 自动默认启用） |
| `dawnSlogan` | string (HTML) | 可选，`dawn-keynote` 破晓开场两行诗意标语（可用 `<span class="muted">第二行</span>` 形成层次） |
| `narration` / `narrationEn` | string | 可选，开场中文口播稿与英文字幕译文（也可设 `audio` 指向单段预录音频） |
| `typewriterText` | string | 打字机逐字敲出的 Slogan（不填时自动复用 `brand.tagline`） |
| `kicker` | string | 英文小标（如 `THE PROBLEM`） |
| `title` | string (HTML) | 痛点大标题（支持 `<br>` 与内联 `<span>` 强调色） |
| `title2` | string (HTML) | `dark-cinema` 二段转折标题（抛出解决方案） |
| `titleEditorial` | string (HTML) | `kinetic-editorial` 撞色高亮大标题 |
| `caption` | string | `pastel-island` 顶部灵动岛开场字幕 |
| `items` | array | 3–6 个痛点小卡片：`[{"label": "模块名", "tag": "痛点词"}]` |

#### `video.slides[]`
支持四种类型：`"screenshot"`（界面截图）、`"scroll"`（长截图平滑纵向滚动）、`"terminal"`（命令行终端打字动画）与 `"clip"`（真实录屏 MP4/WebM/MOV/GIF 片段嵌入）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `type` | string | `"screenshot"` \| `"scroll"` \| `"terminal"` \| `"clip"` |
| `image` | string | `screenshot` / `scroll` 必填：截图路径（`clip` 可作回退封面） |
| `video` | string | `clip` 必填：本地录屏文件路径（`.mp4`/`.webm`/`.mov`/`.gif`），渲染前自动按 30fps 精准抽帧嵌入 |
| `poster` | string | 可选，`clip` 的首帧预览图（用于总览缩略图与 `--stills` 静帧预览） |
| `clipStart` / `clipDuration` / `speed` | number | 可选，`clip` 裁剪起点（秒）、截取时长与倍速（默认 `0` / 自动匹配单页时长 / `1.0`） |
| `scrollStart` / `scrollEnd` | number | 可选，`scroll` 滚动起止比例 `0..1`（默认 `0` 到 `1`） |
| `focus` | object \| array | 可选，局部特写推镜：`{"x": 0.65, "y": 0.72, "scale": 1.8, "start": 0.2, "end": 0.85}` 或多关键帧数组 |
| `cursor` | array | 可选，模拟光标移动与点击涟漪轨迹：`[{"t":0.15,"x":0.4,"y":0.5}, {"t":0.45,"x":0.65,"y":0.72,"click":true}]` |
| `stepLabel` | string | 可选，`clean-workflow` 顶部 Stepper 导航短名（默认自动截取 `title`） |
| `termTitle` | string | `terminal` 必填：终端窗口标题栏文字（也可作 `clean-workflow` 窗口顶栏标题） |
| `lines` | string[] | `terminal` 必填：命令行 HTML 行（可用 `<span class="g">` 绿、`c` 青、`y` 黄、`m` 灰）。**发布小红书时禁止在命令/输出中包含 URL、外部平台名或疑似账号代号** |
| `eyebrow` | string | 英文小标题（如 `CORE FEATURE 01`） |
| `bigNum` | string | 两位大序号（如 `"01"`、`"02"`） |
| `title` | string (HTML) | 功能主标题（建议 2 行，每行 6–10 字） |
| `sub` | string | 功能说明副标题（1 句话，在 `clean-workflow` 中作为左下自动隐退解说卡内容） |
| `caption` | string (HTML) | `pastel-island` 顶部灵动岛字幕（可用 `<k>重点</k>`） |
| `color` | string | `kinetic-editorial` 撞色主题色：`cobalt` \| `emerald` \| `vermilion` \| `ink` \| `amber` \| `plum` |
| `tone` | string | 可选，`dawn-keynote` 舞台明暗：`light`（暖白全幅窗，第 1 页默认） \| `dark`（暗黑左标右窗剧场，第 2 页起默认） |
| `chapter` | object | 可选，`dawn-keynote` 章节暗黑地平线过场卡：`{"kicker": "NEW #1", "title": "06 构件", "sub": "Six blocks", "tags": "亮点 A · 亮点 B", "narration": "...", "narrationEn": "..."}` |
| `narration` / `narrationEn` | string | 可选，本页中文口播稿与英文字幕译文（也可设 `audio` 指向单段预录音频） |

#### `video.finale`
| 字段 | 类型 | 说明 |
|---|---|---|
| `statement` | string (HTML) | 片尾核心价值宣言（在 `dawn-keynote` 中呈现为全屏暗黑天光诗意过场） |
| `flashWords` | string[] | 4 个快切节奏词（卡点 18.6s–21.3s 闪切段落） |
| `stats` | array | 可选，`dawn-keynote` 片尾暖橙核心数据落版：`[{"value": "205", "label": "组件", "en": "components"}, ...]` |
| `narration` / `narrationEn` | string | 可选，宣言段中文口播稿与英文字幕译文 |
| `endNarration` / `endNarrationEn` | string | 可选，片尾品牌落版中文口播稿与英文字幕译文 |

---

## 节奏与音画时间轴（24s 标准基准，105 BPM）

- `0.00s – 3.43s`：**Hook 开场**（痛点卡片入场 + 节拍建立）
- `3.43s – 18.60s`：**Body 功能轮播**（所有 `slides` 自动均分该区间，每次切换对齐 105-BPM 强拍）
- `18.60s – 21.30s`：**Break & Flash**（4 个 `flashWords` 卡点闪切 + 鼓点爆发）
- `21.30s – 24.00s`：**Finale 品牌落版**（Logo + 产品名 + Tagline + URL + 平台标识 + 音频柔和淡出）

当 `duration` 设为 `48` 等其他时长时，渲染引擎会按比例自动拉伸各段节奏，并无缝循环/淡出 BGM。
