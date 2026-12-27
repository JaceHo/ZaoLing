# 《灶灵 ZaoLing》演示视频分镜草稿

> 当前产物：`video/zaoling_demo_animatic_draft.mp4`（约 170s ≤ 3min）+ 原声真实素材预剪 `video/zaoling_real_footage_preview_draft_20261227.mp4`（约 66s）。
> **两份都仍是 DRAFT，不是真板实拍成片**：动画草稿由分镜卡 + 已接入的真实素材镜头 + 合成配音组成；
> 真实素材预剪保留原声与听写字幕，但安全告警 / 设备旁确认 / 语音模式等 P0 镜头仍缺。
> 真板实拍镜头到位后，按编号替换 `video/shots/` 并重跑脚本导出终稿。

## 分镜表（与 `docs/DEMO-SCRIPT.md` 170s 版一致）

| # | 时长 | 画面 | 口径要点 | 当前素材状态（脚本自动检测） |
|---|---|---|---|---|
| 01 | 12s | 一块板，三种模式 | 厨房台面，松果 CAM 显示实时相机；用户说「我出门了」 | ✅ 真实素材已接入 `video/shots/01.mp4` · 厨房全景 + 真板实拍（2026-12-27 原片剪辑） · 仍标 DRAFT，待补其他镜头后导出终稿 |
| 02 | 25s | 同一帧，看三个目标 | 屏幕逐条弹出同帧三目标判定卡：灶台 / 水槽 / 人在场 | 真实板端界面截图 · 真板动态实拍待补 |
| 03 | 12s | 不等你问，先说结论 | 设备语音汇报：「今天厨房一切正常」 | 管理台真实截图 · 语音实拍待补 |
| 04 | 35s | 离开厨房 ≠ 离开画框 | 反例：已出门、灶台仍有余温 → danger → 语音喊话 + 手机推送 | 真实管理台截图 · danger 真板实拍待补 |
| 05 | 18s | 设备旁说一句「我在这里」 | 设备旁说「我在这里」→ 确认窗口内降级 safe | 分镜示意 · 真实确认动作待补拍 |
| 06 | 20s | 随时追问，把话说圆 | 边做边问：问「鸡蛋要煎多久？」→ 实时问答/复述 | 分镜示意 · 顺序多轮 / USB 路径待实拍 |
| 07 | 25s | 同一块板，烹饪模式 | 说「今天吃什么」→ 食材池确认 → 推荐 → 分步语音 + 计时 | ✅ 真实素材已接入 `video/shots/07.mp4` · 管理台核对/推荐/unknown + 真板完成态（2026-12-27 原片剪辑） · 仍标 DRAFT，待补其他镜头后导出终稿 |
| 08 | 18s | 每一步，都留证据 + 架构一页图 | 事件链 + 动作验证 → 本地 MiniCPM 三层混合架构一页图（08 后半） | 真实管理台截图 + 自动生成架构图 · 真板实拍待补（仍可整段替换） |
| 09 | 5s | 灶灵 ZaoLing | 我家厨房请了个「灶灵」——替我盯灶，也教我开小灶 | ✅ 真实素材已接入 `video/shots/09.mp4` · 真实灶台 B-roll + outro（2026-12-27 原片剪辑） · 仍标 DRAFT，待补其他镜头后导出终稿 |

> **已接入真实素材（2026-12-27）**：`01.mp4`、`07.mp4`、`09.mp4`（由 `scripts/ingest_desktop_media.py` 从 Desktop 真板/手机原片裁剪并加证据栏，见 `data/desktop_media_ingest_20261227.json`）；`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md` 记录来源、裁剪与隐私排除。
> 仍缺：`02.mp4`、`04a_danger_board.mp4`、`04b_phone_push.mp4`、`05.mp4`（P0）、`03.mp4`、`06_usb_barge.mp4`、`07c_suspend_resume.mp4`、`08_a.mp4`（P1）。
> **08 分段说明**：前 8s 管理台事件链 + 动作验证；后 10s 自动插入 `assets/demo/architecture_one_pager.png`（由 `scripts/make_architecture_onepager.py` 从 `docs/MODEL-CONTRIBUTION.md` + `docs/LOCAL-MODEL.md` 生成，**无需用户提供**）；可只给 `video/shots/08_a.mp4` 替换前 8s 证据镜头、保留后 10s 架构一页图；给 `08.mp4` 则整段 18s 替换。
> 完整素材缺口审计与拍摄清单（P0/P1/P2 + 验收口径）：`docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。

## 替换真拍镜头（后续优化）

把要替换的镜头命名为 `video/shots/01.mp4` … `video/shots/09.mp4`（或同编号 `.png/.jpg`），
然后重跑：

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

- 视频镜头会自动缩放/裁切到 1920×1080 并按分镜时长截断（循环补齐）；
- 图片镜头会作为该段画面（不加版式叠字，适合已经录好的界面/实拍帧）；
- `storyboard_contact_sheet.png` 按最终 MP4 各场景中点抽帧生成，反映实际接入的素材；
- 配音脚本在 `scripts/make_demo_animatic.py` 的 `SCENES` 中，可逐段改；
- 严格口径：手机远程确认标「规划中」；真机内置麦声学打断不写成已通过；
  只拍已验证的 QA USB 近端路径或顺序多轮。
