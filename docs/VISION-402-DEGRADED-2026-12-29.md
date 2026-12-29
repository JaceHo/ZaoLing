# 巡检「暂时没看清画面」红条为何重启不消失（2026-12-29）

## 现象与根因

- 真板 MAP 视觉接口 `/chat/completions` 返回 `HTTP 402 Payment Required`（`insufficient_quota`，账户余额不足）。
- `vision.analyze_image` 失败时只返回 `summary="判定失败（HTTPError）"`，没有保留 `402` 原因；`patrol` 把三个目标都判为 unknown，`board_ui` 把技术串统一脱敏成 `ALERT_FALLBACK="暂时没看清画面，请留意现场，稍后会再确认。"`。
- 这个 alert 存在内存里，没有写入 `board_state.json`；但每次重启后首轮巡检再次请求视觉接口仍 402，重新判 unknown → 再次设置同一红条，所以看起来「重启都消不掉」。真正卡住的是 MAP 账户余额，不是屏幕状态缓存。
- 红条是全局告警条，所以连烹饪页也会被遮挡；用户点「确认在场」只能暂时清掉，下一轮巡检又会回来。

## 修复

- `kitchen/vision.py`：失败返回值增加 `_error`（原始异常文本，供上层分类；不直接上屏）。
- `kitchen/user_text.py`：新增 `is_service_unavailable_error()`，识别 `HTTP 402/401/403/429`、`payment required`、`insufficient_quota`、`余额不足` 等服务侧受限；新增 `SERVICE_SUMMARY / SERVICE_DETAIL / SERVICE_ALERT / SERVICE_SPOKEN / SERVICE_STATUS`。服务受限不再冒充「画面看不清」。
- `kitchen/board_ui.py`：
  - 新增 `patrol_report_service_failure()`：整轮 unknown 全部来自服务侧受限时进入「服务降级」。
  - 服务降级不调用 `ui.alert_sink`、不弹全局红条、不触发告警反馈音/语音；只在巡检页状态栏与摘要显示「巡检服务暂时不可用（视觉接口受限），请检查余额或服务配置/正在自动重试」；烹饪页保持干净。
  - 服务恢复后自动清除服务降级状态并记录 `patrol_service_recovered`；服务降级首次出现记录 `patrol_service_degraded`。
- 测试：`tests/test_patrol_transient_timeout_recovery.py`、`tests/test_ui_button_voice_and_stale_alert.py` 覆盖 402 文案与不弹红条/不挡烹饪页；相关 187 passed。

## 仍需处理的外部条件

MAP 账户恢复（充值或换可用 Key）后，视觉与 TTS 才能恢复真实识别/人声；恢复后无需改代码，服务降级会自动退出、TTS 自动恢复合成。当前在服务不可用时，巡检会如实显示服务降级，不再假装「画面没看清」。