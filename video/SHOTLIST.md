# 《灶灵 ZaoLing》演示视频镜头表（2026-12-28 · 30 拍 3 技能版）

> 当前产物：`video/zaoling_showcase_hybrid_draft_20261228.mp4`（**160.5s / 30 拍 / 1920×1080 / 24fps / 33,224,483B / SHA-256 `164dbab0…`**，2026-12-29 21:05 重渲，s03a–c 已换入真板实拍 `video/shots/02.mp4`；VXO 上一版 0.0757 为 12-28 旧 hash 读数，待复测）；字幕 30 条；接触表 `video/storyboard_showcase_contact_sheet_20261228.png`（5×6）。
> **文件名保留 `hybrid_draft`，不是终稿**：2026-12-29 已补齐 P0 `02.mp4`（同帧三目标真板巡检屏，15.5s，1080p，已裁切/去抖/降噪并接入 s03a–c）；P0 仍缺 `04a / 04b / 05`。30 拍中仍有 **8 拍 `MOTION MIMIC` 示意补位共 40.5s（25.2%）**，均画面内标注；`scripts/review_packet.py` F5 保持 `pending=1`。
> 历史产物（只作存档）：170s 分镜草稿 `video/zaoling_demo_animatic_draft.mp4`、66s 原声预剪 `video/zaoling_real_footage_preview_draft_20261227.mp4`、`video/shots/01/07/09.mp4`。这三段真实素材仍被 `scripts/ingest_desktop_media.py` 自动检测并接入历史动画草稿 v3；30 拍成片另用 `video/clips/d7_*_20261227.mp4` 与 live 静帧，下表保留自动检测登记。

| 镜号 | 真实素材文件 | 取代 | 状态 |
|---|---|---|---|
| 01 | `video/shots/01.mp4`（真厨房全景 + 真板硬件） | 01 厨房全景 / 真板硬件 | 真实素材已接入（历史动画草稿 v3） |
| 02 | `video/shots/02.mp4`（真板巡检屏实拍 · 2026-12-29） | s03a–c 同帧三目标 / 模型→状态机 / unknown | ✅ 已接入 30 拍成片；裁切 960×540 → 去抖/轻降噪 → 1080p 15.5s；巡检三项全 [OK] |
| 07 | `video/shots/07.mp4`（真板 + 完成态） | 07 真板完成态 | 真实素材已接入（历史动画草稿 v3） |
| 09 | `video/shots/09.mp4`（真实灶台 B-roll + 片尾） | 09 片尾 | 真实素材已接入（历史动画草稿 v3） |

## 当前 30 拍与素材状态

| 拍 | 时间 | 场景 | 素材状态 | 口径要点 |
|---|---|---|---|---|
| s01a–b | 0:00–0:06 | 片头 · 一个 Agent / 3 个技能 | ✅ 真实厨房静帧 + 排版 | 2.8s 身份句；3 技能徽章 6s 内完成 |
| s02a–b | 0:06–0:18 | 总览 · 3 技能共用一块板 / live 入口 | ✅ 真实厨房/真板片段 + 4 张 2026-12-28 live 卡 | 管理台 / `/capture` / `/control` / 真实食材同链路 |
| s03a–c | 0:18–0:33 | 自动巡检 · 只看当前视野 / 模型→状态机 / unknown | ✅ **真板巡检屏实拍** `video/shots/02.mp4` + 三目标 [OK] 卡/流程卡 | 2026-12-29 实拍：灶台/水槽/人在场均 [OK] 未见厨房安全隐患；20:46→20:47 刷新仍全 [OK] |
| s04a–c | 0:33–0:46 | 手动巡检 · 多图补拍 / 合并一份报告 / 场景隔离 | ✅ live 手机 `/capture` + 已收记录 + `/control` | 巡检补拍/补充食材严格隔离；手动多图合并真板录屏待补（P1） |
| s05a–c | 0:46–1:01 | 巡检闭环 · away+灶热+无人 / 15s danger / 设备旁确认 | ⚠️ 真实板端屏 + **MOTION MIMIC**（3 拍 15.0s） | P0 补 `04a_danger_board.mp4` + `04b_phone_push.mp4` + `05.mp4`；手机远程确认未上线 |
| s06a–b | 1:01–1:16 | 烹饪 · 三源食材池 / 先核对→163 道菜谱推荐 | ✅ 真实管理台 + 2×2 真实冰箱/冻柜照片 | 真实照片/管理台来自 21:44/21:59 与 live 收件箱，不伪造成同一次 |
| s07a–b | 1:16–1:32 | 烹饪 · 分步教学+提醒+unknown / 任务挂起恢复 | ✅ 真板完成态实拍（s07a）+ ⚠️ **MOTION MIMIC**（s07b 8.0s） | P1 补 `07c_suspend_resume.mp4` 真人语音挂起/恢复 |
| s08a–c | 1:32–1:48 | 烹饪 · 家庭档案 / 只记确认餐次±30% / 可改可删 | ✅ 真板营养条（示例数据）+ 能力卡 | 非医疗、只记确认餐次、可改可删 |
| s09a–d | 1:48–2:05.5 | 语音 · 自由问答 / 上下文 / 近端已验证 / 内置麦未通过 | ⚠️ 真板静帧 + **MOTION MIMIC**（4 拍 17.5s） | P1 补 `06_usb_barge.mp4`；**近端输入路径支持随时打断；内置麦声学打断未通过（2026-12-27 复测）** |
| s10a–b | 2:05.5–2:17.5 | 证据链 · 动作→验证→带图事件→SHA-256 / 低光+省电 | ✅ live 管理台记录与报告（采集时 1558 条 / 链 OK / 5 条不一致标红）+ 哈希链示意 | P1 补 `08_a.mp4` 真板/审计动态；不藏未通过项 |
| s11a–b | 2:17.5–2:31.5 | 架构 · 不是 API 套壳 / 确定性工程闭环 | ✅ `assets/demo/architecture_one_pager.png` 分层流程图（脚本自动生成） | 板端听看 + MiniCPM 判定问答 + 确定性工程 |
| s12a–b | 2:31.5–2:40.5 | 片尾 · 3 技能记忆点 / 唯一 CTA 开源仓库 | ✅ 品牌片尾 + 真实厨房静帧 | 唯一 CTA：GitHub `JaceHo/ZaoLing` |

## 仍缺真板实拍镜头（验收口径）

| 优先级 | 文件 | 内容 | 替换 / 接入位置 |
|---|---|---|---|
| **P0** | `video/shots/04a_danger_board.mp4` | away + 灶热 + 无人 → danger 红屏/喊话 | 替换 s05b 示意 |
| **P0** | `video/shots/04b_phone_push.mp4` | 真实手机推送（脱敏，不露 token/隐私） | 替换 s05b 推送示意 |
| **P0** | `video/shots/05.mp4` | 设备旁「我在这里」/触屏确认降级 safe | 替换 s05a/c 确认示意 |
| P1 | `video/shots/03.mp4` | 设备主动语音汇报（「今天厨房一切正常」） | 可选，不替换现有 s03 实拍；可加在 s05c 后 |
| P1 | `video/shots/06_usb_barge.mp4` | QA USB 近端打断真实录屏（不可用内置麦冒充） | 替换 s09c/d 的示意 |
| P1 | `video/shots/07c_suspend_resume.mp4` | 真人语音「先等等 / 回来继续 / 刚才做到第几步」+ 板端任务栈徽标 | 替换 s07b 示意 |
| P1 | `video/shots/08_a.mp4` | 动作验证 + 哈希链留痕动态特写 | 替换 s10a 哈希链示意 |
| P1 | 手动巡检真板多图合并录屏 | 手机多图上传 → 板端合并报告（巡检场景，不是补充食材） | 替换 s04b 流程示意 |

> 2026-12-29 已补 `02.mp4` 并接入 s03a–c；处理记录见 `data/shot_02_processing_20261229.json`，真板静帧 `assets/demo/board_patrol_safe_20261229.jpg`。剩余 P0 仅 `04a_danger_board.mp4` / `04b_phone_push.mp4` / `05.mp4`；补齐后重渲正式终稿、去掉 `hybrid_draft`、跑 `scripts/review_packet.py --strict` 清零 F5。
> 2026-12-28 新增远程控制证据：`assets/demo/remote_control_board_20261228.jpg`（真板 640×480 截屏）、`data/remote_control_evidence_20261228.json`、`docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`；它证明远程查看/控制/安全边界/截屏链路，不替代上述真拍镜头。

## 重渲命令

```bash
# 30 拍成片（当前主流程）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_showcase_film_microbeats.py

# 旧 170s 动画草稿重渲（历史存档）
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

- 严格口径：手机远程确认标「规划中」；真机内置麦声学打断不写成已通过；只拍已验证的 QA USB 近端路径或顺序多轮。
- 真实素材来源与隐私排除见 `docs/LIVE-MEDIA-INGEST-2026-12-28.md`、`docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`、`docs/SHOWCASE-VIDEO-2026-12-28.md`。