#!/usr/bin/env python3
"""生成 170s《灶灵 ZaoLing》演示视频分镜草稿（animatic draft）。

设计目标：
- 用仓库内真实界面截图 + 品牌素材 + 与 `docs/DEMO-SCRIPT.md` 一致的分镜，
  在无剪映/CapCut 的机器上也能产出可交差、可迭代的分镜视频；
- 明确标注「ANIMATIC DRAFT · 真板实拍待补」，不把分镜草稿冒充真板实拍；
- 后续用户提供真实镜头时，把文件放进 `video/shots/01.mp4` … `09.mp4`
  （或同编号图片）后重跑本脚本即可替换对应分镜。

运行（需要 Pillow + ffmpeg + macOS say；可用 --no-voice 关闭配音）：
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
产物：
  video/zaoling_demo_animatic_draft.mp4
  video/storyboard_contact_sheet.png
  video/SHOTLIST.md
  video/shots/README.md
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception as e:  # pragma: no cover
    print("需要 Pillow：请用 /opt/homebrew/opt/python@3.12/bin/python3.12 运行", file=sys.stderr)
    raise

ROOT = Path(__file__).resolve().parents[1]
VIDEO_DIR = ROOT / "video"
SLIDES_DIR = VIDEO_DIR / "slides"
SHOTS_DIR = VIDEO_DIR / "shots"
OUT_MP4 = VIDEO_DIR / "zaoling_demo_animatic_draft.mp4"

W, H = 1920, 1080
BG = (10, 18, 20)
BG2 = (15, 31, 33)
CARD = (20, 38, 40)
CARD2 = (27, 49, 51)
FG = (238, 247, 245)
MUTED = (150, 172, 169)
ACCENT = (46, 196, 166)
AMBER = (242, 178, 107)
RED = (229, 72, 77)
LINE = (46, 78, 78)

FONT_CANDIDATES = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]


def font(size: int):
    for fp in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(fp, size=size, index=0)
        except Exception:
            continue
    return ImageFont.load_default()


# 场景与 `docs/DEMO-SCRIPT.md` 170s 版一一对应；durations 之和 = 170s。
SCENES = [
    {
        "id": "01",
        "tag": "AWAY · 出门",
        "duration": 12,
        "title": "一个 Agent，帮你守好厨房",
        "image": "assets/brand/zaoling-logo-master.png",
        "image_fit": "logo",
        "status": "ANIMATIC DRAFT · 真板实拍待补",
        "notes": [
            "松果 CAM · 640×480 · 巡检 / 烹饪 / 语音三模式",
            "语音「我出门了」触发离开厨房模式",
            "同一套相机与状态机常驻看护；真板实拍镜头可替换本段",
        ],
        "caption": "厨房台面，松果 CAM 显示实时相机；用户说「我出门了」",
        "vo": "这是灶灵，一块放在厨房里的松果 CAM。出门前，我只说了一句：我出门了。",
    },
    {
        "id": "02",
        "tag": "VISION · 同帧三目标",
        "duration": 25,
        "title": "同一帧，看三个目标",
        "image": "assets/demo/board_patrol_ui.png",
        "image_fit": "contain",
        "status": "真实板端界面截图 · 真板动态实拍待补",
        "notes": [
            "灶台 / 水槽 / 人在场一次判定",
            "MiniCPM-V 输出结构化隐患与置信度",
            "无证据如实 unknown，不假报 safe",
        ],
        "caption": "屏幕逐条弹出同帧三目标判定卡：灶台 / 水槽 / 人在场",
        "vo": "同一帧画面，它同时看灶台、水槽和人在不在场。判定不是一句聊天，而是结构化事件、置信度，加上跨帧状态机。",
    },
    {
        "id": "03",
        "tag": "REPORT · 主动汇报",
        "duration": 12,
        "title": "不等你问，先说结论",
        "image": "assets/demo/console_home.png",
        "image_fit": "contain",
        "status": "管理台真实截图 · 语音实拍待补",
        "notes": [
            "设备语音主动汇报：今天厨房一切正常",
            "事件落盘，管理台同步可见",
            "状态、时间、证据可回溯",
        ],
        "caption": "设备语音汇报：「今天厨房一切正常」",
        "vo": "它还会主动汇报：今天厨房一切正常。不是等你问，而是替你把这一眼看完。",
    },
    {
        "id": "04",
        "tag": "DANGER · 分级处置",
        "duration": 35,
        "title": "离开厨房 ≠ 离开画框",
        "image": "assets/demo/notify_feishu.png",
        "image_fit": "contain",
        "status": "真实管理台截图 · danger 真板实拍待补",
        "notes": [
            "away + 灶热 + 无人 → 宽限 → danger",
            "屏幕告警 + 语音喊话 + 手机推送",
            "飞书机器人默认通道；SHA-256 事件链",
        ],
        "caption": "反例：已出门、灶台仍有余温 → danger → 语音喊话 + 手机推送",
        "vo": "真正危险的不是看到火，而是离开厨房后，灶还热、画面里又没人。宽限时间一过，升级为 danger：屏幕告警、语音喊话、手机推送，同一时刻写进哈希事件链。",
    },
    {
        "id": "05",
        "tag": "ACK · 人在环路",
        "duration": 18,
        "title": "设备旁说一句「我在这里」",
        "image": "assets/demo/board_patrol_ui.png",
        "image_fit": "contain",
        "status": "分镜示意 · 真实确认动作待补拍",
        "notes": [
            "设备旁语音 / 触屏确认，确认窗内降级 safe",
            "手机远程确认：规划中，不冒充已实现",
            "视频不拍未实现入口",
        ],
        "caption": "设备旁说「我在这里」→ 确认窗口内降级 safe",
        "vo": "人在环路也要有出口。在设备旁说一句「我在这里」，确认窗口内降级为 safe。手机远程确认是规划中的能力，这一版不冒充已实现。",
    },
    {
        "id": "06",
        "tag": "OMNI · 边做边问",
        "duration": 20,
        "title": "随时追问，把话说圆",
        "image": "assets/brand/zaoling-icon-1024.png",
        "image_fit": "logo",
        "status": "分镜示意 · 顺序多轮 / USB 路径待实拍",
        "notes": [
            "顺序多轮问答已验证；MiniCPM-o 实时问答",
            "QA USB 输入路径 3 轮通过",
            "内置麦声学打断 2026-12-27 复测未通过，不夸大；打断只拍 QA USB 近端路径",
        ],
        "caption": "边做边问：问「鸡蛋要煎多久？」→ 实时问答/复述",
        "vo": "回到厨房，可以直接问：鸡蛋要煎多久？MiniCPM-o 实时问答接住追问；顺序多轮和 QA USB 近端输入路径已验证，真机内置麦声学打断复测未通过，我们如实分开讲清楚。",
    },
    {
        "id": "07",
        "tag": "COOK · 灶台私厨",
        "duration": 25,
        "title": "烹饪教学",
        "image": "assets/demo/recipe_detail_modal.png",
        "inset": "assets/demo/capture_mobile.png",
        "image_fit": "contain",
        "status": "真实管理台 + 手机页截图 · 板端做菜实拍待补",
        "notes": [
            "拍台面 / 手机补图 / 随口说，三源统一食材池",
            "用户核对确认后才推荐；「先等等」挂起，「回来继续」接着计时",
            "163 道真实菜谱本地确定性检索，不编步骤",
        ],
        "caption": "说「今天吃什么」→ 食材池确认 → 推荐 → 分步语音 + 计时",
        "vo": "同同一个 Agent 切到烹饪教学就是灶台私厨。拍一下台面，或让手机补一张冰箱内腔；食材池核对后才推荐，本地一百六十三道真实菜谱确定性检索，不让模型自由编步骤。",
    },
    {
        "id": "08",
        "tag": "EVIDENCE · 过程可查",
        "duration": 18,
        "title": "每一步，都留证据 + 架构一页图",
        "image": "assets/demo/audit_records.png",
        "image_fit": "contain",
        "status": "真实管理台截图 + 自动生成架构图 · 真板实拍待补（仍可整段替换）",
        "notes": [
            "动作验证：ack / state_ok → SHA-256 哈希链留痕",
            "带图事件，管理台与手机 /capture 同一入口",
            "08 后半自动插入本地 MiniCPM 三层混合架构一页图（无需用户提供）",
        ],
        "caption": "事件链 + 动作验证 → 本地 MiniCPM 三层混合架构一页图（08 后半）",
        "vo": "每一步都有带图事件和 SHA-256 哈希链，可回看、可复核。模型不是 API 套壳：板端小模型听和看，MiniCPM 做判定和问答。",
        "segments": [
            {
                "duration": 8,
                "slide_suffix": "",
                "override_key": "08_a",
                "tag": "EVIDENCE · 过程可查",
                "title": "每一步，都留证据",
                "image": "assets/demo/audit_records.png",
                "image_fit": "contain",
                "status": "真实管理台截图 · 事件链可现场复核",
                "notes": [
                    "动作验证：ack / state_ok → SHA-256 哈希链留痕",
                    "带图事件，管理台与手机 /capture 同一入口",
                    "可回看、可导出、可复核",
                ],
                "caption": "手机看今日事件列表（SHA-256 哈希链可复核）+ 仓库地址",
                "vo": "每一步都有带图事件和 SHA-256 哈希链，可回看、可复核。",
            },
            {
                "duration": 10,
                "slide_suffix": "architecture",
                "tag": "ARCH · 本地 MiniCPM 三层混合",
                "title": "模型不是 API 套壳",
                "image": "assets/demo/architecture_one_pager.png",
                "image_fit": "contain",
                "layout": "full_image",
                "status": "架构一页图 · 由 docs 自动生成",
                "notes": [],
                "caption": "",
                "vo": "模型不是 API 套壳：板端小模型听和看，MiniCPM 做判定和问答。",
            },
        ],
    },
    {
        "id": "09",
        "tag": "OUTRO · 收束",
        "duration": 5,
        "title": "灶灵 ZaoLing",
        "image": "assets/brand/zaoling-logo-master.png",
        "image_fit": "logo",
        "status": "ANIMATIC DRAFT · 真板实拍成片待补",
        "notes": [
            "一个 Agent，帮你守好厨房",
            "巡检盯灶台 · 烹饪教做菜 · 语音自由问答",
            "开源仓库：github.com/JaceHo/ZaoLing",
        ],
        "caption": "我家厨房请了个「灶灵」——替我盯灶，也教我开小灶，还能随时问",
        "vo": "我家厨房请了个灶灵：替我盯灶，也教我开小灶，还能随时问。",
    },
]


def _gradient() -> Image.Image:
    im = Image.new("RGB", (W, H), BG)
    px = im.load()
    for y in range(H):
        for x in range(0, W, 4):
            t = (x / W) * 0.55 + (y / H) * 0.45
            r = int(BG[0] + (BG2[0] - BG[0]) * t)
            g = int(BG[1] + (BG2[1] - BG[1]) * t)
            b = int(BG[2] + (BG2[2] - BG[2]) * t)
            for dx in range(4):
                if x + dx < W:
                    px[x + dx, y] = (r, g, b)
    return im


def _wrap_tokens(text: str) -> list[str]:
    out: list[str] = []
    i = 0
    n = len(text)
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


def _wrap(draw: ImageDraw.ImageDraw, text: str, f, max_w: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for ch_line in str(text).split("\n"):
        if cur and ch_line:
            pass
        for tok in _wrap_tokens(ch_line):
            if tok == " " and not cur:
                continue
            if draw.textlength(cur + tok, font=f) <= max_w or not cur:
                cur += tok
            else:
                lines.append(cur.rstrip())
                cur = tok.lstrip()
        if cur.strip() or not ch_line:
            lines.append(cur.rstrip())
            cur = ""
    return lines


def _rounded_paste(canvas: Image.Image, img: Image.Image, box, radius=22):
    x, y, bw, bh = box
    img = img.copy()
    img.thumbnail((bw, bh), Image.LANCZOS)
    iw, ih = img.size
    ox = x + (bw - iw) // 2
    oy = y + (bh - ih) // 2
    mask = Image.new("L", (iw, ih), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, iw - 1, ih - 1), radius=radius, fill=255)
    canvas.paste(img, (ox, oy), mask)


def render_slide(scene: dict, idx: int, out_path: Path, elapsed_offset: int = 0) -> None:
    total_dur = sum(s["duration"] for s in SCENES)
    elapsed = sum(s["duration"] for s in SCENES[:idx]) + int(elapsed_offset)
    canvas = _gradient()
    d = ImageDraw.Draw(canvas)

    # top header
    logo_path = ROOT / "assets" / "brand" / "zaoling-icon-1024.png"
    try:
        logo = Image.open(logo_path).convert("RGBA").resize((72, 72), Image.LANCZOS)
        canvas.paste(logo, (64, 38), logo)
    except Exception:
        pass
    d.text((152, 42), "灶灵 ZaoLing", font=font(40), fill=FG)
    d.text((154, 94), "3 分钟演示 · 170s 分镜草稿（ANIMATIC DRAFT）", font=font(22), fill=MUTED)
    tc = f"{elapsed//60:02d}:{elapsed%60:02d} / {total_dur//60:02d}:{total_dur%60:02d}"
    tw = d.textlength(tc, font=font(24))
    d.text((W - 72 - tw, 62), tc, font=font(24), fill=ACCENT)
    d.line((64, 132, W - 64, 132), fill=LINE, width=2)

    # full-image layout: 08 后半段直接展示一页图（architecture one-pager）
    if scene.get("layout") == "full_image":
        hero_rel = scene.get("image")
        hero_path = ROOT / hero_rel if hero_rel else None
        if hero_path and hero_path.exists():
            try:
                hero = Image.open(hero_path).convert("RGB")
                area_w, area_h = W - 128, 864
                hero.thumbnail((area_w, area_h), Image.LANCZOS)
                ox = (W - hero.width) // 2
                oy = 148 + (area_h - hero.height) // 2
                mask = Image.new("L", hero.size, 0)
                ImageDraw.Draw(mask).rounded_rectangle((0, 0, hero.width - 1, hero.height - 1),
                                                       radius=20, fill=255)
                canvas.paste(hero, (ox, oy), mask)
                d.rounded_rectangle((ox, oy, ox + hero.width - 1, oy + hero.height - 1),
                                    radius=20, outline=LINE, width=2)
            except Exception as e:
                d.text((96, 220), f"图片读取失败: {e}", font=font(30), fill=RED)
        else:
            d.text((96, 220), "[架构一页图待生成]", font=font(42), fill=AMBER)
        # progress bar
        py = 1034
        px = 64
        gap = 8
        usable = W - 128 - gap * (len(SCENES) - 1)
        for i, s_item in enumerate(SCENES):
            sw = int(usable * s_item["duration"] / total_dur)
            color = ACCENT if i == idx else (LINE if i < idx else (32, 48, 50))
            d.rounded_rectangle((px, py, px + sw, py + 10), radius=5, fill=color)
            px += sw + gap
        canvas.save(out_path)
        return

    # left visual card
    box = (64, 166, 1200, 676)
    d.rounded_rectangle((box[0], box[1], box[0] + box[2], box[1] + box[3]),
                        radius=28, fill=CARD, outline=LINE, width=2)
    img_rel = scene.get("image")
    img_path = ROOT / img_rel if img_rel else None
    if img_path and img_path.exists():
        try:
            img = Image.open(img_path).convert("RGBA")
            if scene.get("image_fit") == "logo":
                # hero/logo: center on subtle glow card
                glow = Image.new("RGBA", box[2:], (0, 0, 0, 0))
                gd = ImageDraw.Draw(glow)
                gd.ellipse((box[2]//2 - 260, box[3]//2 - 260,
                            box[2]//2 + 260, box[3]//2 + 260),
                           fill=(46, 196, 166, 28))
                canvas.alpha_composite(glow, (box[0], box[1])) if canvas.mode == "RGBA" else canvas.paste(
                    Image.alpha_composite(canvas.crop((box[0], box[1], box[0]+box[2], box[1]+box[3])).convert("RGBA"), glow).convert("RGB"),
                    (box[0], box[1]))
                _rounded_paste(canvas, img, (box[0], box[1], box[2], box[3]), radius=28)
            else:
                _rounded_paste(canvas, img, (box[0] + 26, box[1] + 26, box[2] - 52, box[3] - 52), radius=18)
            if scene.get("inset"):
                inset_path = ROOT / scene["inset"]
                if inset_path.exists():
                    ins = Image.open(inset_path).convert("RGBA")
                    ins.thumbnail((280, 520), Image.LANCZOS)
                    ix = box[0] + box[2] - ins.width - 44
                    iy = box[1] + box[3] - ins.height - 44
                    shadow = Image.new("RGBA", (ins.width + 16, ins.height + 16), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(shadow)
                    sd.rounded_rectangle((0, 0, shadow.width - 1, shadow.height - 1),
                                         radius=24, fill=(0, 0, 0, 130))
                    canvas.paste(shadow.convert("RGB"), (ix - 8, iy - 4), shadow)
                    mask = Image.new("L", ins.size, 0)
                    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ins.width - 1, ins.height - 1),
                                                           radius=18, fill=255)
                    canvas.paste(ins, (ix, iy), mask)
        except Exception as e:
            d.text((box[0] + 30, box[1] + 60), f"图片读取失败: {e}", font=font(26), fill=RED)
    else:
        d.text((box[0] + 30, box[1] + 60), "[待补真板实拍镜头]", font=font(42), fill=AMBER)

    # status pill inside visual bottom-left
    status = scene.get("status", "ANIMATIC DRAFT")
    st_font = font(22)
    stw = d.textlength(status, font=st_font)
    pill_x, pill_y = box[0] + 34, box[1] + box[3] - 66
    pill_fill = (54, 35, 24) if "待补" in status or "示意" in status else (18, 52, 48)
    pill_fg = AMBER if "待补" in status or "示意" in status else ACCENT
    d.rounded_rectangle((pill_x, pill_y, pill_x + stw + 32, pill_y + 44),
                        radius=22, fill=pill_fill, outline=pill_fg, width=2)
    d.text((pill_x + 16, pill_y + 8), status, font=st_font, fill=pill_fg)

    # right info panel
    rx, ry, rw, rh = 1304, 166, 552, 676
    d.rounded_rectangle((rx, ry, rx + rw, ry + rh), radius=28, fill=CARD, outline=LINE, width=2)
    d.text((rx + 34, ry + 30), f"{scene['id']} / 09  ·  {scene['tag']}", font=font(23), fill=ACCENT)
    title_lines = _wrap(d, scene["title"], font(50), rw - 68)
    ty = ry + 80
    for line in title_lines[:2]:
        d.text((rx + 34, ty), line, font=font(50), fill=FG)
        ty += 66
    d.line((rx + 34, ty + 10, rx + rw - 34, ty + 10), fill=LINE, width=2)
    ny = ty + 36
    for note in scene.get("notes") or []:
        for line in _wrap(d, "• " + note, font(27), rw - 68)[:2]:
            d.text((rx + 34, ny), line, font=font(27), fill=MUTED)
            ny += 38
        ny += 10
        if ny > ry + rh - 130:
            break

    # bottom caption band
    cap_y = 884
    d.rounded_rectangle((64, cap_y, W - 64, cap_y + 118), radius=24, fill=(18, 34, 36), outline=LINE, width=2)
    captions = _wrap(d, scene["caption"], font(38), W - 64 * 2 - 64)
    cy = cap_y + 24
    for line in captions[:2]:
        d.text((96, cy), line, font=font(38), fill=FG)
        cy += 50

    # progress bar
    py = 1034
    px = 64
    gap = 8
    total_w = W - 128
    usable = total_w - gap * (len(SCENES) - 1)
    for i, s in enumerate(SCENES):
        sw = int(usable * s["duration"] / total_dur)
        color = ACCENT if i == idx else (LINE if i < idx else (32, 48, 50))
        d.rounded_rectangle((px, py, px + sw, py + 10), radius=5, fill=color)
        px += sw + gap

    canvas.save(out_path)


def _say_voice(text: str, out_wav: Path, duration: float) -> bool:
    if not shutil.which("say") or not shutil.which("ffmpeg"):
        return False
    with tempfile.TemporaryDirectory() as td:
        aiff = Path(td) / "vo.aiff"
        r = subprocess.run(["say", "-v", "Tingting", "-o", str(aiff), text],
                           capture_output=True, text=True)
        if r.returncode != 0 or not aiff.exists():
            return False
        fade_out = max(0.0, duration - 0.35)
        vf = (f"apad=whole_dur={duration},atrim=0:{duration},"
              f"afade=t=in:st=0:d=0.2,afade=t=out:st={fade_out:.2f}:d=0.35")
        r = subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(aiff),
            "-ar", "44100", "-ac", "2", "-af", vf, str(out_wav),
        ], capture_output=True, text=True)
        return r.returncode == 0 and out_wav.exists()


def _silent_wav(out_wav: Path, duration: float) -> None:
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-t", f"{duration}", str(out_wav),
    ], check=True)


def _shot_override(scene_id: str) -> Path | None:
    for ext in (".mp4", ".mov", ".m4v", ".png", ".jpg", ".jpeg"):
        p = SHOTS_DIR / f"{scene_id}{ext}"
        if p.exists():
            return p
    return None


def build_scene_clip(scene: dict, idx: int, tmp: Path, use_voice: bool) -> Path:
    dur = float(scene["duration"])
    slide = SLIDES_DIR / f"{scene['id']}.png"
    render_slide(scene, idx, slide)
    override = _shot_override(scene["id"])
    clip = tmp / f"clip_{scene['id']}.mp4"

    # 分段镜头（如 08：前 8s 事件链 + 后 10s 架构一页图）；若用户提供整段 08.mp4 则整段替换。
    if scene.get("segments") and not override:
        seg_files: list[Path] = []
        offset = 0.0
        for j, seg in enumerate(scene["segments"]):
            seg_scene = {k: v for k, v in scene.items() if k != "segments"}
            seg_scene.update(seg)
            seg_dur = float(seg["duration"])
            suffix = str(seg.get("slide_suffix", "" if j == 0 else j))
            seg_slide = SLIDES_DIR / (f"{scene['id']}.png" if not suffix else f"{scene['id']}_{suffix}.png")
            render_slide(seg_scene, idx, seg_slide, elapsed_offset=offset)
            seg_wav = tmp / f"vo_{scene['id']}_{j}.wav"
            if use_voice and not _say_voice(seg_scene.get("vo", ""), seg_wav, seg_dur):
                _silent_wav(seg_wav, seg_dur)
            elif not use_voice:
                _silent_wav(seg_wav, seg_dur)
            seg_clip = tmp / f"clip_{scene['id']}_{j}.mp4"
            seg_override = _shot_override(str(seg.get("override_key") or f"{scene['id']}_{j}"))
            if seg_override and seg_override.suffix.lower() in (".mp4", ".mov", ".m4v"):
                vf = ("scale=1920:1080:force_original_aspect_ratio=increase,"
                      "crop=1920:1080,fps=24,format=yuv420p")
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1",
                    "-i", str(seg_override), "-i", str(seg_wav), "-t", f"{seg_dur}",
                    "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(seg_clip),
                ], check=True)
            else:
                seg_src = seg_override if (seg_override and seg_override.suffix.lower() in (".png", ".jpg", ".jpeg")) else seg_slide
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "24",
                    "-i", str(seg_src), "-i", str(seg_wav), "-t", f"{seg_dur}",
                    "-vf", "scale=1920:1080,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(seg_clip),
                ], check=True)
            seg_files.append(seg_clip)
            offset += seg_dur
        seg_list = tmp / f"segments_{scene['id']}.txt"
        seg_list.write_text("".join(f"file '{x}'\n" for x in seg_files), encoding="utf-8")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
            "-i", str(seg_list), "-c", "copy", str(clip),
        ], check=True)
        return clip

    wav = tmp / f"vo_{scene['id']}.wav"
    if use_voice and not _say_voice(scene.get("vo", ""), wav, dur):
        _silent_wav(wav, dur)
    elif not use_voice:
        _silent_wav(wav, dur)

    if override and override.suffix.lower() in (".mp4", ".mov", ".m4v"):
        # 用户提供的真实视频镜头：裁切到 1920×1080，按分镜时长截断/补齐。
        vf = ("scale=1920:1080:force_original_aspect_ratio=increase,"
              "crop=1920:1080,fps=24,format=yuv420p")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1",
            "-i", str(override), "-i", str(wav), "-t", f"{dur}",
            "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
            "-c:a", "aac", "-b:a", "160k", "-shortest", str(clip),
        ], check=True)
        return clip
    src_img = override if override and override.suffix.lower() in (".png", ".jpg", ".jpeg") else slide
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "24",
        "-i", str(src_img), "-i", str(wav), "-t", f"{dur}",
        "-vf", "scale=1920:1080,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "160k", "-shortest", str(clip),
    ], check=True)
    return clip


SHOT_OVERRIDE_LABELS = {
    "01": "✅ 真实素材已接入 `video/shots/01.mp4` · 厨房全景 + 真板实拍（2026-12-27 原片剪辑）",
    "07": "✅ 真实素材已接入 `video/shots/07.mp4` · 管理台核对/推荐/unknown + 真板完成态（2026-12-27 原片剪辑）",
    "09": "✅ 真实素材已接入 `video/shots/09.mp4` · 真实灶台 B-roll + outro（2026-12-27 原片剪辑）",
}


def _scene_status(scene: dict) -> str:
    """Status shown in SHOTLIST: reflect actual overrides on disk, not a stale label."""
    sid = str(scene["id"])
    whole = _shot_override(sid)
    if whole is not None:
        label = SHOT_OVERRIDE_LABELS.get(sid, f"✅ 已接入真实素材 `video/shots/{whole.name}`")
        return f"{label} · 仍标 DRAFT，待补其他镜头后导出终稿"
    if scene.get("segments"):
        got = []
        for j, seg in enumerate(scene["segments"]):
            key = str(seg.get("override_key") or f"{sid}_{j}")
            p = _shot_override(key)
            if p is not None:
                got.append(f"`{p.name}`")
        if got:
            return f"部分段已接入真实素材 {'、'.join(got)}；其余段自动分镜/架构图（仍 DRAFT）"
    return str(scene.get("status", ""))


def write_docs() -> None:
    lines = [
        "# 《灶灵 ZaoLing》演示视频分镜草稿",
        "",
        "> 当前产物：`video/zaoling_demo_animatic_draft.mp4`（约 170s ≤ 3min）+ 原声真实素材预剪 `video/zaoling_real_footage_preview_draft_20261227.mp4`（约 66s）。",
        "> **两份都仍是 DRAFT，不是真板实拍成片**：动画草稿由分镜卡 + 已接入的真实素材镜头 + 合成配音组成；",
        "> 真实素材预剪保留原声与听写字幕，但安全告警 / 设备旁确认 / 语音模式等 P0 镜头仍缺。",
        "> 真板实拍镜头到位后，按编号替换 `video/shots/` 并重跑脚本导出终稿。",
        "",
        "## 分镜表（与 `docs/DEMO-SCRIPT.md` 170s 版一致）",
        "",
        "| # | 时长 | 画面 | 口径要点 | 当前素材状态（脚本自动检测） |",
        "|---|---|---|---|---|",
    ]
    for s in SCENES:
        lines.append(
            f"| {s['id']} | {s['duration']}s | {s['title']} | {s['caption']} | {_scene_status(s)} |")
    lines += [
        "",
        "> **已接入真实素材（2026-12-27）**：`01.mp4`、`07.mp4`、`09.mp4`（由 `scripts/ingest_desktop_media.py` 从 Desktop 真板/手机原片裁剪并加证据栏，见 `data/desktop_media_ingest_20261227.json`）；`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md` 记录来源、裁剪与隐私排除。",
        "> 仍缺：`02.mp4`、`04a_danger_board.mp4`、`04b_phone_push.mp4`、`05.mp4`（P0）、`03.mp4`、`06_usb_barge.mp4`、`07c_suspend_resume.mp4`、`08_a.mp4`（P1）。",
        "> **08 分段说明**：前 8s 管理台事件链 + 动作验证；后 10s 自动插入 `assets/demo/architecture_one_pager.png`（由 `scripts/make_architecture_onepager.py` 从 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 生成，**无需用户提供**）；可只给 `video/shots/08_a.mp4` 替换前 8s 证据镜头、保留后 10s 架构一页图；给 `08.mp4` 则整段 18s 替换。",
        "> 完整素材缺口审计与拍摄清单（P0/P1/P2 + 验收口径）：`docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。",
        "",
        "## 替换真拍镜头（后续优化）",
        "",
        "把要替换的镜头命名为 `video/shots/01.mp4` … `video/shots/09.mp4`（或同编号 `.png/.jpg`），",
        "然后重跑：",
        "",
        "```bash",
        "/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py",
        "```",
        "",
        "- 视频镜头会自动缩放/裁切到 1920×1080 并按分镜时长截断（循环补齐）；",
        "- 图片镜头会作为该段画面（不加版式叠字，适合已经录好的界面/实拍帧）；",
        "- `storyboard_contact_sheet.png` 按最终 MP4 各场景中点抽帧生成，反映实际接入的素材；",
        "- 配音脚本在 `scripts/make_demo_animatic.py` 的 `SCENES` 中，可逐段改；",
        "- 严格口径：手机远程确认标「规划中」；真机内置麦声学打断不写成已通过；",
        "  只拍已验证的 QA USB 近端路径或顺序多轮。",
        "",
    ]
    (VIDEO_DIR / "SHOTLIST.md").write_text("\n".join(lines), encoding="utf-8")
    active = []
    for sid in ("01", "02", "03", "04", "05", "06", "07", "08", "09"):
        p = _shot_override(sid)
        if p is not None:
            active.append(f"`{p.name}`")
    active_txt = "、".join(active) if active else "（暂无）"
    (SHOTS_DIR / "README.md").write_text(
        "# 真拍镜头替换目录\n\n"
        "按分镜编号放入 `01.mp4` … `09.mp4`（或同编号图片）后，运行：\n\n"
        "```bash\n"
        "/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py\n"
        "```\n\n"
        f"当前已自动检测到的整段替换：{active_txt}。\n"
        "未放入的段继续使用 `video/slides/` 的自动分镜卡。\n"
        "08 默认分段：前 8s 管理台事件链 + 后 10s 自动生成的架构一页图（`assets/demo/architecture_one_pager.png`，无需提供）；放入 `08_a.mp4` 可只替换前 8s 证据镜头，放入 `08.mp4` 可整段 18s 替换。\n"
        "2026-12-27 真实素材来源/裁剪/隐私排除见 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`；素材缺口与验收口径见 `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。\n"
        "注意：`docs/DEMO-SCRIPT.md` 约束手机远程确认=规划中、真机内置麦声学打断=2026-12-27 复测未通过。\n",
        encoding="utf-8")


def build_contact_sheet(mp4: Path, tmp: Path) -> None:
    """3x3 review sheet sampled from the *final* MP4 midpoints (reflects real overrides)."""
    thumbs = []
    offset = 0.0
    for i, s in enumerate(SCENES):
        dur = float(s["duration"])
        mid = offset + dur / 2.0
        offset += dur
        jpg = tmp / f"sheet_{s['id']}.jpg"
        im = None
        try:
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{mid:.3f}",
                "-i", str(mp4), "-frames:v", "1", "-vf", "scale=640:360", str(jpg),
            ], check=True)
            if jpg.exists():
                im = Image.open(jpg).convert("RGB")
        except Exception:
            im = None
        if im is None:
            slide = SLIDES_DIR / f"{s['id']}.png"
            if slide.exists():
                im = Image.open(slide).convert("RGB")
                im.thumbnail((640, 360), Image.LANCZOS)
        if im is not None:
            thumbs.append((s, im))
    sheet = Image.new("RGB", (1920, 1080), BG)
    sd = ImageDraw.Draw(sheet)
    lf = font(18)
    for i, (s, im) in enumerate(thumbs):
        row, col = divmod(i, 3)
        x = col * 640
        y = row * 360
        sheet.paste(im, (x, y))
        sd.rectangle((x, y, x + 639, y + 359), outline=LINE, width=2)
        label = f"{s['id']} · {s['title']}"
        try:
            tw = int(sd.textlength(label, font=lf))
        except Exception:
            tw = len(label) * 14
        sd.rounded_rectangle((x + 10, y + 322, x + 22 + tw + 10, y + 354),
                             radius=8, fill=(8, 16, 18))
        sd.text((x + 18, y + 327), label, font=lf, fill=FG)
    sheet.save(VIDEO_DIR / "storyboard_contact_sheet.png")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-voice", action="store_true", help="不生成配音（纯字幕/静音）")
    ap.add_argument("--keep-slides", action="store_true", default=True)
    args = ap.parse_args()
    if not shutil.which("ffmpeg"):
        print("缺少 ffmpeg", file=sys.stderr)
        return 2
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    write_docs()

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        clips = []
        for i, s in enumerate(SCENES):
            print(f"[animatic] {s['id']} {s['title']} ({s['duration']}s)", flush=True)
            clips.append(build_scene_clip(s, i, tmp, use_voice=not args.no_voice))
        list_file = tmp / "clips.txt"
        list_file.write_text("".join(f"file '{c}'\n" for c in clips), encoding="utf-8")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
            "-i", str(list_file), "-c", "copy", "-movflags", "+faststart",
            str(OUT_MP4),
        ], check=True)
        build_contact_sheet(OUT_MP4, tmp)

    duration = 0.0
    if shutil.which("ffprobe"):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nw=1:nk=1", str(OUT_MP4)],
                           capture_output=True, text=True)
        try:
            duration = float(r.stdout.strip())
        except Exception:
            duration = 0.0
    print(f"[animatic] done: {OUT_MP4} ({duration:.2f}s) + {VIDEO_DIR/'SHOTLIST.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())