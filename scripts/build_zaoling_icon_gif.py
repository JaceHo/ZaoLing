#!/usr/bin/env python3
"""Build the animated ZaoLing brand GIF from the board Lottie icon.

Single source of motion: `board_app/icon.json` (the same Lottie rendered by the
PineCAM launcher). This script renders it with rlottie (same engine as the
board) and packs a transparent, seamlessly looping GIF used by:
  - GitHub README header (`assets/brand/zaoling-icon-animated.gif`)
  - Admin console brand logo (`kitchen/console.py` embeds it as a data URI)

Usage (needs `rlottie-python` + Pillow):
    python3 scripts/build_zaoling_icon_gif.py
    python3 scripts/build_zaoling_icon_gif.py out.gif --size 256 --fps 25
"""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "board_app" / "icon.json"
OUT = ROOT / "assets" / "brand" / "zaoling-icon-animated.gif"
DURATION_S = 2.4          # icon.json: 72 frames @ 30fps
DEFAULT_FPS = 25          # GIF delay granularity is 10ms -> 40ms is exact
DEFAULT_SIZE = 192


def _to_gif_frame(rgba):
    """RGBA Pillow frame -> P-mode frame with index 255 reserved as transparent."""
    from PIL import Image

    rgba = rgba.convert("RGBA")
    p = rgba.convert("P", palette=Image.Palette.ADAPTIVE, colors=255)
    pal = (p.getpalette() or [])[: 255 * 3]
    pal += [0] * (255 * 3 - len(pal)) + [0, 0, 0]
    p.putpalette(pal)
    alpha_mask = rgba.getchannel("A").point(lambda a: 255 if a < 128 else 0)
    p.paste(255, mask=alpha_mask)
    return p


def build_gif(out_path: Path = OUT, *, size: int = DEFAULT_SIZE,
              fps: int = DEFAULT_FPS) -> Path:
    from PIL import Image
    from rlottie_python import LottieAnimation

    anim = LottieAnimation.from_file(str(SRC))
    total = int(anim.lottie_animation_get_totalframe())  # 73 = frame 72 duplicates 0
    n_loop = total - 1 if total > 1 else total
    frames_n = max(1, round(DURATION_S * fps))
    frames = []
    for i in range(frames_n):
        src_frame = round(i * n_loop / frames_n) % n_loop
        rgba = anim.render_pillow_frame(src_frame, width=size, height=size)
        frames.append(_to_gif_frame(rgba))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        out_path,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=round(1000 / fps),
        loop=0,
        transparency=255,
        disposal=2,
        optimize=True,
    )
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", nargs="?", default=str(OUT))
    ap.add_argument("--size", type=int, default=DEFAULT_SIZE)
    ap.add_argument("--fps", type=int, default=DEFAULT_FPS)
    args = ap.parse_args()
    p = build_gif(Path(args.out), size=args.size, fps=args.fps)
    print(f"wrote {p} ({p.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
