#!/usr/bin/env python3
"""灶灵 ZaoLing 对外品牌单一真源。

项目目录与部署路径为 zaoling；板端 app id zaoling、Python 包 kitchen 与
KITCHEN_* 环境变量保留兼容；所有用户可见品牌文案从这里读取，避免改名时再次漂移。
"""
from __future__ import annotations

BRAND_NAME = "灶灵"
BRAND_NAME_EN = "ZaoLing"
BRAND_TITLE = f"{BRAND_NAME} {BRAND_NAME_EN}"
BRAND_TAGLINE = "替你守灶，也教你开小灶，还能随时问答"
BRAND_PITCH = ("多功能厨房 Agent，巡检、烹饪、语音助理；灶灵，您的家庭厨房智能助理。"
               "安全巡检，烹饪教学，语音问答。"
               "巡检模式（灶台哨兵）盯台面安全，烹饪模式（灶台私厨）做菜教学，"
               "语音模式（自由问答）带着当前厨房上下文问答，问完自动回到进入前的模式；"
               "电磁炉也能用。")
SKILL_SAFETY_NAME = "灶台哨兵"
SKILL_COOKING_NAME = "灶台私厨"
SKILL_VOICE_NAME = "语音模式"
SKILL_VOICE_DESC = "自由问答"
SKILL_COOKING_ALIASES = ("今天吃什么", "今晚吃什么", "吃什么")

BRAND_DESC_ZH = (
    "灶灵是松果 CAM 上的多功能厨房 Agent：巡检、烹饪、语音助理——安全巡检，烹饪教学，语音问答；"
    "语音问答后会自动回到进入前的模式，电磁炉也能用。"
    "巡检模式（灶台哨兵·安全盯防）+ 烹饪模式（灶台私厨·料理教学）+ 语音模式（自由问答）"
)
BRAND_DESC_EN = (
    "ZaoLing - a kitchen agent on the Songguo CAM: one agent to look after your kitchen, "
    "with three jobs: safety patrol, cooking guidance, and contextual voice Q&A. "
    "Voice Q&A automatically returns to the mode you came from; works with induction cooktops too. "
    "Patrol Mode (Stove Sentinel safety), Cooking Mode (Kitchen Private Chef), "
    "and Voice Mode (Free Q&A with kitchen context). Built with MiniCPM-V + MAP."
)
BRAND_AUTHOR = f"Jace / {BRAND_NAME_EN}"
BRAND_LEGACY_NAME = "KitchenAgent"
BRAND_LEGACY_NAME_ZH = "松果厨房助手"