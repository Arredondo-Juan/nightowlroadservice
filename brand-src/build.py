"""Generates the Night Owl logo files into ../brand-kit/logos/ and ../brand-kit/owl/ from the traced owl artwork.
Run after brand-src/trace_owl.py:  pip install fonttools && python3 brand-src/build.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textpath import Font

ROOT = os.path.dirname(HERE)
OWL_DIR = os.path.join(ROOT, 'brand-kit', 'owl')
LOGO_DIR = os.path.join(ROOT, 'brand-kit', 'logos')
os.makedirs(LOGO_DIR, exist_ok=True)
F = Font(os.path.join(ROOT, 'assets', 'fonts', 'BebasNeue-Regular.ttf'))

NAVY = '#0b1220'
INK = '#141c2e'
GOLD = '#f6a821'
MOON = '#e8ecf2'
MOON2 = '#d3d9e3'

import re

def load(name):
    s = open(os.path.join(OWL_DIR, name)).read()
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', s)
    inner = s[s.index('>', s.index('<svg')) + 1:s.rindex('</svg>')]
    inner = re.sub(r'<title>.*?</title>', '', inner)
    return int(vb.group(1)), int(vb.group(2)), inner

OW, OH, OWL = load('owl-traced.svg')
_, _, INK_DARK = load('owl-ink-dark.svg')
_, _, INK_LIGHT = load('owl-ink-light.svg')
HEAD = (929, 150, 800, 800)   # square crop around the owl's head, in artwork units

def owl_at(x, y, width, art=OWL, color=None, crop=None):
    vx, vy, vw, vh = crop or (0, 0, OW, OH)
    height = width * vh / vw
    if color:
        art = art.replace('fill="#000000"', f'fill="{color}"')
    return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" '
            f'viewBox="{vx} {vy} {vw} {vh}">{art}</svg>')

def owl_h(width):
    return width * OH / OW

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'  <title>{title}</title>\n{body}\n</svg>\n')

def write(name, content):
    with open(os.path.join(OWL_DIR if name.startswith('owl') else LOGO_DIR, name), 'w') as f:
        f.write(content)
    print('wrote', name, len(content) // 1024, 'KB')

def tm(text, size, x, baseline, tracking, anchor, color):
    """Small TM mark at the top right of a wordmark."""
    w = F.width(text, size, tracking)
    end = x + (w / 2 if anchor == 'middle' else w)
    t = size * 0.17
    y = baseline - size * 0.70 + t * 0.70
    return f'<path d="{F.path("TM", t, end + size * 0.045, y, 0.04)}" fill="{color}"/>'

# ---------- 1. Icon: the owl in front of a gold moon, on midnight ----------
def mark(bg=True):
    W = 1000
    b = f'<circle cx="500" cy="500" r="500" fill="{NAVY}"/>' if bg else ''
    ow = 900 if bg else 1000
    return b + f'<circle cx="500" cy="470" r="300" fill="{GOLD}"/>' + owl_at(500 - ow / 2, 500 - owl_h(ow) / 2 + 10, ow)
write('owl-mark.svg', svg(1000, 1000, mark(), 'Night Owl Roadside Assistance'))
write('owl-moon.svg', svg(1000, 1000, mark(bg=False), 'Night Owl Roadside Assistance'))

# Favicon / small icon: the head only, on the gold moon
def head_icon():
    return (f'<defs><clipPath id="moon"><circle cx="500" cy="500" r="470"/></clipPath></defs>'
            f'<circle cx="500" cy="500" r="500" fill="{NAVY}"/><circle cx="500" cy="500" r="470" fill="{GOLD}"/>'
            f'<g clip-path="url(#moon)">' + owl_at(40, 60, 920, crop=HEAD) + '</g>')
write('owl-head.svg', svg(1000, 1000, head_icon(), 'Night Owl'))

# ---------- 2. Round badge (shirts, hats, stickers) ----------
def badge(text_color=GOLD, ring=GOLD, bg=NAVY):
    W = 600; c = 300
    body = f'<circle cx="{c}" cy="{c}" r="296" fill="{bg}"/>'
    body += f'<circle cx="{c}" cy="{c}" r="282" fill="none" stroke="{ring}" stroke-width="6"/>'
    top = F.arc_text('NIGHT OWL', 80, c, c, 218, -90, 0.05)
    bot = F.arc_text('ROADSIDE ASSISTANCE', 46, c, c, 262, 90, 0.06, inside=True)
    body += f'<path d="{top}" fill="{text_color}"/><path d="{bot}" fill="{text_color}"/>'
    for x in (c - 238, c + 238):
        body += f'<path transform="translate({x} {c+4})" d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4 Z" fill="{ring}"/>'
    body += f'<circle cx="{c}" cy="{c}" r="150" fill="{GOLD}"/>'
    ow = 430
    body += owl_at(c - ow / 2, c - owl_h(ow) / 2 + 8, ow)
    body += f'<path d="{F.path("TM", 22, 556, 596, 0.04)}" fill="{text_color}"/>'
    return svg(W, W, body, 'Night Owl Roadside Assistance badge')
write('badge.svg', badge())

# ---------- 3. Horizontal logo (website header, invoices, truck) ----------
def horizontal(on_dark=True):
    word = MOON if on_dark else NAVY
    ow = 330; oh = owl_h(ow)
    tx = ow + 30
    w1 = max(F.width("NIGHT OWL", 150, 0.02), F.width("ROADSIDE ASSISTANCE", 52, 0.105))
    W, H = int(tx + max(w1, F.width("NIGHT OWL", 150, 0.02) + 48) + 16), 240
    body = f'<circle cx="{ow/2}" cy="{H/2}" r="{oh*0.42:.1f}" fill="{GOLD}"/>' + owl_at(0, (H - oh) / 2, ow)
    body += f'<path d="{F.path("NIGHT OWL", 150, tx, 150, 0.02)}" fill="{word}"/>'
    body += tm("NIGHT OWL", 150, tx, 150, 0.02, 'start', word)
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, tx + 2, 210, 0.105)}" fill="{GOLD}"/>'
    return svg(W, H, body, 'Night Owl Roadside Assistance')
write('logo-horizontal-dark-bg.svg', horizontal(True))
write('logo-horizontal-light-bg.svg', horizontal(False))

# ---------- 4. Stacked logo (shirt front / back) ----------
def stacked(on_dark=True):
    word = MOON if on_dark else NAVY
    W = 700; ow = 680; oh = owl_h(ow)
    H = int(oh + 200)
    body = f'<circle cx="{W/2}" cy="{oh/2}" r="{oh*0.4:.1f}" fill="{GOLD}"/>' + owl_at((W - ow) / 2, 0, ow)
    body += f'<path d="{F.path("NIGHT OWL", 170, W/2, oh + 130, 0.02, "middle")}" fill="{word}"/>'
    body += tm("NIGHT OWL", 170, W/2, oh + 130, 0.02, 'middle', word)
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, W/2, oh + 192, 0.12, "middle")}" fill="{GOLD}"/>'
    return svg(W, H, body, 'Night Owl Roadside Assistance')
write('logo-stacked-dark-bg.svg', stacked(True))
write('logo-stacked-light-bg.svg', stacked(False))

# ---------- 5. One-color versions (screen print, embroidery, vinyl) ----------
# Light garments print the dark ink; dark garments print the light ink.
def one_color(color, name, art):
    W = 700; ow = 680; oh = owl_h(ow)
    H = int(oh + 200)
    body = owl_at((W - ow) / 2, 0, ow, art=art, color=color)
    body += f'<path d="{F.path("NIGHT OWL", 170, W/2, oh + 130, 0.02, "middle")}" fill="{color}"/>'
    body += tm("NIGHT OWL", 170, W/2, oh + 130, 0.02, 'middle', color)
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, W/2, oh + 192, 0.12, "middle")}" fill="{color}"/>'
    write(name, svg(W, H, body, 'Night Owl Roadside Assistance (one color)'))
one_color('#ffffff', 'logo-1color-white.svg', INK_LIGHT)
one_color(GOLD, 'logo-1color-gold.svg', INK_LIGHT)
one_color('#000000', 'logo-1color-black.svg', INK_DARK)
