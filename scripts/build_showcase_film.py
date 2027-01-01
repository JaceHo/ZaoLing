#!/usr/bin/env python3
"""Build the 2026-12-28 ZaoLing showcase film (3-skill kitchen Agent cut, 1920x1080, 24fps).

This is the competition showcase cut built around the product promise:
  hook ("一个 Agent，帮你守好厨房") -> 3-skill overview -> 巡检（自动/手动/闭环）
  -> 烹饪（食材池/教学+提醒+任务栈/家庭设置+营养+记忆）-> 语音（事实/自由问答+上下文）
  -> 证据链/动作验证 -> 本地 MiniCPM 架构 -> outro CTA.
Remote control (/control) and phone capture (/capture) are woven in as auxiliary
entries instead of being the hero. Real 2026-12-27 footage and console/phone
screenshots are used wherever available; interaction beats without real-board
video are labeled `MOTION MIMIC` / `示意补位` in-frame and in metadata.

The film filename intentionally contains `hybrid_draft` so repo gate
`scripts/review_packet.py` does NOT treat it as the final real-board F5 film.

Run:
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film.py
Outputs:
  video/zaoling_showcase_hybrid_draft_20261228.mp4
  video/storyboard_showcase_contact_sheet_20261228.png
  data/showcase_film_20261228.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "demo"
BRAND = ROOT / "assets" / "brand"
CLIPS = ROOT / "video" / "clips"
SHOTS = ROOT / "video" / "shots"
OUT_MP4 = ROOT / "video" / "zaoling_showcase_hybrid_draft_20261228.mp4"
CONTACT_PNG = ROOT / "video" / "storyboard_showcase_contact_sheet_20261228.png"
META_JSON = ROOT / "data" / "showcase_film_20261228.json"
SRT_PATH = ROOT / "video" / "zaoling_showcase_20261228.zh.srt"

W, H, FPS = 1920, 1080, 24
BG = (10, 18, 20)
CARD = (15, 29, 31)
CARD2 = (21, 40, 42)
CARD3 = (27, 49, 51)
FG = (238, 247, 245)
MUTED = (164, 186, 182)
DIM = (116, 142, 140)
ACCENT = (46, 196, 166)
AMBER = (242, 178, 107)
RED = (229, 72, 77)
LINE = (46, 78, 78)
FONT_REG = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_BOLD = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size=size, index=2 if bold else 0)
    except Exception:
        return ImageFont.load_default()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]
    ).decode().strip()
    return float(out)


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    r = max(w / img.width, h / img.height)
    nw, nh = max(w, int(round(img.width * r))), max(h, int(round(img.height * r)))
    resized = img.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return resized.crop((left, top, left + w, top + h))


_GRAD_CACHE: Image.Image | None = None


def gradient_overlay() -> Image.Image:
    global _GRAD_CACHE
    if _GRAD_CACHE is not None:
        return _GRAD_CACHE
    sw, sh = 480, 270
    small = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    px = small.load()
    for y in range(sh):
        t = y / sh
        for x in range(sw):
            left = max(0.0, 1.0 - x / (sw * 0.58))
            a = int(80 + 72 * t + 68 * left)
            px[x, y] = (4, 10, 11, min(a, 205))
    _GRAD_CACHE = small.resize((W, H), Image.BILINEAR)
    return _GRAD_CACHE


def base_canvas(bg_image: Path | str, *, blur: float = 24, dim: float = 0.36) -> Image.Image:
    im = Image.open(bg_image).convert("RGB") if isinstance(bg_image, (str, Path)) else bg_image.convert("RGB")
    im = cover(im, W, H).filter(ImageFilter.GaussianBlur(blur))
    im = Image.eval(im, lambda v: int(v * dim))
    canvas = im.convert("RGBA")
    canvas = Image.alpha_composite(canvas, gradient_overlay())
    draw = ImageDraw.Draw(canvas)
    # subtle teal corner glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W - 620, -220, W + 160, 560), fill=(26, 140, 118, 28))
    gd.ellipse((-260, H - 460, 420, H + 180), fill=(242, 178, 107, 16))
    canvas = Image.alpha_composite(canvas, glow.filter(ImageFilter.GaussianBlur(60)))
    return canvas


def text_w(draw: ImageDraw.ImageDraw, text: str, f) -> float:
    return draw.textlength(text, font=f)


def wrap(draw: ImageDraw.ImageDraw, text: str, f, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if cur and draw.textlength(cur + ch, font=f) > max_w:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines


def draw_wrapped(draw, text: str, x: int, y: int, f, fill, max_w: int, line_h: int | None = None, max_lines: int = 3) -> int:
    lh = line_h or int(f.size * 1.42)
    lines = wrap(draw, text, f, max_w)
    for line in lines[:max_lines]:
        draw.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def pill(canvas: Image.Image, x: int, y: int, text: str, *, size: int = 22, fg=ACCENT,
         fill=(15, 46, 43), outline=None, bold: bool = False) -> int:
    d = ImageDraw.Draw(canvas)
    f = font(size, bold)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x = max(12, int(size * 0.62))
    w = tw + pad_x * 2 + 4
    h = max(size + 18, th + 18)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=fill, outline=outline or fg, width=2)
    d.text((x + pad_x, y + (h - th) // 2 - bb[1]), text, font=f, fill=fg)
    return w


def card(canvas: Image.Image, box: tuple[int, int, int, int], *, fill=CARD, outline=LINE,
         radius: int = 26, width: int = 2) -> None:
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def header(canvas: Image.Image, right_text: str, *, right_color=ACCENT) -> None:
    d = ImageDraw.Draw(canvas)
    logo = BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((46, 46), Image.LANCZOS)
        canvas.alpha_composite(lg, (64, 28))
    d = ImageDraw.Draw(canvas)
    d.text((124, 26), "灶灵 ZaoLing", font=font(28, True), fill=FG)
    d.text((126, 64), "一个 Agent，帮你守好厨房 · 帮打理厨房 · 2026-12-28", font=font(17), fill=DIM)
    rf = font(19, True)
    rw = d.textlength(right_text, font=rf)
    x0 = W - 64 - int(rw) - 34
    d.rounded_rectangle((x0, 32, W - 64, 76), radius=22, fill=(15, 40, 39), outline=right_color, width=2)
    d.text((x0 + 17, 43), right_text, font=rf, fill=right_color)
    d.line((64, 104, W - 64, 104), fill=LINE, width=1)


def footer(canvas: Image.Image, progress: float, left_text: str) -> None:
    d = ImageDraw.Draw(canvas)
    d.text((64, 1010), left_text, font=font(18), fill=DIM)
    right = "灶灵 ZaoLing · Showcase cut · 三个本事厨房 Agent · 2026-12-28"
    rw = d.textlength(right, font=font(17))
    d.text((W - 64 - rw, 1011), right, font=font(17), fill=DIM)
    x0, x1, y = 64, W - 64, 1050
    d.rounded_rectangle((x0, y, x1, y + 4), radius=2, fill=(30, 54, 54))
    xp = x0 + int((x1 - x0) * max(0.0, min(1.0, progress)))
    if xp > x0:
        d.rounded_rectangle((x0, y, xp, y + 4), radius=2, fill=ACCENT)


def paste_image(canvas: Image.Image, src: Path | Image.Image, box: tuple[int, int, int, int], *,
                fit: str = "contain", radius: int = 18, bg=(8, 15, 17), outline=LINE, pad: int = 0) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=bg + (255,), outline=outline + (255,), width=2)
    im = Image.open(src).convert("RGB") if isinstance(src, (str, Path)) else src.convert("RGB")
    iw, ih = max(1, w - 2 * pad), max(1, h - 2 * pad)
    if fit == "cover":
        resized = cover(im, iw, ih)
    else:
        r = min(iw / im.width, ih / im.height)
        nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
        resized = im.resize((nw, nh), Image.LANCZOS)
    mask = Image.new("L", resized.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, resized.width - 1, resized.height - 1), radius=max(2, radius - 4), fill=255)
    px = (w - resized.width) // 2
    py = (h - resized.height) // 2
    layer.paste(resized, (px, py), mask)
    canvas.alpha_composite(layer, (x0, y0))


def center_text(draw: ImageDraw.ImageDraw, text: str, y: int, f, fill, *, cx: int = W // 2) -> None:
    bb = draw.textbbox((0, 0), text, font=f)
    draw.text((cx - (bb[2] - bb[0]) // 2 - bb[0], y), text, font=f, fill=fill)


def scene_pill_left(x: int = 64, y: int = 138) -> None:  # reserved for readability
    pass


def draw_pill(d: ImageDraw.ImageDraw, x: int, y: int, text: str, *, size: int = 21, fg=ACCENT,
              fill=(15, 46, 43), outline=None, bold: bool = False) -> int:
    f = font(size, bold)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x = max(12, int(size * 0.62))
    w = tw + pad_x * 2 + 4
    h = max(size + 18, th + 18)
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=fill, outline=outline or fg, width=2)
    d.text((x + pad_x, y + (h - th) // 2 - bb[1]), text, font=f, fill=fg)
    return w


def stat_row(canvas: Image.Image, x: int, y: int, w: int, h: int, tag: str, tag_color, title: str,
             detail: str, badge: str | None = None, badge_color=None) -> None:
    card(canvas, (x, y, x + w, y + h), fill=CARD2, outline=LINE, radius=18)
    d = ImageDraw.Draw(canvas)
    if tag:
        draw_pill(d, x + 24, y + 20, tag, size=19, fg=tag_color, fill=(16, 42, 41))
    tx = x + 24
    if tag:
        bb = d.textbbox((0, 0), tag, font=font(19, True))
        tx = x + 36 + (bb[2] - bb[0] + 24)
    d.text((tx, y + 22), title, font=font(27, True), fill=FG)
    d.text((x + 26, y + 68), detail, font=font(22), fill=MUTED)
    if badge:
        bf = font(20, True)
        bw = d.textlength(badge, font=bf) + 28
        d.rounded_rectangle((x + w - bw - 22, y + 22, x + w - 22, y + 62), radius=20,
                            fill=(40, 26, 22) if badge_color == AMBER else (16, 58, 52) if badge_color == ACCENT else (58, 24, 26),
                            outline=badge_color or ACCENT, width=2)
        d.text((x + w - bw - 8, y + 28), badge, font=bf, fill=badge_color or ACCENT)


def build_hook(canvas: Image.Image) -> None:
    header(canvas, "SCENE 01/12 · 5s HOOK", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    draw_pill(d, 104, 168, "灶灵 ZaoLing · 灶台上方的硬件 Agent", size=25, fg=ACCENT, fill=(14, 48, 44))
    f_title = font(98, True)
    d.text((100, 242), "离开厨房，", font=f_title, fill=FG)
    x = 100
    y = 362
    for seg, col in (("灶还热着", AMBER), ("怎么办？", FG)):
        d.text((x, y), seg, font=f_title, fill=col)
        x += d.textlength(seg, font=f_title)
    d.rounded_rectangle((104, 500, 560, 510), radius=5, fill=ACCENT)
    # CRO ATF：5 秒内同时说清「是什么 / 对我有什么用 / 凭什么信」
    draw_wrapped(d, "一个 Agent，帮你守好厨房：安全巡检 · 烹饪教学 · 语音问答",
                 104, 536, font(42, True), FG, 1150, 58, 1)
    draw_wrapped(d, "装在灶台上方的松果 CAM · 本地优先 · 开源 github.com/JaceHo/ZaoLing",
                 104, 606, font(24), MUTED, 1150, 36, 1)
    x = 104
    for label, col in (("真板实拍", ACCENT), ("同帧三目标", AMBER), ("可复核证据链", ACCENT)):
        x += draw_pill(d, x, 690, label, size=24, fg=col, fill=(16, 40, 39)) + 16
    draw_wrapped(d, "先说结论：一块真板，盯灶 + 做菜 + 问答；不是三个 App 拼起来。",
                 104, 778, font(26, True), FG, 1150, 38, 1)
    draw_wrapped(d, "真板实拍 + 明确标注的示意补位 · 不用概念图冒充真机",
                 104, 842, font(21), DIM, 1150, 34, 1)
    # right real photo card
    card(canvas, (1328, 132, 1852, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "kitchen_hero_20261227.png", (1352, 156, 1828, 946), fit="cover", radius=20)
    draw_pill(d, 1372, 168, "2026-12-27 真拍 · 自家厨房", size=19, fg=FG, fill=(8, 18, 20), outline=LINE)
    draw_pill(d, 1372, 888, "真板实拍 · 不是渲染图", size=19, fg=ACCENT, fill=(8, 18, 20), outline=LINE)
    footer(canvas, 0.02, "CRO 首屏：5 秒说清 是什么 / 有什么用 / 凭什么信；后续示意段均在画面内标注")


def render_intro_plate(canvas: Image.Image, mode: str) -> None:
    header(canvas, "SCENE 02/12 · REAL FOOTAGE · 真板实拍", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (76, 132, 676, 994), fill=CARD, outline=LINE, radius=28)
    # video overlay window
    card(canvas, (98, 154, 654, 968), fill=(8, 15, 17), outline=(38, 62, 62), radius=18)
    card(canvas, (728, 132, 1848, 994), fill=CARD, outline=LINE, radius=28)
    if mode == "kitchen":
        draw_pill(d, 768, 166, "02/12 · 一个 Agent，帮你守好厨房", size=23, fg=ACCENT, fill=(15, 48, 44))
        d.text((766, 226), "一个 Agent，帮你守好厨房", font=font(70, True), fill=FG)
        d.text((768, 320), "装灶台上方：安全巡检、烹饪教学、语音问答", font=font(28), fill=MUTED)
        rows = [
            ("巡", "巡检模式", "出门也盯灶：灶台 / 水槽 / 人在不在场", ACCENT),
            ("烹", "灶台私厨", "食材池核对 → 推荐 → 分步语音教学", AMBER),
            ("语", "语音模式", "做饭手忙不用掏手机，随口多轮追问", ACCENT),
        ]
        y = 404
        for glyph, title, desc, col in rows:
            card(canvas, (768, y, 1808, y + 106), fill=CARD2, outline=LINE, radius=18)
            d.rounded_rectangle((792, y + 20, 858, y + 86), radius=33, fill=(14, 46, 42), outline=col, width=2)
            gb = d.textbbox((0, 0), glyph, font=font(31, True))
            d.text((825 - (gb[2] - gb[0]) // 2 - gb[0], y + 53 - (gb[3] - gb[1]) // 2 - gb[1]), glyph, font=font(31, True), fill=col)
            d.text((884, y + 16), title, font=font(31, True), fill=FG)
            d.text((884, y + 58), desc, font=font(23), fill=MUTED)
            y += 124
        x = 768
        for label, col in (("真板实拍 2026-12-27", ACCENT), ("松果 CAM 640×480", MUTED), ("本地优先", AMBER)):
            x += draw_pill(d, x, 812, label, size=21, fg=col, fill=(16, 40, 39)) + 12
        d.text((768, 902), "同一相机 + 同一状态机；不是三个 App 拼在一起", font=font(24, True), fill=FG)
    else:
        draw_pill(d, 768, 166, "02/12 · 真板就位", size=23, fg=ACCENT, fill=(15, 48, 44))
        draw_wrapped(d, "屏幕朝向做饭的人\n状态机常驻看护", 766, 224, font(58, True), FG, 1020, 78, 2)
        cards = [
            ("01", "同一套相机", "巡检 / 烹饪 / 语音共用 640×480 画面"),
            ("02", "离开厨房模式", "「我出门了」进入 away，宽限后才升级告警"),
            ("03", "每一眼有证据", "状态、时间、事件在管理台同步可查"),
        ]
        y = 414
        for no, title, desc in cards:
            card(canvas, (768, y, 1808, y + 106), fill=CARD2, outline=LINE, radius=18)
            d.text((792, y + 28), no, font=font(34, True), fill=ACCENT)
            d.text((878, y + 16), title, font=font(31, True), fill=FG)
            d.text((878, y + 58), desc, font=font(23), fill=MUTED)
            y += 124
        draw_pill(d, 768, 820, "真实硬件原片 · 2026-12-27 · 720×1280 竖屏", size=21, fg=AMBER, fill=(38, 31, 20))
        d.text((768, 904), "真机安装位置：灶台上方；屏幕面向做饭的人", font=font(23), fill=MUTED)
    footer(canvas, 0.10, "CRO 价值钩子：先讲「安全巡检 / 烹饪教学 / 语音问答」，再看真实硬件")


def build_vision(canvas: Image.Image) -> None:
    header(canvas, "SCENE 03/12 · REAL VISION + STRUCTURED OUTPUT", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 830, 994), fill=CARD, outline=LINE, radius=28)
    d.text((96, 158), "真实管理台镜像 · 2026-12-27 22:53", font=font(22, True), fill=ACCENT)
    draw_pill(d, 700, 154, "REAL", size=18, fg=ACCENT, fill=(15, 44, 41))
    paste_image(canvas, ASSETS / "console_remote_board_20261227.png", (92, 204, 802, 930), fit="contain", radius=16, pad=4)
    d.text((96, 946), "同帧真实相机画面 + 管理台 danger 红条", font=font(21), fill=MUTED)
    # right
    draw_pill(d, 882, 138, "03/12 · VISION / 同帧三目标", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((880, 192), "同一帧，三个目标一起看", font=font(62, True), fill=FG)
    d.text((882, 274), "一帧同时看灶台、水槽、人在不在；输出可执行告警", font=font(24), fill=MUTED)
    rows = [
        ("灶台", "锅具干烧风险 · 中", "状态 warn", AMBER, AMBER),
        ("水槽", "未见异常", "状态 safe", ACCENT, ACCENT),
        ("人在场", "未检测到人", "状态 unattended", AMBER, AMBER),
    ]
    y = 326
    for name, desc, badge, bcol, tcol in rows:
        card(canvas, (882, y, 1856, y + 112), fill=CARD2, outline=LINE, radius=18)
        d.text((906, y + 20), name, font=font(29, True), fill=FG)
        d.text((906, y + 62), desc, font=font(23), fill=MUTED)
        bf = font(20, True)
        bw = int(d.textlength(badge, font=bf)) + 30
        d.rounded_rectangle((1856 - bw - 22, y + 28, 1856 - 22, y + 70), radius=21,
                            fill=(42, 29, 20) if bcol == AMBER else (16, 58, 52), outline=bcol, width=2)
        d.text((1856 - bw - 7, y + 35), badge, font=bf, fill=bcol)
        y += 132
    card(canvas, (882, 738, 1856, 892), fill=(14, 32, 34), outline=ACCENT, radius=18)
    d.text((908, 758), "MiniCPM-V  →  结构化 verdict  →  状态机  →  告警", font=font(25, True), fill=ACCENT)
    d.text((908, 804), "模型给判断，状态机做决定；看不清就报 unknown，不假报 safe。", font=font(24), fill=FG)
    d.text((908, 846), "跨帧一致 + 分级处置 + 哈希留痕，都由确定性工程兜底。", font=font(22), fill=MUTED)
    d.text((882, 924), "左：真实管理台镜像（22:53）；右：结构化输出重构示意 · 同帧三目标真板动态待补拍",
           font=font(19), fill=DIM)
    footer(canvas, 0.21, "真实管理台截图 + 结构化验证逻辑；同帧三目标 / danger 红屏 / 确认动态镜头仍在补拍清单")


def build_app_admin(canvas: Image.Image) -> None:
    header(canvas, "SCENE 04/12 · REAL APP UI + ADMIN SITE", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    # left real phone /control video card
    card(canvas, (64, 132, 488, 994), fill=CARD, outline=LINE, radius=28)
    card(canvas, (82, 154, 470, 850), fill=(8, 15, 17), outline=(38, 62, 62), radius=18)
    draw_pill(d, 90, 864, "真实手机 /control 录屏", size=19, fg=ACCENT, fill=(15, 44, 41))
    d.text((90, 916), "看实时画面 · 切模式 · 快捷查看", font=font(20), fill=MUTED)
    d.text((90, 952), "画面来自 2026-12-27 手机实拍", font=font(18), fill=DIM)
    # middle admin console
    card(canvas, (520, 132, 1224, 994), fill=CARD, outline=LINE, radius=28)
    d.text((550, 156), "电脑管理台 · 远程控制实时画面", font=font(23, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "console_remote_overview_20261227.png", (546, 204, 1198, 900), fit="contain", radius=16, pad=4)
    d.text((550, 922), "真板镜像 · 自动刷新 1.5s · 模式与快捷菜单", font=font(21), fill=MUTED)
    # right app UI
    draw_pill(d, 1258, 138, "04/12 · APP & ADMIN", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((1256, 192), "三块屏，同一现场", font=font(58, True), fill=FG)
    d.text((1258, 272), "电脑看全局 · 手机补盲 · 远程查看；决策仍在板端", font=font(22), fill=MUTED)
    card(canvas, (1258, 330, 1538, 832), fill=(8, 15, 17), outline=LINE, radius=22)
    paste_image(canvas, ASSETS / "phone_capture_20261227.png", (1266, 338, 1530, 824), fit="contain", radius=18, pad=0)
    card(canvas, (1562, 330, 1842, 832), fill=(8, 15, 17), outline=LINE, radius=22)
    paste_image(canvas, ASSETS / "phone_capture_inbox_20261227.png", (1570, 338, 1834, 824), fit="contain", radius=18, pad=0)
    d.text((1258, 850), "手机 /capture", font=font(22, True), fill=FG)
    d.text((1258, 886), "拍一张 · 补充食材", font=font(20), fill=MUTED)
    d.text((1562, 850), "已收记录", font=font(22, True), fill=FG)
    d.text((1562, 886), "巡检 / 补食材 严格隔离", font=font(20), fill=MUTED)
    d.text((1258, 932), "真实界面截图 2026-12-27 · 手机只采集与查看，决策在板端", font=font(18), fill=DIM)
    footer(canvas, 0.30, "三块屏同一真源：电脑看全局 · 手机补盲上传 · 远程控制看现场；判定与证据留在本地")


def build_danger(canvas: Image.Image) -> None:
    header(canvas, "SCENE 05/12 · REAL CONSOLE MIRROR + NOTIFICATION MOCK", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 834, 994), fill=CARD, outline=LINE, radius=28)
    d.text((96, 158), "真实管理台镜像 · 2026-12-27 22:53", font=font(22, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "console_remote_board_20261227.png", (92, 204, 806, 916), fit="contain", radius=16, pad=4)
    d.text((96, 936), "红色告警条：[kitchen] 锅具干烧风险（中）", font=font(21), fill=AMBER)
    d.text((96, 966), "截图三条隐患行为修复前旧记录 · 本段只展示告警链路", font=font(17), fill=DIM)
    draw_pill(d, 886, 138, "05/12 · DANGER PATH", size=22, fg=RED, fill=(48, 20, 22))
    d.text((884, 192), "离开厨房 ≠ 离开画框", font=font(64, True), fill=FG)
    d.text((886, 270), "不是看到火才报：away + 灶热 + 无人看管 → 15s 宽限 → danger", font=font(23), fill=MUTED)
    # timeline
    items = [
        ("1", "触发条件", "away + 灶热 + 无人看管 → 15s 宽限", "15s", AMBER),
        ("2", "升级 danger", "屏幕红条 + 语音喊话 + 手机推送", "danger", RED),
        ("3", "同一时刻留痕", "带图事件 + SHA-256 哈希链", "SHA-256", ACCENT),
    ]
    y = 318
    for no, title, detail, badge, col in items:
        h = 120 if no != "2" else 132
        card(canvas, (886, y, 1856, y + h), fill=CARD2, outline=col if no == "2" else LINE, radius=18)
        d.rounded_rectangle((910, y + 24, 958, y + 72), radius=24, fill=(40, 24, 24) if col == RED else (16, 44, 42), outline=col, width=2)
        nb = d.textbbox((0, 0), no, font=font(25, True))
        d.text((934 - (nb[2] - nb[0]) // 2 - nb[0], y + 48 - (nb[3] - nb[1]) // 2 - nb[1]), no, font=font(25, True), fill=col)
        d.text((976, y + 20), title, font=font(29, True), fill=FG)
        d.text((976, y + 64), detail, font=font(23), fill=MUTED)
        bf = font(20, True)
        bw = int(d.textlength(badge, font=bf)) + 30
        d.rounded_rectangle((1856 - bw - 22, y + 28, 1856 - 22, y + 70), radius=21,
                            fill=(48, 20, 22) if col == RED else (42, 30, 20) if col == AMBER else (16, 58, 52),
                            outline=col, width=2)
        d.text((1856 - bw - 7, y + 35), badge, font=bf, fill=col)
        y += h + 12
    # notification mock
    card(canvas, (886, 758, 1856, 900), fill=(22, 28, 30), outline=AMBER, radius=18)
    d.rounded_rectangle((886, 758, 898, 900), radius=6, fill=AMBER)
    d.rounded_rectangle((920, 784, 972, 836), radius=26, fill=(42, 30, 20), outline=AMBER, width=2)
    d.text((934, 794), "灶", font=font(24, True), fill=AMBER)
    d.text((990, 780), "灶灵预警 · 灶台仍有余温，厨房无人看管", font=font(25, True), fill=FG)
    d.text((990, 828), "飞书机器人通道已就绪 · 推送界面示意（真拍脱敏待补）", font=font(20), fill=MUTED)
    d.text((1810, 786), "刚刚", font=font(19), fill=DIM)
    d.text((886, 926), "左：真实管理台镜像；右下：推送界面示意 · 真实 danger 红屏与手机推送待补拍",
           font=font(18), fill=DIM)
    footer(canvas, 0.42, "危险路径：away + 灶热 + 无人 → 15s 宽限 → danger → 屏幕 + 语音 + 推送 + 哈希留痕")


def build_confirm(canvas: Image.Image) -> None:
    header(canvas, "SCENE 06/12 · MOTION MIMIC · 交互示意", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (72, 132, 636, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "board_hardware_hero_20261227.png", (94, 154, 614, 938), fit="contain", radius=18, pad=4)
    draw_pill(d, 104, 172, "示意补位", size=20, fg=AMBER, fill=(40, 30, 18))
    d.text((94, 950), "真实真板素材 · 交互过程为示意", font=font(20), fill=MUTED)
    draw_pill(d, 704, 138, "06/12 · HUMAN IN THE LOOP · 交互示意", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((702, 192), "一句话，解除误报", font=font(64, True), fill=FG)
    d.text((704, 270), "在设备旁说「我在这里」→ 90 秒确认窗口内降级 safe", font=font(25), fill=MUTED)
    card(canvas, (704, 330, 1856, 490), fill=CARD2, outline=ACCENT, radius=20)
    d.text((736, 346), "“我在这里”", font=font(56, True), fill=ACCENT)
    # waveform
    bx = 1070
    heights = [20, 42, 68, 48, 88, 56, 34, 74, 96, 62, 40, 78, 52, 30, 64, 86, 46, 26]
    for i, hh in enumerate(heights):
        xx = bx + i * 24
        d.rounded_rectangle((xx, 410 - hh // 2, xx + 10, 410 + hh // 2), radius=5, fill=ACCENT)
    d.text((738, 438), "设备旁语音 / 触屏确认 · 确认窗口内降级", font=font(22), fill=MUTED)
    card(canvas, (704, 512, 1856, 664), fill=CARD, outline=LINE, radius=20)
    states = [
        ("danger", "当前状态", RED, (48, 20, 22)),
        ("确认窗口 90s", "人在环路", AMBER, (44, 32, 18)),
        ("safe", "窗口内降级", ACCENT, (16, 58, 52)),
    ]
    x = 744
    for i, (label, sub, col, fill) in enumerate(states):
        wbox = 320
        d.rounded_rectangle((x, 536, x + wbox, 640), radius=18, fill=fill, outline=col, width=2)
        lb = d.textbbox((0, 0), label, font=font(31, True))
        d.text((x + (wbox - (lb[2] - lb[0])) // 2 - lb[0], 552), label, font=font(31, True), fill=col)
        sb = d.textbbox((0, 0), sub, font=font(20))
        d.text((x + (wbox - (sb[2] - sb[0])) // 2 - sb[0], 600), sub, font=font(20), fill=MUTED)
        x += wbox
        if i < 2:
            d.text((x + 18, 562), "→", font=font(46, True), fill=MUTED)
            x += 80
    d.text((704, 692), "降级在当前确认窗口内生效，事件仍如实留痕，不静默抹掉历史。", font=font(25), fill=MUTED)
    card(canvas, (704, 752, 1856, 930), fill=(38, 31, 20), outline=AMBER, radius=18)
    d.text((734, 770), "MOTION MIMIC · 真拍待补 + 安全边界", font=font(23, True), fill=AMBER)
    d.text((734, 812), "安全边界：确认必须在设备旁，远程点击不能假装「有人在场」", font=font(24, True), fill=FG)
    d.text((734, 858), "设备旁确认动作待补拍；手机远程确认仍为规划中，不冒充已实现。", font=font(22), fill=MUTED)
    d.text((704, 950), "真拍清单：05.mp4（设备旁「我在这里」确认降级）", font=font(18), fill=DIM)
    footer(canvas, 0.52, "CRO 焦虑解除：误报一句话解除，但确认必须在场；真板确认动作待补拍，手机远程确认未上线")


def build_voice(canvas: Image.Image) -> None:
    header(canvas, "SCENE 07/12 · MOTION MIMIC · 交互示意", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 582, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "board_hardware_hero_20261227.png", (88, 154, 558, 938), fit="contain", radius=18, pad=4)
    draw_pill(d, 96, 172, "示意补位", size=20, fg=AMBER, fill=(40, 30, 18))
    d.text((88, 950), "真实真板素材 · 语音交互为示意", font=font(20), fill=MUTED)
    draw_pill(d, 650, 138, "07/12 · VOICE MODE · 交互示意", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((648, 192), "边做边问，顺序多轮", font=font(62, True), fill=FG)
    d.text((650, 268), "不用掏手机：做饭时随口追问，上下文不丢", font=font(24), fill=MUTED)
    # chat bubbles
    def bubble(x, y, w, h, text, *, user=False, size=30):
        d.rounded_rectangle((x, y, x + w, y + h), radius=22,
                            fill=(22, 62, 58) if user else CARD2,
                            outline=ACCENT if user else LINE, width=2)
        f = font(size, user)
        d.text((x + 28, y + (h - size) // 2 - 4), text, font=f, fill=FG if not user else (240, 255, 251))
    bubble(1238, 306, 618, 84, "鸡蛋要煎多久？", user=True, size=30)
    bubble(650, 406, 896, 98, "中火 2–3 分钟，翻面再煎 1 分钟。", size=30)
    bubble(1288, 520, 568, 78, "火候要调吗？", user=True, size=28)
    bubble(650, 614, 820, 92, "先中火，起泡后转小火。", size=30)
    # status rows
    card(canvas, (650, 734, 1240, 796), fill=(16, 50, 46), outline=ACCENT, radius=16)
    d.ellipse((676, 756, 692, 772), fill=ACCENT)
    d.text((704, 750), "顺序多轮 · 已验证", font=font(23, True), fill=ACCENT)
    card(canvas, (1260, 734, 1856, 796), fill=(16, 50, 46), outline=ACCENT, radius=16)
    d.ellipse((1286, 756, 1302, 772), fill=ACCENT)
    d.text((1314, 750), "QA USB 近端输入 · 3 轮通过", font=font(22, True), fill=ACCENT)
    card(canvas, (650, 814, 1856, 892), fill=(42, 28, 20), outline=AMBER, radius=16)
    d.text((676, 826), "! 边界说明：内置麦声学打断 2026-12-27 复测未通过", font=font(24, True), fill=AMBER)
    d.text((676, 860), "已验证：顺序多轮 + QA USB 近端随时打断；内置麦声学打断仍需优化", font=font(18), fill=MUTED)
    d.text((650, 928), "语音交互示意 · 已验证与未通过项分开标注，不夸大「可随时打断」",
           font=font(19), fill=DIM)
    footer(canvas, 0.60, "CRO 场景价值：做饭手忙也能多轮追问；顺序多轮 / QA USB 通过，内置麦声学打断如实标注")


def build_stack(canvas: Image.Image) -> None:
    header(canvas, "SCENE 09/12 · MOTION MIMIC · 交互示意", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 624, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "board_done_hero_20261227.png", (86, 154, 602, 938), fit="contain", radius=18, pad=4)
    draw_pill(d, 96, 172, "示意补位", size=20, fg=AMBER, fill=(40, 30, 18))
    d.text((86, 950), "真实完成态照片 · 任务栈交互为示意", font=font(20), fill=MUTED)
    draw_pill(d, 700, 138, "09/12 · TASK STACK · 交互示意", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((698, 192), "被叫走？进度留着", font=font(62, True), fill=FG)
    d.text((700, 268), "说「先等等」挂起；说「回来继续」，从原步骤和计时接着走", font=font(24), fill=MUTED)
    rows = [
        ("进行中", ACCENT, "做菜：玉米炒虾仁 · 第 3/7 步", "计时 04:12 · 当前步骤上下文保留"),
        ("用户说", AMBER, "「先等等」", "任务挂起：保留步骤、计时、会话上下文"),
        ("用户说", ACCENT, "「回来继续」", "从第 3/7 步恢复，计时接着走"),
    ]
    y = 322
    for tag, col, title, desc in rows:
        card(canvas, (700, y, 1856, y + 126), fill=CARD2, outline=LINE, radius=18)
        draw_pill(d, 724, y + 14, tag, size=18, fg=col, fill=(16, 42, 41) if col == ACCENT else (42, 30, 20))
        d.text((724, y + 52), title, font=font(28, True), fill=FG)
        d.text((724, y + 90), desc, font=font(21), fill=MUTED)
        y += 140
    d.text((700, 762), "长任务可中断、可恢复、可查询；不是重开一局。", font=font(26), fill=MUTED)
    card(canvas, (700, 824, 1856, 944), fill=(38, 31, 20), outline=AMBER, radius=18)
    d.text((730, 844), "MOTION MIMIC · 真拍待补", font=font(23, True), fill=AMBER)
    d.text((730, 884), "会话栈实现与单测已入库；真人语音验收录屏待补拍。", font=font(22), fill=FG)
    d.text((700, 958), "真拍清单：07c_suspend_resume.mp4（挂起 / 恢复会话栈）", font=font(18), fill=DIM)
    footer(canvas, 0.72, "CRO 留存点：长任务可中断、可恢复、可查询；基于已实现任务栈，真板真人语音录屏待补拍")


def build_evidence(canvas: Image.Image) -> None:
    header(canvas, "SCENE 10/12 · REAL CONSOLE + AUDIT CHAIN", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 824, 994), fill=CARD, outline=LINE, radius=28)
    d.text((94, 158), "真实管理台 · 第 7/8 步 · 风险 unknown", font=font(22, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "console_step_unknown_20261227.png", (90, 204, 798, 892), fit="contain", radius=16, pad=4)
    d.text((94, 920), "红条：「暂时没看清画面，请留意现场，稍后会再确认」", font=font(20), fill=AMBER)
    draw_pill(d, 862, 138, "10/12 · EVIDENCE / 过程可查", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((860, 192), "每一步，都留证据", font=font(64, True), fill=FG)
    d.text((862, 266), "不是黑箱：动作、验证结果、失败原因都能回看复核", font=font(23), fill=MUTED)
    cards = [
        ("01  动作", "板端执行每一步", ACCENT),
        ("02  验证", "ack / state_ok / unknown", ACCENT),
        ("03  留痕", "带图事件 + SHA-256 哈希链", AMBER),
        ("04  回看", "管理台与手机同一入口 · 可导出", ACCENT),
    ]
    coords = [(860, 318), (1362, 318), (860, 508), (1362, 508)]
    for (title, desc, col), (x, y) in zip(cards, coords):
        card(canvas, (x, y, x + 474, y + 162), fill=CARD2, outline=LINE, radius=18)
        d.text((x + 26, y + 26), title, font=font(28, True), fill=col)
        d.text((x + 26, y + 88), desc, font=font(22), fill=MUTED)
    d.text((860, 702), "无法验证就写 unknown；旧记录不篡改、可导出复核。", font=font(25), fill=MUTED)
    card(canvas, (860, 772, 1836, 892), fill=(14, 32, 34), outline=ACCENT, radius=18)
    d.text((886, 790), "哈希链示意（SHA-256 · prev → next）", font=font(20, True), fill=ACCENT)
    d.text((886, 832), "7f3a…e9c1   →   9b24…4d0a   →   2c77…1a8f", font=font(26, True), fill=FG)
    d.text((860, 936), "真实管理台截图 + 审计链结构示意 · 对应脚本 scripts/review_packet.py / audit 模块",
           font=font(18), fill=DIM)
    footer(canvas, 0.80, "CRO 信任凭证：每一步有验证、带图事件、SHA-256 链，可回看 / 可复核 / 可导出")


def build_arch(canvas: Image.Image) -> None:
    # Full generated one-pager already 1920x1080; keep every word readable.
    im = Image.open(ASSETS / "architecture_one_pager.png").convert("RGB")
    if im.size != (W, H):
        im = cover(im, W, H)
    canvas.paste(im, (0, 0))
    # CRO wayfinding: keep a thin film progress bar even on the full-bleed diagram.
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, H - 6, W, H), fill=(30, 54, 54))
    d.rectangle((0, H - 6, int(W * 0.93), H), fill=ACCENT)


def build_outro(canvas: Image.Image) -> None:
    header(canvas, "SCENE 12/12 · OUTRO · 开源可复现", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    logo = BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((140, 140), Image.LANCZOS)
        canvas.alpha_composite(lg, (W // 2 - 70, 126))
        d = ImageDraw.Draw(canvas)
    center_text(d, "灶灵 ZaoLing", 278, font(82, True), FG)
    center_text(d, "我家厨房请了个「灶灵」——替我盯灶，也教我开小灶，还能随时问", 390, font(34, True), AMBER)
    center_text(d, "一个 Agent，帮你守好厨房：安全巡检 · 烹饪教学 · 语音问答", 456, font(40, True), FG)
    chips = ["巡检", "烹饪", "语音"]
    widths = []
    fchip = font(28, True)
    for c in chips:
        widths.append(int(d.textlength(c, font=fchip)) + 56)
    total = sum(widths) + 28 * (len(chips) - 1)
    x = (W - total) // 2
    for c, wc in zip(chips, widths):
        d.rounded_rectangle((x, 536, x + wc, 600), radius=32, fill=(16, 48, 44), outline=ACCENT, width=2)
        cb = d.textbbox((0, 0), c, font=fchip)
        d.text((x + (wc - (cb[2] - cb[0])) // 2 - cb[0], 568 - (cb[3] - cb[1]) // 2 - cb[1]), c, font=fchip, fill=ACCENT)
        x += wc + 28
    # CRO final CTA：一个清晰动作（去仓库看/复跑）
    d.rounded_rectangle((430, 648, 1490, 738), radius=44, fill=CARD2, outline=ACCENT, width=3)
    center_text(d, "开源仓库：github.com/JaceHo/ZaoLing", 672, font(36, True), FG)
    center_text(d, "MIT 许可 · 可复跑测试 / 真板评测 / 证据链", 770, font(25, True), MUTED)
    center_text(d, "全片素材：2026-12-27 真板 / 手机 / 管理台实拍 + 明确标注的交互示意", 846, font(20), MUTED)
    center_text(d, "真板动态补拍清单见 docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md", 884, font(18), DIM)
    footer(canvas, 1.0, "灶灵 ZaoLing · 一个 Agent，帮你守好厨房 · 一个动作：GitHub 搜 JaceHo/ZaoLing")


def render_cook_still_plate(canvas: Image.Image, kind: str) -> None:
    header(canvas, "SCENE 08/12 · REAL CONSOLE + REAL BOARD FOOTAGE", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    specs = {
        "pool": {
            "img": ASSETS / "console_pool_20261227.png", "label": "真实管理台镜像 · 21:44 · 核对食材",
            "pill": "08/12 · COOK / 灶台私厨 · 食材池", "title": "先核对，再推荐",
            "bullets": [
                "相机 + 手机补拍 + 口述：三源汇成一个食材池",
                "15 样食材先核对；确认后才推荐，不替用户拿菜",
                "先看家里有什么，再决定今天吃什么",
            ],
            "note": "真实管理台镜像截图 · 2026-12-27 21:44 · 食材池 15 样",
        },
        "recommend": {
            "img": ASSETS / "console_recommend_20261227.png", "label": "真实管理台镜像 · 21:59 · 推荐态",
            "pill": "08/12 · COOK / 灶台私厨 · 推荐", "title": "推荐 3/4：玉米炒虾仁",
            "bullets": [
                "候选 3/4：玉米炒虾仁 · 约 12 分钟",
                "现有 16 样、缺 1 样虾仁，缺什么会明说",
                "本地 163 道真实菜谱检索 · 估算比外卖省 15–25 元",
            ],
            "note": "真实管理台镜像截图 · 2026-12-27 21:59 · 推荐玉米炒虾仁",
        },
        "step": {
            "img": ASSETS / "console_step_unknown_20261227.png", "label": "真实管理台镜像 · 22:07 · 第 7/8 步",
            "pill": "08/12 · COOK / 失败路径如实呈现", "title": "看不清，就报 unknown",
            "bullets": [
                "做菜到第 7/8 步：玉米排骨汤 · 计时还在走",
                "顶部不装 safe：如实显示「风险 unknown」",
                "提示留意现场，稍后再确认；失败路径可复核",
            ],
            "note": "真实管理台镜像 · 2026-12-27 22:07 · 第 7/8 步 · 菜品取自另一次真实餐次",
        },
    }
    sp = specs[kind]
    card(canvas, (64, 132, 904, 994), fill=CARD, outline=LINE, radius=28)
    d.text((94, 158), sp["label"], font=font(22, True), fill=ACCENT)
    paste_image(canvas, sp["img"], (90, 202, 878, 956), fit="contain", radius=16, pad=4)
    card(canvas, (940, 132, 1856, 994), fill=CARD, outline=LINE, radius=28)
    draw_pill(d, 974, 164, sp["pill"], size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((972, 226), sp["title"], font=font(62, True), fill=FG)
    d.line((974, 330, 1822, 330), fill=LINE, width=2)
    y = 372
    for b in sp["bullets"]:
        card(canvas, (972, y, 1824, y + 104), fill=CARD2, outline=LINE, radius=18)
        d.ellipse((998, y + 44, 1014, y + 60), fill=ACCENT)
        draw_wrapped(d, b, 1034, y + 32, font(26), FG, 758, 40, 2)
        y += 124
    d.text((974, 806), "确定性工程：本地菜谱检索 + 状态机 + 计时", font=font(24), fill=MUTED)
    d.text((974, 856), "拍照 / 手机补图 / 随口说，三源统一食材池", font=font(24), fill=MUTED)
    d.text((974, 932), sp["note"], font=font(20), fill=DIM)
    footer(canvas, 0.72, "真实素材：三次真实餐次的管理台镜像 + 真板完成态实拍（菜品不同因取自不同餐次）")


def render_cook_done_plate(canvas: Image.Image) -> None:
    header(canvas, "SCENE 08/12 · REAL BOARD FOOTAGE · 完成态", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 624, 994), fill=CARD, outline=LINE, radius=28)
    d.text((92, 158), "真板实拍 · 2026-12-27 · 62.4–68.4s", font=font(21, True), fill=ACCENT)
    card(canvas, (90, 200, 598, 956), fill=(8, 15, 17), outline=(38, 62, 62), radius=18)
    card(canvas, (690, 132, 1856, 994), fill=CARD, outline=LINE, radius=28)
    draw_pill(d, 724, 164, "08/12 · 灶台私厨 · 完成态", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((722, 226), "琥珀核桃仁，", font=font(64, True), fill=FG)
    d.text((722, 310), "做好了，趁热吃", font=font(64, True), fill=AMBER)
    d.line((724, 414, 1822, 414), fill=LINE, width=2)
    bullets = [
        "板端「灶台私厨」做完最后一步的真实提示",
        "分步语音 + 计时 + 完成态，都在同一块板",
        "真实拍摄 2026-12-27 · 菜品取自另一次真实餐次",
    ]
    y = 456
    for b in bullets:
        card(canvas, (722, y, 1824, y + 100), fill=CARD2, outline=LINE, radius=18)
        d.ellipse((748, y + 42, 764, y + 58), fill=AMBER)
        d.text((782, y + 30), b, font=font(26), fill=FG)
        y += 120
    draw_pill(d, 724, 848, "REAL BOARD FOOTAGE · 62.4–68.4s", size=21, fg=AMBER, fill=(38, 31, 20))
    d.text((724, 920), "真实真板完成态原片；分镜旁白覆盖原声", font=font(22), fill=MUTED)
    footer(canvas, 0.72, "真实素材：三次真实餐次管理台镜像 + 真板完成态实拍（菜品不同因取自不同餐次）")


# ---------------------------------------------------------------------------
# Timeline & encoding
# ---------------------------------------------------------------------------
def build_hook_agent(canvas: Image.Image) -> None:
    header(canvas, "SCENE 01/12 · 6s HOOK", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    draw_pill(d, 104, 168, "灶灵 ZaoLing · 厨房管家 Agent", size=25, fg=ACCENT, fill=(14, 48, 44))
    f_title = font(94, True)
    d.text((100, 238), "一个 Agent，", font=f_title, fill=FG)
    x = 100
    y = 350
    for seg, col in (("帮你", FG), ("打理厨房", AMBER)):
        d.text((x, y), seg, font=f_title, fill=col)
        x += d.textlength(seg, font=f_title)
    d.rounded_rectangle((104, 482, 560, 492), radius=5, fill=ACCENT)
    draw_wrapped(d, "一个 Agent，帮你守好厨房：安全巡检 · 烹饪教学 · 语音问答",
                 104, 518, font(42, True), FG, 1150, 56, 1)
    draw_wrapped(d, "装灶台上方的松果 CAM · 本地优先 · 开源 github.com/JaceHo/ZaoLing",
                 104, 590, font(23), MUTED, 1150, 34, 1)
    x = 104
    for label, col in (("真板实拍", ACCENT), ("模型判断 → 动作", AMBER), ("可复核证据链", ACCENT)):
        x += draw_pill(d, x, 656, label, size=23, fg=col, fill=(16, 40, 39)) + 14
    draw_wrapped(d, "三个本事共用同一个相机、同一个状态机；不是三个 App 拼起来。",
                 104, 742, font(26, True), FG, 1150, 38, 1)
    draw_wrapped(d, "先讲一块板、一个 Agent、三个本事；真板实拍 + 明确标注的示意补位，不用概念图冒充真机。",
                 104, 810, font(20), DIM, 1150, 32, 2)
    card(canvas, (1300, 132, 1852, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "kitchen_hero_20261227.png", (1324, 156, 1828, 946), fit="cover", radius=20)
    draw_pill(d, 1344, 170, "2026-12-27 真拍 · 自家厨房", size=19, fg=FG, fill=(8, 18, 20), outline=LINE)
    draw_pill(d, 1344, 888, "真板实拍 · 不是渲染图", size=19, fg=ACCENT, fill=(8, 18, 20), outline=LINE)
    footer(canvas, 0.02, "一个 Agent，帮你守好厨房：安全巡检 · 烹饪教学 · 语音问答；真板实拍 + 明确标注的示意补位 · 2026-12-28")


def render_overview_plate(canvas: Image.Image, mode: str) -> None:
    header(canvas, "SCENE 02/12 · REAL FOOTAGE · 三个本事总览", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (76, 132, 676, 994), fill=CARD, outline=LINE, radius=28)
    card(canvas, (98, 154, 654, 968), fill=(8, 15, 17), outline=(38, 62, 62), radius=18)
    card(canvas, (728, 132, 1848, 994), fill=CARD, outline=LINE, radius=28)
    draw_pill(d, 768, 150, "02/12 · 一个 Agent，帮你守好厨房", size=23, fg=ACCENT, fill=(15, 48, 44))
    d.text((766, 200), "一个 Agent，帮你守好厨房", font=font(64, True), fill=FG)
    d.text((768, 286), "共用同一块板、同一相机和同一套状态机", font=font(24), fill=MUTED)
    rows = [
        ("巡", "巡检", "自动盯防当前视野 · 手动多图补拍", "安全", ACCENT),
        ("烹", "烹饪", "食材池 · 教学 · 家庭设置 · 营养 · 提醒 · 记忆", "一餐", AMBER),
        ("语", "语音", "事实 / 自由问答 · 带当前上下文", "随问", ACCENT),
    ]
    y = 338
    for glyph, title, desc, badge, col in rows:
        card(canvas, (768, y, 1808, y + 102), fill=CARD2, outline=LINE, radius=18)
        d.rounded_rectangle((792, y + 18, 858, y + 84), radius=33, fill=(14, 46, 42), outline=col, width=2)
        gb = d.textbbox((0, 0), glyph, font=font(30, True))
        d.text((825 - (gb[2] - gb[0]) // 2 - gb[0], y + 51 - (gb[3] - gb[1]) // 2 - gb[1]),
               glyph, font=font(30, True), fill=col)
        d.text((884, y + 14), title, font=font(29, True), fill=FG)
        d.text((884, y + 56), desc, font=font(21), fill=MUTED)
        bf = font(18, True)
        bw = int(d.textlength(badge, font=bf)) + 26
        d.rounded_rectangle((1808 - bw - 20, y + 30, 1808 - 20, y + 70), radius=20,
                            fill=(16, 58, 52) if col == ACCENT else (42, 30, 20), outline=col, width=2)
        d.text((1808 - bw - 7, y + 37), badge, font=bf, fill=col)
        y += 114
    # 4 real inputs woven into the overview strip: live admin / /capture / /control / real food photos
    card(canvas, (768, 684, 1836, 970), fill=(14, 28, 30), outline=LINE, radius=18)
    tiles = [
        ("live_admin_home_wide_20261228.png", "管理台", "6 个 Tab · 真实看板", ACCENT),
        ("live_capture_wide_20261228.png", "手机 /capture", "多图补拍 · 两类隔离", ACCENT),
        ("live_control_wide_20261228.png", "手机 /control", "远程看现场 · 切模式", ACCENT),
        ("live_ingredients_mosaic_20261228.png", "真实食材照片", "冰箱拍的 → 食材本", AMBER),
    ]
    tw, gap = 252, 10
    x = 784
    for img_name, title, sub, col in tiles:
        paste_image(canvas, ASSETS / img_name, (x, 696, x + tw, 822), fit="cover", radius=10, pad=0)
        d.text((x + 4, 832), title, font=font(18, True), fill=col)
        d.text((x + 4, 862), sub, font=font(15), fill=MUTED)
        x += tw + gap
    d.text((884, 974), "2026-12-28 live：管理台 / 手机补拍 / 远程控制 / 真实食材照片，都在同一条产品链路里",
           font=font(15), fill=DIM)
    footer(canvas, 0.09, "一个 Agent，帮你守好厨房：安全巡检 · 烹饪教学 · 语音问答；管理台 / 远程控制 / 手机补拍 / 真实食材照片穿插展示")


def build_patrol_auto(canvas: Image.Image) -> None:
    header(canvas, "SCENE 03/12 · 巡检技能 · 自动巡检 · REAL CONSOLE", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 830, 994), fill=CARD, outline=LINE, radius=28)
    d.text((96, 158), "真实管理台 · 远程控制 Tab · 2026-12-28 live", font=font(21, True), fill=ACCENT)
    draw_pill(d, 700, 154, "LIVE", size=18, fg=ACCENT, fill=(15, 44, 41))
    paste_image(canvas, ASSETS / "live_admin_remote_20261228.png", (92, 204, 802, 908), fit="contain", radius=16, pad=4)
    d.text((96, 924), "管理台同屏看到板端画面 + 告警 + 自动 / 手动巡检入口", font=font(19), fill=MUTED)
    d.text((96, 958), "真实 live 页面 · 告警由板端当前状态给出", font=font(17), fill=DIM)
    draw_pill(d, 882, 138, "03/12 · 巡检 · 自动盯防", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((880, 192), "自动巡检：先看当前视野", font=font(58, True), fill=FG)
    d.text((882, 270), "同一帧看灶台 / 水槽 / 人在不在；自动只看当前画面", font=font(22), fill=MUTED)
    rows = [
        ("灶台", "锅具干烧风险 · 中（右侧电磁炉）", "状态 warn", AMBER, AMBER),
        ("水槽", "画面未见明确异常", "状态 safe", ACCENT, ACCENT),
        ("人在场", "在家模式 · 提示立即确认", "状态 warn", AMBER, AMBER),
    ]
    y = 320
    for name, desc, badge, bcol, tcol in rows:
        card(canvas, (882, y, 1856, y + 98), fill=CARD2, outline=LINE, radius=18)
        d.text((906, y + 14), name, font=font(27, True), fill=FG)
        d.text((906, y + 54), desc, font=font(22), fill=MUTED)
        bf = font(19, True)
        bw = int(d.textlength(badge, font=bf)) + 28
        d.rounded_rectangle((1856 - bw - 22, y + 24, 1856 - 22, y + 64), radius=20,
                            fill=(42, 29, 20) if bcol == AMBER else (16, 58, 52), outline=bcol, width=2)
        d.text((1856 - bw - 7, y + 31), badge, font=bf, fill=bcol)
        y += 112
    card(canvas, (882, 664, 1856, 804), fill=(14, 32, 34), outline=ACCENT, radius=18)
    d.text((908, 682), "MiniCPM 给结构化判断 → 确定性状态机跨帧决策", font=font(23, True), fill=ACCENT)
    d.text((908, 722), "看不清就报 unknown，不假报 safe；低光 / 遮挡可进入省电休眠", font=font(21), fill=FG)
    d.text((908, 758), "告警与 unknown 强制唤醒；开灯 / 触摸恢复预览", font=font(19), fill=MUTED)
    card(canvas, (882, 824, 1856, 940), fill=CARD2, outline=LINE, radius=18)
    d.text((908, 840), "自动 = 当前视野；想补多个位置 / 挡视角", font=font(22, True), fill=AMBER)
    d.text((908, 882), "下一步：手机手动巡检，多图合并成一份报告 →", font=font(21), fill=MUTED)
    d.text((882, 956), "右：结构化输出重构示意 · 同帧三目标真板动态待补拍", font=font(17), fill=DIM)
    footer(canvas, 0.18, "巡检技能 · 自动：当前视野同帧三目标 → 模型判断 → 状态机决策；unknown 不假报 safe，低光可休眠省电")


def build_patrol_manual(canvas: Image.Image) -> None:
    header(canvas, "SCENE 04/12 · 巡检技能 · 手动补拍 + 手机补图", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 454, 994), fill=CARD, outline=LINE, radius=28)
    d.text((90, 156), "真实手机 /capture · 2026-12-28 live", font=font(18, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "live_capture_mobile_20261228.png", (84, 198, 434, 930), fit="contain", radius=14, pad=0)
    d.text((90, 940), "复杂场景 / 多角度 → 一次选多张", font=font(18), fill=FG)
    d.text((90, 966), "同一页区分巡检补拍 / 补充食材", font=font(15), fill=DIM)
    draw_pill(d, 496, 138, "04/12 · 巡检 · 手动补拍", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((494, 186), "看不见？手机多图补拍", font=font(60, True), fill=FG)
    d.text((496, 262), "自动巡检只看当前视野；手动巡检由手机逐张补拍，合并成一份报告", font=font(22), fill=MUTED)
    # left flow
    card(canvas, (496, 322, 1132, 638), fill=CARD2, outline=LINE, radius=20)
    d.text((522, 340), "手机一次传多张", font=font(27, True), fill=ACCENT)
    bullets = [
        "挡视角 / 多位置：灶台、水槽、两个炉具都可逐张拍",
        "每张照片是一个补拍点位，不套固定机位时序",
        "逐张分析 → 合并成一份巡检报告",
    ]
    yy = 386
    for b in bullets:
        d.ellipse((524, yy + 7, 536, yy + 19), fill=ACCENT)
        draw_wrapped(d, b, 552, yy, font(21), FG, 548, 30, 2)
        yy += 46 if len(b) <= 22 else 66
    # mini tile flow
    tiles = [("灶台 A", AMBER), ("灶台 B", AMBER), ("水槽", ACCENT)]
    tx = 522
    for label, col in tiles:
        d.rounded_rectangle((tx, 542, tx + 146, 606), radius=14, fill=(12, 26, 28), outline=col, width=2)
        tb = d.textbbox((0, 0), label, font=font(20, True))
        d.text((tx + 73 - (tb[2] - tb[0]) // 2 - tb[0], 560), label, font=font(20, True), fill=col)
        tx += 158
    d.text((1000, 560), "→  1 份报告", font=font(22, True), fill=FG)
    # right isolation
    card(canvas, (1158, 322, 1828, 638), fill=CARD2, outline=LINE, radius=20)
    d.text((1184, 340), "同一页，两类场景严格隔离", font=font(27, True), fill=ACCENT)
    iso = [
        ("巡检补拍", "只用于手动巡检分析 → 合并巡检报告", AMBER),
        ("补充食材", "只并入食材本 → 不混进巡检事件", ACCENT),
    ]
    yy = 394
    for name, desc, col in iso:
        draw_pill(d, 1184, yy, name, size=20, fg=col, fill=(16, 42, 41) if col == ACCENT else (44, 32, 18))
        d.text((1310, yy + 4), desc, font=font(21), fill=FG)
        yy += 74
    d.text((1184, 548), "状态 / 事件 / 消费 / 历史 / 详情按场景分开，", font=font(20), fill=MUTED)
    d.text((1184, 584), "不把补食材的照片算进巡检，也不漏分析。", font=font(20), fill=MUTED)
    # bottom real live pages: capture inbox + remote control, woven into scene
    card(canvas, (496, 662, 1828, 958), fill=CARD, outline=LINE, radius=20)
    paste_image(canvas, ASSETS / "live_capture_list_wide_20261228.png", (516, 686, 848, 928), fit="cover", radius=14, pad=0)
    draw_pill(d, 526, 696, "已收记录 · 真实食材缩略图", size=14, fg=FG, fill=(8, 18, 20), outline=LINE)
    paste_image(canvas, ASSETS / "live_control_wide_20261228.png", (872, 686, 1204, 928), fit="cover", radius=14, pad=0)
    draw_pill(d, 882, 696, "远程控制 · 实时画面", size=14, fg=FG, fill=(8, 18, 20), outline=LINE)
    d.text((1230, 678), "真手机页面穿插", font=font(21, True), fill=ACCENT)
    d.text((1230, 716), "手机 /capture：一次选多张；巡检补拍 /", font=font(18), fill=FG)
    d.text((1230, 744), "补充食材按场景标签、状态、历史分开记录", font=font(18), fill=FG)
    d.text((1230, 782), "手机 /control：同组件看现场、切模式、", font=font(18), fill=FG)
    d.text((1230, 810), "点快捷菜单；确认在场必须在设备旁", font=font(18), fill=FG)
    d.text((1230, 850), "底部实拍：已收记录里的真实食材缩略图 +", font=font(16), fill=MUTED)
    d.text((1230, 876), "远程控制实时预览（2026-12-28 live）", font=font(16), fill=MUTED)
    d.text((1230, 916), "真板多图合并流程待补拍；当前为真实页面 + 流程说明", font=font(15), fill=DIM)
    footer(canvas, 0.27, "巡检技能 · 手动：手机多图补拍合并一份报告；巡检补拍 / 补充食材严格隔离；远程控制只查看控制，不冒充在场确认")


def build_patrol_loop(canvas: Image.Image) -> None:
    header(canvas, "SCENE 05/12 · 巡检技能 · 判定→动作→确认（标注示意）", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 834, 994), fill=CARD, outline=LINE, radius=28)
    d.text((96, 158), "真实板端屏幕 · 2026-12-28 live", font=font(22, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "live_board_screen_20261228.jpg", (92, 204, 806, 764), fit="contain", radius=16, pad=4)
    d.text((96, 800), "当前板端告警：灶台锅具干烧风险（中）", font=font(22, True), fill=AMBER)
    d.text((96, 844), "同屏入口：自动巡检 / 手动巡检 / 切到离开厨房 / 确认在场", font=font(20), fill=FG)
    d.text((96, 886), "管理台「远程控制」Tab 与手机 /control 可同时看到这帧画面与告警", font=font(19), fill=MUTED)
    d.text((96, 934), "真实 640×480 板端当前屏幕 · 10:34 live", font=font(16), fill=DIM)
    draw_pill(d, 886, 138, "05/12 · 巡检 · 判定→动作", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((884, 192), "判定之后，动作落地", font=font(62, True), fill=FG)
    d.text((886, 270), "away + 灶热 + 无人看管 → 15s 宽限 → danger", font=font(24), fill=MUTED)
    items = [
        ("1", "判定", "模型给结构化隐患 + 置信度；状态机跨帧确认 away / 灶热 / 无人", "状态机", ACCENT),
        ("2", "动作", "屏幕红条 + 语音喊话 + 手机推送，同一时刻发出并留痕", "三端动作", RED),
        ("3", "确认", "误报？设备旁说「我在这里」→ 确认窗口内降级 safe", "必须在场", AMBER),
    ]
    y = 318
    for no, title, detail, badge, col in items:
        card(canvas, (886, y, 1856, y + 122), fill=CARD2, outline=col if no == "2" else LINE, radius=18)
        d.rounded_rectangle((910, y + 24, 958, y + 72), radius=24,
                            fill=(40, 24, 24) if col == RED else (16, 44, 42), outline=col, width=2)
        nb = d.textbbox((0, 0), no, font=font(25, True))
        d.text((934 - (nb[2] - nb[0]) // 2 - nb[0], y + 48 - (nb[3] - nb[1]) // 2 - nb[1]),
               no, font=font(25, True), fill=col)
        d.text((976, y + 18), title, font=font(29, True), fill=FG)
        draw_wrapped(d, detail, 976, y + 60, font(21), MUTED, 704, 30, 2)
        bf = font(19, True)
        bw = int(d.textlength(badge, font=bf)) + 28
        d.rounded_rectangle((1856 - bw - 22, y + 28, 1856 - 22, y + 68), radius=20,
                            fill=(48, 20, 22) if col == RED else (42, 30, 20) if col == AMBER else (16, 58, 52),
                            outline=col, width=2)
        d.text((1856 - bw - 7, y + 35), badge, font=bf, fill=col)
        y += 136
    card(canvas, (886, 744, 1856, 946), fill=(38, 31, 20), outline=AMBER, radius=18)
    d.text((916, 762), "MOTION MIMIC · 确认交互示意（真拍待补）", font=font(22, True), fill=AMBER)
    d.text((916, 804), "安全边界：确认必须在设备旁；手机远程确认仍为规划中，不冒充已实现。", font=font(22, True), fill=FG)
    d.text((916, 846), "手机 /control 只做远程查看与控制，不能远程点「我在这里」。", font=font(20), fill=MUTED)
    d.text((916, 888), "动作发出 ≠ 生效：验证结果与哈希留痕在证据链一段展开。", font=font(19), fill=MUTED)
    footer(canvas, 0.33, "巡检技能 · 闭环：模型判断→状态机→三端动作；误报需设备旁确认，手机远程确认未上线；动作验证与留痕随后展开")


def build_cook_pool(canvas: Image.Image) -> None:
    header(canvas, "SCENE 06/12 · 烹饪技能 · 食材池 → 推荐", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 884, 994), fill=CARD, outline=LINE, radius=28)
    d.text((94, 158), "真实管理台镜像 · 2026-12-27 21:44 / 21:59", font=font(22, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "console_pool_20261227.png", (90, 204, 858, 900), fit="contain", radius=16, pad=4)
    d.text((94, 918), "21:44 核对 15 样食材 → 21:59 推荐 3/4：玉米炒虾仁", font=font(20), fill=MUTED)
    d.text((94, 952), "真实管理台餐次截图 + 手机拍的冰箱食材照片", font=font(17), fill=DIM)
    draw_pill(d, 920, 138, "06/12 · 烹饪 · 食材池", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((918, 192), "先看食材池，再推荐", font=font(60, True), fill=FG)
    d.text((920, 270), "拍台面 / 手机补图 / 随口说 → 一个食材池", font=font(23), fill=MUTED)
    rows = [
        ("三源汇池", "相机拍台面 + 手机补图 + 口头补充；都进同一个食材池", ACCENT),
        ("先核对", "15 样现有食材先核对；确认后才推荐，不替用户拿菜", AMBER),
        ("本地检索", "163 道真实菜谱确定性检索，不让模型自由编步骤", ACCENT),
    ]
    y = 326
    for title, desc, col in rows:
        card(canvas, (920, y, 1856, y + 94), fill=CARD2, outline=LINE, radius=18)
        d.text((946, y + 14), title, font=font(26, True), fill=col)
        d.text((946, y + 54), desc, font=font(21), fill=MUTED)
        y += 106
    # real food photos from the live photo inbox — visibly woven into the cooking scene
    card(canvas, (920, 636, 1856, 964), fill=(14, 32, 34), outline=ACCENT, radius=20)
    d.text((946, 650), "真实食材照片 · 手机拍冰箱 / 冻柜 → 食材本", font=font(20, True), fill=ACCENT)
    photo_tiles = [
        ("live_ingredient_cabbage_20261228.png", "白菜 / 青椒", 948, 686),
        ("live_ingredient_eggs_20261228.png", "鸡蛋", 1232, 686),
        ("live_ingredient_meat_20261228.png", "排骨 / 肉", 948, 824),
        ("live_ingredient_freezer_20261228.png", "冻虾 / 冻品", 1232, 824),
    ]
    for img_name, label, x, y in photo_tiles:
        paste_image(canvas, ASSETS / img_name, (x, y, x + 276, y + 126), fit="cover", radius=12, pad=0)
        draw_pill(d, x + 8, y + 90, label, size=15, fg=FG, fill=(8, 18, 20), outline=LINE)
    d.text((1534, 688), "7 张照片", font=font(26, True), fill=FG)
    d.text((1534, 726), "已并入食材本", font=font(19, True), fill=ACCENT)
    d.text((1534, 768), "16 样现有食材", font=font(24, True), fill=AMBER)
    d.text((1534, 808), "缺 1 样虾仁 → 明说", font=font(18), fill=FG)
    d.text((1534, 842), "推荐 3/4", font=font(18), fill=ACCENT)
    d.text((1534, 872), "玉米炒虾仁", font=font(21, True), fill=AMBER)
    d.text((1534, 906), "约 12 分钟", font=font(18), fill=MUTED)
    d.text((1534, 936), "手机上传 → 食材池", font=font(15), fill=DIM)
    footer(canvas, 0.45, "烹饪技能 · 1/3：三源食材池 + 真实冰箱食材照片 → 先核对 → 163 道本地菜谱推荐；缺什么、看不清都如实说")


def build_cook_teach(canvas: Image.Image) -> None:
    header(canvas, "SCENE 07/12 · 烹饪技能 · 分步教学 + 提醒 + 任务栈", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 630, 994), fill=CARD, outline=LINE, radius=28)
    d.text((92, 156), "真板实拍 · 2026-12-27 · 完成态片段", font=font(20, True), fill=ACCENT)
    card(canvas, (86, 194, 608, 932), fill=(8, 15, 17), outline=(38, 62, 62), radius=18)
    d.text((92, 950), "真实真板完成态画面；旁白覆盖原声", font=font(18), fill=MUTED)
    draw_pill(d, 680, 138, "07/12 · 烹饪 · 教学 / 提醒 / 记忆", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((678, 190), "分步教，也会提醒", font=font(62, True), fill=FG)
    d.text((680, 268), "每一步：屏幕步骤卡 + 语音讲解 + 计时提醒；看清才继续", font=font(23), fill=MUTED)
    rows = [
        ("教学", "步骤卡 + 语音逐步讲；食材不够可换一道、按现有食材做", ACCENT),
        ("提醒", "步骤计时 / 独立提醒到点：屏幕 + 语音 + 飞书推送", ACCENT),
        ("失败路径", "第 7/8 步看不清 → 报 unknown，不假演下一步", AMBER),
    ]
    y = 326
    for title, desc, col in rows:
        card(canvas, (680, y, 1856, y + 100), fill=CARD2, outline=LINE, radius=18)
        d.text((706, y + 14), title, font=font(27, True), fill=col)
        d.text((706, y + 56), desc, font=font(21), fill=MUTED)
        y += 112
    card(canvas, (680, 676, 1856, 950), fill=(38, 31, 20), outline=AMBER, radius=20)
    d.text((710, 694), "任务栈 · 被叫走也不丢进度", font=font(28, True), fill=AMBER)
    draw_pill(d, 1584, 690, "交互示意 · 真拍待补", size=16, fg=AMBER, fill=(48, 34, 20))
    d.text((710, 744), "说「先等等」→ 任务挂起，保留步骤 / 计时 / 会话上下文", font=font(22), fill=FG)
    d.text((710, 786), "说「回来继续」→ 从原步骤和计时接着走，不重开一局", font=font(22), fill=FG)
    d.text((710, 838), "任务栈实现与单测已入库；真人语音验收录屏待补拍。", font=font(20), fill=MUTED)
    d.text((710, 880), "真实完成态片段 62.4–68.4s · 菜品来自另一次真实餐次", font=font(17), fill=DIM)
    footer(canvas, 0.56, "烹饪技能 · 2/3：分步教学 + 计时提醒 + unknown 失败路径；任务栈交互为标注示意，真拍待补")


def build_cook_home(canvas: Image.Image) -> None:
    header(canvas, "SCENE 08/12 · 烹饪技能 · 家庭设置 / 营养 / 记忆", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 660, 994), fill=CARD, outline=LINE, radius=28)
    d.text((90, 158), "真板营养条渲染 · 示例数据", font=font(21, True), fill=ACCENT)
    paste_image(canvas, ROOT / "data" / "board_nutrition_ui.png", (86, 198, 638, 650), fit="contain", radius=14, pad=4)
    d.text((90, 676), "只记确认吃掉的餐次", font=font(24, True), fill=FG)
    d.text((90, 720), "粗估 ±30% · 非医疗建议", font=font(22), fill=AMBER)
    d.text((90, 764), "饮食记录纯文本 · 哈希链 · 可删除", font=font(21), fill=MUTED)
    d.text((90, 808), "四类持久记忆：忌口 / 做菜进度 /", font=font(20), fill=MUTED)
    d.text((90, 842), "家庭档案 / 饮食记录", font=font(20), fill=MUTED)
    draw_wrapped(d, "截图里的 369 千卡等是板端预置示例数据，不是真实用户数据。",
                 90, 900, font(16), DIM, 540, 26, 2)
    draw_pill(d, 704, 138, "08/12 · 烹饪 · 家庭 / 营养 / 记忆", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((702, 190), "越用越懂你家", font=font(64, True), fill=FG)
    d.text((704, 270), "家庭设置、营养粗估、持久记忆，长在同一个厨房 Agent 里", font=font(23), fill=MUTED)
    cards = [
        (326, 144, "家庭设置", "家庭档案：成人 / 老人 / 学龄儿童；忌口偏好 + 份量，可多人叠加参考", ACCENT),
        (486, 172, "营养粗估", "只统计明确确认「开饭 / 记一下这顿」的餐次；对照膳食参考看缺口，下一顿按缺口推荐；±30% 粗估，非医疗建议", AMBER),
        (674, 172, "持久记忆", "忌口偏好 / 做菜进度 / 家庭档案 / 饮食记录；跨重启保留，可改份数、删上一顿、清空记录", ACCENT),
    ]
    for y, h, title, desc, col in cards:
        card(canvas, (704, y, 1856, y + h), fill=CARD2, outline=LINE, radius=18)
        d.text((730, y + 18), title, font=font(29, True), fill=col)
        draw_wrapped(d, desc, 730, y + 64, font(22), FG, 1088, 32, 3)
    d.text((704, 868), "说错了能改、能删；没记录的餐次显示「未记录」，不把 0 当实际没吃。", font=font(21), fill=MUTED)
    d.text((704, 914), "家庭档案 / 饮食记录存本地、可清空；饮食记录不含照片与音频。", font=font(20), fill=MUTED)
    footer(canvas, 0.69, "烹饪技能 · 3/3：家庭设置 + 营养粗估 + 四类持久记忆；只记确认餐次，粗估非医疗建议，可改可删")


def build_voice_context(canvas: Image.Image) -> None:
    header(canvas, "SCENE 09/12 · 语音技能 · 事实/自由问答 + 上下文（标注示意）", right_color=AMBER)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 582, 994), fill=CARD, outline=LINE, radius=28)
    paste_image(canvas, ASSETS / "board_hardware_hero_20261227.png", (88, 154, 558, 938), fit="contain", radius=18, pad=4)
    draw_pill(d, 96, 172, "示意补位", size=20, fg=AMBER, fill=(40, 30, 18))
    d.text((88, 950), "真实真板素材 · 对话为示意", font=font(19), fill=MUTED)
    draw_pill(d, 650, 138, "09/12 · 语音 · 事实/自由问答", size=22, fg=AMBER, fill=(44, 32, 18))
    d.text((648, 190), "随口问，带着上下文答", font=font(58, True), fill=FG)
    d.text((650, 266), "不限于菜谱：事实问答 / 自由追问，当前厨房状态自动带入", font=font(22), fill=MUTED)
    chips = ["当前菜/步骤", "食材池", "计时", "巡检状态", "饮食记忆"]
    x = 650
    for c in chips:
        x += draw_pill(d, x, 312, c, size=17, fg=ACCENT, fill=(14, 42, 40)) + 10
    qas = [
        ("鸡蛋要煎多久？", "中火 2–3 分钟，翻面再煎 1 分钟。", "烹饪上下文"),
        ("今天吃了什么？", "已记 2 餐；晚餐未记录，营养只是粗估。", "饮食记忆"),
        ("刚才巡检怎么样？", "最近一轮无新事件，人在场 safe。", "巡检上下文"),
    ]
    y = 366
    for q, a, tag in qas:
        card(canvas, (650, y, 1856, y + 108), fill=CARD2, outline=LINE, radius=18)
        d.text((676, y + 12), f"问：{q}", font=font(22, True), fill=AMBER)
        d.text((676, y + 58), f"答：{a}", font=font(23), fill=FG)
        draw_pill(d, 1610, y + 12, tag, size=15, fg=ACCENT, fill=(14, 42, 40))
        y += 120
    card(canvas, (650, 736, 1856, 932), fill=(38, 31, 20), outline=AMBER, radius=18)
    d.text((680, 752), "边界说明（与真板口径一致）", font=font(22, True), fill=AMBER)
    d.text((680, 792), "已验证：顺序多轮 + QA USB 近端随时打断", font=font(22, True), fill=ACCENT)
    d.text((680, 832), "未通过：内置麦声学打断（2026-12-27 复测）— 不宣称「随时打断」", font=font(21, True), fill=FG)
    d.text((680, 880), "语音交互为标注示意；真板动态片段待补拍。", font=font(19), fill=MUTED)
    footer(canvas, 0.81, "语音技能：事实/自由问答不限菜谱，上下文自动带入；顺序多轮/QA USB 已验证，内置麦打断未通过如实标注")


def build_evidence_v2(canvas: Image.Image) -> None:
    header(canvas, "SCENE 10/12 · 动作验证 + 证据链 · REAL CONSOLE", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    card(canvas, (64, 132, 824, 994), fill=CARD, outline=LINE, radius=28)
    d.text((94, 158), "真实管理台 · 记录与报告（2026-12-28 live）", font=font(21, True), fill=ACCENT)
    paste_image(canvas, ASSETS / "live_admin_records_20261228.png", (90, 204, 798, 884), fit="contain", radius=16, pad=4)
    d.text((94, 902), "哈希链 OK · 1558 条逐条校验；照片不一致 5 条主动标红复核", font=font(18), fill=AMBER)
    d.text((94, 936), "可回看 / 复核 / 导出 HTML · MD · CSV", font=font(18), fill=MUTED)
    d.text((94, 966), "真实 live 管理台证据页 · 不隐藏未通过项", font=font(16), fill=DIM)
    draw_pill(d, 862, 138, "10/12 · 动作验证 / 过程可查", size=22, fg=ACCENT, fill=(15, 48, 44))
    d.text((860, 192), "不是黑箱：动作→验证→留痕", font=font(56, True), fill=FG)
    d.text((862, 264), "每一步动作都有验证；带图事件写进 SHA-256 链，可回看 / 复核 / 导出", font=font(22), fill=MUTED)
    cards = [
        ("01  动作", "板端执行每一步", ACCENT),
        ("02  验证", "ack / state_ok / unknown", ACCENT),
        ("03  留痕", "带图事件 + SHA-256 哈希链", AMBER),
        ("04  回看", "管理台与手机同一入口 · 可导出", ACCENT),
    ]
    coords = [(860, 314), (1362, 314), (860, 492), (1362, 492)]
    for (title, desc, col), (x, y) in zip(cards, coords):
        card(canvas, (x, y, x + 474, y + 152), fill=CARD2, outline=LINE, radius=18)
        d.text((x + 26, y + 24), title, font=font(27, True), fill=col)
        d.text((x + 26, y + 84), desc, font=font(21), fill=MUTED)
    d.text((860, 670), "低光 / 遮挡：看不清就报 unknown，夜间自动休眠省电（开灯 / 触摸唤醒）", font=font(21, True), fill=AMBER)
    card(canvas, (860, 728, 1836, 856), fill=(14, 32, 34), outline=ACCENT, radius=18)
    d.text((886, 746), "哈希链示意（SHA-256 · prev → next）", font=font(20, True), fill=ACCENT)
    d.text((886, 790), "7f3a…e9c1   →   9b24…4d0a   →   2c77…1a8f", font=font(26, True), fill=FG)
    d.text((860, 884), "无法验证就写 unknown；旧记录不篡改、可导出复核。", font=font(22), fill=MUTED)
    d.text((860, 936), "真实管理台截图 + 审计链结构示意 · 对应 scripts/review_packet.py / audit 模块", font=font(17), fill=DIM)
    footer(canvas, 0.89, "信任凭证：每步动作有验证、带图事件、SHA-256 链可回看 / 复核 / 导出；低光 unknown + 省电休眠")


def build_outro_agent(canvas: Image.Image) -> None:
    header(canvas, "SCENE 12/12 · OUTRO · 开源可复现", right_color=ACCENT)
    d = ImageDraw.Draw(canvas)
    logo = BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((140, 140), Image.LANCZOS)
        canvas.alpha_composite(lg, (W // 2 - 70, 126))
        d = ImageDraw.Draw(canvas)
    center_text(d, "灶灵 ZaoLing", 278, font(82, True), FG)
    center_text(d, "一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答", 386, font(43, True), AMBER)
    center_text(d, "巡检 · 烹饪 · 语音 —— 都在这块板端闭环", 454, font(34, True), FG)
    chips = ["巡检", "烹饪", "语音"]
    widths = []
    fchip = font(27, True)
    for c in chips:
        widths.append(int(d.textlength(c, font=fchip)) + 56)
    total = sum(widths) + 28 * (len(chips) - 1)
    x = (W - total) // 2
    for c, wc in zip(chips, widths):
        d.rounded_rectangle((x, 516, x + wc, 574), radius=29, fill=(16, 48, 44), outline=ACCENT, width=2)
        cb = d.textbbox((0, 0), c, font=fchip)
        d.text((x + (wc - (cb[2] - cb[0])) // 2 - cb[0], 545 - (cb[3] - cb[1]) // 2 - cb[1]),
               c, font=fchip, fill=ACCENT)
        x += wc + 28
    d.rounded_rectangle((404, 622, 1516, 712), radius=44, fill=CARD2, outline=ACCENT, width=3)
    center_text(d, "开源仓库：github.com/JaceHo/ZaoLing", 646, font(36, True), FG)
    center_text(d, "MIT 许可 · 可复跑测试 / 真板评测 / 证据链", 746, font(25, True), MUTED)
    center_text(d, "全片素材：2026-12-27~28 真板 / 手机 / 管理台 live + 真实食材照片 + 明确标注的交互示意", 824, font(20), MUTED)
    center_text(d, "真板动态补拍清单见 docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md", 864, font(18), DIM)
    footer(canvas, 1.0, "灶灵 ZaoLing · 一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答 · 一个动作：GitHub 搜 JaceHo/ZaoLing")


SCENES = [
    {
        "id": "hook", "title": "片头 · 一个 Agent，帮你守好厨房", "duration": 6.0, "progress": 0.02,
        "kind": "plate", "render": build_hook_agent, "bg": "kitchen",
        "right": "SCENE 01/12 · 6s HOOK",
        "footer": "CRO 首屏：5 秒说清 是什么 / 帮我做什么 / 凭什么信；先讲 三个本事厨房 Agent",
        "vo": "灶灵，一个 Agent，帮你守好厨房：安全巡检，烹饪教学，语音问答。",
        "material": "real kitchen still + typography (CRO ATF rewrite)",
        "takeaway": "5 秒内知道：灶灵是一个厨房 Agent：一个 Agent，帮你守好厨房（安全巡检 / 烹饪教学 / 语音问答），不是三个 App",
        "bridge": "这 三个本事怎么协作？→ 总览",
        "cro_fix": "去掉以灶安全为全局钩子的旧首屏；先讲 三个本事厨房 Agent，再按技能逐一摊开",
    },
    {
        "id": "overview", "title": "三个本事，共用一块板", "duration": 12.0, "progress": 0.09,
        "kind": "intro", "bg": "kitchen",
        "right": "SCENE 02/12 · REAL FOOTAGE · 三个本事总览",
        "footer": "CRO 信息架构：先给 三个本事总览；管理台 / 远程控制 / 手机补拍 / 真实食材照片用 2026-12-28 live 页面与照片穿插",
        "vo": "巡检看安全，烹饪管一餐，语音随时问；管理台、远程控制、手机补图和真实食材照片，都串在同一条链路上。",
        "material": "real clips d7_kitchen + d7_board + live 2026-12-28 admin /capture /control + real fridge ingredient photos",
        "takeaway": "一块板、一个 Agent、三个本事；管理台 / 远程控制 / 手机补拍 / 真实食材照片都是同一条链路上的真实证据",
        "bridge": "先摊开巡检：自动盯当前视野，手动多图补拍 →",
        "cro_fix": "按用户任务（JTBD）给 三个本事总览；底部用 4 个真实 live 缩略图把管理台 / 手机补拍 / 远程控制 / 真实食材照片可视化穿插",
    },
    {
        "id": "patrol_auto", "title": "巡检 · 自动盯当前视野", "duration": 15.0, "progress": 0.18,
        "kind": "plate", "render": build_patrol_auto, "bg": "console_remote_board",
        "right": "SCENE 03/12 · 巡检技能 · 自动巡检",
        "footer": "巡检技能 · 自动：当前视野同帧三目标 → 模型判断 → 状态机决策；unknown 不假报 safe，低光可休眠省电",
        "vo": "自动巡检只看当前视野：同一帧看灶台、水槽、人在不在。模型给判断，状态机做决定；看不清就报 unknown，不假报 safe。",
        "material": "real live admin remote-control tab screenshot 2026-12-28 + structured-output motion graphic",
        "takeaway": "自动巡检 = 当前视野同帧三目标；管理台同屏看到板端画面与告警；模型判断、状态机决策，unknown 不假报 safe",
        "bridge": "当前视野看不到怎么办？→ 手机手动多图补拍",
        "cro_fix": "把巡检从全局主角降为技能 1，先讲清自动巡检边界（只看当前视野）与 unknown/省电",
    },
    {
        "id": "patrol_manual", "title": "巡检 · 手机多图补拍", "duration": 13.0, "progress": 0.27,
        "kind": "plate", "render": build_patrol_manual, "bg": "console_pool",
        "right": "SCENE 04/12 · 巡检技能 · 手动补拍",
        "footer": "巡检技能 · 手动：手机多图补拍合并一份报告；巡检补拍 / 补充食材严格隔离；远程控制只查看控制，不冒充在场确认",
        "vo": "看不到或想补多个位置，就点手动巡检：手机一次传多张灶台、水槽，合并成一份报告；补图页把巡检补拍和补充食材严格分开。",
        "material": "real live phone /capture + inbox list + /control screenshots 2026-12-28 + flow diagram",
        "takeaway": "挡视角/多位置 → 手机多图补拍合并成一份报告；巡检补拍 / 补充食材严格隔离；真实食材缩略图 + 远程控制同屏穿插",
        "bridge": "拍到了，下一步怎么判定和处置？→",
        "cro_fix": "新增手动巡检 + 手机多图补拍；把远程补图/远程控制作为穿插辅助并保留场景隔离边界",
    },
    {
        "id": "patrol_loop", "title": "巡检 · 判定→动作→确认", "duration": 15.0, "progress": 0.33,
        "kind": "plate", "render": build_patrol_loop, "bg": "console_remote_board",
        "right": "SCENE 05/12 · 巡检技能 · 判定→动作", "mimic": True, "tag": "真实+示意",
        "footer": "巡检技能 · 闭环：模型判断→状态机→三端动作；误报需设备旁确认，手机远程确认未上线；动作验证与留痕随后展开",
        "vo": "离开厨房、灶有余温且无人，十五秒后升级 danger：红条、喊话、推送；误报在设备旁说「我在这里」降级，手机远程确认未上线。",
        "material": "real live board screen 640x480 2026-12-28 + labeled confirmation mimic",
        "takeaway": "away+灶热+无人→15s→danger 三端动作；误报在设备旁确认，手机远程确认未上线",
        "bridge": "巡检闭环讲完，摊开烹饪技能：先看食材池 →",
        "cro_fix": "把安全放回巡检技能内部；保留动作←判定红线证据与手机远程确认边界；MIMIC 明示",
    },
    {
        "id": "cook_pool", "title": "烹饪 · 食材池 → 推荐", "duration": 15.0, "progress": 0.45,
        "kind": "plate", "render": build_cook_pool, "bg": "console_pool",
        "right": "SCENE 06/12 · 烹饪技能 · 食材池",
        "footer": "烹饪技能 · 1/3：三源食材池 → 先核对 → 163 道本地菜谱推荐；缺什么、看不清都如实说",
        "vo": "烹饪不是甩菜谱：拍台面、手机补图、随口说，三源汇成一个食材池；先核对家里有什么，再从 163 道本地真实菜谱里推荐，缺什么明说。",
        "material": "real admin pool screenshots 21:44/21:59 + real fridge/freezer ingredient photos from live photo inbox",
        "takeaway": "真实冰箱食材照片 + 拍台面 / 手机补图 / 随口说 → 一个食材池；先核对，再从 163 道本地菜谱推荐",
        "bridge": "选好菜，它怎么教你做？→",
        "cro_fix": "烹饪技能第 1 场：食材池三源 + 先核对再推荐，手机补图在这里自然带过",
    },
    {
        "id": "cook_teach", "title": "烹饪 · 分步教 + 提醒 + 任务栈", "duration": 16.0, "progress": 0.56,
        "kind": "video_plate", "render": build_cook_teach, "bg": "board_done_hero",
        "clip": "d7_board_done_20261227.mp4", "video_box": (94, 204, 600, 922),
        "right": "SCENE 07/12 · 烹饪技能 · 分步教学", "mimic": True, "tag": "真实+示意",
        "footer": "烹饪技能 · 2/3：分步教学 + 计时提醒 + unknown 失败路径；任务栈交互为标注示意，真拍待补",
        "vo": "选好菜就开火：每一步有语音、屏幕步骤卡和计时提醒；看不清就报 unknown。做到一半被叫走，说先等等，任务挂起；回来说回来继续，接着原步骤和计时走。",
        "material": "real board completion clip 62.4-68.4s + labeled task-stack schematic",
        "takeaway": "分步教学 + 计时提醒 + unknown；被叫走可挂起，回来从原步骤和计时继续",
        "bridge": "除了做菜，它还怎么懂你家？→",
        "cro_fix": "把教学 / 提醒 / 失败路径 / 任务栈收进烹饪技能，不再单列任务栈大场；示意明确标注",
    },
    {
        "id": "cook_home", "title": "烹饪 · 家庭设置 / 营养 / 记忆", "duration": 16.0, "progress": 0.69,
        "kind": "plate", "render": build_cook_home, "bg": "board_done_hero",
        "right": "SCENE 08/12 · 烹饪技能 · 家庭 / 营养 / 记忆",
        "footer": "烹饪技能 · 3/3：家庭设置 + 营养粗估 + 四类持久记忆；只记确认餐次，粗估非医疗建议，可改可删",
        "vo": "它还会记住你家：家庭档案、忌口和份量；确认吃掉哪一顿，才记一顿，粗估营养并推荐下一顿缺什么；说错了能改、能删，不编造。",
        "material": "real board nutrition UI render (sample data) + capability cards",
        "takeaway": "家庭设置（家庭档案/忌口/份量）+ 营养粗估 + 四类持久记忆；只记确认餐次、可改可删、非医疗建议",
        "bridge": "做饭时手忙，或者想随口问点事实？→ 语音技能",
        "cro_fix": "用一场把家庭设置 / 营养粗估 / 记忆讲全，标注示例数据与粗估非医疗边界",
    },
    {
        "id": "voice", "title": "语音 · 事实自由问答，带上下文", "duration": 17.5, "progress": 0.81,
        "kind": "plate", "render": build_voice_context, "bg": "board_hardware_hero",
        "right": "SCENE 09/12 · 语音技能 · 上下文问答", "mimic": True,
        "footer": "语音技能：事实/自由问答不限菜谱，上下文自动带入；顺序多轮/QA USB 已验证，内置麦打断未通过如实标注",
        "vo": "语音不只是问菜谱：鸡蛋煎多久、今天吃了什么、刚才巡检怎么样，都能顺着当前上下文答。顺序多轮和 USB 近端随时打断已验证；内置麦声学打断还没通过，如实说明。",
        "material": "real board hardware still + labeled dialogue mimic",
        "takeaway": "语音是事实/自由问答：不限菜谱，自动带入当前菜/步骤、食材池、计时、巡检状态、饮食记忆；边界如实标注",
        "bridge": "三个本事都会动作，怎么证明不是黑箱？→",
        "cro_fix": "语音从「做饭边问」扩展为事实/自由问答 + 上下文，展示跨烹饪/巡检/饮食记忆的三类问题",
    },
    {
        "id": "evidence", "title": "动作验证 + 证据链", "duration": 12.0, "progress": 0.89,
        "kind": "plate", "render": build_evidence_v2, "bg": "console_step_unknown",
        "right": "SCENE 10/12 · 动作验证 / 证据链",
        "footer": "信任凭证：每步动作有验证、带图事件、SHA-256 链可回看 / 复核 / 导出；低光 unknown + 省电休眠",
        "vo": "每一步动作都有验证和带图事件，写进 SHA-256 哈希链，可回看、可复核、可导出；低光看不清就报 unknown，夜间自动休眠省电。",
        "material": "real live admin records & audit-chain page 2026-12-28 + hash-chain motion graphic",
        "takeaway": "动作→验证→带图事件→SHA-256 链，可回看/复核/导出；真实管理台把哈希通过与 5 条照片不一致都标出来；低光 unknown + 省电休眠",
        "bridge": "这套 三个本事 Agent 靠什么跑起来？→ 架构",
        "cro_fix": "用一场承接 F1 动作←判定与 W5 可信：动作验证 + 哈希链 + 低光 unknown/省电",
    },
    {
        "id": "arch", "title": "本地 MiniCPM 三层混合架构", "duration": 14.0, "progress": 0.94,
        "kind": "plate", "render": build_arch, "bg": "architecture_one_pager",
        "right": "SCENE 11/12 · ARCH · LOCAL MINICPM",
        "footer": "自动生成架构一页图 · 来源 docs/MODEL-CONTRIBUTION.md · docs/LOCAL-MODEL.md",
        "vo": "不是 API 套壳：板端听和看，MiniCPM 做判定和问答；菜谱、计时、任务栈和失败兜底交给确定性工程，三个本事才稳定闭环。",
        "material": "generated architecture one-pager (docs-derived)",
        "takeaway": "板端听看 + MiniCPM 判定问答 + 确定性闭环：三个本事共用一个 Agent 稳定运行",
        "bridge": "最后，记住灶灵是什么 →",
        "cro_fix": "架构场对齐 三个本事 Agent 主线与模型/确定性分工（W3）",
    },
    {
        "id": "outro", "title": "片尾 · 灶灵 ZaoLing", "duration": 9.0, "progress": 1.0,
        "kind": "plate", "render": build_outro_agent, "bg": "kitchen",
        "right": "SCENE 12/12 · OUTRO · 开源可复现",
        "footer": "灶灵 ZaoLing · 一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答 · 一个动作：GitHub 搜 JaceHo/ZaoLing",
        "vo": "灶灵，一个 Agent，帮你守好厨房；开源仓库 GitHub 搜索 JaceHo 斜杠 ZaoLing。",
        "material": "brand outro over real kitchen still",
        "takeaway": "记住「一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答」；行动是去 GitHub 看开源仓库",
        "bridge": "",
        "cro_fix": "片尾只保留一个身份记忆点和唯一 CTA（开源仓库 / MIT / 可复跑）",
    },
]


def asset_path(name: str) -> Path:
    if name == "kitchen":
        return ASSETS / "kitchen_hero_20261227.png"
    if name == "console_remote_board":
        return ASSETS / "console_remote_board_20261227.png"
    if name == "console_pool":
        return ASSETS / "console_pool_20261227.png"
    if name == "console_remote_overview":
        return ASSETS / "console_remote_overview_20261227.png"
    if name == "console_step_unknown":
        return ASSETS / "console_step_unknown_20261227.png"
    if name == "board_hardware_hero":
        return ASSETS / "board_hardware_hero_20261227.png"
    if name == "board_done_hero":
        return ASSETS / "board_done_hero_20261227.png"
    if name == "architecture_one_pager":
        return ASSETS / "architecture_one_pager.png"
    raise KeyError(name)


def render_plate_for(scene: dict, out_png: Path) -> None:
    canvas = base_canvas(asset_path(scene["bg"]))
    fn = scene.get("render")
    if fn is not None:
        fn(canvas)
    else:
        # intro pair
        mode = scene["id"]
        canvas = base_canvas(asset_path("kitchen" if mode == "intro_kitchen" else "board_hardware_hero"))
        render_intro_plate(canvas, "kitchen" if mode == "intro_kitchen" else "board")
    canvas.convert("RGB").save(out_png, optimize=True)


def encode_plate(plate: Path, dur: float, out: Path, *, fade_in: bool = False, fade_out: bool = False,
                 zoom: float = 0.00011, frames: int | None = None) -> None:
    frames = int(frames) if frames is not None else int(round(dur * FPS))
    vf = (
        f"scale=3840:2160:flags=lanczos,"
        f"zoompan=z='min(zoom+{zoom:.5f},1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={frames}:s={W}x{H}:fps={FPS}"
    )
    if fade_in:
        vf += ",fade=t=in:st=0:d=0.4"
    if fade_out:
        vf += f",fade=t=out:st={max(0.0, dur - 0.5):.2f}:d=0.5"
    vf += ",format=yuv420p"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(plate), "-vf", vf,
        "-frames:v", str(frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium",
        "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(out),
    ], check=True)


def encode_video_plate(plate: Path, clip: Path, box: tuple[int, int, int, int], dur: float, out: Path,
                       *, frames: int | None = None, start: float = 0.0) -> None:
    x0, y0, x1, y1 = box
    vw, vh = x1 - x0, y1 - y0
    frames = int(frames) if frames is not None else int(round(dur * FPS))
    vf = (
        f"[1:v]fps={FPS},scale={vw}:{vh}:force_original_aspect_ratio=decrease,"
        f"pad={vw}:{vh}:(ow-iw)/2:(oh-ih)/2:color=0x0a1416,setsar=1[fg];"
        f"[0:v][fg]overlay={x0}:{y0}:shortest=1,format=yuv420p[v]"
    )
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-loop", "1", "-framerate", str(FPS), "-i", str(plate)]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-stream_loop", "-1", "-i", str(clip),
            "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.3f}",
            "-frames:v", str(frames), "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "-an", str(out)]
    subprocess.run(cmd, check=True)


def encode_existing_clip(clip: Path, dur: float, out: Path) -> None:
    frames = int(round(dur * FPS))
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-t", f"{dur:.3f}",
        "-vf", f"fps={FPS},scale={W}:{H},format=yuv420p",
        "-frames:v", str(frames), "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an", str(out),
    ], check=True)


def make_tts(text: str, dur: float, out_wav: Path) -> tuple[int, float]:
    if not shutil.which("say"):
        raise RuntimeError("macOS say not found; run with --no-voice to skip narration")
    with tempfile.TemporaryDirectory(prefix="zaoling_tts_") as td:
        last = None
        for rate in (190, 200, 210, 220):
            aiff = Path(td) / f"vo_{rate}.aiff"
            raw = Path(td) / f"raw_{rate}.wav"
            subprocess.run(["say", "-v", "Tingting", "-r", str(rate), "-o", str(aiff), text], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(aiff), "-ar", "48000", "-ac", "1", str(raw)], check=True)
            d = probe_duration(raw)
            last = (rate, d)
            if d <= dur - 0.25:
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                    "-af", f"apad=whole_dur={dur:.3f},atrim=0:{dur:.3f}",
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
                ], check=True)
                return rate, d
        raise RuntimeError(f"VO too long for scene ({dur:.2f}s): {last} :: {text}")


def make_music_bed(dur: float, out_wav: Path) -> Path | None:
    """Generate a very quiet ambient pad (deterministic; no third-party asset).

    Peak around -31 dBFS so it glues scene transitions under narration without
    competing with speech. Uses numpy when available; otherwise skipped.
    """
    try:
        import wave
        import numpy as np
    except Exception:
        return None
    sr = 48000
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    chords = [
        (0.0, 47.5, [73.42, 110.0, 146.83, 185.0]),      # D major: hook..vision
        (47.5, 93.0, [61.74, 92.5, 123.47, 146.83]),     # B minor: danger/confirm/voice
        (93.0, 136.5, [49.0, 73.42, 98.0, 123.47]),      # G major: cooking..evidence
        (136.5, dur, [73.42, 110.0, 146.83, 185.0]),     # D major: architecture/outro
    ]
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    xf = 3.0
    for a, b, notes in chords:
        env = np.clip((t - (a - xf)) / xf, 0.0, 1.0) * np.clip(((b + xf) - t) / xf, 0.0, 1.0)
        seg_l = np.zeros(n, dtype=np.float64)
        seg_r = np.zeros(n, dtype=np.float64)
        for j, f in enumerate(notes):
            lfo = 0.80 + 0.20 * np.sin(2 * np.pi * (0.055 + 0.006 * j) * t + j * 1.3)
            ph = 2 * np.pi * f * t + j * 0.8
            tone = (np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)) * lfo
            pan = 0.12 * np.sin(2 * np.pi * (0.031 + 0.004 * j) * t + j)
            seg_l += tone * (1.0 + pan)
            seg_r += tone * (1.0 - pan)
        left += seg_l * env
        right += seg_r * env
    # gentle airy noise (very low), deterministic seed
    rng = np.random.default_rng(20261228)
    noise = rng.standard_normal(n)
    # cheap one-pole low-pass to make it soft
    alpha = 0.0025
    air = np.zeros(n, dtype=np.float64)
    acc = 0.0
    for i in range(0, n, 1):
        acc += alpha * (noise[i] - acc)
        air[i] = acc
    left += air * 0.22
    right += np.roll(air, 11) * 0.22
    # fades
    fade = np.ones(n, dtype=np.float64)
    fi = int(1.5 * sr)
    fo = int(3.0 * sr)
    fade[:fi] = np.linspace(0.0, 1.0, fi)
    fade[-fo:] = np.linspace(1.0, 0.0, fo)
    left *= fade
    right *= fade
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    gain = 0.032 / peak  # about -30 dBFS peak
    stereo = np.stack([left * gain, right * gain], axis=1)
    pcm = np.int16(np.clip(stereo, -1.0, 1.0) * 32767)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return out_wav


def concat_media(paths: list[Path], out: Path, *, audio: bool = False) -> None:
    lst = out.with_suffix(".concat.txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in paths), encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio:
        cmd += ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-c", "copy"]
    cmd += [str(out)]
    subprocess.run(cmd, check=True)
    lst.unlink(missing_ok=True)


def srt_timestamp(sec: float) -> str:
    ms = max(0, int(round(float(sec) * 1000)))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(scenes: list[dict], vo_report: list[tuple], out: Path) -> None:
    lines: list[str] = []
    for i, sc in enumerate(scenes):
        vd = vo_report[i][2]
        start = float(sc["start"])
        end = min(float(sc["end"]), start + float(vd if vd else sc["duration"]))
        lines += [str(i + 1), f"{srt_timestamp(start)} --> {srt_timestamp(end)}", sc["vo"], ""]
    out.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def make_contact_sheet(video: Path, tmp: Path, total_dur: float) -> None:
    cols, rows = 4, 3
    tw, th, label_h, gap = 460, 259, 44, 16
    cw, ch = tw + gap, th + label_h + gap
    top = 110
    sheet_w = cols * cw + gap
    sheet_h = top + rows * ch + gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), BG)
    d = ImageDraw.Draw(sheet)
    logo = BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((48, 48), Image.LANCZOS)
        sheet.paste(lg, (gap + 4, 26), lg)
    d.text((gap + 68, 24), f"灶灵 ZaoLing · {total_dur:.1f}s 完整成片候选（三个本事厨房 Agent 版 · 含标注交互示意）", font=font(27, True), fill=FG)
    d.text((gap + 70, 64), "2026-12-28 · 一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答 · 巡检 / 烹饪 / 语音；远程控制与补图作辅助", font=font(18), fill=MUTED)
    mid_frames = []
    for i, sc in enumerate(SCENES):
        t = sc["start"] + sc["duration"] / 2
        fp = tmp / f"mid_{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video),
                        "-frames:v", "1", "-q:v", "2", str(fp)], check=True)
        mid_frames.append(fp)
    for i, (sc, fp) in enumerate(zip(SCENES, mid_frames)):
        r, c = divmod(i, cols)
        x = gap + c * cw
        y = top + r * ch
        img = Image.open(fp).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(img, (x, y))
        d.rounded_rectangle((x, y + th, x + tw, y + th + label_h - 8), radius=0, fill=CARD2)
        tag = sc.get("tag") or ("示意补位" if sc.get("mimic") else "架构图" if sc["id"] == "arch" else "真实素材")
        col = AMBER if sc.get("mimic") else ACCENT
        d.text((x + 12, y + th + 9), f"{i+1:02d} {sc['title']}", font=font(18, True), fill=FG)
        d.text((x + tw - 96, y + th + 10), f"{sc['duration']:.1f}s", font=font(16), fill=col)
    sheet.save(CONTACT_PNG, optimize=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--plates-only", action="store_true")
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()

    # timeline
    t = 0.0
    for sc in SCENES:
        sc["start"] = t
        t += sc["duration"]
        sc["end"] = t
    total = t
    if total > 180.0:
        raise SystemExit(f"film exceeds 180s: {total}")
    print(f"timeline total = {total:.1f}s, scenes = {len(SCENES)}")

    required = [
        ASSETS / "kitchen_hero_20261227.png", ASSETS / "console_remote_board_20261227.png",
        ASSETS / "console_remote_overview_20261227.png", ASSETS / "board_hardware_hero_20261227.png",
        ASSETS / "board_done_hero_20261227.png", ASSETS / "console_step_unknown_20261227.png",
        ASSETS / "architecture_one_pager.png", ASSETS / "phone_capture_20261227.png",
        ASSETS / "phone_capture_inbox_20261227.png", ASSETS / "phone_remote_ready_20261227.png",
        ASSETS / "console_pool_20261227.png", ASSETS / "console_recommend_20261227.png",
        ASSETS / "live_admin_home_20261228.png", ASSETS / "live_admin_home_wide_20261228.png",
        ASSETS / "live_admin_remote_20261228.png", ASSETS / "live_admin_records_20261228.png",
        ASSETS / "live_admin_pantry_20261228.png", ASSETS / "live_board_screen_20261228.jpg",
        ASSETS / "live_capture_mobile_20261228.png", ASSETS / "live_capture_wide_20261228.png",
        ASSETS / "live_capture_list_wide_20261228.png", ASSETS / "live_control_wide_20261228.png",
        ASSETS / "live_control_mobile_on_20261228.png", ASSETS / "live_ingredients_mosaic_20261228.png",
        ASSETS / "live_ingredient_cabbage_20261228.png", ASSETS / "live_ingredient_eggs_20261228.png",
        ASSETS / "live_ingredient_meat_20261228.png", ASSETS / "live_ingredient_freezer_20261228.png",
        ROOT / "data" / "board_nutrition_ui.png", CLIPS / "d7_kitchen_20261227.mp4",
        CLIPS / "d7_board_20261227.mp4", CLIPS / "d7_board_done_20261227.mp4",
        CLIPS / "weixin_phone_remote_20261227.mp4",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise SystemExit("missing required derived assets:\n  " + "\n  ".join(missing))

    tmp = Path(tempfile.mkdtemp(prefix="zaoling_showcase_build_"))
    print("build temp:", tmp)
    try:
        # plates
        plates: dict[str, dict[str, Path]] = {}
        for sc in SCENES:
            sid = sc["id"]
            if sc["kind"] == "cook_sequence":
                dd = {}
                for kind in ("pool", "recommend", "step"):
                    p = tmp / f"cook_{kind}.png"
                    canvas = base_canvas(asset_path("console_remote_board"))
                    render_cook_still_plate(canvas, kind)
                    canvas.convert("RGB").save(p, optimize=True)
                    dd[kind] = p
                p = tmp / "cook_done.png"
                canvas = base_canvas(asset_path("board_done_hero"))
                render_cook_done_plate(canvas)
                canvas.convert("RGB").save(p, optimize=True)
                dd["done"] = p
                plates[sid] = dd
                continue
            if sc["kind"] == "intro":
                pa, pb = tmp / "intro_kitchen.png", tmp / "intro_board.png"
                for p, mode in ((pa, "intro_kitchen"), (pb, "intro_board")):
                    canvas = base_canvas(asset_path("kitchen" if mode == "intro_kitchen" else "board_hardware_hero"))
                    render_overview_plate(canvas, "kitchen" if mode == "intro_kitchen" else "board")
                    p.write_bytes(b"")  # placeholder to keep type checkers calm
                    canvas.convert("RGB").save(p, optimize=True)
                plates[sid] = {"kitchen": pa, "board": pb}
            else:
                p = tmp / f"{sid}.png"
                render_plate_for(sc, p)
                plates[sid] = {"main": p}
        if args.plates_only:
            outdir = ROOT / "scratch" / "showcase_plates_preview"
            outdir.mkdir(parents=True, exist_ok=True)
            for sid, dd in plates.items():
                for k, p in dd.items():
                    shutil.copy2(p, outdir / f"{sid}_{k}.png")
            print("plates saved to", outdir)
            return 0

        # encode scene clips + tts
        clip_paths: list[Path] = []
        wav_paths: list[Path] = []
        vo_report = []
        for i, sc in enumerate(SCENES):
            sid = sc["id"]
            out_clip = tmp / f"scene_{i:02d}_{sid}.mp4"
            fade_in = i == 0
            fade_out = i == len(SCENES) - 1
            if sc["kind"] == "plate":
                if sid == "arch":
                    # architecture slide full-bleed, only slight zoom
                    encode_plate(plates[sid]["main"], sc["duration"], out_clip, fade_in=fade_in, fade_out=fade_out, zoom=0.00005)
                else:
                    encode_plate(plates[sid]["main"], sc["duration"], out_clip, fade_in=fade_in, fade_out=fade_out)
            elif sc["kind"] == "intro":
                a = tmp / "intro_a.mp4"
                b = tmp / "intro_b.mp4"
                encode_video_plate(plates[sid]["kitchen"], CLIPS / "d7_kitchen_20261227.mp4", (104, 160, 648, 962), 5.5, a)
                encode_video_plate(plates[sid]["board"], CLIPS / "d7_board_20261227.mp4", (104, 160, 648, 962), 6.5, b)
                concat_media([a, b], out_clip)
            elif sc["kind"] == "video_plate":
                encode_video_plate(plates[sid]["main"], CLIPS / sc["clip"], sc["video_box"], sc["duration"], out_clip)
            elif sc["kind"] == "cook_sequence":
                parts = []
                for kind, dur in (("pool", 6.5), ("recommend", 6.5), ("step", 6.0)):
                    part = tmp / f"cook_{kind}.mp4"
                    encode_plate(plates[sid][kind], dur, part)
                    parts.append(part)
                done_part = tmp / "cook_done.mp4"
                encode_video_plate(plates[sid]["done"], CLIPS / "d7_board_done_20261227.mp4", (94, 204, 594, 952), 6.0, done_part)
                parts.append(done_part)
                concat_media(parts, out_clip)
            else:
                raise ValueError(sc["kind"])
            clip_paths.append(out_clip)
            d = probe_duration(out_clip)
            if abs(d - sc["duration"]) > 0.08:
                print(f"WARNING scene {sid} duration {d:.3f} != target {sc['duration']:.2f}")
            if args.no_voice:
                wav = tmp / f"silence_{i:02d}.wav"
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"anullsrc=r=48000:cl=stereo:d={sc['duration']:.3f}", "-c:a", "pcm_s16le", str(wav),
                ], check=True)
                vo_report.append((sid, None, None))
            else:
                wav = tmp / f"vo_{i:02d}_{sid}.wav"
                rate, vd = make_tts(sc["vo"], sc["duration"], wav)
                vo_report.append((sid, rate, vd))
                print(f"VO {sid:10s} rate={rate} dur={vd:.2f}s / scene={sc['duration']:.2f}s")
            wav_paths.append(wav)

        # concatenate video + audio
        if args.no_voice:
            silent_full = tmp / "full_silent.mp4"
            concat_media(clip_paths, silent_full, audio=False)
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent_full), "-c", "copy",
                   "-movflags", "+faststart", str(OUT_MP4)]
            subprocess.run(cmd, check=True)
        else:
            video_full = tmp / "full_video.mp4"
            audio_full = tmp / "full_voice.wav"
            concat_media(clip_paths, video_full, audio=False)
            concat_media(wav_paths, audio_full, audio=True)
            bed_wav = make_music_bed(total, tmp / "music_bed.wav")
            if bed_wav is not None:
                fc = (
                    "[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[vo];"
                    "[2:a]volume=1.0[bed];"
                    "[vo][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[aout]"
                )
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(video_full), "-i", str(audio_full),
                    "-i", str(bed_wav), "-filter_complex", fc,
                    "-map", "0:v:0", "-map", "[aout]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", "-movflags", "+faststart", str(OUT_MP4),
                ], check=True)
            else:
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(video_full), "-i", str(audio_full),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", str(OUT_MP4),
                ], check=True)
        final_dur = probe_duration(OUT_MP4)
        print(f"final: {OUT_MP4}  duration={final_dur:.3f}s  size={OUT_MP4.stat().st_size}")

        make_contact_sheet(OUT_MP4, tmp, final_dur)
        write_srt(SCENES, vo_report, SRT_PATH)

        # metadata
        meta = {
            "schema": "zaoling.showcase_film.v1",
            "date": "2026-12-28",
            "repo": "JaceHo/ZaoLing",
            "output": str(OUT_MP4.relative_to(ROOT)),
            "duration_s": round(final_dur, 3),
            "timeline_target_s": round(total, 2),
            "resolution": "1920x1080",
            "fps": FPS,
            "voice": "macOS say Tingting (rate auto-fit 190-220) + loudnorm -16 LUFS" if not args.no_voice else "none",
            "music_bed": "generated quiet ambient pad (~-30 dBFS peak) under narration; deterministic" if not args.no_voice else "none",
            "contact_sheet": str(CONTACT_PNG.relative_to(ROOT)),
            "subtitles": str(SRT_PATH.relative_to(ROOT)),
            "sha256": sha256_file(OUT_MP4),
            "size_bytes": OUT_MP4.stat().st_size,
            "cro_review": "docs/CRO-SHOWCASE-VIDEO-2026-12-28.md",
            "scenes": [
                {
                    "index": i + 1, "id": sc["id"], "title": sc["title"],
                    "start_s": round(sc["start"], 2), "end_s": round(sc["end"], 2),
                    "duration_s": sc["duration"], "kind": sc["kind"],
                    "mimic": bool(sc.get("mimic", False)),
                    "material": sc["material"],
                    "vo": sc["vo"],
                    "takeaway": sc.get("takeaway", ""),
                    "bridge": sc.get("bridge", ""),
                    "cro_fix": sc.get("cro_fix", ""),
                    "vo_rate": vo_report[i][1], "vo_duration_s": round(vo_report[i][2], 2) if vo_report[i][2] else None,
                }
                for i, sc in enumerate(SCENES)
            ],
            "mimic_segments": [
                {"id": sc["id"], "start_s": round(sc["start"], 2), "end_s": round(sc["end"], 2), "label": "MOTION MIMIC · 示意补位"}
                for sc in SCENES if sc.get("mimic")
            ],
            "limitations": [
                "Film is a complete showcase cut with clearly labeled motion-mimic beats; it is NOT the final real-board F5 film and keeps `hybrid_draft` in its filename so review_packet.py stays pending=1.",
                "Labeled mimic beats: patrol_loop (on-device confirm), cook_teach (task stack dialog), voice (context Q&A dialog). Real board/console/phone stills and clips are used elsewhere; no fake board recordings.",
                "Still missing real-board dynamic footage for 02.mp4 (same-frame three targets), 04a_danger_board.mp4 (danger screen/voice), 04b_phone_push.mp4 (real phone push), 05.mp4 (on-device confirmation), 06_usb_barge.mp4, 07c_suspend_resume.mp4, 08_a.mp4, and manual multi-photo patrol merge.",
                "Built-in mic acoustic barge-in failed the 2026-12-27 retest; only near-end QA USB barge-in and sequential multi-turn are claimed.",
                "Phone remote confirmation remains planned; /control page is remote viewing/control only. Manual patrol does not use fixed-camera temporal state; each photo is a separate point merged into one report.",
                "Nutrition UI screenshot in cook_home uses board-rendered sample data (not a real user's diet); estimates are rough ±30%, non-medical, and only confirmed meals are logged.",
                "Live console/phone/screen captures added on 2026-12-28: admin 今日看板 / 远程控制 Tab / 记录与报告, phone /capture + inbox list, /control live preview, board screen 640x480, and real fridge/freezer photos from the live photo inbox.",
                "Live admin records page (2026-12-28) shows 1558 audit rows with hash chain OK and 5 photo-hash mismatches actively flagged for manual review; it is shown honestly as live state, not staged.",
                "Patrol auto/loop now use 2026-12-28 live admin/board screens; legacy 2026-12-27 console images remain only in other backdrops or cooking recipe screenshots.",
            ],
        }
        META_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("metadata:", META_JSON)
        print("contact sheet:", CONTACT_PNG)
        return 0
    finally:
        if args.keep_temp:
            print("kept temp:", tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
