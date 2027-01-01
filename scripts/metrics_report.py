#!/usr/bin/env python3
"""灶灵 ZaoLing 硬数字唯一真源：可复算指标 -> data/metrics.json + docs/METRICS.md。

原则（对齐竞赛口径清账）：
- 对外文档不再手写散落的测试数/菜谱数/耗时，统一引用 `docs/METRICS.md` 或本脚本输出；
- 所有指标尽量从仓库真源/实测文件现算：菜谱库 -> `kitchen/recipes.json`，
  覆盖 -> `coverage_stats` + DEMO 高频 20 样，板端实测 -> `data/board_*.json` / `map_latency.json`，
  测试收集数 -> `pytest --collect-only -q` 现场解析；
- 口径诚实：板端 RSS 标注为完整 App 进程驻留，不与纯管理后台 <=30MB 混比；
  未测/缺文件写 None 并注明，不编造。

用法：
  python3 scripts/metrics_report.py             # 打印并写 data/metrics.json + docs/METRICS.md
  python3 scripts/metrics_report.py --no-write  # 只打印 JSON，不改文件
  python3 scripts/metrics_report.py --skip-tests # 复用已有 metrics.json 的测试数（快速刷新文档）
  python3 scripts/metrics_report.py --json      # 仅输出 JSON
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

METRICS_JSON = ROOT / "data" / "metrics.json"
METRICS_MD = ROOT / "docs" / "METRICS.md"
RUNTIME_JSON = ROOT / "data" / "board_runtime.json"
PREFILTER_BENCH = ROOT / "data" / "board_prefilter_bench.json"
PREFILTER_REAL = ROOT / "data" / "kitchen_real_prefilter_stove_view.json"
POWER_JSON = ROOT / "data" / "board_power_test.json"
MAP_JSON = ROOT / "data" / "map_latency.json"
DYNAMIC_JSON = ROOT / "data" / "board_dynamic_eval.json"
POWER_RETEST_JSON = ROOT / "data" / "board_power_retest_20261228.json"
POWER_RETEST_DEFAULT_JSON = ROOT / "data" / "board_power_retest_default30_90_20261230.json"
W2_STRICT_JSON = ROOT / "data" / "board_dynamic_eval_real_kitchen_strict_20261231.json"
SOAK_24H_V2_START_JSON = ROOT / "data" / "board_soak_24h_20270101_v2_start.json"
WATCHDOG_TEST_JSON = ROOT / "data" / "board_watchdog_restart_test.json"
SOAK_JSON = ROOT / "data" / "board_soak.json"
SOAK_PRE_FIX_JSON = ROOT / "data" / "board_soak_pre_console_fix.json"
SOAK_24H_PROGRESS_JSON = ROOT / "data" / "board_soak_24h_inprogress.json"
SOAK_POSTFIX_JSON = ROOT / "data" / "board_soak_postfix_20261227.json"
SOAK_24H_FAIL_JSON = ROOT / "data" / "board_soak_24h_postfix_20261228_snapshot_2313_fail.json"


def _read_json(path: Path) -> dict | None:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return obj if isinstance(obj, dict) else None


def _git_info() -> dict:
    info = {"branch": None, "commit": None, "dirty": None}
    try:
        def run(*args):
            p = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True,
                               text=True, timeout=10)
            return p.stdout.strip() if p.returncode == 0 else ""
        info["branch"] = run("rev-parse", "--abbrev-ref", "HEAD") or None
        info["commit"] = run("rev-parse", "--short", "HEAD") or None
        st = run("status", "--porcelain")
        # 本脚本自身会重写这两个真源文件；它们不算工作区脏，否则永远无法
        # 在提交里拿到一致且 dirty=false 的 commit/metrics 快照。
        generated = {"data/metrics.json", "docs/METRICS.md"}
        dirty_lines = [
            line for line in (st or "").splitlines()
            if line and line[3:].strip() not in generated
            and "__pycache__" not in line and ".DS_Store" not in line
        ]
        info["dirty"] = bool(dirty_lines)
    except Exception:  # noqa: BLE001
        pass
    return info


def collect_tests_count() -> dict:
    """用 pytest --collect-only -q 现场解析可收集用例数。

    先尝试 PATH 里的 `pytest`（可能指向带依赖的 3.12），再回退当前解释器；
    避免默认 python3 缺 pytest/Pillow 时把“未采集”误写进真源。
    """
    import shutil
    cmds = []
    exe = shutil.which("pytest")
    if exe:
        cmds.append([exe, "--collect-only", "-q", "tests"])
    cmds.append([sys.executable, "-m", "pytest", "--collect-only", "-q", "tests"])
    last_note = ""
    for cmd in cmds:
        try:
            p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                               timeout=180)
            out = (p.stdout or "") + "\n" + (p.stderr or "")
            m = re.search(r"(\d+)\s+tests?\s+collected", out)
            if not m:
                m = re.search(r"collected\s+(\d+)\s+items?", out)
            if m:
                return {"collected": int(m.group(1)),
                        "command": "pytest --collect-only -q tests",
                        "ok": True}
            last_note = f"{cmd[0]} rc={p.returncode}: {out.strip()[-120:]}"
        except Exception as e:  # noqa: BLE001
            last_note = f"{cmd[0]}: {type(e).__name__}: {e}"
    return {"collected": None, "command": "pytest --collect-only -q tests",
            "ok": False, "note": f"未能从 pytest 输出解析收集数（{last_note[:160]}）"}


def _metrics() -> dict:
    metrics: dict = {"schema": 1}
    metrics["git"] = _git_info()

    # 菜谱 + 覆盖
    from kitchen import cooking  # 本机需 PyYAML（/opt/homebrew/bin/python3.12）
    from scripts.coverage_report import DEMO  # noqa: E402
    recipes = cooking.load_recipes()
    st = cooking.coverage_stats(recipes)
    counts: dict[str, int] = {}
    for r in recipes:
        for n in {cooking._norm(x) for x in r.get("needs", [])}:
            counts[n] = counts.get(n, 0) + 1
    demo_ok = [d for d in DEMO if counts.get(cooking._norm(d), 0) >= 2]
    rp = ROOT / "kitchen" / "recipes.json"
    rb = rp.stat().st_size if rp.exists() else None
    metrics["recipes"] = {
        "total": len(recipes),
        "file": "kitchen/recipes.json",
        "file_bytes": rb,
        "file_kib": round(rb / 1024.0, 1) if rb else None,
        "coverage": {
            "pool": st["pool"], "covered": st["covered"],
            "ratio": st["ratio"], "target": st["target"],
            "pass": st["pass"], "underused": len(st["underused"]),
        },
        "demo_high_freq": {"ok": len(demo_ok), "total": len(DEMO),
                           "gap": [d for d in DEMO if d not in demo_ok]},
        "recompute": "python3 scripts/coverage_report.py",
    }

    # 板端运行实测
    rt = _read_json(RUNTIME_JSON) or {}
    metrics["board_runtime"] = {
        "source": rt.get("source"), "host": rt.get("host"),
        "measured_at": rt.get("measured_at"),
        "app": rt.get("app") or {},
        "recipes": rt.get("recipes") or {},
        "recommend": rt.get("recommend") or {},
    }

    # 预筛节省率（两次真实板端 bench）
    pf_list = []
    for label, path in (("bench", PREFILTER_BENCH), ("stove_view", PREFILTER_REAL)):
        d = _read_json(path) or {}
        pf = d.get("prefilter") if isinstance(d.get("prefilter"), dict) else {}
        if pf:
            pf_list.append({
                "label": label, "file": str(path.relative_to(ROOT)),
                "total": pf.get("total"), "analyzed": pf.get("analyzed"),
                "skipped": pf.get("skipped"), "save_pct": pf.get("save_pct"),
                "threshold": pf.get("threshold"),
            })
    metrics["prefilter"] = {"runs": pf_list,
                            "note": "预筛 = 16×16 灰度帧差命中则复用旧判定；省的是 VLM 调用次数，不是准确率"}

    # 板端省电/唤醒（2026-12-22 基准 + 2026-12-28 新相机省电复测）
    pw = _read_json(POWER_JSON) or {}
    pwr = _read_json(POWER_RETEST_JSON) or {}
    pwr30 = _read_json(POWER_RETEST_DEFAULT_JSON) or {}
    wake = {}
    for row in pw.get("wake_preview") or []:
        if isinstance(row, dict) and row.get("trigger"):
            wake[str(row["trigger"])] = row.get("preview_ms")
    dim_bl = [e.get("backlight") for e in (pw.get("events") or {}).get("dim", [])
              if isinstance(e, dict) and e.get("backlight") is not None]
    sleep_bl = [e.get("backlight") for e in (pw.get("events") or {}).get("sleep", [])
                if isinstance(e, dict) and e.get("backlight") is not None]
    metrics["power"] = {
        "source": "data/board_power_test.json",
        "board": pw.get("board"),
        "measured_at": pw.get("ts"),
        "wake_preview_ms": wake,
        "dim_backlight": dim_bl[0] if dim_bl else None,
        "sleep_backlight": sleep_bl[0] if sleep_bl else None,
        "initial_backlight": (pw.get("hw") or {}).get("backlight_initial"),
        "config": pw.get("config") or {},
        "note": "唤醒预览时延=休眠中被触摸/语音唤醒到首帧预览刷新；音频保持监听（idle_sleep_audio=false）；2026-12-22 基准保留；2026-12-28 新相机省电（sleep_fps=1/静止退避/60-120-180s 窗口）已真板短测复测（见 retest_20261228；10.9s 短样本，非瓦数）",
        "retest_20261228": {
            "source": "data/board_power_retest_20261228.json",
            "measured_at": pwr.get("ts"),
            "wake_preview_ms": {
                str(row.get("trigger")): row.get("preview_ms")
                for row in (pwr.get("wake_preview") or [])
                if isinstance(row, dict) and row.get("trigger")
            },
            "preview_fps": {
                k: (pwr.get("preview_fps") or {}).get(k)
                for k in ("active_est", "dim_est", "sleep_est", "eco_est")
            },
            "cpu_busy_pct": {
                k: (pwr.get("cpu_busy_pct") or {}).get(k)
                for k in ("active_est", "dim_est", "sleep_est", "eco_est")
            },
            "config": pwr.get("config") or {},
            "loop_elapsed_s": pwr.get("loop_elapsed_s"),
            "timed_out": pwr.get("timed_out"),
        },
        "retest_20261230_default30_90": {
            "source": "data/board_power_retest_default30_90_20261230.json",
            "measured_at": pwr30.get("ts"),
            "loop_elapsed_s": pwr30.get("loop_elapsed_s"),
            "cycles": pwr30.get("cycles"),
            "timed_out": pwr30.get("timed_out"),
            "wake_preview_ms": {
                str(row.get("trigger")): row.get("preview_ms")
                for row in (pwr30.get("wake_preview") or [])
                if isinstance(row, dict) and row.get("trigger")
            },
            "preview_fps": {
                k: (pwr30.get("preview_fps") or {}).get(k)
                for k in ("active_est", "dim_est", "sleep_est", "eco_est")
            },
            "cpu_busy_pct": {
                k: (pwr30.get("cpu_busy_pct") or {}).get(k)
                for k in ("active_est", "dim_est", "sleep_est", "eco_est")
            },
            "config": pwr30.get("config") or {},
            "note": "默认 30/90s 真板复测 212.87s / 2 轮；无功率传感器，不报瓦数",
        },
    }

    # VLM/MAP 延迟
    mp = _read_json(MAP_JSON) or {}
    metrics["map_latency"] = {
        "source": "data/map_latency.json",
        "model": mp.get("model"),
        "p50_s": mp.get("p50_sec"), "max_s": mp.get("max_sec"),
        "ok": mp.get("success"), "total": mp.get("total"),
        "measured_at": mp.get("measured_at"),
        "note": mp.get("note") or "板端 MAP MiniCPM-V 真实请求时延（含网络）",
    }

    # W2 历史审计/动态帧差 + W6 看门狗/长稳（2026-12-23 真板补测）
    de = _read_json(DYNAMIC_JSON) or {}
    patrol = de.get("patrol") or {}
    pf = de.get("prefilter") or {}
    fd = de.get("frame_diff_archive") or {}
    wd = _read_json(WATCHDOG_TEST_JSON) or {}
    wsnap = wd.get("watchdog_snapshot") or {}
    soak = _read_json(SOAK_JSON) or {}
    soak_pre = _read_json(SOAK_PRE_FIX_JSON) or {}
    soak_24 = _read_json(SOAK_24H_PROGRESS_JSON) or {}
    soak_postfix = _read_json(SOAK_POSTFIX_JSON) or {}
    soak_24_fail = _read_json(SOAK_24H_FAIL_JSON) or {}
    w2s = _read_json(W2_STRICT_JSON) or {}
    soak_v2_start = _read_json(SOAK_24H_V2_START_JSON) or {}
    def _soak_brief(d: dict) -> dict:
        if not d:
            return {}
        return {
            "verdict": d.get("verdict"),
            "samples": d.get("samples"),
            "duration_sec": d.get("duration_sec"),
            "reasons": d.get("reasons") or [],
            "console": d.get("console") or {},
            "memory_avail_mb": ((d.get("memory") or {}).get("mem_avail_mb") or {}),
            "app_rss_mb": ((d.get("app") or {}).get("rss_mb") or {}),
            "restarts": (d.get("app") or {}).get("restarts"),
        }
    metrics["board_w2_w6"] = {
        "dynamic_eval": {
            "source": "data/board_dynamic_eval.json",
            "records_total": de.get("records_total"),
            "rounds": patrol.get("rounds"),
            "span_hours": patrol.get("span_hours"),
            "max_gap_sec": patrol.get("max_gap_sec"),
            "risk_counts": patrol.get("risk_counts") or {},
            "unknown_round_rate": patrol.get("unknown_round_rate"),
            "target_verdicts": patrol.get("target_verdicts"),
            "target_unknown_rate": patrol.get("target_unknown_rate"),
            "prefilter": {
                "sessions": pf.get("sessions"), "total": pf.get("total"),
                "analyzed": pf.get("analyzed"), "skipped": pf.get("skipped"),
                "save_pct": pf.get("save_pct"),
                "max_reuse_cap_seen": pf.get("max_reuse_cap_seen"),
            },
            "frame_diff": {
                "pairs_compared": fd.get("pairs_compared"),
                "threshold": fd.get("threshold"),
                "static_lt_threshold": fd.get("static_lt_threshold"),
                "dynamic_ge_threshold": fd.get("dynamic_ge_threshold"),
                "dynamic_share_pct": fd.get("dynamic_share_pct"),
                "diff_p50": fd.get("diff_p50"),
                "diff_p95": fd.get("diff_p95"),
                "diff_max": fd.get("diff_max"),
            },
            "scene_hints": patrol.get("scene_hints") or {},
            "unknown_reasons": patrol.get("unknown_reasons") or [],
            "note": "历史审计 160.1h 场景含厨房/办公桌混合（灶台/水槽/锅等），仍不是真实厨房 6 场景标签化动态评测",
        },
        "watchdog": {
            "source": "data/board_watchdog_restart_test.json",
            "recovery_elapsed_sec": wd.get("recovery_elapsed_sec"),
            "under_10s": wd.get("under_10s"),
            "restarts": wsnap.get("restarts"),
            "failures": wsnap.get("failures"),
            "last_history": (wsnap.get("restart_history") or [])[-1:] ,
            "note": "write /tmp/run_app.txt + restart launcher 的自恢复实测",
        },
        "soak": _soak_brief(soak),
        "soak_post_fix_latest": dict(
            _soak_brief(soak_postfix),
            source="data/board_soak_postfix_20261227.json",
            hostkind=soak_postfix.get("hostkind"),
            note="2026-12-27 12-27 真板 clean 部署后 361.95s soak：WARN 仅 stale_audit_samples=3（熄屏休眠审计静默），0 重启/0 console 失败",
        ),
        "soak_pre_fix": _soak_brief(soak_pre),
        "soak_24h_progress": dict(
            _soak_brief(soak_24),
            source="data/board_soak_24h_inprogress.json",
            note="历史 2026-12-23 5 分钟阶段快照（非当前 post-fix 24h 终态）",
        ),
        "soak_24h_post_fix_fail_20261228": dict(
            _soak_brief(soak_24_fail),
            source="data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json",
            note="2026-12-28 12:53 启动的 24h post-fix soak 在 23:13 聚合 FAIL 并因 22:20–22:26 部署打断、board_soak find_pids 自匹配与 stale_sec=180 口径缺陷作废重跑",
        ),
        "w2_strict_20261231": {
            "source": "data/board_dynamic_eval_real_kitchen_strict_20261231.json",
            "status": w2s.get("status"),
            "rows": w2s.get("rows"),
            "per_scene": w2s.get("per_scene") or {},
            "predictions": w2s.get("predictions") or {},
            "note": "真实厨房 6 场景×12 帧严格采集 READY；accuracy 0.7083 / unknown 0；明火离人 7/12 漏报，不写成通过",
        },
        "soak_24h_v2_start": {
            "source": "data/board_soak_24h_20270101_v2_start.json",
            "status": soak_v2_start.get("status"),
            "started_at": soak_v2_start.get("started_at"),
            "expected_end_at": soak_v2_start.get("expected_end_at"),
            "service": soak_v2_start.get("service"),
            "duration_sec": soak_v2_start.get("duration_sec"),
            "note": "W6 v2 24h soak 当前状态 RUNNING；终态未出前不写 PASS",
        },
    }

    # 声光电屏规范规模
    try:
        from kitchen import feedback
        metrics["feedback"] = {
            "cues": len(feedback.CUES),
            "keys": [c.key for c in feedback.CUES.values()],
            "spec_doc": "docs/FEEDBACK-SPEC.md",
        }
    except Exception:  # noqa: BLE001
        metrics["feedback"] = {"cues": None}

    # 测试收集数（可能耗时；--skip-tests 由 main 处理）
    metrics["tests"] = collect_tests_count()
    return metrics


def _md(metrics: dict) -> str:
    r = metrics.get("recipes") or {}
    cov = r.get("coverage") or {}
    demo = r.get("demo_high_freq") or {}
    rt = metrics.get("board_runtime") or {}
    app = rt.get("app") or {}
    rec = rt.get("recommend") or {}
    pfs = (metrics.get("prefilter") or {}).get("runs") or []
    pw = metrics.get("power") or {}
    mp = metrics.get("map_latency") or {}
    w2 = metrics.get("board_w2_w6") or {}
    de = w2.get("dynamic_eval") or {}
    pwr = pw.get("retest_20261228") or {}
    pwr30 = pw.get("retest_20261230_default30_90") or {}
    w2s = w2.get("w2_strict_20261231") or {}
    soak_v2 = w2.get("soak_24h_v2_start") or {}
    wd = w2.get("watchdog") or {}
    soak = w2.get("soak") or {}
    soak_postfix = w2.get("soak_post_fix_latest") or {}
    soak_pre = w2.get("soak_pre_fix") or {}
    soak_24 = w2.get("soak_24h_progress") or {}
    soak_24_fail = w2.get("soak_24h_post_fix_fail_20261228") or {}
    tests = metrics.get("tests") or {}
    git = metrics.get("git") or {}
    fb = metrics.get("feedback") or {}
    wake = pw.get("wake_preview_ms") or {}
    lines = [
        "# 灶灵 ZaoLing · 硬数字与口径清账（唯一真源）",
        "",
        f"> 由 `scripts/metrics_report.py` 自动生成；生成时间 {time.strftime('%Y-%m-%d %H:%M:%S')}。",
        "> 对外材料（README / PITCH / 提交材料）不再手写散落计数，统一引用本页并由 `scripts/claims_lint.py` 守门。",
        "",
        "## 1. 代码与测试",
        "",
        "| 指标 | 数值 | 复算命令 / 说明 |",
        "|---|---|---|",
        f"| 分支 / 提交 | `{git.get('branch') or '-'}` @ `{git.get('commit') or '-'}` | `git rev-parse --short HEAD` |",
        f"| 全量 pytest 收集用例 | {tests.get('collected') if tests.get('collected') is not None else '未采集'} 例 | `python3 -m pytest --collect-only -q`（以本机实测为准） |",
        "| claims 口径守门 | `python3 scripts/claims_lint.py` | 禁词 + 必含口径 + 数字对齐 `data/metrics.json` |",
        "",
        "## 2. 菜谱库与覆盖率（本地确定性检索）",
        "",
        "| 指标 | 数值 | 复算命令 / 说明 |",
        "|---|---|---|",
        f"| 菜谱总数 | **{r.get('total')} 道** | `kitchen/recipes.json` 真值库（不靠大模型编步骤） |",
        f"| 菜谱库体积（仓库文件） | {r.get('file_kib')} KiB（{r.get('file_bytes')} bytes） | `stat -f%z kitchen/recipes.json` |",
        f"| 常见食材池覆盖 | **{cov.get('covered')}/{cov.get('pool')}**（ratio={cov.get('ratio')}，pass={cov.get('pass')}，underused={cov.get('underused')}） | `python3 scripts/coverage_report.py` |",
        f"| 演示高频食材 20 样 | **{demo.get('ok')}/{demo.get('total')}** 均有 ≥2 道菜 | `python3 scripts/coverage_report.py` |",
        "",
        "## 3. 板端运行实测（松果 CAM / maixcam2-943c）",
        "",
        "| 指标 | 数值 | 口径说明 |",
        "|---|---|---|",
        f"| 板端 App 进程 RSS | {app.get('vm_rss_kb')} kB（约 {app.get('rss_mib')} MiB；HWM {app.get('vm_hwm_kb')} kB） | 完整 App（相机/视觉/UI/语音等）进程驻留，**不是**纯后台服务；不与竞品“管理后台 ≤30MB”直接对比（来源 `data/board_runtime.json`） |",
        f"| 板端菜谱库文件 | {rt.get('recipes', {}).get('bytes')} bytes（{rt.get('recipes', {}).get('kib')} KiB） | `/maixapp/zaoling/kitchen/recipes.json` |",
        f"| 本地菜谱检索耗时 | 平均 {rec.get('avg_ms')} ms · p50 {rec.get('p50_ms')} ms · p95 {rec.get('p95_ms')} ms（{rec.get('runs')} 次） | 板端 `cooking.recommend` 确定性检索，不含 VLM/网络 |",
        "",
        "## 4. 预筛节省率（真实板端 bench）",
        "",
        "| 场景 | total | VLM analyzed | prefilter skipped | 节省率 | 来源 |",
        "|---|---|---|---|---|---|",
    ]
    for pf in pfs:
        lines.append(
            f"| {pf.get('label')} | {pf.get('total')} | {pf.get('analyzed')} | {pf.get('skipped')} | **{pf.get('save_pct')}%** | `{pf.get('file')}` |")
    lines += [
        "",
        "> 预筛按 16×16 灰度帧差复用旧判定；省的是 VLM 调用次数，不是准确率承诺。",
        "",
        "## 5. 板端 VLM（MAP）时延",
        "",
        "| 指标 | 数值 | 说明 |",
        "|---|---|---|",
        f"| MiniCPM-V-4.7-1B（板端 MAP） | p50 **{mp.get('p50_s')}s** · max **{mp.get('max_s')}s** · {mp.get('ok')}/{mp.get('total')} 成功 | 含网络请求；来源 `data/map_latency.json` |",
        "",
        "## 6. 闲时省电 / 快速唤醒（板端实测）",
        "",
        "| 指标 | 数值 | 说明 |",
        "|---|---|---|",
        f"| 唤醒首帧预览 | {('触摸 ' + str(wake.get('touch')) + ' ms') if wake.get('touch') is not None else '未测'} · {('语音 ' + str(wake.get('voice')) + ' ms') if wake.get('voice') is not None else '未测'} | 休眠中触摸/语音唤醒到预览刷新；来源 `data/board_power_test.json` |",
        f"| 降亮 / 熄屏背光 | {pw.get('dim_backlight')} / {pw.get('sleep_backlight')}（初始 {pw.get('initial_backlight')}） | 熄屏时停止 UI 重绘与相机高频预览，语音监听保持 |",
        f"| 2026-12-28 新相机省电复测（sleep_fps=1） | 首帧唤醒 触摸 **{(pwr.get('wake_preview_ms') or {}).get('touch')}ms** / 语音 **{(pwr.get('wake_preview_ms') or {}).get('voice')}ms**；预览 fps active **{(pwr.get('preview_fps') or {}).get('active_est')}** → dim **{(pwr.get('preview_fps') or {}).get('dim_est')}** → sleep **{(pwr.get('preview_fps') or {}).get('sleep_est')}**；CPU busy **{(pwr.get('cpu_busy_pct') or {}).get('active_est')}%** → sleep **{(pwr.get('cpu_busy_pct') or {}).get('sleep_est')}%** | 来源 `data/board_power_retest_20261228.json`；10.91s 短样本（2 轮 dim→sleep→触摸/语音唤醒）；CPU 是软件采样，不是瓦数 |",
        f"| 2026-12-30 默认 30/90s 省电复测 | 首帧唤醒 触摸 **{(pwr30.get('wake_preview_ms') or {}).get('touch')}ms** / 语音 **{(pwr30.get('wake_preview_ms') or {}).get('voice')}ms**；预览 fps active **{(pwr30.get('preview_fps') or {}).get('active_est')}** → dim **{(pwr30.get('preview_fps') or {}).get('dim_est')}** → sleep **{(pwr30.get('preview_fps') or {}).get('sleep_est')}**；CPU busy **{(pwr30.get('cpu_busy_pct') or {}).get('active_est')}%** → dim **{(pwr30.get('cpu_busy_pct') or {}).get('dim_est')}%** → sleep **{(pwr30.get('cpu_busy_pct') or {}).get('sleep_est')}%** | 来源 `data/board_power_retest_default30_90_20261230.json`；{pwr30.get('loop_elapsed_s')}s / {pwr30.get('cycles')} 轮 / timed_out={str(pwr30.get('timed_out')).lower()}；默认 idle_dim_sec=30 / idle_sleep_sec=90；**非 24h、无瓦数** |",
        "",
        "## 6.5 W2/W6 真板补测（2026-12-31 W2 严格采集；2027-01-01 W6 v2 24h RUNNING）",
        "",
        "| 指标 | 数值 | 说明 / 边界 |",
        "|---|---|---|",
        f"| 历史巡检审计（W2） | {de.get('records_total')} 条记录 / {de.get('rounds')} 轮 / {de.get('span_hours')}h；unknown 轮次率 **{(float(de.get('unknown_round_rate') or 0) * 100):.2f}%**；目标 unknown 率 {(float(de.get('target_unknown_rate') or 0) * 100):.2f}% | 来源 `data/board_dynamic_eval.json`（2026-12-28 刷新）；场景含厨房/办公桌混合（{json.dumps(de.get('scene_hints') or {}, ensure_ascii=False)}）；**仍不是真实厨房 6 场景标签化动态评测** |",
        f"| 历史预筛节省（W2） | {(de.get('prefilter') or {}).get('sessions')} 会话 / {(de.get('prefilter') or {}).get('total')} 次目标 / 省 **{(de.get('prefilter') or {}).get('save_pct')}%** | `max_reuse_cap_seen={(de.get('prefilter') or {}).get('max_reuse_cap_seen')}`（旧历史会话多无 cap） |",
        f"| 历史相邻帧差（W2） | {(de.get('frame_diff') or {}).get('pairs_compared')} 对；动态占比 **{(de.get('frame_diff') or {}).get('dynamic_share_pct')}%**（阈值 {(de.get('frame_diff') or {}).get('threshold')}，p95={(de.get('frame_diff') or {}).get('diff_p95')}） | 只输出聚合，不搬运照片；不代表真实厨房动态率 |",
        f"| 真实厨房 W2 严格采集（2026-12-31） | status **{w2s.get('status') or '-'}** · {w2s.get('rows') or '-'} 帧 / 6 场景 × 12；risk_accuracy **{(w2s.get('predictions') or {}).get('risk_accuracy')}** · unknown_rate **{(w2s.get('predictions') or {}).get('unknown_rate')}** | 来源 `data/board_dynamic_eval_real_kitchen_strict_20261231.json`；明火离人 12 帧中 3 danger / 2 warn / 7 safe（漏报），板端俯拍沸腾段无可见白汽；**不写成通过** |",
        f"| 看门狗 kill -9 自恢复（W6） | **{wd.get('recovery_elapsed_sec')}s**（≤10s pass={wd.get('under_10s')}） | 来源 `data/board_watchdog_restart_test.json`；`write /tmp/run_app.txt + restart launcher` |",
        f"| soak pre-fix（发现问题） | verdict **{soak_pre.get('verdict') or '-'}** · {soak_pre.get('samples') or '-'} 样本 · console 失败 {((soak_pre.get('console') or {}).get('failures')) if soak_pre else '-'} | 看板每次重哈希全部历史照片导致线程堆积/OOM；见 `data/board_soak_pre_console_fix.json` |",
        f"| soak post-fix 基线（2026-12-23） | verdict **{soak.get('verdict') or '运行中'}** · {soak.get('samples') if soak.get('samples') is not None else '-'} 样本 · {soak.get('duration_sec') if soak.get('duration_sec') is not None else '-'}s · console 失败 {((soak.get('console') or {}).get('failures'))} | 来源 `data/board_soak.json`；294s 短测标 SMOKE，不冒充 24h |",
        f"| soak post-fix 最新（2026-12-27，clean 部署） | verdict **{soak_postfix.get('verdict') or '-'}** · {soak_postfix.get('samples') if soak_postfix.get('samples') is not None else '-'} 样本 · {soak_postfix.get('duration_sec') if soak_postfix.get('duration_sec') is not None else '-'}s · restarts {((soak_postfix.get('app') or {}).get('restarts')) if soak_postfix else '-'} · console 失败 {((soak_postfix.get('console') or {}).get('failures')) if soak_postfix else '-'} | 来源 `data/board_soak_postfix_20261227.json`；WARN 仅 `stale_audit_samples=3`（熄屏休眠设计）；**不是 24h 通过** |",
        f"| 24h soak 历史快照（2026-12-23） | verdict **{soak_24.get('verdict') or '运行中'}** · {soak_24.get('samples') if soak_24.get('samples') is not None else '-'} 样本 · {soak_24.get('duration_sec') if soak_24.get('duration_sec') is not None else '-'}s · console 失败 {((soak_24.get('console') or {}).get('failures')) if soak_24 else '-'} | 来源 `data/board_soak_24h_inprogress.json`；历史 5 分钟阶段快照，不是 post-fix 24h 终态 |",
        f"| post-fix 24h soak（2026-12-28 启动，23:13 快照） | verdict **{soak_24_fail.get('verdict') or '-'}** · {soak_24_fail.get('samples') if soak_24_fail.get('samples') is not None else '-'} 样本 · {soak_24_fail.get('duration_sec') if soak_24_fail.get('duration_sec') is not None else '-'}s · reasons `{soak_24_fail.get('reasons') or []}` | 来源 `data/board_soak_24h_postfix_20261228_snapshot_2313_fail.json`；22:20–22:26 部署打断 + `find_pids` 自匹配 soak PID + stale 180s 口径不匹配新休眠 cadence，**本轮 FAIL 作废重跑，不写成通过** |",
        f"| 24h soak v2（2027-01-01 07:40:36 启动） | status **{soak_v2.get('status') or '-'}** · service `{soak_v2.get('service') or '-'}` · start {soak_v2.get('started_at') or '-'} · expected end {soak_v2.get('expected_end_at') or '-'} | 来源 `data/board_soak_24h_20270101_v2_start.json`；**RUNNING，终态未出前不写 PASS**；旧 12-31 轮作废证据 `data/board_soak_24h_20261231_incident_2254.json` |",
        "",
        "## 7. 声光电屏反馈规范",
        "",
        f"- 规范 cue 数：**{fb.get('cues')}** 类（`{', '.join(fb.get('keys') or [])}`），详见 `docs/FEEDBACK-SPEC.md`；",
        "- 同一 cue 统一映射：屏幕边框颜色/时长 + 补光灯脉冲 + 提示音 + 语音提示，并在对应 `audit_log` 记录 `meta.feedback`。",
        "",
        "## 8. 管理台（可演示）",
        "",
        "- 单文件 HTML + Python 标准库 HTTP：`python3 scripts/console.py --lan --port 8770`；",
        "- Tab：今日看板 / 场景预设 / 菜谱与食材 / 通知与硬件 / 模拟灶灵；说明见 `docs/CONSOLE.md`。",
        "",
        "## 9. 口径纪律",
        "",
        "- **不写未实测数字**：旧文案里散落的历史测试收集数已清理，统一引用本页（`data/metrics.json` 为机器可读真源）；",
        "- **营养数据**只做日常粗估（±30%），非医疗诊断/处方；",
        "- **隐私口径**：板端视觉语义理解走 MAP，出网仅限推理帧与结构化事件，非连续录像；",
        "- **语义口径**：away = 离开厨房/无人值守，不写成“离家”；旧语音口令「我出门了」仅作兼容输入保留。",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="生成灶灵硬数字真源（data/metrics.json + docs/METRICS.md）")
    ap.add_argument("--no-write", action="store_true", help="不写文件，只打印 JSON")
    ap.add_argument("--json", action="store_true", help="只打印 JSON")
    ap.add_argument("--skip-tests", action="store_true",
                    help="不现场跑 pytest --collect-only，复用已有 data/metrics.json 的测试数")
    args = ap.parse_args(argv)

    metrics = _metrics()
    if args.skip_tests:
        old = _read_json(METRICS_JSON) or {}
        if isinstance(old.get("tests"), dict) and old["tests"].get("collected") is not None:
            metrics["tests"] = old["tests"]
    metrics["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    metrics["recompute"] = "python3 scripts/metrics_report.py"

    if not args.no_write:
        METRICS_JSON.parent.mkdir(parents=True, exist_ok=True)
        METRICS_JSON.write_text(
            json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        METRICS_MD.parent.mkdir(parents=True, exist_ok=True)
        METRICS_MD.write_text(_md(metrics), encoding="utf-8")
    if args.json or args.no_write:
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
    else:
        r = metrics["recipes"]
        print(f"metrics written: recipes={r['total']} coverage={r['coverage']['covered']}/{r['coverage']['pool']} "
              f"tests={metrics['tests'].get('collected')} -> {METRICS_JSON.relative_to(ROOT)}, {METRICS_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())