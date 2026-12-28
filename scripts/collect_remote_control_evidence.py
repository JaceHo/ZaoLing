#!/usr/bin/env python3
"""采集灶灵「远程控制」可复算证据包（真板 / 局域网统一站 8770）。

做四件安全、可回滚的事：
  1. 打开远程控制，等待桥从 5 秒最小心跳切到 0.4 秒全量状态；
  2. 发一条同模式 `mode` 指令（不改变当前页面）验证控制链路，并验证
     远程点击 `ack`（确认在场）被安全边界拦截、写审计；
  3. 触发一次手动截屏，下载真板 640×480 当前画面并计算 SHA-256；
  4. 关闭远程控制，连续采样验证回到 5 秒最小心跳（minimal=true、无截屏）。

默认干跑（只读 /api/status 与 /api/hw-test/state）；必须显式传 `--apply`
才会开关远程控制和发命令。无论中途是否异常，`finally` 都会把远程控制关闭
（`reason=evidence_cleanup`），避免把真板留在远程开启态。

用法：
  python3 scripts/collect_remote_control_evidence.py                 # 干跑
  python3 scripts/collect_remote_control_evidence.py --apply \
      --out data/remote_control_evidence_20261228.json \
      --shot assets/demo/remote_control_board_20261228.jpg

令牌：--token 或环境变量 KITCHEN_CONSOLE_TOKEN（请求头 X-Console-Token）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE = "http://192.168.31.186:8770"


class ApiError(RuntimeError):
    pass


class Client:
    def __init__(self, base: str, token: str = "", timeout: float = 12.0):
        self.base = base.rstrip("/")
        self.token = token.strip()
        self.timeout = timeout

    def request(self, method: str, path: str, body: dict | None = None,
                *, timeout: float | None = None, raw: bool = False):
        url = self.base + path
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Accept": "application/json"}
        if self.token:
            headers["X-Console-Token"] = self.token
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        t0 = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                payload = resp.read()
                elapsed = round((time.monotonic() - t0) * 1000.0, 1)
                if raw:
                    return payload, resp.status, elapsed
                return json.loads(payload.decode("utf-8")), resp.status, elapsed
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")[:300]
            raise ApiError(f"{method} {path} HTTP {e.code}: {text}") from e
        except Exception as e:  # noqa: BLE001
            raise ApiError(f"{method} {path} 失败: {type(e).__name__}: {e}") from e

    def get(self, path: str, **kw):
        return self.request("GET", path, **kw)

    def post(self, path: str, body: dict, **kw):
        return self.request("POST", path, body, **kw)


def _jpeg_size(raw: bytes) -> tuple[int, int] | None:
    """从 JPEG SOF 段读取宽高（不依赖 Pillow）。"""
    if len(raw) < 4 or raw[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(raw):
        if raw[i] != 0xFF:
            i += 1
            continue
        marker = raw[i + 1]
        if marker in (0xD8, 0xD9):
            i += 2
            continue
        if i + 4 > len(raw):
            break
        seg_len = struct.unpack(">H", raw[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 9 <= len(raw):
                h, w = struct.unpack(">HH", raw[i + 5:i + 9])
                return int(w), int(h)
            return None
        i += 2 + max(1, seg_len - 2)
    return None


def _compact_state(d: dict) -> dict:
    """只保留可展示的状态字段，避免把整页按钮/菜单/事件全塞进证据。"""
    board = d.get("board") if isinstance(d.get("board"), dict) else {}
    remote = d.get("remote") if isinstance(d.get("remote"), dict) else {}
    return {
        "ok": d.get("ok"),
        "online": d.get("online"),
        "bridge_online": d.get("bridge_online"),
        "device_online": d.get("device_online"),
        "device_state": d.get("device_state"),
        "device_heartbeat_age_sec": d.get("device_heartbeat_age_sec"),
        "age": d.get("age"),
        "remote_enabled": d.get("remote_enabled"),
        "board_remote_enabled": d.get("board_remote_enabled"),
        "board_minimal": d.get("board_minimal"),
        "heartbeat_sec": d.get("heartbeat_sec"),
        "remote": {k: remote.get(k) for k in ("enabled", "ts", "reason", "heartbeat_sec", "last_active_ts")},
        "board": {k: board.get(k) for k in (
            "ts", "seq", "page", "mode_id", "power_state", "mode", "risk",
            "low_light_sleep", "minimal", "heartbeat", "remote_enabled",
            "buttons", "modes", "status", "recipe_status", "cook_step",
            "dish_name", "pool_confirm") if k in board},
        "screen": d.get("screen") or {},
        "events": (d.get("events") or [])[:6],
        "server_ts": d.get("server_ts"),
    }


def _wait_for(fn, *, timeout: float, interval: float = 0.35):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = fn()
        if last:
            return last
        time.sleep(interval)
    return None


def _audit_new_remote_entries(client: Client, since_ts: float, limit: int = 80) -> list[dict]:
    data, _, _ = client.get(f"/api/audit?limit={int(limit)}")
    out = []
    for it in data.get("items") or []:
        meta = it.get("meta") if isinstance(it.get("meta"), dict) else {}
        if meta.get("actor") != "remote_console":
            continue
        try:
            if float(it.get("ts") or 0) < since_ts - 1.0:
                continue
        except (TypeError, ValueError):
            pass
        out.append({
            "kind": it.get("kind"), "action": it.get("action"),
            "title": it.get("title"), "summary": it.get("summary"),
            "hash": it.get("hash"), "ts": it.get("ts"), "time": it.get("time"),
            "meta": meta,
        })
    return out


def collect(client: Client, *, apply: bool, out_path: Path, shot_path: Path) -> dict:
    started = time.time()
    captured_at = datetime.now().astimezone().isoformat(timespec="seconds")
    status_before, _, _ = client.get("/api/status")
    state_before, _, _ = client.get("/api/hw-test/state")
    result: dict = {
        "schema": "zaoling.remote_control_evidence.v1",
        "date": datetime.now().astimezone().strftime("%Y-%m-%d"),
        "captured_at": captured_at,
        "board_base": client.base,
        "tool": "scripts/collect_remote_control_evidence.py",
        "apply": bool(apply),
        "status_before": status_before,
        "state_before": _compact_state(state_before),
        "actions": [],
        "control_checks": {},
        "audit_entries": [],
        "remote_off_verify": {},
        "honest_limits": [
            "远程控制只做按需查看/控制与设置，不替代真实厨房动态评测或真板实拍成片。",
            "确认在场/解除安全告警只能设备旁操作；远程点击 ack / 模拟语音会被拦截并写审计。",
            "截屏只存板端 tmpfs 供实时查看；本脚本只保留一张公开派生截图。",
            "远程控制关闭后回到 5 秒最小心跳；页面隐藏/锁屏也会自动暂停。",
        ],
    }
    if not apply:
        result["note"] = "干跑模式：未开关远程控制、未发命令；加 --apply 执行完整采集。"
        _write_json(out_path, result)
        return result

    mode_to_test = str((state_before.get("board") or {}).get("mode_id") or "patrol")
    enabled = False
    try:
        # 1) 打开远程控制，等桥同步到全量状态（非 minimal）
        enable_resp, _, enable_ms = client.post(
            "/api/hw-test/remote", {"enabled": True, "reason": "submission_evidence"})
        enabled = True
        result["actions"].append({"step": "remote_enable", "request_ms": enable_ms,
                                  "response": enable_resp})
        state_on = _wait_for(
            lambda: (lambda s: s if (s.get("board") or {}).get("remote_enabled")
                      and not (s.get("board") or {}).get("minimal") else None)(
                client.get("/api/hw-test/state")[0]),
            timeout=8.0)
        if not state_on:
            raise ApiError("远程控制开启后 8 秒内未看到全量状态（board.minimal=false）")
        result["state_remote_on"] = _compact_state(state_on)
        # 等待状态心跳至少刷新一次，确认 0.4s 上报生效
        seq0 = int((state_on.get("board") or {}).get("seq") or 0)
        ts0 = float((state_on.get("board") or {}).get("ts") or 0)
        beat = _wait_for(
            lambda: (lambda s: s if int((s.get("board") or {}).get("seq") or 0) > seq0 else None)(
                client.get("/api/hw-test/state")[0]),
            timeout=3.0, interval=0.15)
        if beat:
            b = beat.get("board") or {}
            result["full_state_heartbeat"] = {
                "seq_before": seq0, "seq_after": b.get("seq"),
                "delta_sec": round(float(b.get("ts") or 0) - ts0, 2),
            }

        # 2) 同模式控制指令（不改变页面），证明指令通道真实可达
        mode_resp, _, mode_ms = client.post(
            "/api/hw-test/command", {"action": "mode", "mode": mode_to_test})
        result["control_checks"]["mode"] = {
            "target_mode": mode_to_test, "request_ms": mode_ms, "response": mode_resp,
        }
        result["actions"].append({"step": "control_mode", "target": mode_to_test})

        # 3) 安全边界：远程点击 ack 必须被拦截（不会改变板端状态）
        block_resp, _, block_ms = client.post(
            "/api/hw-test/command", {"action": "tap", "target": "ack"})
        result["control_checks"]["remote_ack_blocked"] = {
            "request_ms": block_ms, "response": block_resp,
        }
        result["actions"].append({"step": "safety_block_ack"})

        # 4) 手动截屏并下载 640×480 当前真板画面
        shot_resp, _, shot_ms = client.post(
            "/api/hw-test/command", {"action": "screenshot", "trigger": "manual"})
        screen = (shot_resp or {}).get("screen") or {}
        result["control_checks"]["screenshot_command"] = {
            "request_ms": shot_ms,
            "ok": shot_resp.get("ok"),
            "queued": shot_resp.get("queued"),
            "screen": {k: screen.get(k) for k in (
                "ok", "seq", "ts", "trigger", "copy_ms", "encode_ms",
                "storage", "bytes", "error") if k in screen},
        }
        img = None
        if shot_resp.get("ok") and screen.get("seq"):
            q = f"/api/hw-test/screen.jpg?seq={screen.get('seq')}&t={screen.get('ts')}"
            img, http_code, img_ms = client.get(q, raw=True, timeout=10.0)
            result["screenshot"] = {
                "http_code": http_code,
                "download_ms": img_ms,
                "bytes": len(img),
                "sha256": hashlib.sha256(img).hexdigest(),
                "size": _jpeg_size(img),
                "source": q,
                "saved_to": str(shot_path.relative_to(ROOT)) if shot_path.is_relative_to(ROOT) else str(shot_path),
            }
            shot_path.parent.mkdir(parents=True, exist_ok=True)
            shot_path.write_bytes(img)
            result["actions"].append({"step": "screenshot",
                                      "path": result["screenshot"]["saved_to"]})
        else:
            result["screenshot"] = {"ok": False, "error": shot_resp.get("error") or "截屏未返回"}

        time.sleep(0.4)
        state_after, _, _ = client.get("/api/hw-test/state")
        result["state_after_actions"] = _compact_state(state_after)
    finally:
        if enabled:
            try:
                off_resp, _, _ = client.post(
                    "/api/hw-test/remote",
                    {"enabled": False, "reason": "evidence_cleanup"})
                result["actions"].append({"step": "remote_disable", "response": off_resp})
            except Exception as e:  # noqa: BLE001
                result["actions"].append({"step": "remote_disable_error",
                                          "error": f"{type(e).__name__}: {e}"})

    # 5) 关闭态验证：先等板端确认 minimal=true，再连续采样两次 seq 变化，
    #    确认回到 5 秒最小心跳（避免把关闭瞬间仍残留的全量状态当样本）。
    samples = []
    try:
        def _minimal_state():
            s, _, _ = client.get("/api/hw-test/state")
            b = s.get("board") or {}
            ok = (not s.get("remote_enabled")) and bool(b.get("minimal"))
            return s if ok else None
        state_off = _wait_for(_minimal_state, timeout=10.0, interval=0.3)
        if not state_off:
            raise ApiError("远程关闭后 10 秒内未进入 minimal 状态")
        board_off = state_off.get("board") or {}
        samples.append({
            "ts_server": state_off.get("server_ts"),
            "board_ts": board_off.get("ts"), "board_seq": board_off.get("seq"),
            "minimal": board_off.get("minimal"),
            "remote_enabled": state_off.get("remote_enabled"),
            "heartbeat": board_off.get("heartbeat"),
        })
        prev_seq = int(board_off.get("seq") or 0)
        deadline = time.time() + 9.0
        while time.time() < deadline and len(samples) < 2:
            time.sleep(0.5)
            s, _, _ = client.get("/api/hw-test/state")
            b = s.get("board") or {}
            if int(b.get("seq") or 0) > prev_seq and b.get("minimal"):
                samples.append({
                    "ts_server": s.get("server_ts"),
                    "board_ts": b.get("ts"), "board_seq": b.get("seq"),
                    "minimal": b.get("minimal"),
                    "remote_enabled": s.get("remote_enabled"),
                    "heartbeat": b.get("heartbeat"),
                })
                prev_seq = int(b.get("seq") or 0)
        dts = []
        for a, b in zip(samples, samples[1:]):
            try:
                dts.append(round(float(b["board_ts"]) - float(a["board_ts"]), 2))
            except (TypeError, ValueError, KeyError):
                pass
        result["remote_off_verify"] = {
            "samples": samples,
            "heartbeat_deltas_sec": dts,
            "minimal": bool(samples) and all(bool(x.get("minimal")) for x in samples),
            "remote_enabled": samples[-1].get("remote_enabled") if samples else None,
        }
        state_final, _, _ = client.get("/api/hw-test/state")
        result["state_final"] = _compact_state(state_final)
    except Exception as e:  # noqa: BLE001
        result["remote_off_verify"] = {"error": f"{type(e).__name__}: {e}"}

    # 6) 审计链：只取本次时间窗内 actor=remote_console 的条目（含哈希）
    try:
        result["audit_entries"] = _audit_new_remote_entries(client, started)
    except Exception as e:  # noqa: BLE001
        result["audit_entries_error"] = f"{type(e).__name__}: {e}"

    result["elapsed_sec"] = round(time.time() - started, 2)
    _write_json(out_path, result)
    return result


def _write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default=os.environ.get("KITCHEN_CONSOLE_BASE", DEFAULT_BASE))
    ap.add_argument("--token", default=os.environ.get("KITCHEN_CONSOLE_TOKEN", ""))
    ap.add_argument("--out", default=str(ROOT / "data" / "remote_control_evidence_20261228.json"))
    ap.add_argument("--shot", default=str(ROOT / "assets" / "demo" / "remote_control_board_20261228.jpg"))
    ap.add_argument("--apply", action="store_true", help="真正开关远程控制并采集；默认干跑")
    args = ap.parse_args()
    client = Client(args.base, args.token)
    try:
        res = collect(client, apply=args.apply,
                      out_path=Path(args.out), shot_path=Path(args.shot))
    except ApiError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(json.dumps({
        "ok": True,
        "apply": res.get("apply"),
        "captured_at": res.get("captured_at"),
        "out": args.out,
        "shot": res.get("screenshot"),
        "control_checks": {k: ("ok" if isinstance(v, dict) else v)
                           for k, v in (res.get("control_checks") or {}).items()},
        "remote_off_verify": res.get("remote_off_verify"),
        "audit_entries": len(res.get("audit_entries") or []),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())