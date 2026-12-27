#!/usr/bin/env python3
"""Build a ~65s original-audio real-footage preview cut (DRAFT) from 2026-12-27 raw clips.

Why: the 170s animatic explains the whole product with synthetic narration; this
preview keeps the *real* board/phone voices from Desktop clips and pairs them with
real screenshots (console pool/recommend, board completion screen) so reviewers
can judge real material immediately. It is deliberately named *draft* so
`scripts/review_packet.py` still reports F5 (final real-shot film) as pending.

Inputs: raw Desktop videos + derived stills produced by
`scripts/ingest_desktop_media.py` (run that first).
Output: video/zaoling_real_footage_preview_draft_20261227.mp4

Run:
  /opt/homebrew/opt/python@3.12/bin/python3.12 scripts/build_real_footage_preview.py
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest_desktop_media as kit  # noqa: E402

try:
    from PIL import Image
except Exception as exc:  # pragma: no cover
    print("需要 Pillow：请用 /opt/homebrew/opt/python@3.12/bin/python3.12 运行", file=sys.stderr)
    raise SystemExit(2) from exc

ROOT = kit.ROOT
ASSETS = kit.ASSETS_DIR
OUT = ROOT / "video" / "zaoling_real_footage_preview_draft_20261227.mp4"
DEFAULT_SRC = kit.DEFAULT_SRC
AUDIO_AF = ("highpass=f=110,lowpass=f=7200,dynaudnorm=f=180:g=7:p=0.9,"
            "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo")


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def _audio_chain(label_in: str, label_out: str) -> str:
    return f"[{label_in}]{AUDIO_AF}[{label_out}]"


def _encode_title(bg_png: Path, dur: float, out_mp4: Path) -> None:
    _run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "24", "-i", str(bg_png),
        "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", f"{dur:.3f}", "-r", "24",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])


def _encode_video_beat(src: Path, v_start: float, a_start: float, dur: float,
                       bg_png: Path, boxes: dict, layout: str, out_mp4: Path) -> None:
    vx, vy, vw, vh = boxes["content"]
    fc = (
        f"[1:v]fps=24,scale={vw}:{vh}:force_original_aspect_ratio=decrease,"
        f"pad={vw}:{vh}:(ow-iw)/2:(oh-ih)/2:color=0x0a1416,setsar=1[fg];"
        f"[0:v][fg]overlay={vx}:{vy}:shortest=1,format=yuv420p[v];"
        + _audio_chain("2:a", "a")
    )
    _run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "24", "-i", str(bg_png),
        "-ss", f"{v_start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-ss", f"{a_start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
        "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])


def _encode_still_beat(frame_png: Path, a_src: Path, a_start: float, dur: float,
                       out_mp4: Path) -> None:
    fc = _audio_chain("1:a", "a")
    _run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "24", "-i", str(frame_png),
        "-ss", f"{a_start:.3f}", "-t", f"{dur:.3f}", "-i", str(a_src),
        "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-t", f"{dur:.3f}",
        "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])


def _bg(tmp: Path, name: str, ambient: Path, **kwargs) -> tuple[Path, dict]:
    p = tmp / f"{name}_bg.png"
    boxes = kit.render_bg(ambient, p, **kwargs)
    return p, boxes


def _beat_title(tmp: Path, name: str, *, ambient: Path, dur: float, pill: str, title: str,
                bullets: list[str], footer: str = "") -> Path:
    bg, _ = _bg(
        tmp, name, ambient, layout="title", pill=pill, title=title, bullets=bullets,
        footer=footer, subtitle=None, header_right="真实原声 · 听写字幕 · DRAFT",
    )
    out = tmp / f"{name}.mp4"
    _encode_title(bg, dur, out)
    return out


def build_preview(src_dir: Path, out: Path = OUT) -> Path:
    src_dir = Path(src_dir).expanduser().resolve()
    final_out = Path(out)
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            raise SystemExit(f"缺少 {exe}")
    needed = [
        src_dir / kit.RAW_VIDEOS["d7cb"],
        src_dir / kit.RAW_VIDEOS["weixin"],
        ASSETS / "console_pool_20261227.png",
        ASSETS / "console_recommend_20261227.png",
    ]
    missing = [str(p) for p in needed if not p.exists()]
    if missing:
        raise SystemExit("缺少输入（先运行 scripts/ingest_desktop_media.py）：" + "；".join(missing))
    d7 = src_dir / kit.RAW_VIDEOS["d7cb"]
    wx = src_dir / kit.RAW_VIDEOS["weixin"]
    pool = ASSETS / "console_pool_20261227.png"
    rec = ASSETS / "console_recommend_20261227.png"

    with tempfile.TemporaryDirectory(prefix="zaoling_preview_") as td:
        tmp = Path(td)
        amb_d7_kitchen = kit.ffmpeg_extract_frame(d7, 16.0, tmp / "amb_d7.jpg")
        amb_wx = kit.ffmpeg_extract_frame(wx, 2.0, tmp / "amb_wx.jpg")
        amb_d7_board = kit.ffmpeg_extract_frame(d7, 28.5, tmp / "amb_d7_board.jpg")
        amb_board_done = kit.ffmpeg_extract_frame(d7, 65.0, tmp / "amb_done.jpg")
        amb_wx_phone = kit.ffmpeg_extract_frame(wx, 14.0, tmp / "amb_phone.jpg")
        amb_wx_cook = kit.ffmpeg_extract_frame(wx, 244.0, tmp / "amb_cook.jpg")

        beats: list[Path] = []
        # 0 · opening title (2.6s)
        beats.append(_beat_title(
            tmp, "p00_intro", ambient=amb_d7_kitchen, dur=2.6,
            pill="DRAFT · 真实素材预剪",
            title="真实素材预剪",
            bullets=[
                "从原声到动作：一条真实做饭链路",
                "2026-12-27 真板实拍 + 管理台真实截图 + 手机真实页",
                "原声保留；字幕为助手听写整理，非逐字司法转写",
            ],
            footer="非投稿终稿 · 安全告警 / 设备旁确认 / 语音模式镜头仍待补",
        ))

        # 1 · home -> kitchen (6.0s): original audio 1.8-7.8, kitchen picture 13.8-19.8
        bg, boxes = _bg(
            tmp, "p01_home", amb_d7_kitchen, layout="portrait",
            pill="原声 · 回家", title="真实厨房开场",
            bullets=[
                "视频与音频都来自同一条 2026-12-27 真板原片",
                "画面取厨房全景；原声取「回家」一句，仅做剪辑",
                "不补拍、不造景、没有合成人声",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="每天疲惫地回到家里。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声：回家 | 画面：厨房全景（2026-12-27 实拍）",
        )
        out = tmp / "p01.mp4"
        _encode_video_beat(d7, 13.8, 1.8, 6.0, bg, boxes, "portrait", out)
        beats.append(out)

        # 2 · wake + ask (7.8s): original audio+video 24.0-31.8
        bg, boxes = _bg(
            tmp, "p02_wake", amb_d7_board, layout="portrait",
            pill="原声 · 唤醒与开问", title="开口，就能问",
            bullets=[
                "真板现场原声：小宁，你好，今天该吃什么呢？",
                "一句话进入烹饪对话，不靠手机 App 聊天流",
                "原声取同一原片 26.0–33.0s；未在剪辑中合成人声",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="小宁，你好，今天该吃什么呢？",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声 26.0–33.0s · 画面 31.5–38.5s（同一真板原片）",
        )
        out = tmp / "p02.mp4"
        _encode_video_beat(d7, 31.5, 26.0, 7.0, bg, boxes, "portrait", out)
        beats.append(out)

        # 3 · recipe done on real board (8.0s): original audio+video 63.2-71.2
        bg, boxes = _bg(
            tmp, "p03_done", amb_board_done, layout="portrait",
            pill="原声 · 真板完成态", title="做完最后一步",
            bullets=[
                "真板屏幕：琥珀核桃仁，做好了，趁热吃",
                "分步教学 + 完成态提示真实出现",
                "画面为真实板子，不是管理台模拟动画",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="继续做琥珀核桃仁。第五步——琥珀核桃仁做好了，趁热吃。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声 64.0–70.4s · 画面 62.4–68.8s（同一真板原片）",
        )
        out = tmp / "p03.mp4"
        _encode_video_beat(d7, 62.4, 64.0, 6.4, bg, boxes, "portrait", out)
        beats.append(out)

        # 4 · phone capture (9.0s): original audio+video 10.0-19.0
        bg, boxes = _bg(
            tmp, "p04_phone", amb_wx_phone, layout="portrait",
            pill="原声 · 手机补图", title="手机补一张，食材进本",
            bullets=[
                "手机 /capture 拍冰箱 / 橱柜，上传到食材本",
                "三源统一：相机 + 手机补图 + 口述",
                "手机只上传，不替板端做推荐决策",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="然后现在可以手机补图，选择一下之前拍过的照片。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声 + 画面：2026-12-27 手机补图录屏 10.0–19.0s",
        )
        out = tmp / "p04.mp4"
        _encode_video_beat(wx, 10.0, 10.0, 9.0, bg, boxes, "portrait", out)
        beats.append(out)

        # 5 · pool -> recommend stills (11.7s): original audio 204.8-216.5
        bg, boxes = _bg(
            tmp, "p05_pool_rec", rec, layout="two_still",
            pill="原声 · 核对与推荐", title="先核对，再推荐",
            bullets=[
                "核对页（21:44）：食材池 15 样，相机看到 3 样",
                "推荐页（21:59）：食材 16 样，玉米炒虾仁 3/4",
                "两张截图相隔 15 分钟：先盘点、后再推荐",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="食材池已经有 16 个食材了。我们确认看推荐：琥珀核桃仁、醋溜白菜、玉米炒虾仁。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="画面：2026-12-27 管理台真板镜像截图 · 原声 199.0–214.5s",
        )
        frame = tmp / "p05_frame.png"
        kit.compose_still_frame(bg, [pool, rec], "two_still", boxes, frame)
        out = tmp / "p05.mp4"
        _encode_still_beat(frame, wx, 199.0, 15.5, out)
        beats.append(out)

        # 6a · start teaching (10.7s): original audio+video 230.5-241.2
        bg, boxes = _bg(
            tmp, "p06a_start", amb_wx_cook, layout="portrait",
            pill="原声 · 开始教学", title="5 步，约 12 分钟",
            bullets=[
                "真板口播：醋溜白菜，5 步，约 12 分钟",
                "费用锚点：在家做这顿，预计比外卖省 15–25 元",
                "步骤来自本地 163 道菜谱库，不让模型自由编",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="开始教学：醋溜白菜，一共 5 步，约 12 分钟；在家做这顿，预计比点外卖省 15–25 元。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声 + 画面：2026-12-27 手机拍屏 230.5–241.2s",
        )
        out = tmp / "p06a.mp4"
        _encode_video_beat(wx, 230.5, 230.5, 10.7, bg, boxes, "portrait", out)
        beats.append(out)

        # 6b · first step + kitchen B-roll (6.3s): original audio+video 241.2-247.5
        bg, boxes = _bg(
            tmp, "p06b_step", amb_wx_cook, layout="portrait",
            pill="原声 · 分步步骤", title="第一步，已经开讲",
            bullets=[
                "原声步骤：白菜 400 克，斜刀片成薄片",
                "同一条原片里可见灶台、鸡肉、鸡蛋等真实食材",
                "本段只证明做饭链路；安全告警镜头不在这批素材",
            ],
            footer="真实素材预剪 · DRAFT",
            subtitle="白菜 400 克，斜刀片成薄片，帮叶分开。",
            header_right="真实原声 · 听写字幕 · DRAFT",
            source_note="原声 + 画面：2026-12-27 手机拍屏 241.2–247.5s",
        )
        out = tmp / "p06b.mp4"
        _encode_video_beat(wx, 241.2, 241.2, 6.3, bg, boxes, "portrait", out)
        beats.append(out)

        # 7 · closing title (2.6s)
        beats.append(_beat_title(
            tmp, "p07_outro", ambient=amb_wx, dur=2.6,
            pill="DRAFT · 仅真实素材预剪",
            title="灶灵 ZaoLing",
            bullets=[
                "github.com/JaceHo/ZaoLing",
                "安全 danger、设备旁确认、语音模式 / 打断镜头不在这批素材里",
                "完整 170s 投稿候选仍标 DRAFT，待补 P0 镜头",
            ],
            footer="真实素材预剪 · 非最终投稿片 · 2026-12-27",
        ))

        # concat video beats, then final audio loudness normalization
        raw_concat = tmp / "preview_raw.mp4"
        kit.concat_videos(beats, raw_concat)
        final_out.parent.mkdir(parents=True, exist_ok=True)
        _run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_concat),
            "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", str(final_out),
        ])

    _update_manifest(final_out)
    info = kit.ffprobe_info(final_out)
    print(f"[preview] done: {final_out.relative_to(ROOT)} {info['duration_s']}s {info['width']}x{info['height']} "
          f"{info['size_bytes']/1024:.0f}KB")
    return final_out


def _update_manifest(out: Path) -> None:
    if not kit.MANIFEST_PATH.exists():
        return
    try:
        manifest = json.loads(kit.MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception:
        return
    rel = str(out.relative_to(ROOT))
    entry = {
        "file": rel,
        "sha256": kit.sha256_file(out),
        "size_bytes": out.stat().st_size,
        **kit.ffprobe_info(out),
        "kind": "real_footage_preview_draft",
        "note": "60s 级原声真实素材预剪（DRAFT，非投稿终稿）；原声来自 d7cb/weixin，字幕为听写整理",
    }
    manifest["derived"] = [d for d in manifest.get("derived", []) if d.get("file") != rel] + [entry]
    kit.MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src-dir", default=str(DEFAULT_SRC))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args(argv)
    build_preview(Path(args.src_dir), Path(args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())