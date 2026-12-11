"""Reference resampler for pixmill's s4 checks (box / triangle / Lanczos3, linear light). numpy only.

Conventions (the truth outputs in truth/s4_ref/ use exactly these):
- input 8-bit sRGB (gray, gray+alpha, RGB, RGBA); decode with the exact sRGB EOTF to float64 linear light;
  alpha is linear coverage and colour is PREMULTIPLIED by alpha before filtering, divided out after (alpha 0 -> 0);
- separable: horizontal pass first, then vertical, float64 throughout;
- output pixel i maps to source centre c = (i + 0.5) * s - 0.5 with s = in/out; filter support is scaled by max(s, 1);
  taps j = floor(c - R) .. ceil(c + R), weights f((j - c) / max(s, 1)) normalised to sum 1, edge pixels replicated;
- filters: box f(x) = 1 for -0.5 <= x < 0.5 (R = 0.5); triangle f(x) = max(0, 1 - |x|) (R = 1);
  lanczos3 f(x) = sinc(x) sinc(x / 3) for |x| < 3 (R = 3);
- result clipped to [0, 1] in linear light, sRGB-encoded, rounded half up to 8 bits: floor(v * 255 + 0.5);
- output size = fit-inside (scale = min(box/w, box/h, 1), round half up, never upscale) unless given explicitly.

CLI: <python> -I ref_resample.py IN.png OUT.png --box 300 --filter lanczos3   (or --size WxH)
"""
import math
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # single-threaded BLAS: bit-reproducible sums
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

R = {"box": 0.5, "triangle": 1.0, "lanczos3": 3.0}


def srgb_to_lin(u8):
    v = np.asarray(u8, np.float64) / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def lin_to_srgb8(x):
    x = np.clip(x, 0.0, 1.0)
    v = np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)
    return np.floor(v * 255.0 + 0.5).astype(np.uint8)


def _f(name, x):
    if name == "box":
        return ((x >= -0.5) & (x < 0.5)).astype(np.float64)
    if name == "triangle":
        return np.maximum(0.0, 1.0 - np.abs(x))
    if name == "lanczos3":
        out = np.sinc(x) * np.sinc(x / 3.0)
        return np.where(np.abs(x) < 3.0, out, 0.0)
    raise ValueError(name)


def weights(n_in, n_out, name):
    s = n_in / n_out
    sc = max(s, 1.0)
    rad = R[name] * sc
    W = np.zeros((n_out, n_in))
    for i in range(n_out):
        c = (i + 0.5) * s - 0.5
        j = np.arange(math.floor(c - rad), math.ceil(c + rad) + 1)
        w = _f(name, (j - c) / sc)
        jj = np.clip(j, 0, n_in - 1)
        tot = w.sum()
        if tot == 0:
            w = np.zeros_like(w); w[np.argmin(np.abs(j - c))] = 1.0; tot = 1.0
        np.add.at(W[i], jj, w / tot)
    return W


def fit_inside(w, h, box):
    s = min(box / w, box / h, 1.0)
    return max(1, int(math.floor(w * s + 0.5))), max(1, int(math.floor(h * s + 0.5)))


def resample(arr, out_w, out_h, name):
    """arr: (h, w) or (h, w, c) uint8 sRGB; c in 1..4 (2/4 = with alpha). Returns uint8 of shape (out_h, out_w[, c])."""
    a = np.asarray(arr)
    squeeze = a.ndim == 2
    if squeeze:
        a = a[:, :, None]
    h, w, c = a.shape
    has_alpha = c in (2, 4)
    col = srgb_to_lin(a[..., : c - 1 if has_alpha else c])
    if has_alpha:
        al = a[..., -1:].astype(np.float64) / 255.0
        col = col * al
        x = np.concatenate([col, al], -1)
    else:
        x = col
    Wh = weights(w, out_w, name)
    Wv = weights(h, out_h, name)
    hh_, ww_, cc_ = x.shape
    x = (x.transpose(0, 2, 1).reshape(-1, ww_) @ Wh.T).reshape(hh_, cc_, out_w).transpose(0, 2, 1)
    x = (Wv @ x.reshape(hh_, -1)).reshape(out_h, out_w, cc_)
    if has_alpha:
        al = np.clip(x[..., -1:], 0.0, 1.0)
        colr = np.where(al > 0, x[..., :-1] / np.where(al > 0, al, 1.0), 0.0)
        out = np.concatenate([lin_to_srgb8(colr), np.floor(al * 255.0 + 0.5).astype(np.uint8)], -1)
    else:
        out = lin_to_srgb8(x)
    return out[..., 0] if squeeze else out


def flatten(arr, bg=(255, 255, 255)):
    """Composite RGBA (or LA) over an sRGB background colour in linear light; returns RGB/L uint8."""
    a = np.asarray(arr)
    al = a[..., -1:].astype(np.float64) / 255.0
    col = srgb_to_lin(a[..., :-1])
    b = srgb_to_lin(np.array(bg[: a.shape[-1] - 1], np.uint8))
    return lin_to_srgb8(col * al + b * (1.0 - al))


if __name__ == "__main__":
    import argparse

    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--filter", default="lanczos3", choices=sorted(R))
    ap.add_argument("--box", type=int)
    ap.add_argument("--size")
    a = ap.parse_args()
    arr = np.asarray(Image.open(a.inp))
    hh, ww = arr.shape[:2]
    ow, oh = map(int, a.size.split("x")) if a.size else fit_inside(ww, hh, a.box)
    Image.fromarray(resample(arr, ow, oh, a.filter)).save(a.out)
