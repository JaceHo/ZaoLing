#!/usr/bin/env python3
"""生成《灶灵 ZaoLing · 本地 MiniCPM 三层混合架构》一页图（流程图版）。

内容只取自 `docs/MODEL-CONTRIBUTION.md` 与 `docs/LOCAL-MODEL.md` 的已核实口径：
- 板端边缘层：相机 / 麦克风 / 触屏 → 16×16 预筛、SenseVoiceSmall、YOLO11 Pose；
  板端内存 447MB（可用 210MB），只跑小模型与确定性工程，不硬塞 1B 大模型；
- 模型路由：qa 默认 → 云端 MAP；可选 LAN → 本地 MiniCPM；失败 / 断网 → unknown + 转人工；
- 本地 MiniCPM 层（可选 / 局域网）：MiniCPM-V 4.7-1B Q4 视觉判定、MiniCPM-o 4.5 GGUF 问答；
- 云端 MAP 层（qa 默认低延迟）：MiniCPM-V-4.7-1B 同帧 3 目标、MiniCPM-o 5.5 Realtime、
  VoxCPM2 TTS；p50 1.29s / max 1.62s；QA USB 打断已验证，内置麦声学打断 2026-12-27 未通过；
- 板端本地确定性闭环：结构化判定 → 状态机（30/60/90s 宽限）→ 风险分级 → 动作 →
  SHA-256 事件链 → 管理台 / 手机复盘；失败不假报 safe。

产物：`assets/demo/architecture_one_pager.png`（1920×1080），供 08 / 11 场景插入。
运行：`/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_architecture_onepager.py`
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "demo" / "architecture_one_pager.png"
LOGO = ROOT / "assets" / "brand" / "zaoling-icon-1024.png"

W, H = 1920, 1080
S = 2  # 2x supersampling -> crisp arrows / text after LANCZOS downsample

BG = (10, 18, 20)
BG2 = (15, 31, 33)
CARD = (18, 35, 37)
CARD2 = (23, 44, 46)
NODE = (26, 49, 51)
FG = (238, 247, 245)
MUTED = (150, 172, 169)
DIM = (112, 136, 134)
ACCENT = (46, 196, 166)
BLUE = (112, 176, 246)
AMBER = (242, 178, 107)
RED = (229, 114, 116)
LINE = (46, 78, 78)
BLUE_LINE = (45, 78, 112)
AMBER_LINE = (102, 80, 50)

BOLD_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
REG_INDEX, BOLD_INDEX = 0, 2
FALLBACK_REG = "/System/Library/Fonts/STHeiti Medium.ttc"


def font(size: float, bold: bool = False):
    px = int(round(size * S))
    try:
        return ImageFont.truetype(BOLD_PATH, size=px, index=BOLD_INDEX if bold else REG_INDEX)
    except Exception:
        try:
            return ImageFont.truetype(FALLBACK_REG, size=px, index=1)
        except Exception:
            return ImageFont.load_default()


def gradient() -> Image.Image:
    im = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(im)
    for y in range(H * S):
        t = y / (H * S - 1)
        col = tuple(int(BG[i] + (BG2[i] - BG[i]) * t) for i in range(3))
        d.line((0, y, W * S, y), fill=col)
    return im


def P(v: float) -> int:
    return int(round(v * S))


def rr(d, box, radius=16, fill=CARD, outline=None, width=2):
    x0, y0, x1, y1 = (P(v) for v in box)
    d.rounded_rectangle((x0, y0, x1, y1), radius=P(radius), fill=fill,
                        outline=outline, width=max(1, P(width)) if outline else 0)


def txt(d, x, y, s, size=16, color=FG, bold=False, anchor="la"):
    d.text((P(x), P(y)), str(s), font=font(size, bold), fill=color, anchor=anchor)


def text_w(d, s, size=16, bold=False) -> float:
    return d.textlength(str(s), font=font(size, bold)) / S


def chip(d, x, y, w, h, label, color=ACCENT, fill=None, outline=None,
         size=16, bold=True, radius=12, align="left", pad=14):
    if fill is None:
        fill = tuple(max(0, int(c * 0.22 + 10)) for c in color)
    rr(d, (x, y, x + w, y + h), radius=radius, fill=fill, outline=outline or color, width=1.6)
    ty = y + (h - size * 1.32) / 2
    if align == "center":
        txt(d, x + w / 2, ty, label, size=size, color=color, bold=bold, anchor="ma")
    else:
        txt(d, x + pad, ty, label, size=size, color=color, bold=bold)


def arrow(d, pts, color=ACCENT, width=3, head=11, dashed=False):
    pts = [(P(x), P(y)) for x, y in pts]
    if len(pts) < 2:
        return
    # shorten final segment so the line does not poke through the arrowhead
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    h = P(head)
    base = (x1 - ux * h, y1 - uy * h)
    # draw path
    draw_pts = pts[:-1] + [base]
    for i in range(len(draw_pts) - 1):
        ax, ay = draw_pts[i]
        bx, by = draw_pts[i + 1]
        if dashed:
            seg_len = max(1.0, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
            step = P(10)
            pos = 0.0
            while pos < seg_len:
                e = min(seg_len, pos + step * 0.62)
                sx = ax + (bx - ax) * pos / seg_len
                sy = ay + (by - ay) * pos / seg_len
                ex = ax + (bx - ax) * e / seg_len
                ey = ay + (by - ay) * e / seg_len
                d.line((sx, sy, ex, ey), fill=color, width=P(width))
                pos += step
        else:
            d.line((ax, ay, bx, by), fill=color, width=P(width))
            if i > 0:
                r = P(width) * 0.5
                d.ellipse((ax - r, ay - r, ax + r, ay + r), fill=color)
    nx, ny = -uy, ux
    wing = h * 0.46
    tip = (x1, y1)
    p1 = (base[0] + nx * wing, base[1] + ny * wing)
    p2 = (base[0] - nx * wing, base[1] - ny * wing)
    d.polygon([tip, p1, p2], fill=color)


def node(d, box, title, sub=None, color=ACCENT, title_color=FG, sub_color=MUTED,
         title_size=19.5, sub_size=15, sub_lines=None, outline=LINE,
         fill=NODE, bar=None, radius=14, title_dy=11, sub_dy=46):
    x0, y0, x1, y1 = box
    rr(d, box, radius=radius, fill=fill, outline=outline, width=1.8)
    if bar:
        rr(d, (x0 + 1, y0 + 10, x0 + 6, y1 - 10), radius=2, fill=bar, outline=None)
        tx = x0 + 18
    else:
        tx = x0 + 16
    txt(d, tx, y0 + title_dy, title, size=title_size, color=title_color, bold=True)
    if sub_lines:
        yy = y0 + sub_dy
        for i, ln in enumerate(sub_lines):
            txt(d, tx, yy, ln, size=sub_size, color=sub_color if i else sub_color, bold=False)
            yy += sub_size * 1.45
    elif sub:
        txt(d, tx, y0 + sub_dy, sub, size=sub_size, color=sub_color, bold=False)


def header(d, canvas):
    # logo
    try:
        lg = Image.open(LOGO).convert("RGBA")
        size = P(78)
        lg = lg.resize((size, size), Image.LANCZOS)
        canvas.paste(lg, (P(54), P(26)), lg)
    except Exception:
        pass
    txt(d, 148, 24, "灶灵 ZaoLing · 本地 MiniCPM 三层混合架构", size=39, color=FG, bold=True)
    txt(d, 150, 80, "从板端采集到动作与证据的完整数据流：模型输出必须驱动动作，而不是 API 连通测试",
        size=18.5, color=MUTED)
    # top-right memory boundary pill
    label = "447MB 板端 · 不硬塞 1B 大模型"
    pw = text_w(d, label, 17.5, True) + 32
    chip(d, W - 54 - pw, 44, pw, 46, label, color=AMBER, fill=(35, 31, 21), outline=AMBER_LINE,
         size=17.5, align="center", radius=23)
    d.line((P(54), P(136), P(W - 54), P(136)), fill=LINE, width=P(2))


def left_edge_panel(d):
    x, y, w, h = 54, 150, 476, 604
    rr(d, (x, y, x + w, y + h), radius=22, fill=CARD, outline=LINE, width=2)
    # layer header
    rr(d, (74, 168, 80, 210), radius=3, fill=ACCENT, outline=None)
    txt(d, 92, 164, "① 板端边缘层 · 松果 CAM", size=21.5, color=ACCENT, bold=True)
    txt(d, 92, 200, "447MB 内存（210MB 可用）· 板端 NPU 小模型", size=14.8, color=MUTED)
    d.line((P(74), P(232), P(510), P(232)), fill=LINE, width=P(1.5))

    col1, w1 = 74, 200
    col2, w2 = 288, 222
    row_h = 84
    # row 1: camera -> prefilter
    node(d, (col1, 244, col1 + w1, 244 + row_h), "相机 640×480",
         sub_lines=["实时台面 / 灶台 / 水槽"], color=ACCENT, title_size=19, sub_size=14.5)
    node(d, (col2, 244, col2 + w2, 244 + row_h), "16×16 帧差预筛",
         sub_lines=["静态跳过 58.3–75.0%"], color=ACCENT, title_size=19, sub_size=14.5)
    arrow(d, [(col1 + w1 + 1, 286), (col2 - 2, 286)], color=ACCENT, width=2.5, head=8)

    # row 2: mic -> ASR
    node(d, (col1, 350, col1 + w1, 350 + row_h), "麦克风 / 扬声器",
         sub_lines=["语音口令 / 播报"], color=ACCENT, title_size=19, sub_size=14.5)
    node(d, (col2, 350, col2 + w2, 350 + row_h), "SenseVoiceSmall",
         sub_lines=["ASR · 口令 / 模式 / 确认"], color=ACCENT, title_size=19, sub_size=14.5)
    arrow(d, [(col1 + w1 + 1, 392), (col2 - 2, 392)], color=ACCENT, width=2.5, head=8)

    # row 3: YOLO / touch
    node(d, (col1, 456, col1 + w1, 456 + row_h), "YOLO11 Pose",
         sub_lines=["人在场旁证 · NPU"], color=ACCENT, title_size=19, sub_size=14.5)
    node(d, (col2, 456, col2 + w2, 456 + row_h), "触屏 / 按键",
         sub_lines=["模式切换 / 确认"], color=ACCENT, title_size=19, sub_size=14.5)

    # memory constraint banner
    rr(d, (74, 566, 510, 734), radius=16, fill=(33, 31, 22), outline=AMBER_LINE, width=1.8)
    txt(d, 94, 580, "447MB 总内存 · 仅 210MB 可用", size=20.5, color=AMBER, bold=True)
    txt(d, 94, 618, "板端只跑：采集 · 预筛 · NPU 小模型 · 确定性工程", size=15.8, color=FG)
    txt(d, 94, 648, "大模型放 Mac mini / 云端：本地可选，云端 qa 默认", size=15.8, color=FG)
    txt(d, 94, 682, "不把 MiniCPM-V 1B / Omni 写进板端", size=14.8, color=MUTED)

    # output bundle from prefilter + ASR into router
    bundle = (40, 146, 110)
    d.line((P(510), P(286), P(548), P(286)), fill=ACCENT, width=P(2.5))
    d.line((P(510), P(392), P(548), P(392)), fill=ACCENT, width=P(2.5))
    d.line((P(548), P(286), P(548), P(392)), fill=ACCENT, width=P(2.5))
    d.ellipse((P(545), P(283), P(551), P(289)), fill=ACCENT)
    arrow(d, [(548, 286), (548, 206), (582, 206)], color=ACCENT, width=2.8, head=10)


def router_bar(d):
    x, y, w, h = 584, 150, 1282, 112
    rr(d, (x, y, x + w, y + h), radius=22, fill=CARD2, outline=LINE, width=2)
    txt(d, 608, 168, "模型路由", size=21, color=FG, bold=True)
    txt(d, 608, 202, "qa 默认 MAP / 可选 LAN", size=13.5, color=MUTED)
    txt(d, 608, 226, "失败 → unknown", size=13.5, color=RED, bold=True)

    # local option
    chip(d, 780, 166, 360, 80, "", color=BLUE, fill=(15, 30, 44), outline=BLUE_LINE, radius=15)
    txt(d, 798, 176, "可选 LAN → 本地 MiniCPM", size=18.5, color=BLUE, bold=True)
    txt(d, 798, 210, "隐私优先 / 离线替代 · 非 qa 默认", size=14.2, color=MUTED)

    # cloud option (qa default)
    chip(d, 1370, 166, 440, 80, "", color=AMBER, fill=(38, 30, 20), outline=AMBER_LINE, radius=15)
    txt(d, 1388, 176, "qa 默认 → 云端 MAP API", size=18.5, color=AMBER, bold=True)
    txt(d, 1388, 210, "松果 CAM 推荐路径 · 低延迟", size=14.2, color=MUTED)

    arrow(d, [(960, 248), (960, 294)], color=BLUE, width=3, head=10)
    arrow(d, [(1590, 248), (1590, 294)], color=AMBER, width=3, head=10)


def local_panel(d):
    x, y, w, h = 584, 298, 631, 456
    rr(d, (x, y, x + w, y + h), radius=22, fill=CARD, outline=BLUE_LINE, width=2)
    rr(d, (606, 314, 612, 350), radius=3, fill=BLUE, outline=None)
    txt(d, 624, 308, "② 本地 MiniCPM 层", size=22, color=BLUE, bold=True)
    txt(d, 1146, 316, "可选 / 局域网", size=14.5, color=MUTED, anchor="ra")
    txt(d, 624, 346, "Mac mini M4 Pro · llama.cpp :8081 + LAN 桥 :18081", size=15, color=MUTED)

    node(d, (606, 382, 1177, 498), "MiniCPM-V 4.7-1B Q4",
         sub_lines=["视觉判定 → 结构化 JSON"],
         color=BLUE, title_color=FG, sub_color=FG, title_size=21.5, sub_size=16.5,
         outline=BLUE_LINE, bar=BLUE, sub_dy=42)
    txt(d, 624, 464, "偶发结构化漂移 · qa 默认仍走 MAP", size=14.8, color=AMBER)

    node(d, (606, 514, 1177, 630), "MiniCPM-o 4.5 GGUF",
         sub_lines=["本地实时问答（dev）"], color=BLUE, title_color=FG, sub_color=FG,
         title_size=21.5, sub_size=16.5, outline=BLUE_LINE, bar=BLUE, sub_dy=42)
    txt(d, 624, 594, "隐私优先：理解 / 问答不进公网", size=14.8, color=MUTED)

    txt(d, 624, 656, "证据：data/lan_local_vlm_board.json（4.6 历史真机；chain ok）",
        size=13.8, color=MUTED)
    txt(d, 624, 680, "替代路径：privacy / offline 时显式切换，不冒充 qa 默认",
        size=13.8, color=MUTED)
    txt(d, 624, 714, "↓ 输出：V → 结构化 JSON ｜ Omni → 对话 / 语音播报",
        size=14.8, color=BLUE, bold=True)


def cloud_panel(d):
    x, y, w, h = 1235, 298, 631, 456
    rr(d, (x, y, x + w, y + h), radius=22, fill=CARD, outline=AMBER_LINE, width=2)
    rr(d, (1257, 314, 1263, 350), radius=3, fill=AMBER, outline=None)
    txt(d, 1275, 308, "③ 云端 MAP 层", size=22, color=AMBER, bold=True)
    txt(d, 1797, 316, "qa 默认 · 低延迟", size=14.5, color=MUTED, anchor="ra")
    txt(d, 1275, 346, "官方 MAP API · 松果 CAM 推荐路径", size=15, color=MUTED)

    node(d, (1257, 382, 1828, 498), "MiniCPM-V-4.7-1B（MAP API）",
         sub_lines=["同帧 3 目标判定 → 结构化 JSON"],
         color=AMBER, title_color=FG, sub_color=FG, title_size=21.5, sub_size=16.5,
         outline=AMBER_LINE, bar=AMBER, sub_dy=42)
    txt(d, 1275, 466, "3/3 成功 · p50 1.29s / max 1.62s", size=14.8, color=ACCENT, bold=True)

    node(d, (1257, 514, 1828, 630), "MiniCPM-o 5.5 Realtime",
         sub_lines=["语音自由问答 · 顺序多轮已验证"],
         color=AMBER, title_color=FG, sub_color=FG, title_size=21.5, sub_size=16.5,
         outline=AMBER_LINE, bar=AMBER, sub_dy=42)
    txt(d, 1275, 594, "VoxCPM2 TTS 播报（缓存 / 提示音兜底）", size=14.8, color=MUTED)

    txt(d, 1275, 656, "QA USB 近端打断已验证 ｜ 内置麦声学打断 2026-12-27 未通过",
        size=13.8, color=AMBER)
    txt(d, 1275, 680, "2026-12-24 起 4.5 Realtime 已 404 → 默认 5.5 Realtime",
        size=13.8, color=MUTED)
    txt(d, 1275, 714, "↓ 输出：V → 结构化 JSON ｜ Omni → 对话 / 语音播报",
        size=14.8, color=AMBER, bold=True)


def deterministic_lane(d):
    x, y, w, h = 54, 774, 1812, 232
    rr(d, (x, y, x + w, y + h), radius=22, fill=CARD, outline=(50, 108, 94), width=2)
    rr(d, (78, 788, 84, 816), radius=3, fill=ACCENT, outline=None)
    txt(d, 94, 784, "④ 确定性闭环 · 板端本地（不是模型生成）", size=21, color=ACCENT, bold=True)
    txt(d, 1470, 790, "模型输出必须驱动动作，而不是 API 连通测试",
        size=16.5, color=AMBER, bold=True, anchor="ra")

    # merge model outputs onto a collector bus (drawn behind the flow nodes)
    bus_y = 828
    d.line((P(899), P(754), P(899), P(bus_y)), fill=BLUE, width=P(2.8))
    d.line((P(1550), P(754), P(1550), P(bus_y)), fill=AMBER, width=P(2.8))
    arrow(d, [(899, 754), (899, bus_y - 2)], color=BLUE, width=2.8, head=8)
    arrow(d, [(1550, 754), (1550, bus_y - 2)], color=AMBER, width=2.8, head=8)
    d.line((P(1550), P(bus_y), P(173), P(bus_y)), fill=ACCENT, width=P(2.8))
    arrow(d, [(173, bus_y), (173, 842)], color=ACCENT, width=2.8, head=9)

    # main deterministic flow
    ny0, ny1 = 842, 930
    nodes = [
        (78, 190, "结构化判定", "JSON · risk / 置信度", FG, LINE),
        (294, 244, "状态机 · 跨帧宽限", "30 / 60 / 90s 宽限", FG, LINE),
        (564, 224, "风险分级", "safe / warn / danger / unknown", AMBER, AMBER_LINE),
        (814, 232, "分级动作", "屏幕 / 语音 / 推送", FG, LINE),
        (1072, 238, "SHA-256 事件链", "带图事件 · verify", ACCENT, LINE),
        (1336, 506, "管理台 / 手机 / 复盘", "同一入口看事件、证据与状态", FG, LINE),
    ]
    for i, (nx, nw, title, sub, col, ol) in enumerate(nodes):
        rr(d, (nx, ny0, nx + nw, ny1), radius=15, fill=NODE, outline=ol, width=1.8)
        if col != FG:
            rr(d, (nx, ny0 + 12, nx + 5, ny1 - 12), radius=2, fill=col, outline=None)
            tx = nx + 18
        else:
            tx = nx + 16
        txt(d, tx, ny0 + 13, title, size=18.5 if i < 5 else 19.5, color=col, bold=True)
        sub_size = 14.2 if i == 2 else 14.8
        txt(d, tx, ny0 + 52, sub, size=sub_size, color=MUTED)
        if i < len(nodes) - 1:
            arrow(d, [(nx + nw + 2, 886), (nodes[i + 1][0] - 3, 886)],
                  color=ACCENT, width=2.6, head=8)

    # bottom support strips
    py0, py1 = 946, 994
    rr(d, (78, py0, 600, py1), radius=14, fill=NODE, outline=LINE, width=1.5)
    txt(d, 96, 958, "本地菜谱 163 道 → 推荐 / 步骤 / 计时 / 任务栈", size=15.8, color=FG, bold=True)

    rr(d, (620, py0, 1150, py1), radius=14, fill=(34, 24, 25), outline=RED, width=1.6)
    txt(d, 638, 958, "失败 / 断网 → unknown + 转人工（不假报 safe）", size=15.8, color=RED, bold=True)

    rr(d, (1170, py0, 1842, py1), radius=14, fill=(17, 33, 40), outline=BLUE_LINE, width=1.5)
    txt(d, 1188, 960, "语音问答：SenseVoice → MiniCPM-o → 主屏对话 / 语音播报 → 返回进入前模式",
        size=14.6, color=BLUE)


def footer(d):
    txt(d, 54, 1016,
        "口径：不把本地 / 云端写成板上跑大模型；447MB 板端只跑小模型与确定性工程 ｜ 依据 docs/MODEL-CONTRIBUTION.md · docs/LOCAL-MODEL.md",
        size=14.2, color=MUTED)
    txt(d, 54, 1042,
        "可复算：data/map_latency.json（p50 1.29s / max 1.62s）· data/lan_local_vlm_board.json（4.6 历史）· data/board_offline_failure.json · data/board_prefilter_bench.json",
        size=13.2, color=DIM)
    txt(d, W - 54, 1042, "自动生成 · scripts/make_architecture_onepager.py",
        size=13.2, color=DIM, anchor="ra")


def main() -> int:
    canvas = gradient()
    d = ImageDraw.Draw(canvas)
    header(d, canvas)
    left_edge_panel(d)
    router_bar(d)
    local_panel(d)
    cloud_panel(d)
    deterministic_lane(d)
    footer(d)

    out = canvas.resize((W, H), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT)
    print(f"written: {OUT} ({out.size[0]}x{out.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())