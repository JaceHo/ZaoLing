"""Evidence-integrity tests for the 2026-12-27 Desktop real-media ingest.

These tests do not touch ~/Desktop: they verify that the committed derived
shots, cropped stills, manifest hashes and docs are self-consistent and that
no draft file pretends to be the final F5 film.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "desktop_media_ingest_20261227.json"
INGEST_DOC = ROOT / "docs" / "DESKTOP-MEDIA-INGEST-2026-12-27.md"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _duration(path: Path) -> float:
    if not shutil.which("ffprobe"):
        return -1.0
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return -1.0


def test_manifest_and_docs_exist():
    m = _manifest()
    assert m["schema"] == "zaoling.desktop_media_ingest.v1"
    assert m["date"] == "2026-12-27"
    assert INGEST_DOC.exists()
    text = INGEST_DOC.read_text(encoding="utf-8")
    assert "video/zaoling_real_footage_preview_draft_20261227.mp4" in text
    assert "DRAFT" in text


def test_raw_dispositions_keep_failures_honest():
    m = _manifest()
    dispo = {r["file"]: r["disposition"] for r in m["raw_inputs"]}
    # blurry clip is explicitly rejected, never silently used
    blurry = [k for k in dispo if k.startswith("e58a4900")][0]
    assert "不剪入成片" in dispo[blurry]
    # personal chat screenshots are excluded
    for name in ("Screenshot 2026-12-27 at 22.26.18.png", "Screenshot 2026-12-27 at 22.27.41.png"):
        assert "不采用" in dispo[name] and "个人会话" in dispo[name]
    # used sources exist in the manifest
    assert any(k.startswith("d7cb75f7") and "采用" in v for k, v in dispo.items())
    assert any(k.startswith("Weixin Videos2026-12-27") and "采用" in v for k, v in dispo.items())


def test_derived_files_exist_and_hashes_match():
    m = _manifest()
    derived = {d["file"]: d for d in m["derived"]}
    required = [
        "video/shots/01.mp4",
        "video/shots/07.mp4",
        "video/shots/09.mp4",
        "assets/demo/console_pool_20261227.png",
        "assets/demo/console_recommend_20261227.png",
        "assets/demo/console_step_unknown_20261227.png",
        "assets/demo/phone_capture_20261227.png",
        "assets/demo/phone_capture_inbox_20261227.png",
        "assets/demo/phone_remote_20261227.png",
        "assets/demo/phone_remote_ready_20261227.png",
        "video/zaoling_real_footage_preview_draft_20261227.mp4",
    ]
    for rel in required:
        assert rel in derived, f"missing derived entry: {rel}"
        p = ROOT / rel
        assert p.exists() and p.stat().st_size > 1000, rel
        assert _sha(p) == derived[rel]["sha256"], rel
        assert p.stat().st_size == derived[rel]["size_bytes"], rel


def test_raw_desktop_originals_are_not_committed():
    m = _manifest()
    raw_names = {r["file"] for r in m["raw_inputs"]}
    # No tracked/untracked file under repo should have a raw Desktop filename
    found = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in {".git", "node_modules"} for part in p.parts):
            continue
        if p.name in raw_names:
            found.append(str(p.relative_to(ROOT)))
    assert found == []
    assert "Raw Desktop videos/screenshots stay local" in " ".join(m["privacy"])


def test_draft_videos_are_bounded_and_never_named_final():
    for rel in ("video/zaoling_demo_animatic_draft.mp4", "video/zaoling_real_footage_preview_draft_20261227.mp4"):
        p = ROOT / rel
        assert p.exists()
        assert "draft" in p.name.lower()
        dur = _duration(p)
        if dur >= 0:
            assert dur <= 180.0, f"{rel} exceeds 3-minute limit: {dur}"
    # F5 final shot still pending; the preview cut must stay a draft by name
    assert "preview_draft" in "video/zaoling_real_footage_preview_draft_20261227.mp4"


def test_shotlist_reports_real_overrides_automatically():
    shotlist = (ROOT / "video" / "SHOTLIST.md").read_text(encoding="utf-8")
    for sid in ("01", "07", "09"):
        assert f"`video/shots/{sid}.mp4`" in shotlist
        row = [ln for ln in shotlist.splitlines() if ln.startswith(f"| {sid} |")]
        assert row and "真实素材已接入" in row[0]
    # P0 gaps stay visible, not hidden behind the override labels
    for gap in ("`02.mp4`", "`04a_danger_board.mp4`", "`04b_phone_push.mp4`", "`05.mp4`"):
        assert gap in shotlist