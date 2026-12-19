#!/usr/bin/env python3
"""Voiceover (TTS / custom audio) synthesis, timeline alignment, and BGM ducking.

Supports:
  1. edge-tts  — Free Microsoft Neural TTS (e.g. zh-CN-YunxiNeural, zh-CN-XiaoxiaoNeural)
  2. macos-say — Offline macOS `/usr/bin/say` fallback (zero network required)
  3. custom    — User-supplied per-scene or full-track WAV/MP3/M4A files

Produces:
  - A 48kHz stereo voiceover WAV track with speech loudness normalization (-16 LUFS)
  - Frame-accurate bilingual subtitle cues for templates/video.html
  - Optional auto-timed scene durations so narration is never truncated
  - Smooth envelope-based BGM ducking whenever speech is active
"""
from __future__ import annotations

import asyncio
import json
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

SR = 48000

RECOMMENDED_VOICES: list[dict[str, str]] = [
    {
        "id": "zh-CN-YunxiNeural",
        "label": "云希 · 沉稳温暖男声（推荐，适合发布会/产品解说）",
        "engine": "edge-tts",
        "lang": "zh-CN",
    },
    {
        "id": "zh-CN-XiaoxiaoNeural",
        "label": "晓晓 · 自然亲和女声（适合效率工具/生活方式产品）",
        "engine": "edge-tts",
        "lang": "zh-CN",
    },
    {
        "id": "zh-CN-YunjianNeural",
        "label": "云健 · 磁性专题男声（适合硬核科技/极客产品）",
        "engine": "edge-tts",
        "lang": "zh-CN",
    },
    {
        "id": "zh-CN-XiaoyiNeural",
        "label": "晓伊 · 轻快柔和女声（适合设计工具/轻量应用）",
        "engine": "edge-tts",
        "lang": "zh-CN",
    },
    {
        "id": "en-US-AndrewNeural",
        "label": "Andrew · Warm English Keynote Male",
        "engine": "edge-tts",
        "lang": "en-US",
    },
    {
        "id": "en-US-AvaNeural",
        "label": "Ava · Crisp English Keynote Female",
        "engine": "edge-tts",
        "lang": "en-US",
    },
    {
        "id": "Tingting",
        "label": "Tingting · macOS 离线中文女声（无需网络）",
        "engine": "macos-say",
        "lang": "zh-CN",
    },
]


def probe_audio_duration(path: Path) -> float:
    """Return exact audio duration in seconds via ffprobe (falls back to wave header)."""
    if not path.exists() or path.stat().st_size == 0:
        return 0.0
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    raw = (res.stdout or "").strip()
    try:
        val = float(raw)
        if val > 0:
            return val
    except ValueError:
        pass
    try:
        import wave
        with wave.open(str(path), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            return frames / float(rate) if rate else 0.0
    except Exception:
        return 0.0


def _estimate_speech_duration(text: str) -> float:
    """Estimate natural Chinese/English speech duration in seconds (~4.6 CJK chars/sec)."""
    clean = (text or "").strip()
    if not clean:
        return 0.0
    return round(max(1.8, len(clean) / 4.6), 2)


def _convert_to_wav48(src: Path, dst: Path) -> Path:
    """Convert any audio file to 48kHz stereo PCM WAV with leading and trailing silence trimmed."""
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src),
            "-af", (
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
                "areverse,"
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
                "areverse"
            ),
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(dst),
        ],
        check=True,
    )
    return dst


def _find_edge_tts_cli() -> str | None:
    """Locate an installed edge-tts CLI binary (e.g., from `uv tool install -U edge-tts`)."""
    found = shutil.which("edge-tts")
    if found:
        return found
    local_bin = Path.home() / ".local" / "bin" / "edge-tts"
    if local_bin.exists():
        return str(local_bin)
    return None


async def _synth_edge_tts(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    cli_bin = _find_edge_tts_cli()
    if cli_bin:
        cmd = [
            cli_bin,
            f"--voice={voice}",
            f"--rate={rate}",
            f"--pitch={pitch}",
            "--text",
            text,
            "--write-media",
            str(out_mp3),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and out_mp3.exists() and out_mp3.stat().st_size > 0:
            return
        # Fall through to Python library if CLI failed
        cli_err = (res.stderr or res.stdout or f"exit {res.returncode}").strip()
    else:
        cli_err = ""

    try:
        import edge_tts

        comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        await comm.save(str(out_mp3))
    except Exception as exc:
        if cli_err:
            raise RuntimeError(f"CLI: {cli_err}; Python: {exc}") from exc
        raise


def _synth_macos_say(text: str, out_aiff: Path, voice: str | None = None, rate_wpm: int = 190) -> None:
    if platform.system() != "Darwin" or not shutil.which("say"):
        raise RuntimeError("macos-say is only available on macOS with /usr/bin/say")
    cmd = ["say", "-o", str(out_aiff), "-r", str(rate_wpm)]
    if voice and not voice.endswith("Neural"):
        cmd.extend(["-v", voice])
    elif any("\u4e00" <= ch <= "\u9fff" for ch in text):
        cmd.extend(["-v", "Tingting"])
    cmd.append(text)
    subprocess.run(cmd, check=True)


async def synthesize_clip(
    text: str,
    out_wav: Path,
    *,
    engine: str = "edge-tts",
    voice: str = "zh-CN-YunxiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    custom_audio: Path | None = None,
) -> Path:
    """Synthesize or load a single voiceover clip as 48kHz stereo WAV."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if custom_audio and custom_audio.exists():
        return _convert_to_wav48(custom_audio, out_wav)

    if engine == "edge-tts":
        mp3_tmp = out_wav.with_suffix(".mp3")
        try:
            await _synth_edge_tts(text, mp3_tmp, voice=voice, rate=rate, pitch=pitch)
            return _convert_to_wav48(mp3_tmp, out_wav)
        except Exception as exc:
            # Graceful fallback to macOS offline say when offline or edge-tts unavailable
            if platform.system() == "Darwin" and shutil.which("say"):
                print(f"  [voiceover] edge-tts unavailable ({exc}), falling back to macOS say", flush=True)
                aiff_tmp = out_wav.with_suffix(".aiff")
                _synth_macos_say(text, aiff_tmp, voice="Tingting" if voice.startswith("zh") else None)
                return _convert_to_wav48(aiff_tmp, out_wav)
            raise
    elif engine == "macos-say":
        aiff_tmp = out_wav.with_suffix(".aiff")
        _synth_macos_say(text, aiff_tmp, voice=voice)
        return _convert_to_wav48(aiff_tmp, out_wav)
    else:
        raise ValueError(f"Unsupported TTS engine: {engine}")


def has_voiceover_content(cfg: dict) -> bool:
    """Return True if config has voiceover enabled or narration text defined."""
    v = cfg.get("video", {})
    vo = v.get("voiceover") or {}
    if vo.get("enabled") is False:
        return False
    if vo.get("enabled") is True:
        return True
    if vo.get("audio") or vo.get("cues"):
        return True
    if (v.get("hook") or {}).get("narration"):
        return True
    for sl in v.get("slides", []):
        if sl.get("narration") or (sl.get("chapter") or {}).get("narration"):
            return True
    fin = v.get("finale") or {}
    if fin.get("narration") or fin.get("endNarration"):
        return True
    return False


def _resolve_local_audio(base_dir: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = (base_dir / p).resolve()
    return p if p.exists() else None


def _read_wav_f32(path: Path) -> np.ndarray:
    """Read 48kHz stereo PCM WAV into float32 numpy array of shape (N, 2)."""
    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"],
        capture_output=True,
        check=True,
    )
    arr = np.frombuffer(res.stdout, dtype=np.float32)
    if len(arr) % 2 == 1:
        arr = arr[:-1]
    return arr.reshape(-1, 2).copy()


def _write_wav_f32(buf: np.ndarray, out_wav: Path, loudnorm: str | None = None) -> Path:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_tmp = out_wav.parent / (out_wav.stem + "_raw.wav")
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
            "-c:a", "pcm_s16le", str(raw_tmp),
        ],
        input=np.clip(buf, -0.98, 0.98).astype(np.float32).tobytes(),
        check=True,
    )
    if loudnorm:
        try:
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-i", str(raw_tmp),
                    "-af", loudnorm,
                    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
                ],
                check=True,
            )
        finally:
            raw_tmp.unlink(missing_ok=True)
    else:
        shutil.move(str(raw_tmp), str(out_wav))
    return out_wav


def _auto_narration_for_segment(cfg: dict, kind: str, sl: dict | None = None) -> str:
    """Generate clean fallback Chinese narration if voiceover is forced on without explicit narration."""
    b = cfg.get("brand", {})
    v = cfg.get("video", {})
    if kind == "hook":
        hk = v.get("hook", {})
        return hk.get("narration") or b.get("tagline") or b.get("name", "")
    if kind == "chapter" and sl:
        ch = sl.get("chapter") or {}
        return ch.get("narration") or ""
    if kind == "slide" and sl:
        if sl.get("narration"):
            return sl["narration"]
        title = (sl.get("title") or "").replace("<br>", "，").replace("<br/>", "，").replace("<br />", "，")
        # Strip simple HTML tags
        import re
        title = re.sub(r"<[^>]+>", "", title).strip()
        sub = (sl.get("sub") or "").strip()
        return f"{title}。{sub}" if sub else title
    if kind == "finale":
        fin = v.get("finale") or {}
        if fin.get("narration"):
            return fin["narration"]
        import re
        stmt = re.sub(r"<[^>]+>", "", (fin.get("statement") or "").replace("<br>", "，")).strip()
        return stmt
    if kind == "end":
        fin = v.get("finale") or {}
        if fin.get("endNarration"):
            return fin["endNarration"]
        return f"{b.get('name', '')}，欢迎体验。"
    return ""


async def build_voiceover_plan(
    cfg: dict,
    style: str,
    base_duration: float,
    cfg_dir: Path,
    tmp_dir: Path,
    *,
    force_enable: bool | None = None,
    voice_override: str | None = None,
    engine_override: str | None = None,
) -> dict[str, Any]:
    """Synthesize voiceover clips, align scene timings, and return subtitle cues + voiceover WAV.

    Returns dict:
      {
        "enabled": bool,
        "duration": float,              # possibly adjusted if autoTiming is enabled
        "voiceover_wav": Path | None,   # 48kHz stereo WAV aligned to full video duration
        "subtitles": list[dict],        # [{start, end, zh, en}, ...]
        "timings": dict | None,         # per-scene {hook, slides: [{chapter?, t0, t1}], finale?, end}
        "bgm_duck_db": float,
      }
    """
    v = cfg.get("video", {})
    vo = v.get("voiceover") or {}

    if force_enable is False or (force_enable is None and not has_voiceover_content(cfg)):
        return {
            "enabled": False,
            "duration": base_duration,
            "voiceover_wav": None,
            "subtitles": [],
            "timings": None,
            "bgm_duck_db": -14.0,
        }

    engine = engine_override or vo.get("engine", "edge-tts")
    voice = voice_override or vo.get("voice", "zh-CN-YunxiNeural")
    rate = vo.get("rate", "+0%")
    pitch = vo.get("pitch", "+0Hz")
    bgm_duck_db = float(vo.get("bgmDuckDb", -14.0))
    show_subs = vo.get("subtitles", True) is not False
    auto_timing = vo.get("autoTiming", True) is not False
    pace = str(vo.get("pace", "normal")).lower()
    is_fast = pace == "fast"
    lead_override = vo.get("leadIn")
    tail_pad_default = 0.14 if is_fast else 0.45
    tail_pad = float(vo.get("gap", tail_pad_default))

    vo_dir = tmp_dir / "voiceover"
    vo_dir.mkdir(parents=True, exist_ok=True)

    # Case A: Single pre-recorded full voiceover file + optional manual cues
    full_audio = _resolve_local_audio(cfg_dir, vo.get("audio"))
    if full_audio:
        full_wav = _convert_to_wav48(full_audio, vo_dir / "full_vo.wav")
        audio_dur = probe_audio_duration(full_wav)
        final_dur = max(base_duration, audio_dur + 0.5) if auto_timing else base_duration
        subtitles = []
        if show_subs:
            for c in vo.get("cues", []):
                subtitles.append({
                    "start": float(c.get("start", 0.0)),
                    "end": float(c.get("end", 0.0)),
                    "zh": c.get("text", ""),
                    "en": c.get("textEn", ""),
                })
        return {
            "enabled": True,
            "duration": final_dur,
            "voiceover_wav": full_wav,
            "subtitles": subtitles,
            "timings": None,
            "bgm_duck_db": bgm_duck_db,
        }

    # Case B: Per-scene narration synthesis & timeline alignment
    sc = base_duration / 24.0
    base_hook_dur = 3.43 * sc
    base_body_end = (20.60 if style == "clean-workflow" else 18.60) * sc
    base_end_start = (20.60 if style == "clean-workflow" else 21.30) * sc
    slides = v.get("slides", [])
    base_slide_dur = (base_body_end - base_hook_dur) / max(1, len(slides))
    base_fin_dur = max(0.0, base_end_start - base_body_end)
    base_end_dur = max(2.2, base_duration - base_end_start)

    # Build ordered list of narrative slots
    slots: list[dict[str, Any]] = []

    hk = v.get("hook") or {}
    hk_text = hk.get("narration") if hk.get("narration") is not None else (
        _auto_narration_for_segment(cfg, "hook") if force_enable else ""
    )
    slots.append({
        "slot": "hook",
        "base_dur": base_hook_dur,
        "text": hk_text,
        "en": hk.get("narrationEn", ""),
        "audio": _resolve_local_audio(cfg_dir, hk.get("audio")),
        "lead_in": 0.35,
    })

    for idx, sl in enumerate(slides):
        ch = sl.get("chapter")
        if ch and style == "dawn-keynote":
            ch_text = ch.get("narration", "")
            slots.append({
                "slot": f"chapter_{idx}",
                "slide_idx": idx,
                "base_dur": max(2.0, min(2.8, base_slide_dur * 0.45)),
                "text": ch_text,
                "en": ch.get("narrationEn", ""),
                "audio": _resolve_local_audio(cfg_dir, ch.get("audio")),
                "lead_in": 0.25,
            })
        sl_text = sl.get("narration") if sl.get("narration") is not None else (
            _auto_narration_for_segment(cfg, "slide", sl) if force_enable else ""
        )
        slots.append({
            "slot": f"slide_{idx}",
            "slide_idx": idx,
            "base_dur": base_slide_dur,
            "text": sl_text,
            "en": sl.get("narrationEn", ""),
            "audio": _resolve_local_audio(cfg_dir, sl.get("audio")),
            "lead_in": 0.28,
        })

    if style != "clean-workflow":
        fin = v.get("finale") or {}
        fin_text = fin.get("narration") if fin.get("narration") is not None else (
            _auto_narration_for_segment(cfg, "finale") if force_enable else ""
        )
        slots.append({
            "slot": "finale",
            "base_dur": max(2.4, base_fin_dur),
            "text": fin_text,
            "en": fin.get("narrationEn", ""),
            "audio": _resolve_local_audio(cfg_dir, fin.get("audio")),
            "lead_in": 0.25,
        })

    fin = v.get("finale") or {}
    end_text = fin.get("endNarration") if fin.get("endNarration") is not None else (
        _auto_narration_for_segment(cfg, "end") if force_enable else ""
    )
    slots.append({
        "slot": "end",
        "base_dur": base_end_dur,
        "text": end_text,
        "en": fin.get("endNarrationEn", ""),
        "audio": _resolve_local_audio(cfg_dir, fin.get("endAudio")),
        "lead_in": 0.30,
    })

    # Synthesize clips sequentially (edge-tts is fast and avoids rate-limit bursts)
    synthesized_any = False
    for i, slot in enumerate(slots):
        text = (slot["text"] or "").strip()
        custom = slot["audio"]
        if not text and not custom:
            slot["wav"] = None
            slot["clip_dur"] = 0.0
            continue
        wav_path = vo_dir / f"seg_{i:02d}_{slot['slot']}.wav"
        try:
            await synthesize_clip(
                text,
                wav_path,
                engine=engine,
                voice=voice,
                rate=rate,
                pitch=pitch,
                custom_audio=custom,
            )
            clip_dur = probe_audio_duration(wav_path)
        except Exception as exc:
            print(f"  [voiceover] synthesis failed for {slot['slot']} ({exc}); using subtitle-only timing", flush=True)
            clip_dur = 0.0
        if clip_dur <= 0.05:
            # Offline/sandbox fallback: keep bilingual subtitles with estimated natural pacing
            slot["wav"] = None
            slot["clip_dur"] = _estimate_speech_duration(text)
            print(f"  [voiceover] {slot['slot']}: {slot['clip_dur']:.2f}s (subtitle timing) — {text[:36]}", flush=True)
        else:
            slot["wav"] = wav_path
            slot["clip_dur"] = clip_dur
            print(f"  [voiceover] {slot['slot']}: {clip_dur:.2f}s — {text[:36]}", flush=True)
        synthesized_any = True

    if not synthesized_any:
        return {
            "enabled": False,
            "duration": base_duration,
            "voiceover_wav": None,
            "subtitles": [],
            "timings": None,
            "bgm_duck_db": bgm_duck_db,
        }

    # Compute aligned timeline
    cur_t = 0.0
    subtitles: list[dict[str, Any]] = []
    timings: dict[str, Any] = {"slides": [{} for _ in slides]}
    placements: list[tuple[float, Path]] = []

    for slot in slots:
        if lead_override is not None:
            lead = float(lead_override)
        elif is_fast:
            lead = 0.12 if slot["slot"] == "hook" else 0.10
        else:
            lead = slot["lead_in"]
        clip_dur = slot["clip_dur"]
        seg_tail = (max(tail_pad, 0.28) if slot["slot"] == "end" else tail_pad)
        if auto_timing and clip_dur > 0:
            if is_fast:
                seg_dur = max(1.0, lead + clip_dur + seg_tail)
            else:
                seg_dur = max(slot["base_dur"], lead + clip_dur + seg_tail)
        else:
            seg_dur = slot["base_dur"]

        t0 = cur_t
        t1 = cur_t + seg_dur
        cur_t = t1

        if slot["slot"] == "hook":
            timings["hook"] = {"t0": round(t0, 4), "t1": round(t1, 4)}
        elif slot["slot"].startswith("chapter_"):
            timings["slides"][slot["slide_idx"]]["chapter"] = {"t0": round(t0, 4), "t1": round(t1, 4)}
        elif slot["slot"].startswith("slide_"):
            timings["slides"][slot["slide_idx"]]["t0"] = round(t0, 4)
            timings["slides"][slot["slide_idx"]]["t1"] = round(t1, 4)
        elif slot["slot"] == "finale":
            timings["finale"] = {"t0": round(t0, 4), "t1": round(t1, 4)}
        elif slot["slot"] == "end":
            timings["end"] = {"t0": round(t0, 4), "t1": round(t1, 4)}

        if slot["wav"] is not None:
            start_s = t0 + lead
            end_s = min(t1 - 0.08, start_s + clip_dur)
            placements.append((start_s, slot["wav"]))
            if show_subs and slot["text"]:
                subtitles.append({
                    "start": round(start_s, 3),
                    "end": round(max(start_s + 0.5, end_s + 0.15), 3),
                    "zh": slot["text"],
                    "en": slot["en"] or "",
                })
        elif clip_dur > 0 and show_subs and slot["text"]:
            start_s = t0 + lead
            end_s = min(t1 - 0.08, start_s + clip_dur)
            subtitles.append({
                "start": round(start_s, 3),
                "end": round(max(start_s + 0.5, end_s + 0.15), 3),
                "zh": slot["text"],
                "en": slot["en"] or "",
            })

    final_dur = round(cur_t, 3)

    if not placements:
        return {
            "enabled": False,
            "duration": final_dur,
            "voiceover_wav": None,
            "subtitles": subtitles,
            "timings": timings if auto_timing else None,
            "bgm_duck_db": bgm_duck_db,
        }

    # Assemble full voiceover track at 48kHz stereo
    total_n = int(round(final_dur * SR))
    vo_buf = np.zeros((total_n, 2), dtype=np.float32)
    for start_s, wav_p in placements:
        clip = _read_wav_f32(wav_p)
        i0 = int(round(start_s * SR))
        if i0 >= total_n:
            continue
        end = min(total_n, i0 + len(clip))
        ln = end - i0
        if ln > 0:
            vo_buf[i0:end] += clip[:ln]

    vo_track = _write_wav_f32(
        vo_buf,
        vo_dir / "voiceover_track.wav",
        loudnorm="loudnorm=I=-16:TP=-1.5:LRA=7",
    )

    return {
        "enabled": True,
        "duration": final_dur,
        "voiceover_wav": vo_track,
        "subtitles": subtitles,
        "timings": timings if auto_timing else None,
        "bgm_duck_db": bgm_duck_db,
    }


def mix_voiceover_and_bgm(
    bgm_wav: Path,
    vo_wav: Path,
    out_wav: Path,
    duration: float,
    duck_db: float = -14.0,
) -> Path:
    """Mix voiceover over BGM with smooth automatic ducking whenever speech is present."""
    bgm = _read_wav_f32(bgm_wav)
    vo = _read_wav_f32(vo_wav)
    total_n = int(round(duration * SR))

    def _fit(arr: np.ndarray) -> np.ndarray:
        if len(arr) >= total_n:
            return arr[:total_n]
        padded = np.zeros((total_n, 2), dtype=np.float32)
        padded[:len(arr)] = arr
        return padded

    bgm = _fit(bgm)
    vo = _fit(vo)

    # Compute smooth speech activity envelope (downsampled to 100Hz for fast attack/release smoothing)
    hop = SR // 100  # 10ms frames
    n_frames = (total_n + hop - 1) // hop
    vo_mono = np.abs(vo).mean(axis=1)
    pad_len = n_frames * hop - total_n
    if pad_len > 0:
        vo_mono = np.pad(vo_mono, (0, pad_len))
    rms = np.sqrt(np.mean(vo_mono.reshape(n_frames, hop) ** 2, axis=1) + 1e-12)

    # Speech gate + lookahead/hangover smoothing
    active = (rms > 0.012).astype(np.float32)
    # Dilate speech activity by 140ms before and 280ms after so ducking feels musical
    env = np.zeros(n_frames, dtype=np.float32)
    cur = 0.0
    for i in range(n_frames):
        look = float(np.max(active[i:min(n_frames, i + 14)]))
        if look > cur:
            cur = min(1.0, cur + 0.14)  # ~70ms attack
        else:
            cur = max(0.0, cur - 0.032)  # ~310ms release
        env[i] = cur

    duck_gain = float(10.0 ** (duck_db / 20.0))  # e.g. -14dB -> ~0.20
    # Slight ambient bed level even during pauses so voiceover stays king
    idle_gain = 0.52
    gain_frames = idle_gain * (1.0 - env) + duck_gain * env
    gain_samples = np.interp(
        np.arange(total_n, dtype=np.float32),
        np.arange(n_frames, dtype=np.float32) * hop,
        gain_frames,
    ).astype(np.float32)

    mixed = bgm * gain_samples[:, None] + vo * 0.96
    mixed = np.tanh(mixed * 1.05) * 0.95
    return _write_wav_f32(mixed, out_wav, loudnorm=None)
