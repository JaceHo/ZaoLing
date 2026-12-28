# 板端 AX_POOL 池耗尽根治（2026-12-28 真板验证）

## 问题

反复重启 App 后，Maix 板端出现 `COMMON_CAM_PrivPoolInit fail` /
`AX_VIN_SetPoolAttr fail Error Code:0x80110180` / `VO init failed`，最终
64 个 PoolId 耗尽，App、SSH 与 8770 一起卡死，只能人工断电。

## 根因（真板逐项实测）

| 来源 | 每轮泄漏量 | 说明 |
| --- | --- | --- |
| launcher 桌面 GUI 启动后退出 | 3 个 PoolId | `systemctl restart launcher.service` 或 App 退出时没有 `/tmp/run_app.txt`，`launcher_daemon` 会拉起 `/maixapp/apps/launcher/launcher daemon`；其 VO 池不回收。 |
| App 正常退出 | 1 个 VO pool（约 1.8 MB，4 个 block） | `maix.display.Display.close()` 只关显示设备，不销毁 AX_POOL；旧 watchdog 还会因 `pgrep -f` 匹配到 SSH 命令行而误判 App 存活。 |
| App 被 `kill -9`/崩溃 | 约 10–13 个池 | 同进程 `UI.close()` 来不及执行，libmaix 分配的无名相机/ISP 池也留在驱动里。 |
| `maix.app.switch_app('zaoling')` 由 watchdog 外部进程调用 | 0（且无效） | 它只设置「调用者 App」的退出标志，不能拉起 ZaoLing；旧实现随后回退重启 launcher，反而触发 3 池泄漏。 |

另外：`AX_POOL_DestroyPool(id)` 在同进程内可释放 `Display.close()` 遗留池；
跨进程可释放已退出进程的池（先 `AX_SYS_Init()` + `AX_POOL_Init()`），但被
VO/USER 仍引用的历史池会返回 `0x800B0111`，不可强删。

## 修复（代码 + 部署 + 看门狗）

1. **同进程回收** — `kitchen/board_ui.py::KitchenUI.close()`
   - 正常退出时显式 `close()` 显示/触摸/Canvas 后，读取
     `/proc/ax_proc/mem_cmm_info` 中 `python3_<pid>_pool_<id>`，调用
     `AX_POOL_DestroyPool` 回收本进程遗留池；打印 `[kitchen] UI 退出回收 AX_POOL：[...]`。
2. **不再走 launcher 桌面重启 App** — `scripts/deploy_zaoling.sh` / `scripts/board_watchdog.py`
   - `/tmp/run_app.txt` 常驻（内容 `/maixapp/apps/zaoling/main.py\nzaoling\n\n`）：
     `launcher_daemon` 在 App 退出时直接 fork/exec 新 App，不启动 launcher GUI。
   - 部署在 `kill -TERM` 旧 App **之前**写 `run_app.txt`；只等旧 PID 退出，
     不把 daemon 立即拉起的新 App 误杀。
   - 移除外部进程 `switch_app` 调用；只有等不到新 App 的极端情况才在
     `run_app.txt` 存在的前提下回退 `systemctl restart launcher.service`。
   - watchdog 主循环每 0.25s 补写被 daemon 消费的 `run_app.txt`。
3. **崩溃/`kill -9` 兜底** — `scripts/board_run.py` + `scripts/board_watchdog.py`
   - App 启动时记录基线 PoolId，运行中把「当前 PoolId − 基线」写到
     `data/app_owned_pools/<pid>.json`（包含无名相机池），正常退出删除该文件；
   - watchdog 每个检查周期回收已退出 PID 的登记池，并**排除存活 App 已登记
     的 pool id**（防止 pool id 被新 App 复用后误删）；每个死亡登记只处理一次；
   - watchdog 还会回收 `mem_cmm_info` 中有名字的孤儿池（`python3_/launcher_<deadpid>_pool_<id>`）。
4. **防护栏** — `scripts/board_watchdog.py`
   - `find_pids` 只认独立 argv 的 python 进程运行精确脚本路径，不再匹配 SSH 命令行；
   - 池占用 ≥ 48/64 时进入 `skip_pool_pressure` 冷却 300s，避免耗尽后把 SSH/8770 拖死。

## 真板验证结果

- 现场从 25 个池回收到 19 个（清掉 4/5/6/7/11/12 等孤儿池；launcher_5212 的
  9/10 因仍被 VO 引用返回 `0x800B0111`，保留）。
- **正常重启 3 轮**（写 `run_app.txt` → `SIGTERM` 旧 App）：
  - `pool_before=19 → pool_after=19` 三轮全部一致；
  - 旧进程 `old_left=0`，launcher GUI 进程数 `0`，新 App 直接由
    `launcher_daemon (PID 6645)` 拉起；
  - 日志每轮出现 `[kitchen] UI 退出回收 AX_POOL：[6, 7]`（不同轮次 id 复用）。
- **强杀（SIGKILL）2 轮**：
  - `pool_before=20 → pool_after=20` 两轮全部一致，`files` 只剩新 App 的
    `<pid>.json`，launcher GUI `0`；watchdog 事件：
    `cleanup_app_owned_pools freed=[11..20]` + `cleanup_orphan_pools`。
- 最终常驻池稳定在 **20/64**，首帧预览与「常驻模式语音监听 已启动」均恢复，
  `zaoling-watchdog.service` 与 `launcher.service` 均为 active。

## 运维注意

- 日常/部署重启 ZaoLing 只写 `/tmp/run_app.txt` 后 `SIGTERM` App；不要用
  `systemctl restart launcher.service` 或外部 `maix.app.switch_app`。
- 历史 `launcher_5212_pool_9/10` 是 VO 引用池，跨进程无法销毁；下次彻底断电
  重启会自动清零，当前 20/64 余量足够，不需要为它专门断电。
- 不要删除 `data/app_owned_pools/` 下存活 App 的登记文件（看门狗用它保护
  新 App 的 pool id）。
- 单测：`tests/test_board_soak_watchdog_dynamic.py`、`tests/test_board_ui.py`、
  `tests/test_camera_energy_efficiency.py` 合计 63 passed。