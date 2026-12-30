#!/usr/bin/env python3
"""松果 CAM 板端 W2 原始帧采集器（固定机位、640×480 JPEG、同场景连续 3s）。

注意：相机同一时刻只能被一个进程持有；运行前必须停掉 launcher.service
（它会拉起灶灵 main.py）。本脚本只抓原始帧，不裁切、不缩放、不改分辨率。

用法（板端）：
    systemctl stop launcher.service
    python3 scripts/board_w2_capture.py \
      --out-dir /maixapp/zaoling/data/w2_capture_20261230 \
      --scene 空灶 --slug kongzao --frames 12 --interval 3.0
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SCENES = {
    "空灶": {"slug": "kongzao", "expected_risk": "safe", "expected_targets": "灶台"},
    "沸腾蒸汽": {"slug": "feiteng_zhengqi", "expected_risk": "warn", "expected_targets": "灶台"},
    "明火离人": {"slug": "minghuo_li_ren", "expected_risk": "danger", "expected_targets": "灶台,人在场"},
    "人进出": {"slug": "ren_jinchu", "expected_risk": "safe", "expected_targets": "人在场,灶台"},
    "弱光逆光": {"slug": "ruoguang_niguang", "expected_risk": "safe", "expected_targets": "灶台"},
    "水槽线缆干扰": {"slug": "shuicao_xianlan", "expected_risk": "safe", "expected_targets": "水槽"},
}


def _now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def capture(scene: str, slug: str, out_dir: Path, frames: int, interval: float,
            no_manifest: bool = False, note: str = "") -> dict:
    from kitchen.board import RealtimeCamera

    meta = SCENES.get(scene, {"expected_risk": "safe", "expected_targets": ""})
    out_dir.mkdir(parents=True, exist_ok=True)
    cam = RealtimeCamera(
        width=640, height=480, jpeg_quality=90,
        warmup_sec=1.0, save_interval=0.5, preopen=True,
        out_dir=out_dir / "_camera",
    )
    rows = []
    t0 = time.time()
    try:
        cam.start()
        # 等首帧（最多 10s）
        deadline = time.time() + 10.0
        while time.time() < deadline:
            if cam.latest_jpeg():
                break
            time.sleep(0.1)
        else:
            raise RuntimeError("相机 10s 内未出帧（确认 launcher.service 已停、无其他进程占用相机）")
        for i in range(1, max(1, frames) + 1):
            target = t0 + 1.2 + (i - 1) * interval
            wait = target - time.time()
            if wait > 0:
                time.sleep(wait)
            path = out_dir / f"w2_{slug}_{i:02d}.jpg"
            cam.capture(path)
            ts = _now_iso()
            st = cam.status()
            row = {
                "file": path.name,
                "scene": scene,
                "expected_risk": meta["expected_risk"],
                "expected_targets": meta["expected_targets"],
                "note": note or f"{scene}；松果CAM固定机位 640×480 原图，连续{interval:g}s",
                "captured_at": ts,
                "seq": st.get("seq"),
                "device_ts": st.get("ts"),
            }
            rows.append(row)
            print(f"CAPTURE {i}/{frames} {path.name} seq={st.get('seq')} ts={ts}", flush=True)
            if interval <= 0:
                continue
        if not no_manifest:
            with (out_dir / "manifest_rows.jsonl").open("a", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
    finally:
        try:
            cam.stop()
        except Exception:
            pass
    res = {
        "ok": True, "scene": scene, "slug": slug, "frames": len(rows),
        "interval_sec": interval, "out_dir": str(out_dir),
        "first": rows[0]["captured_at"] if rows else None,
        "last": rows[-1]["captured_at"] if rows else None,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    print("CAPTURE_OK " + json.dumps(res, ensure_ascii=False), flush=True)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="灶灵 W2 板端原始帧采集（固定机位 640×480）")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--scene", default="空灶")
    ap.add_argument("--slug", default="")
    ap.add_argument("--frames", type=int, default=12)
    ap.add_argument("--interval", type=float, default=3.0)
    ap.add_argument("--no-manifest", action="store_true")
    ap.add_argument("--note", default="")
    ap.add_argument("--print-plan", action="store_true")
    args = ap.parse_args(argv)
    slug = args.slug or SCENES.get(args.scene, {}).get("slug", "frame")
    if args.print_plan:
        print(json.dumps({"scenes": SCENES, "out_dir": args.out_dir,
                          "frames": args.frames, "interval": args.interval},
                         ensure_ascii=False, indent=2))
        return 0
    out_d = Path(args.out_dir)
    try:
        capture(args.scene, slug, out_d, args.frames, args.interval,
                no_manifest=args.no_manifest, note=args.note)
        return 0
    except Exception as e:  # noqa: BLE001
        print("CAPTURE_FAIL", str(e), flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
