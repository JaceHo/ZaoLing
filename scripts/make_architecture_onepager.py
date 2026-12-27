#!/usr/bin/env python3
"""生成《灶灵 ZaoLing · 本地 MiniCPM 主链路一页图》。

内容只取自 `docs/MODEL-CONTRIBUTION.md` 与 `docs/LOCAL-MODEL.md` 的已核实口径：
- 三层混合架构：板端边缘小模型 + 本地 MiniCPM（可选/局域网）+ 云端 MAP（默认 qa）；
- 断网/失败兜底 → unknown，不假报 safe；
- 明确边界：447MB 板端内存装不下 MiniCPM-V 4.7-1B；不把本地/云端写成“板上跑大模型”。

产物：`assets/demo/architecture_one_pager.png`（1920×1080），供 08 场景后半段自动插入。
运行：`/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_architecture_onepager.py`
"""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "demo" / "architecture_one_pager.png"
LOGO = ROOT / "assets" / "brand" / "zaoling-icon-1024.png"

W, H = 1920, 1080
BG = (10, 18, 20)
BG2 = (15, 31, 33)
CARD = (20, 38, 40)
CARD2 = (24, 46, 48)
FG = (238, 247, 245)
MUTED = (150, 172, 169)
ACCENT = (46, 196, 166)
BLUE = (112, 176, 246)
AMBER = (242, 178, 107)
RED = (229, 114, 116)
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


def _tokens(text: str) -> list[str]:
    """Token-aware wrap: keep Latin/numbers/units atomic, attach punctuation to previous CJK char."""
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


def wrap(d: ImageDraw.ImageDraw, text: str, f, max_w: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for tok in _tokens(str(text)):
        if tok == " " and not cur:
            continue
        trial = cur + tok
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur.rstrip())
            cur = tok.lstrip()
            if d.textlength(cur, font=f) > max_w:
                # extremely long token: hard-split
                part = ""
                for ch in cur:
                    if d.textlength(part + ch, font=f) > max_w and part:
                        lines.append(part)
                        part = ch
                    else:
                        part += ch
                cur = part
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def gradient() -> Image.Image:
    im = Image.new("RGB", (W, H), BG)
    px = im.load()
    for y in range(H):
        t = max(0.0, min(1.0, y / H))
        col = tuple(int(BG[i] + (BG2[i] - BG[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = col
    return im


def card(d, x, y, w, h, title, subtitle, bullets, color, title_size=30, body_size=22,
         line_h=29, bullet_gap=6):
    d.rounded_rectangle((x, y, x + w, y + h), radius=24, fill=CARD, outline=LINE, width=2)
    d.rounded_rectangle((x + 26, y + 22, x + 34, y + 22 + 38), radius=4, fill=color)
    d.text((x + 48, y + 18), title, font=font(title_size), fill=FG)
    d.text((x + 48, y + 58), subtitle, font=font(19), fill=MUTED)
    d.line((x + 28, y + 90, x + w - 28, y + 90), fill=LINE, width=1)
    by = y + 104
    bf = font(body_size)
    max_w = w - 56
    for b in bullets:
        lines = wrap(d, "• " + b, bf, max_w)
        for ln in lines:
            d.text((x + 28, by), ln, font=bf, fill=FG if ln == lines[0] else MUTED)
            by += line_h
        by += bullet_gap


def main() -> int:
    im = gradient()
    d = ImageDraw.Draw(im)

    # header
    try:
        logo = Image.open(LOGO).convert("RGBA").resize((86, 86), Image.LANCZOS)
        im.paste(logo, (64, 42), logo)
    except Exception:
        pass
    d.text((170, 42), "灶灵 ZaoLing · 本地 MiniCPM 主链路一页图", font=font(45), fill=FG)
    d.text((172, 102), "三层混合架构：板端小模型 + 本地/云端 MiniCPM · 不是纯云 API，也不是把大模型硬塞进 447MB 板端",
           font=font(23), fill=MUTED)
    # right source pill
    pill = "依据 docs/MODEL-CONTRIBUTION.md · docs/LOCAL-MODEL.md"
    pf = font(19)
    pw = int(d.textlength(pill, pf))
    d.rounded_rectangle((W - 64 - pw - 28, 56, W - 64, 102), radius=20, fill=CARD2, outline=LINE, width=1)
    d.text((W - 64 - pw - 14, 65), pill, font=pf, fill=ACCENT)
    d.line((64, 150, W - 64, 150), fill=LINE, width=2)

    # top row
    card(d, 64, 154, 580, 452,
         "① 边缘本地层 · 松果 CAM",
         "qa 默认 / prod；板端 NPU 小模型",
         [
             "采集：640×480 相机 · 触屏 · 麦 / 扬声器",
             "SenseVoiceSmall ASR：口令 / 模式 / 确认",
             "YOLO11 Pose：人在场旁证，冲突只记事件",
             "预筛：16×16 帧差，静态跳过 58.3–75.0%",
             "状态机：safe / warn / danger / unknown",
             "输出：屏幕 / 语音 / 推送 + SHA-256 / verify",
         ], ACCENT, body_size=23, line_h=31)
    card(d, 668, 154, 600, 452,
         "② 本地 MiniCPM 层（可选 / 局域网）",
         "Mac mini M4 Pro · llama.cpp :8081 + LAN 桥 :18081",
         [
             "MiniCPM-V 4.7-1B Q4：视觉判定 → JSON",
             "MiniCPM-o 4.5 GGUF：本地实时问答（dev）",
             "隐私优先 / 离线替代：理解与问答不进公网",
             "证据：data/lan_local_vlm_board.json（4.6）",
             "边界：偶发结构化漂移，qa 默认仍走 MAP",
         ], BLUE, body_size=23, line_h=31)
    card(d, 1292, 154, 564, 452,
         "③ 云端 MAP 层（默认 qa 低延迟）",
         "官方 MAP API · 松果 CAM 推荐路径",
         [
             "MiniCPM-V-4.7-1B：同帧 3 目标判定",
             "p50 1.29s / max 1.62s（MAP 低延迟）",
             "MiniCPM-o 5.5 Realtime：语音自由问答",
             "VoxCPM2：TTS 播报（缓存 / 提示音兜底）",
             "顺序多轮 + QA USB 打断已验证",
             "内置麦声学打断 2026-12-27 未通过",
         ], AMBER, body_size=23, line_h=31)

    # second row
    card(d, 64, 620, 580, 204,
         "④ 断网 / 失败兜底层（板端本地）",
         "VLM 失败不假报 safe",
         [
             "VLM 失败 → unknown + 转人工，不假报 safe",
             "本地屏幕 / 提示音 + TTS 缓存仍可用",
             "证据：data/board_offline_failure.json",
         ], RED, title_size=27, body_size=22, line_h=28, bullet_gap=4)
    card(d, 668, 620, 600, 204,
         "⑤ 确定性工程（不是模型生成）",
         "本地菜谱库 · 状态机 · 证据链",
         [
             "本地菜谱 163 道：确定性检索，不让模型编步骤",
             "分级处置 / 计时 / 任务挂起恢复 / 哈希链",
             "复算：coverage_report.py · review_packet.py",
         ], ACCENT, title_size=27, body_size=22, line_h=28, bullet_gap=4)
    card(d, 1292, 620, 564, 204,
         "⑥ 为什么是三层混合",
         "447MB 板端内存的真实约束",
         [
             "板端 447MB / 可用 210MB：不硬塞大模型",
             "板端小模型：采集 / 旁证 / 时序 / 兜底",
             "大模型放 Mac / 云端；本地 / 云端可切换",
         ], BLUE, title_size=27, body_size=22, line_h=28, bullet_gap=4)

    # bottom flow banner
    bx, by, bw, bh = 64, 840, 1792, 132
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=24, fill=CARD2, outline=ACCENT, width=2)
    d.text((bx + 30, by + 16), "模型贡献闭环：模型输出必须驱动动作，而不是 API 连通测试",
           font=font(29), fill=FG)
    d.text((bx + 30, by + 62),
           "MiniCPM-V 结构化判定  →  状态机（30 / 60 / 90s 宽限）  →  屏幕 / 语音 / 推送  →  SHA-256 事件链 + verify",
           font=font(24), fill=ACCENT)
    d.text((bx + 30, by + 98),
           "MiniCPM-o 自由问答  →  主屏右栏对话 / 语音播报  →  自动返回进入前模式 ｜ SenseVoice 口令  →  模式 / 确认 / 做菜状态",
           font=font(22), fill=MUTED)

    # footer
    d.text((64, 984),
           "可复算证据：docs/MODEL-CONTRIBUTION.md · docs/LOCAL-MODEL.md · data/map_latency.json · data/board_offline_failure.json · data/board_prefilter_bench.json · docs/EVAL.md",
           font=font(18), fill=MUTED)
    foot = "自动生成 · scripts/make_architecture_onepager.py"
    fw = d.textlength(foot, font=font(17))
    d.text((W - 64 - fw, 1010), foot, font=font(17), fill=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT)
    print(f"written: {OUT} ({im.size[0]}x{im.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
