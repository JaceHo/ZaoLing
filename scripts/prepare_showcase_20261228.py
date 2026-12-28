#!/usr/bin/env python3
"""Prepare 2026-12-28 showcase derived assets from local raw Desktop media.

Raw phone/board footage/screenshots stay on the user's Desktop and are never
copied into the repo. This script deterministically prepares:

  assets/demo/console_remote_board_20261227.png   real console mirror (danger board UI)
  assets/demo/console_remote_panel_20261227.png   real console remote-control side panel
  assets/demo/console_remote_overview_20261227.png real console remote-control overview
  assets/demo/kitchen_hero_20261227.png           real kitchen frame (d7 15.5s)
  assets/demo/board_hardware_hero_20261227.png    real board hardware frame (d7 34.5s)
  assets/demo/board_done_hero_20261227.png        real board completion screen (d7 65.0s)
  assets/demo/cook_broll_hero_20261227.png        real stove B-roll (Weixin 246.0s)
  video/clips/d7_kitchen_20261227.mp4             real kitchen vertical clip (5.5s)
  video/clips/d7_board_20261227.mp4               real board hardware clip (6.5s)
  video/clips/d7_board_done_20261227.mp4          real board completion clip (6.0s)
  video/clips/weixin_phone_remote_20261227.mp4    real phone /control page clip (14.0s)
  video/clips/weixin_cook_broll_20261227.mp4      real stove B-roll clip (8.0s)
  data/showcase_film_ingest_20261228.json         provenance + hashes

Run:
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/prepare_showcase_20261228.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest_desktop_media as kit  # noqa: E402

ROOT = kit.ROOT
ASSETS = ROOT / "assets" / "demo"
CLIPS = ROOT / "video" / "clips"
SRC = Path.home() / "Desktop"
MANIFEST = ROOT / "data" / "showcase_film_ingest_20261228.json"

D7 = SRC / "d7cb75f7e9e41189a7bef31eb1dcc794.mp4"
WX = SRC / "Weixin Videos2026-12-27_221944_558.mp4"
REMOTE_SHOT = SRC / "Screenshot 2026-12-27 at 22.53.42.png"

REMOTE_CROPS = {
    "console_remote_board_20261227.png": (770, 395, 1455, 1090),
    "console_remote_panel_20261227.png": (1463, 425, 1815, 1005),
    "console_remote_overview_20261227.png": (760, 380, 1825, 1110),
}

STILL_FRAMES = {
    "kitchen_hero_20261227.png": (D7, 15.5),
    "board_hardware_hero_20261227.png": (D7, 56.8),
    "board_done_hero_20261227.png": (D7, 65.0),
    "cook_broll_hero_20261227.png": (WX, 246.0),
}

CLIP_SPECS = {
    "d7_kitchen_20261227.mp4": (D7, 14.0, 5.5, 720, 1280),
    "d7_board_20261227.mp4": (D7, 56.6, 6.5, 720, 1280),
    "d7_board_done_20261227.mp4": (D7, 62.4, 6.0, 720, 1280),
    "weixin_phone_remote_20261227.mp4": (WX, 178.0, 14.0, 544, 960),
    "weixin_cook_broll_20261227.mp4": (WX, 244.0, 8.0, 544, 960),
}


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def _make_clip(raw: Path, start: float, dur: float, w: int, h: int, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"fps=24,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0a1416,setsar=1,format=yuv420p"
    _run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
        "-i", str(raw), "-an", "-vf", vf, "-r", "24",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-movflags", "+faststart",
        str(out),
    ])


def main() -> int:
    for p in (D7, WX, REMOTE_SHOT):
        if not p.exists():
            raise SystemExit(f"缺少 Desktop 原始素材: {p}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    derived: list[dict] = []

    shot = Image.open(REMOTE_SHOT).convert("RGB")
    for name, box in REMOTE_CROPS.items():
        dst = ASSETS / name
        img = shot.crop(box)
        img.save(dst, optimize=True)
        derived.append({
            "file": str(dst.relative_to(ROOT)),
            "kind": "real_console_screenshot_crop",
            "source": REMOTE_SHOT.name,
            "crop_box": list(box),
            "width": img.width,
            "height": img.height,
            "sha256": kit.sha256_file(dst),
            "size_bytes": dst.stat().st_size,
            "note": "仅保留管理台真板镜像/远程控制面板；浏览器 chrome、地址栏、Dock、通知均排除。",
        })

    for name, (raw, t) in STILL_FRAMES.items():
        dst = ASSETS / name
        kit.ffmpeg_extract_frame(raw, t, dst)
        img = Image.open(dst).convert("RGB")
        img.save(dst, optimize=True)
        derived.append({
            "file": str(dst.relative_to(ROOT)),
            "kind": "real_video_frame",
            "source": raw.name,
            "source_time_s": t,
            "width": img.width,
            "height": img.height,
            "sha256": kit.sha256_file(dst),
            "size_bytes": dst.stat().st_size,
        })

    for name, (raw, start, dur, w, h) in CLIP_SPECS.items():
        dst = CLIPS / name
        _make_clip(raw, start, dur, w, h, dst)
        info = kit.ffprobe_info(dst)
        derived.append({
            "file": str(dst.relative_to(ROOT)),
            "kind": "real_video_clip",
            "source": raw.name,
            "start_s": start,
            "duration_target_s": dur,
            "sha256": kit.sha256_file(dst),
            "size_bytes": dst.stat().st_size,
            **info,
        })

    raw_inputs = []
    for p, role in ((D7, "竖屏实拍：厨房/真板/完成态"), (WX, "手机录屏：/control 页与灶台 B-roll"),
                    (REMOTE_SHOT, "管理台 22:53 远程控制实时画面（含 danger 红条）")):
        raw_inputs.append({
            "file": p.name,
            "sha256": kit.sha256_file(p),
            "size_bytes": p.stat().st_size,
            "role": role,
        })

    manifest = {
        "schema": "zaoling.showcase_film_ingest.v1",
        "date": "2026-12-28",
        "repo": "JaceHo/ZaoLing",
        "raw_inputs": raw_inputs,
        "derived": derived,
        "privacy": [
            "Raw Desktop videos/screenshots stay local; only cropped derived assets are committed.",
            "Console crops exclude browser chrome, LAN address, bookmarks, dock and notifications.",
            "22:26/22:27 personal chat screenshots remain excluded.",
        ],
        "limitations": [
            "Still no real-board video for device-side confirmation, voice barge-in, suspend/resume or phone push; showcase film uses clearly labeled motion-graphic mimic/illustration for those beats.",
            "Built-in mic acoustic barge-in remains FAILED (2026-12-27 retest); only QA USB near-end path is claimed.",
            "Phone remote confirmation remains planned; /control page is remote viewing/control, not confirmation.",
        ],
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"prepared {len(derived)} derived assets -> {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
