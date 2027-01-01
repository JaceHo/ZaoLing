# 提交速查一页纸（R9 · 申请问卷可直接粘贴）

> **⚠️ 2027-01-01 08:10 复审更新（优先于本文历史内容）**：当前终稿为 `video/zaoling_showcase_20261230_final.mp4`（175.794s / 32 拍 / 1920×1080 / 35,218,798B / SHA `8aa7c6d7…`；`review_packet.py --strict` PASS tests=2312 pending=0 fail=0）；2027-01-01 audio v2 恢复 s05c/s05d/s07b/s07c 匿名化真实原声（累计 ~1.21× 变调；其余 30 拍 Edge-TTS `zf_xiaoxiao` 旁白；-14.2 LUFS / -1.3 dBTP）；s05a-c 已接真 danger 链。本文中关于 `hybrid_draft`、`07cb3b40…`、`ecaf20c8…`、F5/W2 pending 的表述均为历史记录；最新缺口以 `docs/SUBMISSION-GAPS-AUDIT-2026-12-30.md` 顶部 2027-01-01 复审表为准。VXO `final/` 副本和 `provenance.json` 已同步终稿 SHA `8aa7c6d7…`；其 manifest/storyboard/blueprint 仍含旧 warn 文本，仅作技术/结构留档，不作为投稿主材料，正式演示视频仍用 `video/zaoling_showcase_20261230_final.mp4`。


> 2026-12-29 版（3 技能 32 拍口径；硬数字统一见 `docs/METRICS.md`，由 `scripts/metrics_report.py` 现场复算生成），`scripts/coverage_report.py` 可复算菜谱覆盖。

## 项目名称
**灶灵 ZaoLing —— 一个 Agent，3 个技能，帮你打理厨房：巡检看安全，烹饪管一餐，语音随时问**

## 一句话
同一块松果 CAM 上，一个 Agent 用 3 个技能打理厨房：巡检（自动 + 手机多图）盯无人值守风险，烹饪（三源食材池 + 163 道本地菜谱）教做菜，语音带当前厨房上下文自由问答；动作→验证→带图事件进 SHA-256 哈希链，可回看可复核。

## 官方四方向命中
① 智能家居/家庭中枢 = 巡检模式正命中 · ③ 教学/学习助手 = 烹饪模式骨架同构（识别→分步→问答，语音模式带上下文追问）· ②④ 预留扩展位/诚实未覆盖（`PITCH.md` §4）。

## 红线回答：模型输出驱动后续动作（动作 ← 判定对照样例）
回放器实测（`python -m kitchen.replay <events.jsonl>`；示例为单测夹具、字段与真机一致）：

```
[a928cd7071ad] vision kitchen 明火离人     score=0.90→high 计划['screen_alert','voice_callout','push']           实际[同上]
[4393e6e682b5] voice  kitchen 水龙头未关   score=0.60→mid  计划['screen_alert','manual_confirm']               实际[同上]
```

每条 Event 落盘含 `source|verdict|confidence|score|actions|evidence|SHA-256链`（`kitchen/events.py`），无人工环节。

## 三组硬证据
- 全量测试以 `docs/METRICS.md` 现场复算为准（`pytest --collect-only -q` 解析）；**163 道真实菜谱**（UGC 结构化+策展，非模型随机生成），常见食材池 82/82 覆盖（ratio 1.0）、高频 20 样全 ≥2 道（`scripts/coverage_report.py`）；带计时菜谱 17 道、0 越界；
- **视觉/语音延迟**：本机 VLM 4.7-1B 冷启首图 3.47s、热态夹具 0.44–0.62s（2026-12-23 冒烟）；板上 MAP 实测 p50 1.29s / max 1.62s（3/3）；真实厨房静态机位预筛省 58.3–75.0%；断网 MAP → risk=unknown 不假报 safe（`EVAL.md`）。
- **成片与证据**：2026-12-29 重渲 32 拍 3 技能成片候选 `video/zaoling_showcase_hybrid_draft_20261228.mp4`（175.9s；37,126,975B / SHA `07cb3b40…`；s03a–c 已换入真板巡检屏实拍 `video/shots/02.mp4`，三项 [OK] 全无隐患；Edge-TTS `zf_xiaoxiao` + 原创分层 BGM；4 拍标注示意（s09a–d）；2026-12-29 新增真板实拍 `04a_alert_board / 04b_phone_push / 05` 接入 s05a–c（警告（中）水渍→真飞书推送→设备旁确认在场 90s 内有效，非 danger）；2026-12-29 新增真板语音模式 `03.mp4` 接入 s05d（小灵唤醒 → 今天厨房怎么样 → 今天家里一切正常，不过灶台电线有点乱；最近话题 食材 16 样；用户先问再回答，不是无条件主动播报）与真板任务挂起/恢复 `07c_suspend_resume.mp4`（16.0s 拆 2×8.0s，句间 jump-cut）接入 s07b/s07c（先停一下 → 挂起徽标/第 1/5 步 → 回来继续 → 计时 10:00→9:41）；F5 真板动态终稿仍 pending（真 danger 红屏 `04a_danger_board.mp4` 仍缺，P1 剩 `06_usb_barge / 08_a` 与手动多图合并）；2026-12-30 对 32 拍 / 175.9s 新主成片（SHA `07cb3b40…`，37,126,975B）重跑 VXO `ingest + loss`（`vxo-loss/1.2`）：`L_VXO=0.0782`、`L_top=0.0540`、`L_bottom=0.1024`、`grade=healthy`、`gate=PASS`、`coverage=0.9955`、`E1-measured`；旧 30 拍 / 160.5s 读数 `0.0757` 对应旧 hash `e27204ab…`（`vxo-loss/1.1`），仅作历史记录；评审包 `final/zaoling-showcase-vxo-audit-20261228/final.mp4` 已同步为 175.9s 新主成片（SHA `07cb3b40…`））；远程控制单次证据 `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md`（真板截屏 640×480、远程切换/安全拦截审计哈希）；12-28 新省电短测 `data/board_power_retest_20261228.json`（sleep 预览 0.25fps/CPU 15.41%/唤醒首帧 552–616ms）；动态审计刷新 1276 轮/160.1h + 最近 24h 233 轮 unknown 10.73%；post-fix 24h（12-28 12:53 启动）因 22:10–22:26 新感知部署打断且 23:13 verdict=FAIL（stale_audit_samples=2885 / console_failures=4 / mem_avail_min_mb=5.1 + 采样器自匹配缺陷），本轮作废重跑，不宣称通过；`board_soak.py` 采样器缺陷已修复（跳过 soak 自身/包装命令行、默认 stale 420s 覆盖低光休眠 cadence、低光休眠期不计 stale；回归 19 passed），待真板无部署窗重跑 24h（不宣称通过）；真实厨房 6 场景标签化动态评测仍缺。

## 撞车结论（2026-12-18 终扫）
「厨房/灶台监控」在 B站/小红书/GitHub/公开网页 **0 命中**；Discord `#showcase` 为盲区待人工复核（`COLLISION-SCAN-2026-12-18.md`）。与最强竞品差异见 `COMPETITION.md`。

## 提交前最终闸门（2026-12-28 更新）
```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 -m pytest -q tests   # 全量测试（以实跑为准）
python3 scripts/claims_lint.py                     # 隐私/效果口径 + 菜谱数字一致（0 违规才过）
python3 scripts/review_packet.py --live            # 刷新证据包；F5 真板动态终稿未补前 pending=1
python3 scripts/review_packet.py --live --strict   # 补完真板动态终稿后必须 PASS（当前预期 FAIL）
```

产物 `docs/REVIEW-PACKET.md` 把初审 F1–F6 与终评 W1–W6 逐条对到可复算证据；`docs/SUBMISSION-READINESS-2026-12-28-R3.md` 是当前总表。`--strict` 只在真板动态终稿补齐后通过；在此之前带着 F5 PENDING 如实提交，不删项不造数。

## 隐私口径（精确版）
本地状态机闭环；视觉语义理解仅推理帧走官方 MAP API（不留存转发，条款以官方为准）；出网仅限：① 推理帧 ② 结构化事件（类型/时间/SHA-256 哈希）；**非连续录像、只在判定时刻抓单帧**。

## GitHub 状态与核验（public，2026-12-28 已推送最新材料）
- 公开仓库：`JaceHo/ZaoLing`（默认分支 `main`；MIT 许可 `LICENSE`）；
- 公开后用无 Cookie 请求核验：
```bash
curl -sI https://github.com/JaceHo/ZaoLing | head -1
curl -sI https://raw.githubusercontent.com/JaceHo/ZaoLing/main/README.md | head -1
```
- 若需回退私有（仅在误公开/安全事件时）：
```bash
gh repo edit JaceHo/ZaoLing --visibility private --accept-visibility-change-consequences
```
