#!/usr/bin/env python3
"""灶灵 W2 严格标签集采集会话（Mac 端一键引导，板端 640×480 原图）。

做的事：
1. 停板端 launcher.service（释放相机；灶灵 App 会短暂停止）
2. 拍 1 张构图预览：必须同时看到灶台和水槽，确认后开始
3. 依次引导 6 个场景；每个场景由板端连续 3s 拍 12 张 640×480 JPEG 原图
4. 自动拉回本地 video/w2_frames/strict_YYYYMMDD/，生成 manifest.csv 并校验
5. 无论成功/中断，finally 恢复 launcher.service

用法：
    python3 scripts/w2_capture_session.py              # 交互采集 6 场景
    python3 scripts/w2_capture_session.py --dry-run    # 只看计划，不动板子
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from board_w2_capture import SCENES  # noqa: E402

DEFAULT_HOST = "root@192.168.31.186"
REMOTE_ROOT = "/maixapp/zaoling"
REMOTE_SCRIPT = f"{REMOTE_ROOT}/scripts/board_w2_capture.py"

# 夜间也能按顺序拍：正常灯光 3 组 → 沸腾/明火 → 最后弱光逆光
ORDER = ["空灶", "水槽线缆干扰", "人进出", "沸腾蒸汽", "明火离人", "弱光逆光"]
GUIDE = {
    "空灶": "灶上无锅、无火；厨房主灯开；人不要入镜。",
    "水槽线缆干扰": "插排/电线放在水槽边可见处（不要真的通电进水；保持干燥）；人离开画面。",
    "人进出": "1 人从画面侧/后方走入再离开，不露正脸；12 帧里要有『有人』到『离开』。",
    "沸腾蒸汽": "宽口锅烧水到明显沸腾、白色蒸汽入镜；人站画面外一步内看守，拍完关火。",
    "明火离人": "燃气灶开火、有锅，画面里无人；成人站画面外一步内盯守；36s 内拍完立刻关火。",
    "弱光逆光": "关厨房主灯/拉帘，用窗外或手机背光做逆光；灶台/锅具仍可辨；人不要入镜。",
}


def ssh(host: str, cmd: str, timeout: float = 30.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["ssh", "-o", "ConnectTimeout=6", "-o", "BatchMode=yes", host, cmd],
        text=True, capture_output=True, timeout=timeout,
    )


def scp(host: str, remote: str, local: Path) -> subprocess.CompletedProcess:
    local.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(
        ["scp", "-q", "-o", "ConnectTimeout=6", host + ":" + remote, str(local)],
        text=True, capture_output=True, timeout=120,
    )


def check(proc: subprocess.CompletedProcess, what: str) -> None:
    if proc.returncode != 0:
        raise RuntimeError(f"{what} 失败 (rc={proc.returncode}): {(proc.stderr or proc.stdout).strip()[:500]}")


def preview(host: str, remote_dir: str, local_dir: Path) -> bool:
    local_dir.mkdir(parents=True, exist_ok=True)
    while True:
        cmd = (f"cd {shlex.quote(REMOTE_ROOT)} && /usr/bin/python3 -u scripts/board_w2_capture.py "
               f"--out-dir {shlex.quote(remote_dir)} --scene 构图预览 --slug framing_preview "
               f"--frames 1 --interval 0 --no-manifest")
        p = ssh(host, cmd, timeout=30)
        check(p, "构图预览")
        out = local_dir / "framing_preview.jpg"
        q = scp(host, f"{remote_dir}/w2_framing_preview_01.jpg", out)
        check(q, "下载预览")
        print(f"\n构图预览已保存: {out}")
        if sys.platform == "darwin":
            subprocess.run(["open", str(out)], check=False)
        while True:
            ans = input("确认这张图同时看得到【灶台】和【水槽】吗？回车=确认，r=重拍，q=退出: ").strip().lower()
            if ans == "r":
                break
            if ans == "q":
                return False
            if ans in ("", "y", "yes"):
                return True


def capture_scene(host: str, remote_dir: str, local_dir: Path, scene: str) -> dict:
    meta = SCENES[scene]
    print("\n" + "=" * 60)
    print(f"场景：{scene}  ({meta['expected_targets']} / {meta['expected_risk']})")
    print("准备：" + GUIDE[scene])
    while True:
        ans = input("摆好后按回车开始拍 12 帧（约 36s）；s=跳过，q=退出: ").strip().lower()
        if ans == "s":
            return {"scene": scene, "skipped": True}
        if ans == "q":
            raise KeyboardInterrupt
        if ans in ("", "y", "yes"):
            break
    cmd = (f"cd {shlex.quote(REMOTE_ROOT)} && /usr/bin/python3 -u scripts/board_w2_capture.py "
           f"--out-dir {shlex.quote(remote_dir)} --scene {shlex.quote(scene)} "
           f"--slug {meta['slug']} --frames 12 --interval 3.0")
    p = ssh(host, cmd, timeout=90)
    if p.returncode != 0:
        print((p.stdout or "")[-1500:])
        raise RuntimeError(f"板端采集失败: {(p.stderr or '').strip()[:400]}")
    for i in range(1, 13):
        name = f"w2_{meta['slug']}_{i:02d}.jpg"
        q = scp(host, f"{remote_dir}/{name}", local_dir / name)
        check(q, f"下载 {name}")
    print(f"已下载 {scene}: 12 张")
    return {"scene": scene, "skipped": False, "slug": meta["slug"]}


def build_manifest(local_dir: Path, remote_dir: str, host: str) -> dict:
    rows_path = local_dir / "manifest_rows.jsonl"
    q = scp(host, f"{remote_dir}/manifest_rows.jsonl", rows_path)
    check(q, "下载 manifest_rows")
    rows = [json.loads(x) for x in rows_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    keep = ["file", "scene", "expected_risk", "expected_targets", "note"]
    with (local_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keep)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in keep})
    from PIL import Image
    counts, bad = {}, []
    for r in rows:
        p = local_dir / r["file"]
        if not p.exists():
            bad.append(f"missing:{r['file']}")
            continue
        with Image.open(p) as im:
            if im.size != (640, 480) or im.format != "JPEG":
                bad.append(f"{r['file']}:{im.size}/{im.format}")
        counts[r["scene"]] = counts.get(r["scene"], 0) + 1
    meta = {
        "schema": "zaoling.w2_strict_capture.v1",
        "captured_at": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "host": host,
        "device": "松果 CAM 640×480 原始 JPEG（不裁切）",
        "fixed_camera": True,
        "interval_sec": 3.0,
        "photos_dir": str(local_dir.relative_to(ROOT) if local_dir.is_relative_to(ROOT) else local_dir),
        "counts": counts,
        "rows": len(rows),
        "bad": bad,
        "manifest": "manifest.csv",
        "note": "同一固定机位；每场景 12 帧连续 3s；预测需后续用默认 qa 管线补跑",
    }
    (local_dir / "capture_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="灶灵 W2 严格标签集采集会话")
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--remote-dir", default="/maixapp/zaoling/data/w2_capture_20261230")
    ap.add_argument("--local-dir", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    stamp = _dt.datetime.now().strftime("%Y%m%d")
    local_dir = Path(args.local_dir) if args.local_dir else ROOT / "video" / "w2_frames" / f"strict_{stamp}"
    if not local_dir.is_absolute():
        local_dir = ROOT / local_dir

    print("W2 严格采集计划（6 场景 × 12 帧 / 连续 3s / 640×480 原图）")
    print(f"板端: {args.host}  临时目录: {args.remote_dir}")
    print(f"本地: {local_dir}")
    for i, scene in enumerate(ORDER, 1):
        print(f"  {i}. {scene}: {GUIDE[scene]}")
    print("⚠ 采集期间 launcher/灶灵 App 会停止；结束后自动恢复。固定机位不要再移动。")
    print("⚠ 明火/沸腾场景必须成人现场看守；安全第一，拍完立刻关火。")
    if args.dry_run:
        return 0
    try:
        ans = input("\n开始前确认：相机已固定、能同时看到灶台和水槽？回车继续，q 退出: ").strip().lower()
    except EOFError:
        return 1
    if ans == "q":
        return 1
    was_active = False
    try:
        st = ssh(args.host, "systemctl is-active launcher.service || true")
        was_active = "active" in (st.stdout or "")
        if not was_active:
            raise RuntimeError("板端 launcher.service 不是 active，先确认板子在线/相机可用")
        check(ssh(args.host, "systemctl stop launcher.service"), "停止 launcher")
        time.sleep(2)
        if not preview(args.host, args.remote_dir, local_dir):
            print("已退出（未采集）")
            return 1
        done = []
        for scene in ORDER:
            try:
                r = capture_scene(args.host, args.remote_dir, local_dir, scene)
                done.append(r)
            except KeyboardInterrupt:
                print("\n用户中断采集")
                break
        meta = build_manifest(local_dir, args.remote_dir, args.host)
        print("\n采集汇总:", json.dumps(meta["counts"], ensure_ascii=False),
              "rows=", meta["rows"], "bad=", meta["bad"][:3])
        if meta["bad"]:
            print("⚠ 有问题帧，见 capture_meta.json")
        else:
            print(f"✅ manifest: {local_dir / 'manifest.csv'}")
            print("下一步（本地）：")
            print(f"  python3 scripts/w2_kitchen_eval.py --manifest {local_dir}/manifest.csv "
                  f"--photos-dir {local_dir} --out data/board_dynamic_eval_real_kitchen.json")
        return 0 if not meta["bad"] else 2
    except Exception as e:  # noqa: BLE001
        print("CAPTURE_SESSION_FAIL:", e)
        return 2
    finally:
        # 一定恢复桌面 launcher（相机释放后）
        r = ssh(args.host, "systemctl start launcher.service", timeout=20)
        if r.returncode != 0:
            print("⚠ 恢复 launcher.service 失败，请手动: systemctl start launcher.service", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
