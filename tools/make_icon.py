"""Rasterise the site's brand mark (titration curve) to a 512x512 PNG with numpy only."""
import struct
import sys
import zlib

import numpy as np

N = 512
S = N / 32.0  # svg units -> px
out_path = sys.argv[1]

yy, xx = np.mgrid[0:N, 0:N].astype(np.float64) + 0.5
px, py = xx / S, yy / S  # pixel centres in svg units

def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])

img = np.zeros((N, N, 4))  # premultiplied RGBA

def over(color_rgb, coverage):
    """Composite a solid colour layer with per-pixel coverage (0..1) over img."""
    a = np.clip(coverage, 0, 1)[..., None]
    if color_rgb.ndim == 1:
        src = np.concatenate([color_rgb[None, None, :] * a, a], axis=-1)
    else:
        src = np.concatenate([color_rgb * a, a], axis=-1)
    img[:] = src + img * (1 - a)

# rounded rect x,y in [1,31], rx 9
cx = cy = 16.0
half = 15.0
r = 9.0
qx = np.abs(px - cx) - (half - r)
qy = np.abs(py - cy) - (half - r)
d_rect = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
d_rect_px = d_rect * S
over(hex2rgb('#faf8f3'), 0.5 - d_rect_px)
stroke_w = 1.0 * S
over(hex2rgb('#d4ccbc'), stroke_w / 2 + 0.5 - np.abs(d_rect_px))

# curve: M5.5 9.5 C12 9.5 13 9.6 16 16 S20 22.5 26.5 22.5
def cubic(p0, p1, p2, p3, n=300):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

P = lambda x, y: np.array([x, y], dtype=float)
seg1 = cubic(P(5.5, 9.5), P(12, 9.5), P(13, 9.6), P(16, 16))
seg2 = cubic(P(16, 16), P(19, 22.4), P(20, 22.5), P(26.5, 22.5))
pts = np.vstack([seg1, seg2[1:]])

dmin = np.full((N, N), np.inf)
for a, b in zip(pts[:-1], pts[1:]):
    ab = b - a
    L2 = ab @ ab
    t = np.clip(((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / L2, 0, 1)
    dx = px - (a[0] + t * ab[0])
    dy = py - (a[1] + t * ab[1])
    dmin = np.minimum(dmin, np.hypot(dx, dy))
curve_w = 2.8 * S
cov = curve_w / 2 + 0.5 - dmin * S
tgrad = np.clip((px - 5) / (27 - 5), 0, 1)[..., None]
grad = (1 - tgrad) * hex2rgb('#0f766e') + tgrad * hex2rgb('#be185d')
over(grad, cov)

# midpoint dot
d_dot = (np.hypot(px - 16, py - 16) - 2.3) * S
over(hex2rgb('#1b1f24'), 0.5 - d_dot)

# un-premultiply and write PNG
alpha = img[..., 3:4]
rgb = np.where(alpha > 0, img[..., :3] / np.maximum(alpha, 1e-9), 0)
rgba = np.concatenate([rgb, alpha], axis=-1)
data = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)

raw = b''.join(b'\x00' + data[y].tobytes() for y in range(N))

def chunk(tag, payload):
    c = struct.pack('>I', len(payload)) + tag + payload
    return c + struct.pack('>I', zlib.crc32(tag + payload) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(raw, 9))
png += chunk(b'IEND', b'')
open(out_path, 'wb').write(png)
print('wrote', out_path, len(png), 'bytes')
