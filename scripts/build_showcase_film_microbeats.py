#!/usr/bin/env python3
"""Build the 2026-12-29 ZaoLing showcase film — 32-micro-beat VXO-optimized cut.

Keeps the 12 original scene boundaries, adds s05d (小灵唤醒 + 记忆汇报 真板实拍),
and splits each scene into <=8s micro-beats with concise on-screen text (<=20 units),
per-beat visual focus, and the same honest boundaries (s05 uses the real
2026-12-30 danger/push/ack chain: 04a_danger_board.mp4 + 04b_danger_push.mp4 +
05_danger_ack.mp4; s07b/s07c use the real 2026-12-29
task-suspend/resume clip 07c_suspend_resume.mp4; s09a-c now use real derived
voice clips from raw phone recordings (10_voice_meal_memory /
10_voice_patrol_mode / 10_voice_recipe_switch) and s09d is a real board voice UI
still with honest boundary cards, so no MOTION MIMIC beats remain; 5 photo-hash
mismatches visible, built-in mic barge-in not passed, phone remote confirmation
not shipped, nutrition sample data ±30%).

Outputs (same paths as the 12-scene builder, final non-draft export):
  video/zaoling_showcase_20261230_final.mp4
  video/storyboard_showcase_contact_sheet_20261228.png
  data/showcase_film_20261228.json
  video/zaoling_showcase_20261228.zh.srt
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_showcase_film as base  # noqa: E402
import showcase_music  # noqa: E402

TTS_SERVICE = "http://127.0.0.1:8882"
TTS_VOICE = "zf_xiaoxiao"
TTS_SPEED = 1.10
TTS_MODEL = "zh-CN-XiaoxiaoNeural"
TTS_RUN_ID = "zaoling-microbeats-edge-zf-xiaoxiao-redesign-v22"
TTS_LINES = ROOT / ".vxo" / "tools" / "tts" / "lines_microbeats_zaoling.json"
TTS_DIR = ROOT / ".vxo" / "tools" / "tts" / TTS_RUN_ID
VO_LEAD = 0.06
REAL_AUDIO_EXTRA_SHIFT = 1.08  # user-voice parts: shot audio already 1.12x; cumulative pitch/formant shift ~1.21x
APP_VOICE_SHIFT = 1.0  # ZaoLing app/board replies stay original pitch/formant (no anonymization)
REAL_AUDIO_TARGET_LUFS = -18.0
BRAND_LOGO_GIF = base.BRAND / "zaoling-icon-animated.gif"
BRAND_LOGO_LOOP_FPS = 25  # GIF: 60 frames x 40ms = 2.4s, exported from board_app/icon.json
BRAND_LOGO_LOOP_S = 2.4
# Centered brand end-card hero: same center across s12a -> s12b so the animated
# board-sourced app icon keeps one continuous layout & animation clock.
BRAND_LOGO_OVERLAY = {
    "s12a": {"center": (960, 290), "size": 238, "pad": 15, "radius": 46, "halo": 64, "entry": True},
    "s12b": {"center": (960, 290), "size": 238, "pad": 15, "radius": 46, "halo": 64, "entry": False},
}

ASSETS = base.ASSETS
CLIPS = base.CLIPS
DATA = ROOT / "data"
OUT_MP4 = ROOT / "video" / "zaoling_showcase_20261230_final.mp4"
CONTACT_PNG = base.CONTACT_PNG
META_JSON = base.META_JSON
SRT_PATH = base.SRT_PATH
W, H, FPS = base.W, base.H, base.FPS
BG, CARD, CARD2, CARD3 = base.BG, base.CARD, base.CARD2, base.CARD3
FG, MUTED, DIM, ACCENT, AMBER, RED, LINE = base.FG, base.MUTED, base.DIM, base.ACCENT, base.AMBER, base.RED, base.LINE
BLUE = (109, 170, 255)
PURPLE = (178, 148, 255)
COOK = (245, 166, 90)


def A(name: str) -> Path:
    return ASSETS / name


def D(name: str) -> Path:
    return DATA / name


def V(name: str) -> Path:
    return ROOT / "video" / "shots" / name


N_BEATS = 31
TOTAL_S = 179.36


# ---------------------------------------------------------------------------
# Micro-beat specs: 31 beats, 179.36s total (12 scenes + s05d real-board voice/memory + s07b/s07c real task stack).
# s01a + s01b: full-bleed brand hook (title line read aloud, no 盯火 / 语音助理) -> three real-board capability cards with evidence photos.
# ---------------------------------------------------------------------------
BEATS = [
    {
        "id": "s01a", "parent": "s01_hook", "title": "片头 · 多功能厨房 Agent", "duration": 5.76,
        "role": "hook", "kicker": "厨房 Agent", "accent": ACCENT, "layout": "hook_hero",
        "headline": "多功能厨房 Agent\n巡检 · 烹饪 · 语音，三技能助理",
        "vo": "多功能厨房 Agent，巡检、烹饪、语音。三技能助理。",
        "tts_text": "多功能厨房 Agent，巡检、烹饪、语音。三技能助理",
        "subline": "安全巡检 · 烹饪教学 · 语音问答",
        "on_screen_text": "多功能厨房 Agent：巡检、烹饪、语音。三技能助理",
        "bg": A("kitchen_hero_nostand_20270101.png"), "images": [A("kitchen_hero_nostand_20270101.png")],
        "source_label": "真实厨房 · 2026-12-27",
        "footer": "真实厨房实拍 · 电磁炉也能用 · 语音问完自动回原模式",
        "mimic": False, "material": "real kitchen still, edge-to-edge hero treatment + bold editorial typography (no framed card)",
        "takeaway": "灶灵是多功能厨房 Agent（三技能助理）：巡检（安全巡检）、烹饪（烹饪教学）、语音（语音问答）；电磁炉也能用",
        "notes": "v21f 修订：真实厨房照全幅右侧 + 左侧暗场渐变 + 超大两行标题「多功能厨房 / Agent」+ 标题行「巡检 · 烹饪 · 语音，三技能助理」（巡检/烹饪/语音为一组，停顿后接三技能助理）；口播用句号在「语音」后制造 0.58s 明显停顿「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」(5.64s, 5.76s 拍内收尾)，电磁炉同样适用",
    },
    {
        "id": "s01b", "parent": "s01_hook", "title": "片头 · 三样本事，各管一件事", "duration": 5.9,
        "role": "context", "kicker": "三个本事", "accent": ACCENT, "layout": "skills_rail",
        "headline": "三样本事，\n各管一件事",
        "vo": "巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。",
        "tts_text": "巡检看安全，烹饪管一餐；语音随时问，问完就回原模式",
        "on_screen_text": "三样本事：巡检看安全 · 烹饪管一餐 · 语音随时问",
        "bg": A("kitchen_hero_nostand_20270101.png"),
        "images": [A("board_patrol_safe_20261229.jpg"), A("board_cook_walnut_raw_20270101.jpg"),
                   A("board_voice_memory_20261229.jpg")],
        "source_label": "真板实拍 · 巡检 / 烹饪 / 语音",
        "footer": "真实板端画面 · 电磁炉也能用 · 语音问完自动回原模式",
        "mimic": False, "material": "3 real board screenshots (patrol safe screen, walnut cooking board, voice memory board) as card evidence photos; no repeated kitchen hero frame",
        "takeaway": "三样本事各管一件事：巡检看安全，烹饪管一餐，语音随时问；语音问完自动回原模式，电磁炉也能用",
        "notes": "v21c 修订：三张纵向真板证据卡（巡检安全屏 / 琥珀核桃仁 / 语音记忆界面），动作大字「看安全 / 管一餐 / 随时问」；左栏与巡检卡统一用电磁炉也成立的「巡检看安全 / 灶台没关、线太乱」；口播 5.69s 落在 5.9s 内",
    },
    {
        "id": "s02b", "parent": "s02_overview", "title": "总览 · 管理台 / 补食材 / 远程运维", "duration": 7.6,
        "role": "proof", "kicker": "live 页面", "accent": ACCENT, "layout": "ops_quad",
        "headline": "管理台 · 补食材\n远程运维",
        "vo": "手机拍照补食材；远程运维省电刷新，能随时关闭，五分钟没操作也能自动关闭。",
        "on_screen_text": "管理台 / 手机补拍（capture=补食材）/ 远程控制（control=运维模式）",
        "bg": A("live_admin_home_wide_20261228.png"),
        "images": [A("live_admin_home_wide_20261228.png"), A("live_capture_explainer_20270101.png"),
                   A("live_remote_dual_20270101.png"), A("live_ingredients_mosaic_20261228.png")],
        "image_labels": ["管理台 · 一个入口", "手机补拍 · 补食材（capture）", "远程控制（control）· 运维模式", "真实食材照片"],
        "image_captions": ["今日看板 / 记录 / 食材本 / 远程控制", "拍冰箱 / 橱柜 → 传回灶灵 → 记进食材本",
                           "管理台「远程控制」Tab + 手机 /control 同套", "板端实拍冰箱 / 冻柜，真实食材非摆拍"],
        "source_label": "2026-12-28 live 截图 · 管理台 / 手机 / 真实食材",
        "subline": "capture = 补食材：拍冰箱 / 橱柜 → 记进食材本\ncontrol = 远程运维：管理台 Tab + 手机同套\n省电刷新：关闭仅 5 秒心跳，0 截屏 / 0 轮询\n可随时关闭 · 5 分钟没操作也能自动关闭",
        "left_chips": [("仅私网可用", ACCENT), ("点画面即点板端", ACCENT), ("远程不能确认在场", AMBER)],
        "footer": "管理台一个入口 · 手机补拍 = 补食材（capture）· 远程控制 = 运维模式（control）：省电刷新 / 5 分钟无操作自动关 / 可手关 · 真实食材同链路",
        "mimic": False, "material": "2026-12-28 live admin console / admin remote-control tab / phone capture / phone control screenshots + real ingredient photos; capture and remote tiles are composite explainers of real screenshots",
        "takeaway": "管理台是一个入口：capture 是手机补食材，control 是运维模式远程控制；省电刷新、5 分钟无操作自动关、可随时手关",
        "notes": "2x2 运维总览：管理台今日看板；手机补拍=补食材（live_capture_mobile 上半屏 + 真实鸡蛋照片合成）；远程控制=运维模式（管理台远程控制 Tab 全页 + 手机 /control 开启态合成，含省电刷新/自动关闭文案）；真实食材照片 mosaic。左文说明 capture/control 与省电刷新、5 分钟闲置自动关、可手关，chips 标注仅私网/点画面即点板端/远程≠确认在场。",
    },
    {
        "id": "s03a", "parent": "s03_patrol_auto", "title": "自动巡检 · 只看当前视野（真板实拍）", "duration": 7.0,
        "role": "proof", "kicker": "巡检 · 自动", "accent": AMBER, "layout": "board_video_bottom",
        "headline": "自动巡检：\n只看当前视野", "vo": "用户：自动巡检 → 小灵：好，马上开始巡检。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "用户说「自动巡检」→ 小灵：「好，马上开始巡检」",
        "bg": A("board_patrol_safe_20261229.jpg"), "images": [A("board_patrol_safe_20261229.jpg")],
        "video": V("02.mp4"), "video_start": 0.75, "real_audio": True,
        "audio_parts": [
            {"start": 0.75, "end": 1.95, "extra_shift": APP_VOICE_SHIFT, "speaker": "ambient"},
            {"start": 1.95, "end": 3.35, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 12.0, "end": 14.3, "extra_shift": APP_VOICE_SHIFT, "speaker": "ambient"},
            {"start": 5.70, "end": 7.80, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板原声：用户「自动巡检」→ 小灵「好，马上开始巡检」",
        "sidecards": [("灶台", "[OK] 未见厨房安全隐患", ACCENT), ("水槽", "[OK] 未见厨房安全隐患", ACCENT), ("人在场", "[OK] 未见厨房安全隐患", ACCENT)],
        "source_label": "真板巡检屏实拍原声 · 2026-12-29",
        "footer": "真板实拍原声：用户说「自动巡检」→ 小灵「好，马上开始巡检」；同帧三目标逐条 [OK]（用户语音已匿名化；小灵回答保留原声）",
        "mimic": False, "material": "real board patrol clip with voice interaction (2026-12-29, 0.75-7.75s: user says 自动巡检 -> ZaoLing replies 好，马上开始巡检; user voice anonymized ~1.21x, app reply original pitch) + all-OK status cards",
        "takeaway": "说「自动巡检」→ 小灵马上开始巡检，同帧三目标逐条 [OK]", "notes": "真板巡检屏原声：源 02.mp4 0.75–7.75s；用户「自动巡检」源 1.95–3.35s（源片 1.12x + 成片 1.08x，累计 ~1.21x）；小灵「好，马上开始巡检」源 5.70–7.80s（原调 1.0x）；省略源 4.9–5.6s 笑声，用同片 12.0–14.3s 干净环境底补 2.3s 静音（原 7.95–10.25s 含家人聊天声已弃用）；三目标 [OK] 卡",
    },
    {
        "id": "s03b", "parent": "s03_patrol_auto", "title": "自动巡检 · 模型判断 → 状态机决策", "duration": 3.4,
        "role": "proof", "kicker": "巡检 · 自动", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "模型判断 →\n状态机决策", "vo": "模型给判断，状态机做决定；",
        "on_screen_text": "模型判断 → 状态机决策",
        "bg": A("board_patrol_safe_20261229.jpg"), "images": [A("board_patrol_safe_20261229.jpg")],
        "video": V("02.mp4"), "video_start": 7.75,
        "subline": "真板实拍：自动巡检刷新，三项仍全 [OK]",
        "sidecards": [("MiniCPM", "结构化判断", AMBER), ("状态机", "跨帧 + 确定性规则", ACCENT)],
        "source_label": "真板巡检屏实拍 + 流程标注",
        "footer": "真板实拍：20:47 刷新三项 [OK]；模型给判断，确定性状态机做决定",
        "mimic": False, "material": "real board patrol clip continuation + labeled model/state cards",
        "takeaway": "MiniCPM 给结构化判断，状态机做决定", "notes": "真板实拍续段 + 两卡流程标注",
    },
    {
        "id": "s03c", "parent": "s03_patrol_auto", "title": "自动巡检 · unknown 不假报 safe", "duration": 4.6,
        "role": "proof", "kicker": "巡检 · 自动", "accent": AMBER, "layout": "board_video_bottom",
        "headline": "看不清 → unknown，\n不假报 safe", "vo": "看不清就报 unknown，不假报 safe。",
        "on_screen_text": "看不清 → unknown，不假报 safe",
        "bg": A("board_patrol_safe_20261229.jpg"), "images": [A("board_patrol_safe_20261229.jpg")],
        "video": V("02.mp4"), "video_start": 10.75,
        "subline": "真板实拍：当前帧三项 [OK]；看不到时不硬猜",
        "sidecards": [("unknown", "看不清 / 遮挡时如实上报", AMBER), ("当前巡检", "三项 [OK] 不等于永远安全", ACCENT)],
        "source_label": "真板巡检屏实拍 + 边界说明",
        "footer": "真板实拍：当前三项 [OK]；看不清仍报 unknown，低光可休眠省电",
        "mimic": False, "material": "real board patrol clip continuation + unknown boundary cards",
        "takeaway": "unknown 不假报 safe，低光可休眠", "notes": "真板实拍续段 + unknown/当前 [OK] 边界卡",
    },
    {
        "id": "s04a", "parent": "s04_patrol_manual", "title": "手动巡检 · 真板原声：手动巡检 → 手机补拍", "duration": 6.5,
        "role": "proof", "kicker": "巡检 · 手动", "accent": AMBER, "layout": "board_video_bottom",
        "headline": "说「手动巡检」→\n手机多图补拍", "vo": "用户：手动巡检 → 灶灵：请用手机拍灶台和水槽，拍完点完成巡检。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "说「手动巡检」→ 手机拍灶台和水槽，拍完点完成巡检",
        "bg": A("live_capture_mobile_20261228.png"), "images": [A("live_capture_mobile_20261228.png")],
        "video": V("10_manual_patrol_voice.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 1.3, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 1.3, "end": 6.5, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板实拍原声：用户「手动巡检」→ 小灵「请用手机拍灶台和水槽，拍完点完成巡检」",
        "sidecards": [("说「手动巡检」", "真板进入补拍流程", AMBER), ("手机拍灶台 / 水槽", "一次选多张，逐张分析", ACCENT), ("点「完成巡检」", "合并成 1 份巡检报告", ACCENT)],
        "source_label": "真板实拍原声 · 手动巡检 · 2026-12-30",
        "footer": "真板实拍原声：用户说「手动巡检」（已匿名化）→ 小灵「请用手机拍灶台和水槽，拍完点完成巡检」；小灵回答保留原声",
        "mimic": False, "material": "real board manual-patrol clip (2026-12-30, human voice 手动巡检 -> board reply 请用手机拍灶台和水槽，拍完点完成巡检; user voice anonymized ~1.21x cumulative, board reply original pitch 1.0x) + capture cards",
        "takeaway": "说「手动巡检」→ 小灵指引手机拍灶台和水槽，拍完点完成巡检", "notes": "10_manual_patrol_voice.mp4：源 223344 36.2–37.5s 用户「手动巡检」（源片 1.12x + 成片 1.08x）+ 41.65–46.85s 小灵原声（原调 1.0x）；真板屏裁切 1920×1080",
    },
    {
        "id": "s04b", "parent": "s04_patrol_manual", "title": "手动巡检 · 真机原声：逐张分析 → 告警消息", "duration": 5.15,
        "role": "proof", "kicker": "巡检 · 手动", "accent": AMBER, "layout": "phone_video_sidecards",
        "headline": "逐张分析 →\n合并 1 份报告", "vo": "所用到的各个图里面，出现问题的图，这就是手动巡检。（用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "逐张分析 → 合并 1 份报告",
        "bg": A("live_capture_list_wide_20261228.png"), "images": [A("live_capture_list_wide_20261228.png")],
        "video": V("09_manual_patrol_merge.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.75, "end": 4.5, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 6.0, "end": 7.4, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "subline": "真机实拍原声：多张补拍逐张分析 → 出现问题的图 → 手机收到真实飞书告警",
        "sidecards": [("逐张分析", "灶台 / 水槽多个点位", AMBER), ("出现问题的图", "水槽区电源靠近水槽", RED), ("合并 1 份报告", "手机收到真实飞书推送", ACCENT)],
        "source_label": "真实手机飞书巡检告警实拍原声 · 2026-12-30",
        "footer": "真机实拍原声：手动巡检分析后推送到手机的告警消息——水槽区电源靠近水槽；用户讲解已匿名化",
        "mimic": False, "material": "real phone Feishu manual-patrol alert clip (2026-12-30, screen crop, no face/hand; user narration anonymized ~1.21x cumulative) + merge cards",
        "takeaway": "多张补拍逐张分析：出现问题的图合并成一份报告并推送到手机", "notes": "09_manual_patrol_merge.mp4：0.75–4.5s + 6.0–7.4s 用户讲解（源片已 1.12x，成片再 1.08x，累计 ~1.21x）；画面为真实手机飞书告警消息",
    },
    {
        "id": "s04c", "parent": "s04_patrol_manual", "title": "手动巡检 · 巡检补拍 / 补充食材隔离", "duration": 4.1,
        "role": "proof", "kicker": "巡检 · 手动", "accent": ACCENT, "layout": "isolation",
        "headline": "巡检补拍 / 补充食材：\n场景隔离", "vo": "补图页把巡检补拍和补充食材分开。",
        "on_screen_text": "巡检补拍 / 补充食材：场景隔离",
        "bg": A("live_capture_list_wide_20261228.png"),
        "images": [A("live_capture_list_wide_20261228.png"), A("live_control_wide_20261228.png")],
        "source_label": "真实 /capture + /control live",
        "footer": "/capture 两类场景隔离；/control 仅远程查看与控制",
        "mimic": False, "material": "live capture list + control screenshots + isolation cards",
        "takeaway": "巡检补拍与补充食材严格隔离，不混事件", "notes": "两行场景隔离卡 + 真实页面缩略图",
    },
    {
        "id": "s05a", "parent": "s05_patrol_loop", "title": "巡检闭环 · 离开厨房 + 真板危险告警", "duration": 3.1,
        "role": "proof", "kicker": "巡检 · 闭环", "accent": RED, "layout": "board_video_bottom",
        "headline": "离开厨房 + 无人\n→ 危险（danger）红屏", "vo": "用户：好，现在离开厨房模式。灶台还热的话……15 秒内没看到人回来，我就升级告警并喊你。（用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "离开厨房 + 画面无人 → danger 红屏",
        "bg": A("board_danger_dryburn_20261230.jpg"), "images": [A("board_danger_dryburn_20261230.jpg")],
        "video": V("04a_danger_board.mp4"), "video_start": 2.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 2.10, "source": "video/shots/audio/10_danger_voice.m4a", "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 5.20, "end": 5.82, "source": "video/shots/05_danger_ack.mp4", "extra_shift": 1.0, "speaker": "ambient"},
            {"start": 2.72, "end": 3.10, "source": "video/shots/audio/10_danger_voice.m4a", "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "subline": "真板实拍 + 用户原声讲解：离开厨房且画面无人 → 危险（danger）红屏",
        "sidecards": [("离开厨房", "真实板端模式", AMBER), ("危险 danger", "灶台锅具干烧风险", RED), ("语音提醒", "板端 voice_callout 记录", ACCENT)],
        "source_label": "真板危险红屏实拍 + 用户原声讲解 · 2026-12-30",
        "footer": "真板实拍：离开厨房 / 画面无人 → danger 红屏；真实讲解原声（用户语音已匿名化）：灶台还热的话，15 秒内没看到人回来就升级告警并喊你；手机录音未清晰拾取板端喊话",
        "mimic": False, "material": "real board danger clip (2026-12-30, true danger red screen) + anonymized real user narration explaining 15s escalation from raw 222659 (user voice ~1.21x cumulative); v7: family-member chatter gap in 10_danger_voice.m4a 2.10–2.72s removed and replaced with clean room tone from 05_danger_ack.mp4 5.20–5.82s",
        "takeaway": "离开厨房且无人时，真板发 danger 红屏；灶台还热且 15 秒无人就升级告警喊你", "notes": "04a_danger_board.mp4 2.0s 起；10_danger_voice.m4a 0–2.10s + 2.72–3.10s（源 222659 用户讲解，1.12x + 1.08x，累计 ~1.21x）；2.10–2.72s 原为同片其他家人聊天声（源 222659 约 4.95–5.52s），v7 替换为 05_danger_ack.mp4 5.20–5.82s 干净环境底噪（0.62s）",
    },
    {
        "id": "s05b", "parent": "s05_patrol_loop", "title": "巡检闭环 · 危险告警同步真飞书推送", "duration": 3.8,
        "role": "proof", "kicker": "巡检 · 闭环", "accent": RED, "layout": "phone_video_sidecards",
        "headline": "板端 danger\n→ 真飞书推送", "vo": "15 秒内没看到人回来，我就升级告警并喊你。板端危险告警同步推到手机：位置、隐患和现场截图。（用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "板端 danger → 真飞书推送",
        "bg": A("board_danger_dryburn_20261230.jpg"), "images": [A("board_danger_dryburn_20261230.jpg")],
        "video": V("04b_danger_push.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 3.1, "end": 6.9, "source": "video/shots/audio/10_danger_voice.m4a", "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "sidecards": [("真实飞书推送", "位置 / danger 隐患 / 现场图", RED), ("单向通知", "仅通知，不含远程确认", AMBER)],
        "source_label": "真实手机飞书 danger 消息实拍 + 用户原声讲解 · 2026-12-30",
        "footer": "真机实拍原声：用户讲解 15 秒升级规则；danger 告警同步到手机（位置 / 隐患 / 置信度 / 现场图 / 10:19 PM）；只拍单向通知",
        "mimic": False, "material": "real phone Feishu danger push clip (2026-12-30, phone screen crop, no hand/avatar/token) + anonymized real user narration from raw 222659 (user voice ~1.21x cumulative)",
        "takeaway": "板端 danger 告警同步推送手机：位置、隐患、置信度、现场截图", "notes": "04b_danger_push.mp4 + 10_danger_voice.m4a 3.1–6.9s（源 222659 5.95–9.75s，用户讲解）；手机屏裁切无手 / 无头像 / 无 token",
    },
    {
        "id": "s05c", "parent": "s05_patrol_loop", "title": "巡检闭环 · 设备旁语音确认（仅画面），手机远程确认未上线", "duration": 6.3,
        "role": "proof", "kicker": "巡检 · 闭环", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "设备旁「确认在场」\n90 秒内降级", "vo": "真板实拍画面：danger 红屏 → 已确认在场（90 秒内有效）；用户确认语音已从成片移除，仅保留干净环境声；手机远程确认未上线。（本拍无小灵语音回答）", "tts_text": None,
        "on_screen_text": "danger 红屏 → 确认在场 → 90s 内降级",
        "bg": A("board_danger_ack_voice_20261230.jpg"), "images": [A("board_danger_ack_voice_20261230.jpg")],
        "video": V("05_danger_ack.mp4"), "video_start": 0.0, "video_segments": [[3.7, 5.2], [7.0, 11.8]], "real_audio": True,
        "audio_parts": [
            {"start": 5.2, "end": 6.7, "extra_shift": 1.0, "speaker": "ambient"},
            {"start": 7.0, "end": 11.8, "extra_shift": 1.0, "speaker": "ambient"},
        ],
        "subline": "真板实拍画面：danger 红屏 → 确认在场 → 已确认在场（90s 内有效）；用户语音已移除，仅保留环境声",
        "sidecards": [("板端语音确认", "audit feedback.source=voice · 90s 内降级", ACCENT), ("手机远程确认", "规划中 · 未上线", AMBER), ("手机 /control", "仅远程查看与控制", BLUE)],
        "source_label": "真板巡检屏实拍画面 + 环境声 · 2026-12-30",
        "footer": "真板实拍画面：danger 红屏 → 已确认在场（90s 内有效）；用户确认语音已从成片移除（仅保留干净环境声）；手机远程确认未上线",
        "mimic": False, "material": "real board danger→ack visual clip (2026-12-30, board audit feedback.source=voice; danger red screen → 已确认在场 green); user voice-ack audio removed from film (privacy + duplicate repeat), only clean room tone 5.2–6.7s + 7.0–11.8s; no app voice",
        "takeaway": "设备旁语音确认 90s 内降级（成片仅保留画面与环境声）；手机远程确认未上线", "notes": "05_danger_ack.mp4 画面取 3.7–5.2s（danger 红屏）+ 7.0–11.8s（绿框 已确认在场 90s 内有效）；音频不用 3.7–5.2s 用户「确认在场」两次语音（已从成片移除），改用 5.2–6.7s 干净环境底噪 + 7.0–11.8s 环境声，共 6.3s",
    },
    {
        "id": "s05d", "parent": "s05_voice_report", "title": "语音 · 小灵唤醒 + 记忆汇报（真板实拍）", "duration": 7.4,
        "role": "proof", "kicker": "语音 · 记忆", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "小灵唤醒\n→ 厨房语音汇报", "vo": "灶灵：今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦。用户：好的，谢谢你。（小灵回答保留原声；用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "小灵唤醒 → 今天厨房怎么样 → 家里一切正常，灶台电线有点乱",
        "bg": A("board_voice_memory_20261229.jpg"), "images": [A("board_voice_memory_20261229.jpg")],
        "video": V("03.mp4"), "video_start": 16.5, "real_audio": True,
        "audio_parts": [
            {"start": 16.5, "end": 21.5, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
            {"start": 21.5, "end": 23.9, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "subline": "真板实拍原声：小灵回答保留原声；用户致谢已匿名化",
        "sidecards": [("小灵唤醒", "语音模式 · 真板实拍", ACCENT), ("问厨房怎么样", "自由问答 · 带当前上下文", BLUE), ("记忆 / 上下文", "最近话题 · 食材 16 样", AMBER)],
        "source_label": "真板语音模式实拍原声 · 2026-12-29",
        "footer": "真板实拍原声：小灵回答「今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦」保留原声；用户「好的，谢谢你」已匿名化；最近话题：食材 16 样",
        "mimic": False, "material": "real board voice mode clip (2026-12-29, answer + recent-topic memory + user thanks) + status cards; ZaoLing app answer kept at original pitch/formant (no shift); only the user thanks segment is pitch/formant anonymized (cumulative ~1.21x)",
        "takeaway": "小灵唤醒后语音汇报厨房状态，并带最近话题上下文", "notes": "03.mp4 取 16.5–23.9s：16.5–21.5s 小灵回答保留原声不变调；21.5–23.9s 用户「好的，谢谢你」按源片 1.12x 再追加 1.08x（累计 ~1.21x）；不再用 TTS 覆盖",
    },
    {
        "id": "s06a", "parent": "s06_cook_pool", "title": "烹饪 · 三源汇成食材池", "duration": 7.3,
        "role": "proof", "kicker": "烹饪 · 食材池", "accent": COOK, "layout": "cook_pool",
        "headline": "三源汇池：\n台面 / 补图 / 随口说", "vo": "烹饪不是甩菜谱：拍台面、手机补图、随口说，三源汇成一个食材池；",
        "on_screen_text": "三源汇池：台面 / 补图 / 随口说",
        "bg": A("console_pool_20261227.png"), "images": [A("console_pool_20261227.png")],
        "source_label": "真实管理台食材池 · 2026-12-27",
        "footer": "拍台面 / 手机补图 / 随口说，三源汇成一个食材池",
        "mimic": False, "material": "real admin pantry screenshot + source flow",
        "takeaway": "拍台面、手机补图、随口说汇成一个食材池", "notes": "3 个来源标签汇入食材池",
    },
    {
        "id": "s06b", "parent": "s06_cook_pool", "title": "烹饪 · 真板原声：先看推荐 → 报出能做的菜", "duration": 6.2,
        "role": "proof", "kicker": "烹饪 · 推荐", "accent": COOK, "layout": "board_video_bottom",
        "headline": "先看推荐 →\n小灵报出能做的菜", "vo": "用户：小宁，先看推荐 → 灶灵：可以做琥珀核桃仁、醋溜白菜、玉米炒虾仁。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "先看推荐 → 小灵报出今天能做的菜",
        "bg": A("console_recommend_20261227.png"), "images": [A("console_recommend_20261227.png"), A("live_ingredient_cabbage_20261228.png")],
        "video": V("10_cook_recommend.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 1.4, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 1.4, "end": 6.2, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板实拍原声：推荐 1/4 琥珀核桃仁；163 道本地菜谱入池，缺什么明说",
        "sidecards": [("推荐 1/4", "琥珀核桃仁 · 约15分钟", COOK), ("食材齐", "17 样在池 · 可直接做", ACCENT), ("换菜 / 改食材", "说菜名，或换一道", AMBER)],
        "source_label": "真板实拍原声 · 推荐页 1/4 · 2026-12-29",
        "footer": "真板实拍原声：用户「先看推荐」→ 小灵「可以做琥珀核桃仁、醋溜白菜、玉米炒虾仁」；163 道本地菜谱入池；用户语音已匿名化，小灵回答保留原声",
        "mimic": False, "material": "real board recipe-recommendation clip (2026-12-29, human voice 先看推荐 -> board reply 可以做琥珀核桃仁、醋溜白菜、玉米炒虾仁; user voice anonymized ~1.21x cumulative, board reply original pitch 1.0x); recommendation page 1/4 琥珀核桃仁",
        "takeaway": "先核对食材，再用语音看推荐；小灵报出能做的菜并接换菜/改食材", "notes": "10_cook_recommend.mp4：源 234535 3.0–4.4s 用户「先看推荐」+ 9.4–14.2s 小灵推荐（原调 1.0x）；真板推荐页裁切 1920×1080",
    },
    {
        "id": "s07a", "parent": "s07_cook_teach", "title": "烹饪 · 真板原声：分步教学 + 计时暂停提醒", "duration": 7.5,
        "role": "proof", "kicker": "烹饪 · 教学", "accent": COOK, "layout": "board_video_bottom",
        "headline": "分步教学 + 计时提醒；\n看不清报 unknown", "vo": "用户：暂停一下 → 灶灵：好，本步计时先暂停，还剩约 9 分 33 秒，回来说继续计时接着走。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "分步教学 + 计时提醒；看不清报 unknown",
        "bg": A("board_done_hero_20261227.png"), "images": [A("board_done_hero_20261227.png")],
        "video": V("10_cook_timer_voice.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 0.85, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 0.85, "end": 1.3, "extra_shift": 1.0, "speaker": "ambient"},
            {"start": 1.3, "end": 7.5, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板实拍原声：用户「暂停一下」→ 小灵「本步计时先暂停，还剩约9分33秒，回来说继续计时接着走」",
        "sidecards": [("说「暂停一下」", "本步计时先暂停", AMBER), ("还剩约 9分33秒", "时间保留 · 回来接着走", COOK), ("看不清", "仍报 unknown，不假报 safe", ACCENT)],
        "source_label": "真板实拍原声 · 计时暂停 · 2026-12-29",
        "footer": "真板实拍原声：暂停一下 → 本步计时先暂停，还剩约9分33秒，回来说继续计时接着走；分步教学 + 计时提醒，看不清仍报 unknown",
        "mimic": False, "material": "real board step-timer clip (2026-12-29, human voice 暂停一下 -> board reply 本步计时先暂停，还剩约9分33秒，回来说继续计时接着走; user voice anonymized ~1.21x cumulative, board reply original pitch 1.0x)",
        "takeaway": "分步教学 + 计时提醒：暂停一下保留剩余时间，回来继续接着走；看不清报 unknown", "notes": "10_cook_timer_voice.mp4：源 234535 68.1–68.95s 用户「暂停一下」+ 72.0–78.2s 小灵应答（原调 1.0x）；板端屏裁切 1920×1080",
    },
    {
        "id": "s07b", "parent": "s07_cook_teach", "title": "烹饪 · 先停一下，真板立即挂起原步骤", "duration": 8.0,
        "role": "complication", "kicker": "烹饪 · 任务栈", "accent": AMBER, "layout": "board_video_bottom",
        "headline": "先停一下 →\n真板挂起原步骤", "vo": "用户：先停一下 → 灶灵：已挂起玉米炒虾仁第 1/5 步。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "先停一下 → 挂起；保留玉米炒虾仁第 1/5 步",
        "bg": A("board_suspend_20261229.jpg"), "images": [A("board_suspend_20261229.jpg")],
        "video": V("07c_suspend_resume.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 1.25, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 1.25, "end": 8.0, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板实拍原声：真人说先停一下 → 顶部 ⏸ 挂起 1 项 · 回来继续；小灵应答保留原声",
        "sidecards": [("先停一下", "真人语音 → 立即挂起", AMBER), ("⏸ 挂起 1 项", "玉米炒虾仁 · 第 1/5 步", AMBER), ("回来继续", "任务栈保留原步骤", ACCENT)],
        "source_label": "真板实拍原声 · 任务挂起 · 2026-12-29",
        "footer": "真板实拍原声 2026-12-29：真人说先停一下（已匿名化）→ 顶部 ⏸ 挂起 1 项 · 回来继续；小灵应答保留原声；保留玉米炒虾仁第 1/5 步",
        "mimic": False, "material": "real board task-suspend clip (2026-12-29, human voice 先停一下 + board reply + suspended badge/step retained); user command only is pitch/formant anonymized (~1.21x cumulative); ZaoLing board reply kept at original pitch/formant",
        "takeaway": "真板实拍任务挂起：保留原步骤与任务栈", "notes": "07c_suspend_resume.mp4 前 8.0s：0–1.25s 真人「先停一下」匿名化（源片 1.12x + 1.08x，累计 ~1.21x）；1.25–8.0s 含小灵应答，保留原声不变调；短旁白在 1.15s 插入",
    },
    {
        "id": "s07c", "parent": "s07_cook_teach", "title": "烹饪 · 回来继续，原步骤和计时接着走", "duration": 8.0,
        "role": "payoff", "kicker": "烹饪 · 任务栈", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "回来继续 →\n原步骤和计时接着走", "vo": "用户：回来继续 → 恢复第 1/5 步，计时 10:00 → 9:41。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "回来继续 → 第 1/5 步 · 计时 10:00",
        "bg": A("board_resumed_20261229.jpg"), "images": [A("board_resumed_20261229.jpg")],
        "video": V("07c_suspend_resume.mp4"), "video_start": 8.0, "real_audio": True,
        "audio_parts": [
            {"start": 8.0, "end": 9.4, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 9.4, "end": 16.0, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板实拍原声：已恢复挂起任务 · 玉米炒虾仁 第 1/5 步 · 计时重新 10:00；小灵应答保留原声",
        "sidecards": [("回来继续", "真人语音 → 立即恢复", ACCENT), ("第 1/5 步", "玉米炒虾仁 · 不丢进度", COOK), ("计时 10:00", "重计 10 分钟 → 9:41 继续走", AMBER)],
        "source_label": "真板实拍原声 · 任务恢复 · 2026-12-29",
        "footer": "真板实拍原声 2026-12-29：用户说回来继续（已匿名化）→ 自动恢复第 1/5 步；小灵应答保留原声；计时按现在重计 10 分钟（随后 9:41 继续倒数）",
        "mimic": False, "material": "real board task-resume clip (2026-12-29, human voice 回来继续 + board reply + restored step 1/5 and restarted timer 10:00 → 9:41); user command only is pitch/formant anonymized (~1.21x cumulative); ZaoLing board reply kept at original pitch/formant",
        "takeaway": "真板实拍任务恢复：回到原步骤，计时重新走", "notes": "07c_suspend_resume.mp4 后 8.0s：8.0–9.4s 真人「回来继续」匿名化（源片 1.12x + 1.08x，累计 ~1.21x）；9.4–16.0s 含小灵应答，保留原声不变调；短旁白在 1.15s 插入",
    },
    {
        "id": "s08a", "parent": "s08_cook_home", "title": "烹饪 · 家庭档案 / 忌口 / 份量", "duration": 5.2,
        "role": "proof", "kicker": "烹饪 · 家庭", "accent": COOK, "layout": "nutrition_sidecards",
        "headline": "家庭档案 /\n忌口 / 份量", "vo": "它还会记住你家：家庭档案、忌口和份量；",
        "on_screen_text": "家庭档案 / 忌口 / 份量",
        "bg": D("board_nutrition_ui_live_20270101.png"), "images": [D("board_nutrition_ui_live_20270101.png")],
        "image_label": "板端 UI 渲染 · 营养示例数据",
        "sidecards": [("家庭档案", "家庭成员的饮食设置", COOK), ("忌口", "不吃的食材与偏好", COOK), ("份量", "按家庭人数做份量", COOK)],
        "source_label": "当前板端 UI 渲染（营养示例数据）+ 真板台面帧",
        "footer": "家庭设置：家庭档案 / 忌口 / 份量",
        "mimic": False, "material": "current KitchenUI nutrition page rendered locally with real board-camera W2 frame in the live countertop pane (sample data, 1 preset meal) + family capability cards",
        "takeaway": "家庭档案、忌口、份量都能记住", "notes": "当前 KitchenUI 渲染营养页：实时台面用 W2 真板相机帧 w2_feiteng_zhengqi_06.jpg，营养条为预置 1 顿示例数据；+ 3 家庭设置卡",
    },
    {
        "id": "s08b", "parent": "s08_cook_home", "title": "烹饪 · 只记确认餐次，营养粗估 ±30%", "duration": 7.3,
        "role": "proof", "kicker": "烹饪 · 营养", "accent": COOK, "layout": "nutrition_sidecards",
        "headline": "只记确认餐次；\n营养粗估 ±30%", "vo": "确认吃掉哪一顿，才记一顿，粗估营养并推荐下一顿缺什么；",
        "on_screen_text": "只记确认餐次；营养粗估 ±30%",
        "bg": D("board_nutrition_ui_live_20270101.png"), "images": [D("board_nutrition_ui_live_20270101.png")],
        "image_label": "板端 UI 渲染 · 营养示例数据",
        "sidecards": [("只记确认餐次", "没确认就不记账", ACCENT), ("±30% 粗估", "非医疗建议", AMBER), ("推荐下一顿", "粗估缺什么，再给建议", COOK)],
        "source_label": "当前板端 UI 渲染（营养示例数据）+ 真板台面帧",
        "footer": "只记确认餐次；粗估 ±30%、非医疗建议",
        "mimic": False, "material": "current KitchenUI nutrition page rendered locally with real board-camera W2 frame in the live countertop pane (sample data, 1 preset meal) + boundary cards",
        "takeaway": "只记确认餐次，营养粗估 ±30% 非医疗", "notes": "当前 KitchenUI 渲染营养页：实时台面用 W2 真板相机帧 w2_feiteng_zhengqi_06.jpg，营养条为预置 1 顿示例数据；+ 确认餐次/±30% 边界卡",
    },
    {
        "id": "s08c", "parent": "s08_cook_home", "title": "烹饪 · 说错能改、能删，不编造", "duration": 3.5,
        "role": "proof", "kicker": "烹饪 · 记忆", "accent": COOK, "layout": "nutrition_sidecards",
        "headline": "说错能改、能删，\n不编造", "vo": "说错了能改、能删，不编造。",
        "on_screen_text": "说错能改、能删，不编造",
        "bg": D("board_nutrition_ui_live_20270101.png"), "images": [D("board_nutrition_ui_live_20270101.png")],
        "image_label": "板端 UI 渲染 · 营养示例数据",
        "sidecards": [("能改", "记录错了可以修改", ACCENT), ("能删", "不保留错误记录", ACCENT), ("不编造", "没有发生就不记", COOK)],
        "source_label": "当前板端 UI 渲染（营养示例数据）+ 真板台面帧",
        "footer": "记录可改、可删，不编造",
        "mimic": False, "material": "current KitchenUI nutrition page rendered locally with real board-camera W2 frame in the live countertop pane (sample data, 1 preset meal) + edit/delete cards",
        "takeaway": "记录可改可删，不编造", "notes": "当前 KitchenUI 渲染营养页：实时台面用 W2 真板相机帧 w2_feiteng_zhengqi_06.jpg，营养条为预置 1 顿示例数据；+ 可改/可删/不编造三卡",
    },
    {
        "id": "s09a", "parent": "s09_voice", "title": "语音 · 饮食记忆真板原声", "duration": 7.5,
        "role": "proof", "kicker": "语音 · 饮食记忆", "accent": ACCENT, "layout": "board_video_bottom", "hide_kicker_pill": True, "hide_subline": True,
        "headline": "今天该吃什么？\n它记得刚做好的菜", "vo": "用户：小灵你好，今天该吃什么了？ → 小灵：今天刚做好一盘菜，可以去热吃哦。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "用户：今天该吃什么了？ → 小灵：今天刚做好一盘菜，可以去热吃哦",
        "bg": A("board_voice_memory_20261229.jpg"), "images": [A("board_voice_memory_20261229.jpg")],
        "video": V("10_voice_meal_memory.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 2.9, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 2.9, "end": 7.5, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板原声：用户问吃什么，小灵按饮食记忆回答",
        "sidecards": [("饮食记忆", "记得刚做好的菜，提醒可以热来吃", ACCENT), ("带上下文", "不是通用菜谱，回答接上最近一餐", ACCENT)],
        "source_label": "真板硬件实拍原声 · 2026-12-27",
        "footer": "真板实拍原声：用户问「今天该吃什么」→ 小灵按饮食记忆答「今天刚做好一盘菜，可以去热吃哦」（用户语音已匿名化；小灵回答保留原声）",
        "mimic": False, "material": "real board hardware clip with voice interaction from raw d7cb (2026-12-27, 29.0-31.9s user + 43.3-46.6s ZaoLing reply; redundant reply-leading wake word at raw 42.0-43.2s removed 2027-01-01, user wake word kept; user voice anonymized ~1.21x cumulative, app reply original pitch 1.0x); cropped from raw portrait video",
        "takeaway": "语音不只答菜谱，还会按饮食记忆回答今天吃什么", "notes": "10_voice_meal_memory.mp4：源 d7cb 29.0–31.9s 用户「小灵你好今天该吃什么了」+ 42.0–46.6s 小灵饮食记忆回答；2027-01-01 去掉回答开头多余的「小灵」唤醒词（素材 4.22s 起保留「今天刚做好…可以去热吃哦」并前移到 2.92s，尾部留静音保持 7.5s 槽位），用户「小灵你好」保留；真板硬件实拍裁切 1920×1080；用户 1.12x + 成片 1.08x，小灵原调 1.0x",
    },
    {
        "id": "s09b", "parent": "s09_voice", "title": "语音 · 一句话切回巡检模式", "duration": 3.65,
        "role": "proof", "kicker": "语音 · 模式切换", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "一句话，\n切回巡检模式", "vo": "用户：巡检模式 → 灶灵：好嘞，回到巡检模式。（用户语音已匿名化；小灵回答保留原声）", "tts_text": None,
        "on_screen_text": "用户说「巡检模式」→ 小灵「好嘞，回到巡检模式」",
        "bg": A("board_patrol_safe_20261229.jpg"), "images": [A("board_patrol_safe_20261229.jpg")],
        "video": V("10_voice_patrol_mode.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 1.15, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
            {"start": 1.15, "end": 3.65, "extra_shift": APP_VOICE_SHIFT, "speaker": "zaoling_app"},
        ],
        "subline": "真板原声：用户一句「巡检模式」，屏幕切回巡检页",
        "sidecards": [("模式切换", "烹饪页 → 巡检页，语音直接切", ACCENT), ("继续看护", "切回后继续看灶台与水槽", ACCENT)],
        "source_label": "真板原声 · 模式切换 · 2026-12-30",
        "footer": "真板实拍原声：用户说「巡检模式」→ 小灵「好嘞，回到巡检模式」，屏幕同步切回巡检安全页",
        "mimic": False, "material": "real board mode-switch clip with voice interaction from raw 223344 (2026-12-30, 22.3-23.45s user 巡检模式 + 27.7-30.2s ZaoLing 好嘞回到巡检模式; user voice anonymized ~1.21x cumulative, app reply original pitch 1.0x); cropped from raw portrait video",
        "takeaway": "说一句「巡检模式」就切回巡检页，模式上下文跟着切换", "notes": "10_voice_patrol_mode.mp4：源 223344 22.3–23.45s 用户「巡检模式」+ 27.7–30.2s 小灵「好嘞，回到巡检模式」；板端屏裁切 1920×1080；用户 1.12x + 1.08x，小灵原调 1.0x",
    },
    {
        "id": "s09c", "parent": "s09_voice", "title": "语音 · 连续改菜并开始教学", "duration": 5.7,
        "role": "proof", "kicker": "语音 · 连续指令", "accent": ACCENT, "layout": "board_video_bottom",
        "headline": "连着换菜，\n直接开始教学", "vo": "用户：换到醋溜白菜 → 换到玉米炒虾仁 → 开始教学。（用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "用户：换到醋溜白菜 → 换到玉米炒虾仁 → 开始教学",
        "bg": A("board_recipe_dish_ref_20261228.png"), "images": [A("board_recipe_dish_ref_20261228.png")],
        "video": V("10_voice_recipe_switch.mp4"), "video_start": 0.0, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 5.7, "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "subline": "真板原声：连续两句换菜，再说「开始教学」",
        "sidecards": [("连续指令", "换到醋溜白菜 → 换到玉米炒虾仁", ACCENT), ("接下一步", "说「开始教学」直接进入步骤", ACCENT)],
        "source_label": "真板原声 · 连续换菜 · 2026-12-29",
        "footer": "真板实拍原声：用户连续说「换到醋溜白菜」「换到玉米炒虾仁」「开始教学」，屏幕同步切菜谱并进入教学",
        "mimic": False, "material": "real board multi-turn voice-command clip from raw 234535 (2026-12-29, 24.45-30.15s continuous user commands: 换到醋溜白菜 -> 换到玉米炒虾仁 -> 开始教学; user voice anonymized ~1.21x cumulative); board screen crop 1920x1080",
        "takeaway": "语音连续改菜并直接开始教学，屏幕同步切换", "notes": "10_voice_recipe_switch.mp4：源 234535 24.45–30.15s 用户连续指令「换到醋溜白菜」「换到玉米炒虾仁」「开始教学」；板端屏裁切 1920×1080；用户语音 1.12x + 1.08x",
    },
    {
        "id": "s09d", "parent": "s09_voice", "title": "语音 · 自动返回原模式", "duration": 5.2,
        "role": "proof", "kicker": "语音 · 自动返回", "accent": ACCENT, "layout": "voice_return_wide",
        "headline": "语音问答完，\n自动回原模式", "vo": "语音问答完，自动回到刚才的巡检或烹饪模式。",
        "tts_text": "语音问答完，自动回到刚才的巡检或烹饪模式。",
        "on_screen_text": "语音问答完，自动回到进入前的巡检或烹饪模式",
        "subline": "接着巡检，或接着教做菜。",
        "bg": A("board_hardware_hero_20261227.png"), "images": [A("board_voice_memory_20261229.jpg")],
        "sidecards": [("自动返回原模式", "空闲约 25 秒自动回到进入前的巡检 / 烹饪模式，也可以点底部返回", ACCENT)],
        "source_label": "真实板端语音界面 · 2026-12-29",
        "footer": "语音模式：问答结束后自动回到进入前的巡检 / 烹饪模式（空闲约 25 秒，或点底部返回）",
        "mimic": False, "material": "real board voice-mode screenshot (2026-12-29) + supported auto-return behavior; no unsupported capability claimed, no mimic dialogue",
        "takeaway": "语音问答完自动回到进入前的模式", "notes": "真实板端语音模式截图 + 自动返回说明（单一正向信息卡，无未支持能力声明）",
    },
    {
        "id": "s10a", "parent": "s10_evidence", "title": "证据链 · 真管理台原声：恢复挂起任务 → 校验通过", "duration": 7.5,
        "role": "payoff", "kicker": "证据链", "accent": BLUE, "layout": "board_video_bottom",
        "headline": "动作 → 验证 →\n带图事件 → SHA-256", "vo": "用户：这就是恢复挂起任务，我们调下任务看；这里面的结果；校验通过。（用户语音已匿名化）", "tts_text": None,
        "on_screen_text": "动作 → 验证 → 带图事件 → SHA-256",
        "bg": A("live_admin_records_20261228.png"), "images": [A("live_admin_records_20261228.png")],
        "video": V("08_a.mp4"), "video_start": 1.5, "real_audio": True,
        "audio_parts": [
            {"start": 0.0, "end": 7.5, "source": "video/shots/audio/10_admin_voice.m4a", "extra_shift": REAL_AUDIO_EXTRA_SHIFT, "speaker": "user"},
        ],
        "subline": "真实管理台实拍 + 讲解原声：恢复挂起任务 #1229 → state_ok 校验通过 → 原始元数据可复核导出",
        "sidecards": [("动作", "恢复挂起任务 #1229", BLUE), ("验证", "state_ok · 校验通过", BLUE), ("SHA-256 链", "可回看 / 复核 / 导出", ACCENT)],
        "source_label": "真实管理台屏幕实拍 + 用户原声讲解 · 2026-12-30",
        "footer": "真实管理台实拍（同一段手机翻拍剪接，视频与讲解非同帧同步）：恢复挂起任务 #1229 → state_ok 校验通过 → 原始元数据可回看/复核/导出；用户讲解已匿名化",
        "mimic": False, "material": "real admin evidence screen clip 08_a.mp4 (2026-12-30, stabilized crop of phone video) + anonymized real user narration from the same raw recording 213048 (user voice ~1.21x cumulative); not frame-synced voice-over",
        "takeaway": "动作→验证→带图事件→SHA-256 链可回看复核导出；恢复挂起任务 state_ok 校验通过", "notes": "08_a.mp4 1.5–9.0s（详情 + 原始元数据）+ 10_admin_voice.m4a 66.2–73.0s + 75.2–75.9s 用户讲解（源片 1.12x + 成片 1.08x，累计 ~1.21x）",
    },
    {
        "id": "s10b", "parent": "s10_evidence", "title": "证据链 · 低光 unknown + 自动休眠省电", "duration": 4.5,
        "role": "payoff", "kicker": "证据链", "accent": BLUE, "layout": "image_sidecards",
        "headline": "可回看/复核/导出；\n低光 unknown + 省电", "vo": "低光看不清就报 unknown，夜间自动休眠省电。",
        "on_screen_text": "可回看/复核/导出；低光 unknown + 省电",
        "bg": A("live_admin_records_20261228.png"), "images": [A("live_admin_records_20261228.png")],
        "image_label": "真实管理台 · 记录与报告 · live",
        "sidecards": [("回看 / 复核 / 导出", "证据链可复核", ACCENT), ("低光 → unknown", "看不清不假报 safe", AMBER), ("自动休眠", "夜间低光省电，告警/触摸唤醒", ACCENT)],
        "source_label": "真实管理台记录页 + 夜间省电说明",
        "footer": "低光看不清报 unknown，夜间自动休眠省电；告警/触摸唤醒",
        "mimic": False, "material": "real live admin records page + lowlight/sleep cards",
        "takeaway": "证据可回看复核导出；低光 unknown + 省电休眠", "notes": "真实记录页 + 3 边界卡",
    },
    {
        "id": "s11a", "parent": "s11_arch", "title": "架构 · 不是 API 套壳", "duration": 6.9,
        "role": "proof", "kicker": "架构", "accent": PURPLE, "layout": "arch",
        "headline": "不是 API 套壳：\n板端听看 + MiniCPM", "vo": "不是 API 套壳：板端听和看，MiniCPM 做判定和问答；",
        "on_screen_text": "不是 API 套壳：板端听看 + MiniCPM",
        "bg": A("architecture_one_pager.png"), "images": [A("architecture_one_pager.png")],
        "overlay_chips": [("板端听 / 看", ACCENT), ("MiniCPM 判定 / 问答", PURPLE)],
        "source_label": "架构一页图 · 来源 docs/MODEL-CONTRIBUTION.md",
        "footer": "板端听看 + MiniCPM 做判定和问答，不是 API 套壳",
        "mimic": False, "material": "docs-derived architecture one-pager",
        "takeaway": "板端听看 + MiniCPM 判定问答，不是 API 套壳", "notes": "架构图 + 2 个角色标签",
    },
    {
        "id": "s11b", "parent": "s11_arch", "title": "架构 · 确定性工程闭环", "duration": 7.1,
        "role": "proof", "kicker": "架构", "accent": PURPLE, "layout": "arch",
        "headline": "确定性闭环：\n菜谱 / 计时 / 任务栈 / 兜底", "vo": "菜谱、计时、任务栈和失败兜底交给确定性工程，三个本事才稳定闭环。",
        "on_screen_text": "确定性闭环：菜谱 / 计时 / 任务栈 / 兜底",
        "bg": A("architecture_one_pager.png"), "images": [A("architecture_one_pager.png")],
        "overlay_chips": [("菜谱", COOK), ("计时", COOK), ("任务栈", AMBER), ("失败兜底", BLUE)],
        "source_label": "架构一页图 · 确定性工程层",
        "footer": "菜谱、计时、任务栈、失败兜底交给确定性工程，三个本事稳定闭环",
        "mimic": False, "material": "docs-derived architecture one-pager",
        "takeaway": "确定性工程承接菜谱/计时/任务栈/兜底，三个本事稳定闭环", "notes": "架构图 + 4 个确定性工程标签",
    },
    {
        "id": "s12a", "parent": "s12_outro", "title": "片尾 · 灶灵，您的家庭厨房智能助理", "duration": 3.2,
        "role": "payoff", "kicker": "OUTRO", "accent": ACCENT, "layout": "brand_outro", "variant": "brand",
        "slogan": "您的家庭厨房智能助理",
        "headline": "灶灵 ZaoLing\n您的家庭厨房智能助理", "vo": "灶灵，您的家庭厨房智能助理。",
        "tts_text": "灶灵，您的家庭厨房智能助理",
        "on_screen_text": "灶灵，您的家庭厨房智能助理：安全巡检 · 烹饪教学 · 语音问答",
        "bg": A("kitchen_hero_nostand_20270101.png"), "images": [A("kitchen_hero_nostand_20270101.png")],
        "source_label": "品牌片尾",
        "footer": "品牌记忆：灶灵，您的家庭厨房智能助理",
        "mimic": False, "material": "centered brand end card over dark teal vignette + animated app icon",
        "takeaway": "记住灶灵是您的家庭厨房智能助理：安全巡检、烹饪教学、语音问答", "notes": "居中品牌收尾卡：去页眉页脚/进度条，大号 App 动态图标 → 品牌名「灶灵 ZaoLing」→ 新收尾 slogan「您的家庭厨房智能助理」（口播「灶灵，您的家庭厨房智能助理。」3.00s 落在 3.2s 内）→ 三个 4 字本事 pill；s12b 同中心连续",
    },
    {
        "id": "s12b", "parent": "s12_outro", "title": "片尾 · 唯一 CTA：开源仓库", "duration": 4.5,
        "role": "cta", "kicker": "CTA", "accent": ACCENT, "layout": "brand_outro", "variant": "cta",
        "headline": "开源仓库 github.com/JaceHo/ZaoLing", "vo": "GitHub 搜 JaceHo 斜杠 ZaoLing，或直接搜灶灵。",
        "tts_text": "GitHub 搜 JaceHo 斜杠 ZaoLing，或直接搜灶灵",
        "on_screen_text": "开源仓库 github.com/JaceHo/ZaoLing",
        "bg": A("kitchen_hero_nostand_20270101.png"), "images": [A("kitchen_hero_nostand_20270101.png")],
        "source_label": "唯一行动：开源仓库",
        "footer": "唯一行动 · GitHub 开源仓库 github.com/JaceHo/ZaoLing",
        "mimic": False, "material": "centered brand CTA end card over dark teal vignette + animated app icon",
        "takeaway": "去 GitHub 看开源仓库 github.com/JaceHo/ZaoLing", "notes": "去页眉页脚/进度条，去掉与 s12a 重复的 slogan 和左下重复 URL；CTA 卡单独成为视觉中心 + 口播“GitHub 搜 JaceHo 斜杠 ZaoLing，或直接搜灶灵”（4.13s 落在 4.5s 内，收尾干净不拖停顿）",
    },
]


def draw_wrapped_lines(d: ImageDraw.ImageDraw, text: str, x: int, y: int, f, fill, max_w: int, line_h: int) -> int:
    lines = base.wrap(d, text, f, max_w)
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += line_h
    return y


def micro_header(canvas: Image.Image, idx: int, total: int, beat: dict) -> None:
    d = ImageDraw.Draw(canvas)
    logo = base.BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((42, 42), Image.LANCZOS)
        canvas.alpha_composite(lg, (64, 28))
    d = ImageDraw.Draw(canvas)
    accent = beat.get("accent", ACCENT)
    d.text((118, 24), "灶灵 ZaoLing", font=base.font(27, True), fill=FG)
    d.text((120, 60), f"{N_BEATS} micro-beats · 多功能厨房 Agent，巡检 / 烹饪 / 语音，三技能助理", font=base.font(16), fill=DIM)
    right_text = f"{idx:02d}/{total:02d} · {beat['kicker']}"
    rf = base.font(18, True)
    rw = d.textlength(right_text, font=rf)
    x0 = W - 64 - int(rw) - 32
    d.rounded_rectangle((x0, 30, W - 64, 72), radius=21, fill=(15, 40, 39), outline=accent, width=2)
    d.text((x0 + 16, 40), right_text, font=rf, fill=accent)
    d.line((64, 104, W - 64, 104), fill=LINE, width=1)


def micro_footer(canvas: Image.Image, progress: float, left_text: str) -> None:
    d = ImageDraw.Draw(canvas)
    f = base.font(16)
    text = left_text
    if d.textlength(text, font=f) > W - 400:
        while text and d.textlength(text + "…", font=f) > W - 400:
            text = text[:-1]
        text = text.rstrip() + "…"
    d.text((64, 1012), text, font=f, fill=DIM)
    right = f"灶灵 ZaoLing · {N_BEATS} micro-beats · 2026-12-29"
    rw = d.textlength(right, font=base.font(15))
    d.text((W - 64 - rw, 1013), right, font=base.font(15), fill=DIM)
    x0, x1, y = 64, W - 64, 1050
    d.rounded_rectangle((x0, y, x1, y + 4), radius=2, fill=(30, 54, 54))
    xp = x0 + int((x1 - x0) * max(0.0, min(1.0, progress)))
    if xp > x0:
        d.rounded_rectangle((x0, y, xp, y + 4), radius=2, fill=ACCENT)


def draw_left_text(canvas: Image.Image, beat: dict) -> None:
    d = ImageDraw.Draw(canvas)
    accent = beat.get("accent", ACCENT)
    x = 84
    # 左上 kicker pill 与右上章节 pill 永远重复同一句（如「三个本事」「语音 · 饮食记忆」），全片统一不画左上角。
    headline = beat["headline"]
    paras = headline.split("\n")
    chars = max(len(line) for line in paras)
    if chars <= 12:
        size = 82
    elif chars <= 17:
        size = 68
    elif chars <= 24:
        size = 58
    else:
        size = 50
    # Shrink until every explicit paragraph (e.g. the repo URL) fits one line.
    while size > 36:
        f = base.font(size, True)
        if all(d.textlength(p, font=f) <= 760 for p in paras):
            break
        size -= 4
    f = base.font(size, True)
    lines = []
    for para in paras:
        lines.extend(base.wrap(d, para, f, 760))
    y = 184
    for line in lines[:5]:
        d.text((x, y), line, font=f, fill=FG)
        y += int(size * 1.24)
    y += 16
    d.rounded_rectangle((x + 2, y, x + 190, y + 8), radius=4, fill=accent)
    y += 34
    sub = None if beat.get("hide_subline") else beat.get("subline")
    if sub:
        for part in sub.split("\n"):
            y = draw_wrapped_lines(d, part, x, y, base.font(25), MUTED, 700, 35) + 3
        y += 9
    chips = beat.get("left_chips") or []
    cx = x
    cy = min(max(y, 760), 860)
    for label, col in chips:
        w = base.pill(canvas, cx, cy, label, size=19, fg=col, fill=(16, 38, 38), outline=col)
        cx += w + 12
        if cx > 700:
            cx = x
            cy += 54


def image_card(canvas: Image.Image, img: Path, box: tuple[int, int, int, int], *,
               label: str | None = None, fit: str = "contain", badge: str | None = None,
               badge_color: str = "accent", accent=ACCENT, pad: int = 14) -> None:
    x0, y0, x1, y1 = box
    base.card(canvas, box, fill=CARD, outline=accent if badge else LINE, radius=22, width=2)
    inner = (x0 + pad, y0 + (58 if label else pad), x1 - pad, y1 - pad)
    base.paste_image(canvas, img, inner, fit=fit, radius=14, pad=2)
    d = ImageDraw.Draw(canvas)
    if label:
        base.draw_pill(d, x0 + 18, y0 + 14, label, size=16, fg=FG, fill=(8, 18, 20), outline=LINE)
    if badge:
        bf = base.font(16, True)
        bw = int(d.textlength(badge, font=bf)) + 26
        col = AMBER if badge_color == "amber" else RED if badge_color == "red" else ACCENT
        d.rounded_rectangle((x1 - bw - 16, y0 + 14, x1 - 16, y0 + 50), radius=18,
                            fill=(44, 32, 18) if col == AMBER else (18, 50, 45), outline=col, width=2)
        d.text((x1 - bw - 3, y0 + 20), badge, font=bf, fill=col)


def draw_sidecards(canvas: Image.Image, box: tuple[int, int, int, int], items: list, *, gap: int = 14,
                   title_size: int = 28, desc_size: int = 20) -> None:
    x0, y0, x1, y1 = box
    n = max(1, len(items))
    h = int((y1 - y0 - gap * (n - 1)) / n)
    for i, item in enumerate(items):
        title, desc, col = item[0], item[1], item[2]
        yy0 = y0 + i * (h + gap)
        yy1 = yy0 + h
        base.card(canvas, (x0, yy0, x1, yy1), fill=CARD2, outline=col if col == RED else LINE, radius=18)
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((x0 + 18, yy0 + 18, x0 + 26, yy0 + h - 18), radius=4, fill=col)
        d.text((x0 + 44, yy0 + 16), title, font=base.font(title_size, True), fill=FG)
        draw_wrapped_lines(d, desc, x0 + 44, yy0 + 16 + title_size + 12, base.font(desc_size), MUTED,
                           (x1 - x0) - 70, desc_size + 10)


def draw_bottom_cards(canvas: Image.Image, box: tuple[int, int, int, int], items: list, *, gap: int = 14) -> None:
    x0, y0, x1, y1 = box
    n = max(1, len(items))
    w = int((x1 - x0 - gap * (n - 1)) / n)
    for i, item in enumerate(items):
        title, desc, col = item[0], item[1], item[2]
        xx0 = x0 + i * (w + gap)
        xx1 = xx0 + w
        base.card(canvas, (xx0, y0, xx1, y1), fill=CARD2, outline=col if col == RED else LINE, radius=18)
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((xx0 + 18, y0 + 16, xx1 - 18, y0 + 23), radius=3, fill=col)
        d.text((xx0 + 18, y0 + 38), title, font=base.font(25, True), fill=FG)
        draw_wrapped_lines(d, desc, xx0 + 18, y0 + 86, base.font(18), MUTED, w - 36, 26)


def _horizontal_fade(w: int, h: int, x_solid: int, x_zero: int, *, color=(4, 10, 11), max_alpha: int = 255) -> Image.Image:
    sw = 480
    strip = Image.new("RGBA", (sw, 1), (0, 0, 0, 0))
    px = strip.load()
    for i in range(sw):
        x = i * w / (sw - 1)
        if x <= x_solid:
            a = max_alpha
        elif x >= x_zero:
            a = 0
        else:
            a = int(round(max_alpha * (1.0 - (x - x_solid) / (x_zero - x_solid))))
        px[i, 0] = color + (a,)
    return strip.resize((w, h), Image.BILINEAR)


def _vertical_vignette(w: int, h: int, *, top=(0, 195, 230), bottom=(835, 1080, 240), color=(4, 10, 11)) -> Image.Image:
    sh = 270
    strip = Image.new("RGBA", (1, sh), (0, 0, 0, 0))
    px = strip.load()
    for j in range(sh):
        y = j * h / (sh - 1)
        a = 0
        if top:
            sy, zy, ma = top
            if y <= sy:
                a = max(a, ma)
            elif y < zy:
                a = max(a, int(round(ma * (1.0 - (y - sy) / (zy - sy)))))
        if bottom:
            zy, sy, ma = bottom
            if y >= sy:
                a = max(a, ma)
            elif y > zy:
                a = max(a, int(round(ma * ((y - zy) / (sy - zy)))))
        px[0, j] = color + (a,)
    return strip.resize((w, h), Image.BILINEAR)


def render_hook_hero(canvas: Image.Image, beat: dict) -> None:
    """v21 full-bleed opening: real kitchen photo on the right, editorial type on the left."""
    img = Image.open(beat["images"][0]).convert("RGB")
    photo_box = (420, 0, W, H)
    canvas.paste(base.cover(img, photo_box[2] - photo_box[0], photo_box[3] - photo_box[1]), (photo_box[0], photo_box[1]))
    canvas.alpha_composite(_horizontal_fade(W, H, 450, 1380))
    canvas.alpha_composite(_vertical_vignette(W, H))
    d = ImageDraw.Draw(canvas)
    x = 88
    base.draw_pill(d, x, 232, "厨房里的新帮手", size=22, fg=ACCENT, fill=(8, 30, 29), outline=ACCENT, bold=True)
    d.text((x - 4, 294), "多功能厨房", font=base.font(124, True), fill=FG)
    d.text((x - 7, 422), "Agent", font=base.font(152, True), fill=FG)
    d.rounded_rectangle((x, 614, x + 230, 624), radius=5, fill=ACCENT)
    p1 = "巡检 · 烹饪 · 语音，"
    p2 = "三技能助理"
    f1 = base.font(46, True)
    d.text((x, 660), p1, font=f1, fill=FG)
    d.text((x + d.textlength(p1, font=f1), 660), p2, font=f1, fill=ACCENT)
    p1 = base.draw_pill(d, x, 780, "真实厨房实拍", size=19, fg=FG, fill=(8, 18, 20), outline=LINE)
    base.draw_pill(d, x + p1 + 12, 780, "电磁炉也能用", size=19, fg=COOK, fill=(40, 30, 18), outline=COOK)


def render_skills_rail(canvas: Image.Image, beat: dict) -> None:
    """v21 skills slide: three real-board evidence cards, no repeated kitchen hero."""
    d = ImageDraw.Draw(canvas)
    x = 88
    d.text((x, 222), "三样本事，", font=base.font(88, True), fill=FG)
    d.text((x, 326), "各管一件事", font=base.font(88, True), fill=FG)
    d.rounded_rectangle((x, 452, x + 178, 460), radius=4, fill=ACCENT)
    d.text((x, 492), "看安全 · 教做菜", font=base.font(40, True), fill=FG)
    d.text((x, 550), "随时搭把手", font=base.font(40, True), fill=FG)
    d.text((x, 636), "一个 Agent，三件事都替你想着", font=base.font(25), fill=MUTED)
    base.draw_pill(d, x, 700, "一块松果 CAM · 电磁炉也能用", size=21, fg=AMBER, fill=(38, 29, 17), outline=AMBER, bold=True)

    cards = [
        ("巡检", "看安全", "灶台没关、线太乱，替你盯着",
         ["自动巡检 · 离厨告警", "手机多图补拍", "看不清会直说，不瞎猜"], AMBER),
        ("烹饪", "管一餐", "看你有什么，推荐一道菜",
         ["食材池 · 分步教学", "计时、暂停、继续", "忌口和份量，它记得"], COOK),
        ("语音", "随时问", "随口问，它接得住",
         ["带厨房上下文", "问完自动回原模式", "接着刚才的话问"], ACCENT),
    ]
    x0, y0, y1, gap, cw = 752, 158, 902, 20, 356
    for i, (name, action, sub, bullets, col) in enumerate(cards):
        cx = x0 + i * (cw + gap)
        base.card(canvas, (cx, y0, cx + cw, y1), fill=(13, 24, 26), outline=col, width=2, radius=24)
        base.paste_image(canvas, beat["images"][i], (cx + 14, y0 + 16, cx + cw - 14, y0 + 332),
                         fit="cover", radius=16, pad=2, outline=LINE)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, cx + 26, y0 + 30, f"0{i + 1} · {name}", size=20, fg=col,
                       fill=(8, 18, 20), outline=col, bold=True)
        d.text((cx + 20, y0 + 352), action, font=base.font(62, True), fill=col)
        d.text((cx + 20, y0 + 436), sub, font=base.font(22), fill=FG)
        d.line((cx + 20, y0 + 476, cx + cw - 20, y0 + 476), fill=LINE, width=1)
        by = y0 + 498
        for line in bullets:
            d.ellipse((cx + 22, by + 10, cx + 30, by + 18), fill=col)
            d.text((cx + 42, by), line, font=base.font(22), fill=MUTED)
            by += 44
        base.draw_pill(d, cx + 20, y1 - 64, "真实板端画面", size=17, fg=DIM,
                       fill=(8, 18, 20), outline=LINE)


def render_visual(canvas: Image.Image, beat: dict) -> None:
    layout = beat["layout"]
    accent = beat.get("accent", ACCENT)
    mimic_badge = "MOTION MIMIC · 示意补位" if beat.get("mimic") else None
    if layout == "hook_hero":
        render_hook_hero(canvas, beat)
        return
    if layout == "skills_rail":
        render_skills_rail(canvas, beat)
        return
    if layout in ("hook", "outro"):
        img_box = (1010, 146, 1856, 950)
        image_card(canvas, beat["images"][0], img_box, label=beat.get("source_label"), fit="cover", accent=accent)
        # bottom-left overlay brand tag on image
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 1042, 858, "真实厨房 · 2026-12-27", size=18, fg=FG, fill=(8, 18, 20), outline=LINE)
    elif layout == "skills":
        img_box = (1010, 146, 1856, 950)
        image_card(canvas, beat["images"][0], img_box, label=beat.get("source_label"), fit="cover", accent=accent)
        d = ImageDraw.Draw(canvas)
        # dark gradient footer strip over image
        d.rounded_rectangle((1042, 560, 1824, 906), radius=22, fill=(8, 18, 20, 210))
        base.draw_pill(d, 1068, 584, "具体分工", size=20, fg=ACCENT, fill=(16, 48, 44))
        cards = [("巡", "巡检", "看安全", "自动巡检 / 手机补拍"),
                 ("烹", "烹饪", "管一餐", "食材池 / 分步教学"),
                 ("语", "语音", "随时问", "带上下文\n问完自动回原模式")]
        x = 1066
        for glyph, name, badge, desc in cards:
            base.card(canvas, (x, 650, x + 236, 872), fill=(18, 38, 40), outline=LINE, radius=18)
            d.rounded_rectangle((x + 18, 664, x + 62, 708), radius=22, fill=(18, 58, 52), outline=accent, width=2)
            gb = d.textbbox((0, 0), glyph, font=base.font(24, True))
            d.text((x + 40 - (gb[2] - gb[0]) // 2 - gb[0], 686 - (gb[3] - gb[1]) // 2 - gb[1]), glyph, font=base.font(24, True), fill=accent)
            d.text((x + 72, 670), name, font=base.font(28, True), fill=FG)
            d.text((x + 18, 736), badge, font=base.font(32, True), fill=accent)
            lines = desc.split("\n")
            for li, line in enumerate(lines):
                d.text((x + 18, 798 + li * 24), line, font=base.font(16 if li else 17), fill=MUTED)
            x += 252
    elif layout == "overview3":
        box = (900, 140, 1848, 956)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 164, "三个本事 · 一个厨房帮手", size=20, fg=accent, fill=(15, 48, 44))
        rows = [
            ("巡", "巡检", "安全巡检：自动巡检只看当前视野 / 手动多图补拍", AMBER),
            ("烹", "烹饪", "烹饪教学：食材池 / 分步教学 / 家庭设置 / 营养 / 记忆", COOK),
            ("语", "语音", "语音问答：带当前上下文 / 问完自动回进入前模式", ACCENT),
        ]
        y = 240
        for glyph, name, desc, col in rows:
            base.card(canvas, (930, y, 1818, y + 204), fill=CARD2, outline=LINE, radius=20)
            d.rounded_rectangle((960, y + 34, 1044, y + 118), radius=42, fill=(16, 46, 43), outline=col, width=2)
            gb = d.textbbox((0, 0), glyph, font=base.font(36, True))
            d.text((1002 - (gb[2] - gb[0]) // 2 - gb[0], y + 76 - (gb[3] - gb[1]) // 2 - gb[1]), glyph, font=base.font(36, True), fill=col)
            d.text((1084, y + 36), name, font=base.font(42, True), fill=FG)
            draw_wrapped_lines(d, desc, 1084, y + 98, base.font(23), MUTED, 700, 34)
            y += 228
    elif layout == "quad":
        box = (900, 140, 1848, 956)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 164, beat.get("source_label", "live"), size=18, fg=ACCENT, fill=(15, 48, 44))
        tiles = [(beat["images"][0], "管理台", ACCENT), (beat["images"][1], "手机 /capture", ACCENT),
                 (beat["images"][2], "手机 /control", ACCENT), (beat["images"][3], "真实食材照片", AMBER)]
        tw, th = 428, 306
        gx, gy = 18, 18
        x0, y0 = 930, 232
        for i, (img, label, col) in enumerate(tiles):
            r, c = divmod(i, 2)
            x = x0 + c * (tw + gx)
            y = y0 + r * (th + gy + 42)
            base.card(canvas, (x, y, x + tw, y + th), fill=(8, 15, 17), outline=LINE, radius=16)
            base.paste_image(canvas, img, (x + 8, y + 8, x + tw - 8, y + th - 8), fit="contain", radius=10, pad=2)
            d.text((x + 8, y + th + 8), label, font=base.font(23, True), fill=col)
    elif layout == "ops_quad":
        box = (900, 140, 1848, 956)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 162, beat.get("source_label", "live 截图"), size=17, fg=ACCENT, fill=(15, 48, 44))
        labels = beat.get("image_labels") or ["管理台", "补食材", "远程控制", "真实食材"]
        caps = beat.get("image_captions") or ["", "", "", ""]
        tw, th = 435, 336
        gx, gy = 18, 14
        x0, y0 = 930, 224
        for i, img in enumerate(beat["images"][:4]):
            r, c = divmod(i, 2)
            x = x0 + c * (tw + gx)
            y = y0 + r * (th + gy)
            base.card(canvas, (x, y, x + tw, y + th), fill=(8, 15, 17), outline=LINE, radius=16)
            base.paste_image(canvas, img, (x + 8, y + 8, x + tw - 8, y + 244), fit="contain", radius=10, pad=2)
            d.text((x + 8, y + 252), labels[i], font=base.font(22, True), fill=ACCENT if i < 3 else AMBER)
            draw_wrapped_lines(d, caps[i], x + 8, y + 284, base.font(18), MUTED, tw - 16, 23)
    elif layout == "board_video_bottom":
        # Right box is reserved for the real board clip overlay (920,160,1832,672).
        base.card(canvas, (900, 140, 1852, 694), fill=(8, 15, 17), outline=accent, radius=22, width=2)
        draw_bottom_cards(canvas, (900, 712, 1848, 942), beat.get("sidecards", []), gap=14)
    elif layout == "phone_video_sidecards":
        # Left cards + right portrait box reserved for the phone clip overlay (1210,150,1772,932).
        base.card(canvas, (900, 140, 1852, 952), fill=(8, 15, 17), outline=accent, radius=22, width=2)
        draw_sidecards(canvas, (910, 150, 1196, 930), beat.get("sidecards", []), gap=16, title_size=24, desc_size=17)
    elif layout == "image_sidecards":
        left_box = (904, 146, 1320, 952)
        image_card(canvas, beat["images"][0], left_box, label=beat.get("image_label"), fit="contain", accent=accent)
        draw_sidecards(canvas, (1354, 156, 1848, 942), beat.get("sidecards", []), gap=16, title_size=27, desc_size=20)
    elif layout == "board_sidecards":
        left_box = (904, 146, 1350, 952)
        image_card(canvas, beat["images"][0], left_box, label=beat.get("image_label"), fit="contain", accent=accent, badge=mimic_badge, badge_color="amber")
        draw_sidecards(canvas, (1384, 156, 1848, 942), beat.get("sidecards", []), gap=16, title_size=27, desc_size=20)
    elif layout == "nutrition_sidecards":
        left_box = (904, 146, 1360, 952)
        image_card(canvas, beat["images"][0], left_box, label=beat.get("image_label"), fit="contain", accent=accent)
        draw_sidecards(canvas, (1394, 156, 1848, 942), beat.get("sidecards", []), gap=16, title_size=26, desc_size=20)
    elif layout == "flow2":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "流程示意"), size=19, fg=accent, fill=(15, 48, 44))
        items = beat.get("flow", [])
        y = 300
        for i, (title, desc, col) in enumerate(items):
            base.card(canvas, (950, y, 1780, y + 206), fill=CARD2, outline=col, radius=22)
            d.text((1000, y + 36), title, font=base.font(50, True), fill=col)
            d.text((1000, y + 116), desc, font=base.font(27), fill=FG)
            y += 206
            if i < len(items) - 1:
                d.text((1330, y + 8), "↓", font=base.font(48, True), fill=MUTED)
                y += 80
    elif layout == "three_to_one":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "流程示意"), size=19, fg=accent, fill=(15, 48, 44))
        tiles = [("灶台 A", AMBER), ("灶台 B", AMBER), ("水槽", ACCENT)]
        x = 930
        for name, col in tiles:
            base.card(canvas, (x, 250, x + 252, 470), fill=CARD2, outline=col, radius=18)
            d.text((x + 28, 282), "补拍", font=base.font(20, True), fill=MUTED)
            d.text((x + 28, 326), name, font=base.font(38, True), fill=col)
            d.text((x + 28, 394), "逐张分析", font=base.font(22), fill=FG)
            x += 326
        d.text((1250, 520), "↓", font=base.font(42, True), fill=MUTED)
        base.card(canvas, (1040, 590, 1700, 710), fill=(15, 52, 46), outline=ACCENT, radius=22)
        d.text((1080, 622), "→  合并成 1 份巡检报告", font=base.font(38, True), fill=ACCENT)
        img = beat["images"][0]
        base.card(canvas, (930, 740, 1818, 930), fill=(8, 15, 17), outline=LINE, radius=16)
        base.paste_image(canvas, img, (942, 750, 1806, 920), fit="cover", radius=12, pad=0)
        base.draw_pill(d, 956, 758, "真实 /capture 已收记录 · live", size=16, fg=FG, fill=(8, 18, 20), outline=LINE)
    elif layout == "isolation":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实 live"), size=19, fg=ACCENT, fill=(15, 48, 44))
        cols = [("巡检补拍", "只进巡检分析 → 合并巡检报告", AMBER), ("补充食材", "只进食材本 → 不混进巡检事件", ACCENT)]
        x = 932
        for name, desc, col in cols:
            base.card(canvas, (x, 250, x + 424, 520), fill=CARD2, outline=col, radius=20)
            base.draw_pill(d, x + 24, 274, name, size=24, fg=col, fill=(44, 32, 18) if col == AMBER else (16, 52, 46), bold=True)
            draw_wrapped_lines(d, desc, x + 24, 346, base.font(26), FG, 372, 38)
            d.text((x + 24, 450), "状态 / 事件 / 历史 / 详情 分开", font=base.font(19), fill=MUTED)
            x += 452
        base.card(canvas, (932, 560, 1818, 928), fill=(8, 15, 17), outline=LINE, radius=18)
        base.paste_image(canvas, beat["images"][0], (950, 578, 1360, 908), fit="cover", radius=12, pad=0)
        base.paste_image(canvas, beat["images"][1], (1390, 578, 1800, 908), fit="cover", radius=12, pad=0)
        base.draw_pill(d, 968, 590, "真实 /capture 列表", size=15, fg=FG, fill=(8, 18, 20), outline=LINE)
        base.draw_pill(d, 1408, 590, "真实 /control 页面", size=15, fg=FG, fill=(8, 18, 20), outline=LINE)
    elif layout == "cook_pool":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实管理台"), size=19, fg=COOK, fill=(44, 32, 18))
        base.paste_image(canvas, beat["images"][0], (932, 226, 1818, 746), fit="contain", radius=16, pad=4)
        srcs = [("拍台面", AMBER), ("手机补图", ACCENT), ("随口说", COOK)]
        x = 944
        for label, col in srcs:
            w = base.pill(canvas, x, 790, label, size=26, fg=col, fill=(16, 42, 41), outline=col, bold=True)
            x += w + 30
            if label != "随口说":
                d.text((x - 20, 794), "+", font=base.font(28, True), fill=MUTED)
                x += 22
        d.text((x + 10, 794), "→", font=base.font(30, True), fill=MUTED)
        base.card(canvas, (x + 70, 776, 1818, 858), fill=(28, 44, 22), outline=ACCENT, radius=22)
        d.text((x + 102, 792), "一个食材池", font=base.font(34, True), fill=ACCENT)
        d.text((944, 892), "食材池是后续教学 / 营养 / 记忆的共同底座", font=base.font(21), fill=MUTED)
    elif layout == "recommend":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实管理台 + 真实食材"), size=19, fg=COOK, fill=(44, 32, 18))
        base.card(canvas, (932, 232, 1310, 760), fill=(8, 15, 17), outline=LINE, radius=16)
        base.paste_image(canvas, beat["images"][0], (944, 244, 1298, 748), fit="contain", radius=12, pad=2)
        base.draw_pill(d, 950, 252, "163 道本地菜谱", size=18, fg=COOK, fill=(44, 32, 18), outline=COOK)
        base.card(canvas, (932, 790, 1310, 930), fill=CARD2, outline=LINE, radius=18)
        d.text((958, 812), "先核对家里有什么", font=base.font(28, True), fill=FG)
        d.text((958, 860), "缺什么明说 · 不硬推荐", font=base.font(21), fill=MUTED)
        foods = [beat["images"][1], beat["images"][2], beat["images"][3], beat["images"][4]]
        labels = ["白菜 / 青椒", "鸡蛋", "排骨 / 肉", "冻虾 / 冻品"]
        x0, y0, tw, th, gap = 1340, 238, 228, 268, 14
        for i, (img, label) in enumerate(zip(foods, labels)):
            r, c = divmod(i, 2)
            x = x0 + c * (tw + gap)
            y = y0 + r * (th + gap + 32)
            base.card(canvas, (x, y, x + tw, y + th), fill=(8, 15, 17), outline=LINE, radius=14)
            base.paste_image(canvas, img, (x + 6, y + 6, x + tw - 6, y + th - 6), fit="cover", radius=10, pad=0)
            d.text((x + 4, y + th + 6), label, font=base.font(16, True), fill=MUTED)
        base.draw_pill(d, 1340, 884, "真实食材照片 · 冰箱/冻柜实拍", size=18, fg=FG, fill=(14, 32, 34), outline=LINE)
    elif layout == "step_clip":
        # Right box is reserved for the real board clip overlay:
        # encode_video_plate() will cover (1010, 214, 1790, 900).
        d = ImageDraw.Draw(canvas)
        base.card(canvas, (990, 190, 1810, 924), fill=(8, 15, 17), outline=COOK, radius=22)
        base.draw_pill(d, 1020, 202, beat.get("source_label", "真实板端片段"), size=17, fg=FG, fill=(8, 18, 20), outline=LINE)
        d.rounded_rectangle((1010, 250, 1790, 900), radius=14, fill=(8, 15, 17))
        # Three short tags stacked in the left column below the headline.
        for i, (label, col) in enumerate([("步骤卡", ACCENT), ("计时提醒", AMBER), ("unknown 不假报", COOK)]):
            base.pill(canvas, 84, 690 + i * 58, label, size=22, fg=col, fill=(16, 42, 41), outline=col, bold=True)
    elif layout == "stack":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实板端静帧 + 示意"), size=19, fg=AMBER, fill=(44, 32, 18))
        base.paste_image(canvas, beat["images"][0], (932, 232, 1818, 616), fit="cover", radius=16, pad=0)
        base.draw_pill(d, 950, 244, mimic_badge or "示意补位", size=18, fg=AMBER, fill=(8, 18, 20), outline=AMBER)
        cards = [("先等等", "任务挂起 · 保留原步骤和计时", AMBER), ("回来继续", "接着原步骤和计时走", ACCENT)]
        x = 932
        for title, desc, col in cards:
            base.card(canvas, (x, 650, x + 424, 910), fill=CARD2, outline=col, radius=20)
            d.text((x + 24, 674), title, font=base.font(38, True), fill=col)
            draw_wrapped_lines(d, desc, x + 24, 746, base.font(23), FG, 372, 32)
            x += 452
    elif layout == "voice_questions":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实板端 + 对话示意"), size=19, fg=ACCENT, fill=(15, 48, 44))
        base.paste_image(canvas, beat["images"][0], (932, 232, 1350, 920), fit="cover", radius=16, pad=0)
        base.draw_pill(d, 950, 244, mimic_badge or "示意补位", size=17, fg=AMBER, fill=(8, 18, 20), outline=AMBER)
        qs = beat.get("questions", [])
        y = 274
        for i, q in enumerate(qs):
            base.card(canvas, (1380, y, 1816, y + 154), fill=CARD2, outline=LINE, radius=24 if i % 2 else 20)
            d.text((1404, y + 26), "“", font=base.font(38, True), fill=ACCENT)
            draw_wrapped_lines(d, q, 1436, y + 42, base.font(27, True), FG, 340, 38)
            y += 190
    elif layout == "voice_chips":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "真实板端 + 上下文示意"), size=19, fg=ACCENT, fill=(15, 48, 44))
        base.paste_image(canvas, beat["images"][0], (932, 232, 1330, 920), fit="cover", radius=16, pad=0)
        base.draw_pill(d, 950, 244, mimic_badge or "示意补位", size=17, fg=AMBER, fill=(8, 18, 20), outline=AMBER)
        chips = beat.get("chips", [])
        y = 260
        for i, label in enumerate(chips):
            col = [ACCENT, COOK, AMBER, BLUE, PURPLE][i % 5]
            base.card(canvas, (1366, y, 1816, y + 98), fill=CARD2, outline=LINE, radius=18)
            d.ellipse((1392, y + 38, 1414, y + 60), fill=col)
            d.text((1434, y + 30), label, font=base.font(28, True), fill=FG)
            y += 116
    elif layout == "voice_boundary_wide":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=accent, radius=24, width=2)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 168, beat.get("source_label", "真实板端语音界面"), size=19, fg=ACCENT, fill=(15, 48, 44))
        base.paste_image(canvas, beat["images"][0], (924, 226, 1828, 734), fit="cover", radius=16, pad=0)
        draw_bottom_cards(canvas, (900, 756, 1848, 942), beat.get("sidecards", []), gap=14)
    elif layout == "voice_return_wide":
        # SOTA slide hygiene: one supported takeaway per beat; no unsupported
        # capability or internal failure disclaimer in the competition cut.
        base.card(canvas, (900, 146, 1848, 748), fill=CARD, outline=accent, radius=24, width=2)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 164, beat.get("source_label", "真实板端语音界面"), size=19, fg=ACCENT, fill=(15, 48, 44))
        base.paste_image(canvas, beat["images"][0], (924, 222, 1828, 730), fit="cover", radius=16, pad=0)
        cards = beat.get("sidecards", [])
        if len(cards) == 1:
            title, desc, col = cards[0][0], cards[0][1], cards[0][2]
            base.card(canvas, (900, 764, 1848, 940), fill=CARD2, outline=col, radius=20, width=2)
            d.rounded_rectangle((922, 786, 932, 918), radius=5, fill=col)
            d.text((956, 784), title, font=base.font(29, True), fill=col)
            draw_wrapped_lines(d, desc, 956, 836, base.font(22), FG, 850, 32)
        else:
            draw_bottom_cards(canvas, (900, 756, 1848, 942), cards, gap=14)
    elif layout in ("voice_verified", "voice_boundary"):
        left_box = (904, 146, 1330, 952)
        image_card(canvas, beat["images"][0], left_box, label="真实板端硬件 · 2026-12-27", fit="cover", accent=accent,
                   badge=mimic_badge, badge_color="amber")
        draw_sidecards(canvas, (1362, 156, 1848, 942), beat.get("sidecards", []), gap=16, title_size=26, desc_size=19)
    elif layout == "hash":
        left_box = (904, 146, 1350, 952)
        image_card(canvas, beat["images"][0], left_box, label=beat.get("image_label"), fit="contain", accent=accent)
        draw_sidecards(canvas, (1384, 156, 1848, 942), beat.get("sidecards", []), gap=12, title_size=25, desc_size=18)
    elif layout == "arch":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=LINE, radius=24)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "架构一页图"), size=18, fg=accent, fill=(28, 24, 46))
        base.paste_image(canvas, beat["images"][0], (928, 226, 1820, 810), fit="contain", radius=14, pad=4)
        chips = beat.get("overlay_chips", [])
        x = 940
        for label, col in chips:
            w = base.pill(canvas, x, 844, label, size=25, fg=col, fill=(18, 30, 38), outline=col, bold=True)
            x += w + 16
        d.text((940, 904), "来源：docs/MODEL-CONTRIBUTION.md · docs/LOCAL-MODEL.md", font=base.font(17), fill=DIM)
    elif layout == "brand_outro":
        d = ImageDraw.Draw(canvas)
        cx = W // 2
        # Brand name + accent divider + tagline (same anchor in s12a and s12b).
        def center_text(text: str, y: int, f, fill) -> float:
            tw = d.textlength(text, font=f)
            d.text((cx - tw / 2, y), text, font=f, fill=fill)
            return tw
        center_text("灶灵 ZaoLing", 432, base.font(74, True), FG)
        d.rounded_rectangle((cx - 62, 532, cx + 62, 540), radius=4, fill=accent)
        if beat.get("variant", "brand") == "brand":
            center_text(beat.get("slogan", "您的家庭厨房智能助理"), 558, base.font(36, True), FG)
            labels = [("安全巡检", AMBER), ("烹饪教学", COOK), ("语音问答", ACCENT)]
            widths = []
            for label, col in labels:
                f = base.font(28, True)
                widths.append(int(d.textlength(label, font=f)) + 64)
            total_w = sum(widths) + 24 * (len(labels) - 1)
            x = cx - total_w // 2
            for (label, col), w in zip(labels, widths):
                base.pill(canvas, x, 662, label, size=28, fg=col, fill=(13, 38, 36), outline=col, bold=True)
                x += w + 24
            center_text("一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式", 754, base.font(22), DIM)
        else:
            # CTA is its own focal card; s12a already carried the slogan, so no repeated tagline/footer/URL.
            panel = (300, 604, 1620, 900)
            base.card(canvas, panel, fill=(10, 28, 28), outline=accent, radius=26, width=2)
            d = ImageDraw.Draw(canvas)
            pill_text = "开源仓库 · 唯一行动"
            pf = base.font(22, True)
            pw = d.textlength(pill_text, font=pf)
            pill_w = int(pw) + 58
            bx = cx - pill_w // 2
            d.rounded_rectangle((bx, 628, bx + pill_w, 672), radius=22, fill=(15, 48, 44), outline=accent, width=2)
            d.text((bx + 29, 637), pill_text, font=pf, fill=accent)
            center_text("github.com/JaceHo/ZaoLing", 690, base.font(68, True), FG)
            d.rounded_rectangle((cx - 54, 786, cx + 54, 792), radius=3, fill=accent)
            center_text("MIT 开源 · 可复跑测试 / 真板评测 / 证据链", 808, base.font(25), MUTED)
            center_text("GitHub 搜索「灶灵」也能找到", 850, base.font(22), accent)
    elif layout == "cta":
        box = (900, 146, 1848, 952)
        base.card(canvas, box, fill=CARD, outline=ACCENT, radius=24, width=3)
        d = ImageDraw.Draw(canvas)
        base.draw_pill(d, 930, 170, beat.get("source_label", "唯一行动"), size=20, fg=ACCENT, fill=(15, 48, 44), bold=True)
        base.paste_image(canvas, beat["images"][0], (932, 238, 1818, 594), fit="cover", radius=18, pad=0)
        base.card(canvas, (972, 636, 1778, 902), fill=(12, 34, 32), outline=ACCENT, radius=22)
        d.text((1010, 668), "GitHub · MIT 开源", font=base.font(28, True), fill=ACCENT)
        d.text((1010, 722), "github.com/JaceHo/ZaoLing", font=base.font(47, True), fill=FG)
        d.text((1010, 804), "可复跑测试 / 真板评测 / 证据链", font=base.font(25), fill=MUTED)
        d.text((1010, 850), "一个动作：去 GitHub 看开源仓库", font=base.font(21), fill=DIM)
    else:
        raise KeyError(layout)


def brand_outro_canvas() -> Image.Image:
    """Dark brand end-card canvas: #081113 base + centered mint halo + vignette.

    Follows the frame-logo-outro layout contract (deep brand background, subtle
    vignette, centered logo as the only focal point) while keeping ZaoLing's
    existing accent palette.
    """
    canvas = Image.new("RGBA", (W, H), (7, 15, 17, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((W // 2 - 560, -240, W // 2 + 560, 820), fill=(24, 132, 112, 74))
    gd.ellipse((W // 2 - 300, 520, W // 2 + 300, 1040), fill=(18, 86, 78, 36))
    canvas = Image.alpha_composite(canvas, glow.filter(ImageFilter.GaussianBlur(150)))
    # soft vignette at edges
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.rectangle((0, 0, W, 70), fill=(0, 0, 0, 58))
    vd.rectangle((0, H - 80, W, H), fill=(0, 0, 0, 72))
    vd.rectangle((0, 0, 90, H), fill=(0, 0, 0, 48))
    vd.rectangle((W - 90, 0, W, H), fill=(0, 0, 0, 48))
    return Image.alpha_composite(canvas, vignette.filter(ImageFilter.GaussianBlur(80)))


def render_beat_plate(beat: dict, idx: int, total: int, out_png: Path) -> None:
    if beat["layout"] == "brand_outro":
        canvas = brand_outro_canvas()
    else:
        canvas = base.base_canvas(beat["bg"])
    if beat["layout"] == "brand_outro":
        render_visual(canvas, beat)
    elif beat["layout"] in ("hook_hero", "skills_rail"):
        render_visual(canvas, beat)
        micro_header(canvas, idx, total, beat)
        micro_footer(canvas, max(0.0, min(1.0, beat.get("start", 0.0) / TOTAL_S)), beat.get("footer", ""))
    else:
        micro_header(canvas, idx, total, beat)
        draw_left_text(canvas, beat)
        render_visual(canvas, beat)
        micro_footer(canvas, max(0.0, min(1.0, beat.get("start", 0.0) / TOTAL_S)), beat.get("footer", ""))
    canvas.convert("RGB").save(out_png, optimize=True)


def _load_brand_logo_frames() -> list[Image.Image]:
    """Load the 60 RGBA frames of the board-sourced animated app icon."""
    if not BRAND_LOGO_GIF.exists():
        raise RuntimeError(f"animated brand logo missing: {BRAND_LOGO_GIF}")
    im = Image.open(BRAND_LOGO_GIF)
    frames: list[Image.Image] = []
    try:
        for idx in range(getattr(im, "n_frames", 1)):
            im.seek(idx)
            frames.append(im.convert("RGBA").copy())
    finally:
        im.close()
    if not frames:
        raise RuntimeError(f"animated brand logo has no frames: {BRAND_LOGO_GIF}")
    return frames


def _brand_logo_tile(icon_rgba: Image.Image, spec: dict) -> Image.Image:
    """Build one framed badge tile: accent outline + dark backing + RGBA icon."""
    size = int(spec["size"])
    pad = int(spec["pad"])
    radius = int(spec["radius"])
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((2, 2, size - 3, size - 3), radius=radius,
                        fill=(8, 21, 23, 238), outline=ACCENT + (255,), width=3)
    d.rounded_rectangle((9, 9, size - 10, size - 10), radius=max(8, radius - 7),
                        outline=LINE + (220,), width=1)
    inner_size = size - 2 * pad
    tile.alpha_composite(icon_rgba.resize((inner_size, inner_size), Image.LANCZOS), (pad, pad))
    return tile


def build_brand_logo_sequence(seq_dir: Path, nframes: int, spec: dict, global_start_frame: int) -> int:
    """Write nframes RGBA hero badge frames with halo glow, entry bloom + breath.

    The GIF frame index and pulse use the global clock, so the icon animation is
    continuous across s12a -> s12b even though each beat is encoded separately.
    """
    frames = _load_brand_logo_frames()
    tiles = [_brand_logo_tile(f, spec) for f in frames]
    seq_dir.mkdir(parents=True, exist_ok=True)
    n_loop = len(tiles)
    size = int(spec["size"])
    halo = int(spec.get("halo", 0))
    canvas_size = size + 2 * halo
    for j in range(nframes):
        global_t = (global_start_frame + j) / FPS
        icon_idx = int(global_t * BRAND_LOGO_LOOP_FPS + 1e-6) % n_loop
        phase = 2.0 * math.pi * global_t / BRAND_LOGO_LOOP_S
        breath = 1.0 + 0.012 * math.sin(phase)
        if spec.get("entry"):
            p = min(1.0, (j / FPS) / 0.55)
            ease = 1.0 - (1.0 - p) ** 3
            scale = breath * (0.86 + 0.14 * ease)
            alpha = ease
        else:
            scale = breath
            alpha = 1.0
        out = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
        # soft accent halo behind the badge
        glow = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gc = canvas_size // 2
        gr = int(size * 0.50)
        ga = int((62 + 22 * math.sin(phase)) * alpha)
        gd.ellipse((gc - gr, gc - gr, gc + gr, gc + gr), fill=ACCENT + (max(0, ga),))
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
        tile = tiles[icon_idx]
        if abs(scale - 1.0) > 1e-4:
            tile = tile.resize((max(1, int(round(size * scale))), max(1, int(round(size * scale)))), Image.LANCZOS)
        if alpha < 0.999:
            a = tile.getchannel("A").point(lambda v: int(v * alpha))
            tile = tile.copy(); tile.putalpha(a)
        tw = tile.width
        out.alpha_composite(tile, (gc - tw // 2, gc - tw // 2))
        out.save(seq_dir / f"logo_{j:04d}.png", optimize=True)
    return nframes


def encode_plate_with_logo(plate: Path, dur: float, out: Path, *, logo_seq: Path, logo_xy: tuple[int, int],
                           nframes: int, fade_in: bool = False, fade_out: bool = False,
                           zoom: float = 0.00005) -> None:
    """Zoom the static plate, then alpha-composite the animated logo per frame."""
    lx, ly = logo_xy
    main = (
        f"[0:v]scale=3840:2160:flags=lanczos,"
        f"zoompan=z='min(zoom+{zoom:.5f},1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={nframes}:s={W}x{H}:fps={FPS}[bg];"
        f"[1:v]format=rgba[lg];"
        f"[bg][lg]overlay={lx}:{ly}:shortest=1:format=auto[v0]"
    )
    post: list[str] = []
    if fade_in:
        post.append("fade=t=in:st=0:d=0.4")
    if fade_out:
        post.append(f"fade=t=out:st={max(0.0, dur - 0.5):.2f}:d=0.5")
    post.append("format=yuv420p")
    filter_complex = main + ";[v0]" + ",".join(post) + "[v]"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(plate),
        "-framerate", str(FPS), "-start_number", "0",
        "-i", str(logo_seq / "logo_%04d.png"),
        "-filter_complex", filter_complex, "-map", "[v]",
        "-frames:v", str(nframes), "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-an", str(out),
    ]
    subprocess.run(cmd, check=True)


def _probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ]).decode("utf-8", "replace").strip()
    return float(out)


def _tts_text(b: dict) -> str | None:
    """Narration text spoken by Edge-TTS; explicit None = use real clip audio only."""
    if "tts_text" in b:
        return b["tts_text"]
    return b["vo"]


def _tts_window(b: dict) -> tuple[float, float]:
    """Relative TTS start/end window inside a beat (s)."""
    start_rel = float(b.get("vo_start", VO_LEAD))
    end_rel = float(b["duration"]) - 0.03
    if b.get("vo_max_dur") is not None:
        end_rel = min(end_rel, start_rel + float(b["vo_max_dur"]))
    return start_rel, end_rel


def synthesize_tts_lines(beats: list[dict]) -> dict[str, dict]:
    """Synthesize TTS narration lines with local Edge-TTS (via VXO TTS client).

    Beats with ``tts_text: None`` (real-dialogue beats) are skipped so the
    anonymized original clip audio can play without narrator overlap. Never
    falls back to macOS say/Tingting. Reuses the run folder only when the
    cached tts_manifest matches the exact current text/voice/speed.
    """
    tts_beats = [b for b in beats if _tts_text(b)]
    lines = []
    for b in tts_beats:
        start_rel, end_rel = _tts_window(b)
        lines.append({
            "id": b["id"],
            "text": _tts_text(b),
            "start_s": round(float(b["start"]) + start_rel, 3),
            "slot_end_s": round(float(b["start"]) + end_rel, 3),
        })
    TTS_LINES.parent.mkdir(parents=True, exist_ok=True)
    TTS_LINES.write_text(json.dumps(lines, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def load_cached() -> dict[str, dict] | None:
        mf = TTS_DIR / "tts_manifest.json"
        if not mf.exists():
            return None
        try:
            data = json.loads(mf.read_text(encoding="utf-8"))
        except Exception:
            return None
        cached = {x["id"]: x for x in data.get("lines", [])}
        # A cache with extra old real-audio beats is valid; only current lines must match.
        sub = {}
        for b in tts_beats:
            rec = cached.get(b["id"])
            if not rec or rec.get("text") != _tts_text(b):
                return None
            if data.get("voice") != TTS_VOICE or abs(float(data.get("speed", 0)) - TTS_SPEED) > 1e-6:
                return None
            if not (ROOT / rec["file"]).exists():
                return None
            if abs(float(rec.get("duration_s", 0)) - _probe_duration(ROOT / rec["file"])) > 0.05:
                return None
            sub[b["id"]] = rec
        return sub

    cached = load_cached() if os.getenv("ZAOLING_REUSE_TTS", "1") != "0" else None
    if cached is not None:
        print(f"TTS cache hit: {TTS_DIR.relative_to(ROOT)} ({len(cached)} lines, voice={TTS_VOICE}, speed={TTS_SPEED})")
        return cached

    tts_script = Path.home() / "cowork" / "skills" / "vxo" / "scripts" / "vxo_tts.py"
    if not tts_script.exists():
        raise RuntimeError(f"Edge-TTS client not found: {tts_script}")
    cmd = [
        sys.executable, str(tts_script), "--project", str(ROOT),
        "--lines", str(TTS_LINES), "--voice", TTS_VOICE,
        "--speed", f"{TTS_SPEED:.2f}", "--run-id", TTS_RUN_ID, "--strict-fit",
    ]
    print("TTS synth:", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=str(ROOT), text=True, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(
            "Edge-TTS synthesis failed (no fallback to system say/Tingting).\n"
            f"stdout:\n{proc.stdout[-1500:]}\nstderr:\n{proc.stderr[-1500:]}"
        )
    manifest = json.loads((TTS_DIR / "tts_manifest.json").read_text(encoding="utf-8"))
    cached = {x["id"]: x for x in manifest["lines"]}
    if len(cached) != len(tts_beats) or manifest.get("overflow_count", 1) != 0:
        raise RuntimeError(f"TTS manifest incomplete/overflowed: {len(cached)} lines, overflow={manifest.get('overflow_count')}")
    print(f"TTS done: {len(cached)} lines -> {TTS_DIR.relative_to(ROOT)}")
    return cached


def make_vo_beat_wav(tts_wav: Path, tts_dur: float, dur: float, out_wav: Path, *, lead: float = VO_LEAD,
                     max_end: float | None = None) -> tuple[float, float]:
    if tts_dur + lead > dur - 0.04:
        raise RuntimeError(f"VO too long for beat ({tts_dur:.2f}s + lead {lead:.2f}s vs beat {dur:.2f}s): {tts_wav.name}")
    if max_end is not None and lead + tts_dur > max_end + 0.02:
        raise RuntimeError(f"VO overflows window ({tts_dur:.2f}s + lead {lead:.2f}s > {max_end:.2f}s): {tts_wav.name}")
    delay_ms = int(round(lead * 1000))
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(tts_wav),
        "-af", f"aresample=48000,adelay={delay_ms}:all=1,apad=whole_dur={dur:.3f},atrim=0:{dur:.3f}",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True)
    return lead, tts_dur


def build_trimmed_clip(clip: Path, segments: list[list[float]], out: Path) -> None:
    """Build a video-only clip by joining source time ranges (silent gaps trimmed)."""
    k = len(segments)
    parts = [f"[0:v]trim=start={float(st):.3f}:end={float(en):.3f},setpts=PTS-STARTPTS[v{i}]"
             for i, (st, en) in enumerate(segments)]
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0[v]"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-filter_complex", fc,
        "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", str(out),
    ], check=True)


def extract_real_beat_audio(clip: Path, start: float, dur: float, out_wav: Path,
                           *, segments: list[list[float]] | None = None,
                           parts: list[dict] | None = None) -> None:
    """Mix speaker-aware real clip audio for one beat.

    Source shots were rebuilt speaker-aware: user-voice segments carry one
    1.12x pitch/formant anonymization pass; ZaoLing app/board reply segments
    keep original pitch/formant. Here only ``speaker == "user"`` parts get the
    extra 1.08x pass (cumulative ~1.21x); app/ambient parts use extra_shift=1.0
    and are only resampled/level-matched. Beat-level loudnorm changes gain
    only, never pitch. Parts are concatenated in timeline order; their
    durations must sum to the beat duration.
    """
    if not parts:
        raise RuntimeError("real_audio beat requires explicit audio_parts")
    part_files: list[Path] = []
    total = 0.0
    for idx, part in enumerate(parts):
        src = Path(part.get("source", clip))
        if not src.is_absolute():
            src = ROOT / src
        st, en = float(part["start"]), float(part["end"])
        seg_dur = round(en - st, 6)
        if seg_dur <= 0:
            raise RuntimeError(f"invalid audio part: {part}")
        total += seg_dur
        extra = float(part.get("extra_shift", 1.0))
        pf = out_wav.parent / f"{out_wav.stem}_part{idx}.wav"
        filt = (f"[0:a]aresample=48000,atrim=start={st:.3f}:end={en:.3f},"
                f"asetpts=PTS-STARTPTS")
        if extra > 1.000001:
            filt += (f",highpass=f=80,afftdn=nr=14:nf=-40:tn=1,"
                     f"asetrate=48000*{extra:.4f},atempo={1.0 / extra:.6f}")
        filt += (f",apad=whole_dur={seg_dur:.3f},atrim=0:{seg_dur:.3f},"
                 f"afade=t=in:st=0:d=0.008,"
                 f"afade=t=out:st={max(0.0, seg_dur - 0.008):.3f}:d=0.008[a]")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vn",
            "-filter_complex", filt, "-map", "[a]", "-ar", "48000", "-ac", "2",
            "-c:a", "pcm_s16le", str(pf),
        ], check=True)
        part_files.append(pf)
    if abs(total - dur) > 0.03:
        raise RuntimeError(f"audio_parts total {total:.3f}s != beat {dur:.3f}s")
    inputs: list[str] = []
    for pf in part_files:
        inputs += ["-i", str(pf)]
    concat = "".join(f"[{i}:a]" for i in range(len(part_files)))
    fc = (concat + f"concat=n={len(part_files)}:v=0:a=1,"
          f"loudnorm=I={REAL_AUDIO_TARGET_LUFS}:TP=-2:LRA=11,aresample=48000,"
          f"apad=whole_dur={dur:.3f},atrim=0:{dur:.3f},"
          f"afade=t=in:st=0:d=0.03,"
          f"afade=t=out:st={max(0.0, dur - 0.05):.3f}:d=0.05[aout]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error"] + inputs + [
        "-filter_complex", fc, "-map", "[aout]", "-ar", "48000", "-ac", "2",
        "-c:a", "pcm_s16le", str(out_wav),
    ], check=True)


def mix_beat_audio(tts_wav: Path, real_wav: Path, dur: float, out_wav: Path) -> None:
    """Mix non-overlapping TTS bridge + real clip audio for one beat."""
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(tts_wav), "-i", str(real_wav),
        "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "[a]", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True)


def measure_ebur128(path: Path) -> tuple[float, float]:
    """Return (integrated LUFS, true peak dBFS) via ffmpeg ebur128."""
    proc = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-filter_complex", "ebur128=peak=true", "-f", "null", "-",
    ], text=True, capture_output=True)
    text = proc.stderr
    m = re.search(r"Integrated loudness:\s*\n\s*I:\s*(-?[0-9.]+)\s*LUFS", text)
    p = re.search(r"True peak:\s*\n\s*Peak:\s*(-?[0-9.]+)\s*dBFS", text)
    if not m or not p:
        raise RuntimeError(f"Could not parse ebur128 output for {path}")
    return float(m.group(1)), float(p.group(1))


def mix_audio_master(video_full: Path, audio_full: Path, bed: Path, out_mp4: Path, tmp: Path, *, bed_target_lufs: float = -20.5,
                     voice_target_lufs: float = -16.0, final_target_lufs: float = -14.0) -> dict:
    vo_i, vo_tp = measure_ebur128(audio_full)
    bed_i, bed_tp = measure_ebur128(bed)
    gain_vo = voice_target_lufs - vo_i
    gain_bed = bed_target_lufs - bed_i
    pre = tmp / "mix_pre.wav"
    fc = (
        f"[0:a]volume={gain_vo:.2f}dB,alimiter=limit=0.84:level=false[vo];"
        f"[vo]asplit=2[vo_mix][vo_sc];"
        f"[1:a]volume={gain_bed:.2f}dB[bed];"
        f"[bed][vo_sc]sidechaincompress=threshold=0.022:ratio=4:attack=18:release=420:makeup=1[duck];"
        f"[vo_mix][duck]amix=inputs=2:duration=first:normalize=0[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(audio_full), "-i", str(bed),
        "-filter_complex", fc, "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(pre),
    ], check=True)
    master = tmp / "mix_master.wav"
    # Final true-peak-safe loudness normalization: aim -14.0 LUFS at <= -2.2 dBTP pre-AAC to hold <= -1 dBTP after AAC.
    ln_target = final_target_lufs - 0.1
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(pre),
        "-af", f"loudnorm=I={ln_target:.1f}:TP=-2.2:LRA=9",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(master),
    ], check=True)
    final_i, final_tp = measure_ebur128(master)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(video_full), "-i", str(master),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart", str(out_mp4),
    ], check=True)
    return {
        "vo_in_lufs": round(vo_i, 2), "vo_true_peak_db": round(vo_tp, 2),
        "bed_in_lufs": round(bed_i, 2), "bed_true_peak_db": round(bed_tp, 2),
        "bed_target_lufs": bed_target_lufs, "voice_target_lufs": voice_target_lufs,
        "final_lufs": round(final_i, 2), "final_true_peak_db": round(final_tp, 2),
        "final_master": f"loudnorm=I={ln_target:.1f}:TP=-2.2:LRA=9 (pre-AAC; extra headroom holds muxed AAC true peak to -1.9 dBFS)",
        "gain_vo_db": round(gain_vo, 2), "gain_bed_db": round(gain_bed, 2),
        "ducking": "sidechaincompress threshold=0.022 ratio=4 attack=18ms release=420ms",
    }


def write_srt(beats: list[dict], vo_report: list[tuple], out: Path) -> None:
    lines: list[str] = []
    for i, b in enumerate(beats):
        vd = vo_report[i][2]
        lead = vo_report[i][3] if len(vo_report[i]) > 3 else 0.0
        start = float(b["start"]) + float(lead)
        end = min(float(b["end"]), start + float(vd if vd else b["duration"]))
        lines += [str(i + 1), f"{base.srt_timestamp(start)} --> {base.srt_timestamp(end)}", b["vo"], ""]
    out.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def make_contact_sheet(video: Path, tmp: Path, total_dur: float, beats: list[dict]) -> None:
    cols, rows = 6, 6
    tw, th, label_h, gap = 368, 207, 40, 12
    cw, ch = tw + gap, th + label_h + gap
    top = 104
    sheet_w = cols * cw + gap
    sheet_h = top + rows * ch + gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), BG)
    d = ImageDraw.Draw(sheet)
    logo = base.BRAND / "zaoling-icon-1024.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((44, 44), Image.LANCZOS)
        sheet.paste(lg, (gap + 4, 24), lg)
    d.text((gap + 60, 20), f"灶灵 ZaoLing · {total_dur:.1f}s · {N_BEATS} micro-beats（手动微切版）", font=base.font(26, True), fill=FG)
    d.text((gap + 62, 60), "2027-01-01 · 多功能厨房 Agent，巡检 / 烹饪 / 语音，三技能助理 · 安全巡检 / 烹饪教学 / 语音问答 · 每拍 <=8s", font=base.font(17), fill=MUTED)
    for i, b in enumerate(beats):
        t = b["start"] + b["duration"] / 2
        fp = tmp / f"mid_{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video),
                        "-frames:v", "1", "-q:v", "2", str(fp)], check=True)
        r, c = divmod(i, cols)
        x = gap + c * cw
        y = top + r * ch
        img = Image.open(fp).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(img, (x, y))
        d.rounded_rectangle((x, y + th, x + tw, y + th + label_h - 6), radius=0, fill=CARD2)
        col = AMBER if b.get("mimic") else ACCENT
        d.text((x + 10, y + th + 8), f"{i+1:02d} {b['id']} {b['title'][:18]}", font=base.font(15, True), fill=FG)
        d.text((x + tw - 46, y + th + 8), f"{b['duration']:.1f}s", font=base.font(14), fill=col)
    sheet.save(CONTACT_PNG, optimize=True)


def main() -> int:
    t = 0.0
    for b in BEATS:
        b["start"] = t
        t += b["duration"]
        b["end"] = t
    total = t
    assert abs(total - TOTAL_S) < 0.01, total
    assert len(BEATS) == N_BEATS, len(BEATS)
    assert all(b["duration"] <= 8.0 + 1e-6 for b in BEATS)
    print(f"timeline total = {total:.1f}s, beats = {len(BEATS)}")

    tmp = Path(tempfile.mkdtemp(prefix="zaoling_showcase_micro_"))
    print("build temp:", tmp)
    try:
        plates: dict[str, Path] = {}
        for i, b in enumerate(BEATS):
            p = tmp / f"{i:02d}_{b['id']}.png"
            render_beat_plate(b, i + 1, len(BEATS), p)
            plates[b["id"]] = p
        print("plates rendered:", len(plates))

        clips: list[Path] = []
        wavs: list[Path] = []
        vo_report: list[tuple] = []
        beat_audio_info: dict[str, dict] = {}
        tts_lines = synthesize_tts_lines(BEATS)
        for i, b in enumerate(BEATS):
            bid = b["id"]
            out_clip = tmp / f"beat_{i:02d}_{bid}.mp4"
            fade_in = i == 0
            fade_out = i == len(BEATS) - 1
            nframes = int(round(b["end"] * FPS)) - int(round(b["start"] * FPS))
            beat_clip = b.get("video")
            beat_start = float(b.get("video_start", 0.0))
            if b.get("video_segments"):
                beat_clip = tmp / f"seg_{i:02d}_{bid}.mp4"
                build_trimmed_clip(b["video"], b["video_segments"], beat_clip)
                beat_start = 0.0
            if b["layout"] == "step_clip":
                base.encode_video_plate(plates[bid], CLIPS / "d7_board_done_20261227.mp4", (1010, 250, 1790, 900),
                                        b["duration"], out_clip, frames=nframes)
            elif b["layout"] == "board_video_bottom":
                base.encode_video_plate(plates[bid], beat_clip, (920, 160, 1832, 672),
                                        b["duration"], out_clip, frames=nframes,
                                        start=beat_start)
            elif b["layout"] == "phone_video_sidecards":
                base.encode_video_plate(plates[bid], b["video"], (1210, 150, 1772, 932),
                                        b["duration"], out_clip, frames=nframes,
                                        start=float(b.get("video_start", 0.0)))
            else:
                zoom = 0.00004 if b["layout"] == "brand_outro" else (0.00005 if b["layout"] in ("arch", "hook", "cta") else 0.00009)
                logo_spec = BRAND_LOGO_OVERLAY.get(bid)
                if logo_spec is not None:
                    logo_seq = tmp / f"logo_frames_{i:02d}_{bid}"
                    global_start_frame = int(round(b["start"] * FPS))
                    build_brand_logo_sequence(logo_seq, nframes, logo_spec, global_start_frame)
                    half = (int(logo_spec["size"]) // 2) + int(logo_spec.get("halo", 0))
                    cx0, cy0 = logo_spec["center"]
                    encode_plate_with_logo(plates[bid], b["duration"], out_clip, logo_seq=logo_seq,
                                           logo_xy=(cx0 - half, cy0 - half), nframes=nframes,
                                           fade_in=fade_in, fade_out=fade_out, zoom=zoom)
                else:
                    base.encode_plate(plates[bid], b["duration"], out_clip, fade_in=fade_in, fade_out=fade_out,
                                      zoom=zoom, frames=nframes)
            clips.append(out_clip)
            d = base.probe_duration(out_clip)
            if abs(d - b["duration"]) > 0.09:
                print(f"WARNING beat {bid} duration {d:.3f} != target {b['duration']:.2f}")

            tts = tts_lines.get(bid)
            real_wav = None
            if b.get("real_audio"):
                real_wav = tmp / f"real_{i:02d}_{bid}.wav"
                extract_real_beat_audio(b["video"], float(b.get("video_start", 0.0)), b["duration"], real_wav,
                                        segments=b.get("video_segments"), parts=b.get("audio_parts"))
            wav = tmp / f"vo_{i:02d}_{bid}.wav"
            tts_lead = 0.0
            tts_dur_actual = None
            if tts is not None:
                tts_wav = ROOT / tts["file"]
                tts_dur = float(tts["duration_s"])
                start_rel, end_rel = _tts_window(b)
                tts_only = tmp / f"tts_{i:02d}_{bid}.wav"
                tts_lead, tts_dur_actual = make_vo_beat_wav(tts_wav, tts_dur, b["duration"], tts_only,
                                                           lead=start_rel, max_end=end_rel)
                if real_wav is not None:
                    mix_beat_audio(tts_only, real_wav, b["duration"], wav)
                else:
                    wav = tts_only
            elif real_wav is not None:
                wav = real_wav
            else:
                raise RuntimeError(f"beat {bid} has neither TTS nor real audio")
            if b.get("real_audio"):
                srt_duration, srt_lead = float(b["duration"]), 0.0
            else:
                srt_duration, srt_lead = float(tts_dur_actual or 0.0), float(tts_lead)
            vo_report.append((bid, TTS_SPEED if tts is not None else "real-anon", srt_duration, srt_lead))
            audio_parts_meta = []
            part_cursor = 0.0
            src_rel = str(b["video"].relative_to(ROOT)) if b.get("video") else None
            for part in (b.get("audio_parts") or []):
                extra = float(part.get("extra_shift", 1.0))
                speaker = part.get("speaker", "real")
                part_dur = round(float(part["end"]) - float(part["start"]), 3)
                audio_parts_meta.append({
                    "speaker": speaker,
                    "source": part.get("source", src_rel),
                    "source_range_s": [round(float(part["start"]), 3), round(float(part["end"]), 3)],
                    "beat_offset_s": round(part_cursor, 3),
                    "beat_end_s": round(part_cursor + part_dur, 3),
                    "duration_s": part_dur,
                    "extra_shift": extra,
                    "cumulative_shift": round(1.12 * extra, 3) if speaker == "user" else 1.0,
                    "anonymized": speaker == "user",
                })
                part_cursor += part_dur
            beat_audio_info[bid] = {
                "tts": tts is not None,
                "tts_text": _tts_text(b),
                "tts_lead_s": round(tts_lead, 3) if tts is not None else None,
                "tts_duration_s": round(tts_dur_actual, 3) if tts_dur_actual is not None else None,
                "real_audio": bool(b.get("real_audio")),
                "audio_source": src_rel if b.get("real_audio") else None,
                "audio_window_s": (([float(b["video_segments"][0][0]), float(b["video_segments"][-1][1])] if b.get("video_segments") else
                                    [round(float(b.get("video_start", 0.0)), 3),
                                     round(float(b.get("video_start", 0.0)) + float(b["duration"]), 3)])
                                   if b.get("real_audio") else None),
                "video_segments_s": b.get("video_segments"),
                "audio_parts": audio_parts_meta,
                "anon_scope": "user_voice_only" if b.get("real_audio") else None,
                "anon_extra_shift": REAL_AUDIO_EXTRA_SHIFT if b.get("real_audio") else None,
                "cumulative_anon_shift": round(1.12 * REAL_AUDIO_EXTRA_SHIFT, 3) if b.get("real_audio") else None,
                "app_voice_shift": APP_VOICE_SHIFT if b.get("real_audio") else None,
            }
            wavs.append(wav)
            if b.get("real_audio") and tts is not None:
                desc = (f"real-speaker-split({b['duration']:.2f}s; user~{1.12 * REAL_AUDIO_EXTRA_SHIFT:.2f}x, "
                        f"app={APP_VOICE_SHIFT:.2f}x) + TTS bridge({tts_dur_actual:.2f}s @ {tts_lead:.2f}s)")
            elif b.get("real_audio"):
                desc = (f"real-speaker-split only ({b['duration']:.2f}s; user voice ~"
                        f"{1.12 * REAL_AUDIO_EXTRA_SHIFT:.2f}x, app voice original {APP_VOICE_SHIFT:.2f}x)")
            else:
                desc = f"voice={TTS_VOICE} speed={TTS_SPEED:.2f} dur={tts_dur_actual:.2f}s"
            print(f"AUDIO {bid:5s} {desc} / beat={b['duration']:.2f}s")

        video_full = tmp / "full_video.mp4"
        audio_full = tmp / "full_voice.wav"
        base.concat_media(clips, video_full, audio=False)
        base.concat_media(wavs, audio_full, audio=True)
        bed = showcase_music.make_music_bed(total, tmp / "music_bed.wav")
        mix_stats = mix_audio_master(video_full, audio_full, bed, OUT_MP4, tmp)
        print("audio mix:", json.dumps(mix_stats, ensure_ascii=False))
        final_dur = base.probe_duration(OUT_MP4)
        print(f"final: {OUT_MP4}  duration={final_dur:.3f}s  size={OUT_MP4.stat().st_size}")

        make_contact_sheet(OUT_MP4, tmp, final_dur, BEATS)
        write_srt(BEATS, vo_report, SRT_PATH)

        def beat_meta(i: int, b: dict) -> dict:
            ai = beat_audio_info[b["id"]]
            return {
                "index": i + 1, "id": b["id"], "parent_scene": b["parent"], "title": b["title"],
                "start_s": round(b["start"], 2), "end_s": round(b["end"], 2),
                "duration_s": b["duration"], "role": b["role"], "kicker": b["kicker"],
                "mimic": bool(b.get("mimic", False)), "layout": b["layout"],
                "material": b["material"], "vo": b["vo"], "tts_text": ai["tts_text"],
                "on_screen_text": b["on_screen_text"],
                "takeaway": b.get("takeaway", ""), "notes": b.get("notes", ""),
                "vo_voice": TTS_VOICE if ai["tts"] else "real-clip-speaker-aware",
                "vo_speed": TTS_SPEED if ai["tts"] else None,
                "vo_start_s": ai["tts_lead_s"],
                "vo_duration_s": ai["tts_duration_s"],
                "real_audio": ai["real_audio"],
                "audio_source": ai["audio_source"],
                "audio_window_s": ai["audio_window_s"],
                "video_segments_s": ai["video_segments_s"],
                "audio_parts": ai["audio_parts"],
                "anon_scope": ai["anon_scope"],
                "anon_extra_shift": ai["anon_extra_shift"],
                "cumulative_anon_shift": ai["cumulative_anon_shift"],
                "app_voice_shift": ai["app_voice_shift"],
                "brand_logo_animated": b["id"] in BRAND_LOGO_OVERLAY,
            }

        real_beat_ids = [b["id"] for b in BEATS if b.get("real_audio")]
        tts_bridge_ids = [b["id"] for b in BEATS if b.get("real_audio") and _tts_text(b) is not None]
        skipped_tts_ids = [b["id"] for b in BEATS if _tts_text(b) is None]
        mimic_segments = [
            {"id": b["id"], "start_s": round(b["start"], 2), "end_s": round(b["end"], 2),
             "label": "MOTION MIMIC · 示意补位"}
            for b in BEATS if b.get("mimic")
        ]
        meta = {
            "schema": "zaoling.showcase_film.microbeats.v1",
            "date": "2026-12-29",
            "repo": "JaceHo/ZaoLing",
            "output": str(OUT_MP4.relative_to(ROOT)),
            "duration_s": round(final_dur, 3),
            "timeline_target_s": round(total, 2),
            "resolution": "1920x1080",
            "fps": FPS,
            "voice": f"edge-tts-local {TTS_VOICE} ({TTS_MODEL}, speed {TTS_SPEED:.2f}) narration on {len(tts_lines)} beats (skipped TTS: {', '.join(skipped_tts_ids) or 'none'}; short TTS bridges: {', '.join(tts_bridge_ids) or 'none'}) + speaker-aware real clip audio on {', '.join(real_beat_ids)}: user voice pitch/formant anonymized ~{1.12 * REAL_AUDIO_EXTRA_SHIFT:.2f}x cumulative; ZaoLing app/board replies kept at original pitch/formant (shift 1.0x); neural, not system TTS",
            "music_bed": "original deterministic layered BGM (warm pad + felt keys + pluck arpeggio + round bass + soft shaker/kick); bed target -20.5 LUFS, sidechain ducked under VO; final -14 LUFS target",
            "brand_animation": {
                "asset": str(BRAND_LOGO_GIF.relative_to(ROOT)),
                "lottie_source": "board_app/icon.json",
                "same_as": "board launcher Lottie icon / README header GIF (60 RGBA frames, 25fps, 2.4s loop)",
                "loop_s": BRAND_LOGO_LOOP_S,
                "rendered_beats": list(BRAND_LOGO_OVERLAY.keys()),
                "placements": {
                    bid: {
                        "center": list(spec["center"]),
                        "size": spec["size"],
                        "halo": spec.get("halo", 0),
                        "entry_animation": bool(spec.get("entry")),
                        "overlay_xy": [spec["center"][0] - (spec["size"] // 2 + spec.get("halo", 0)),
                                       spec["center"][1] - (spec["size"] // 2 + spec.get("halo", 0))],
                    }
                    for bid, spec in BRAND_LOGO_OVERLAY.items()
                },
                "compositing": "Centered RGBA hero badge frames with soft accent halo, entry bloom + breath, alpha-composited onto the zoomed plate per video frame before H.264 encode; animation clock is global and continuous across s12a -> s12b",
                "frame_phase_rule": "icon_frame = floor(global_start_frame / 24fps * 25fps) % 60",
            },
            "tts": {
                "provider": "edge-tts-local",
                "service": TTS_SERVICE,
                "voice": TTS_VOICE,
                "model": TTS_MODEL,
                "speed": TTS_SPEED,
                "run_dir": str(TTS_DIR.relative_to(ROOT)),
                "lines_json": str(TTS_LINES.relative_to(ROOT)),
                "voice_lead_s": VO_LEAD,
                "line_count": len(tts_lines),
                "skipped_tts_beats": [b["id"] for b in BEATS if _tts_text(b) is None],
                "overflow_count": 0,
            },
            "real_audio": {
                "beats": [b["id"] for b in BEATS if b.get("real_audio")],
                "speaker_aware": True,
                "user_voice_shift": round(1.12 * REAL_AUDIO_EXTRA_SHIFT, 3),
                "app_voice_shift": APP_VOICE_SHIFT,
                "method": "speaker-aware segment mix from rebuilt source shots: user-voice parts get an extra 1.08x pass via aresample=48000, highpass=f=80, afftdn=nr=14:nf=-40:tn=1, asetrate=48000*1.08, atempo=0.925926 on top of the shot's 1.12x (cumulative ~1.21x, duration preserved); ZaoLing app/board reply parts use extra_shift=1.0 on original-pitch shot audio (no pitch/formant processing); beat-level loudnorm=I=-18:TP=-2:LRA=11 changes gain only",
                "privacy_note": "only the user's own voice is pitch/formant anonymized; ZaoLing app responses keep original pitch/formant; no raw un-anonymized user voice enters the final mix",
            },
            "audio_mix": mix_stats,
            "contact_sheet": str(CONTACT_PNG.relative_to(ROOT)),
            "subtitles": str(SRT_PATH.relative_to(ROOT)),
            "sha256": base.sha256_file(OUT_MP4),
            "size_bytes": OUT_MP4.stat().st_size,
            "cro_review": "docs/CRO-SHOWCASE-VIDEO-2026-12-28.md",
            "vxo_audit": "docs/VXO-AUDIT-SHOWCASE-2026-12-28.md",
            "vxo_plan_manifest": ".vxo/optimize/optimized_manifest.json",
            "microbeats": True,
            "scenes": [beat_meta(i, b) for i, b in enumerate(BEATS)],
            "mimic_segments": mimic_segments,
            "limitations": [
                "Film is the 32-micro-beat showcase cut exported as non-draft `video/zaoling_showcase_20261230_final.mp4` (s05 danger chain wired 2026-12-30). The older `video/zaoling_showcase_hybrid_draft_20261228.mp4` remains as the pre-wiring snapshot only.",
                "No labeled MOTION MIMIC beats remain: former voice mimics s09a/b/c/d (17.5s) are replaced by real raw-derived voice clips (s09a 7.5s meal-memory Q&A from d7cb; s09b 3.65s 巡检模式 switch from 223344; s09c 5.7s sequential dish change + 开始教学 from 234535) and s09d 3.8s is a real board voice-mode UI screenshot with honest boundary cards (built-in-mic barge-in still not passed). Total 15 real-audio beats + 17 Edge-TTS narration beats; no TTS bridge on real-audio beats; user voice anonymized ~1.21x cumulative, ZaoLing replies original pitch 1.0x. s07b/s07c use real board clip video/shots/07c_suspend_resume.mp4 (2026-12-29, 16.0s, 2 x 8.0s split; crop/deshake/denoise; human voice 先停一下 → 回来继续, step 1/5 + timer 10:00 → 9:41); real board/console/phone stills and s07a completion clip are used elsewhere; no fake board recordings.",
                "s03a-c uses the real board patrol clip video/shots/02.mp4 (2026-12-29, crop/deshake/denoise to 1920x1080, 15.5s; all three targets [OK] after 20:47 refresh); s03a includes the real voice interaction (user 自动巡检 → ZaoLing 好，马上开始巡检; user voice anonymized, board reply original pitch). s05a-c uses the real 2026-12-30 danger chain: 04a_danger_board.mp4 (true danger red screen; board logs record voice_callout + user voice ack; the phone recording did not capture the shout audio), 04b_danger_push.mp4 (real phone Feishu danger push, 8.0s, phone-screen crop, no hand/personal avatar/token), and 05_danger_ack.mp4 (danger red screen → voice ack → 已确认在场 90s green frame; board audit feedback.source=voice); phone remote confirmation remains planned. s05d uses video/shots/03.mp4 (2026-12-29 real board voice mode: 小灵 wake word → 你问 今天厨房怎么样 → 灶灵回答 今天家里一切正常，不过灶台电线有点乱，记得收拾一下哦；最近话题 切到烹饪 · 食材 16 样; board is asked, not claimed proactive). s07b/s07c use video/shots/07c_suspend_resume.mp4 (real board task suspend/resume 2026-12-29; 16.0s split into 2 x 8.0s micro-beats). Now also wired: 10_manual_patrol_voice.mp4 (s04a: real board manual-patrol voice request + phone drill), 09_manual_patrol_merge.mp4 (s04b: real phone Feishu manual-patrol danger push, 5.15s), 10_cook_recommend.mp4 (s06b: user asks recommendation + board lists 3 dishes), 10_cook_timer_voice.mp4 (s07a: user pauses timer + board replies with remaining time), audio-only real user explanation clips 10_danger_voice.m4a (s05a/b: leaving kitchen / hot stove / 15s escalation) and 10_admin_voice.m4a (s10a: admin console resume + hash verification; video/audio are from the same phone recording but not frame-synced). Still missing: 06_usb_barge.mp4 (QA USB barge-in), W2 6-scene kitchen labelled set strict gate, W6 24h soak completion, and longer power-save test.",
                "Built-in mic acoustic barge-in failed the 2026-12-27 retest; only near-end QA USB barge-in and sequential multi-turn are claimed.",
                "Phone remote confirmation remains planned; /control page is remote viewing/control only. Manual patrol does not use fixed-camera temporal state; each photo is a separate point merged into one report.",
                "Nutrition UI screenshot in s08a/b/c uses board-rendered sample data (not a real user's diet); estimates are rough ±30%, non-medical, and only confirmed meals are logged.",
                "Live admin records page (2026-12-28) shows 1558 audit rows with hash chain OK and 5 photo-hash mismatches actively flagged for manual review; it stays visible, not staged.",
                "Timeline is 178.0s target / ~177.85s muxed (<=180s); s01 split is 2.8s + 3.2s so the identity hook lands in <=3s; s04a/s04b/s05a/s05b/s06b/s07a/s10a were tightened to 6.5s/5.15s/3.1s/3.8s/6.2s/7.5s/7.5s; s09a-d real-voice replacement is 7.5s/3.65s/5.7s/3.8s, while s07b/s07c keep 2 x 8.0s real board task-suspend/resume micro-beats (07c_suspend_resume.mp4).",
                "2027-01-01 audio v2.1 speaker-aware + s03a voice interaction (historical baseline; superseded by the v3 real-voice expansion bullet below): restored real clip audio on s03a (02.mp4 0.75-7.75s video; user 自动巡检 1.95-3.35s anonymized ~1.21x cumulative + ZaoLing reply 好，马上开始巡检 5.70-7.80s original pitch 1.0x; user laugh 4.9-5.6s omitted from the film and replaced with same-clip room tone 7.95-10.25s; source 02.mp4 audio rebuilt speaker-aware, user segments 1.12x, board reply untouched), s05c (05_danger_ack.mp4 3.7-5.2s user voice ack + 7.0-11.8s green 已确认在场 ambient, 1.8s silent wait trimmed, 6.3s total), s05d (03.mp4 16.5-23.9s: ZaoLing answer 16.5-21.5s original pitch + user thanks 21.5-23.9s), s07b (07c_suspend_resume.mp4 0-8.0s: user 先停一下 0-1.25s + board reply 1.25-8.0s), s07c (07c_suspend_resume.mp4 8.0-16.0s: user 回来继续 8.0-9.4s + board reply 9.4-16.0s); only user-voice segments carry pitch/formant anonymization (~1.21x cumulative; source shots rebuilt at 1.12x user only + extra 1.08x), while ZaoLing app/board reply segments keep original pitch/formant (1.0x). TTS narration is skipped on s03a/s05c/s05d and shortened to non-overlapping bridges on s07b/s07c. s05d clip window does not contain the earlier wake-word/question audio (covered by UI/sidecard context), and s05a phone audio did not capture the board shout.",
                "2027-01-01 audio v3 real-voice expansion (historical baseline, superseded by the v4 s09 real-voice replacement below): 12 real-audio beats carried genuine user↔ZaoLing interactions (s03a/s04a/s04b/s05a/s05b/s05c/s05d/s06b/s07a/s07b/s07c/s10a) vs 5 in audio v2.1; 20 beats used Edge-TTS narration; the v3 cut was 174.703s / 36,004,876B / SHA-256 16dc9620de94234722efa34eba00a303a155623e689d53ac6a17455bfe8ee19d. All user-voice segments are anonymized (~1.21x cumulative pitch/formant), ZaoLing app/board replies stay at original pitch/formant 1.0x; s10a audio/video are cut from the same phone recording but are not frame-synced. Multiple voices are sequenced, never played in parallel, so each user request and app reply stays intelligible. VXO/audit packages final/ and attic/ stay local-only (gitignored), not pushed to GitHub.",
                "2027-01-01 audio v4 s09 real-voice replacement (historical baseline; superseded by the v6 audio privacy fix below): 15 real-audio beats (s03a/s04a/s04b/s05a/s05b/s05c/s05d/s06b/s07a/s07b/s07c/s09a/s09b/s09c/s10a) + 17 Edge-TTS narration beats, zero MOTION MIMIC segments. s09a 7.5s = real meal-memory Q&A audio from raw d7cb (user 29.0-31.9s + ZaoLing reply 42.0-46.6s) with real board-screen B-roll from the same raw clip 61.0-68.5s (screen shows 饭团刚做好…趁热吃); s09b 3.65s = raw 223344 巡检模式 -> 好嘞，回到巡检模式 with board patrol screen; s09c 5.7s = raw 234535 continuous 换到醋溜白菜 -> 换到玉米炒虾仁 -> 开始教学 with board screen; s09d 3.8s = real board voice-mode screenshot + honest built-in-mic barge-in failure cards (no mimic dialogue). User voice anonymized ~1.21x cumulative; ZaoLing replies original pitch/formant 1.0x. Current rendered cut metadata (duration/size/hash) is measured from the output file at export time and mirrored in README/docs/data records.",
                "2027-01-01 audio privacy fix v6 (historical, superseded by v7): s03a ambient fill changed from 02.mp4 7.95-10.25s to clean same-clip room tone 12.0-14.3s (a precaution; that 7.95-10.25s segment was later found to be low-level user-range voice, not the family speaker the user flagged); s05c user voice-ack audio fully removed (both repeats inside 05_danger_ack.mp4 3.7-5.2s) and replaced with clean room tone 5.2-6.7s + 7.0-11.8s, while the danger red screen -> 已确认在场 green visual stays unchanged. v6 was not the intended family-voice fix; see v7 below.",
                "2027-01-01 audio privacy fix v7 (current): the other-family-member speech the user identified at ~00:50 is in s05a narration source 10_danger_voice.m4a around 2.10-2.72s (raw 222659 ~4.95-5.52s; sustained ~260-294 Hz voice in the pause between 离开厨房模式 and 灶台还热的话). s05a now splices user narration 0-2.10s + clean room tone 05_danger_ack.mp4 5.20-5.82s (0.62s) + user narration 2.72-3.10s; s05b 3.1-6.9s unchanged. Current cut: 14 real-audio voice beats + 1 real-screen ambient-only beat (s05c) + 17 Edge-TTS beats; only user voices anonymized ~1.21x, ZaoLing/board replies original pitch 1.0x; no family chatter or duplicate un-anonymized ack voice in final mix.",
                "2027-01-01 v14 s09a redundant wake-word audio trim (historical baseline; superseded by v15 slogan unification): removed the extra reply-leading 「小灵」 prefix from s09a's ZaoLing answer (source shot 10_voice_meal_memory.mp4 2.9-4.22s, raw d7cb ~42.0-43.2s) and pulled the real reply 「今天刚做好…可以去热吃哦」 forward to start at 2.92s; trailing ~1.27s is a quiet hold inside the unchanged 7.5s slot. User wake word 「小灵你好」 kept; ZaoLing reply remains original pitch 1.0x, user voice anonymized ~1.21x; total film stays 178.403s.",
                "2027-01-01 v15 slogan unification (historical baseline; superseded by v16): brand/competition/video master line updated to 「一块板，一个 Agent，三个本事。盯灶，教做菜，随时问。」; s01a/s01b/s02a/s12a visual + VO updated (17 Edge-TTS lines regenerated under new run dir; 4 changed lines + 13 unchanged text re-rendered), 0 MOTION MIMIC and all 15 real-audio/ambient beats untouched; brand tagline extended to 「替你盯灶，也教你开小灶，还能随时问。」; total film duration remains 178.403s.",
                "2027-01-01 v16 slogan unification (historical; superseded by v17 beat merge & pacing): master line 「一个 Agent，帮你守好厨房。安全巡检，烹饪教学，语音问答。」; tagline 「替你守灶，也教你开小灶，还能随时问答。」; short description adds voice auto-return to previous mode and induction-cooktop support; s01a/s01b/s02a/s09d/s12a visual + VO updated (17 Edge-TTS lines regenerated under run zaoling-microbeats-edge-zf-xiaoxiao-slogan-v16), s09d 5.2s explains automatic return to prior mode plus built-in-mic acoustic barge-in boundary, s12b adjusted 6.0s->5.4s to hold total unchanged; 0 MOTION MIMIC and all 15 real-audio/ambient beats untouched; final film 179.203s / 38,664,870B / SHA-256 7f761ae3c204be7a4940d40720e117b37326e8262b81ff490e0c36e0dd1d4eba.",
                "2027-01-01 v17 s01b merge + natural pacing (historical; superseded by v18 opening polish): removed duplicate old s02a overview beat (32->31 beats); merged its useful detail into s01b cards; restored natural 5-char action phrasing 「巡检看安全，烹饪管一餐，语音随时问。」 with VO slowed inside 7.6s, card badges 看安全/管一餐/随时问; s02b and later beats unchanged; 0 MOTION MIMIC and all 15 real-audio/ambient beats untouched; final film duration/sha refreshed in metadata.",
                "2027-01-01 v18 opening polish (historical; superseded by v19 end-card cleanup): s01a/s01b pair optimized with VXO: s01b left headline changed from verbatim card labels to 「三样本事，各管一件事」, card header pill → 「具体分工」, s01b duration 7.6s→4.8s so 3.91s VO ends with 0.8s tail instead of 3.6s dead hold; total timeline 179.4s→176.6s; all later beats shifted earlier by 2.8s intact; 0 MOTION MIMIC and all 15 real-audio/ambient beats untouched.",
                "2027-01-01 v19 end-card cleanup (historical; superseded by v20 slogan refresh): s12a/s12b brand_outro now hides regular micro header/footer/progress chrome and duplicate footer URL; s12b drops repeated tagline and promotes the CTA card; s12a voice matches s01a master slogan 「一个 Agent，帮你守好厨房。」 (2.57s in 2.9s, no awkward “的 Agent” tail), s12b voice 「GitHub 搜 JaceHo 斜杠 ZaoLing，或直接搜灶灵。」 (4.13s in 4.5s); total timeline 176.6s→175.0s; earlier beats intact; 0 MOTION MIMIC; 15 real-audio beats untouched.",
                "2027-01-01 v20 slogan refresh (historical; superseded by v21/v21c opening redesign): s01a opening slogan is now 「多功能厨房 Agent / 巡检 · 烹饪 · 语音助理」 with VO 「多功能厨房 Agent，巡检、烹饪、语音助理。」 (4.39s in 4.6s); s12a closing slogan is now 「灶灵，您的家庭厨房智能助理。」 (3.00s in 3.2s, on-screen brand name + 「您的家庭厨房智能助理」) and footnote 「一块松果 CAM · 电磁炉也能用 · 语音问完自动回原模式」; s12b CTA unchanged; total timeline 175.0s→177.1s; VXO re-ingested, 31 beats, 0 MOTION MIMIC, real-audio beats untouched.",
                "2027-01-01 v21c opening redesign (historical; superseded by v21d wording): VXO-audited opening redesign — s01a 4.58s real-kitchen full-bleed hero, title 「多功能厨房 / Agent」 + 「巡检 · 烹饪 · 语音问答」 (removed 「助理」), VO reads the title 「多功能厨房 Agent，巡检、烹饪、语音问答。」 (4.39s, no 盯火); s01b 5.9s 「三样本事，各管一件事」 + three real-board evidence cards (巡检安全屏 / 琥珀核桃仁 / 语音记忆界面; actions 看安全 / 管一餐 / 随时问), VO 「巡检看安全，烹饪管一餐；语音随时问，问完就回原模式。」 (5.69s); no 盯火 or flame-only wording; total timeline 177.1s→178.18s; VXO explicit blueprint L_VXO 0.0824 / healthy / gate PASS; 31 beats, 0 MOTION MIMIC, real-audio beats untouched.",
                "2027-01-01 v21d title wording (historical; superseded by v21e pause): s01a title line and VO used 「巡检 · 烹饪 · 语音三技能助理」 (no pause after 语音); s01a 4.98s with 4.87s VO; total timeline 178.58s.",
                "2027-01-01 v21e pause fix (historical; comma pause 0.24s not distinct enough; superseded by v21f): s01a title line 「巡检 · 烹饪 · 语音，三技能助理」 with 「三技能助理」 in accent; VO comma after 语音 5.18s in 5.30s beat.",
                "2027-01-01 v21f clear pause (historical): s01a VO 「多功能厨房 Agent，巡检、烹饪、语音。三技能助理。」 with period pause 0.58s after 语音 (vs 0.22-0.26s list pauses), 5.64s in 5.76s beat; total timeline 179.36s (<3min); 31 beats, 0 MOTION MIMIC.",
                "2027-01-01 v22 s09d presentation cleanup (current): removed the unsupported built-in-mic acoustic barge-in failure/boundary card and all related VO/footer copy from s09d; slide now presents only the supported behavior 「语音问答完，自动回原模式」 with one clean full-width positive info card, teal accent, enlarged board voice UI screenshot and balanced left statement; s09d duration remains 5.2s so timeline total stays 179.36s; 31 beats, 0 MOTION MIMIC; TTS run zaoling-microbeats-edge-zf-xiaoxiao-redesign-v22.",
            ],
        }
        META_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("metadata:", META_JSON)
        print("contact sheet:", CONTACT_PNG)
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())