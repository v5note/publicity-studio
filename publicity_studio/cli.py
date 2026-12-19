#!/usr/bin/env python3
"""Publicity Studio — Universal Product Publicity Video & Cover Generator.

Turn any JSON product config + screenshots into studio-grade publicity videos
(3 visual styles × 16:9/9:16 + built-in royalty-free 105-BPM BGMs) and
Douyin-ready 4:3 & 3:4 cover images.

Commands:
  publicity-studio check
  publicity-studio init my-product.json
  publicity-studio cover --config my-product.json --out ./dist
  publicity-studio video --config my-product.json --style dark-cinema --bgm synthwave --out ./dist
  publicity-studio bgm --style synthwave --out bgm.wav
  publicity-studio all --config my-product.json --out ./dist
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import __version__

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates"
FPS = 30

STYLES = ("dawn-keynote", "clean-workflow", "dark-cinema", "pastel-island", "kinetic-editorial")
BGM_CHOICES = ("dawn", "synthwave", "upbeat", "groove")
STYLE_CATALOG: list[dict[str, str]] = [
    {
        "id": "dawn-keynote",
        "name": "破晓发布会风",
        "desc": "明暗交替 + 暖橙地平线光晕 + 章节卡片 + 双语毛玻璃口播字幕（适合旗舰发布/口播解说）",
        "bgm": "dawn",
    },
    {
        "id": "clean-workflow",
        "name": "极简白工作流风",
        "desc": "打字机开场 + 卡片总览推拉 + 拟真光标点击 + UI 微音效（适合效率工具/工作流演示）",
        "bgm": "groove",
    },
    {
        "id": "dark-cinema",
        "name": "深色科技电影风",
        "desc": "暗黑翠绿光晕 + 3D 透视浮窗 + 终端打字（适合开发者工具/AI 产品）",
        "bgm": "synthwave",
    },
    {
        "id": "pastel-island",
        "name": "柔和灵动岛风",
        "desc": "马卡龙柔和渐变 + 顶部黑色灵动岛字幕（适合消费级/轻盈效率 App）",
        "bgm": "upbeat",
    },
    {
        "id": "kinetic-editorial",
        "name": "瑞士撞色杂志风",
        "desc": "米白网格 + 粗黑描边 + 撞色 Bento 分屏（适合创意/开源/设计类项目）",
        "bgm": "upbeat",
    },
]
COVER_STYLES = ("xhs-viral", "xhs-clean", "dark-impact", "editorial-bold")
DEFAULT_COVER_FOR_VIDEO_STYLE = {
    "dawn-keynote": "dark-impact",
    "pastel-island": "xhs-clean",
    "dark-cinema": "dark-impact",
    "kinetic-editorial": "editorial-bold",
    "clean-workflow": "xhs-clean",
}
DEFAULT_BGM_FOR_STYLE = {
    "dawn-keynote": "dawn",
    "pastel-island": "upbeat",
    "dark-cinema": "synthwave",
    "kinetic-editorial": "upbeat",
    "clean-workflow": "groove",
}

ASPECTS = {
    "landscape": (1920, 1080),
    "portrait": (1080, 1920),
}
# Douyin & Xiaohongshu HD cover sizes (strictly within 3:4 ~ 4:3, zero black bars)
COVER_SIZES = {
    "landscape": (1440, 1080),
    "portrait": (1080, 1440),
    "square": (1080, 1080),
}

STARTER_CONFIG = {
    "slug": "my-app",
    "brand": {
        "name": "MyApp",
        "cnName": "示例产品",
        "version": "v1.0.0",
        "tagline": "一句话讲清你的核心价值",
        "badge": "免费开源 · MIT",
        "url": "github.com/yourname/my-app",
        "platforms": "macOS · Windows · Linux",
        "logo": "./assets/logo.png",
    },
    "cover": {
        "style": "xhs-viral",
        "kicker": "实测推荐 · 效率神器",
        "titleLandscape": "核心卖点 <span class=\"hl\">关键词</span> 一眼看懂",
        "titlePortrait": "核心卖点<br /><span class=\"hl\">关键词</span> 一眼看懂",
        "subtitle": "副标题补充核心场景与受众价值",
        "tags": [
            {"text": "亮点一", "color": "#10b981"},
            {"text": "亮点二", "color": "#3b82f6"},
            {"text": "亮点三", "color": "#f59e0b"},
        ],
        "chipHtml": "✦ <k>核心视图</k> · 一键体验",
        "mainShot": "./assets/shot-main.png",
        "subShot": "./assets/shot-dark.png",
    },
    "video": {
        "style": "dark-cinema",
        "duration": 24,
        "bgm": "synthwave",
        "hook": {
            "kicker": "THE PROBLEM",
            "title": "痛点场景<br><span style=\"color:#f87171\">还在手工重复？</span>",
            "title2": "现在开始<br><span style=\"color:#52e0a1\">彻底告别低效</span>",
            "titleEditorial": "告别繁琐流程<br><span style=\"background:#111;color:#f5f1e8;padding:0 22px 6px;border-radius:12px\">效率翻倍</span>",
            "caption": "还在为繁琐流程头疼？",
            "items": [
                {"label": "痛点模块 A", "tag": "耗时"},
                {"label": "痛点模块 B", "tag": "重复"},
                {"label": "痛点模块 C", "tag": "易错"},
                {"label": "痛点模块 D", "tag": "割裂"},
            ],
        },
        "slides": [
            {
                "type": "screenshot",
                "image": "./assets/shot-main.png",
                "eyebrow": "CORE FEATURE 01",
                "bigNum": "01",
                "title": "核心功能一<br>一目了然",
                "sub": "用一句简洁的话说明这个界面解决什么问题。",
                "caption": "核心功能一 · <k>高效直达</k>",
                "color": "cobalt",
            },
            {
                "type": "terminal",
                "termTitle": "my-app — cli",
                "eyebrow": "AUTOMATION",
                "bigNum": "02",
                "title": "一条命令<br>全自动完成",
                "sub": "支持 CLI 与脚本集成，零学习成本。",
                "caption": "一行命令 · <k>自动化工作流</k>",
                "color": "ink",
                "lines": [
                    "<span class=\"g\">$</span> my-app init",
                    "  <span class=\"m\">Scanning workspace...</span>",
                    "<span class=\"g\">$</span> my-app run --all",
                    "  <span class=\"y\">✓</span> Done in 0.4s",
                ],
            },
        ],
        "finale": {
            "statement": "你的产品<br><span style=\"color:#52e0a1\">让工作回归简单</span>",
            "flashWords": ["更快", "更稳", "更省心", "现在就开始"],
        },
    },
}


def run_check() -> int:
    """Check runtime dependencies (Python, Playwright, Chrome, ffmpeg, numpy)."""
    checks: dict[str, str] = {}
    ok = True

    checks["python"] = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    for mod in ("playwright", "numpy"):
        try:
            __import__(mod)
            checks[mod] = "ok"
        except ImportError:
            checks[mod] = "MISSING"
            ok = False

    try:
        __import__("edge_tts")
        checks["edge_tts"] = "ok (neural voiceover ready)"
    except ImportError:
        checks["edge_tts"] = "optional (pip install edge-tts; macOS 'say' fallback available)"

    for bin_name in ("ffmpeg", "ffprobe"):
        path = shutil.which(bin_name)
        checks[bin_name] = path if path else "MISSING"
        if not path:
            ok = False

    chrome_candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    chrome_found = None
    for c in chrome_candidates:
        if not c:
            continue
        try:
            if Path(c).exists():
                chrome_found = c
                break
        except OSError:
            continue
    checks["chrome"] = chrome_found or "fallback-to-playwright-chromium"
    checks["templates"] = "ok" if (TEMPLATES / "video.html").exists() and (TEMPLATES / "cover.html").exists() else "MISSING"

    print(json.dumps({"version": __version__, "ready": ok, "checks": checks}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def resolve_uri(base_dir: Path, raw_path: str) -> str:
    if not raw_path or raw_path.startswith(("http://", "https://", "file://", "data:")):
        return raw_path
    p = Path(raw_path)
    if not p.is_absolute():
        p = (base_dir / p).resolve()
    return p.as_uri()


def load_config(cfg_path: Path) -> dict:
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config file not found: {cfg_path}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base = cfg_path.resolve().parent
    resolved = copy.deepcopy(cfg)

    if resolved.get("brand", {}).get("logo"):
        resolved["brand"]["logo"] = resolve_uri(base, resolved["brand"]["logo"])
    for key in ("mainShot", "subShot"):
        if resolved.get("cover", {}).get(key):
            resolved["cover"][key] = resolve_uri(base, resolved["cover"][key])
    for sl in resolved.get("video", {}).get("slides", []):
        for media_key in ("image", "poster"):
            if sl.get(media_key):
                sl[media_key] = resolve_uri(base, sl[media_key])
        if sl.get("video"):
            vp = Path(sl["video"])
            if not vp.is_absolute():
                vp = (base / vp).resolve()
            sl["video"] = str(vp)
    return resolved


async def _launch_browser(pw, extra_args: list[str] | None = None):
    args = [
        "--allow-file-access-from-files",
        "--disable-web-security",
        "--force-color-profile=srgb",
        "--window-size=1920,1920",
    ]
    if extra_args:
        args.extend(extra_args)
    try:
        return await pw.chromium.launch(channel="chrome", headless=True, args=args)
    except Exception:
        return await pw.chromium.launch(headless=True, args=args)


def _collect_sfx_events(cfg: dict, style: str, duration: float) -> list[dict]:
    """Build UI micro-SFX timestamps aligned with video.html timeline."""
    v = cfg.get("video", {})
    sfx_opt = v.get("sfx")
    if sfx_opt is False:
        return []
    if sfx_opt is None and style != "clean-workflow":
        return []

    events: list[dict] = []
    sc = duration / 24.0
    t_hook_end = 3.43 * sc
    t_body_end = (20.60 if style == "clean-workflow" else 18.60) * sc
    slides = v.get("slides", [])
    slide_dur = (t_body_end - t_hook_end) / max(1, len(slides))

    hk = v.get("hook", {})
    if style == "clean-workflow" or hk.get("mode") == "typewriter":
        tw_text = hk.get("typewriterText") or cfg.get("brand", {}).get("tagline") or "Built for modern workflows"
        n_chars = min(len(tw_text), 26)
        type_span = max(0.4, t_hook_end * 0.58)
        for i in range(n_chars):
            events.append({"kind": "key", "t": 0.30 + (i / max(1, n_chars)) * type_span, "gain": 0.20})

    for idx, sl in enumerate(slides):
        t0 = t_hook_end + idx * slide_dur
        if style == "clean-workflow":
            ov_dur = min(1.05, slide_dur * 0.24)
            zoom_dur = min(0.45, slide_dur * 0.10)
            dt_start = t0 + ov_dur
            dt_dur = max(0.5, slide_dur - ov_dur - min(0.40, slide_dur * 0.09))
            events.append({"kind": "whoosh", "t": max(0.0, dt_start - zoom_dur * 0.8), "dur": 0.28, "gain": 0.13})
        else:
            dt_start = t0
            dt_dur = slide_dur
        for pt in sl.get("cursor", []):
            if pt.get("click"):
                events.append({"kind": "click", "t": dt_start + float(pt.get("t", 0.5)) * dt_dur, "gain": 0.30})
    return events


def prepare_clip_frames(cfg: dict, tmp_dir: Path, duration: float, style: str) -> dict:
    """Extract 30fps JPEG frames for any slide with type='clip' so Playwright renders deterministically."""
    slides = cfg.get("video", {}).get("slides", [])
    if not any(sl.get("type") == "clip" and sl.get("video") for sl in slides):
        return cfg
    updated = copy.deepcopy(cfg)
    sc = duration / 24.0
    t_hook_end = 3.43 * sc
    t_body_end = (20.60 if style == "clean-workflow" else 18.60) * sc
    slide_dur = (t_body_end - t_hook_end) / max(1, len(slides))
    clips_root = tmp_dir / "clips"
    clips_root.mkdir(parents=True, exist_ok=True)

    for idx, sl in enumerate(updated.get("video", {}).get("slides", [])):
        if sl.get("type") != "clip" or not sl.get("video"):
            continue
        src = Path(sl["video"])
        if not src.exists():
            raise FileNotFoundError(f"Slide clip video not found: {src}")
        out_sub = clips_root / f"slide_{idx:02d}"
        out_sub.mkdir(parents=True, exist_ok=True)
        clip_start = float(sl.get("clipStart", 0.0))
        clip_dur = float(sl.get("clipDuration", slide_dur + 0.5))
        speed = float(sl.get("speed", 1.0))
        vf = f"setpts=PTS/{speed:.4f},fps={FPS},scale='min(1600,iw)':-2"
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if clip_start > 0:
            cmd.extend(["-ss", f"{clip_start:.3f}"])
        cmd.extend(["-i", str(src), "-t", f"{clip_dur * speed:.3f}", "-vf", vf, "-q:v", "3", str(out_sub / "f_%04d.jpg")])
        subprocess.run(cmd, check=True)
        frames = sorted(out_sub.glob("f_*.jpg"))
        sl["_clipFrames"] = [p.as_uri() for p in frames]
        sl["_clipFps"] = FPS
        print(f"  [clip] slide {idx + 1}: extracted {len(frames)} frames from {src.name}", flush=True)
    return updated


def prepare_bgm(bgm_spec: str, duration: float, base_dir: Path, tmp_dir: Path, sfx_events: list[dict] | None = None) -> Path:
    """Return a stereo 48kHz WAV of exact `duration` seconds, optionally mixed with UI micro-SFX."""
    out_wav = tmp_dir / "bgm.wav"
    if bgm_spec in BGM_CHOICES:
        from . import bgm as bgm_mod

        src_wav = tmp_dir / f"bgm_{bgm_spec}.wav"
        if bgm_spec == "synthwave":
            bgm_mod.build_synthwave(src_wav)
        elif bgm_spec == "groove":
            bgm_mod.build_groove(src_wav)
        elif bgm_spec == "dawn":
            bgm_mod.build_dawn(src_wav)
        else:
            bgm_mod.build_upbeat(src_wav)
    else:
        src_wav = Path(bgm_spec)
        if not src_wav.is_absolute():
            src_wav = (base_dir / src_wav).resolve()
        if not src_wav.exists():
            raise FileNotFoundError(f"BGM file not found: {src_wav}")

    fade_start = max(0.0, duration - 0.8)
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-stream_loop", "-1", "-i", str(src_wav),
            "-t", f"{duration:.3f}",
            "-af", f"afade=t=out:st={fade_start:.3f}:d=0.8",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    if sfx_events:
        from . import bgm as bgm_mod
        mixed_wav = tmp_dir / "bgm_sfx.wav"
        return bgm_mod.overlay_sfx(out_wav, mixed_wav, sfx_events, duration)
    return out_wav


def _resolve_cover_styles(cfg: dict, style_arg: str | None, video_style: str | None = None) -> list[str]:
    if style_arg == "all":
        return list(COVER_STYLES)
    if style_arg in COVER_STYLES:
        return [style_arg]
    cfg_style = cfg.get("cover", {}).get("style")
    if cfg_style == "all":
        return list(COVER_STYLES)
    if cfg_style in COVER_STYLES:
        return [cfg_style]
    if video_style in DEFAULT_COVER_FOR_VIDEO_STYLE:
        return [DEFAULT_COVER_FOR_VIDEO_STYLE[video_style]]
    return ["xhs-viral"]


def _prepare_sharp_image(uri: str, out_dir: Path, max_dim: int) -> str:
    """Downscale oversized local images with Lanczos + subtle unsharp mask so Chrome renders crisp UI text."""
    if not uri or not uri.startswith("file://"):
        return uri
    try:
        from urllib.parse import unquote, urlparse
        from PIL import Image, ImageFilter
    except ImportError:
        return uri
    src = Path(unquote(urlparse(uri).path))
    if not src.exists():
        return uri
    try:
        with Image.open(src) as im:
            w, h = im.size
            if max(w, h) <= max_dim:
                return uri
            scale = max_dim / float(max(w, h))
            nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
            out_path = out_dir / f"{src.stem}_{nw}x{nh}.png"
            if not out_path.exists():
                resized = im.convert("RGBA").resize((nw, nh), Image.Resampling.LANCZOS)
                resized = resized.filter(ImageFilter.UnsharpMask(radius=0.65, percent=55, threshold=2))
                resized.save(out_path, format="PNG")
            return out_path.as_uri()
    except Exception:
        return uri


def _prepare_sharp_cfg(cfg: dict, tmp_dir: Path, max_dim: int = 2160) -> dict:
    """Return a copy of cfg whose oversized screenshots are pre-downscaled cleanly for sharp UI rendering."""
    img_dir = tmp_dir / "sharp_imgs"
    img_dir.mkdir(parents=True, exist_ok=True)
    updated = copy.deepcopy(cfg)
    for key in ("mainShot", "subShot"):
        if updated.get("cover", {}).get(key):
            updated["cover"][key] = _prepare_sharp_image(updated["cover"][key], img_dir, max_dim)
    for sl in updated.get("video", {}).get("slides", []):
        for media_key in ("image", "poster"):
            if sl.get(media_key):
                sl[media_key] = _prepare_sharp_image(sl[media_key], img_dir, max_dim)
    return updated


async def render_covers(
    cfg: dict,
    out_dir: Path,
    mode: str,
    style: str | None = None,
    layout: str | None = None,
    video_style: str | None = None,
) -> list[Path]:
    from playwright.async_api import async_playwright

    try:
        from PIL import Image, ImageFilter
        has_pil = True
    except ImportError:
        has_pil = False

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = cfg.get("slug", "promo")
    if mode == "both":
        modes = ["landscape", "portrait"]
    elif mode == "all":
        modes = ["landscape", "portrait", "square"]
    else:
        modes = [mode]
    styles_to_run = _resolve_cover_styles(cfg, style, video_style=video_style)
    multi_style = len(styles_to_run) > 1
    outputs: list[Path] = []
    tmp_dir = Path(tempfile.mkdtemp(prefix="publicity_cover_"))
    try:
        sharp_cfg = _prepare_sharp_cfg(cfg, tmp_dir, max_dim=2200)
        dpr = 2 if has_pil else 1
        async with async_playwright() as pw:
            browser = await _launch_browser(pw)
            for st in styles_to_run:
                for m in modes:
                    w, h = COVER_SIZES[m]
                    page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=dpr)
                    await page.goto((TEMPLATES / "cover.html").as_uri())
                    await page.evaluate("([cfg, m, st, ly]) => window.initCover(cfg, m, st, ly)", [sharp_cfg, m, st, layout])
                    out_name = f"{slug}-cover-{st}-{m}.png" if multi_style else f"{slug}-cover-{m}.png"
                    out_path = out_dir / out_name
                    if has_pil and dpr > 1:
                        hi_path = tmp_dir / f"{out_name}.2x.png"
                        await page.screenshot(path=str(hi_path))
                        with Image.open(hi_path) as im:
                            final_im = im.resize((w, h), Image.Resampling.LANCZOS)
                            final_im = final_im.filter(ImageFilter.UnsharpMask(radius=0.5, percent=40, threshold=2))
                            final_im.save(out_path, format="PNG")
                    else:
                        await page.screenshot(path=str(out_path))
                    eff_layout = layout or cfg.get("cover", {}).get("layout") or ("left" if m == "landscape" else "top")
                    print(f"[cover] {out_path} ({w}x{h}, style={st}, layout={eff_layout})", flush=True)
                    outputs.append(out_path)
                    await page.close()
            await browser.close()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return outputs


async def _video_worker(pw, cfg: dict, opts: dict, idx: int, frames: list[int], seg_path: Path):
    browser = await _launch_browser(pw, extra_args=["--hide-scrollbars"])
    page = await browser.new_page(viewport={"width": opts["w"], "height": opts["h"]}, device_scale_factor=1)
    await page.goto((TEMPLATES / "video.html").as_uri())
    await page.evaluate("([cfg, opts]) => window.initVideo(cfg, opts)", [cfg, opts])

    ff = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            str(seg_path),
        ],
        stdin=subprocess.PIPE,
    )
    for n, f in enumerate(frames):
        await page.evaluate(f"window.renderAt({f / FPS:.5f})")
        buf = await page.screenshot(type="png")
        await asyncio.to_thread(ff.stdin.write, buf)
        if n % 60 == 0:
            print(f"  [w{idx}] frame {f} ({n + 1}/{len(frames)})", flush=True)
    await asyncio.to_thread(ff.stdin.close)
    rc = await asyncio.to_thread(ff.wait)
    try:
        await asyncio.wait_for(browser.close(), timeout=8.0)
    except Exception:
        pass
    if rc != 0:
        raise RuntimeError(f"ffmpeg segment worker {idx} exited with code {rc}")


async def render_video(
    cfg: dict,
    cfg_dir: Path,
    out_dir: Path,
    style: str,
    aspect: str,
    duration: float,
    bgm: str | None,
    workers: int,
    stills: str | None,
    voiceover: bool | None = None,
    voice: str | None = None,
    tts_engine: str | None = None,
) -> list[Path]:
    from playwright.async_api import async_playwright
    from . import voiceover as vo_mod

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = cfg.get("slug", "promo")
    styles_to_run = list(STYLES) if style == "all" else [style]
    aspects = ["landscape", "portrait"] if aspect == "both" else [aspect]
    outputs: list[Path] = []

    for st in styles_to_run:
        bgm_choice = bgm or DEFAULT_BGM_FOR_STYLE.get(st, "synthwave")
        for asp in aspects:
            w, h = ASPECTS[asp]

            if stills:
                still_tmp = Path(tempfile.mkdtemp(prefix="publicity_still_"))
                try:
                    vo_plan = await vo_mod.build_voiceover_plan(
                        cfg, st, duration, cfg_dir, still_tmp,
                        force_enable=voiceover, voice_override=voice, engine_override=tts_engine,
                    )
                    eff_dur = vo_plan["duration"]
                    opts = {"style": st, "w": w, "h": h, "duration": eff_dur}
                    sharp_cfg = _prepare_sharp_cfg(cfg, still_tmp, max_dim=max(w, h) + 320)
                    if vo_plan["subtitles"]:
                        sharp_cfg["_subtitles"] = vo_plan["subtitles"]
                    if vo_plan["timings"]:
                        sharp_cfg["_segmentTimings"] = vo_plan["timings"]
                    async with async_playwright() as pw:
                        browser = await _launch_browser(pw)
                        page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                        await page.goto((TEMPLATES / "video.html").as_uri())
                        await page.evaluate("([cfg, opts]) => window.initVideo(cfg, opts)", [sharp_cfg, opts])
                        for ts in [float(x) for x in stills.split(",")]:
                            await page.evaluate(f"window.renderAt({ts:.5f})")
                            p = out_dir / f"{slug}-{st}-{asp}-t{ts:05.2f}.png"
                            await page.screenshot(path=str(p))
                            print(f"[still] {p}", flush=True)
                            outputs.append(p)
                        await browser.close()
                finally:
                    shutil.rmtree(still_tmp, ignore_errors=True)
                continue

            tmp_dir = Path(tempfile.mkdtemp(prefix="publicity_studio_"))
            try:
                vo_plan = await vo_mod.build_voiceover_plan(
                    cfg, st, duration, cfg_dir, tmp_dir,
                    force_enable=voiceover, voice_override=voice, engine_override=tts_engine,
                )
                eff_dur = vo_plan["duration"]
                opts = {"style": st, "w": w, "h": h, "duration": eff_dur}

                sfx_events = _collect_sfx_events(cfg, st, eff_dur)
                audio_wav = prepare_bgm(bgm_choice, eff_dur, cfg_dir, tmp_dir, sfx_events=sfx_events)
                if vo_plan["enabled"] and vo_plan["voiceover_wav"]:
                    mixed_wav = tmp_dir / "bgm_vo_mix.wav"
                    audio_wav = vo_mod.mix_voiceover_and_bgm(
                        audio_wav, vo_plan["voiceover_wav"], mixed_wav, eff_dur,
                        duck_db=vo_plan["bgm_duck_db"],
                    )

                render_cfg = prepare_clip_frames(cfg, tmp_dir, eff_dur, st)
                render_cfg = _prepare_sharp_cfg(render_cfg, tmp_dir, max_dim=max(w, h) + 320)
                if vo_plan["subtitles"]:
                    render_cfg["_subtitles"] = vo_plan["subtitles"]
                if vo_plan["timings"]:
                    render_cfg["_segmentTimings"] = vo_plan["timings"]

                total = int(round(eff_dur * FPS))
                chunk = (total + workers - 1) // workers
                segs: list[Path] = []
                async with async_playwright() as pw:
                    tasks = []
                    for i in range(workers):
                        fr = list(range(i * chunk, min(total, (i + 1) * chunk)))
                        if not fr:
                            continue
                        sp = tmp_dir / f"seg{i:02d}.mp4"
                        segs.append(sp)
                        tasks.append(_video_worker(pw, render_cfg, opts, i, fr, sp))
                    await asyncio.gather(*tasks)

                lst = tmp_dir / "concat.txt"
                lst.write_text("".join(f"file '{p}'\n" for p in segs), encoding="utf-8")
                bgm_tag = bgm_choice if bgm_choice in BGM_CHOICES else "custom"
                vo_tag = "-vo" if vo_plan["enabled"] else ""
                out_mp4 = out_dir / f"{slug}-{int(round(eff_dur))}s-{st}-{asp}-{bgm_tag}{vo_tag}.mp4"
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y",
                        "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-i", str(audio_wav),
                        "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-t", f"{eff_dur:.3f}", "-movflags", "+faststart", str(out_mp4),
                    ],
                    check=True,
                )
                print(
                    f"[video] {out_mp4} ({w}x{h}, {eff_dur:.1f}s, {st}, bgm={bgm_tag}, voiceover={'on' if vo_plan['enabled'] else 'off'})",
                    flush=True,
                )
                outputs.append(out_mp4)
            finally:
                shutil.rmtree(tmp_dir, ignore_errors=True)
    return outputs


def _prompt_choice(title: str, options: list[tuple[str, str]], default_idx: int = 0) -> str:
    """Simple interactive numbered menu for terminal users (zero external dependencies)."""
    print(f"\n\033[1m{title}\033[0m")
    for idx, (val, label) in enumerate(options, 1):
        mark = " \033[32m(默认)\033[0m" if idx - 1 == default_idx else ""
        print(f"  [{idx}] {label}{mark}")
    while True:
        try:
            raw = input(f"请选择 [1-{len(options)}] (直接回车选 {default_idx + 1}): ").strip()
        except EOFError:
            return options[default_idx][0]
        if not raw:
            return options[default_idx][0]
        if raw.isdigit():
            i = int(raw) - 1
            if 0 <= i < len(options):
                return options[i][0]
        for val, _ in options:
            if raw.lower() == val.lower():
                return val
        print(f"  请输入 1-{len(options)} 之间的数字或选项 ID。")


def prompt_interactive_options(cfg: dict, args) -> dict:
    """Interactive pre-render wizard allowing users to choose style, aspect, voiceover, and BGM."""
    from . import voiceover as vo_mod

    vcfg = cfg.get("video", {})
    brand_name = cfg.get("brand", {}).get("name") or cfg.get("slug", "Product")
    print(f"\n\033[1;36m✦ Publicity Studio 交互式渲染配置 — {brand_name}\033[0m")

    # 1. Visual Style
    style_opts = [(item["id"], f"{item['id']:<18} {item['name']} — {item['desc']}") for item in STYLE_CATALOG]
    style_opts.append(("all", f"{'all':<18} 全部 5 种风格一次生成"))
    cur_style = args.style or vcfg.get("style", "dawn-keynote")
    default_style_idx = next((i for i, (v, _) in enumerate(style_opts) if v == cur_style), 0)
    chosen_style = _prompt_choice("1. 请选择视频视觉风格：", style_opts, default_idx=default_style_idx)

    # 2. Aspect Ratio
    aspect_opts = [
        ("landscape", "landscape (16:9 横屏 1920×1080 — 官网/B站/YouTube/公众号)"),
        ("portrait", "portrait  (9:16 竖屏 1080×1920 — 抖音/视频号/小红书)"),
        ("both", "both      (横屏 + 竖屏同时生成)"),
    ]
    default_asp_idx = next((i for i, (v, _) in enumerate(aspect_opts) if v == args.aspect), 0)
    chosen_aspect = _prompt_choice("2. 请选择画幅比例：", aspect_opts, default_idx=default_asp_idx)

    # 3. Voiceover & Voice
    has_vo = vo_mod.has_voiceover_content(cfg)
    vo_default_on = (args.voiceover is True) or (args.voiceover is None and (has_vo or chosen_style == "dawn-keynote"))
    vo_opts = [
        ("on", "开启口播配音 + 双语毛玻璃字幕 + BGM 自动闪避"),
        ("off", "关闭口播（纯画面 + 音乐/音效）"),
    ]
    vo_choice = _prompt_choice("3. 是否开启 AI 口播配音与字幕：", vo_opts, default_idx=0 if vo_default_on else 1)
    chosen_vo = vo_choice == "on"
    chosen_voice = args.voice or (vcfg.get("voiceover") or {}).get("voice", "zh-CN-YunxiNeural")
    chosen_engine = args.tts_engine or (vcfg.get("voiceover") or {}).get("engine", "edge-tts")
    if chosen_vo:
        voice_opts = [(v["id"], f"{v['id']:<22} {v['label']}") for v in vo_mod.RECOMMENDED_VOICES]
        default_v_idx = next((i for i, (v, _) in enumerate(voice_opts) if v == chosen_voice), 0)
        chosen_voice = _prompt_choice("4. 请选择口播音色：", voice_opts, default_idx=default_v_idx)
        selected_meta = next((v for v in vo_mod.RECOMMENDED_VOICES if v["id"] == chosen_voice), None)
        if selected_meta:
            chosen_engine = selected_meta["engine"]

    # 4. BGM
    rec_bgm = DEFAULT_BGM_FOR_STYLE.get(chosen_style, "dawn") if chosen_style != "all" else "auto"
    bgm_opts = [
        ("auto", f"自动匹配风格默认配乐（当前推荐：{rec_bgm}）"),
        ("dawn", "dawn      — 破晓环境钢琴 + 温暖铺底（最适合口播解说）"),
        ("groove", "groove    — 现代律动 Funk（适合工作流演示）"),
        ("synthwave", "synthwave — 深色科技合成器（适合暗黑电影风）"),
        ("upbeat", "upbeat    — 轻快未来流行（适合灵动岛/杂志撞色）"),
    ]
    bgm_step = 5 if chosen_vo else 4
    chosen_bgm_raw = _prompt_choice(f"{bgm_step}. 请选择背景音乐（BGM）：", bgm_opts, default_idx=0)
    chosen_bgm = None if chosen_bgm_raw == "auto" else chosen_bgm_raw

    print(
        f"\n\033[1m确认渲染参数：\033[0m风格={chosen_style} | 画幅={chosen_aspect} | "
        f"口播={'开启 (' + chosen_voice + ')' if chosen_vo else '关闭'} | BGM={chosen_bgm or rec_bgm}"
    )
    try:
        go = input("确认开始渲染？[Y/n]: ").strip().lower()
    except EOFError:
        go = "y"
    if go in ("n", "no"):
        print("已取消渲染。")
        sys.exit(0)

    return {
        "style": chosen_style,
        "aspect": chosen_aspect,
        "voiceover": chosen_vo,
        "voice": chosen_voice if chosen_vo else None,
        "tts_engine": chosen_engine if chosen_vo else None,
        "bgm": chosen_bgm,
    }


def main(argv: list[str] | None = None):
    ap = argparse.ArgumentParser(
        prog="publicity-studio",
        description="Universal Product Publicity Video & Cover Generator",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="Verify Python, Playwright, Chrome, ffmpeg, and numpy dependencies")
    sub.add_parser("styles", help="List all built-in video styles with descriptions and default BGMs")
    sub.add_parser("voices", help="List recommended Chinese & English voiceover voices")

    p_init = sub.add_parser("init", help="Create a starter JSON config for a new product")
    p_init.add_argument("output", help="Output JSON file path (e.g. my-app.json)")

    p_cov = sub.add_parser("cover", help="Render Douyin & Xiaohongshu HD covers (4:3, 3:4, 1:1)")
    p_cov.add_argument("--config", required=True, help="Path to product JSON config")
    p_cov.add_argument("--out", default="./dist", help="Output directory")
    p_cov.add_argument("--mode", choices=["both", "landscape", "portrait", "square", "all"], default="both")
    p_cov.add_argument(
        "--style",
        choices=["xhs-viral", "xhs-clean", "dark-impact", "editorial-bold", "all"],
        help="Cover visual style (default from config or xhs-viral; 'all' renders all 4 styles)",
    )
    p_cov.add_argument(
        "--layout",
        choices=["auto", "top", "left", "bottom"],
        help="Title placement per Douyin guidelines: top, left, bottom, or auto (3:4->top, 4:3->left)",
    )

    p_vid = sub.add_parser("video", help="Render promo video(s) or preview stills")
    p_vid.add_argument("--config", required=True, help="Path to product JSON config")
    p_vid.add_argument("--out", default="./dist", help="Output directory")
    p_vid.add_argument(
        "--style",
        choices=[*STYLES, "all"],
        help="Override visual style (or 'all' to render all 5 styles)",
    )
    p_vid.add_argument("--aspect", choices=["landscape", "portrait", "both"], default="landscape")
    p_vid.add_argument("--duration", type=float, help="Duration in seconds (default from config or 24)")
    p_vid.add_argument("--bgm", help="Built-in 'dawn' | 'synthwave' | 'upbeat' | 'groove' or path to MP3/WAV/MP4")
    p_vid.add_argument("--workers", type=int, default=4, help="Parallel Chrome render workers")
    p_vid.add_argument("--stills", help="Comma-separated timestamps to render preview PNGs instead of MP4")
    p_vid.add_argument("--no-sfx", action="store_true", help="Disable synthesized UI micro-SFX (typewriter/click/whoosh)")
    p_vid.add_argument("--voiceover", dest="voiceover", action="store_true", default=None, help="Enable AI voiceover narration + bilingual subtitles")
    p_vid.add_argument("--no-voiceover", dest="voiceover", action="store_false", help="Disable voiceover narration")
    p_vid.add_argument("--voice", help="TTS voice ID (e.g. zh-CN-YunxiNeural, zh-CN-XiaoxiaoNeural, Tingting)")
    p_vid.add_argument("--tts-engine", choices=["edge-tts", "macos-say"], help="Voiceover TTS engine")
    p_vid.add_argument("-i", "--interactive", action="store_true", help="Interactively choose style, aspect, voiceover, and BGM before rendering")
    p_vid.add_argument("-y", "--yes", action="store_true", help="Skip interactive prompts and use config/CLI defaults")

    p_bgm = sub.add_parser("bgm", help="Generate standalone royalty-free 105-BPM background music")
    p_bgm.add_argument("--style", choices=list(BGM_CHOICES), default="synthwave")
    p_bgm.add_argument("--duration", type=float, default=24.0)
    p_bgm.add_argument("--out", required=True, help="Output WAV path")

    p_all = sub.add_parser("all", help="Render both covers and video from config")
    p_all.add_argument("--config", required=True)
    p_all.add_argument("--out", default="./dist")
    p_all.add_argument("--style", choices=[*STYLES, "all"])
    p_all.add_argument("--no-sfx", action="store_true", help="Disable synthesized UI micro-SFX")
    p_all.add_argument("--voiceover", dest="voiceover", action="store_true", default=None, help="Enable AI voiceover narration + bilingual subtitles")
    p_all.add_argument("--no-voiceover", dest="voiceover", action="store_false", help="Disable voiceover narration")
    p_all.add_argument("--voice", help="TTS voice ID (e.g. zh-CN-YunxiNeural)")
    p_all.add_argument("--tts-engine", choices=["edge-tts", "macos-say"], help="Voiceover TTS engine")
    p_all.add_argument("-i", "--interactive", action="store_true", help="Interactively choose style, aspect, voiceover, and BGM before rendering")
    p_all.add_argument("-y", "--yes", action="store_true", help="Skip interactive prompts and use config/CLI defaults")
    p_all.add_argument(
        "--cover-style",
        choices=["xhs-viral", "xhs-clean", "dark-impact", "editorial-bold", "all"],
        help="Override cover visual style (defaults to config cover.style or auto-matched to video style)",
    )
    p_all.add_argument("--cover-mode", choices=["both", "landscape", "portrait", "square", "all"], default="both")
    p_all.add_argument("--cover-layout", choices=["auto", "top", "left", "bottom"], help="Override cover title placement")
    p_all.add_argument("--aspect", choices=["landscape", "portrait", "both"], default="landscape")
    p_all.add_argument("--duration", type=float)
    p_all.add_argument("--bgm")
    p_all.add_argument("--workers", type=int, default=4)

    args = ap.parse_args(argv)

    if args.cmd == "check":
        sys.exit(run_check())

    if args.cmd == "styles":
        print(json.dumps(STYLE_CATALOG, ensure_ascii=False, indent=2))
        return

    if args.cmd == "voices":
        from . import voiceover as vo_mod
        print(json.dumps(vo_mod.RECOMMENDED_VOICES, ensure_ascii=False, indent=2))
        return

    if args.cmd == "init":
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(STARTER_CONFIG, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Created starter config: {p}")
        return

    if args.cmd == "bgm":
        tmp = Path(tempfile.mkdtemp(prefix="publicity_bgm_"))
        try:
            wav = prepare_bgm(args.style, args.duration, Path.cwd(), tmp)
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(wav, out_p)
            print(f"[bgm] {out_p} ({args.style}, {args.duration}s)")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return

    cfg_path = Path(args.config).resolve()
    cfg = load_config(cfg_path)
    out_dir = Path(args.out).resolve()
    vcfg = cfg.get("video", {})

    if getattr(args, "no_sfx", False):
        cfg.setdefault("video", {})["sfx"] = False

    if args.cmd == "cover":
        asyncio.run(render_covers(cfg, out_dir, args.mode, style=args.style, layout=args.layout))
    elif args.cmd in ("video", "all"):
        should_prompt = getattr(args, "interactive", False) or (
            not getattr(args, "yes", False)
            and args.style is None
            and getattr(args, "stills", None) is None
            and sys.stdin.isatty()
        )
        if should_prompt:
            picked = prompt_interactive_options(cfg, args)
            chosen_style = picked["style"]
            chosen_aspect = picked["aspect"]
            chosen_bgm = picked["bgm"]
            chosen_vo = picked["voiceover"]
            chosen_voice = picked["voice"]
            chosen_engine = picked["tts_engine"]
        else:
            chosen_style = args.style or vcfg.get("style", "dark-cinema")
            chosen_aspect = args.aspect
            chosen_bgm = args.bgm if args.bgm else (None if chosen_style == "all" else vcfg.get("bgm"))
            chosen_vo = args.voiceover
            chosen_voice = args.voice
            chosen_engine = args.tts_engine

        if args.cmd == "all":
            asyncio.run(render_covers(cfg, out_dir, args.cover_mode, style=args.cover_style, layout=args.cover_layout, video_style=chosen_style))
        asyncio.run(render_video(
            cfg, cfg_path.parent, out_dir,
            style=chosen_style,
            aspect=chosen_aspect,
            duration=args.duration or float(vcfg.get("duration", 24)),
            bgm=chosen_bgm,
            workers=args.workers,
            stills=getattr(args, "stills", None),
            voiceover=chosen_vo,
            voice=chosen_voice,
            tts_engine=chosen_engine,
        ))


if __name__ == "__main__":
    main()
