"""Paper and accent backgrounds of the Sky look: soft drifting colour blobs (white / ice for paper, electric blue for
accent), computed at a tenth of the size and scaled up (cheap and smooth)."""
import math
import functools
import numpy as np
import cv2


def _rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], np.float32) / 255.0


@functools.lru_cache(maxsize=8)
def _grid(lw, lh):
    y, x = np.mgrid[0:lh, 0:lw].astype(np.float32)
    return x / lw, y / lh * (lh / lw)


def blobs(W, H, t, bg, b1, b2, seed=0, energy=1.0):
    lw, lh = max(16, W // 10), max(16, H // 10)
    X, Y = _grid(lw, lh)
    asp = H / W
    img = np.ones((lh, lw, 3), np.float32) * _rgb(bg)
    rng = np.random.default_rng(seed)
    for i in range(4):
        cx0, cy0, r = rng.uniform(.1, .9), rng.uniform(.1, .9) * asp, rng.uniform(.22, .42)
        fx, fy, ph, s = rng.uniform(.05, .12), rng.uniform(.04, .1), rng.uniform(0, 6.28), rng.uniform(.55, .95)
        col = _rgb(b1 if i % 2 == 0 else b2)
        cx = cx0 + .12 * energy * math.sin(t * fx * 6.28 + ph)
        cy = cy0 + .10 * energy * math.cos(t * fy * 6.28 + ph * 1.3) * asp
        a = (np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (r * r) * 1.6) * s)[..., None]
        img = img * (1 - a) + col * a
    img = cv2.resize(np.clip(img * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    return img


def paper(W, H, t, seed=7):
    return blobs(W, H, t, '#FFFFFF', '#F4F9FF', '#E9F3FF', seed)


def accent(W, H, t, seed=5):
    return blobs(W, H, t, '#1951FC', '#3781FC', '#0B2CB1', seed)
