# 2026-12-28 Live 管理台 / 手机 / 板端 / 食材照片采集记录

> 目的：把 **管理台、远程控制、手机巡检、真实食材图片** 真正穿插进 3 技能厨房 Agent 展示视频，而不是只放在文字或小卡里。
> 机器可读清单：`data/live_media_ingest_20261228.json`。

## 采集口径

- 板端 live 地址：`http://192.168.31.186:8770`
- 采集时间：2026-12-28 10:31–10:37 CST
- 工具：本机已登录 profile 的 `ego-browser`（TaskSpace `zaoling-live-captures`）；未使用匿名内置浏览器
- 页面：
  - 管理台 `/`：今日看板、记录与报告、菜谱与食材、远程控制 Tab
  - 手机 `/capture`：390×844 视口，含上传页与已收照片记录
  - 手机 `/control`：390×844 视口，远程控制开启后截屏；板端屏幕从 `/api/hw-test/screen.jpg` 取 640×480 当前帧
- 边界：
  - 远程控制仅截图期间短暂开启，截完即关闭回 5 秒最小心跳
  - 真实食材照片取板端 `photo_inbox/inbox` 中 5 张 `IMG_20261221_*` 冰箱/冻柜照片；`up_stove.jpg` / `up_sink.jpg` 是测试上传，不当作食材图片展示
  - 原始截图/原图保留本机；仓库只提交裁剪后的派生图

## 本轮新增派生资产（`assets/demo/`）

| 资产 | 来源 | 用法 |
|---|---|---|
| `live_admin_home_20261228.png` / `live_admin_home_wide_20261228.png` | live 管理台今日看板 | 02 总览管理台卡；溯源 |
| `live_admin_remote_20261228.png` | live 管理台远程控制 Tab（含板端实时预览 + 当前告警 + 自动/手动巡检入口） | 03 自动巡检左侧主画面 |
| `live_admin_records_20261228.png` | live 管理台记录与报告（1558 条审计、哈希链 OK、5 条照片不一致主动标红） | 10 证据链左侧主画面 |
| `live_admin_pantry_20261228.png` | live 管理台菜谱与食材 | 溯源 |
| `live_board_screen_20261228.jpg` | 板端 640×480 当前屏幕（巡检告警 + 自动/手动巡检按钮） | 05 判定→动作左侧主画面 |
| `live_capture_mobile_20261228.png` / `live_capture_wide_20261228.png` | live 手机 /capture（多图选择入口） | 02 总览手机补拍卡；04 手动巡检左侧手机 |
| `live_capture_list_wide_20261228.png` | live /capture 已收记录（场景标签 + 真实食材缩略图） | 04 底部真实页面穿插 |
| `live_control_wide_20261228.png` / `live_control_mobile_on_20261228.png` | live /control（远程画面 + 快捷菜单；手机视口） | 02 总览远程控制卡；04 底部真实页面穿插 |
| `live_ingredient_cabbage_20261228.png` / `eggs` / `meat` / `freezer` / `live_ingredients_mosaic_20261228.png` | 板端 photo inbox 真实冰箱/冻柜照片 | 02 总览真实食材卡；06 食材池真实照片 2×2 |

## 诚实边界

- 10 证据链画面里的管理台显示「哈希链 OK · 1558 条逐条校验通过；照片不一致 5 条主动标红复核」。这是 2026-12-28 live 状态，不藏未通过项，也不把 5 条不一致说成已修复。
- 03/05 改用 2026-12-28 live 管理台/板端当前屏幕；旧的 22:53 管理台截图不再作为自动巡检/闭环主画面。
- 04 底部 `/capture` 截图展示的是「补充食材」场景标签；巡检补拍在画面上以同一页的场景隔离说明表达，不拿补充食材记录冒充巡检记录。
- 05/07/09 的标注示意段仍保留 `MOTION MIMIC` / 示意补位，不因新增 live 页面而改称真板动态成片。

## 12:30 远程控制补充证据（独立文件，不替换视频中 10:31 live 页面）

- 新增真板 640×480 当前屏幕 `assets/demo/remote_control_board_20261228.jpg`（60,701B，SHA-256 `66c0d195…`），来自 `scripts/collect_remote_control_evidence.py --apply`；详见 `docs/REMOTE-CONTROL-EVIDENCE-2026-12-28.md` 与 `data/remote_control_evidence_20261228.json`。
- 该次实测覆盖：远程开启 → 全量状态心跳（seq 4→6 / 0.90s）→ `mode=patrol` 控制成功 → 远程点 `ack` 被安全边界拦截并写审计 → 手动截屏 → 关闭远程 → 5.0s 最小心跳；4 条审计记录含 SHA-256。它是单次链路证据，不是 30 分钟长稳，也不替代 F5 真板动态实拍终稿。