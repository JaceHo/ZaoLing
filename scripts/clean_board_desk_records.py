#!/usr/bin/env python3
"""清理 camai 板端「办公桌/非厨房」巡检记录（audit + events + 孤立照片）。

规则（只删有照片的巡检记录，不碰烹饪/饮食/选菜/远程控制记录）：
1. 附近 ±4s 的事件 scene/verdict 明确是办公桌/非厨房/桌面杂物 -> 删除；
2. 附近事件明确是厨房（厨房/灶台/水槽/食材/烹饪） -> 保留；
3. 事件为空/模糊时，按人工目视核对过的办公桌时段（Asia/Shanghai，2026-12-27
   与 2026-12-29 分段；12-22~12-26 整日为办公桌）兜底判定；
4. events.jsonl 删除所有判为办公桌的事件，以及删除审计记录附近 ±5s 内的非厨房事件；
5. 保留记录重算 audit/events 哈希链；audit_photos/ 中不再被保留记录引用的照片删除；
6. 板端先备份 audit/events 为 *.desk-clean-<ts>.bak，原子替换，恢复 App 与管理台。

默认 dry-run（只拉日志+报告，不写板端）；--apply 才写板端。
"""
from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kitchen import audit_log, events as events_mod, log_health  # noqa: E402

TZ = ZoneInfo("Asia/Shanghai")
DATA_REMOTE = "/maixapp/zaoling/data"
PHOTO_SUBDIR = "audit_photos"

# 明确指向办公桌/非厨房（优先于厨房词，避免「非厨房」被「厨房」误保留）
DESK_EXPLICIT = re.compile(
    r"非厨房|办公桌|书桌|电脑桌|工作台|电脑桌面|桌面杂物|室内桌面|"
    r"键盘|鼠标|显示器|打印机|笔记本|塑料袋|电子设备|"
    r"desk|workstation|monitor", re.I)
DESK_GENERIC = re.compile(r"桌面|工作区|线缆|电线", re.I)
KITCHEN = re.compile(
    r"厨房|灶台|灶|锅|水槽|食材|蔬菜|番茄|西红柿|鸡蛋|烹饪|台面|操作台|置物台", re.I)

# 人工看板目视核对的办公桌时段兜底（仅用于事件为空/模糊的照片记录）
ALL_DAY_DESK_DAYS = {"2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25", "2026-12-26"}
DESK_WINDOWS_BY_DAY = {
    "2026-12-27": [
        ("09:54:00", "13:40:00"),
        ("14:01:00", "16:00:00"),
        ("16:53:00", "17:01:00"),
        ("17:14:00", "17:25:00"),
        ("19:02:00", "19:03:00"),
    ],
    "2026-12-29": [
        ("20:49:30", "20:51:00"),
        ("21:15:00", "23:03:00"),
        ("23:17:00", "23:59:59"),
    ],
}


def classify_event(ev: dict) -> str:
    """返回 desk / kitchen / ambiguous。"""
    scene = str(ev.get("scene") or "")
    verdict = ev.get("verdict") if isinstance(ev.get("verdict"), dict) else {}
    text = " ".join(str(x or "") for x in (
        scene, ev.get("hazard"), ev.get("note"), verdict.get("summary"), verdict.get("scene")))
    if not text.strip():
        return "ambiguous"
    if DESK_EXPLICIT.search(text):
        return "desk"
    if KITCHEN.search(scene):
        return "kitchen"
    if DESK_GENERIC.search(text):
        return "desk"
    return "ambiguous"


def in_desk_fallback_window(ts: float) -> bool:
    dt = datetime.fromtimestamp(float(ts), TZ)
    day = dt.strftime("%Y-%m-%d")
    if day in ALL_DAY_DESK_DAYS:
        return True
    hms = dt.strftime("%H:%M:%S")
    return any(a <= hms <= b for a, b in DESK_WINDOWS_BY_DAY.get(day, ()))


def is_patrol_photo_record(rec: dict) -> bool:
    return (rec.get("kind") == "patrol"
            and rec.get("action") in ("round", "verify", "ack")
            and bool(str(rec.get("photo") or "").strip()))


def plan_cleanup(audit: list[dict], events: list[dict], *, near_sec: float = 4.0) -> dict:
    """返回 {audit_keep, events_keep, drop_photos, stats}；不修改入参。"""
    ev_sorted = sorted(events, key=lambda r: float(r.get("ts") or 0.0))
    ev_ts = [float(r.get("ts") or 0.0) for r in ev_sorted]

    def nearby(ts: float, sec: float) -> list[dict]:
        lo = bisect.bisect_left(ev_ts, ts - sec)
        hi = bisect.bisect_right(ev_ts, ts + sec)
        return [ev_sorted[i] for i in range(lo, hi)]

    audit_keep: list[dict] = []
    events_keep: list[dict] = []
    drop_audit = 0
    dropped_ts: list[float] = []
    dropped_actions: dict[str, int] = {}
    for rec in audit:
        drop = False
        if is_patrol_photo_record(rec):
            ts = float(rec.get("ts") or 0.0)
            classes = [classify_event(e) for e in nearby(ts, near_sec)]
            if "desk" in classes:
                drop = True
            elif "kitchen" in classes:
                drop = False
            else:
                drop = in_desk_fallback_window(ts)
            if drop:
                dropped_ts.append(ts)
                act = str(rec.get("action") or "")
                dropped_actions[act] = dropped_actions.get(act, 0) + 1
        if drop:
            drop_audit += 1
        else:
            audit_keep.append(rec)

    dropped_events = 0
    dropped_ts_sorted = sorted(dropped_ts)
    for ev in events:
        cls = classify_event(ev)
        ts = float(ev.get("ts") or 0.0)
        drop = False
        if cls == "desk":
            drop = True
        elif cls != "kitchen" and dropped_ts_sorted:
            i = bisect.bisect_left(dropped_ts_sorted, ts - 5.0)
            if i < len(dropped_ts_sorted) and abs(dropped_ts_sorted[i] - ts) <= 5.0:
                drop = True
        if drop:
            dropped_events += 1
        else:
            events_keep.append(ev)

    # 只保留被保留审计记录引用的照片；其余（含办公桌照片与历史孤立照片）清理
    keep_photos = {
        Path(str(r.get("photo") or "")).name
        for r in audit_keep if str(r.get("photo") or "").strip()
    }
    drop_photos = {
        Path(str(r.get("photo") or "")).name
        for r in audit if str(r.get("photo") or "").strip()
    } - keep_photos
    stats = {
        "audit_before": len(audit), "audit_after": len(audit_keep),
        "audit_dropped": drop_audit,
        "audit_dropped_by_action": dropped_actions,
        "events_before": len(events), "events_after": len(events_keep),
        "events_dropped": dropped_events,
        "audit_photos_referenced": len(keep_photos),
        "audit_photos_referenced_dropped": len(drop_photos),
    }
    return {"audit_keep": audit_keep, "events_keep": events_keep,
            "drop_photos": drop_photos, "keep_photos": keep_photos, "stats": stats}


def rechain(rows: list[dict]) -> list[dict]:
    """按 log_health.chain_hash 重算 prev_hash/hash，保持原顺序。"""
    prev = ""
    out = []
    for row in rows:
        rec = dict(row)
        body = {k: v for k, v in rec.items() if k not in ("prev_hash", "hash")}
        rec["prev_hash"] = prev
        rec["hash"] = log_health.chain_hash(prev, body)
        out.append(rec)
        prev = rec["hash"]
    return out


def write_cleaned_copy(data_dir: Path, plan: dict) -> dict:
    """在本地临时目录写出重链后的 audit/events，并复核链。"""
    audit_new = rechain(plan["audit_keep"])
    events_new = rechain(plan["events_keep"])
    ap = data_dir / "audit.jsonl"
    ep = data_dir / "events.jsonl"
    ap.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in audit_new),
                  encoding="utf-8")
    ep.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in events_new),
                  encoding="utf-8")
    achk = audit_log.verify_audit_chain(ap)
    echk = events_mod.verify_chain(ep)
    return {"audit_chain": achk, "events_chain": echk, "audit_new": audit_new, "events_new": events_new}


# ---------------- 板端 SSH/SCP ----------------
def ssh_opts(key: str, timeout: int = 4) -> list[str]:
    return ["-o", "ProxyCommand=none", "-o", f"ConnectTimeout={timeout}",
            "-o", "StrictHostKeyChecking=accept-new", "-o", "HostKeyAlias=camai",
            "-i", os.path.expanduser(key)]


def find_host(args) -> str | None:
    hosts = [args.host] if args.host else ["10.8.161.1", "maixcam2-943c.local", "192.168.31.186"]
    for host in hosts:
        for user in (args.user,):
            r = subprocess.run(["ssh", *ssh_opts(args.key), f"{user}@{host}",
                                "test -d /maixapp/zaoling/data && echo ok"],
                               capture_output=True, text=True, timeout=12)
            if r.returncode == 0 and "ok" in r.stdout:
                return host
    return None


def ssh(args, host: str, cmd: str, *, check: bool = True, timeout: int = 30):
    return subprocess.run(["ssh", *ssh_opts(args.key), f"{args.user}@{host}", cmd],
                          check=check, capture_output=True, text=True, timeout=timeout)


def scp(args, host: str, src: str, dst: str, *, timeout: int = 120):
    return subprocess.run(["scp", "-q", *ssh_opts(args.key), src, dst],
                          check=True, capture_output=True, text=True, timeout=timeout)


def main() -> int:
    ap = argparse.ArgumentParser(description="清理 camai 板端办公桌巡检记录")
    ap.add_argument("--host", default="", help="板端 host；默认自动探测 USB/mDNS/WiFi")
    ap.add_argument("--user", default="root")
    ap.add_argument("--key", default="~/.ssh/id_ed25519")
    ap.add_argument("--apply", action="store_true", help="写回板端（默认 dry-run）")
    args = ap.parse_args()
    host = find_host(args)
    if not host:
        print("[error] camai 不可达（USB/mDNS/WiFi 均失败）")
        return 2
    print(f"[board] host={host}", flush=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tmp = Path(tempfile.mkdtemp(prefix="zaoling_desk_clean_"))
    print(f"[local] temp={tmp}", flush=True)

    paused_pid = ""
    watchdog_stopped = False
    try:
        if args.apply:
            ssh(args, host, "systemctl stop zaoling-watchdog.service 2>/dev/null || true", check=False)
            watchdog_stopped = True
            r = ssh(args, host, "pgrep -f '^python3 /maixapp/apps/zaoling/main.py' | head -1 || true", check=False)
            paused_pid = r.stdout.strip()
            if paused_pid:
                ssh(args, host,
                    f"(sleep 180; kill -CONT {paused_pid}; systemctl start zaoling-watchdog.service) "
                    ">/dev/null 2>&1 &", check=False)
                ssh(args, host, f"kill -STOP {paused_pid}", check=False)
                print(f"[board] paused app pid={paused_pid} (auto-resume 180s)", flush=True)

        for name in ("audit.jsonl", "events.jsonl"):
            scp(args, host, f"{args.user}@{host}:{DATA_REMOTE}/{name}", str(tmp / name))
        audit = audit_log.read_audit(tmp / "audit.jsonl")
        evs = events_mod.read_events(tmp / "events.jsonl")
        plan = plan_cleanup(audit, evs)
        print(f"[plan] {json.dumps(plan['stats'], ensure_ascii=False)}", flush=True)
        res = write_cleaned_copy(tmp, plan)
        if not res["audit_chain"].get("ok") or not res["events_chain"].get("ok"):
            print("[error] chain verify failed:", res["audit_chain"], res["events_chain"])
            return 1
        print(f"[local] verify audit={res['audit_chain']} events={res['events_chain']}", flush=True)

        if not args.apply:
            print("[done] dry-run only; board untouched", flush=True)
            return 0
        if plan["stats"]["audit_dropped"] == 0 and plan["stats"]["events_dropped"] == 0:
            print("[done] nothing to clean", flush=True)
            return 0

        # 板端备份 + 替换日志
        for name in ("audit.jsonl", "events.jsonl"):
            ssh(args, host, f"cd {DATA_REMOTE} && cp -f {name} {name}.desk-clean-{stamp}.bak")
            scp(args, host, str(tmp / name), f"{args.user}@{host}:{DATA_REMOTE}/.{name}.desk-clean-{stamp}.tmp")
            ssh(args, host, f"cd {DATA_REMOTE} && mv -f .{name}.desk-clean-{stamp}.tmp {name}")
        print("[board] replaced audit.jsonl/events.jsonl (backups *.desk-clean-*.bak)", flush=True)

        # 清理 audit_photos 中未被保留审计记录引用的照片
        keep = sorted(plan["keep_photos"])
        list_local = tmp / "keep_photos.txt"
        list_local.write_text("\n".join(keep) + "\n", encoding="utf-8")
        remote_keep = f"/tmp/zaoling_keep_photos_{stamp}.txt"
        scp(args, host, str(list_local), f"{args.user}@{host}:{remote_keep}")
        # 用板端 python 枚举目录（避免 shell for 太慢/参数过长）
        cmd = (
            "python3 - <<'EOF'\n"
            f"from pathlib import Path\n"
            f"keep=set(Path('{remote_keep}').read_text().splitlines())\n"
            f"d=Path('{DATA_REMOTE}/{PHOTO_SUBDIR}')\n"
            "removed=0\n"
            "for p in d.iterdir():\n"
            "    if p.is_file() and p.name not in keep:\n"
            "        p.unlink(); removed+=1\n"
            "print('photos_removed', removed)\n"
            "EOF"
        )
        r = ssh(args, host, cmd, timeout=120)
        print(f"[board] {r.stdout.strip()}", flush=True)

        report = dict(plan["stats"])
        report.update({"host": host, "stamp": stamp, "data_dir": DATA_REMOTE,
                       "backup_audit": f"audit.jsonl.desk-clean-{stamp}.bak",
                       "backup_events": f"events.jsonl.desk-clean-{stamp}.bak",
                       "audit_chain": res["audit_chain"], "events_chain": res["events_chain"]})
        rp = tmp / "desk_cleanup_report.json"
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        scp(args, host, str(rp), f"{args.user}@{host}:{DATA_REMOTE}/desk_cleanup_report.json")
        print(f"[report] {json.dumps(report, ensure_ascii=False)}", flush=True)
        return 0
    finally:
        if args.apply:
            try:
                if paused_pid:
                    ssh(args, host, f"kill -CONT {paused_pid}", check=False)
                    print(f"[board] resumed app pid={paused_pid}", flush=True)
                if watchdog_stopped:
                    ssh(args, host, "systemctl start zaoling-watchdog.service 2>/dev/null || true", check=False)
                ssh(args, host, "systemctl restart zaoling-console.service 2>/dev/null || true", check=False)
                time.sleep(2)
                v = ssh(args, host, "curl -sS -m 10 'http://127.0.0.1:8770/api/audit?limit=1' || true", check=False)
                try:
                    d = json.loads(v.stdout)
                    print(f"[verify] api total={d.get('total')} counts={d.get('counts')} "
                          f"chain={d.get('chain')}", flush=True)
                except Exception:  # noqa: BLE001
                    print(f"[warn] api verify parse failed: {v.stdout[:120]}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"[warn] resume step failed: {e}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
