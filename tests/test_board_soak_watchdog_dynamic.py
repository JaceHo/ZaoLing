from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import board_dynamic_eval as bde  # noqa: E402
import board_soak as bs  # noqa: E402
import board_watchdog as bwd  # noqa: E402


def _audit_row(ts, risk="safe", photo=None, prefilter=None, detail=None):
    return {"ts": ts, "kind": "patrol",
            "photo": photo,
            "meta": {"risk": risk, "detail": detail or [],
                     "prefilter": prefilter or {"enabled": True, "total": 1,
                                                "analyzed": 1, "skipped": 0,
                                                "save_pct": 0.0}}}


def test_dynamic_eval_unknown_rate_prefilter_sessions_and_frame_diff(tmp_path):
    Image = pytest.importorskip("PIL.Image")
    photos = tmp_path / "audit_photos"
    photos.mkdir()
    # 2 张几乎相同画面 + 1 张明显不同画面
    Image.new("L", (32, 32), 20).save(photos / "a.jpg")
    Image.new("L", (32, 32), 21).save(photos / "b.jpg")
    Image.new("L", (32, 32), 220).save(photos / "c.jpg")
    rows = [
        _audit_row(100, "safe", "audit_photos/a.jpg",
                   {"enabled": True, "total": 1, "analyzed": 1, "skipped": 0,
                    "save_pct": 0.0},
                   [{"normal": True, "confidence": "高", "summary": "灶台无明显异常"}]),
        _audit_row(120, "unknown", "audit_photos/b.jpg",
                   {"enabled": True, "total": 2, "analyzed": 1, "skipped": 1,
                    "save_pct": 50.0},
                   [{"normal": None, "confidence": "未知",
                     "summary": "采集/判定失败（RuntimeError），转人工确认"}]),
        _audit_row(140, "safe", "audit_photos/c.jpg",
                   # total 回退 → 新会话
                   {"enabled": True, "total": 1, "analyzed": 1, "skipped": 0,
                    "save_pct": 0.0},
                   [{"normal": True, "confidence": "高", "summary": "灶台正常"}]),
    ]
    audit = tmp_path / "audit.jsonl"
    audit.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                     encoding="utf-8")
    res = bde.evaluate(audit, tmp_path, threshold=6.0)
    p = res["patrol"]
    assert p["rounds"] == 3
    assert p["risk_counts"]["unknown"] == 1
    assert p["target_verdicts"] == 3
    assert p["target_unknown"] == 1
    assert abs(p["target_unknown_rate"] - 1 / 3) < 1e-3
    assert p["unknown_reasons"][0]["count"] == 1
    assert res["prefilter"]["sessions"] == 2
    assert res["prefilter"]["total"] == 3
    assert res["prefilter"]["analyzed"] == 2
    assert res["prefilter"]["skipped"] == 1
    fd = res["frame_diff_archive"]
    assert fd["pairs_compared"] == 2
    assert fd["static_lt_threshold"] >= 1
    assert fd["dynamic_ge_threshold"] >= 1
    assert fd["diff_max"] >= 100


def test_dynamic_eval_empty_audit(tmp_path):
    audit = tmp_path / "empty.jsonl"
    audit.write_text("", encoding="utf-8")
    res = bde.evaluate(audit, None)
    assert res["patrol"]["rounds"] == 0
    assert res["patrol"]["target_unknown_rate"] is None
    assert res["prefilter"]["sessions"] == 0


def _fake_proc(tmp_path, *, with_app=True):
    proc = tmp_path / "proc"
    proc.mkdir()
    (proc / "meminfo").write_text(
        "MemTotal:        457732 kB\nMemFree:         120000 kB\n"
        "MemAvailable:    286784 kB\nBuffers:          10000 kB\nCached: 100000 kB\n",
        encoding="utf-8")
    (proc / "uptime").write_text("23933.74 20000.00\n", encoding="utf-8")
    if with_app:
        pid = proc / "4242"
        pid.mkdir()
        (pid / "cmdline").write_bytes(
            b"python3\x00/maixapp/apps/zaoling/main.py\x00")
        (pid / "status").write_text(
            "Name:\tpython3\nVmHWM:\t  40960 kB\nVmRSS:\t  20480 kB\n"
            "Threads:\t6\n", encoding="utf-8")
    return proc


def test_soak_sample_and_summary(tmp_path):
    proc = _fake_proc(tmp_path)
    thermal = tmp_path / "thermal"
    (thermal / "thermal_zone0").mkdir(parents=True)
    (thermal / "thermal_zone0" / "temp").write_text("43350\n", encoding="utf-8")
    audit = tmp_path / "audit.jsonl"
    audit.write_text(json.dumps(
        {"ts": 1000.0, "kind": "patrol", "meta": {"risk": "safe"}}) + "\n",
        encoding="utf-8")
    s1 = bs.sample_once(proc_root=proc, thermal_root=thermal,
                        audit_path=audit, console_url="", now=1000.0)
    assert s1["mem"]["mem_total_mb"] == pytest.approx(457732 / 1024, rel=1e-3)
    assert s1["mem"]["mem_avail_mb"] == pytest.approx(286784 / 1024, rel=1e-3)
    assert s1["app"]["pid"] == 4242
    assert s1["app"]["rss_mb"] == 20.0
    assert s1["thermal_c"] == 43.35
    s2 = bs.sample_once(proc_root=proc, thermal_root=thermal,
                        audit_path=audit, console_url="", now=1060.0)
    summary = bs.summarize([s1, s2], hostkind="board", host="maixcam2-test",
                           stale_sec=180)
    assert summary["samples"] == 2
    assert summary["app"]["restarts"] == 0
    assert summary["app"]["rss_mb"]["max"] == 20.0
    assert summary["thermal_c_max"] == 43.35
    # age_sec 在 1060 时 = 60s，未 stale；短烟测给 SMOKE
    assert summary["audit"]["stale_samples"] == 0
    assert summary["verdict"] == "SMOKE"


def test_soak_flags_restart_and_stale(tmp_path):
    s1 = {"ts": 0, "app": {"pid": 1, "rss_mb": 10, "hwm_mb": 11},
          "mem": {"mem_avail_mb": 200}, "thermal_c": 40,
          "audit": {"age_sec": 10, "bytes": 100, "events_bytes": 200},
          "console": {"ok": True, "latency_ms": 5}}
    s2 = {"ts": 120, "app": {"pid": 2, "rss_mb": 10, "hwm_mb": 11},
          "mem": {"mem_avail_mb": 90}, "thermal_c": 41,
          "audit": {"age_sec": 500, "bytes": 300, "events_bytes": 500},
          "console": {"ok": False, "latency_ms": 3}}
    summary = bs.summarize([s1, s2], stale_sec=180, mem_floor_mb=100)
    assert summary["verdict"] == "FAIL"
    assert summary["app"]["restarts"] == 1
    assert summary["audit"]["stale_samples"] == 1
    assert summary["console"]["failures"] == 1
    assert summary["audit"]["audit_bytes_growth_kb"] == pytest.approx(0.2, abs=0.01)


def test_watchdog_restart_success_and_backoff(tmp_path):
    alive = {"pids": []}
    calls = {"restart": 0, "lock": 0}
    clock = {"t": 1000.0}

    def restart():
        calls["restart"] += 1
        if calls["restart"] == 1:
            alive["pids"] = [777]
            return {"ok": True, "method": "switch_app"}
        return {"ok": False, "method": "failed"}

    def clean():
        calls["lock"] += 1
        return {"stale": True, "removed": True, "pid": 123}

    wd = bwd.Watchdog(out_path=tmp_path / "wd.json",
                      event_log=tmp_path / "wd.jsonl",
                      app_pids_fn=lambda: list(alive["pids"]),
                      launcher_active_fn=lambda: True,
                      restart_fn=restart, clean_lock_fn=clean,
                      clock=lambda: clock["t"], dead_threshold=1,
                      backoff_base=5.0, backoff_max=20.0)
    st = wd.check_once()
    assert st["action"] == "restarted"
    assert st["restarted"] is True
    assert wd.restarts == 1 and wd.stale_lock_cleanups == 1
    assert wd.consecutive_dead == 0
    # 再杀一次：本次重启失败 → 进入退避，下一次时间未到不重试
    alive["pids"] = []
    st = wd.check_once()
    assert st["action"] == "restart_failed"
    assert wd.failures == 1 and wd.backoff_sec == 5.0
    clock["t"] += 2.0
    st = wd.check_once()
    assert st["action"] == "skip_backoff"
    assert calls["restart"] == 2
    clock["t"] += 4.0
    st = wd.check_once()
    # 退避到期重试仍失败 → 指数退避翻倍到 10s
    assert st["action"] == "restart_failed"
    assert wd.backoff_sec == 10.0
    snap = json.loads((tmp_path / "wd.json").read_text(encoding="utf-8"))
    assert snap["checks"] >= 4 and snap["restarts"] == 1
    assert (tmp_path / "wd.jsonl").read_text(encoding="utf-8").count("\n") >= 2


def test_watchdog_skips_when_launcher_inactive_and_dry_run(tmp_path):
    wd = bwd.Watchdog(app_pids_fn=lambda: [], launcher_active_fn=lambda: False,
                      restart_fn=lambda: {"ok": True}, clean_lock_fn=lambda: {},
                      check_launcher=True)
    assert wd.check_once()["action"] == "skip_launcher_inactive"
    assert wd.restarts == 0
    wd2 = bwd.Watchdog(app_pids_fn=lambda: [], launcher_active_fn=lambda: True,
                       dry_run=True, restart_fn=lambda: {"ok": True},
                       clean_lock_fn=lambda: {})
    assert wd2.check_once()["action"] == "would_restart"
    assert wd2.restarts == 0


def test_clean_stale_busy_lock(tmp_path):
    proc = tmp_path / "proc"
    (proc / "555").mkdir(parents=True)
    lock = tmp_path / "busy"
    lock.write_text("555\n", encoding="utf-8")
    res = bwd.clean_stale_busy_lock(lock, proc)
    assert res["stale"] is False and res["removed"] is False and lock.exists()
    lock.write_text("99999\n", encoding="utf-8")
    res = bwd.clean_stale_busy_lock(lock, proc)
    assert res["stale"] is True and res["removed"] is True and not lock.exists()
    lock.write_text("not-a-pid", encoding="utf-8")
    res = bwd.clean_stale_busy_lock(lock, proc)
    assert res["removed"] is False and lock.exists()  # 解析不了不删

def test_vision_timeout_and_retries_env(monkeypatch):
    import kitchen.vision as vision
    calls = {"timeout": None, "n": 0}

    def fake_urlopen(req, timeout=None):
        calls["timeout"] = timeout
        calls["n"] += 1
        raise RuntimeError("stub timeout")

    monkeypatch.setattr(vision.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setenv("KITCHEN_VLM_TIMEOUT", "7")
    monkeypatch.setenv("KITCHEN_VLM_RETRIES", "0")
    img = ROOT / "tests" / "fixtures" / "ingredients3.jpg"
    v = vision.analyze_image(str(img), api="http://stub/v1", model="m")
    assert calls["timeout"] == 7
    assert calls["n"] == 1
    assert v["confidence"] == "未知"


def test_watchdog_board_env_includes_maix_libs(monkeypatch):
    monkeypatch.delenv("LD_LIBRARY_PATH", raising=False)
    env = bwd._board_env()
    assert "/usr/local/lib" in env["LD_LIBRARY_PATH"]
    assert "/soc/lib" in env["LD_LIBRARY_PATH"]
    assert "/usr/bin" in env["PATH"]


def test_default_restart_relaunch_without_launcher_restart(tmp_path, monkeypatch):
    run_file = tmp_path / "run_app.txt"
    calls = {"launcher": 0}

    def fail_launcher(service):
        calls["launcher"] += 1
        raise AssertionError("run_app.txt 已常驻时不应重启 launcher（会泄漏 AX_POOL）")

    def fake_wait(proc_root, pattern, timeout, sleep_fn):
        return [1234]

    monkeypatch.setattr(bwd, "_restart_launcher", fail_launcher)
    monkeypatch.setattr(bwd, "_wait_app", fake_wait)
    res = bwd.default_restart_fn(run_app_path=run_file)
    assert res["ok"] is True
    assert res["method"] == "run_app_daemon_relaunch"
    assert [s["method"] for s in res["steps"]] == ["prepare_run_app"]
    assert res["steps"][0]["result"]["written"] is True
    content = run_file.read_text(encoding="utf-8").splitlines()
    assert content[0] == "/maixapp/apps/zaoling/main.py"
    assert content[1] == "zaoling"
    assert calls["launcher"] == 0


def test_default_restart_falls_back_to_launcher_once(tmp_path, monkeypatch):
    run_file = tmp_path / "run_app.txt"
    calls = {"launcher": 0, "wait": 0}

    def fake_launcher(service):
        calls["launcher"] += 1
        return {"rc": 0}

    def fake_wait(proc_root, pattern, timeout, sleep_fn):
        calls["wait"] += 1
        return [1234] if calls["launcher"] >= 1 else []

    monkeypatch.setattr(bwd, "_restart_launcher", fake_launcher)
    monkeypatch.setattr(bwd, "_wait_app", fake_wait)
    res = bwd.default_restart_fn(run_app_path=run_file)
    assert res["ok"] is True
    assert res["method"] == "run_app_restart_launcher_fallback"
    assert calls["launcher"] == 1


def test_find_pids_only_matches_python_app_argv(tmp_path):
    proc = tmp_path / "proc"
    for pid, parts in {
        "100": [b"bash", b"-c", b"pgrep -f /maixapp/apps/zaoling/main.py"],
        "101": [b"python3", b"/maixapp/apps/zaoling/main.py"],
        "102": [b"bash", b"-c", b"echo /maixapp/apps/zaoling/main.py"],
        "103": [b"pgrep", b"-f", b"zaoling/main.py"],
    }.items():
        (proc / pid).mkdir(parents=True)
        (proc / pid / "cmdline").write_bytes(b"\x00".join(parts) + b"\x00")
    assert bwd.find_pids(proc, "zaoling/main.py") == [101]


def test_reclaim_orphan_ax_pools_without_board_proc(tmp_path):
    res = bwd.reclaim_orphan_ax_pools(proc_root=tmp_path,
                                      mem_info=tmp_path / "missing")
    assert res["supported"] is False and res["freed"] == []


def test_reclaim_app_owned_pools_skips_live_owner(tmp_path):
    import json as _json
    d = tmp_path / "owned"
    d.mkdir()
    f = d / f"{os.getpid()}.json"
    f.write_text(_json.dumps({"pid": os.getpid(), "ids": [5, 11]}), encoding="utf-8")
    fake_proc = tmp_path / "proc"
    (fake_proc / str(os.getpid())).mkdir(parents=True)
    res = bwd.reclaim_app_owned_pools(pool_dir=d, proc_root=fake_proc)
    assert res["files"] == [f.name]
    assert res["freed"] == [] and res["failed"] == []
    assert f.exists(), "活着 App 的登记文件不能删"


def test_watchdog_reclaims_app_owned_pools_before_pool_guard(tmp_path):
    calls = {"owned": 0, "pids": []}

    def owned_cleanup(pool_dir=None):
        calls["owned"] += 1
        return {"freed": [42], "failed": [], "files": [], "supported": True}

    def pids():
        return calls["pids"]

    wd = bwd.Watchdog(out_path=tmp_path / "wd.json",
                      event_log=tmp_path / "wd.jsonl",
                      app_pids_fn=pids,
                      pool_status_fn=lambda: {"used": 10, "ids": [], "max_id": 9},
                      launcher_active_fn=lambda: True,
                      media_fault_fn=lambda: False,
                      restart_fn=lambda **kw: {"ok": True, "method": "test"},
                      cleanup_orphans=False,
                      app_pool_dir=tmp_path / "owned",
                      app_pool_cleanup_fn=owned_cleanup)
    st = wd.check_once()
    assert calls["owned"] == 1
    assert st["app_pids"] == []
    assert wd.orphan_freed_total == 1
    assert any("cleanup_app_owned_pools" in line
               for line in (tmp_path / "wd.jsonl").read_text().splitlines())


def test_ax_pool_usage_parser_and_pressure_guard(tmp_path):
    pool = tmp_path / "pool"
    blocks = ["----ALL POOL INFO----"]
    for i in range(49):
        blocks.append("PoolId\tIsComm\tIsCache")
        blocks.append(f"{i}\t1\t0\tanonymous\t0x0\t4096\t4096\t1\t1\t0\t0")
        blocks.append("")
        blocks.append("Index\tBlockId")
    pool.write_text("\n".join(blocks), encoding="utf-8")
    usage = bwd.ax_pool_usage(pool)
    assert usage["used"] == 49 and usage["max_id"] == 48
    assert bwd.pool_pressure_reached(usage, 48) is True
    assert bwd.pool_pressure_reached(usage, 50) is False
    assert bwd.ax_pool_usage(tmp_path / "missing")["used"] is None
    calls = {"restart": 0}

    def restart():
        calls["restart"] += 1
        return {"ok": True}

    wd = bwd.Watchdog(out_path=tmp_path / "wd.json", event_log=tmp_path / "wd.jsonl",
                      app_pids_fn=lambda: [], launcher_active_fn=lambda: True,
                      restart_fn=restart, clean_lock_fn=lambda: {},
                      media_fault_fn=lambda: False,
                      pool_status_fn=lambda: usage,
                      pool_pressure_threshold=48,
                      clock=lambda: 1000.0)
    st = wd.check_once()
    assert st["action"] == "skip_pool_pressure"
    assert st["pool_pressure"] is True and st["media_fault"] is True
    assert calls["restart"] == 0
    snap = json.loads((tmp_path / "wd.json").read_text(encoding="utf-8"))
    assert snap["pool_skips"] == 1 and snap["media_fault_skips"] == 1


def test_verify_photos_cache_and_start_line(tmp_path, monkeypatch):
    from kitchen import audit_log as al
    img = tmp_path / "p.jpg"
    img.write_bytes(b"jpeg-bytes")
    declared = al._sha_bytes(img.read_bytes())
    audit = tmp_path / "audit.jsonl"
    entry = {"ts": 1.0, "kind": "patrol", "photo": "p.jpg",
             "photo_sha256": declared}
    audit.write_text(json.dumps(entry, ensure_ascii=False) + "\n", encoding="utf-8")
    al._PHOTO_HASH_CACHE.clear()
    calls = {"n": 0}
    orig = al._sha_bytes

    def counted(data):
        calls["n"] += 1
        return orig(data)

    monkeypatch.setattr(al, "_sha_bytes", counted)
    first = al.verify_photos(audit, [entry], start_line=7)
    second = al.verify_photos(audit, [entry], start_line=7)
    assert first["ok"] and first["total"] == 1 and first["ok_count"] == 1
    assert second["ok"] and second["ok_count"] == 1
    assert calls["n"] == 1  # 第二遍复用缓存，不重读/重哈希同一照片
    entry_bad = {"ts": 2.0, "kind": "patrol", "photo": "missing.jpg",
                 "photo_sha256": "x"}
    res = al.verify_photos(audit, [entry_bad], start_line=12)
    assert res["ok"] is False and res["issues"][0]["line"] == 12


def test_soak_find_pids_skips_self_and_wrapper_cmdlines(tmp_path):
    proc = _fake_proc(tmp_path)
    # 模拟 soak 自身/外层 shell：命令行带 --app-pattern 与 board_soak.py
    for pid, cmd in (
        (9990, b"python3\x00scripts/board_soak.py\x00--app-pattern\x00zaoling/main.py\x00"),
        (9991, b"sh\x00-c\x00python3 board_soak.py --app-pattern zaoling/main.py\x00"),
    ):
        d = proc / str(pid)
        d.mkdir()
        (d / "cmdline").write_bytes(cmd)
        (d / "status").write_text("Name:\tpython3\nVmRSS:\t 100 kB\n", encoding="utf-8")
    # 不应把 soak/wrapper 当 App；仍能匹配真实 App 4242
    assert bs.find_pids(proc, "zaoling/main.py") == [4242]


def test_soak_ignores_stale_while_low_light_sleep(tmp_path):
    proc = _fake_proc(tmp_path)
    audit = tmp_path / "audit.jsonl"
    audit.write_text(json.dumps(
        {"ts": 1000.0, "kind": "patrol", "meta": {"risk": "safe"}}) + "\n",
        encoding="utf-8")
    ui_events = tmp_path / "ui_events.jsonl"
    rows = [
        {"ts": 2000.0, "event": "patrol_cadence", "tier": "night", "interval": 120.0},
        {"ts": 3000.0, "event": "patrol_low_light_enter", "reason": "sensor_noise"},
    ]
    # 低光休眠持续很久后，文件尾部会被 live_preview_stats 淹没；仍须识别休眠
    rows += [{"ts": 3001.0 + i, "event": "live_preview_stats", "fps": 0.1}
             for i in range(3000)]
    ui_events.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                         encoding="utf-8")
    s = bs.sample_once(proc_root=proc, audit_path=audit,
                       ui_events_path=ui_events, console_url="", now=3600.0)
    assert s["audit"]["low_light_sleep"] is True
    assert s["audit"]["age_sec"] == 2600.0
    assert s["audit"]["cadence_tier"] == "night"
    summary = bs.summarize([s], stale_sec=420.0)
    assert summary["audit"]["stale_samples"] == 0
    assert summary["audit"]["stale_ignored_low_light"] == 1
    assert bs.DEFAULT_STALE_SEC >= 600.0  # 300s cadence + 180s VLM + 抖动余量
    # 唤醒事件后恢复 stale 判定
    with ui_events.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": 3600.0, "event": "patrol_low_light_wake"},
                           ensure_ascii=False) + "\n")
        f.write(json.dumps({"ts": 3600.0, "event": "patrol_cadence",
                            "tier": "active", "interval": 20.0},
                           ensure_ascii=False) + "\n")
    s2 = bs.sample_once(proc_root=proc, audit_path=audit,
                        ui_events_path=ui_events, console_url="", now=3600.0)
    assert s2["audit"]["low_light_sleep"] is False
    assert bs.summarize([s2], stale_sec=420.0)["audit"]["stale_samples"] == 1


def test_soak_exempts_stale_under_static_night_cadence_and_checks_trace(tmp_path):
    proc = _fake_proc(tmp_path)
    audit = tmp_path / "audit.jsonl"
    audit.write_text(json.dumps(
        {"ts": 1000.0, "kind": "patrol", "meta": {"risk": "safe"}}) + "\n",
        encoding="utf-8")
    ui_events = tmp_path / "ui_events.jsonl"
    ui_events.write_text(json.dumps({
        "ts": 3000.0, "event": "patrol_cadence", "tier": "night_static",
        "interval": 300.0, "power": "sleep", "night": True, "low_light": False,
    }, ensure_ascii=False) + "\n", encoding="utf-8")
    trace = tmp_path / "qa_trace.jsonl"
    trace.write_text(json.dumps({"ts": 3000.0, "seq": 92, "kind": "ui.screen"}) + "\n",
                     encoding="utf-8")
    # 静态睡眠同帧会跳过写 audit（本轮无新事件），但不能判停摆；qa_trace 仍在推进
    s = bs.sample_once(proc_root=proc, audit_path=audit,
                       ui_events_path=ui_events, trace_path=trace,
                       console_url="", now=1480.0)
    assert s["audit"]["cadence_tier"] == "night_static"
    assert s["trace"]["seq"] == 92
    summary = bs.summarize([s], stale_sec=420.0)
    assert summary["audit"]["stale_samples"] == 0
    assert summary["audit"]["stale_ignored_cadence"] == 1
    assert summary["audit"]["trace_stale_samples"] == 0
    # qa_trace 也长期不更新才判停摆（超过 cadence 300 + 窗口 180 + 余量 60）
    s_stuck = bs.sample_once(proc_root=proc, audit_path=audit,
                             ui_events_path=ui_events, trace_path=trace,
                             console_url="", now=3601.0)
    assert bs.summarize([s_stuck], stale_sec=420.0)["audit"]["trace_stale_samples"] == 1
    # 非 backoff（active）下的 audit 过期仍照常判 stale
    ui_events.write_text(json.dumps({
        "ts": 3600.0, "event": "patrol_cadence", "tier": "active",
        "interval": 20.0, "power": "active", "night": False, "low_light": False,
    }, ensure_ascii=False) + "\n", encoding="utf-8")
    s_active = bs.sample_once(proc_root=proc, audit_path=audit,
                              ui_events_path=ui_events, trace_path=trace,
                              console_url="", now=3601.0)
    assert bs.summarize([s_active], stale_sec=420.0)["audit"]["stale_samples"] == 1


def test_soak_state_heartbeat_exempts_audit_silence_until_it_goes_stale(tmp_path):
    import os
    proc = _fake_proc(tmp_path)
    audit = tmp_path / "audit.jsonl"
    audit.write_text(json.dumps(
        {"ts": 1000.0, "kind": "patrol", "meta": {"risk": "safe"}}) + "\n",
        encoding="utf-8")
    ui_events = tmp_path / "ui_events.jsonl"
    ui_events.write_text(json.dumps({
        "ts": 3600.0, "event": "patrol_cadence", "tier": "active",
        "interval": 20.0, "power": "active", "night": False, "low_light": False,
    }, ensure_ascii=False) + "\n", encoding="utf-8")
    trace = tmp_path / "qa_trace.jsonl"
    trace.write_text(json.dumps({"ts": 1000.0, "seq": 1, "kind": "ui.screen"}) + "\n",
                     encoding="utf-8")
    state = tmp_path / "board_state.json"
    state.write_text(json.dumps({"updated_ts": 3600.0, "mode": "home"}), encoding="utf-8")
    s_fresh = bs.sample_once(proc_root=proc, audit_path=audit,
                             ui_events_path=ui_events, trace_path=trace,
                             state_path=state, console_url="", now=3601.0)
    summary = bs.summarize([s_fresh], stale_sec=420.0)
    assert summary["audit"]["stale_samples"] == 0
    assert summary["audit"]["stale_ignored_state"] == 1
    assert summary["audit"]["trace_stale_samples"] == 0
    # 巡检循环也停摆：board_state.json 长时间不更新才判 stale
    state.write_text(json.dumps({"updated_ts": 1000.0, "mode": "home"}), encoding="utf-8")
    os.utime(state, (1000.0, 1000.0))
    s_stuck = bs.sample_once(proc_root=proc, audit_path=audit,
                             ui_events_path=ui_events, trace_path=trace,
                             state_path=state, console_url="", now=3601.0)
    summary_stuck = bs.summarize([s_stuck], stale_sec=420.0)
    assert summary_stuck["audit"]["stale_samples"] == 1


def test_soak_ui_event_tracker_reads_incrementally(tmp_path):
    ui = tmp_path / "ui_events.jsonl"
    ui.write_text(json.dumps({"ts": 1.0, "event": "patrol_cadence",
                              "tier": "sleep_static", "interval": 300.0}) + "\n",
                  encoding="utf-8")
    tr = bs.UiEventTracker(ui)
    st = tr.poll()
    assert st["cadence_tier"] == "sleep_static"
    assert st["cadence_interval"] == 300.0
    with ui.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": 2.0, "event": "patrol_low_light_enter"}) + "\n")
        f.write(json.dumps({"ts": 3.0, "event": "live_preview_stats"}) + "\n")
    st = tr.poll()
    assert st["low_light_sleep"] is True
    assert st["cadence_tier"] == "sleep_static"
    with ui.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": 4.0, "event": "patrol_low_light_wake"}) + "\n")
    assert tr.poll()["low_light_sleep"] is False


def test_watchdog_boot_grace_avoids_launcher_restart_leak(tmp_path):
    calls = {"restart": 0, "clock": 1000.0, "pids": []}

    def restart():
        calls["restart"] += 1
        calls["pids"] = [777]
        return {"ok": True, "method": "restart_launcher"}

    wd = bwd.Watchdog(out_path=tmp_path / "wd.json",
                      app_pids_fn=lambda: list(calls["pids"]),
                      launcher_active_fn=lambda: True,
                      restart_fn=restart, clean_lock_fn=lambda: {"stale": False},
                      clock=lambda: calls["clock"], dead_threshold=1,
                      boot_grace_sec=45.0, uptime_fn=lambda: 12.0)
    st = wd.check_once()
    assert st["action"] == "observe_boot_grace"
    assert st["restarted"] is False
    assert calls["restart"] == 0
    assert wd.restarts == 0 and wd.consecutive_dead == 0
    # 宽限结束后 App 仍不在，才走正常重启路径
    wd.uptime_fn = lambda: 60.0
    st = wd.check_once()
    assert st["action"] == "restarted"
    assert calls["restart"] == 1
