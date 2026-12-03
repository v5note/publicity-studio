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
| `url` | string | 项目官网或仓库短链接（如 `github.com/org/repo`） |
| `platforms` | string | 支持平台（如 `macOS · Windows · Linux`） |
| `logo` | string | 品牌 Logo 图片路径（PNG/SVG，留空则显示首字母/纯文字） |

### `cover`（抖音标准封面：横 1200×900 / 竖 900×1200）
| 字段 | 类型 | 说明 |
|---|---|---|
| `titleLandscape` | string (HTML) | 横屏主标题，可用 `<span class="hl">高亮词</span>` |
| `titlePortrait` | string (HTML) | 竖屏主标题，建议用 `<br />` 控制 2–3 行断行 |
| `subtitle` | string | 副标题，补充核心场景 |
| `tags` | array | 3 个卖点胶囊：`[{"text": "卖点", "color": "#10b981"}, ...]` |
| `chipHtml` | string (HTML) | 右下角悬浮角标，可用 `<k>重点词</k>` 高亮 |
| `mainShot` | string | 主展示截图路径（建议浅色或高对比度界面） |
| `subShot` | string | 叠层辅截图路径（建议深色界面，形成层次感） |

### `video`（视频配置）
| 字段 | 类型 | 说明 |
|---|---|---|
| `style` | string | 默认视觉风格：`pastel-island` \| `dark-cinema` \| `kinetic-editorial` |
| `duration` | number | 默认时长（秒），推荐 `24`（紧凑）或 `48`（舒缓） |
| `bgm` | string | `synthwave` \| `upbeat` \| 本地音频/视频路径（`.mp3`/`.wav`/`.mp4`） |
| `hook` | object | 开场痛点引入段配置 |
| `slides` | array | 中段核心功能展示页列表（推荐 2–6 页，自动均分时间轴） |
| `finale` | object | 片尾闪切与品牌落版配置 |

#### `video.hook`
| 字段 | 类型 | 说明 |
|---|---|---|
| `kicker` | string | 英文小标（如 `THE PROBLEM`） |
| `title` | string (HTML) | 痛点大标题（支持 `<br>` 与内联 `<span>` 强调色） |
| `title2` | string (HTML) | `dark-cinema` 二段转折标题（抛出解决方案） |
| `titleEditorial` | string (HTML) | `kinetic-editorial` 撞色高亮大标题 |
| `caption` | string | `pastel-island` 顶部灵动岛开场字幕 |
| `items` | array | 3–6 个痛点小卡片：`[{"label": "模块名", "tag": "痛点词"}]` |

#### `video.slides[]`
支持两种类型：`type: "screenshot"`（界面截图页）与 `type: "terminal"`（命令行终端页）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `type` | string | `"screenshot"` 或 `"terminal"` |
| `image` | string | `screenshot` 必填：截图路径 |
| `termTitle` | string | `terminal` 必填：终端窗口标题栏文字 |
| `lines` | string[] | `terminal` 必填：命令行 HTML 行（可用 `<span class="g">` 绿、`c` 青、`y` 黄、`m` 灰） |
| `eyebrow` | string | 英文小标题（如 `CORE FEATURE 01`） |
| `bigNum` | string | 两位大序号（如 `"01"`、`"02"`） |
| `title` | string (HTML) | 功能主标题（建议 2 行，每行 6–10 字） |
| `sub` | string | 功能说明副标题（1 句话） |
| `caption` | string (HTML) | `pastel-island` 顶部灵动岛字幕（可用 `<k>重点</k>`） |
| `color` | string | `kinetic-editorial` 撞色主题色：`cobalt` \| `emerald` \| `vermilion` \| `ink` \| `amber` \| `plum` |

#### `video.finale`
| 字段 | 类型 | 说明 |
|---|---|---|
| `statement` | string (HTML) | 片尾核心价值宣言 |
| `flashWords` | string[] | 4 个快切节奏词（卡点 18.6s–21.3s 闪切段落） |

---

## 节奏与音画时间轴（24s 标准基准，105 BPM）

- `0.00s – 3.43s`：**Hook 开场**（痛点卡片入场 + 节拍建立）
- `3.43s – 18.60s`：**Body 功能轮播**（所有 `slides` 自动均分该区间，每次切换对齐 105-BPM 强拍）
- `18.60s – 21.30s`：**Break & Flash**（4 个 `flashWords` 卡点闪切 + 鼓点爆发）
- `21.30s – 24.00s`：**Finale 品牌落版**（Logo + 产品名 + Tagline + URL + 平台标识 + 音频柔和淡出）

当 `duration` 设为 `48` 等其他时长时，渲染引擎会按比例自动拉伸各段节奏，并无缝循环/淡出 BGM。
