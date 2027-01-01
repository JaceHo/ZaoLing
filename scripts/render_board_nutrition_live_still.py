#!/usr/bin/env python3
"""Render current KitchenUI 640x480 recipe page with a real board camera frame as live preview.

Used only to produce the showcase still for s08a/b/c (nitrition UI). The UI code is the
real kitchen/board_ui.py; the live preview is a real W2 board-camera frame.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kitchen import board_ui, cooking, diet_memory  # noqa: E402

FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
W, H = 640, 480


class Color:
    @staticmethod
    def from_rgb(*rgb):
        return tuple(rgb)


class CanvasWrapper:
    def __init__(self, pil: PILImage.Image):
        self.pil = pil
        self._draw = ImageDraw.Draw(pil)

    @property
    def texts(self):
        return []

    def draw_rect(self, x, y, w, h, color, thickness=-1):
        x, y, w, h = map(int, (x, y, w, h))
        if w <= 0 or h <= 0:
            return
        if thickness is None or int(thickness) < 0:
            self._draw.rectangle((x, y, x + w - 1, y + h - 1), fill=tuple(color))
        else:
            self._draw.rectangle((x, y, x + w - 1, y + h - 1), outline=tuple(color),
                                 width=max(1, int(thickness)))

    def draw_string(self, x, y, text, color, scale=1):
        size = max(8, int(round(22 * float(scale))))
        f = ImageFont.truetype(FONT, size=size)
        self._draw.text((int(x), int(y)), str(text), font=f, fill=tuple(color), anchor="la")

    def draw_image(self, x, y, img):
        pil = img.pil if isinstance(img, CanvasWrapper) else img
        self.pil.paste(pil.convert("RGB"), (int(x), int(y)))

    def resize(self, w, h):
        return CanvasWrapper(self.pil.resize((int(w), int(h)), PILImage.LANCZOS))

    def save(self, path):
        self.pil.save(str(path))


class ImageMod:
    Color = Color

    @staticmethod
    def Image(w, h, bg=None):  # noqa: N802 — mirrors maix image.Image
        im = PILImage.new("RGB", (int(w), int(h)), tuple(bg) if bg is not None else (0, 0, 0))
        return CanvasWrapper(im)

    @staticmethod
    def load_font(name, path, size=22):
        return None

    @staticmethod
    def set_default_font(name):
        return None

    @staticmethod
    def load(path):
        return CanvasWrapper(PILImage.open(path).convert("RGB"))


class Disp:
    def __init__(self):
        self.last = None

    @staticmethod
    def width():
        return W

    @staticmethod
    def height():
        return H

    def show(self, c):
        self.last = c


class Touch:
    def read(self):
        return (0, 0, False)


class Display:
    @staticmethod
    def Display():
        return Disp()


class Touchscreen:
    @staticmethod
    def TouchScreen():
        return Touch()


def main():
    live_src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "video/w2_frames/w2_feiteng_zhengqi_06.jpg"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets/demo/board_nutrition_live_20270101.png"
    tmp = Path(tempfile.mkdtemp(prefix="board_ui_live_", dir=str(ROOT / "scratch/board_ui_live")))
    store = diet_memory.DietMemory(tmp / "diet_log.jsonl")
    store.log_meal("西红柿炒鸡蛋", 2.0, source="voice")
    sm = store.summary()

    ui = board_ui.KitchenUI(_maix=(Display, ImageMod, Touchscreen, None))
    ui._ensure()
    ui.page = "recipe"
    ui.pool.clear()
    ui.add_ingredients(["西红柿", "鸡蛋", "青菜", "豆腐"], "camera")
    dish = None
    for r in cooking.load_recipes():
        if r.get("name") == "西红柿炒鸡蛋":
            dish = dict(r)
            break
    if dish is None:
        raise SystemExit("recipe not found: 西红柿炒鸡蛋")
    ui.set_dishes([dish], "")
    ui.recipe_confirmed = True
    ui.diet_summary = sm
    ui.live_frame = str(live_src)
    ui.render()
    out.parent.mkdir(parents=True, exist_ok=True)
    ui.snapshot(out)
    shutil.rmtree(tmp, ignore_errors=True)
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
