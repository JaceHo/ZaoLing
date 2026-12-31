#!/usr/bin/env python3
"""W2 真实厨房 6 场景标签集：对 manifest 中每帧跑板端默认巡检视觉解析并落盘预测。

输出 JSONL（每行一条，供 `w2_kitchen_eval.py --predictions` 对齐）：
  {"file", "predicted_risk", "predicted_targets", "unknown", "raw": {...}}

风险映射口径（与 kitchen/patrol.py 的整轮风险口径一致）：
  - 判定失败/未知 -> unknown
  - normal=true 且无 hazards -> safe
  - hazards 含高置信强隐患（明火离人/明火外窜/起火/冒烟/泄漏/儿童/跌倒） -> danger
  - 其余有 hazards 或 normal=false -> warn
目标预测仅用于审计记录：包含「灶台」当 appliances/文本提到灶/炉；
「水槽」当文本提到水槽；「人在场」当 person_present=true。
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DANGER_WORDS = (
    "明火外窜", "火焰离人", "明火离人", "无人看管", "起火", "着火",
    "冒烟", "浓烟", "泄漏", "漏气", "儿童", "小孩", "跌倒",
)


def _is_rate_limit(raw: dict) -> bool:
    return "429" in str(raw.get("_error", ""))


def _analyze_with_backoff(vision, path: str, timeout: float, retries: int) -> dict:
    """对上游客服 429 做有界退避；429 是配额/限流而非模型判定。"""
    delay = 12.0
    raw = {}
    for i in range(retries + 1):
        raw = vision.analyze_image(path, timeout=timeout, retries=0)
        if not _is_rate_limit(raw):
            return raw
        if i < retries:
            print(f"  429 rate limited; sleep {delay:.0f}s then retry", flush=True)
            time.sleep(delay)
            delay = min(delay * 1.6, 40.0)
    return raw


def _texts(r: dict) -> str:
    parts = [str(r.get("scene", "")), str(r.get("summary", ""))]
    for a in r.get("appliances") or []:
        if isinstance(a, dict):
            parts.extend(str(a.get(k, "")) for k in ("name", "state", "evidence"))
    for h in r.get("hazards") or []:
        if isinstance(h, dict):
            parts.extend(str(h.get(k, "")) for k in ("item", "evidence"))
        else:
            parts.append(str(h))
    return " ".join(parts)


def map_prediction(r: dict) -> dict:
    text = _texts(r)
    sm = str(r.get("summary", "") or "")
    unknown = (r.get("confidence") == "未知" or bool(r.get("_error"))
               or sm.startswith(("判定失败", "解析失败", "JSON 损坏", "采集/判定失败")))
    hazards = [h for h in (r.get("hazards") or [])]
    if unknown:
        risk = "unknown"
    elif r.get("normal") is True and not hazards:
        risk = "safe"
    elif hazards:
        severe = any(
            any(w in (str(h.get("item", "")) if isinstance(h, dict) else str(h)) for w in DANGER_WORDS)
            and (not isinstance(h, dict)
                 or float(h.get("score") or 0) >= 0.8
                 or str(h.get("confidence") or "") == "高")
            for h in hazards
        )
        risk = "danger" if severe else "warn"
    else:
        risk = "warn"
    targets = []
    if any(w in text for w in ("灶", "燃气灶", "煤气灶", "炉")):
        targets.append("灶台")
    if "水槽" in text:
        targets.append("水槽")
    if r.get("person_present") is True:
        targets.append("人在场")
    return {"predicted_risk": risk,
            "predicted_targets": ",".join(targets) if targets else "unknown",
            "unknown": risk == "unknown"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--photos-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true",
                    help="复用已有输出中非限流结果，仅重跑缺失/429 行")
    ap.add_argument("--delay", type=float, default=0.0,
                    help="每次成功调用后的间隔秒数（降低 429 概率）")
    ap.add_argument("--retries-429", type=int, default=3)
    args = ap.parse_args()
    from kitchen import vision  # noqa: PLC0415

    rows = list(csv.DictReader(Path(args.manifest).open(encoding="utf-8-sig", newline="")))
    if args.limit:
        rows = rows[:args.limit]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict] = {}
    if args.resume and out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    rec = json.loads(line)
                    if rec.get("file"):
                        existing[rec["file"]] = rec
                except Exception:  # noqa: BLE001
                    pass
    results: dict[str, dict] = {}
    t0 = time.time()
    for i, row in enumerate(rows, 1):
        fn = row["file"]
        old = existing.get(fn)
        if old is not None:
            old_err = str((old.get("raw") or {}).get("_error", ""))
            if not ("429" in old_err and old.get("predicted_risk") == "unknown"):
                results[fn] = old
                print(f"[{i}/{len(rows)}] {fn} reuse {old['predicted_risk']}", flush=True)
                continue
        p = Path(args.photos_dir) / fn
        t = time.time()
        try:
            raw = _analyze_with_backoff(vision, str(p), args.timeout, args.retries_429)
        except Exception as e:  # noqa: BLE001
            raw = {"scene": "", "hazards": [], "normal": False,
                   "summary": f"判定失败（{type(e).__name__}）", "confidence": "未知",
                   "_error": str(e)[:200]}
        pred = map_prediction(raw)
        rec = {"file": fn, **pred,
               "elapsed_s": round(time.time() - t, 2),
               "raw": {k: raw.get(k) for k in ("scene", "person_present", "normal",
                                                "summary", "confidence", "_error")
                       if k in raw},
               "raw_hazards": raw.get("hazards") or [],
               "raw_appliances": raw.get("appliances") or []}
        results[fn] = rec
        # 每完成一帧就整体重写（按 manifest 顺序），崩溃后可续跑
        with out.open("w", encoding="utf-8") as f:
            for r in rows:
                if r["file"] in results:
                    f.write(json.dumps(results[r["file"]], ensure_ascii=False) + "\n")
        print(f"[{i}/{len(rows)}] {fn} -> {pred['predicted_risk']} "
              f"({rec['elapsed_s']}s)", flush=True)
        if args.delay > 0:
            time.sleep(args.delay)
    print(f"DONE {len(results)}/{len(rows)} rows in {round(time.time() - t0, 1)}s -> {out}",
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
