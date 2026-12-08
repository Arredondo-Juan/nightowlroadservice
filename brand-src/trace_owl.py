"""Traces the original owl artwork (brand-src/owl-original.jpg) into vector files.

Writes to brand-kit/owl/:
  owl-traced.svg        full artwork, 6 grey tones, transparent background
  owl-ink-dark.svg      one-colour separation: the dark ink (line art + shadows), for light garments
  owl-ink-light.svg     one-colour separation: the light ink (highlights), for dark garments
Run:  pip install vtracer pillow numpy && python3 brand-src/trace_owl.py
"""
import os, re
from collections import deque
import numpy as np
import vtracer
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'brand-kit', 'owl')
TMP = os.path.join(HERE, '.trace-tmp')
os.makedirs(TMP, exist_ok=True)
SCALE = 3
PAPER = 225  # grey of the paper the owl was drawn on

src = Image.open(os.path.join(HERE, 'owl-original.jpg')).convert('L')
big = src.resize((src.width * SCALE, src.height * SCALE), Image.LANCZOS)
raw = np.array(big).astype(np.int16)
sharp = np.array(big.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.int16)
soft = np.array(big.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2.5))).astype(np.int16)
H, W = raw.shape

# Background: paper-grey pixels connected to the border.
near = np.abs(np.array(big.filter(ImageFilter.MedianFilter(3))).astype(np.int16) - PAPER) <= 14
bg = np.zeros((H, W), bool)
q = deque((y, x) for x in range(W) for y in (0, H - 1) if near[y, x])
q.extend((y, x) for y in range(H) for x in (0, W - 1) if near[y, x])
for y, x in q: bg[y, x] = True
while q:
    y, x = q.popleft()
    for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= ny < H and 0 <= nx < W and near[ny, nx] and not bg[ny, nx]:
            bg[ny, nx] = True; q.append((ny, nx))

# Six tones: shading from the softened image, line art from the sharp one on top.
TH = [38, 80, 125, 168, 210]
t = np.select([soft < v for v in TH], list(range(5)), 5).astype(np.uint8)
t = np.array(Image.fromarray(t).filter(ImageFilter.ModeFilter(9)))
t[sharp < 70] = 0
# Firm up the outer outline: the original has a black contour, the paper fringe becomes part of it.
ring = np.array(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
t[ring & ~bg] = 0
tones = [0] + [int(np.median(soft[(t == k) & ~bg])) for k in range(1, 6)]
tones[5] = max(tones[5], 245)

ys, xs = np.where(~bg)
pad = 12
y0, y1, x0, x1 = ys.min() - pad, ys.max() + pad, xs.min() - pad, xs.max() + pad
t, bg = t[y0:y1, x0:x1], bg[y0:y1, x0:x1]
h, w = t.shape

def trace(rgba, name, **kw):
    p = os.path.join(TMP, name + '.png')
    Image.fromarray(rgba).save(p)
    cfg = vtracer.Config(hierarchical='stacked', mode='spline', filter_speckle=6, color_precision=8,
                         layer_difference=25, corner_threshold=60, length_threshold=4.0, max_iterations=10,
                         splice_threshold=45, path_precision=1, **kw)
    return cfg.convert_bytes(open(p, 'rb').read(), 'png')

def finish(svg, fills, title):
    keys = sorted(fills)
    def rep(m):
        v = int(m.group(1)[1:3], 16)
        return f'fill="{fills[min(keys, key=lambda k: abs(k - v))]}"'
    svg = re.sub(r'fill="(#[0-9A-Fa-f]{6})"', rep, svg)
    svg = re.sub(r'<\?xml[^>]*>\s*', '', svg)
    svg = re.sub(r'<!--.*?-->\s*', '', svg)
    svg = re.sub(r'<svg[^>]*>', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
                 f'<title>{title}</title>', svg, count=1)
    svg = re.sub(r' transform="translate\(0,0\)"', '', svg)
    return svg

# Full artwork
KEY = [0, 50, 100, 150, 200, 250]
rgba = np.zeros((h, w, 4), np.uint8)
for k, v in enumerate(KEY): rgba[t == k] = (v, v, v, 255)
rgba[bg] = 0
full = finish(trace(rgba, 'full'), {KEY[k]: '#%02x%02x%02x' % ((tones[k],) * 3) for k in range(6)},
              'Night Owl Roadside Assistance owl')
open(os.path.join(OUT, 'owl-traced.svg'), 'w').write(full)

# One-colour separations (black shape on transparent, recoloured later)
def separation(mask, name, title):
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[mask] = (0, 0, 0, 255)
    svg = trace(rgba, name)
    svg = finish(svg, {0: '#000000', 255: '#000000'}, title)
    open(os.path.join(OUT, name + '.svg'), 'w').write(svg)

separation((t <= 1) & ~bg, 'owl-ink-dark', 'Night Owl owl, dark ink')
edge = np.array(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))) > 0
separation((t >= 3) & ~edge, 'owl-ink-light', 'Night Owl owl, light ink')
for f in ('owl-traced', 'owl-ink-dark', 'owl-ink-light'):
    print(f, os.path.getsize(os.path.join(OUT, f + '.svg')) // 1024, 'KB')
print('size', w, h, 'tones', tones)
