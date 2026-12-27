#!/usr/bin/env python3
"""真板硬件测试桥回归：管理台「模拟灶灵 → 真板硬件测试」。

覆盖：
- 命令校验/文件队列；
- 管理台 API：state/命令/截屏图/鉴权/离线/参数错误/HTML section；
- 板端主循环真实接入：模式切换、菜单合成点击、静默语音文字、异步截屏、状态上报，
  且不产生任何扬声器播报（voice_callout 空）。
"""
from __future__ import annotations

import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kitchen import audit_log, board_ui, console, hw_test, state as state_mod  # noqa: E402
from kitchen.state import KitchenState  # noqa: E402


@pytest.fixture(autouse=True)
def _restore_state_limits():
    state_mod.reset_runtime_limits()
    yield
    state_mod.reset_runtime_limits()


# ---------------------------------------------------------------- fake maix
class _Color:
    @staticmethod
    def from_rgb(*rgb):
        return rgb


class _Canvas:
    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.texts = []

    def draw_rect(self, *a, **k):
        pass

    def draw_string(self, x, y, text, color, scale=1):
        self.texts.append((x, y, str(text), color, scale))

    def draw_image(self, *a, **k):
        pass

    def save(self, path):
        Path(path).write_bytes(b"fake-jpeg-bytes")


class _ImageMod:
    Color = _Color
    Image = _Canvas

    @staticmethod
    def load_font(name, path, size=22):
        return None

    @staticmethod
    def set_default_font(name):
        return None

    @staticmethod
    def load(path):
        return None


class _Disp:
    def width(self):
        return 640

    def height(self):
        return 480

    def show(self, c):
        pass


class _Touch:
    def __init__(self):
        self.events = []

    def read(self):
        if self.events:
            return self.events.pop(0)
        return (0, 0, False)


def _make_ui():
    disp, touch = _Disp(), _Touch()

    class Display:
        @staticmethod
        def Display():
            return disp

    class Touchscreen:
        @staticmethod
        def TouchScreen():
            return touch

    ui = board_ui.KitchenUI(_maix=(Display, _ImageMod, Touchscreen, None))
    ui._ensure()
    ui._touch = touch
    return ui


def _wait(pred, timeout=5.0, step=0.03):
    deadline = time.time() + timeout
    while time.time() < deadline:
        v = pred()
        if v:
            return v
        time.sleep(step)
    return pred()


# ---------------------------------------------------------------- helpers
def test_build_command_validation_and_queue(tmp_path):
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "nope"})
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "tap", "target": ""})
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "mode", "mode": "bad"})
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "voice_text", "text": "  "})

    root = hw_test.ensure_layout(tmp_path / "hw_test")
    cmd = hw_test.enqueue_command(root, {"action": "tap", "target": "tab_recipe"})
    got = hw_test.take_one_command(root)
    assert got and got["id"] == cmd["id"] and got["target"] == "tab_recipe"
    assert hw_test.take_one_command(root) is None

    hw_test.write_result(root, "id1", {"ok": True, "message": "好的"})
    assert hw_test.wait_result(root, "id1", 0.2)["message"] == "好的"
    hw_test.write_json_atomic(root / "screen.json",
                              {"ok": True, "req_id": "shot1", "ts": 1.0})
    meta, err = hw_test.wait_screen(root, "shot1", 0.2)
    assert meta and meta["req_id"] == "shot1" and err is None


# ---------------------------------------------------------------- console API
class _ConsoleServer:
    def __init__(self, data_dir: Path, *, token: str = ""):
        self.srv = console.make_server(
            "127.0.0.1", 0, data_dir=data_dir,
            recipes_path=ROOT / "kitchen" / "recipes.json",
            now_fn=None, token=token)
        self.port = self.srv.server_address[1]
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def url(self, path: str) -> str:
        return f"http://127.0.0.1:{self.port}{path}"

    def req(self, method: str, path: str, body: dict | None = None,
            headers: dict | None = None):
        raw = None if body is None else json.dumps(body).encode("utf-8")
        h = dict(headers or {})
        if raw is not None:
            h["Content-Type"] = "application/json"
        r = urllib.request.Request(self.url(path), data=raw, headers=h, method=method)
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def _fresh_board(root: Path):
    hw_test.ensure_layout(root)
    hw_test.write_json_atomic(root / "state.json", {
        "ts": time.time(), "seq": 1, "page": "patrol", "mode_id": "patrol",
        "omni_state": "", "omni_available": False, "power_state": "active",
        "modes": hw_test.modes_payload("patrol", "", omni_available=False),
        "buttons": [{"target": "toggle_mode", "label": "切到离开厨房",
                     "group": "底部菜单", "rect": [0, 0, 10, 10], "confirm": False}],
        "last_sim_voice": None,
    })


def _fake_board_worker(root: Path, seen: list, stop: threading.Event):
    """模拟板端：读 inbox 写 result/screen。"""
    while not stop.is_set():
        cmd = hw_test.take_one_command(root)
        if not cmd:
            time.sleep(0.02)
            continue
        seen.append(cmd)
        if cmd["action"] == "screenshot":
            meta = {"ts": time.time(), "seq": len(seen), "ok": True,
                    "req_id": cmd["id"], "trigger": cmd.get("trigger"),
                    "width": 640, "height": 480, "bytes": 14,
                    "copy_ms": 1.0, "encode_ms": 2.0, "capture_ms": 5.0}
            sp = hw_test.screen_path(root)
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_bytes(b"fake-jpeg-bytes")
            hw_test.write_json_atomic(root / "screen.json", meta)
            hw_test.write_result(root, cmd["id"], {"ok": True, "screen": meta})
        else:
            msg = "已切到烹饪模式" if cmd["action"] == "mode" else ""
            hw_test.write_result(root, cmd["id"], {
                "ok": True, "queued": True, "message": msg})
        hw_test.append_event(root, {"type": cmd["action"], "id": cmd["id"], "ok": True})


def test_console_hw_test_html_state_commands_screen_and_auth(tmp_path):
    html = console.PAGE_HTML
    for needle in ("远程控制", "hwTestModes", "hwTestMenu", "btnHwShot",
                   "chkHwShotTimer", "hwTestVoiceText", "btnHwVoiceSend",
                   "/api/hw-test/state", "/api/hw-test/command"):
        assert needle in html

    data_dir = tmp_path / "data"
    root = hw_test.root_dir(data_dir)
    _fresh_board(root)

    # 离线：state 不新鲜 → 直说离线，不排假队列
    hw_test.write_json_atomic(root / "state.json", {"ts": time.time() - 60})
    srv = _ConsoleServer(data_dir)
    try:
        code, _, raw = srv.req("GET", "/api/hw-test/state")
        assert code == 200
        st = json.loads(raw)
        assert st["ok"] and st["online"] is False
        code, _, raw = srv.req("POST", "/api/hw-test/command",
                               {"action": "tap", "target": "toggle_mode"})
        out = json.loads(raw)
        assert code == 200 and out["ok"] is False and out["offline"] is True
        code, _, _ = srv.req("POST", "/api/hw-test/command", {"action": "bad"})
        assert code == 400
    finally:
        srv.close()

    # 在线：真实队列 + 截屏图 + 事件
    _fresh_board(root)
    hw_test.append_event(root, {"type": "mode", "mode": "recipe",
                                "message": "已切到烹饪模式", "ok": True})
    seen: list = []
    stop = threading.Event()
    wt = threading.Thread(target=_fake_board_worker,
                          args=(root, seen, stop), daemon=True)
    wt.start()
    srv = _ConsoleServer(data_dir, token="secret")
    try:
        code, _, _ = srv.req("GET", "/api/hw-test/state")
        assert code == 401
        q = "?token=secret"
        code, _, raw = srv.req("GET", "/api/hw-test/state" + q)
        st = json.loads(raw)
        assert code == 200 and st["online"] is True
        assert st["board"]["page"] == "patrol"
        assert st["events"] and st["events"][0]["type"] == "mode"

        hdrs = {"X-Console-Token": "secret"}
        code, _, raw = srv.req("POST", "/api/hw-test/command",
                               {"action": "mode", "mode": "recipe"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] is True and out["message"] == "已切到烹饪模式"

        code, _, raw = srv.req("POST", "/api/hw-test/command",
                               {"action": "voice_text", "text": "今晚吃什么"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] is True and out["queued"] is True
        assert _wait(lambda: any(c["action"] == "voice_text" for c in seen), 2.0)

        # 远程控制开关：关闭后只保留最小心跳，可随时重新开启
        code, _, raw = srv.req("POST", "/api/hw-test/remote", {"enabled": False}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] and out["remote_enabled"] is False
        assert out["remote"]["heartbeat_sec"] == hw_test.REMOTE_HEARTBEAT_SEC
        code, _, raw = srv.req("GET", "/api/hw-test/state" + q)
        st = json.loads(raw)
        assert st["remote_enabled"] is False and st["heartbeat_sec"] == hw_test.REMOTE_HEARTBEAT_SEC
        code, _, _ = srv.req("POST", "/api/hw-test/remote", {}, hdrs)
        assert code == 400
        code, _, raw = srv.req("POST", "/api/hw-test/remote", {"enabled": True}, hdrs)
        assert code == 200 and json.loads(raw)["remote_enabled"] is True

        # 点击画面坐标（tap_at）：走同一命令队列，返回 target/miss
        code, _, raw = srv.req("POST", "/api/hw-test/command",
                               {"action": "tap_at", "x": 320, "y": 430}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] is True and out["queued"] is True
        assert _wait(lambda: any(c["action"] == "tap_at" for c in seen), 2.0)

        code, _, raw = srv.req("POST", "/api/hw-test/command",
                               {"action": "screenshot", "trigger": "manual"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] is True
        assert out["screen"]["ok"] is True and out["screen"]["trigger"] == "manual"

        code, hdrs_out, raw = srv.req("GET", "/api/hw-test/screen.jpg" + q)
        assert code == 200 and raw == b"fake-jpeg-bytes"
        assert "image/jpeg" in (hdrs_out.get("Content-Type") or hdrs_out.get("content-type") or "")
        assert not (root / "screen.jpg").exists(), "截屏图片不应写进数据盘"
    finally:
        stop.set()
        wt.join(timeout=2)
        srv.close()


# ---------------------------------------------------------------- board loop
def _base_kwargs(tmp_path, root, **extra):
    kw = dict(
        log_path=str(tmp_path / "events.jsonl"),
        hw_test_dir=str(root),
        state=KitchenState(mode="home"), mode="home", interval=999, rounds=0,
        targets=[{"id": "stove", "label": "灶台"}],
        sinks={"log_only": lambda m: None},
        live_interval=0.01, live_frame_fn=lambda: None,
        harness_enabled=False, background_patrol=False, first_use_guide=False,
        omni_auto_return_sec=0.0,
    )
    kw.update(extra)
    return kw


def test_board_loop_hw_bridge_mode_tap_voice_silent_and_screenshot(tmp_path):
    ui = _make_ui()
    root = hw_test.ensure_layout(tmp_path / "hw_test")
    spoken: list[str] = []
    stop_evt = threading.Event()
    errors: list[str] = []

    def runner():
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=stop_evt.is_set,
            **_base_kwargs(tmp_path, root,
                           sinks={"voice_callout": spoken.append,
                                  "log_only": lambda m: None}),
        )

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    try:
        state = _wait(lambda: (hw_test.read_json(root / "state.json")
                               if hw_test.read_json(root / "state.json") else None), 5.0)
        assert state, "主循环未上报 state.json"
        assert state["mode_id"] == "patrol"
        buttons = {b["target"]: b for b in state["buttons"]}
        assert {"tab_patrol", "tab_recipe", "voice_btn", "patrol",
                "toggle_mode"} <= set(buttons)
        assert "ack" not in buttons, "正常态不应常驻确认在场按钮"
        assert "离开" in buttons["toggle_mode"]["label"]

        # 1) 异步截屏：主循环拷贝画布 + 后台线程编码到内存盘（不写数据盘）
        shot = hw_test.enqueue_command(root, {"action": "screenshot", "trigger": "manual"})
        meta, err = hw_test.wait_screen(root, shot["id"], timeout=4.0)
        assert meta and meta["ok"] and err is None, (meta, err)
        assert hw_test.screen_path(root).read_bytes() == b"fake-jpeg-bytes"
        assert not (root / "screen.jpg").exists(), "调试截屏图片不应落在数据盘"
        assert meta["width"] == 640 and meta["height"] == 480
        assert meta["req_id"] == shot["id"]

        # 2) 模式切换：巡检 → 烹饪 → 巡检
        cmd = hw_test.enqueue_command(root, {"action": "mode", "mode": "recipe"})
        res = hw_test.wait_result(root, cmd["id"], 3.0)
        assert res and res["ok"] and res["page"] == "recipe", res
        st = _wait(lambda: (hw_test.read_json(root / "state.json")
                            if (hw_test.read_json(root / "state.json") or {}).get("page") == "recipe"
                            else None), 3.0)
        assert st and st["mode_id"] == "recipe"
        targets = {b["target"] for b in st["buttons"]}
        assert {"recipe_upload_btn", "recipe_voice_btn"} <= targets
        labels = " ".join(b["label"] for b in st["buttons"])
        assert "手机补图" in labels and "随口说" in labels

        cmd = hw_test.enqueue_command(root, {"action": "mode", "mode": "patrol"})
        res = hw_test.wait_result(root, cmd["id"], 3.0)
        assert res and res["ok"] and res["page"] == "patrol", res

        # 3) 菜单合成点击：走真实 hit/分发路径，切换在家/离开厨房
        cmd = hw_test.enqueue_command(root, {"action": "tap", "target": "toggle_mode"})
        res = hw_test.wait_result(root, cmd["id"], 2.0)
        assert res and res["ok"] and res["queued"] is True
        def _away_state():
            s = hw_test.read_json(root / "state.json") or {}
            return s if s.get("mode") == "away" else None
        st = _wait(_away_state, 3.5)
        assert st and st["mode"] == "away" and ui.mode == "away", (st, ui.mode)
        toggle_btn = [b for b in st["buttons"] if b["target"] == "toggle_mode"]
        assert toggle_btn and ("在家" in toggle_btn[0]["label"])
        evs = hw_test.recent_events(root, 50)
        assert any(e.get("type") == "tap" and e.get("phase") == "dispatch"
                   and e.get("target") == "toggle_mode" for e in evs), evs

        # 4) 菜单不存在 → 明确失败（不静默吞掉）
        cmd = hw_test.enqueue_command(root, {"action": "tap", "target": "recipe_confirm"})
        res = hw_test.wait_result(root, cmd["id"], 2.0)
        assert res and res["ok"] is False and "没有按钮" in (res.get("error") or "")

        # 5) 文字模拟语音：直接走语音命令链，不发声（TTS 静默，记录本来会说的回复）
        # 菜单点击（toggle_mode）走真实按钮路径会正常播报，先清空再验证模拟语音不产生任何播报。
        _wait(lambda: len(spoken) >= 1, 2.0)
        spoken.clear()
        cmd = hw_test.enqueue_command(root, {"action": "voice_text", "text": "烹饪模式"})
        res = hw_test.wait_result(root, cmd["id"], 4.0)
        assert res and res["ok"] and res["silent"] is True, res
        assert res["reply"], res
        assert res["page"] == "recipe", res
        assert spoken == [], f"模拟语音不应播报 TTS：{spoken}"
        st = _wait(lambda: (hw_test.read_json(root / "state.json")
                            if (hw_test.read_json(root / "state.json") or {}).get("last_sim_voice")
                            else None), 3.0)
        assert st and st["last_sim_voice"]["text"] == "烹饪模式"
        assert "烹饪" in st["last_sim_voice"]["reply"]

        # 6) 语音模式在未配置 Omni 时明确报错，不卡死主循环
        cmd = hw_test.enqueue_command(root, {"action": "mode", "mode": "voice"})
        res = hw_test.wait_result(root, cmd["id"], 2.0)
        assert res and res["ok"] is False and "语音模式" in (res.get("error") or "")

        # 7) 定时截屏（第二次截屏）仍正常，序号递增
        shot2 = hw_test.enqueue_command(root, {"action": "screenshot", "trigger": "timer"})
        meta2, err2 = hw_test.wait_screen(root, shot2["id"], timeout=4.0)
        assert meta2 and meta2["ok"] and err2 is None
        assert meta2["seq"] > meta["seq"]
        assert meta2["trigger"] == "timer"

        evs = hw_test.recent_events(root, 80)
        types = [e.get("type") for e in evs]
        assert "mode" in types and "voice_text" in types and "screenshot" in types
    except Exception as e:  # noqa: BLE001
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        stop_evt.set()
        t.join(timeout=5)
    assert not errors, errors
    assert not t.is_alive(), "主循环未退出"

# ---------------------------------------------------------------- QA 真板真实语音回应
def test_board_loop_hw_voice_text_qa_mode_responds_with_real_voice(tmp_path, monkeypatch):
    """qa 模式：模拟输入不合成人声，但设备按真实语音命令执行，并真实播报回复。"""
    monkeypatch.setenv("KITCHEN_ENV", "qa")
    ui = _make_ui()
    root = hw_test.ensure_layout(tmp_path / "hw_test")
    spoken: list[str] = []
    stop_evt = threading.Event()
    errors: list[str] = []

    def runner():
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=stop_evt.is_set,
            **_base_kwargs(tmp_path, root,
                           sinks={"voice_callout": spoken.append,
                                  "log_only": lambda m: None}),
        )

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    try:
        state = _wait(lambda: hw_test.read_json(root / "state.json"), 5.0)
        assert state, "主循环未上报 state.json"
        cmd = hw_test.enqueue_command(root, {"action": "voice_text", "text": "烹饪模式"})
        res = hw_test.wait_result(root, cmd["id"], 4.0)
        assert res and res["ok"] and res["voice_reply"] is True, res
        assert res["silent"] is False, res
        assert res["page"] == "recipe", res
        assert res["reply"], res
        got = _wait(lambda: (list(spoken) if spoken else None), 3.0)
        assert got, "qa 真板应把语音回复交给真实播报通道"
        assert any("烹饪" in str(x) for x in got), got
        st = _wait(lambda: (hw_test.read_json(root / "state.json") or {}).get("last_sim_voice"), 3.0)
        assert st and st.get("voice_reply") is True and st.get("silent") is False, st
    except Exception as e:  # noqa: BLE001
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        stop_evt.set()
        t.join(timeout=5)
    assert not errors, errors
    assert not t.is_alive()


# ---------------------------------------------------------------- remote control
def test_build_command_tap_at_and_remote_flag(tmp_path):
    cmd = hw_test.build_command({"action": "tap_at", "x": "123.6", "y": 45})
    assert cmd["x"] == 124 and cmd["y"] == 45
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "tap_at", "x": None})
    with pytest.raises(hw_test.HwTestError):
        hw_test.build_command({"action": "tap_at", "x": 9999, "y": 0})

    root = hw_test.ensure_layout(tmp_path / "hw")
    assert hw_test.remote_state(root)["enabled"] is True
    off = hw_test.set_remote_enabled(root, False)
    assert off["enabled"] is False and hw_test.remote_enabled(root) is False
    assert hw_test.remote_state(root)["heartbeat_sec"] == hw_test.REMOTE_HEARTBEAT_SEC
    assert hw_test.set_remote_enabled(root, True)["enabled"] is True
    t0 = time.time()
    touched = hw_test.touch_remote_activity(root, t0)
    st_r = hw_test.remote_state(root)
    assert touched == t0 and st_r["enabled"] is True and st_r["last_active_ts"] == t0
    assert hw_test.RC_IDLE_CLOSE_SEC == 300


def test_board_loop_tap_at_hit_miss_and_remote_heartbeat(tmp_path):
    ui = _make_ui()
    root = hw_test.ensure_layout(tmp_path / "hw_test")
    stop_evt = threading.Event()
    errors: list[str] = []

    def runner():
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=stop_evt.is_set,
            **_base_kwargs(tmp_path, root,
                           sinks={"log_only": lambda m: None}),
        )

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    try:
        st = _wait(lambda: hw_test.read_json(root / "state.json"), 5.0)
        assert st and st["remote_enabled"] is True and st["buttons"]
        toggle = next(b for b in st["buttons"] if b["target"] == "toggle_mode")
        x, y, w, h = toggle["rect"]
        hit_cmd = hw_test.enqueue_command(root, {
            "action": "tap_at", "x": int(x + w // 2), "y": int(y + h // 2)})
        res = hw_test.wait_result(root, hit_cmd["id"], 2.5)
        assert res and res["ok"] and res["target"] == "toggle_mode" and res["queued"], res
        st2 = _wait(lambda: (lambda s: s if s and s.get("mode") == "away" else None)(
            hw_test.read_json(root / "state.json")), 3.0)
        assert st2 and ui.mode == "away", (st2, ui.mode)

        miss_cmd = hw_test.enqueue_command(root, {"action": "tap_at", "x": 5, "y": 300})
        miss = hw_test.wait_result(root, miss_cmd["id"], 2.5)
        assert miss and miss["ok"] and miss["miss"] is True and "miss" in miss["message"]
        evs = hw_test.recent_events(root, 80)
        assert any(e.get("type") == "tap" and e.get("phase") == "miss"
                   and e.get("action") == "tap_at" for e in evs)

        # 关闭远程控制：板端只写最小心跳（没有 buttons/modes），但仍在线
        hw_test.set_remote_enabled(root, False)
        hb = _wait(lambda: (lambda s: s if s and s.get("minimal") and s.get("remote_enabled") is False
                            else None)(hw_test.read_json(root / "state.json")), 3.5)
        assert hb and hb.get("heartbeat") is True and hb.get("buttons") == []
        # 随时重新打开：恢复全量状态和按钮
        hw_test.set_remote_enabled(root, True)
        full = _wait(lambda: (lambda s: s if s and s.get("remote_enabled") is True
                              and s.get("buttons") else None)(
            hw_test.read_json(root / "state.json")), 3.5)
        assert full and any(b["target"] == "patrol" for b in full["buttons"])
    except Exception as e:  # noqa: BLE001
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        stop_evt.set()
        t.join(timeout=5)
    assert not errors, errors
    assert not t.is_alive(), "主循环未退出"


def test_control_route_lan_guard_and_remote_settings_audit(tmp_path):
    # 访问边界：只允许私网/回环（含 Tailscale CGNAT），公网来源拒绝
    assert console.is_lan_client("127.0.0.1")
    assert console.is_lan_client("192.168.31.20")
    assert console.is_lan_client("10.1.2.3")
    assert console.is_lan_client("100.100.1.2")
    assert not console.is_lan_client("8.8.8.8")
    assert not console.is_lan_client("172.32.0.1")
    assert not console.is_lan_client("not-an-ip")

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    srv = _ConsoleServer(data_dir, token="t0k")
    try:
        # 手机/直达页 /control 恢复：与管理台远程控制 Tab 共用同一套组件与接口
        code, _, raw = srv.req("GET", "/control?token=t0k")
        assert code == 200
        control_html = raw.decode("utf-8")
        for needle in ("远程控制", 'id="tab-sim"', 'id="hwTestCard"',
                       'id="hwTestScreen"', 'id="btnRemoteToggle"',
                       'id="hwTestModes"', 'id="hwTestMenu"',
                       'id="btnRcSaveSettings"', 'id="rcDebugArea"',
                       "function rcPauseForHidden", "function rcToggleRemote"):
            assert needle in control_html, needle
        assert 'id="tab-dashboard"' not in control_html
        assert 'data-tab="dashboard"' not in control_html
        # 同一套组件：/control 直接复用管理台的远程控制 DOM 与 JS（不是复制品）
        assert console._REMOTE_SECTION in control_html
        assert console._REMOTE_JS in control_html
        # 无令牌仍要 401
        code, _, _ = srv.req("GET", "/control")
        assert code == 401

        code, _, raw = srv.req("GET", "/?token=t0k")
        html = raw.decode("utf-8")
        assert code == 200 and 'id="tab-sim"' in html
        assert "无操作 5 分钟自动关闭" in html
        assert "安全边界" in html and "仅局域网访问" in html
        assert "function rcPauseForHidden" in html and "function hwAutoCloseNow" not in html
        # 桌面管理台保留远程控制 Tab；手机端管理台隐藏该 Tab（手机走 /control）
        assert '.tab-btn[data-tab="sim"]{display:none}' in html
        assert "function isMobileView()" in html and "if(name === 'sim' && isMobileView()) name = 'dashboard';" in html
        assert "if(q === 'sim' && isMobileView()) return 'dashboard';" in html
        # 页面隐藏暂停时胶囊优先显示暂停态，不继续显示倒计时
        assert "if(HW.autoPaused){" in html and "页面隐藏：已自动暂停（最小心跳）" in html

        hdrs = {"X-Console-Token": "t0k"}
        # 远程开关：reason 入库 + 写哈希审计链
        code, _, raw = srv.req("POST", "/api/hw-test/remote",
                               {"enabled": False, "reason": "page_hidden"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["remote_enabled"] is False
        assert out["remote"]["reason"] == "page_hidden"
        code, _, raw = srv.req("POST", "/api/hw-test/remote",
                               {"enabled": True, "reason": "page_visible"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["remote_enabled"] is True
        assert out["remote"]["last_active_ts"] > 0

        # 多客户端空闲护栏：刚有操作时，空闲旧页的 idle_auto_close 被忽略，不会误关别人的远程控制
        hw_root = hw_test.root_dir(data_dir)
        code, _, raw = srv.req("POST", "/api/hw-test/remote",
                               {"enabled": False, "reason": "idle_auto_close"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out.get("ignored") is True and out["remote_enabled"] is True
        # 超过 5 分钟没人操作时，自动关闭正常生效
        hw_test.touch_remote_activity(hw_root, time.time() - hw_test.RC_IDLE_CLOSE_SEC - 5)
        code, _, raw = srv.req("POST", "/api/hw-test/remote",
                               {"enabled": False, "reason": "idle_auto_close"}, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["remote_enabled"] is False
        assert out["remote"]["reason"] == "idle_auto_close"
        code, _, raw = srv.req("POST", "/api/hw-test/remote",
                               {"enabled": True, "reason": "page_visible"}, hdrs)
        assert code == 200 and json.loads(raw)["remote_enabled"] is True

        # 设置保存：写事件流 + 哈希审计（actor=remote_console）
        code, _, raw = srv.req("POST", "/api/hardware/settings", {
            "safety": {"stove_hot_threshold": 0.55,
                       "person_grace_sec": 30,
                       "away_return_grace_sec": 15,
                       "ack_sec": 90},
            "power": {"idle_dim_sec": 15, "idle_sleep_sec": 45},
        }, hdrs)
        out = json.loads(raw)
        assert code == 200 and out["ok"] is not False, out
        audit_path = data_dir / "audit.jsonl"
        rows = audit_log.read_audit(audit_path)
        actions = [e.get("action") for e in rows]
        assert "remote_toggle" in actions and "remote_settings" in actions
        st_entry = next(e for e in rows if e.get("action") == "remote_settings")
        assert st_entry["meta"]["actor"] == "remote_console"
        assert st_entry["meta"]["remote"] is True
        assert audit_log.verify_audit_chain(audit_path)["ok"] is True
        events = hw_test.recent_events(hw_test.root_dir(data_dir), 20)
        assert any(e.get("type") == "settings" and e.get("ok") is True for e in events)
        code, _, raw = srv.req("GET", "/api/hw-test/state?token=t0k")
        st = json.loads(raw)
        assert any(e.get("type") == "settings" for e in st["events"])
    finally:
        srv.close()


def test_hw_state_events_filter_screenshot_noise_keep_failures(tmp_path):
    root = hw_test.ensure_layout(tmp_path / "hw")
    for i in range(20):
        hw_test.append_event(root, {"type": "screenshot", "ok": True,
                                    "trigger": "timer", "bytes": 1000 + i})
    hw_test.append_event(root, {"type": "mode", "ok": True, "mode": "recipe"})
    hw_test.append_event(root, {"type": "screenshot", "ok": False,
                                "error": "板端画布尚未初始化"})
    hw_test.append_event(root, {"type": "voice_text", "ok": True, "text": "今晚吃什么"})
    evs = hw_test.recent_interaction_events(root, limit=30)
    types = [e.get("type") for e in evs]
    assert "mode" in types and "voice_text" in types
    assert types.count("screenshot") == 1  # 只保留失败的截屏，不冲掉交互流
    assert evs[-1]["type"] == "voice_text"


def test_board_remote_blocks_safety_actions_and_audits(tmp_path):
    ui = _make_ui()
    ui.set_report({"ts": time.time(), "risk": "danger",
                   "summary": "灶台明火离人，请立即查看", "detail": []})
    ui.alert_sink("灶台明火离人，请立即查看")
    ui.render()
    root = hw_test.ensure_layout(tmp_path / "hw_test")
    stop_evt = threading.Event()
    errors: list[str] = []

    def runner():
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=stop_evt.is_set,
            **_base_kwargs(tmp_path, root,
                           sinks={"log_only": lambda m: None}),
        )

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    try:
        st = _wait(lambda: (lambda s: s if s and any(
            b.get("target") == "ack" for b in (s.get("buttons") or []))
            else None)(hw_test.read_json(root / "state.json")), 5.0)
        assert st, "异常未确认时应出现确认在场按钮"
        ack_btn = next(b for b in st["buttons"] if b["target"] == "ack")
        assert ack_btn.get("remote_safety") is True
        x, y, w, h = ack_btn["rect"]

        # 1) 按目标点击 ack：拦截 + 审计
        cmd1 = hw_test.enqueue_command(root, {"action": "tap", "target": "ack"})
        r1 = hw_test.wait_result(root, cmd1["id"], 2.5)
        assert r1 and r1["ok"] is False and r1.get("remote_safety") is True

        # 2) 点画面坐标命中 ack：同样拦截
        cmd2 = hw_test.enqueue_command(root, {
            "action": "tap_at", "x": int(x + w // 2), "y": int(y + h // 2)})
        r2 = hw_test.wait_result(root, cmd2["id"], 2.5)
        assert r2 and r2["ok"] is False and r2.get("remote_safety") is True
        assert "安全边界" in (r2.get("error") or "")

        # 3) 远程模拟语音「我在这里」：拦截（不能远程假装有人在家）
        cmd3 = hw_test.enqueue_command(root, {"action": "voice_text", "text": "我在这里"})
        r3 = hw_test.wait_result(root, cmd3["id"], 2.5)
        assert r3 and r3["ok"] is False and r3.get("remote_safety") is True
        assert ui.acknowledged is not True

        # 4) 普通菜单远程点击仍可用，且写入 remote_tap + mode_toggle 审计
        toggle = next(b for b in st["buttons"] if b["target"] == "toggle_mode")
        tx, ty, tw, th = toggle["rect"]
        cmd4 = hw_test.enqueue_command(root, {
            "action": "tap_at", "x": int(tx + tw // 2), "y": int(ty + th // 2)})
        r4 = hw_test.wait_result(root, cmd4["id"], 2.5)
        assert r4 and r4["ok"] and r4["target"] == "toggle_mode"
        _wait(lambda: ui.mode == "away", 3.0)
        assert ui.mode == "away"

        evs = hw_test.recent_events(root, 80)
        assert any(e.get("type") == "tap" and e.get("phase") == "blocked"
                   and e.get("remote_safety") for e in evs)
        audit_path = tmp_path / "audit.jsonl"
        rows = audit_log.read_audit(audit_path)
        acts = [e.get("action") for e in rows]
        assert acts.count("remote_blocked") >= 3
        assert "remote_tap" in acts
        mt = [e for e in rows if e.get("action") == "mode_toggle"
              and e.get("meta", {}).get("source") == "remote_console"]
        assert mt and mt[-1]["meta"].get("actor") == "remote_console"
        blocked = [e for e in rows if e.get("action") == "remote_blocked"]
        assert all(e["meta"].get("actor") == "remote_console" and e["meta"].get("remote")
                   for e in blocked)
        assert audit_log.verify_audit_chain(audit_path)["ok"] is True
    except Exception as e:  # noqa: BLE001
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        stop_evt.set()
        t.join(timeout=5)
    assert not errors, errors
    assert not t.is_alive(), "主循环未退出"


def test_board_remote_off_does_not_poll_commands(tmp_path):
    ui = _make_ui()
    root = hw_test.ensure_layout(tmp_path / "hw_test")
    hw_test.set_remote_enabled(root, False, reason="page_hidden")
    stop_evt = threading.Event()
    errors: list[str] = []

    def runner():
        board_ui.run_ui_loop(
            ui, lambda t: "", lambda p: {"normal": True},
            need_exit=stop_evt.is_set,
            **_base_kwargs(tmp_path, root,
                           sinks={"log_only": lambda m: None}),
        )

    t = threading.Thread(target=runner, daemon=True)
    t.start()
    try:
        hb = _wait(lambda: (lambda s: s if s and s.get("minimal")
                            and s.get("remote_enabled") is False else None)(
            hw_test.read_json(root / "state.json")), 5.0)
        assert hb and hb.get("heartbeat") is True and hb.get("buttons") == []
        # 关闭态塞一条命令：板端不应扫描 inbox，结果文件不会出现
        cmd = hw_test.enqueue_command(root, {"action": "mode", "mode": "recipe"})
        time.sleep(0.8)
        assert not (root / "results" / f"{cmd['id']}.json").exists()
        assert ui.page == "patrol"
        # 重新开启后命令才会被处理，证明只是关闭态不轮询
        hw_test.set_remote_enabled(root, True, reason="manual_on")
        res = hw_test.wait_result(root, cmd["id"], 3.0)
        assert res and res.get("ok") is True
    except Exception as e:  # noqa: BLE001
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        stop_evt.set()
        t.join(timeout=5)
    assert not errors, errors
    assert not t.is_alive(), "主循环未退出"
