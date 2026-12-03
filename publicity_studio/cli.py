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

STYLES = ("pastel-island", "dark-cinema", "kinetic-editorial")
DEFAULT_BGM_FOR_STYLE = {
    "pastel-island": "upbeat",
    "dark-cinema": "synthwave",
    "kinetic-editorial": "upbeat",
}

ASPECTS = {
    "landscape": (1920, 1080),
    "portrait": (1080, 1920),
}
COVER_SIZES = {
    "landscape": (1200, 900),
    "portrait": (900, 1200),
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
    chrome_found = next((c for c in chrome_candidates if c and Path(c).exists()), None)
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
        if sl.get("image"):
            sl["image"] = resolve_uri(base, sl["image"])
    return resolved


async def _launch_browser(pw, extra_args: list[str] | None = None):
    args = [
        "--allow-file-access-from-files",
        "--disable-web-security",
        "--force-color-profile=srgb",
    ]
    if extra_args:
        args.extend(extra_args)
    try:
        return await pw.chromium.launch(channel="chrome", headless=True, args=args)
    except Exception:
        return await pw.chromium.launch(headless=True, args=args)


def prepare_bgm(bgm_spec: str, duration: float, base_dir: Path, tmp_dir: Path) -> Path:
    """Return a stereo 48kHz WAV of exact `duration` seconds."""
    out_wav = tmp_dir / "bgm.wav"
    if bgm_spec in ("synthwave", "upbeat"):
        from . import bgm as bgm_mod

        src_wav = tmp_dir / f"bgm_{bgm_spec}.wav"
        if bgm_spec == "synthwave":
            bgm_mod.build_synthwave(src_wav)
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
    return out_wav


async def render_covers(cfg: dict, out_dir: Path, mode: str) -> list[Path]:
    from playwright.async_api import async_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = cfg.get("slug", "promo")
    modes = ["landscape", "portrait"] if mode == "both" else [mode]
    outputs: list[Path] = []
    async with async_playwright() as pw:
        browser = await _launch_browser(pw)
        for m in modes:
            w, h = COVER_SIZES[m]
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            await page.goto((TEMPLATES / "cover.html").as_uri())
            await page.evaluate("([cfg, m]) => window.initCover(cfg, m)", [cfg, m])
            out_path = out_dir / f"{slug}-cover-{m}.png"
            await page.screenshot(path=str(out_path))
            print(f"[cover] {out_path} ({w}x{h})", flush=True)
            outputs.append(out_path)
            await page.close()
        await browser.close()
    return outputs


async def _video_worker(pw, cfg: dict, opts: dict, idx: int, frames: list[int], seg_path: Path):
    browser = await _launch_browser(pw, extra_args=["--hide-scrollbars"])
    page = await browser.new_page(viewport={"width": opts["w"], "height": opts["h"]}, device_scale_factor=1)
    await page.goto((TEMPLATES / "video.html").as_uri())
    await page.evaluate("([cfg, opts]) => window.initVideo(cfg, opts)", [cfg, opts])

    ff = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            str(seg_path),
        ],
        stdin=subprocess.PIPE,
    )
    for n, f in enumerate(frames):
        await page.evaluate(f"window.renderAt({f / FPS:.5f})")
        buf = await page.screenshot(type="jpeg", quality=95)
        ff.stdin.write(buf)
        if n % 60 == 0:
            print(f"  [w{idx}] frame {f} ({n + 1}/{len(frames)})", flush=True)
    ff.stdin.close()
    rc = ff.wait()
    await browser.close()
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
) -> list[Path]:
    from playwright.async_api import async_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = cfg.get("slug", "promo")
    styles_to_run = list(STYLES) if style == "all" else [style]
    aspects = ["landscape", "portrait"] if aspect == "both" else [aspect]
    outputs: list[Path] = []

    for st in styles_to_run:
        bgm_choice = bgm or DEFAULT_BGM_FOR_STYLE.get(st, "synthwave")
        for asp in aspects:
            w, h = ASPECTS[asp]
            opts = {"style": st, "w": w, "h": h, "duration": duration}

            if stills:
                async with async_playwright() as pw:
                    browser = await _launch_browser(pw)
                    page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                    await page.goto((TEMPLATES / "video.html").as_uri())
                    await page.evaluate("([cfg, opts]) => window.initVideo(cfg, opts)", [cfg, opts])
                    for ts in [float(x) for x in stills.split(",")]:
                        await page.evaluate(f"window.renderAt({ts:.5f})")
                        p = out_dir / f"{slug}-{st}-{asp}-t{ts:05.2f}.png"
                        await page.screenshot(path=str(p))
                        print(f"[still] {p}", flush=True)
                        outputs.append(p)
                    await browser.close()
                continue

            tmp_dir = Path(tempfile.mkdtemp(prefix="publicity_studio_"))
            try:
                bgm_wav = prepare_bgm(bgm_choice, duration, cfg_dir, tmp_dir)
                total = int(round(duration * FPS))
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
                        tasks.append(_video_worker(pw, cfg, opts, i, fr, sp))
                    await asyncio.gather(*tasks)

                lst = tmp_dir / "concat.txt"
                lst.write_text("".join(f"file '{p}'\n" for p in segs), encoding="utf-8")
                bgm_tag = bgm_choice if bgm_choice in ("synthwave", "upbeat") else "custom"
                out_mp4 = out_dir / f"{slug}-{int(round(duration))}s-{st}-{asp}-{bgm_tag}.mp4"
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y",
                        "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-i", str(bgm_wav),
                        "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out_mp4),
                    ],
                    check=True,
                )
                print(f"[video] {out_mp4} ({w}x{h}, {duration}s, {st}, bgm={bgm_tag})", flush=True)
                outputs.append(out_mp4)
            finally:
                shutil.rmtree(tmp_dir, ignore_errors=True)
    return outputs


def main(argv: list[str] | None = None):
    ap = argparse.ArgumentParser(
        prog="publicity-studio",
        description="Universal Product Publicity Video & Cover Generator",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="Verify Python, Playwright, Chrome, ffmpeg, and numpy dependencies")

    p_init = sub.add_parser("init", help="Create a starter JSON config for a new product")
    p_init.add_argument("output", help="Output JSON file path (e.g. my-app.json)")

    p_cov = sub.add_parser("cover", help="Render 4:3 landscape & 3:4 portrait Douyin-standard covers")
    p_cov.add_argument("--config", required=True, help="Path to product JSON config")
    p_cov.add_argument("--out", default="./dist", help="Output directory")
    p_cov.add_argument("--mode", choices=["both", "landscape", "portrait"], default="both")

    p_vid = sub.add_parser("video", help="Render promo video(s) or preview stills")
    p_vid.add_argument("--config", required=True, help="Path to product JSON config")
    p_vid.add_argument("--out", default="./dist", help="Output directory")
    p_vid.add_argument(
        "--style",
        choices=["pastel-island", "dark-cinema", "kinetic-editorial", "all"],
        help="Override visual style (or 'all' to render all 3 styles)",
    )
    p_vid.add_argument("--aspect", choices=["landscape", "portrait", "both"], default="landscape")
    p_vid.add_argument("--duration", type=float, help="Duration in seconds (default from config or 24)")
    p_vid.add_argument("--bgm", help="Built-in 'synthwave' | 'upbeat' or path to MP3/WAV/MP4")
    p_vid.add_argument("--workers", type=int, default=4, help="Parallel Chrome render workers")
    p_vid.add_argument("--stills", help="Comma-separated timestamps to render preview PNGs instead of MP4")

    p_bgm = sub.add_parser("bgm", help="Generate standalone royalty-free 105-BPM background music")
    p_bgm.add_argument("--style", choices=["synthwave", "upbeat"], default="synthwave")
    p_bgm.add_argument("--duration", type=float, default=24.0)
    p_bgm.add_argument("--out", required=True, help="Output WAV path")

    p_all = sub.add_parser("all", help="Render both covers and video from config")
    p_all.add_argument("--config", required=True)
    p_all.add_argument("--out", default="./dist")
    p_all.add_argument("--style", choices=["pastel-island", "dark-cinema", "kinetic-editorial", "all"])
    p_all.add_argument("--aspect", choices=["landscape", "portrait", "both"], default="landscape")
    p_all.add_argument("--duration", type=float)
    p_all.add_argument("--bgm")
    p_all.add_argument("--workers", type=int, default=4)

    args = ap.parse_args(argv)

    if args.cmd == "check":
        sys.exit(run_check())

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

    if args.cmd == "cover":
        asyncio.run(render_covers(cfg, out_dir, args.mode))
    elif args.cmd == "video":
        chosen_style = args.style or vcfg.get("style", "dark-cinema")
        chosen_bgm = args.bgm if args.bgm else (None if chosen_style == "all" else vcfg.get("bgm"))
        asyncio.run(render_video(
            cfg, cfg_path.parent, out_dir,
            style=chosen_style,
            aspect=args.aspect,
            duration=args.duration or float(vcfg.get("duration", 24)),
            bgm=chosen_bgm,
            workers=args.workers,
            stills=args.stills,
        ))
    elif args.cmd == "all":
        chosen_style = args.style or vcfg.get("style", "dark-cinema")
        chosen_bgm = args.bgm if args.bgm else (None if chosen_style == "all" else vcfg.get("bgm"))
        asyncio.run(render_covers(cfg, out_dir, "both"))
        asyncio.run(render_video(
            cfg, cfg_path.parent, out_dir,
            style=chosen_style,
            aspect=args.aspect,
            duration=args.duration or float(vcfg.get("duration", 24)),
            bgm=chosen_bgm,
            workers=args.workers,
            stills=None,
        ))


if __name__ == "__main__":
    main()
