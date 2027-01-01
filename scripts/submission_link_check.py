#!/usr/bin/env python3
"""Check local and (optionally) online links in current judge-facing submission docs.

Usage:
    python3 scripts/submission_link_check.py            # local links/images only
    python3 scripts/submission_link_check.py --online   # also HTTP(S) status checks
Exit code 0 only when every checked link is healthy.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

KEY_DOCS = [
    "README.md",
    "docs/JUDGE-QUICKSTART.md",
    "docs/SUBMISSION.md",
    "docs/SUBMISSION-CHEATSHEET.md",
    "docs/SUBMISSION-READINESS-2027-01-01.md",
    "docs/SUBMISSION-FORM-ANSWERS-20261231.md",
    "docs/HARDWARE-WIRING-AND-INTERACTIONS.md",
    "docs/EVAL.md",
    "docs/METRICS.md",
    "docs/PITCH.md",
    "docs/PROJECT.md",
    "docs/DEMO-SCRIPT.md",
    "docs/REVIEW-PACKET.md",
    "docs/MODEL-CONTRIBUTION.md",
    "docs/LOCAL-MODEL.md",
    "docs/SHOWCASE-VIDEO-2026-12-28.md",
    "docs/VXO-AUDIT-SHOWCASE-2026-12-28.md",
    "docs/README-IMAGE-AUDIT-2026-12-31.md",
    "video/SHOTLIST.md",
]

MD_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_LINK = re.compile(r"(?:href|src)=[\"']([^\"']+)[\"']")
AUTO_URL = re.compile(r"<(https?://[^>\s]+)>")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

SKIP_PREFIXES = ("#", "mailto:", "tel:", "javascript:", "data:")
SKIP_EXTERNAL_HOSTS = (
    # Image hosts that reject scripted HEAD/GET are still checked by browser; not our doc links.
)


def _extract(text: str) -> list[str]:
    raw = MD_LINK.findall(text) + HTML_LINK.findall(text) + AUTO_URL.findall(text)
    out: list[str] = []
    seen: set[str] = set()
    for link in raw:
        link = link.strip().strip("<>").strip()
        if not link or link in seen:
            continue
        if link.startswith(SKIP_PREFIXES):
            continue
        seen.add(link)
        out.append(link)
    return out


def local_path(doc: Path, link: str) -> Path | None:
    if SCHEME.match(link) or link.startswith("//"):
        return None
    p = urllib.parse.unquote(link.split("#", 1)[0].split("?", 1)[0])
    if not p:
        return None
    return (doc.parent / p).resolve()


def check_online(url: str, timeout: float = 20.0) -> tuple[bool, str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (zaoling-submission-link-check)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = getattr(resp, "status", None) or resp.getcode()
            ok = 200 <= int(code) < 400
            return ok, f"HTTP {code}"
    except urllib.error.HTTPError as e:
        # Some hosts reject HEAD; retry GET once for 403/405.
        if e.code in (403, 405, 429):
            try:
                req2 = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0 (zaoling-submission-link-check)"}
                )
                with urllib.request.urlopen(req2, timeout=timeout) as resp:
                    code = getattr(resp, "status", None) or resp.getcode()
                    return 200 <= int(code) < 400, f"HTTP {code} (GET retry)"
            except Exception as e2:  # noqa: BLE001
                return False, f"{type(e2).__name__}: {e2}"
        return False, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {e}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true", help="also check external HTTP(S) URLs")
    ap.add_argument("--timeout", type=float, default=20.0)
    args = ap.parse_args(argv)

    broken_local: list[tuple[str, str, str]] = []
    missing_docs: list[str] = []
    external: dict[str, list[str]] = {}
    local_n = 0
    total_links = 0

    for rel in KEY_DOCS:
        doc = ROOT / rel
        if not doc.exists():
            missing_docs.append(rel)
            continue
        text = doc.read_text(encoding="utf-8")
        for link in _extract(text):
            total_links += 1
            if SCHEME.match(link) or link.startswith("//"):
                if link.startswith("http"):
                    external.setdefault(link, []).append(rel)
                continue
            lp = local_path(doc, link)
            if lp is None:
                continue
            local_n += 1
            if not lp.exists():
                try:
                    shown = str(lp.relative_to(ROOT))
                except ValueError:
                    shown = str(lp)
                broken_local.append((rel, link, shown))

    print("== submission link check ==")
    print(f"docs checked: {len(KEY_DOCS) - len(missing_docs)}/{len(KEY_DOCS)}")
    print(f"local links checked: {local_n}; broken: {len(broken_local)}")
    for rel, link, shown in broken_local:
        print(f"  BROKEN LOCAL  {rel}: {link} -> {shown}")
    for rel in missing_docs:
        print(f"  MISSING DOC   {rel}")

    failed_online: list[tuple[str, str]] = []
    if args.online:
        print(f"external URLs checked: {len(external)}")
        for url in sorted(external):
            ok, detail = check_online(url, args.timeout)
            status = "ok" if ok else "FAIL"
            print(f"  {status:4}  {detail:20}  {url}  (in {', '.join(sorted(set(external[url]))[:3])})")
            if not ok:
                failed_online.append((url, detail))
        print(f"external broken: {len(failed_online)}")

    bad = bool(missing_docs or broken_local or failed_online)
    print("RESULT:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
