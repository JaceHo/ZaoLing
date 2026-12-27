#!/usr/bin/env python3
"""量化灶灵「远程控制」三态低负载（真板实测）。

三态（默认各 30 秒，可调）：
  1. 关闭态：remote=false，板端只写 5 秒最小心跳；无页面请求、0 截屏、0 指令轮询。
  2. 页面隐藏自动暂停：模拟页面 visibilitychange→hidden 触发 remote=false（reason=page_hidden），
     之后无页面请求；板端回到 5 秒心跳。
  3. 开启态：remote=true，按页面真实节拍驱动：状态 0.5s 轮询 + 画面 1.5s 截屏并下载 JPEG；
     记录截屏端到端延迟 / 拷贝 / 编码耗时。

板端指标经 SSH 在板端本地采样（采样期间无 SSH 流量）：
  板端 App 与 console 进程 CPU%（/proc/<pid>/stat）、RSS（/proc/<pid>/status）、
  wlan0 收发字节（/proc/net/dev）、state.json 更新次数（验证 0.4s 上报 vs 5s 心跳）、
  screen.json 更新次数（验证关闭态 0 截屏）。

用法：
  python3 scripts/bench_remote_load.py --seconds 30 --out docs/remote-load-bench.json
  python3 scripts/bench_remote_load.py --soak-min 30 --out docs/remote-load-soak.json --skip-short
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

BOARD_HOST = "192.168.31.186"
BOARD_PORT = 8770
BOARD_DATA = "/maixapp/zaoling/data"
BOARD_ROOT = f"{BOARD_DATA}/hw_test"

REMOTE_SAMPLER = r'''
import json, os, sys, time
duration = float(sys.argv[1])
root = sys.argv[2]
pids = {}
for pid in os.listdir('/proc'):
    if not pid.isdigit():
        continue
    try:
        cmd = open(f'/proc/{pid}/cmdline', 'rb').read().replace(b'\0', b' ').decode('utf-8', 'ignore')
    except OSError:
        continue
    if 'apps/zaoling/main.py' in cmd:
        pids['app'] = int(pid)
    elif 'scripts/console.py' in cmd:
        pids['console'] = int(pid)

def read_proc(pid):
    try:
        raw = open(f'/proc/{pid}/stat').read()
        rest = raw[raw.rfind(')') + 2:].split()
        ticks = int(rest[11]) + int(rest[12])
        rss = 0
        for line in open(f'/proc/{pid}/status'):
            if line.startswith('VmRSS:'):
                rss = int(line.split()[1])
                break
        return {'ticks': ticks, 'rss_kb': rss}
    except (OSError, ValueError, IndexError):
        return {'ticks': 0, 'rss_kb': 0}

def read_net():
    out = {}
    try:
        for line in open('/proc/net/dev'):
            if ':' not in line:
                continue
            name, vals = line.split(':', 1)
            name = name.strip()
            if name in ('lo', 'tailscale0'):
                continue
            p = vals.split()
            out[name] = [int(p[0]), int(p[8])]
    except OSError:
        pass
    return out

def mtime(path):
    try:
        return os.stat(path).st_mtime_ns
    except OSError:
        return 0

def snap():
    return {
        'proc': {k: read_proc(v) for k, v in pids.items()},
        'net': read_net(),
    }

state_path = os.path.join(root, 'state.json')
screen_path = os.path.join(root, 'screen.json')
clk = os.sysconf('SC_CLK_TCK')
s0 = snap()
t0 = time.monotonic()
max_rss = {k: v['rss_kb'] for k, v in s0['proc'].items()}
min_rss = dict(max_rss)
last_state = mtime(state_path)
last_screen = mtime(screen_path)
state_updates = 0
screen_updates = 0
while True:
    time.sleep(0.25)
    now = time.monotonic()
    for k, pid in pids.items():
        pr = read_proc(pid)
        max_rss.setdefault(k, pr['rss_kb'])
        min_rss.setdefault(k, pr['rss_kb'])
        max_rss[k] = max(max_rss.get(k, 0), pr['rss_kb'])
        if pr['rss_kb']:
            min_rss[k] = min(min_rss.get(k, pr['rss_kb']), pr['rss_kb'])
    m = mtime(state_path)
    if m != last_state:
        state_updates += 1
        last_state = m
    m = mtime(screen_path)
    if m != last_screen:
        screen_updates += 1
        last_screen = m
    if now - t0 >= duration:
        break
s1 = snap()
dt = max(0.001, time.monotonic() - t0)
out = {
    'duration_sec': round(dt, 2),
    'pids': pids,
    'cpu_pct': {k: round((s1['proc'][k]['ticks'] - s0['proc'][k]['ticks']) / clk / dt * 100.0, 3)
                for k in pids},
    'rss_kb': {k: {'start': s0['proc'][k]['rss_kb'], 'end': s1['proc'][k]['rss_kb'],
                   'min': min_rss.get(k), 'max': max_rss.get(k),
                   'growth': s1['proc'][k]['rss_kb'] - s0['proc'][k]['rss_kb']}
               for k in pids},
    'state_updates': state_updates,
    'state_update_interval_sec': round(dt / state_updates, 2) if state_updates else None,
    'screen_updates': screen_updates,
    'screen_update_interval_sec': round(dt / screen_updates, 2) if screen_updates else None,
    'net_rx_kb': round(sum(v[0] for v in s1['net'].values()) / 1024.0, 1),
    'net_tx_kb': round(sum(v[1] for v in s1['net'].values()) / 1024.0, 1),
}
try:
    out['net_delta_kb'] = {
        name: {
            'rx': round((s1['net'].get(name, [0, 0])[0] - s0['net'].get(name, [0, 0])[0]) / 1024.0, 1),
            'tx': round((s1['net'].get(name, [0, 0])[1] - s0['net'].get(name, [0, 0])[1]) / 1024.0, 1),
        }
        for name in sorted(set(s0['net']) | set(s1['net']))
    }
    out['net_delta_total_kb'] = {
        'rx': round(sum(v['rx'] for v in out['net_delta_kb'].values()), 1),
        'tx': round(sum(v['tx'] for v in out['net_delta_kb'].values()), 1),
    }
except Exception:
    pass
print(json.dumps(out, ensure_ascii=False))
'''


class BoardAPI:
    def __init__(self, base: str):
        self.base = base.rstrip('/')

    def _req(self, method: str, path: str, body: dict | None = None, timeout: float = 15.0):
        data = None if body is None else json.dumps(body).encode('utf-8')
        headers = {'Accept': 'application/json'}
        if data is not None:
            headers['Content-Type'] = 'application/json'
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        t0 = time.monotonic()
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, raw, (time.monotonic() - t0) * 1000.0

    def state(self):
        return json.loads(self._req('GET', '/api/hw-test/state', timeout=10)[1])

    def remote(self, enabled: bool, reason: str):
        return json.loads(self._req('POST', '/api/hw-test/remote',
                                    {'enabled': bool(enabled), 'reason': reason}, timeout=10)[1])

    def screenshot(self, trigger: str = 'timer'):
        _, raw, wall_ms = self._req(
            'POST', '/api/hw-test/command',
            {'action': 'screenshot', 'trigger': trigger}, timeout=12)
        out = json.loads(raw)
        screen = out.get('screen') or {}
        img_ms = None
        img_bytes = 0
        if out.get('ok') and screen.get('seq'):
            try:
                _, img, img_ms = self._req(
                    'GET', f"/api/hw-test/screen.jpg?seq={screen.get('seq')}&t={screen.get('ts')}",
                    timeout=10)
                img_bytes = len(img)
            except Exception:
                img_ms = None
        return {
            'ok': bool(out.get('ok')),
            'wall_ms': round(wall_ms, 1),
            'server_wait_ms': None,
            'copy_ms': screen.get('copy_ms'),
            'encode_ms': screen.get('encode_ms'),
            'img_ms': round(img_ms, 1) if img_ms is not None else None,
            'img_bytes': img_bytes,
            'error': out.get('error'),
        }


def ssh_base_args(ssh_host: str, key: str) -> list[str]:
    args = [
        'ssh', '-o', 'ProxyCommand=none', '-o', 'ConnectTimeout=8',
        '-o', 'HostKeyAlias=camai', '-o', 'StrictHostKeyChecking=accept-new',
    ]
    if key:
        args += ['-i', os.path.expanduser(key)]
    args.append(ssh_host)
    return args


def run_remote_sampler(ssh_host: str, key: str, duration: float, root: str) -> dict:
    cmd = ssh_base_args(ssh_host, key) + ['python3', '-', str(duration), root]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    try:
        out, err = proc.communicate(REMOTE_SAMPLER, timeout=duration + 25)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        raise RuntimeError(f'remote sampler timeout: {err[:400]}')
    if proc.returncode != 0:
        raise RuntimeError(f'remote sampler failed rc={proc.returncode}: {err[:500]}')
    lines = [x for x in out.splitlines() if x.strip().startswith('{')]
    if not lines:
        raise RuntimeError(f'remote sampler returned no json: {out[:300]} {err[:300]}')
    return json.loads(lines[-1])


def clear_remote_state(api: BoardAPI):
    try:
        api.remote(True, 'bench_finish')
    except Exception:
        pass


def measure_state(api: BoardAPI, ssh_host: str, key: str, root: str,
                  duration: float, *, enabled: bool, simulate_hidden: bool = False,
                  settle_sec: float = 6.5) -> dict:
    label = 'page_hidden_paused' if simulate_hidden else ('remote_on' if enabled else 'remote_off')
    reason = 'page_hidden_bench' if simulate_hidden else ('bench_on' if enabled else 'bench_off')
    api.remote(bool(enabled), reason)
    time.sleep(settle_sec)

    stop = threading.Event()
    lock = threading.Lock()
    poll_times: list[float] = []
    poll_errors: list[str] = []
    shots: list[dict] = []

    sampler_result: dict = {}
    sampler_error: str = ''

    def sampler():
        nonlocal sampler_result, sampler_error
        try:
            sampler_result = run_remote_sampler(ssh_host, key, duration + 0.4, root)
        except Exception as e:  # noqa: BLE001
            sampler_error = f'{type(e).__name__}: {e}'

    def driver():
        if not enabled:
            return
        # 模拟浏览器：每 0.5s 拉状态；每 1.5s 截屏并下载 JPEG（从 t=0.2s 开始）
        t_start = time.monotonic()
        next_state = t_start + 0.15
        next_shot = t_start + 0.35
        next_manual = t_start + 120.0  # 模拟操作者每 2 分钟点一次「立即刷新画面」，避免 5 分钟无操作自动关闭
        while not stop.is_set():
            now = time.monotonic()
            if now >= next_state:
                t0 = time.monotonic()
                try:
                    api.state()
                except Exception as e:  # noqa: BLE001
                    with lock:
                        poll_errors.append(f'{type(e).__name__}: {e}')
                with lock:
                    poll_times.append((time.monotonic() - t0) * 1000.0)
                next_state = max(next_state + 0.5, time.monotonic())
            now = time.monotonic()
            if now >= next_shot:
                trigger = 'timer'
                if now >= next_manual:
                    trigger = 'manual'
                    next_manual = now + 120.0
                try:
                    shot = api.screenshot(trigger)
                except Exception as e:  # noqa: BLE001 — 单次超时不能让压测线程退出
                    shot = {'ok': False, 'wall_ms': 0.0, 'copy_ms': None,
                            'encode_ms': None, 'img_ms': None, 'img_bytes': 0,
                            'error': f'{type(e).__name__}: {e}'}
                with lock:
                    shots.append(shot)
                next_shot = max(next_shot + 1.5, time.monotonic())
            time.sleep(0.05)

    st = threading.Thread(target=sampler, daemon=True)
    dr = threading.Thread(target=driver, daemon=True)
    t0 = time.monotonic()
    st.start()
    time.sleep(0.25)
    dr.start()
    while time.monotonic() - t0 < duration + 0.4:
        time.sleep(0.1)
    stop.set()
    dr.join(timeout=12)
    st.join(timeout=30)

    result: dict = {
        'state': label,
        'enabled': bool(enabled),
        'simulated_hidden_auto_pause': bool(simulate_hidden),
        'duration_sec': duration,
        'remote_reason_requested': reason,
        'sampler_error': sampler_error,
        'sampler': sampler_result,
        'client': {
            'state_polls': len(poll_times),
            'state_poll_avg_ms': round(statistics.mean(poll_times), 1) if poll_times else None,
            'state_poll_p95_ms': round(sorted(poll_times)[int(len(poll_times) * 0.95) - 1], 1)
            if poll_times else None,
            'state_poll_errors': poll_errors[:5],
            'screenshots': len(shots),
            'screenshot_ok': sum(1 for s in shots if s.get('ok')),
            'screenshot_wall_ms_avg': round(statistics.mean([s['wall_ms'] for s in shots]), 1)
            if shots else None,
            'screenshot_copy_ms_avg': round(statistics.mean(
                [s['copy_ms'] for s in shots if isinstance(s.get('copy_ms'), (int, float))]), 2)
            if any(isinstance(s.get('copy_ms'), (int, float)) for s in shots) else None,
            'screenshot_encode_ms_avg': round(statistics.mean(
                [s['encode_ms'] for s in shots if isinstance(s.get('encode_ms'), (int, float))]), 2)
            if any(isinstance(s.get('encode_ms'), (int, float)) for s in shots) else None,
            'screenshot_img_ms_avg': round(statistics.mean(
                [s['img_ms'] for s in shots if isinstance(s.get('img_ms'), (int, float))]), 1)
            if any(isinstance(s.get('img_ms'), (int, float)) for s in shots) else None,
            'screenshot_img_bytes_avg': round(statistics.mean(
                [s['img_bytes'] for s in shots if s.get('img_bytes')]), 0)
            if any(s.get('img_bytes') for s in shots) else 0,
            'screenshot_errors': [s.get('error') for s in shots if not s.get('ok')][:5],
        },
    }
    try:
        after = api.state()
        result['after_state'] = {
            'online': after.get('online'),
            'remote_enabled': after.get('remote_enabled'),
            'board_minimal': after.get('board_minimal'),
            'board_remote_enabled': after.get('board_remote_enabled'),
        }
    except Exception as e:  # noqa: BLE001
        result['after_state'] = {'error': f'{type(e).__name__}: {e}'}
    return result


def soak(api: BoardAPI, ssh_host: str, key: str, root: str, minutes: float) -> dict:
    """开启态长稳：持续 0.5s 状态 + 1.5s 截屏，检查内存增长 / 在线 / 卡死。"""
    duration = minutes * 60.0
    api.remote(True, 'soak_on')
    time.sleep(1.5)
    res = measure_state(api, ssh_host, key, root, duration, enabled=True,
                        settle_sec=0.0)
    res['state'] = 'soak_remote_on'
    res['minutes'] = minutes
    return res


def fmt_markdown(results: list[dict], meta: dict) -> str:
    lines = [
        '# 灶灵远程控制 · 真板低负载实测',
        '',
        f'- 板端：`{meta.get("base")}`（SSH `{meta.get("ssh_host")}`），每态 {meta.get("seconds")} 秒',
        f'- 测量时间：{meta.get("measured_at")}，脚本：`scripts/bench_remote_load.py`（可复算）',
        '- 板端指标在板端本地采样（SSH `python3` 采样进程只读 `/proc`，采样期间无 SSH 流量）；',
        '- 开启态按页面真实节拍驱动：状态 0.5s 轮询 + 1.5s 截屏并下载 JPEG（模拟浏览器大屏）。',
        '',
        '| 指标 | 关闭态（5s 最小心跳） | 页面隐藏自动暂停 | 开启态（0.5s 状态 / 1.5s 画面） |',
        '|---|---:|---:|---:|',
    ]
    by = {r['state']: r for r in results}
    off = by.get('remote_off', {})
    hid = by.get('page_hidden_paused', {})
    on = by.get('remote_on', {})

    def s(r, path, default='—'):
        cur = r
        for p in path.split('.'):
            if not isinstance(cur, dict) or p not in cur:
                return default
            cur = cur[p]
        return cur if cur is not None else default

    def kv(r, path, suffix=''):
        v = s(r, path)
        return f'{v}{suffix}' if v != '—' else '—'

    lines += [
        f'| 板端 App CPU% | {kv(off, "sampler.cpu_pct.app", "%")} | {kv(hid, "sampler.cpu_pct.app", "%")} | {kv(on, "sampler.cpu_pct.app", "%")} |',
        f'| 管理台 console CPU% | {kv(off, "sampler.cpu_pct.console", "%")} | {kv(hid, "sampler.cpu_pct.console", "%")} | {kv(on, "sampler.cpu_pct.console", "%")} |',
        f'| 板端 App RSS 起始→结束（KB） | {s(off, "sampler.rss_kb.app.start")}→{s(off, "sampler.rss_kb.app.end")} | {s(hid, "sampler.rss_kb.app.start")}→{s(hid, "sampler.rss_kb.app.end")} | {s(on, "sampler.rss_kb.app.start")}→{s(on, "sampler.rss_kb.app.end")} |',
        f'| 板端 App RSS 增长（KB） | {kv(off, "sampler.rss_kb.app.growth")} | {kv(hid, "sampler.rss_kb.app.growth")} | {kv(on, "sampler.rss_kb.app.growth")} |',
        f'| wlan0 收/发（KB） | {s(off, "sampler.net_delta_total_kb.rx")}/{s(off, "sampler.net_delta_total_kb.tx")} | {s(hid, "sampler.net_delta_total_kb.rx")}/{s(hid, "sampler.net_delta_total_kb.tx")} | {s(on, "sampler.net_delta_total_kb.rx")}/{s(on, "sampler.net_delta_total_kb.tx")} |',
        f'| state.json 更新次数（间隔） | {s(off, "sampler.state_updates")}（{kv(off, "sampler.state_update_interval_sec", "s")}） | {s(hid, "sampler.state_updates")}（{kv(hid, "sampler.state_update_interval_sec", "s")}） | {s(on, "sampler.state_updates")}（{kv(on, "sampler.state_update_interval_sec", "s")}） |',
        f'| screen.json 更新次数（截屏） | {s(off, "sampler.screen_updates")} | {s(hid, "sampler.screen_updates")} | {s(on, "sampler.screen_updates")} |',
        f'| 客户端状态轮询次数（均耗时） | {s(off, "client.state_polls")} | {s(hid, "client.state_polls")} | {s(on, "client.state_polls")}（{kv(on, "client.state_poll_avg_ms", "ms")}） |',
        f'| 截屏成功数 / 端到端耗时 | {s(off, "client.screenshots")} | {s(hid, "client.screenshots")} | {s(on, "client.screenshot_ok")}/{s(on, "client.screenshots")}（均 {kv(on, "client.screenshot_wall_ms_avg", "ms")}） |',
        f'| 截屏拷贝 / 编码耗时 | — | — | {kv(on, "client.screenshot_copy_ms_avg", "ms")} / {kv(on, "client.screenshot_encode_ms_avg", "ms")} |',
        f'| JPEG 下载均耗时 / 均大小 | — | — | {kv(on, "client.screenshot_img_ms_avg", "ms")} / {kv(on, "client.screenshot_img_bytes_avg", "B")} |',
        '',
        '> 说明：页面隐藏自动暂停由管理台 JS 触发 `POST /api/hw-test/remote {enabled:false, reason:page_hidden}`，',
        '> 板端因此回到与关闭态相同的 5 秒最小心跳；回到页面 5 分钟内自动恢复，超过 5 分钟保持关闭。',
        '',
        '## 验收对照',
        '',
        '| 验收线 | 结果 |',
        '|---|---|',
        f'| 关闭态：0 截屏、0 菜单轮询、仅 5 秒心跳 | screen_updates={s(off, "sampler.screen_updates")}，state 间隔≈{s(off, "sampler.state_update_interval_sec")}s |',
        f'| 开启态：状态 0.4s 上报 / 页面 0.5s 轮询 / 画面 1.5s 可调 | 板端 state 间隔≈{s(on, "sampler.state_update_interval_sec")}s；截屏 {s(on, "client.screenshot_ok")}/{s(on, "client.screenshots")} |',
        '| 点击 / 语音 / 设置保存 / 安全拦截写入审计哈希链 | `meta.actor=remote_console`, `meta.remote=true`（见 `tests/test_hw_test_bridge.py`） |',
        '| 安全边界：远程确认在场 / 解除安全告警被拦截 | 拦截并记入审计（`remote_blocked`） |',
        '| 隐私：仅私网来源可访问；截屏仅存 `/dev/shm` 内存盘 | LAN 守卫 403；`storage=ram` |',
        '',
    ]
    soak_res = meta.get('soak')
    if soak_res:
        sm = soak_res.get('sampler') or {}
        rss = (sm.get('rss_kb') or {}).get('app') or {}
        cl = soak_res.get('client') or {}
        lines += [
            f'## {meta.get("soak_minutes", "?")} 分钟开启态长稳',
            '',
            f'- 时长：{sm.get("duration_sec")}s；板端 App CPU 均 {sm.get("cpu_pct", {}).get("app")}%；',
            f'- App RSS：start {rss.get("start")} / min {rss.get("min")} / max {rss.get("max")} / end {rss.get("end")} KB（增长 {rss.get("growth")} KB）；',
            f'- 状态轮询 {cl.get("state_polls")} 次（errors={len(cl.get("state_poll_errors") or [])}），截屏 {cl.get("screenshot_ok")}/{cl.get("screenshots")} 成功；',
            f'- 结束在线：{s(soak_res, "after_state.online")}，remote_enabled={s(soak_res, "after_state.remote_enabled")}。',
            '',
        ]
    return '\n'.join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', default=BOARD_HOST)
    ap.add_argument('--port', default=BOARD_PORT, type=int)
    ap.add_argument('--ssh-host', default='root@192.168.31.186')
    ap.add_argument('--ssh-key', default='~/.ssh/id_ed25519')
    ap.add_argument('--root', default=BOARD_ROOT)
    ap.add_argument('--seconds', default=30.0, type=float,
                    help='每态测量秒数（short benchmark）')
    ap.add_argument('--states', default='off,hidden,on')
    ap.add_argument('--soak-min', default=0.0, type=float)
    ap.add_argument('--soak-only', action='store_true')
    ap.add_argument('--skip-short', action='store_true')
    ap.add_argument('--out', default='docs/remote-load-bench.json')
    ap.add_argument('--md', default='docs/REMOTE-LOAD-BENCH.md')
    args = ap.parse_args()
    base = f'http://{args.host}:{args.port}'
    api = BoardAPI(base)
    results: list[dict] = []
    meta = {
        'base': base,
        'ssh_host': args.ssh_host,
        'seconds': args.seconds,
        'measured_at': time.strftime('%Y-%m-%d %H:%M:%S %Z'),
    }
    out = Path(args.out)
    if args.skip_short and out.exists():
        try:
            old = json.loads(out.read_text(encoding='utf-8'))
            results = [r for r in old.get('results', []) if not str(r.get('state', '')).startswith('soak')]
            old_meta = old.get('meta') or {}
            for k in ('base', 'ssh_host', 'seconds', 'measured_at'):
                if k in old_meta:
                    meta[k] = old_meta[k]
        except Exception:
            pass
    try:
        if not args.soak_only and not args.skip_short:
            wanted = [x.strip() for x in args.states.split(',') if x.strip()]
            for state in wanted:
                if state == 'off':
                    r = measure_state(api, args.ssh_host, args.ssh_key, args.root,
                                      args.seconds, enabled=False)
                elif state == 'hidden':
                    r = measure_state(api, args.ssh_host, args.ssh_key, args.root,
                                      args.seconds, enabled=False, simulate_hidden=True)
                elif state == 'on':
                    r = measure_state(api, args.ssh_host, args.ssh_key, args.root,
                                      args.seconds, enabled=True)
                else:
                    continue
                results.append(r)
                print(json.dumps({k: r[k] for k in ('state', 'client', 'after_state')},
                                 ensure_ascii=False))
        if args.soak_min > 0:
            sr = soak(api, args.ssh_host, args.ssh_key, args.root, args.soak_min)
            results.append(sr)
            meta['soak'] = {
                'sampler': sr.get('sampler'), 'client': sr.get('client'),
                'after_state': sr.get('after_state'),
            }
            meta['soak_minutes'] = args.soak_min
            meta['soak_measured_at'] = time.strftime('%Y-%m-%d %H:%M:%S %Z')
            print(json.dumps({k: sr[k] for k in ('state', 'client', 'after_state')},
                             ensure_ascii=False))
    finally:
        clear_remote_state(api)
    payload = {'meta': meta, 'results': results}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n',
                   encoding='utf-8')
    md = Path(args.md)
    if results:
        md.write_text(fmt_markdown(results, meta) + '\n', encoding='utf-8')
    print('WROTE', out, md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())