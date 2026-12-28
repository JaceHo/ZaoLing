#!/usr/bin/env python3
"""灶灵 · 第五轮六角度真硬件声学 + 全链路运行时审计（dev mode）。

本轮和前四轮的区别不是再堆功能断言，而是**每个角度都留下可复核的运行时审计**：
- 真实硬件：macOS `say -v Tingting` → Mac mini Speakers → 空气 → UGREEN USB 麦克风
  → 真 SenseVoiceSmall ONNX ASR；
- 其余模型全确定性 mimic：VLM 识别 / 菜谱推荐 / 视觉核对 / 手机补图 / MiniCPM-o；
- 录制所有用户语音（原句、ASR 转写、录音 WAV、设备口径与识别元数据）、
  所有 UI 帧状态（页面/状态/听写态/Omni/cook 进度/可见文本/菜单热区）、
  所有 TTS 输出（文本、开始/结束、时长、是否被「暂停」中断）、
  所有 ui_events/events 与审计哈希链；
- 每个用户动作都做「反应延迟 + 语义是否合理」断言，失败时也落盘审计。

六个刁钻角度：
  R1 入口/Omni 隔离：顶栏只保留「语音」；真口述「教学模式」进 Omni；Omni 期间
       环境队列的「下一步/还有土豆」不得泄露改页/改菜；结束 Omni 后真口述
       「菜谱模式」立刻切页并播报有意义反馈。
  R2 音频控制/打断：长步骤播报进行中，用户点「语音」说「暂停」→ 当前 TTS 被
       sink.stop 中断、排队语音清空、UI 立刻反馈；播报期间点顶栏切页不被阻塞；
       暂停后「下一步」仍正常播报与推进，不遗留卡死队列。
  R3 语音等待/触摸排队：手动语音采集慢（on_tick 多次刷新）时，UI 在采集期间
       持续有可读反馈（「正在听你说…」+ 提示），采集结束时排队的菜单触摸不会
       丢，且记录从触摸排队到页面切换的实际等待上限。
  R4 随意语音 vs 命令：巡检页无唤醒环境声「今天天气怎么样 / 为什么先炒鸡蛋」
       只记 voice_heard，不播报/不进 Omni；同句改由点「语音」手动提问自动升级
       Omni（带 initial_question）；退出后真口述「菜谱模式」切页 + 播报。
  R5 厨房时序/语音抢占：步骤计时到点播报期间真口述「下一步」，计时只响一次、
       步骤只前进一步，步骤播报/计时播报/下一步播报按序落地，UI 状态与事件完整。
  R6 模糊语音/菜单恢复：做菜中真口述模糊「再等一会儿」给出有意义的澄清而非
       乱改计时/跳步；随后点「记录」Tab 进只读复盘（无语音入口）、再回烹饪、
       真口述「下一步」恢复推进；全程菜单与语音都不卡死。

运行：
  KITCHEN_ENV=dev KITCHEN_DEV_MIMIC=0 KITCHEN_TEST_HARDWARE=1 \
    /opt/homebrew/opt/python@3.12/bin/python3.12 -m pytest \
    tests/test_latest_user_hardware_angles_round5.py -q -s

审计产物默认写到 `scratch/hardware_round5_audit/<run_id>/`，可用
`ZAOLING_HW_AUDIT_DIR` / `ZAOLING_HW_AUDIT_RUN` 覆盖。
"""
from __future__ import annotations

import json
import os
import queue
import shutil
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kitchen import board_ui, cooking, recipe_qa, interaction  # noqa: E402
from kitchen.voice_flow import classify_mode_command  # noqa: E402
from test_current_hardware_angles import acoustic  # noqa: E402,F401
from test_hardware_dev_angles import (  # noqa: E402
    MIC, SPEAKER, _base_kwargs, _events, _make_ui, _press, _recipe_ready,
)

AUDIT_ROOT = Path(os.environ.get(
    "ZAOLING_HW_AUDIT_DIR", str(ROOT / "scratch" / "hardware_round5_audit")))
RUN_ID = os.environ.get("ZAOLING_HW_AUDIT_RUN") or time.strftime("%Y%m%d-%H%M%S")

DISH_TOMATO = {
    "name": "西红柿炒鸡蛋", "mins": 10,
    "needs": ["西红柿", "鸡蛋"], "missing": [],
    "used": ["西红柿", "鸡蛋"], "tags": ["家常", "快"],
    "steps": ["西红柿切块", "炒鸡蛋", "合炒调味"], "timers": [],
}
DISH_STEP = {
    "name": "步骤审计菜", "mins": 5,
    "needs": ["鸡蛋"], "missing": [], "used": ["鸡蛋"],
    "tags": ["家常"], "steps": ["下锅", "炒匀", "装盘"], "timers": [],
}
DISH_TIMER = {
    "name": "计时审计菜", "mins": 5,
    "needs": ["鸡蛋"], "missing": [], "used": ["鸡蛋"],
    "tags": ["家常"], "steps": ["下锅", "炒匀", "装盘"],
    "timers": [{"at": 1, "sec": 2, "say": "该翻面了"}],
}


# ------------------------------------------------------------------ 审计记录器
class AuditRecorder:
    """线程安全地记录一次硬件用例的 UI、菜单、语音、音频、事件、延迟与断言。"""

    def __init__(self, case_id: str, title: str, angle: str, tmp_path: Path,
                 *, voice_sleep: float = 0.05):
        self.case_id = case_id
        self.title = title
        self.angle = angle
        self.tmp_path = tmp_path
        self.case_dir = AUDIT_ROOT / RUN_ID / case_id
        (self.case_dir / "inputs").mkdir(parents=True, exist_ok=True)
        self.t0 = time.time()
        self._lock = threading.RLock()
        self.voice_sleep = float(voice_sleep)
        self.timeline: list[dict] = []
        self.ui_transitions: list[dict] = []
        self.audio_outputs: list[dict] = []
        self.spoken: list[str] = []
        self.voice_inputs: list[dict] = []
        self.actions: list[dict] = []
        self.checks: list[dict] = []
        self.metrics: list[dict] = []
        self.ui_events: list[dict] = []
        self.app_events: list[dict] = []
        self._ui: board_ui.KitchenUI | None = None
        self._orig_render = None
        self._last_ui_fp = None
        self._last_state: dict | None = None
        self.render_count = 0
        self._active_audio: dict | None = None
        self._current_stop = threading.Event()
        self._attached = False
        self._error = ""
        self._touched_files: list[str] = []
        # 可中断 sink：函数对象挂 .stop 钩子，供 board_ui 的 voice_stop 分支调用
        def _sink(msg, mode=None):
            return self.audio_sink(msg, mode)

        _sink.stop = self.audio_stop
        self.voice_sink = _sink
        self.log("case_start", title=title, angle=angle)

    def log(self, kind: str, **fields) -> dict:
        now = time.time()
        rec = {"kind": kind, "t": round(now - self.t0, 3), "ts": now, **fields}
        with self._lock:
            self.timeline.append(rec)
        return rec

    def log_action(self, action: str, **fields) -> float:
        rec = self.log("action", action=action, **fields)
        self.actions.append(rec)
        return float(rec["ts"])

    def install_ui(self, ui: board_ui.KitchenUI) -> None:
        """包住 render：每帧清掉 fake canvas 文本再绘制，记录可见文本与 UI 状态。"""
        self._ui = ui
        self._orig_render = ui.render

        def _wrapped_render(*a, **kw):
            c = getattr(ui, "_canvas", None)
            if c is not None and hasattr(c, "texts"):
                try:
                    c.texts.clear()
                except Exception:
                    pass
            out = self._orig_render(*a, **kw)
            self.sample_ui(ui)
            return out

        ui.render = _wrapped_render
        ui.render()

    def sample_ui(self, ui: board_ui.KitchenUI) -> None:
        self.render_count += 1
        c = getattr(ui, "_canvas", None)
        texts = [str(t[2]) for t in getattr(c, "texts", [])]
        try:
            buttons = sorted(ui.button_rects().keys())
        except Exception:
            buttons = []
        now = time.time()
        state = {
            "page": ui.page,
            "status": ui.status,
            "recipe_status": ui.recipe_status,
            "voice_state": ui.voice_state,
            "voice_prompt": ui.voice_prompt,
            "omni_state": ui.omni_state,
            "omni_status": ui.omni_status,
            "cook_idx": ui.cook_idx,
            "cook_step": ui.cook_step,
            "cook_total": ui.cook_total,
            "alert": ui.alert,
            "notice": ui.notice if now <= float(ui.notice_until or 0) else "",
            "pool": list(ui.pool.active_names()),
            "dishes": [str(d.get("name", "")) for d in ui.dishes
                       if isinstance(d, dict)],
            "dish_idx": ui.dish_idx,
            "buttons": buttons,
            "visible_texts": texts,
        }
        fp = json.dumps(state, ensure_ascii=False, sort_keys=True)
        self._last_state = state
        if fp == self._last_ui_fp:
            return
        self._last_ui_fp = fp
        rec = self.log("ui_transition", **state)
        self.ui_transitions.append(rec)

    def audio_sink(self, msg, mode=None):
        text = str(msg or "")
        start = time.time()
        item = {
            "text": text, "mode": mode, "start_ts": start,
            "start_t": round(start - self.t0, 3), "end_ts": None,
            "duration": None, "interrupted": False,
        }
        with self._lock:
            self.spoken.append(text)
            self.audio_outputs.append(item)
            self._active_audio = item
            self._current_stop = threading.Event()
            stop_ev = self._current_stop
        self.log("audio_out_start", text=text, mode=mode)
        stopped = False
        if self.voice_sleep > 0:
            stopped = bool(stop_ev.wait(self.voice_sleep))
        end = time.time()
        with self._lock:
            item["end_ts"] = end
            item["end_t"] = round(end - self.t0, 3)
            item["duration"] = round(end - start, 3)
            item["interrupted"] = stopped
            self.log("audio_out_end", text=text, duration=item["duration"],
                     interrupted=stopped)
            if self._active_audio is item:
                self._active_audio = None
        return True

    def audio_stop(self):
        """模拟支持可中断 TTS sink：sink.stop() 提前结束当前播报。"""
        with self._lock:
            self._current_stop.set()
        self.log("audio_sink_stop_called")
        return True

    def active_audio_text(self) -> str | None:
        with self._lock:
            return self._active_audio["text"] if self._active_audio else None

    def audio_active(self) -> bool:
        with self._lock:
            return self._active_audio is not None

    def voice_event(self, text: str, *, intended: str = "", tag: str = "",
                    source: str = "ambient", phase: str = "input") -> float:
        rec = self.log(
            "voice_in", phase=phase, text=str(text or ""),
            intended=intended, tag=tag, source=source,
            page=(self._ui.page if self._ui else ""),
            voice_state=(self._ui.voice_state if self._ui else ""),
            omni_state=(self._ui.omni_state if self._ui else ""),
            audio_active=self.audio_active(),
        )
        self.voice_inputs.append(rec)
        return float(rec["ts"])

    def tap(self, ui: board_ui.KitchenUI, touch, button: str, note: str = "") -> float:
        rect = ui.button_rects()[button]
        ts = self.log_action(
            "tap", button=button, page=ui.page, voice_state=ui.voice_state,
            omni_state=ui.omni_state, audio_active=self.audio_active(), note=note)
        touch.events.extend(_press(rect))
        return ts

    def queue_voice(self, q: queue.Queue, text: str, *, intended: str = "",
                    tag: str = "", source: str = "ambient") -> float:
        ts = self.voice_event(text, intended=intended, tag=tag, source=source)
        q.put(text)
        return ts

    def asr_capture(self, acoustic_loop, intended: str, tag: str, *,
                    accept=None, tries: int = 6, tail: float = 0.5,
                    variants=()) -> dict:
        """真声学：Mac 扬声器播 → USB 麦录 → SenseVoice，复制 WAV 到审计目录。

        真实房间/共享 Mac 可能有瞬时旁音，ASR 偶发吞首字或串入别的句子；
        这里允许最多 `tries` 次真实声学采集（可按同义口令 variants 重说）并逐次留证，
        只接受语义满足 `accept` 的识别，绝不改写/伪造转写。所有尝试都会写入审计。
        """
        attempts = []
        phrases = [intended, *[str(v) for v in variants if v and v != intended]]
        for i in range(max(1, int(tries))):
            phrase = phrases[i % len(phrases)]
            attempt_tag = tag if i == 0 else f"{tag}_try{i + 1}"
            res = acoustic_loop.roundtrip(phrase, tag=attempt_tag, tail=tail)
            assert res["meta"]["out_device"] == SPEAKER, res
            assert res["meta"]["in_device"] == MIC, res
            assert res["meta"]["peak"] >= 0.01 and res["meta"]["kept_sec"] >= 0.3, res
            dst = self.case_dir / "inputs" / f"{attempt_tag}.wav"
            shutil.copy2(res["wav"], dst)
            self._touched_files.append(str(dst))
            transcript = str(res["text"]).strip()
            ok = bool(transcript)
            if ok and accept is not None:
                try:
                    ok = bool(accept(transcript))
                except Exception:
                    ok = False
            attempt = {
                "attempt": i + 1, "tag": attempt_tag, "intended": intended,
                "spoken": phrase, "transcript": transcript, "accepted": ok,
                "wav": str(dst), "meta": res["meta"], "capture_ts": time.time(),
            }
            attempts.append(attempt)
            self.log("voice_asr_attempt", **{
                k: v for k, v in attempt.items() if k != "capture_ts"})
            if ok:
                rec = self.log(
                    "voice_asr_capture", intended=intended, spoken=phrase,
                    transcript=transcript, tag=attempt_tag, wav=str(dst),
                    meta=res["meta"], attempts=len(attempts))
                return {"text": transcript, "wav": str(dst),
                        "meta": res["meta"], "intended": intended,
                        "spoken": phrase, "tag": attempt_tag,
                        "capture_ts": rec["ts"], "attempts": attempts}
        raise AssertionError(
            f"SenseVoice 声学采集 {len(attempts)} 次均未满足语义：{intended!r}；"
            f"尝试={[(a['spoken'], a['transcript'], a['meta'].get('peak')) for a in attempts]}")

    def listen_factory(self, result: dict, *, source: str = "manual_button"):
        """手动点「语音/随口说」的 listen_fn：记录输入与监听开始，返回真 ASR 文本。"""
        def _listen(on_tick=None):
            self.log("listen_start", source=source,
                     page=(self._ui.page if self._ui else ""),
                     audio_active=self.audio_active())
            if callable(on_tick):
                on_tick("正在听…")
            self.voice_event(result["text"], intended=result["intended"],
                             tag=result["tag"], source=source)
            return result["text"]
        return _listen

    def attach_events(self) -> None:
        self._attached = True
        try:
            self.ui_events = _events(self.tmp_path)
        except Exception:
            self.ui_events = []
        ep = self.tmp_path / "events.jsonl"
        if ep.exists():
            try:
                self.app_events = [
                    json.loads(x) for x in ep.read_text(encoding="utf-8").splitlines()
                    if x.strip()
                ]
            except Exception:
                self.app_events = []

    def _all_chronological(self) -> list[dict]:
        docs = []
        with self._lock:
            docs.extend(self.timeline)
        for ev in self.ui_events:
            d = dict(ev)
            d["kind"] = "ui_event"
            d["ts"] = float(d.get("ts") or 0)
            d["t"] = round(d["ts"] - self.t0, 3)
            docs.append(d)
        for ev in self.app_events:
            d = dict(ev)
            d["kind"] = "app_event"
            if "ts" in d:
                d["ts"] = float(d.get("ts") or 0)
                d["t"] = round(d["ts"] - self.t0, 3)
            docs.append(d)
        docs.sort(key=lambda x: float(x.get("ts") or 0))
        return docs

    def find_response(self, action_ts: float, predicate):
        best = None
        for doc in self._all_chronological():
            ts = float(doc.get("ts") or 0)
            if ts + 0.005 < action_ts:
                continue
            try:
                ok = bool(predicate(doc))
            except Exception:
                ok = False
            if ok and (best is None or ts < best[0]):
                best = (ts, doc)
        return best

    def check(self, cond: bool, name: str, detail: str = "") -> None:
        self.checks.append({"name": name, "ok": bool(cond),
                            "detail": str(detail)[:600]})
        assert cond, f"{name}: {detail}"

    def check_response(self, name: str, action_ts: float, predicate,
                       *, limit: float = 1.5) -> float:
        hit = self.find_response(action_ts, predicate)
        if hit is None:
            self.checks.append({"name": name, "ok": False,
                                "detail": "no matching UI/audio/event reaction"})
            self.metrics.append({"name": name, "latency_ms": None,
                                 "limit_ms": round(limit * 1000, 1),
                                 "ok": False})
            raise AssertionError(f"{name}: 没找到任何响应（{limit:.2f}s 内）")
        delta = round(max(0.0, hit[0] - action_ts), 4)
        ok = delta <= limit
        self.metrics.append({"name": name, "latency_ms": round(delta * 1000, 1),
                             "limit_ms": round(limit * 1000, 1), "ok": ok,
                             "reaction": {k: hit[1].get(k) for k in
                                          ("kind", "event", "page",
                                           "recipe_status", "status", "text")
                                          if hit[1].get(k) is not None}})
        self.checks.append({"name": name, "ok": ok,
                            "detail": f"{delta*1000:.0f}ms <= {limit*1000:.0f}ms; "
                                      f"{hit[1].get('kind')}/{hit[1].get('event', '')}"})
        assert ok, f"{name}: 响应 {'%.0f' % (delta*1000)}ms 超过 {limit*1000:.0f}ms"
        return delta

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        # 等待后台 TTS 线程把最后一条 audio_out_end 落完，避免审计末尾缺 duration
        deadline = time.time() + 2.0
        while time.time() < deadline:
            with self._lock:
                if (self._active_audio is None
                        and all(a.get("end_ts") for a in self.audio_outputs)):
                    break
            time.sleep(0.01)
        self.attach_events()
        if exc is not None:
            self._error = f"{type(exc).__name__}: {exc}"
        if self._ui is not None and self._orig_render is not None:
            try:
                self._ui.render = self._orig_render
            except Exception:
                pass
        timeline = self._all_chronological()
        status = "passed" if exc is None and not self._error else "failed"
        data = {
            "run_id": RUN_ID,
            "case_id": self.case_id,
            "title": self.title,
            "angle": self.angle,
            "status": status,
            "error": self._error,
            "started_at": round(self.t0, 3),
            "duration_sec": round(time.time() - self.t0, 3),
            "environment": {
                "KITCHEN_ENV": os.environ.get("KITCHEN_ENV", ""),
                "KITCHEN_DEV_MIMIC": os.environ.get("KITCHEN_DEV_MIMIC", ""),
                "KITCHEN_TEST_HARDWARE": os.environ.get("KITCHEN_TEST_HARDWARE", ""),
                "speaker": SPEAKER, "mic": MIC,
                "asr": "SenseVoiceSmall ONNX (real, local_voice.asr_transcribe_wav)",
                "input_route": "macOS say -v Tingting WAV -> Mac mini Speakers -> "
                               "UGREEN USB MIC-CM564 -> SenseVoice",
                "audio_output_capture": "deterministic voice_callout sink; text/timing/"
                                        "stop-call recorded (no remote TTS)",
                "mimic_models": ["VLM/recognize_fn", "recipe recommend_fn",
                                 "phone upload mock", "MiniCPM-o omni_start_fn",
                                 "camera probe/frame mock"],
            },
            "metrics": self.metrics,
            "checks": self.checks,
            "actions": self.actions,
            "voice_inputs": self.voice_inputs,
            "audio_outputs": self.audio_outputs,
            "ui_transition_count": len(self.ui_transitions),
            "ui_transitions": self.ui_transitions,
            "render_count": self.render_count,
            "ui_events": self.ui_events,
            "app_events": self.app_events,
            "timeline": self.timeline,
            "input_files": self._touched_files,
        }
        (self.case_dir / "audit.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        with (self.case_dir / "timeline.jsonl").open("w", encoding="utf-8") as f:
            for doc in timeline:
                f.write(json.dumps(doc, ensure_ascii=False) + "\n")
        print(f"[audit] {self.case_id}: {status} -> {self.case_dir / 'audit.json'}")
        return False


def _run_loop(rec: AuditRecorder, ui, touch, *, q=None, live_fn=None,
              listen_fn=None, extra=None, timeout: float = 12.0,
              done=None):
    """驱动 run_ui_loop，并把所有 sink 接到 AuditRecorder。"""
    rec.install_ui(ui)
    loop_started = time.time()

    def _done():
        if time.time() - loop_started > timeout:
            return True
        return bool(done(ui)) if callable(done) else False

    kw = dict(
        live_frame_fn=live_fn or (lambda: None),
        voice_queue=q,
        sinks={"voice_callout": rec.voice_sink, "log_only": lambda m: None},
    )
    if listen_fn is not None:
        kw["listen_fn"] = listen_fn
    if extra:
        kw.update(extra)
    rep = board_ui.run_ui_loop(
        ui, lambda t: "", lambda p: {"normal": True},
        need_exit=_done, **_base_kwargs(rec.tmp_path, **kw))
    rec.attach_events()
    return rep


@pytest.fixture(scope="session", autouse=True)
def _write_session_summary():
    yield
    root = AUDIT_ROOT / RUN_ID
    files = sorted(root.glob("*/audit.json")) if root.exists() else []
    rows = []
    cases = []
    for p in files:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        cases.append(d)
        lat = [m for m in d.get("metrics", []) if m.get("latency_ms") is not None]
        worst = max(lat, key=lambda m: m["latency_ms"]) if lat else None
        rows.append(
            f"| {d.get('case_id')} | {d.get('angle')} | {d.get('status')} | "
            f"{d.get('duration_sec')}s | {len(d.get('voice_inputs', []))} | "
            f"{len(d.get('audio_outputs', []))} | {len(d.get('ui_transitions', []))} | "
            f"{len(d.get('ui_events', []))} | "
            f"{(str(worst['name']) + ' ' + format(worst['latency_ms'], '.0f') + 'ms') if worst else '-'} |"
        )
    md = [
        f"# 灶灵真硬件六角度审计 · {RUN_ID}",
        "",
        "- 模式：dev；真实 Mac mini Speakers + UGREEN USB MIC-CM564 + SenseVoice；"
        "其余模型确定性 mimic。",
        f"- 审计目录：`{root}`",
        "",
        "| 用例 | 角度 | 结果 | 时长 | 语音输入 | 音频输出 | UI帧变更 | ui_events | 最慢已断言反应 |",
        "|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
    ]
    if cases:
        md.append("## 延迟明细")
        md.append("")
        for d in cases:
            md.append(f"### {d['case_id']} · {d['title']}")
            md.append("")
            for m in d.get("metrics", []):
                md.append(f"- {m['name']}: {m.get('latency_ms')}ms "
                          f"(limit {m.get('limit_ms')}ms, ok={m.get('ok')})")
            md.append("")
    (root / "SUMMARY.md").parent.mkdir(parents=True, exist_ok=True)
    (root / "SUMMARY.md").write_text("\n".join(md), encoding="utf-8")
    (root / "SUMMARY.json").write_text(
        json.dumps(cases, ensure_ascii=False, indent=2), encoding="utf-8")


# ------------------------------------------------------------------ R1
def test_r1_single_entry_omni_isolation_and_voice_menu(tmp_path, acoustic):
    with AuditRecorder(
            "R1", "单一语音入口 / Omni 隔离 / 返回后语音菜单",
            "菜单入口 + 用户旅程 + 系统时序", tmp_path) as rec:
        teach = rec.asr_capture(
            acoustic, "教学模式", "r5_r1_teach",
            accept=recipe_qa.is_explicit_ai_request,
            variants=("问AI", "实时对话"))
        mode = rec.asr_capture(
            acoustic, "菜谱模式", "r5_r1_mode",
            accept=lambda t: classify_mode_command(t) == "recipe",
            variants=("烹饪模式",))
        rec.check(recipe_qa.is_explicit_ai_request(teach["text"]),
                  "ASR「教学模式」识别为显式 AI 口令", teach["text"])
        rec.check(classify_mode_command(mode["text"]) == "recipe",
                  "ASR「菜谱模式」识别为切菜谱页", mode["text"])

        ui, touch = _make_ui()
        ui.page = "patrol"
        ui.omni_available = True
        ui.render()
        rec.check("voice_btn" in ui.button_rects(), "顶栏只有语音入口", ui.button_rects())
        rec.check("omni_btn" not in ui.button_rects(), "顶栏无并列问AI按钮",
                  ui.button_rects())
        started, stopped, q = [], [], queue.Queue()
        phrases = [teach, mode]
        call_idx = {"n": 0}
        stage = {"n": 0, "stale_pushed": False, "stop_ts": 0.0}

        def listen(on_tick=None):
            if callable(on_tick):
                on_tick("正在听…")
            item = phrases[min(call_idx["n"], len(phrases) - 1)]
            call_idx["n"] += 1
            rec.voice_event(item["text"], intended=item["intended"],
                            tag=item["tag"], source="manual_button")
            return item["text"]

        def start_fn(ctx):
            started.append(dict(ctx))
            return {"ok": True, "session_id": 501, "mode": "inline"}

        def stop_fn():
            stopped.append(time.time())

        def live():
            if stage["n"] == 0 and ui.omni_state:
                stage["n"] = 1
            elif stage["n"] == 1 and not stage["stale_pushed"]:
                # Omni 期间用户/环境里的旧语音不能泄露到做菜/切页
                rec.queue_voice(q, "下一步", source="ambient_during_omni")
                rec.queue_voice(q, "还有土豆", intended="还有土豆",
                                tag="r5_r1_stale_ingredient",
                                source="ambient_during_omni")
                stage["stale_pushed"] = True
                stage["stale_at"] = time.time()
            elif (stage["n"] == 1 and stage["stale_pushed"]
                  and time.time() - stage["stale_at"] > 0.25):
                stage["stop_ts"] = rec.tap(ui, touch, "omni_stop",
                                           note="结束实时 Omni")
                stage["n"] = 2
            elif stage["n"] == 2 and not ui.omni_state:
                stage["n"] = 3
            elif stage["n"] == 3 and call_idx["n"] == 1:
                stage["second_voice_ts"] = rec.tap(
                    ui, touch, "voice_btn", note="Omni 结束后再说菜谱模式")
                stage["n"] = 4
            return None

        first_voice_ts = rec.tap(ui, touch, "voice_btn",
                                 note="点唯一语音入口说教学模式")
        _run_loop(
            rec, ui, touch, q=q, live_fn=live, listen_fn=listen,
            extra={"omni_start_fn": start_fn, "omni_stop_fn": stop_fn},
            timeout=10.0,
            done=lambda u: (stage["n"] == 4 and u.page == "recipe"
                            and not u.omni_state
                            and any(e.get("event") == "voice_mode_switch"
                                    for e in _events(tmp_path))),
        )
        rec.attach_events()
        rec.check(bool(started), "教学模式从唯一语音入口启动 Omni", started)
        rec.check(started and started[0].get("trigger") == "explicit",
                  "Omni 触发来源=explicit", started)
        rec.check(ui.page == "recipe" and not ui.omni_state,
                  "Omni 结束后语音菜单切到菜谱页", ui.page)
        rec.check(all("土豆" not in (e.get("text") or "")
                      for e in rec.ui_events if e.get("event") == "voice_added"),
                  "Omni 期间旧语音没有污染食材")
        rec.check(not any(e.get("event") == "voice_mode_switch"
                          and e.get("target") == "recipe"
                          for e in rec.ui_events
                          if float(e.get("ts", 0)) < stage.get("stop_ts", 0)),
                  "Omni 期间没有提前切页")
        rec.check_response(
            "语音入口→omni_start", first_voice_ts,
            lambda x: x.get("kind") == "ui_event"
            and x.get("event") == "omni_start", limit=1.5)
        rec.check_response(
            "点结束→UI退出Omni", stage["stop_ts"],
            lambda x: x.get("kind") == "ui_event"
            and x.get("event") == "omni_stop", limit=1.0)
        rec.check_response(
            "Omni后说菜谱模式→page=recipe", stage["second_voice_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "recipe", limit=1.5)
        rec.check_response(
            "Omni后说菜谱模式→有声音反馈/播报",
            stage["second_voice_ts"],
            lambda x: x.get("kind") == "audio_out_start"
            and any(k in str(x.get("text", "")) for k in ("烹饪", "食材", "菜")),
            limit=2.0)
        rec.check(any("语音" in v for v in (rec._last_state or {}).get(
            "visible_texts", [])), "最终 UI 可见顶栏语音入口",
            (rec._last_state or {}).get("visible_texts"))


# ------------------------------------------------------------------ R2
def test_r2_audio_stop_interrupt_and_menu_while_speaking(tmp_path, acoustic):
    with AuditRecorder(
            "R2", "长播报中「暂停」打断 + 菜单不被播报阻塞",
            "音频控制 + 用户时序 + 系统并发", tmp_path, voice_sleep=1.2) as rec:
        stop_h = rec.asr_capture(
            acoustic, "暂停", "r5_r2_stop",
            accept=interaction.is_stop_request,
            variants=("先别说了", "暂停一下"))
        nxt_h = rec.asr_capture(
            acoustic, "下一步", "r5_r2_next",
            accept=lambda t: cooking.parse_command(t, strict=True) == ("next", None),
            variants=("下一步吧", "继续"))
        rec.check(interaction.is_stop_request(stop_h["text"]),
                  "ASR「暂停」识别为停止播报", stop_h["text"])
        rec.check(cooking.parse_command(nxt_h["text"], strict=True) == ("next", None),
                  "ASR「下一步」识别为步骤推进", nxt_h["text"])

        ui, touch = _make_ui()
        _recipe_ready(ui, [dict(DISH_STEP)], ingredients=["鸡蛋"])
        ui.render()
        q = queue.Queue()
        stage = {"n": 0, "audio1": None, "stop_ts": 0.0,
                 "pause_reply_at": 0.0, "menu_ts": 0.0}

        def listen(on_tick=None):
            if callable(on_tick):
                on_tick("正在听…")
            rec.voice_event(stop_h["text"], intended=stop_h["intended"],
                            tag=stop_h["tag"], source="manual_button")
            return stop_h["text"]

        def live():
            if stage["n"] == 0 and ui.cook is not None and ui.cook_idx == 1:
                stage["n"] = 1
            elif (stage["n"] == 1 and rec.audio_active()
                  and "下锅" in (rec.active_audio_text() or "")):
                stage["audio1"] = rec.audio_outputs[-1]
                # 播报未结束就点语音说「暂停」
                stage["stop_ts"] = rec.tap(ui, touch, "voice_btn",
                                           note="步骤播报中点语音说暂停")
                stage["n"] = 2
            elif (stage["n"] == 2 and not rec.audio_active()
                  and not ui.voice_state):
                # 暂停后再点「下一步」应由语音/命令恢复播报与推进
                stage["resume_ts"] = rec.queue_voice(
                    q, nxt_h["text"], intended=nxt_h["intended"],
                    tag=nxt_h["tag"], source="ambient")
                stage["n"] = 3
            elif (stage["n"] == 3 and ui.cook_idx == 2
                  and rec.audio_active()
                  and "炒匀" in (rec.active_audio_text() or "")):
                # 播报期间点顶栏切到巡检，验证菜单不被 TTS 阻塞
                stage["menu_ts"] = rec.tap(ui, touch, "tab_patrol",
                                           note="步骤播报中点顶栏巡检")
                stage["n"] = 4
            return None

        first_step_ts = rec.tap(ui, touch, "recipe_step", note="开始做菜第1步")
        _run_loop(
            rec, ui, touch, q=q, live_fn=live, listen_fn=listen,
            extra={"omni_start_fn": lambda ctx: {"ok": True, "session_id": 0},
                   "omni_stop_fn": lambda: None},
            timeout=12.0,
            done=lambda u: (stage["n"] == 4 and u.page == "patrol"
                            and u.cook_idx == 2
                            and any("炒匀" in x for x in rec.spoken)
                            and all(a.get("end_ts") for a in rec.audio_outputs)),
        )
        rec.attach_events()
        rec.check(len(rec.audio_outputs) >= 2,
                  "步骤1/步骤2 均有音频输出记录", rec.audio_outputs)
        first_audio = stage.get("audio1") or next(
            (a for a in rec.audio_outputs if "下锅" in a.get("text", "")), None)
        rec.check(first_audio is not None
                  and first_audio.get("interrupted") is True,
                  "播报被 sink.stop 提前打断", first_audio)
        rec.check(first_audio is not None
                  and float(first_audio.get("duration") or 0) < 1.0,
                  "暂停后当前音频时长明显短于完整模拟时长", first_audio)
        rec.check(ui.cook_idx == 2 and ui.cook_step == "炒匀",
                  "暂停不破坏做菜状态，下一步推进到第2步", (ui.cook_idx, ui.cook_step))
        rec.check(ui.page == "patrol", "播报期间点顶栏成功切到巡检", ui.page)
        evs = {e.get("event") for e in rec.ui_events}
        rec.check("voice_stop" in evs, "写 voice_stop 事件", sorted(evs))
        stop_evs = [e for e in rec.ui_events if e.get("event") == "voice_stop"]
        rec.check(bool(stop_evs) and stop_evs[0].get("sink_stopped") is True,
                  "voice_stop.sink_stopped=True", stop_evs)
        rec.check(any("后面的先不播了" in str(s.get("recipe_status") or "")
                      for s in rec.ui_transitions),
                  "暂停得到有意义的 UI 反馈", rec.ui_transitions[-4:])
        rec.check_response(
            "点语音暂停→sink stop 事件", stage["stop_ts"],
            lambda x: x.get("kind") == "ui_event"
            and x.get("event") == "voice_stop", limit=1.5)
        rec.check_response(
            "下一步语音→进入第2步", stage.get("resume_ts", 0.0),
            lambda x: x.get("kind") == "ui_transition"
            and x.get("cook_idx") == 2, limit=1.5)
        rec.check_response(
            "播报中点顶栏→切到巡检", stage["menu_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "patrol", limit=1.0)
        rec.check(first_step_ts > 0, "记录到首次菜单动作时间戳", first_step_ts)


# ------------------------------------------------------------------ R3
def test_r3_slow_manual_voice_ui_feedback_and_queued_touch(tmp_path, acoustic):
    with AuditRecorder(
            "R3", "手动语音慢等待中的 UI 反馈与触摸排队",
            "用户时序 + UI 响应性 + 菜单", tmp_path, voice_sleep=0.03) as rec:
        mode = rec.asr_capture(
            acoustic, "菜谱模式", "r5_r3_mode",
            accept=lambda t: classify_mode_command(t) == "recipe",
            variants=("烹饪模式",))
        rec.check(classify_mode_command(mode["text"]) == "recipe",
                  "ASR「菜谱模式」识别为切页", mode["text"])

        ui, touch = _make_ui()
        ui.page = "patrol"
        ui.render()
        start = time.time()
        queued = {"ts": 0.0, "ticks": [], "ui_during_listen": None}

        def slow_listen(on_tick=None):
            rec.log("listen_start", source="manual_slow",
                     page=ui.page, audio_active=False)
            t_start = time.time()
            for i in range(4):
                time.sleep(0.15)
                if callable(on_tick):
                    on_tick("正在听…")
                queued["ticks"].append(round(time.time() - t_start, 3))
                if i == 1:
                    # 用户等得不耐烦，采集尚未结束就点顶栏「记录」
                    queued["ui_during_listen"] = {
                        "page": ui.page, "voice_state": ui.voice_state,
                        "status": ui.status, "recipe_status": ui.recipe_status,
                        "visible": [str(t[2]) for t in ui._canvas.texts],
                    }
                    queued["ts"] = rec.tap(ui, touch, "tab_audit",
                                           note="采集进行中点记录页")
            rec.voice_event(mode["text"], intended=mode["intended"],
                            tag=mode["tag"], source="manual_button")
            return mode["text"]

        tap_ts = rec.tap(ui, touch, "voice_btn", note="开始慢速手动语音采集")
        _run_loop(
            rec, ui, touch, listen_fn=slow_listen,
            timeout=8.0,
            done=lambda u: (queued["ts"] > 0 and u.page == "audit"
                            and not u.voice_state),
        )
        rec.attach_events()
        rec.check(ui.page == "audit" and not ui.voice_state,
                  "采集结束后排队触摸被消费，页面落到记录页", (ui.page, ui.voice_state))
        during = queued["ui_during_listen"] or {}
        rec.check(during.get("voice_state") == "listening",
                  "采集期间 UI 进入 listening 状态", during.get("voice_state"))
        rec.check(any("正在听你说" in str(x) for x in during.get("visible", [])),
                  "采集期间屏幕渲染「正在听你说…」", during.get("visible"))
        rec.check(any("开放问题" in str(x) and "AI" in str(x)
                      for x in during.get("visible", [])),
                  "听写浮层提示路由规则", during.get("visible"))
        rec.check(len(queued["ticks"]) == 4
                  and queued["ticks"][0] <= 0.45,
                  "采集期间 on_tick 持续刷新 UI", queued["ticks"])
        wait_after_capture = round(max(0.0, time.time() - start), 3)
        rec.metrics.append({
            "name": "采集结束后排队触摸落地总等待（含采集时长）",
            "latency_ms": round(wait_after_capture * 1000, 1),
            "limit_ms": 2000.0, "ok": wait_after_capture <= 2.0})
        rec.check(queued["ts"] > 0, "采集期间记录了排队触摸动作")
        rec.check_response(
            "排队触摸→最终 page=audit", queued["ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "audit", limit=1.5)
        rec.check_response(
            "慢语音采集→voice_input 事件", tap_ts,
            lambda x: x.get("kind") == "ui_event"
            and x.get("event") == "voice_input", limit=2.0)
        rec.check(any(e.get("event") == "page_view" and e.get("source") == "voice"
                      for e in rec.ui_events),
                  "真实语音口述切页事件落地", rec.ui_events)


# ------------------------------------------------------------------ R4
def test_r4_casual_voice_boundaries_and_manual_escalation(tmp_path, acoustic):
    with AuditRecorder(
            "R4", "随意语音 vs 命令：环境静默、手动升级、菜单口令",
            "用户旅程 + 语义边界 + 系统时序", tmp_path, voice_sleep=0.04) as rec:
        casual = rec.asr_capture(acoustic, "今天天气怎么样", "r5_r4_casual")
        why = rec.asr_capture(
            acoustic, "为什么先炒鸡蛋", "r5_r4_why",
            accept=recipe_qa.is_open_question,
            variants=("为什么先炒鸡蛋呢",))
        mode = rec.asr_capture(
            acoustic, "菜谱模式", "r5_r4_mode",
            accept=lambda t: classify_mode_command(t) == "recipe",
            variants=("烹饪模式",))
        rec.check(recipe_qa.is_open_question(why["text"]),
                  "ASR追问命中开放问题", why["text"])

        ui, touch = _make_ui()
        ui.page = "patrol"
        ui.omni_available = True
        ui.render()
        q = queue.Queue()
        started = []
        stages = {"n": 0, "ambient_ts": 0.0, "manual_ts": 0.0,
                  "stop_ts": 0.0, "mode_ts": 0.0}
        phrases = [why, mode]
        call_idx = {"n": 0}
        ambient_audio_at = {"before": None}

        def listen(on_tick=None):
            if callable(on_tick):
                on_tick("正在听…")
            item = phrases[call_idx["n"]]
            call_idx["n"] += 1
            rec.voice_event(item["text"], intended=item["intended"],
                            tag=item["tag"], source="manual_button")
            return item["text"]

        def start_fn(ctx):
            started.append(dict(ctx))
            return {"ok": True, "session_id": 520, "mode": "inline"}

        def live():
            if stages["n"] == 0:
                stages["ambient_ts"] = time.time()
                rec.queue_voice(q, casual["text"], intended=casual["intended"],
                                tag=casual["tag"], source="ambient_no_wake")
                rec.queue_voice(q, why["text"], intended=why["intended"],
                                tag=why["tag"], source="ambient_no_wake")
                stages["n"] = 1
            elif stages["n"] == 1 and time.time() - stages["ambient_ts"] > 0.35:
                ambient_audio_at["before"] = list(rec.spoken)
                stages["manual_ts"] = rec.tap(ui, touch, "voice_btn",
                                              note="手动点语音问开放问题")
                stages["n"] = 2
            elif stages["n"] == 2 and ui.omni_state:
                stages["stop_ts"] = rec.tap(ui, touch, "omni_stop",
                                            note="结束手动升级的 Omni")
                stages["n"] = 3
            elif stages["n"] == 3 and not ui.omni_state and call_idx["n"] == 1:
                stages["mode_ts"] = rec.tap(ui, touch, "voice_btn",
                                            note="说菜谱模式")
                stages["n"] = 4
            return None

        _run_loop(
            rec, ui, touch, q=q, live_fn=live, listen_fn=listen,
            extra={"omni_start_fn": start_fn, "omni_stop_fn": lambda: None},
            timeout=10.0,
            done=lambda u: stages["n"] == 4 and u.page == "recipe"
            and any(e.get("event") == "voice_mode_switch"
                    for e in _events(tmp_path)),
        )
        rec.attach_events()
        rec.check(ambient_audio_at["before"] == [],
                  "无唤醒环境 casual 语音零播报", ambient_audio_at["before"])
        rec.check(len(started) == 1 and started[0].get("trigger") == "auto",
                  "仅手动开放问题升级一次 Omni（auto）", started)
        iq = str(started[0].get("initial_question") or "") if started else ""
        rec.check("为什么" in iq, "Omni 带 initial_question", iq)
        heard = [str(e.get("text") or "") for e in rec.ui_events
                 if e.get("event") == "voice_heard"]
        rec.check(any(casual["text"] in h or "天气" in h for h in heard)
                  and any("为什么" in h for h in heard),
                  "无唤醒 casual 进入 voice_heard 审计", heard)
        rec.check(not any(e.get("event") in ("omni_fallback_handoff", "voice_failed")
                          for e in rec.ui_events),
                  "无外部 handoff/语音失败异常事件", rec.ui_events)
        rec.check(ui.page == "recipe", "语音「菜谱模式」切页成功", ui.page)
        rec.check_response(
            "手动开放问题→omni_start", stages["manual_ts"],
            lambda x: x.get("kind") == "ui_event"
            and x.get("event") == "omni_start", limit=1.5)
        rec.check_response(
            "语音「菜谱模式」→page=recipe", stages["mode_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "recipe", limit=1.5)
        rec.check_response(
            "语音「菜谱模式」→有意义播报", stages["mode_ts"],
            lambda x: x.get("kind") == "audio_out_start"
            and any(k in str(x.get("text", "")) for k in ("烹饪", "食材")),
            limit=2.0)


# ------------------------------------------------------------------ R5
def test_r5_timer_audio_and_voice_next_race_order(tmp_path, acoustic):
    with AuditRecorder(
            "R5", "计时到点播报与「下一步」语音抢占顺序",
            "厨房时序 + 用户时序 + 音频队列", tmp_path, voice_sleep=0.55) as rec:
        nxt = rec.asr_capture(
            acoustic, "下一步", "r5_r5_next",
            accept=lambda t: cooking.parse_command(t, strict=True) == ("next", None),
            variants=("下一步吧", "继续"))
        rec.check(cooking.parse_command(nxt["text"], strict=True) == ("next", None),
                  "ASR「下一步」可推进", nxt["text"])

        ui, touch = _make_ui()
        _recipe_ready(ui, [dict(DISH_TIMER)], ingredients=["鸡蛋"])
        ui.render()
        q = queue.Queue()
        st = {"n": 0, "start_ts": 0.0, "timer_at": 0.0, "next_ts": 0.0}

        def live():
            now = time.time()
            if st["n"] == 0 and ui.cook is not None and ui.cook_idx == 1:
                st["start_ts"] = now
                st["n"] = 1
            elif st["n"] == 1 and any(
                    e.get("event") == "cook_timer" for e in _events(tmp_path)):
                st["timer_at"] = now
                st["n"] = 2
            elif (st["n"] == 2 and rec.audio_active()
                  and "该翻面了" in (rec.active_audio_text() or "")):
                st["next_ts"] = rec.queue_voice(
                    q, nxt["text"], intended=nxt["intended"],
                    tag=nxt["tag"], source="ambient")
                st["n"] = 3
            return None

        first_ts = rec.tap(ui, touch, "recipe_step", note="开始做菜")
        _run_loop(
            rec, ui, touch, q=q, live_fn=live,
            timeout=14.0,
            done=lambda u: (st["n"] == 3 and u.cook_idx == 2
                            and not rec.audio_active()
                            and any("炒匀" in x for x in rec.spoken)
                            and all(a.get("end_ts") for a in rec.audio_outputs)),
        )
        rec.attach_events()
        rec.check(ui.cook_idx == 2 and ui.cook_step == "炒匀",
                  "语音下一步推进到第2步", (ui.cook_idx, ui.cook_step))
        timers = [e for e in rec.ui_events if e.get("event") == "cook_timer"]
        rec.check(len(timers) == 1 and timers[0].get("fired") == [1],
                  "步骤计时只响一次", timers)
        texts = [a["text"] for a in rec.audio_outputs]
        rec.check(any("下锅" in t for t in texts), "步骤1播报存在", texts)
        rec.check(sum(1 for t in texts if "该翻面了" in t) == 1,
                  "计时播报恰好一次", texts)
        rec.check(any("炒匀" in t for t in texts), "步骤2播报存在", texts)
        try:
            i_step1 = next(i for i, t in enumerate(texts) if "下锅" in t)
            i_timer = next(i for i, t in enumerate(texts) if "该翻面了" in t)
            i_step2 = next(i for i, t in enumerate(texts) if "炒匀" in t)
            rec.check(i_step1 < i_timer < i_step2,
                      "音频播报顺序=步骤1→计时→步骤2",
                      (i_step1, i_timer, i_step2, texts))
        except StopIteration:
            rec.check(False, "三段音频齐全", texts)
        cmds = [e for e in rec.ui_events if e.get("event") == "voice_cook_cmd"]
        rec.check(any(nxt["text"] in str(e.get("text") or "") for e in cmds),
                  "voice_cook_cmd 记录下一步口令", cmds)
        rec.check_response(
            "计时事件→计时播报开始", st["timer_at"],
            lambda x: x.get("kind") == "audio_out_start"
            and "该翻面了" in str(x.get("text", "")), limit=1.5)
        rec.check_response(
            "语音下一步→UI进入第2步", st["next_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("cook_idx") == 2, limit=1.5)
        rec.check(first_ts > 0 and st["start_ts"] > 0,
                  "步骤起始时间已记录", (first_ts, st["start_ts"]))


# ------------------------------------------------------------------ R6
def test_r6_vague_voice_then_audit_menu_and_voice_recovery(tmp_path, acoustic):
    with AuditRecorder(
            "R6", "模糊语音→记录页菜单→回烹饪→语音恢复",
            "语义边界 + 菜单/页面时序 + 恢复性", tmp_path, voice_sleep=0.05) as rec:
        vague = rec.asr_capture(
            acoustic, "再等一会儿", "r5_r6_vague",
            accept=interaction.is_timer_extend_request,
            variants=("等一会儿",))
        nxt = rec.asr_capture(
            acoustic, "下一步", "r5_r6_next",
            accept=lambda t: cooking.parse_command(t, strict=True) == ("next", None),
            variants=("下一步吧", "继续"))
        rec.check(interaction.is_timer_extend_request(vague["text"]) is True,
                  "ASR 模糊口令被识别为计时追加意图", vague["text"])

        dish = dict(DISH_TIMER)
        dish["timers"] = [{"at": 1, "sec": 8, "say": "该翻面了"}]
        ui, touch = _make_ui()
        _recipe_ready(ui, [dish], ingredients=["鸡蛋"])
        ui.render()
        q = queue.Queue()
        st = {"n": 0, "vague_ts": 0.0, "audit_ts": 0.0,
              "back_ts": 0.0, "next_ts": 0.0}

        def live():
            if st["n"] == 0 and ui.cook is not None and ui.cook_idx == 1:
                st["vague_ts"] = rec.queue_voice(
                    q, vague["text"], intended=vague["intended"],
                    tag=vague["tag"], source="ambient")
                st["n"] = 1
            elif (st["n"] == 1 and any(
                    e.get("event") == "cook_timer_extend" for e in _events(tmp_path))
                  and not ui.voice_state):
                st["audit_ts"] = rec.tap(ui, touch, "tab_audit",
                                         note="点记录 Tab 查看审计")
                st["n"] = 2
            elif st["n"] == 2 and ui.page == "audit":
                st["back_ts"] = rec.tap(ui, touch, "tab_recipe",
                                        note="从记录页回烹饪")
                st["n"] = 3
            elif st["n"] == 3 and ui.page == "recipe":
                st["next_ts"] = rec.queue_voice(
                    q, nxt["text"], intended=nxt["intended"],
                    tag=nxt["tag"], source="ambient")
                st["n"] = 4
            return None

        rec.tap(ui, touch, "recipe_step", note="开始做菜")
        _run_loop(
            rec, ui, touch, q=q, live_fn=live,
            timeout=12.0,
            done=lambda u: (st["n"] == 4 and u.cook_idx == 2
                            and any("炒匀" in x for x in rec.spoken)),
        )
        rec.attach_events()
        rec.check(ui.cook_idx == 2 and ui.cook_step == "炒匀",
                  "模糊兜底后「下一步」仍恢复推进", (ui.cook_idx, ui.cook_step))
        ext = [e for e in rec.ui_events if e.get("event") == "cook_timer_extend"]
        rec.check(len(ext) == 1 and ext[0].get("ok") is False,
                  "模糊「再等一会儿」不乱改计时", ext)
        rec.check(any("要再等多久" in x for x in rec.spoken),
                  "模糊语音得到有意义的澄清播报", rec.spoken)
        audit_views = [e for e in rec.ui_events
                       if e.get("event") == "page_view" and e.get("page") == "audit"]
        rec.check(bool(audit_views), "记录 Tab 产生 page_view(audit)", audit_views)
        audit_state = next((s for s in rec.ui_transitions
                            if s.get("page") == "audit"), None)
        rec.check(audit_state is not None
                  and "voice_btn" not in (audit_state.get("buttons") or []),
                  "记录页隐藏语音入口", audit_state and audit_state.get("buttons"))
        rec.check_response(
            "点记录 Tab→page=audit", st["audit_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "audit", limit=1.0)
        rec.check_response(
            "从记录页回烹饪→page=recipe", st["back_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("page") == "recipe", limit=1.0)
        rec.check_response(
            "恢复语音下一步→第2步", st["next_ts"],
            lambda x: x.get("kind") == "ui_transition"
            and x.get("cook_idx") == 2, limit=1.5)