"""独立 Omni 语音子进程入口（fresh interpreter，不用 fork）。

2026-12-27 真板根因：父 App 持有 maix 相机/显示多媒体状态时，用 ``fork``
启动的语音子进程第一次能收到麦克风数据；该子进程使用并退出过
``maix.audio.Recorder`` 后，**下一个 fork 子进程**的 Recorder 永远返回空
（ALSA pcm0c state=RUNNING/owner_pid 正常，但 record() 无数据；独立新进程
则每次正常）。因此生产路径改为 ``subprocess.Popen([python, -m kitchen.omni_worker])``：
每次都从干净的解释器与 maix 多媒体状态启动，既保留语音独立进程的 GIL/调度
隔离，也彻底避开 fork 继承父进程 maix 状态导致的二次唤醒失声。
"""

from __future__ import annotations

import asyncio
import gc
import json
import os
import sys
import threading
from contextlib import suppress
from pathlib import Path


def _main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: python -m kitchen.omni_worker <spec.json> <ipc-fd>",
              file=sys.stderr, flush=True)
        return 2
    spec_path = argv[1]
    ipc_fd = int(argv[2])
    root = Path(__file__).resolve().parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    try:
        os.chdir(root)
    except OSError:
        pass
    try:
        os.nice(-5)
    except Exception:  # noqa: BLE001
        pass
    try:
        gc.freeze()
        gc.disable()
    except Exception:  # noqa: BLE001
        pass

    from kitchen import omni_realtime as omni_mod

    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    cfg_data = dict(spec.get("config") or {})
    config = omni_mod.OmniConfig(**cfg_data)
    prompt = str(spec.get("prompt") or "")
    frame_paths = [str(p) for p in (spec.get("frame_paths") or [])]
    initial_question = str(spec.get("initial_question") or "")
    pcm_path = str(spec.get("initial_pcm_path") or "")
    initial_pcm = b""
    if pcm_path:
        try:
            initial_pcm = Path(pcm_path).read_bytes()
        except OSError:
            initial_pcm = b""
    enable_user_asr = bool(spec.get("enable_user_asr"))

    ipc = os.fdopen(ipc_fd, "w", encoding="utf-8", buffering=1)
    send_lock = threading.Lock()

    def emit(kind: str, payload: dict | None = None) -> None:
        try:
            with send_lock:
                ipc.write(json.dumps([str(kind), dict(payload or {})],
                                     ensure_ascii=False) + "\n")
                ipc.flush()
        except Exception:  # noqa: BLE001 — 父进程关闭后静默
            pass

    stop = threading.Event()

    def _control_loop() -> None:
        # 父进程通过 stdin 发一个字节（或关闭 stdin）表示结束会话。
        try:
            sys.stdin.buffer.read(1)
        except Exception:  # noqa: BLE001
            pass
        finally:
            stop.set()

    threading.Thread(target=_control_loop, name="kitchen-omni-ctl",
                     daemon=True).start()

    def _frame_fn():
        return omni_mod._read_latest_frame_file(frame_paths)

    try:
        audio_factory = omni_mod.try_load_board_audio_factory(config)
        if audio_factory is None:
            emit("error", {"error": "板端音频通道不可用"})
            return 1
        engine = omni_mod.RealtimeEngine(
            config=config, frame_fn=_frame_fn, audio_factory=audio_factory,
            ws_connect=None, prompt=prompt, stop_event=stop, on_event=emit,
            initial_question=initial_question, initial_pcm=initial_pcm,
            initial_audio_fn=None,
            user_asr_fn=(omni_mod._isolated_http_user_asr
                         if enable_user_asr else None),
        )
        asyncio.run(engine.run())
    except Exception as e:  # noqa: BLE001
        if not stop.is_set():
            emit("error", {"error": f"{type(e).__name__}: {e}"})
    finally:
        try:
            with send_lock:
                ipc.write(json.dumps(["__worker_done__", {}],
                                     ensure_ascii=False) + "\n")
                ipc.flush()
        except Exception:  # noqa: BLE001
            pass
        with suppress(Exception):
            ipc.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
