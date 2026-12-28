#!/usr/bin/env python3
"""采集抽象层：任意来源的帧 → 符合红线的一帧。

来源三态同构（mimic 的关键一环）：dev 夹具图 / 板上 CPM Harness / 手机补拍。
红线（config.example 与 DEPLOY.md 同口径）：**送模型前压到 max_side ≤800**
（>2000px 本地推理实测 >120s）。压缩结果按内容哈希缓存，幂等可复跑。
"""
from __future__ import annotations

import base64
import hashlib
import math
import os
import tempfile
import threading
from pathlib import Path

from PIL import Image, ImageChops, ImageOps, ImageStat

from . import settings

_MIME_BY_FORMAT = {
    "JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp",
    "GIF": "image/gif", "BMP": "image/bmp", "TIFF": "image/tiff",
}


def prepare_frame(src: str | Path, max_side: int | None = None,
                  cache_dir: str | Path | None = None) -> str:
    """返回可直接送模型的本地路径；超限等比压缩（LANCZOS），不改动原文件。

    EXIF 方向（探针 O3）：手机竖拍补拍图常是横向像素 + Orientation=6/8。
    先按 EXIF 旋正再判长边/压缩，且归一化输出不带旧方向标签——否则模型
    看到的是横躺的一桌菜。
    """
    p = Path(src)
    raw_side = max_side or settings.get("model.max_image_side", 800) or 800
    # 探针 Y5：配置误填 "0"/负数/字符串时旧实现要么 1×1 像素毁帧、要么 int()
    # 崩溃；非法值回落安全默认 800（送模型红线），不能静默送出废帧。
    try:
        side = int(raw_side)
    except (TypeError, ValueError, OverflowError):
        side = 800
    if side <= 0:
        side = 800
    with Image.open(p) as im0:
        try:
            orient = im0.getexif().get(274, 1)
        except Exception:
            orient = 1
        im = ImageOps.exif_transpose(im0) if orient not in (None, 1) else im0
        w, h = im.size
        if max(w, h) <= side and orient in (None, 1):
            return str(p)
        if max(w, h) > side:
            scale = side / max(w, h)
            im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))),
                           Image.LANCZOS)
        im = im.convert("RGB")
    cache = Path(cache_dir) if cache_dir else Path(
        tempfile.gettempdir()) / "zaoling-frames"
    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    out = cache / f"{p.stem}_{key}_{side}.jpg"
    # 探针 H3：缓存文件存在 != 可用——上次进程写一半崩溃留下的 0 字节/坏图
    # 若只判 exists 会永久毒化（模型永远收坏帧）。校验可解码，并写临时文件
    # 后 os.replace 原子落位，避免并发读者撞上半写。
    if not _cache_frame_ok(out):
        tmp = out.with_name(f"{out.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        try:
            im.save(tmp, format="JPEG", quality=88)   # 不带 EXIF：像素已旋正
            os.replace(tmp, out)
        finally:
            if tmp.exists():
                tmp.unlink(missing_ok=True)
    return str(out)


def _cache_frame_ok(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        with Image.open(path) as im:
            im.load()
        return True
    except Exception:
        return False


def frame_max_side(src: str | Path) -> int:
    with Image.open(src) as im:
        return max(im.size)


def image_mime(path: str | Path) -> str:
    """按真实文件格式给 data URI 的 MIME（小 PNG 不再被谎标成 image/jpeg）。"""
    try:
        with Image.open(path) as im:
            fmt = (im.format or "").upper()
        return _MIME_BY_FORMAT.get(fmt, "image/jpeg")
    except Exception:
        return "image/jpeg"


def image_data_url(path: str | Path, max_side: int | None = None,
                   cache_dir: str | Path | None = None) -> str:
    """统一图像入模口径：先压红线（≤800），再按真实格式拼 data URI。"""
    out = prepare_frame(path, max_side=max_side, cache_dir=cache_dir)
    b64 = base64.b64encode(Path(out).read_bytes()).decode()
    return f"data:{image_mime(out)};base64,{b64}"


def frame_signature(src: str | Path, size: int = 16) -> bytes:
    """取帧视觉签名（16×16 灰度）：用于实时台面判断「画面有没有变」。

    换角度/换食材会改变签名；同一静止画面不重复送 VLM，省调用也避免每轮刷屏。
    读图失败向上抛，由调用方决定是否降级（不阻断识别）。
    """
    n = max(4, int(size))
    with Image.open(src) as im:
        sig = im.convert("L").resize((n, n), Image.BILINEAR).tobytes()
    return sig


def frame_features(src: str | Path, size: int = 16) -> tuple[bytes, dict]:
    """一次解码同时取「16×16 视觉签名 + 画面质量指标」。

    质量指标（纯 PIL，无 numpy，板端可用）：
    - luma：16×16 灰度均值（0–255）；
    - contrast：16×16 灰度标准差（有结构场景通常 30–55）；
    - noise：全分辨率水平/垂直相邻像素平均绝对差（高频能量；正常 3–15，
      夜间无光满屏传感器噪声≈60+）。
    读图失败向上抛，由调用方决定是否降级。
    """
    n = max(4, int(size))
    with Image.open(src) as im0:
        im = im0.convert("L")
        sig = im.resize((n, n), Image.BILINEAR).tobytes()
        w, h = im.size
        if w > 1 and h > 1:
            dx = ImageChops.difference(im.crop((1, 0, w, h)),
                                       im.crop((0, 0, w - 1, h)))
            dy = ImageChops.difference(im.crop((0, 1, w, h)),
                                       im.crop((0, 0, w, h - 1)))
            noise = (float(ImageStat.Stat(dx).mean[0])
                     + float(ImageStat.Stat(dy).mean[0])) / 2.0
        else:
            noise = 0.0
        small = im.resize((n, n), Image.BILINEAR)
        st = ImageStat.Stat(small)
        luma = float(st.mean[0])
        contrast = float(st.stddev[0]) if st.stddev else 0.0
    return sig, {"luma": round(luma, 2), "contrast": round(contrast, 2),
                 "noise": round(noise, 2)}


def signature_diff(a: bytes, b: bytes) -> float:
    """两张签名的平均绝对差（0–255）；长度不一致视为最大差异。"""
    if not a or not b or len(a) != len(b):
        return 255.0
    return sum(abs(x - y) for x, y in zip(a, b)) / float(len(a))


def signature_diff_illumination(a: bytes, b: bytes) -> float:
    """抗全局光照变化的画面差异（0–255，越小越像同一场景）。

    厨房里最常见的误唤醒不是人/物变化，而是开关灯、窗帘/云层造成整帧亮度/
    对比度漂移；直接做逐像素平均差会把「整帧变亮」误判为运动，反复唤醒屏幕
    和 VLM。这里对两块 16×16 灰度签名拟合全局亮度映射 b ≈ f(a)（二次多项式，
    覆盖增益、偏置、gamma 与高光截断/阴影压缩），只返回拟合后的残差均值：
    - 全局变亮/变暗/对比度变化 → 残差≈噪声级（不唤醒、不重跑 VLM）；
    - 人进画面、锅具/火焰位置变化 → 局部结构无法被全局亮度曲线解释，残差大。

    平坦/全黑全白画面没有足够纹理拟合（std 太小），或拟合曲线异常时回退
    原始逐像素差，避免把镜头被遮挡/黑屏误当成「同一画面」。
    """
    raw = signature_diff(a, b)
    if not a or not b or len(a) != len(b) or len(a) < 4:
        return raw
    n = float(len(a))
    xs = [float(x) for x in a]
    ys = [float(y) for y in b]
    mx = sum(xs) / n
    my = sum(ys) / n
    varx = sum((x - mx) ** 2 for x in xs) / n
    vary = sum((y - my) ** 2 for y in ys) / n
    if varx < 16.0 or vary < 16.0:
        return raw
    try:
        # 二次多项式拟合 b ≈ c0 + c1*z + c2*z²（z 为零均值标准化亮度）：
        # 一次项覆盖增益/偏置，二次项覆盖自动曝光 gamma、高光截断与阴影压缩；
        # 仅全局单调亮度变换能被吸收，人物/物体位移仍留下局部残差。
        sa = math.sqrt(varx)
        zs = [(x - mx) / sa for x in xs]
        # 正态方程 3×3（z 均值≈0，保留通用求解避免近似误差）。
        s0 = n
        s1 = sum(zs)
        s2 = sum(z * z for z in zs)
        s3 = sum(z * z * z for z in zs)
        s4 = sum(z * z * z * z for z in zs)
        t0 = sum(ys)
        t1 = sum(z * y for z, y in zip(zs, ys))
        t2 = sum(z * z * y for z, y in zip(zs, ys))
        M = [[s0, s1, s2, t0], [s1, s2, s3, t1], [s2, s3, s4, t2]]
        # 高斯消元（3×3，主元过小回退原始帧差）
        for col in range(3):
            piv = max(range(col, 3), key=lambda r: abs(M[r][col]))
            if abs(M[piv][col]) < 1e-9:
                return raw
            M[col], M[piv] = M[piv], M[col]
            for r in range(col + 1, 3):
                k = M[r][col] / M[col][col]
                for cc in range(col, 4):
                    M[r][cc] -= k * M[col][cc]
        coef = [0.0, 0.0, 0.0]
        for r in (2, 1, 0):
            val = M[r][3] - sum(M[r][cc] * coef[cc] for cc in range(r + 1, 3))
            coef[r] = val / M[r][r]
        # 反向/近零增益说明不是正常开关灯而是画面性质变化，走原始帧差。
        if not all(math.isfinite(c) for c in coef) or coef[1] <= 0.05:
            return raw
        residual = sum(
            abs(y - (coef[0] + coef[1] * z + coef[2] * z * z))
            for z, y in zip(zs, ys)) / n
        return min(raw, residual)
    except Exception:  # noqa: BLE001 — 计算失败退回原始帧差（宁可多分析不漏检）
        return raw
