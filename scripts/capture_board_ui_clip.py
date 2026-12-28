#!/usr/bin/env python3
"""采集真板 UI 动态片段（远程控制 /api/hw-test 截屏轮询）。

用途：不依赖 HDMI 采集卡，直接通过管理台「远程控制」按需开启 0.4s 全量状态，
定时触发板端截屏并下载 640×480 JPEG，按真实时间戳用 ffmpeg 合成 H.264 片段。
默认只做干跑；必须显式传 --apply 才会开启远程控制与点击按钮，并在 finally 关闭。

例：
  python3 scripts/capture_board_ui_clip.py --apply \
      --tap patrol --duration 10 --interval 0.35 \
      --out video/shots/02.mp4
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_remote_control_evidence import ApiError, Client  # noqa: E402


def capture(client: Client, *, apply: bool, duration: float, interval: float,
            tap: str = "", out: Path, fps: int = 24) -> dict:
    result = {"schema": "zaoling.board_ui_clip.v1", "apply": apply,
              "tap": tap, "duration": duration, "interval": interval,
              "frames": 0, "timestamps": []}
    if not apply:
        result["note"] = "干跑：未开启远程、未截屏；加 --apply 执行"
        return result
    enabled = False
    frames: list[tuple[bytes, float]] = []
    t_start = time.monotonic()
    try:
        client.post("/api/hw-test/remote", {"enabled": True, "reason": "capture_clip"})
        enabled = True
        # 等板端进入全量状态
        deadline = time.time() + 6.0
        while time.time() < deadline:
            st, _, _ = client.get("/api/hw-test/state")
            b = st.get("board") or {}
            if st.get("remote_enabled") and not b.get("minimal"):
                break
            time.sleep(0.2)
        if tap:
            r, _, ms = client.post("/api/hw-test/command", {"action": "tap", "target": tap})
            result["tap_response"] = {"ok": r.get("ok"), "request_ms": ms,
                                      "msg": r.get("message") or r.get("error")}
            time.sleep(0.25)
        last_seq = None
        while time.monotonic() - t_start < duration:
            t0 = time.monotonic()
            r, _, _ = client.post("/api/hw-test/command",
                                  {"action": "screenshot", "trigger": "manual"})
            sc = (r or {}).get("screen") or {}
            if r.get("ok") and sc.get("seq") and sc.get("seq") != last_seq:
                q = f"/api/hw-test/screen.jpg?seq={sc.get('seq')}&t={sc.get('ts')}"
                img, code, _ = client.get(q, raw=True, timeout=8.0)
                if code == 200 and img:
                    frames.append((img, time.monotonic() - t_start))
                    result["timestamps"].append(round(time.monotonic() - t_start, 2))
                    last_seq = sc.get("seq")
            remaining = interval - (time.monotonic() - t0)
            if remaining > 0:
                time.sleep(remaining)
        result["frames"] = len(frames)
        result["elapsed_sec"] = round(time.monotonic() - t_start, 2)
        if not frames:
            raise ApiError("未采集到任何真板截屏帧")
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.suffix.lower() in (".jpg", ".jpeg"):
            out.write_bytes(frames[-1][0])
            result["saved"] = str(out)
            return result
        ffmpeg = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
        if not Path(ffmpeg).exists():
            raise ApiError("找不到 ffmpeg，无法合成视频")
        with tempfile.TemporaryDirectory(prefix="board_ui_clip_") as td:
            td = Path(td)
            lines = ["ffconcat version 1.0"]
            for i, (img, ts) in enumerate(frames):
                fp = td / f"f_{i:05d}.jpg"
                fp.write_bytes(img)
                nxt = frames[i + 1][1] if i + 1 < len(frames) else ts + interval
                dur = max(0.08, min(1.5, nxt - ts))
                lines.append(f"file '{fp.as_posix()}'")
                lines.append(f"duration {dur:.3f}")
            # ffconcat 需要最后一帧重复一次以应用 duration
            lines.append(f"file '{(td / (f'f_{len(frames)-1:05d}.jpg')).as_posix()}'")
            (td / "concat.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                   "-f", "concat", "-safe", "0", "-i", str(td / "concat.txt"),
                   "-vf", "fps=24,format=yuv420p", "-c:v", "libx264",
                   "-preset", "medium", "-crf", "18", "-movflags", "+faststart",
                   "-an", str(out)]
            subprocess.run(cmd, check=True)
        result["saved"] = str(out)
        result["bytes"] = out.stat().st_size
        result["note"] = "截屏轮询合成的真板 UI 动态片段（非外部相机录屏，画面为板端 640×480 实屏）"
        return result
    finally:
        if enabled:
            try:
                client.post("/api/hw-test/remote",
                            {"enabled": False, "reason": "capture_clip_cleanup"})
                result["remote_disabled"] = True
            except Exception as e:  # noqa: BLE001
                result["remote_disabled"] = False
                result["remote_disable_error"] = f"{type(e).__name__}: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default=os.environ.get("KITCHEN_CONSOLE_BASE",
                                                      "http://192.168.31.186:8770"))
    ap.add_argument("--token", default=os.environ.get("KITCHEN_CONSOLE_TOKEN", ""))
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--tap", default="", help="可选：开始前远程点击的菜单 target（如 patrol）")
    ap.add_argument("--duration", type=float, default=8.0)
    ap.add_argument("--interval", type=float, default=0.35)
    ap.add_argument("--out", default="video/shots/02.mp4")
    args = ap.parse_args()
    client = Client(args.base, args.token)
    res = capture(client, apply=args.apply, duration=args.duration,
                  interval=args.interval, tap=args.tap, out=Path(args.out))
    print(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
