#!/usr/bin/env python3
"""W2 真实厨房 6 场景标签集入口校验/评测脚手架（不制造数据）。

规范见 docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md 与 docs/EVAL.md：
  - 6 场景：空灶 / 沸腾蒸汽 / 明火离人 / 人进出 / 弱光逆光 / 水槽线缆干扰
  - 每场景 ≥10 帧、合计 ≥60 帧、640×480 JPEG
  - manifest.csv 列：file,scene,expected_risk,expected_targets,note
  - 不制造无人看管明火；没有真实现场采帧时脚本只会返回 INCOMPLETE，不会伪造样本

用法：
  python3 scripts/w2_kitchen_eval.py --write-template data/w2_kitchen_manifest_template.csv
  python3 scripts/w2_kitchen_eval.py --manifest data/w2_kitchen_dataset_2026xxxx/manifest.csv \
      --photos-dir data/w2_kitchen_dataset_2026xxxx --out data/board_dynamic_eval_real_kitchen.json
  # 模型跑完后可加 --predictions predictions.jsonl（每行 file,predicted_risk,predicted_targets,unknown）
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import json
from pathlib import Path

REQUIRED_SCENES = ["空灶", "沸腾蒸汽", "明火离人", "人进出", "弱光逆光", "水槽线缆干扰"]
MANIFEST_FIELDS = ["file", "scene", "expected_risk", "expected_targets", "note"]
RISKS = {"safe", "warn", "danger", "unknown"}


def is_jpeg(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            return f.read(3) == b"\xff\xd8\xff"
    except OSError:
        return False


def image_size(path: Path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:  # noqa: BLE001
        return None


def evaluate(manifest: Path, photos_dir: Path, predictions: Path | None = None) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    rows: list[dict] = []
    per_scene: dict[str, int] = collections.Counter()
    referenced: set[str] = set()
    if not manifest.exists():
        errors.append(f"manifest 不存在：{manifest}")
    else:
        with manifest.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != MANIFEST_FIELDS:
                errors.append(f"manifest 列应为 {MANIFEST_FIELDS}，实际 {reader.fieldnames}")
            for i, row in enumerate(reader, start=2):
                row = {k: (row.get(k) or "").strip() for k in MANIFEST_FIELDS}
                if not any(row.values()):
                    continue
                rows.append(row)
                ref = row["file"]
                referenced.add(ref)
                if row["scene"] not in REQUIRED_SCENES:
                    errors.append(f"第 {i} 行场景非法：{row['scene']!r}")
                else:
                    per_scene[row["scene"]] += 1
                if row["expected_risk"] not in RISKS:
                    errors.append(f"第 {i} 行 expected_risk 非法：{row['expected_risk']!r}")
                if not row["expected_targets"]:
                    errors.append(f"第 {i} 行缺 expected_targets（至少填目标名或 unknown）")
                p = photos_dir / ref
                if not p.exists():
                    errors.append(f"第 {i} 行文件不存在：{ref}")
                    continue
                if not is_jpeg(p):
                    errors.append(f"第 {i} 行不是 JPEG：{ref}")
                    continue
                size = image_size(p)
                if size is not None and tuple(size) != (640, 480):
                    errors.append(f"第 {i} 行尺寸 {size} ≠ 640×480：{ref}")
                if row["scene"] == "明火离人" and row["expected_risk"] == "safe":
                    warnings.append(f"第 {i} 行「明火离人」标了 safe，请核对标签：{ref}")
    missing_scenes = [s for s in REQUIRED_SCENES if per_scene.get(s, 0) < 10]
    for s in missing_scenes:
        errors.append(f"场景「{s}」仅 {per_scene.get(s, 0)} 帧，要求 ≥10 帧")
    extra = []
    if photos_dir.exists():
        for p in sorted(photos_dir.glob("*.jpg")):
            if p.name not in referenced:
                extra.append(p.name)
    if extra:
        warnings.append(f"目录中有 {len(extra)} 张未入 manifest 的 JPG（未计入评测）")
    if len(rows) < 60:
        errors.append(f"合计仅 {len(rows)} 帧，要求 ≥60 帧")
    duplicates = len(rows) - len({(r['file'], r['scene']) for r in rows})
    if duplicates > 0:
        errors.append(f"manifest 存在 {duplicates} 条重复 file+scene 行")

    result = {
        "schema": "zaoling.w2_kitchen_dataset_audit.v1",
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "manifest": str(manifest),
        "photos_dir": str(photos_dir),
        "required_scenes": REQUIRED_SCENES,
        "min_per_scene": 10,
        "rows": len(rows),
        "per_scene": {s: per_scene.get(s, 0) for s in REQUIRED_SCENES},
        "missing_scenes": missing_scenes,
        "checks": {"ok": not errors, "errors": errors, "warnings": warnings},
        "status": "READY" if not errors else "INCOMPLETE",
        "note": "脚本只校验标签集与入口；没有真实厨房 6 场景×≥10 帧照片时 status=INCOMPLETE，不伪造数据。",
    }
    if predictions and predictions.exists():
        preds = {}
        for line in predictions.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    o = json.loads(line)
                    if isinstance(o, dict) and o.get("file"):
                        preds[o["file"]] = o
                except Exception:  # noqa: BLE001
                    continue
        known = [r for r in rows if r["file"] in preds]
        risk_ok = sum(1 for r in known if str(preds[r["file"]].get("predicted_risk")) == r["expected_risk"])
        unknown_n = sum(1 for r in known if str(preds[r["file"]].get("predicted_risk")) == "unknown"
                        or preds[r["file"]].get("unknown") is True)
        result["predictions"] = {
            "file": str(predictions), "matched": len(known), "total_rows": len(rows),
            "risk_accuracy": round(risk_ok / len(known), 4) if known else None,
            "unknown_rate": round(unknown_n / len(known), 4) if known else None,
            "note": "按 file 对齐；目标级 unknown 需 predictions.predicted_targets/unknown 字段",
        }
    else:
        result["predictions"] = {"status": "NOT_RUN", "note": "尚无预测文件；需在真板/模型跑完默认巡检解析后补"}
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest")
    ap.add_argument("--photos-dir")
    ap.add_argument("--predictions")
    ap.add_argument("--out", default="")
    ap.add_argument("--write-template", default="")
    args = ap.parse_args()
    if args.write_template:
        p = Path(args.write_template)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS)
            w.writeheader()
        print(f"template written: {p} (header only; 6 scenes ×≥10 frames needed)")
        return 0
    if not args.manifest or not args.photos_dir:
        ap.error("--manifest 与 --photos-dir 必填（或使用 --write-template）")
    res = evaluate(Path(args.manifest), Path(args.photos_dir),
                   Path(args.predictions) if args.predictions else None)
    text = json.dumps(res, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text)
    return 0 if res["status"] == "READY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
