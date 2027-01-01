#!/usr/bin/env python3
"""Ingest the verified 2026-12-27 Desktop media batch into competition evidence.

Raw phone/board videos and screenshots stay on the user's Desktop and are NOT
committed. This script deterministically produces:

  video/shots/01.mp4   real kitchen -> real board hardware (12s, 1920x1080, 24fps)
  video/shots/07.mp4   real console stills -> real board "dish done" screen (25s)
  video/shots/09.mp4   real kitchen B-roll + brand outro (5s)
  assets/demo/console_*_20261227.png  cropped real console screenshots
  assets/demo/phone_*_20261227.png    real phone page screenshots (no personal data)
  data/desktop_media_ingest_20261227.json  provenance + derived hashes manifest

Each shot is composed as an editorial "real footage + proof rail" card so the
original 9:16 phone footage is never cropped to a narrow strip by the 16:9
animatic assembly.  Text overlays are baked with Pillow (no ffmpeg drawtext);
audio is intentionally omitted here — `make_demo_animatic.py` lays narration
over the shot, while `build_real_footage_preview.py` uses original audio.

Run:
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/ingest_desktop_media.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except Exception as exc:  # pragma: no cover
    print("需要 Pillow：请用 /opt/homebrew/opt/python@3.12/bin/python3.12 运行", file=sys.stderr)
    raise SystemExit(2) from exc

ROOT = Path(__file__).resolve().parents[1]
SHOTS_DIR = ROOT / "video" / "shots"
ASSETS_DIR = ROOT / "assets" / "demo"
MANIFEST_PATH = ROOT / "data" / "desktop_media_ingest_20261227.json"
DEFAULT_SRC = Path.home() / "Desktop"

W, H = 1920, 1080
BG = (10, 18, 20)
CARD = (15, 29, 31)
CARD2 = (21, 40, 42)
FG = (238, 247, 245)
MUTED = (164, 186, 182)
ACCENT = (46, 196, 166)
AMBER = (242, 178, 107)
LINE = (46, 78, 78)
RED = (229, 72, 77)

FONT_CANDIDATES = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

# Raw files from ~/Desktop, verified by ffprobe / PIL and visually reviewed.
RAW_VIDEOS = {
    "d7cb": "d7cb75f7e9e41189a7bef31eb1dcc794.mp4",
    "e58a": "e58a4900419aac3975e17e87f7aec328.mp4",
    "weixin": "Weixin Videos2026-12-27_221944_558.mp4",
}
RAW_PHONES = {
    "phone_capture_inbox": "Weixin Image_20261227222037_28_30.jpg",
    "phone_remote_ready": "Weixin Image_20261227222038_29_30.jpg",
    "phone_capture": "Weixin Image_20261227222039_30_30.jpg",
    "phone_remote": "Weixin Image_20261227222040_31_30.jpg",
}
RAW_SCREENSHOTS = {
    "s_pool": "Screenshot 2026-12-27 at 21.44.13.png",
    "s_recommend": "Screenshot 2026-12-27 at 21.59.24.png",
    "s_step": "Screenshot 2026-12-27 at 22.07.41.png",
    "s_chat_a": "Screenshot 2026-12-27 at 22.26.18.png",
    "s_chat_b": "Screenshot 2026-12-27 at 22.27.41.png",
}
# Crops keep only the board mirror + remote-control panel; the browser chrome,
# LAN address, bookmarks, dock and notifications are excluded by construction.
SCREENSHOT_CROPS = {
    "s_pool": ((755, 300, 1470, 1010), "console_pool_20261227.png"),
    "s_recommend": ((755, 402, 1470, 1052), "console_recommend_20261227.png"),
    "s_step": ((755, 402, 1470, 1035), "console_step_unknown_20261227.png"),
}

RAW_SUMMARY = {
    "d7cb": {
        "kind": "video",
        "duration_s": 80.733,
        "resolution": "720x1280",
        "fps": "30/1",
        "content": "竖屏一镜走拍：入户门→厨房全景→灶台上方松果 CAM 真板特写→板端「琥珀核桃仁」完成态屏幕。",
        "audio": "含人物原声/旁白：回家、呼唤小宁问今天吃什么、继续做菜至完成。",
        "disposition": "采用：shots 01（13.8-18.8s / 31.5-38.5s）、07（62.4-68.9s）；另用于真实素材预剪。",
    },
    "e58a": {
        "kind": "video",
        "duration_s": 68.966,
        "resolution": "720x1280",
        "fps": "30/1",
        "content": "竖屏真板近景：多数画面失焦，内容为「改食材」语音交互与灶台/调料架 B-roll。",
        "audio": "原声可辨：改食材（白菜可换娃娃菜/油麦菜，做法步骤基本不变）、按镜头下食材或口述补食材。",
        "disposition": "不剪入成片：画面失焦、屏幕文字不可读；音频仅记录为交互证据线索，不作为清晰演示素材。",
    },
    "weixin": {
        "kind": "video",
        "content": "竖屏长录屏/拍屏：手机补拍选图→手机远程控制页（真板镜像与快捷菜单）→食材池/推荐→真实灶台备菜（鸡肉、鸡蛋）。",
        "audio": "原声讲解：手机补图、口述/相机来源、食材池 16 样、推荐 3 道、开始教学「醋溜白菜」约 12 分钟、预计省 15-25 元、切配步骤。",
        "disposition": "采用：shot 09（0-5s 厨房 B-roll）；真实素材预剪（10-19s、204.8-216.5s、230.5-247.5s 原声）；其余为素材留档。",
    },
}

# Product facts visible in the screenshots (do not infer hidden state).
PRODUCT_STILLS = {
    "console_pool_20261227.png": "真板远程控制镜像：核对食材页，食材池 15 样，相机看到 3 样；三源入口：确认看推荐 / 手机补图 / 随口说。",
    "console_recommend_20261227.png": "真板远程控制镜像：灶台私厨推荐玉米炒虾仁 3/4，食材 16 样，缺 1 样虾仁，约 12 分钟，预估比外卖省 15–25 元。",
    "console_step_unknown_20261227.png": "真板远程控制镜像：跟着做玉米排骨汤第 7/8 步、计时 19:51、顶部「风险 unknown」，红条「暂时没看清画面，请留意现场，稍后会再确认」。",
    "phone_capture_20261227.png": "手机 /capture 真实页：已记进食材本 7 张，三步引导（拍一张→传给灶灵→回屏收下）。",
    "phone_capture_inbox_20261227.png": "手机 /capture「已收照片记录」真实页：带图事件列表（补充食材/巡检补拍，已并入）。",
    "phone_remote_20261227.png": "手机 /control 真实页：远程控制画面镜像、自动刷新 1.5 秒、模式切换与快捷菜单。",
    "phone_remote_ready_20261227.png": "手机 /control 真实页（首屏）：烹饪模式、食材 12 样、在线延时与远程刷新入口。",
}

SHOT_SPECS = {
    "01.mp4": {"scene": "01", "duration": 12.0, "kind": "real_board_footage", "note": "真实厨房+真板硬件；分镜旁白覆盖"},
    "07.mp4": {"scene": "07", "duration": 25.0, "kind": "real_console_and_board_footage", "note": "真实管理台镜像截图 3 拍 + 真板完成态实拍"},
    "09.mp4": {"scene": "09", "duration": 5.0, "kind": "real_kitchen_broll_outro", "note": "真实厨房 B-roll + 品牌收束"},
}


def font(size: int):
    for fp in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(fp, size=size, index=0)
        except Exception:
            continue
    return ImageFont.load_default()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ffprobe_info(path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(r.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    return {
        "duration_s": round(float(fmt.get("duration", 0)), 3),
        "size_bytes": int(fmt.get("size", 0)),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": v.get("r_frame_rate"),
        "video_codec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "has_audio": bool(a),
        "audio_codec": a.get("codec_name"),
    }


def ffmpeg_extract_frame(video: Path, t: float, out_jpg: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video),
         "-frames:v", "1", "-q:v", "2", str(out_jpg)],
        check=True,
    )
    return out_jpg


def _wrap_tokens(text: str) -> list[str]:
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == " ":
            out.append(" ")
            i += 1
        elif ch.isascii() and (ch.isalnum() or ch in "_./:+-–%×"):
            j = i
            while j < n and text[j].isascii() and (text[j].isalnum() or text[j] in "_./:+-–%×"):
                j += 1
            out.append(text[i:j])
            i = j
        else:
            tok = ch
            i += 1
            while i < n and text[i] in "，。、；：）】」》%！？,.;:)]":
                tok += text[i]
                i += 1
            out.append(tok)
    return out


def wrap(draw: ImageDraw.ImageDraw, text: str, f, max_w: int) -> list[str]:
    lines: list[str] = []
    for raw in str(text).split("\n"):
        cur = ""
        for tok in _wrap_tokens(raw):
            if tok == " " and not cur:
                continue
            if draw.textlength(cur + tok, font=f) <= max_w or not cur:
                cur += tok
            else:
                lines.append(cur.rstrip())
                cur = tok.lstrip()
        lines.append(cur.rstrip())
    return lines


def _cover(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * scale + 0.5)), max(1, int(im.height * scale + 0.5))
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def _rounded_paste(canvas: Image.Image, img: Image.Image, box, radius=18, pad=0):
    x, y, bw, bh = box
    img = img.copy()
    img.thumbnail((bw - 2 * pad, bh - 2 * pad), Image.LANCZOS)
    iw, ih = img.size
    ox = x + (bw - iw) // 2
    oy = y + (bh - ih) // 2
    mask = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=radius, fill=255)
    canvas.paste(img, (ox, oy), mask)
    return (ox, oy, iw, ih)


def layout_boxes(layout: str, with_subtitle: bool) -> dict:
    """Return geometry for a real-footage card. Card ends above subtitle band."""
    bottom = 850 if with_subtitle else 968
    card_h = bottom - 128
    boxes = {"bottom": bottom}
    if layout == "title":
        boxes["card"] = None
        boxes["panel"] = None
        boxes["content"] = None
        return boxes
    if layout == "portrait":
        card = (64, 128, 620, card_h)
        panel = (704, 128, 1152, card_h)
        vh = card_h - 44
        vw = int(round(vh * 9 / 16 / 2) * 2)
        vw = min(vw, 520)
        vx = card[0] + (card[2] - vw) // 2
        vy = card[1] + 22
        boxes.update(card=card, panel=panel, content=(vx, vy, vw, vh))
    elif layout == "outro":
        card = (84, 128, 620, card_h)
        panel = (760, 128, 1096, card_h)
        vh = card_h - 44
        vw = int(round(vh * 9 / 16 / 2) * 2)
        vw = min(vw, 520)
        vx = card[0] + (card[2] - vw) // 2
        vy = card[1] + 22
        boxes.update(card=card, panel=panel, content=(vx, vy, vw, vh))
    elif layout == "landscape":
        card = (64, 128, 1010, card_h)
        panel = (1104, 128, 752, card_h)
        boxes.update(card=card, panel=panel, content=(88, 150, 962, card_h - 44))
    elif layout == "two_still":
        card = (64, 128, 1180, card_h)
        panel = (1280, 128, 576, card_h)
        boxes.update(card=card, panel=panel, content=(84, 148, 1140, card_h - 40))
    else:
        raise ValueError(f"unknown layout: {layout}")
    return boxes


def _draw_pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, f, fg=ACCENT, fill=(18, 52, 48), outline=None):
    tw = draw.textlength(text, font=f)
    draw.rounded_rectangle((x, y, x + tw + 32, y + int(f.size * 1.85)), radius=int(f.size * 0.8),
                           fill=fill, outline=outline or fg, width=2)
    draw.text((x + 16, y + int(f.size * 0.26)), text, font=f, fill=fg)
    return x + tw + 32


def render_bg(
    ambient: Path,
    out_png: Path,
    *,
    layout: str,
    pill: str,
    title: str,
    bullets: list[str],
    footer: str = "",
    subtitle: str | None = None,
    header_right: str = "真实素材 · 2026-12-27",
    source_note: str = "",
    panel_logo: bool = False,
) -> dict:
    """Render a 1920x1080 background + typography card; returns layout geometry."""
    with_subtitle = bool(subtitle)
    boxes = layout_boxes(layout, with_subtitle)
    base = Image.open(ambient).convert("RGB")
    base = _cover(base, W, H).filter(ImageFilter.GaussianBlur(26))
    base = Image.eval(base, lambda v: int(v * 0.40))
    canvas = base.convert("RGBA")

    # darkening gradients (left + bottom) so cards/text pop over any frame
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sp = shade.load()
    for y in range(H):
        for x in range(0, W, 8):
            t = y / H
            left = max(0.0, 1.0 - x / (W * 0.55)) * 0.35
            a = int(90 + 70 * t + 60 * left)
            for dx in range(8):
                if x + dx < W:
                    sp[x + dx, y] = (5, 11, 12, min(a, 210))
    canvas = Image.alpha_composite(canvas, shade)
    draw = ImageDraw.Draw(canvas)

    # header
    logo_path = ROOT / "assets" / "brand" / "zaoling-icon-1024.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA").resize((52, 52), Image.LANCZOS)
        canvas.alpha_composite(logo, (64, 26))
    draw = ImageDraw.Draw(canvas)
    draw.text((130, 28), "灶灵 ZaoLing", font=font(32), fill=FG)
    draw.text((132, 68), "一个 Agent，帮你守好厨房 · 真板素材实证", font=font(18), fill=MUTED)
    hr_font = font(20)
    hr_w = draw.textlength(header_right, font=hr_font)
    draw.rounded_rectangle((W - 64 - hr_w - 32, 36, W - 64, 78), radius=21,
                           fill=(14, 34, 36), outline=LINE, width=1)
    draw.text((W - 64 - hr_w - 16, 46), header_right, font=hr_font, fill=AMBER if "DRAFT" in header_right else ACCENT)
    draw.line((64, 110, W - 64, 110), fill=LINE, width=2)

    if layout == "title":
        # centered opening / closing card
        cx = W // 2
        if logo_path.exists():
            big_logo = Image.open(logo_path).convert("RGBA").resize((150, 150), Image.LANCZOS)
            canvas.alpha_composite(big_logo, (cx - 75, 218))
            draw = ImageDraw.Draw(canvas)
        tw_pill = draw.textlength(pill, font=font(22))
        _draw_pill(draw, cx - int(tw_pill / 2) - 16, 392, pill, font(22))
        title_f = font(72)
        lines = wrap(draw, title, title_f, 1500)
        ty = 466
        for line in lines[:2]:
            lw = draw.textlength(line, font=title_f)
            draw.text((cx - lw / 2, ty), line, font=title_f, fill=FG)
            ty += 88
        ny = ty + 14
        for note in bullets:
            for line in wrap(draw, note, font(29), 1420)[:2]:
                lw = draw.textlength(line, font=font(29))
                draw.text((cx - lw / 2, ny), line, font=font(29), fill=MUTED)
                ny += 42
            ny += 6
        if footer:
            fw = draw.textlength(footer, font(22))
            draw.text((cx - fw / 2, 1008), footer, font=font(22), fill=AMBER)
        canvas.convert("RGB").save(out_png)
        return boxes

    # left visual card (video/screenshot is pasted or overlaid later)
    cx0, cy0, cw, ch = boxes["card"]
    draw.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=26, fill=CARD, outline=LINE, width=2)
    if layout in ("portrait", "outro"):
        vx, vy, vw, vh = boxes["content"]
        draw.rounded_rectangle((vx - 8, vy - 8, vx + vw + 8, vy + vh + 8), radius=14,
                               fill=(8, 15, 17), outline=(38, 62, 62), width=2)
    elif layout == "landscape":
        ix, iy, iw, ih = boxes["content"]
        draw.rounded_rectangle((ix - 8, iy - 8, ix + iw + 8, iy + ih + 8), radius=18,
                               fill=(8, 15, 17), outline=(38, 62, 62), width=2)
    elif layout == "two_still":
        ix, iy, iw, ih = boxes["content"]
        draw.rounded_rectangle((ix - 8, iy - 8, ix + iw + 8, iy + ih + 8), radius=18,
                               fill=(8, 15, 17), outline=(38, 62, 62), width=2)
        mid = ix + iw // 2
        draw.line((mid, iy + 8, mid, iy + ih - 8), fill=(34, 58, 58), width=2)

    # right info panel
    px, py, pw, ph = boxes["panel"]
    draw.rounded_rectangle((px, py, px + pw, py + ph), radius=26, fill=(14, 28, 30, 232), outline=LINE, width=2)
    draw = ImageDraw.Draw(canvas)
    pill_f = font(21 if pw < 700 else 23)
    _draw_pill(draw, px + 30, py + 28, pill, pill_f)
    title_size = 48 if pw >= 700 else 40
    title_f = font(title_size)
    ty = py + 88
    for line in wrap(draw, title, title_f, pw - 60)[:2]:
        draw.text((px + 30, ty), line, font=title_f, fill=FG)
        ty += int(title_size * 1.28)
    # separator
    ty += 10
    draw.line((px + 30, ty, px + pw - 30, ty), fill=LINE, width=2)
    ty += 26
    bullet_size = 29 if pw >= 700 else 25
    bullet_f = font(bullet_size)
    max_bottom = py + ph - (74 if source_note else 28)
    for bullet in bullets:
        lines = wrap(draw, "• " + bullet, bullet_f, pw - 60)
        for line in lines[:2]:
            if ty + bullet_size > max_bottom:
                break
            draw.text((px + 30, ty), line, font=bullet_f, fill=MUTED)
            ty += int(bullet_size * 1.45)
        ty += 10
        if ty > max_bottom:
            break
    if source_note:
        draw.line((px + 30, py + ph - 62, px + pw - 30, py + ph - 62), fill=(34, 58, 58), width=1)
        for line in wrap(draw, source_note, font(19), pw - 60)[:2]:
            draw.text((px + 30, py + ph - 52), line, font=font(19), fill=(126, 152, 150))

    # progress dots / accent bar at bottom of the card
    draw.rounded_rectangle((cx0 + 24, cy0 + ch - 14, cx0 + 124, cy0 + ch - 8), radius=3, fill=ACCENT)

    # subtitle band (used by the original-audio preview cut)
    if subtitle:
        bx0, by0, bx1, by1 = 64, 876, W - 64, 1024
        draw.rounded_rectangle((bx0, by0, bx1, by1), radius=24, fill=(12, 24, 26, 242), outline=LINE, width=2)
        sub_f = font(38)
        lines = wrap(draw, subtitle, sub_f, bx1 - bx0 - 72)
        if len(lines) == 1:
            draw.text((bx0 + 36, by0 + 42), lines[0], font=sub_f, fill=FG)
        else:
            draw.text((bx0 + 36, by0 + 18), lines[0], font=sub_f, fill=FG)
            draw.text((bx0 + 36, by0 + 70), lines[1], font=sub_f, fill=FG)
        tag = "原声字幕 · 听写整理"
        tf = font(17)
        tw = draw.textlength(tag, font=tf)
        draw.text((bx1 - tw - 20, by1 - 28), tag, font=tf, fill=(120, 148, 146))
    elif footer:
        draw.text((64, 1004), footer, font=font(21), fill=AMBER if "DRAFT" in footer else MUTED)
        fr = "原片 2026-12-27 · 不公开入库"
        fw = draw.textlength(fr, font=font(19))
        draw.text((W - 64 - fw, 1006), fr, font=font(19), fill=(118, 144, 142))

    canvas.convert("RGB").save(out_png)
    return boxes


def compose_still_frame(bg_png: Path, images: list[Path], layout: str, boxes: dict, out_png: Path) -> Path:
    """Place one (landscape) or two (two_still) screenshots into the card."""
    canvas = Image.open(bg_png).convert("RGB")
    ix, iy, iw, ih = boxes["content"]
    if layout == "landscape":
        img = Image.open(images[0]).convert("RGB")
        _rounded_paste(canvas, img, (ix, iy, iw, ih), radius=18, pad=10)
    elif layout == "two_still":
        gap = 18
        half_w = (iw - gap) // 2
        b1 = (ix, iy, half_w, ih)
        b2 = (ix + half_w + gap, iy, half_w, ih)
        _rounded_paste(canvas, Image.open(images[0]).convert("RGB"), b1, radius=16, pad=8)
        _rounded_paste(canvas, Image.open(images[1]).convert("RGB"), b2, radius=16, pad=8)
    else:
        raise ValueError(f"compose_still_frame layout unsupported: {layout}")
    canvas.save(out_png)
    return out_png


def build_video_beat(
    src: Path,
    start: float,
    dur: float,
    bg_png: Path,
    boxes: dict,
    layout: str,
    out_mp4: Path,
) -> Path:
    """Overlay a real clip into the portrait/outro card and encode exactly dur."""
    if layout not in ("portrait", "outro"):
        raise ValueError(f"build_video_beat supports portrait/outro, got {layout}")
    vx, vy, vw, vh = boxes["content"]
    vf = (
        f"[1:v]fps=24,scale={vw}:{vh}:force_original_aspect_ratio=decrease,"
        f"pad={vw}:{vh}:(ow-iw)/2:(oh-ih)/2:color=0x0a1416,setsar=1[fg];"
        f"[0:v][fg]overlay={vx}:{vy}:shortest=1,format=yuv420p[v]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-loop", "1", "-framerate", "24", "-i", str(bg_png),
         "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
         "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.3f}",
         "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(out_mp4)],
        check=True,
    )
    return out_mp4


def build_still_beat(frame_png: Path, dur: float, out_mp4: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-loop", "1", "-framerate", "24", "-i", str(frame_png),
         "-t", f"{dur:.3f}", "-r", "24", "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(out_mp4)],
        check=True,
    )
    return out_mp4


def concat_videos(clips: list[Path], out_mp4: Path) -> Path:
    lst = out_mp4.with_suffix(".txt")
    lst.write_text("".join(f"file '{c}'\n" for c in clips), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out_mp4)],
        check=True,
    )
    lst.unlink(missing_ok=True)
    return out_mp4


def _export_stills(src_dir: Path) -> dict[str, Path]:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}
    for key, (box, name) in SCREENSHOT_CROPS.items():
        im = Image.open(src_dir / RAW_SCREENSHOTS[key]).convert("RGB")
        crop = im.crop(box)
        dst = ASSETS_DIR / name
        crop.save(dst, optimize=True)
        out[name] = dst
    for key, fname in RAW_PHONES.items():
        im = Image.open(src_dir / fname).convert("RGB")
        im.thumbnail((720, 1560), Image.LANCZOS)
        dst = ASSETS_DIR / f"{key}_20261227.png"
        im.save(dst, optimize=True)
        out[dst.name] = dst
    return out


def _make_scene_01(src_dir: Path, tmp: Path) -> Path:
    raw = src_dir / RAW_VIDEOS["d7cb"]
    beats: list[Path] = []
    # beat A: walk into the kitchen
    amb = ffmpeg_extract_frame(raw, 16.5, tmp / "01a_amb.jpg")
    bg = tmp / "01a_bg.png"
    boxes = render_bg(
        amb, bg, layout="portrait", pill="真板实拍 · 厨房环境",
        title="走进真实厨房",
        bullets=[
            "原片：2026-12-27 竖屏实拍 720×1280",
            "保留手持视角；不打灯、不补帧",
            "从入户门走到灶台，同一套真板系统",
        ],
        footer="真实素材：真板实拍 · 竖屏原片 9:16 · 候选草稿 DRAFT",
        header_right="真拍素材 · 2026-12-27",
        source_note="2026-12-27 真板实拍原片 · 厨房全景",
    )
    beats.append(build_video_beat(raw, 13.8, 5.0, bg, boxes, "portrait", tmp / "01a.mp4"))
    # beat B: board close-up on range hood
    amb = ffmpeg_extract_frame(raw, 35.0, tmp / "01b_amb.jpg")
    bg = tmp / "01b_bg.png"
    boxes = render_bg(
        amb, bg, layout="portrait", pill="真板实拍 · 硬件特写",
        title="松果 CAM · 真板就位",
        bullets=[
            "灶台上方安装，屏幕朝向做饭的人",
            "安全巡检 / 烹饪教学 / 语音问答，一个厨房帮手",
            "画面为真实板子，不是电脑模拟器",
        ],
        footer="真实素材：真板实拍 · 竖屏原片 9:16 · 候选草稿 DRAFT",
        header_right="真拍素材 · 2026-12-27",
        source_note="2026-12-27 真板实拍原片 · 灶台上方真板",
    )
    beats.append(build_video_beat(raw, 31.5, 7.0, bg, boxes, "portrait", tmp / "01b.mp4"))
    out = SHOTS_DIR / "01.mp4"
    concat_videos(beats, out)
    return out


def _make_scene_07(src_dir: Path, tmp: Path) -> Path:
    raw = src_dir / RAW_VIDEOS["d7cb"]
    beats: list[Path] = []
    stills = [
        (ASSETS_DIR / "console_pool_20261227.png", 6.5,
         "真实录屏 · 管理台镜像真板", "核对食材：先看清，再推荐",
         ["食材池 15 样：相机 + 手机补拍 + 口述",
          "真实画面见生菜、鸡蛋、枸杞、冬瓜、土豆等",
          "核对确认后才进入推荐，不替用户先拿菜"],
         "来源：2026-12-27 管理台远程控制页真实截图 · 21:44"),
        (ASSETS_DIR / "console_recommend_20261227.png", 6.5,
         "真实录屏 · 推荐态", "推荐 3/4：玉米炒虾仁",
         ["食材 16 样 · 缺 1 样虾仁 · 约 12 分钟",
          "预估比外卖省 15–25 元；本地 163 道菜谱检索",
          "推荐是核对食材池后的结果，不自由编菜谱"],
         "来源：2026-12-27 管理台远程控制页真实截图 · 21:59"),
        (ASSETS_DIR / "console_step_unknown_20261227.png", 5.5,
         "真实录屏 · 失败路径", "第 7/8 步 · 风险 unknown",
         ["玉米排骨汤 · 计时 19:51 正在走",
          "顶部状态如实显示「风险 unknown」",
          "暂时没看清画面：提示留意现场，稍后再确认"],
         "来源：2026-12-27 管理台远程控制页真实截图 · 22:07"),
    ]
    for i, (img, dur, pill, title, bullets, note) in enumerate(stills):
        bg = tmp / f"07_{i}_bg.png"
        frame = tmp / f"07_{i}_frame.png"
        boxes = render_bg(
            img, bg, layout="landscape", pill=pill, title=title, bullets=bullets,
            footer="真实素材：管理台真实截图 · 真板镜像 · 候选草稿 DRAFT",
            header_right="真实录屏 · 2026-12-27", source_note=note,
        )
        compose_still_frame(bg, [img], "landscape", boxes, frame)
        beats.append(build_still_beat(frame, dur, tmp / f"07_{i}.mp4"))
    # beat 4: real board close-up, dish done (63.2-69.7)
    amb = ffmpeg_extract_frame(raw, 66.0, tmp / "07_d_amb.jpg")
    bg = tmp / "07_d_bg.png"
    boxes = render_bg(
        amb, bg, layout="portrait", pill="真板实拍 · 完成态",
        title="琥珀核桃仁，趁热吃",
        bullets=[
            "板端「灶台私厨」做完最后一步的真实提示",
            "画面为 2026-12-27 竖屏实拍，非管理台模拟",
            "分镜旁白覆盖原声；原声见真实素材预剪",
        ],
        footer="真实素材：真板实拍 + 管理台截图 · 非一镜到底 · 候选草稿 DRAFT",
        header_right="真板实拍 · 2026-12-27",
        source_note="2026-12-27 真板实拍原片 62.4–68.9s · 完成态屏幕",
    )
    beats.append(build_video_beat(raw, 62.4, 6.5, bg, boxes, "portrait", tmp / "07_d.mp4"))
    out = SHOTS_DIR / "07.mp4"
    concat_videos(beats, out)
    return out


def _make_scene_09(src_dir: Path, tmp: Path) -> Path:
    raw = src_dir / RAW_VIDEOS["weixin"]
    amb = ffmpeg_extract_frame(raw, 1.5, tmp / "09_amb.jpg")
    bg = tmp / "09_bg.png"
    boxes = render_bg(
        amb, bg, layout="outro", pill="OUTRO · 真实素材版",
        title="灶灵 ZaoLing",
        bullets=[
            "我家厨房请了个「灶灵」——替我盯灶，也教我开小灶，还能随时问",
            "一个 Agent，帮你守好厨房：安全巡检 / 烹饪教学 / 语音问答",
            "开源仓库：github.com/JaceHo/ZaoLing",
        ],
        footer="DRAFT · 真实素材仅来自 2026-12-27 原片；安全告警等镜头仍待补",
        header_right="真实素材 · 2026-12-27", panel_logo=True,
        source_note="真实厨房 B-roll：2026-12-27 原片 0–5s · 竖屏保留画幅",
    )
    clip = build_video_beat(raw, 0.0, 5.0, bg, boxes, "outro", tmp / "09.mp4")
    out = SHOTS_DIR / "09.mp4"
    shutil.copy2(clip, out)
    return out


def _raw_entry(src_dir: Path, key: str, kind: str, meta: dict, exists: bool = True) -> dict:
    fname = RAW_VIDEOS.get(key) or RAW_PHONES.get(key) or RAW_SCREENSHOTS.get(key) or meta["file"]
    path = src_dir / fname
    info = {
        "file": fname,
        "kind": kind,
        "exists": path.exists(),
        "sha256": sha256_file(path) if path.exists() else None,
        "size_bytes": path.stat().st_size if path.exists() else None,
    }
    if kind == "video" and path.exists():
        info.update(ffprobe_info(path))
    for k, v in meta.items():
        if k != "file":
            info.setdefault(k, v)
    return info


def write_manifest(src_dir: Path, derived: dict[str, Path], stills: dict[str, Path]) -> dict:
    raw = []
    for key in ("d7cb", "e58a", "weixin"):
        raw.append(_raw_entry(src_dir, key, "video", RAW_SUMMARY[key]))
    for key, fname in RAW_PHONES.items():
        p = src_dir / fname
        raw.append({
            "file": fname, "kind": "phone_screenshot", "exists": p.exists(),
            "sha256": sha256_file(p) if p.exists() else None,
            "size_bytes": p.stat().st_size if p.exists() else None,
            "content": PRODUCT_STILLS.get(f"{key}_20261227.png", ""),
            "disposition": f"采用：assets/demo/{key}_20261227.png（缩至 720px 宽，无个人信息）",
        })
    for key, (box, out_name) in SCREENSHOT_CROPS.items():
        p = src_dir / RAW_SCREENSHOTS[key]
        raw.append({
            "file": RAW_SCREENSHOTS[key], "kind": "desktop_screenshot", "exists": p.exists(),
            "sha256": sha256_file(p) if p.exists() else None,
            "size_bytes": p.stat().st_size if p.exists() else None,
            "crop_box": list(box), "derived": f"assets/demo/{out_name}",
            "content": PRODUCT_STILLS.get(out_name, ""),
            "disposition": "采用：只裁剪真板镜像/远程控制面板；浏览器地址栏、书签、Dock、通知均排除。",
        })
    for key in ("s_chat_a", "s_chat_b"):
        p = src_dir / RAW_SCREENSHOTS[key]
        raw.append({
            "file": RAW_SCREENSHOTS[key], "kind": "desktop_screenshot", "exists": p.exists(),
            "sha256": sha256_file(p) if p.exists() else None,
            "size_bytes": p.stat().st_size if p.exists() else None,
            "content": "桌面聊天/会话窗口截图，非灶灵演示画面，含个人界面内容。",
            "disposition": "不采用：与投稿演示无关且含个人会话界面，不入视频、不入派生图。",
        })

    derived_entries = []
    for name, path in sorted({**{p.name: p for p in derived.values()}, **stills}.items()):
        if not path.exists():
            continue
        ent = {"file": str(path.relative_to(ROOT)), "sha256": sha256_file(path),
               "size_bytes": path.stat().st_size, **ffprobe_info(path)}
        if path.name in SHOT_SPECS:
            ent.update(SHOT_SPECS[path.name])
        derived_entries.append(ent)

    manifest = {
        "schema": "zaoling.desktop_media_ingest.v1",
        "date": "2026-12-27",
        "source_dir": "~/Desktop (raw files are NOT copied into repo)",
        "privacy": [
            "Raw Desktop videos/screenshots stay local; only trimmed/derived clips and crops enter the public repo.",
            "Console crops exclude browser chrome, LAN URL, bookmarks, dock and notifications.",
            "Phone screenshots contain no phone number/account/contact; they show only the ZaoLing /capture and /control pages.",
            "The two 22:26/22:27 desktop chat-window screenshots are excluded (unrelated + personal conversation UI).",
            "QR label on range hood in source 01 is downscaled with the portrait footage and is not used as a link; not a personal identifier.",
        ],
        "limitations": [
            "No real P0 danger-screen, on-device '我在这里' ack, patrol three-target UI or USB barge-in footage in this batch.",
            "No 6-scene x >=10-frame labelled kitchen dynamic dataset in this batch; W2 remains untested.",
            "All source videos are handheld 9:16 phone recordings; 16:9 output composes original portrait picture inside a card, never crops it to a strip.",
            "Producer narration covers shot audio inside the 170s animatic; original audio is preserved only in the separate DRAFT preview cut.",
            "e58a is visually out of focus; it is not cut into any deliverable.",
        ],
        "raw_inputs": raw,
        "derived": derived_entries,
        "new_scripts": [
            "scripts/ingest_desktop_media.py",
            "scripts/build_real_footage_preview.py",
        ],
        "sota_routing": {
            "selected": "video-promo (local, vetted) + existing deterministic pipeline; ffmpeg-cli reference (henkisdabro, online)",
            "why": "Intent = edit existing long-form real footage + slides (not 6-60s generative promo); local video-promo supplies audio-first/overlay-in-post/truth-over-hype rules, online ffmpeg-cli supplies ffmpeg filter practices; short-editing rejected (Snyk Fail), hyperframes rejected (overkill/React renderer).",
        },
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def ingest(src_dir: Path) -> dict:
    src_dir = Path(src_dir).expanduser().resolve()
    missing = [f for f in list(RAW_VIDEOS.values()) + list(RAW_PHONES.values()) + list(RAW_SCREENSHOTS.values())
               if not (src_dir / f).exists()]
    if missing:
        raise SystemExit("缺少原始素材（~/Desktop）：" + "；".join(missing))
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            raise SystemExit(f"缺少 {exe}")
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stills = _export_stills(src_dir)
    derived: dict[str, Path] = {}
    with tempfile.TemporaryDirectory(prefix="zaoling_ingest_") as td:
        tmp = Path(td)
        for builder in (_make_scene_01, _make_scene_07, _make_scene_09):
            out = builder(src_dir, tmp)
            derived[out.name] = out
            print(f"[ingest] built {out.relative_to(ROOT)} "
                  f"{ffprobe_info(out)['duration_s']}s {ffprobe_info(out)['width']}x{ffprobe_info(out)['height']}")
    manifest = write_manifest(src_dir, derived, stills)
    print(f"[ingest] stills={len(stills)} shots={len(derived)} manifest={MANIFEST_PATH.relative_to(ROOT)}")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src-dir", default=str(DEFAULT_SRC), help="Desktop source dir (default: ~/Desktop)")
    args = ap.parse_args(argv)
    ingest(Path(args.src_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())