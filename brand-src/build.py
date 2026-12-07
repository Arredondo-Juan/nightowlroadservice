"""Generates all Night Owl logo files into ../assets/brand/.
Run:  pip install fonttools && python3 brand-src/build.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textpath import Font

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'brand')
os.makedirs(OUT, exist_ok=True)
F = Font(os.path.join(ROOT, 'assets', 'fonts', 'BebasNeue-Regular.ttf'))

NAVY = '#0b1220'
INK = '#141c2e'
GOLD = '#f6a821'
MOON = '#e8ecf2'
MOON2 = '#c9d0db'

def owl(fill=INK, face=MOON, accent=GOLD, line=None, edge=None):
    """Owl in flight, drawn in a 200x200 box centered on x=100.
    fill = body color, face = facial disc, accent = eyes/beak/talons,
    line = feather separation lines, edge = outline around the silhouette (None = no outline)."""
    line = line or face
    def feather(x, y, ang, L, w):
        d = (f"M0 {-w*0.55:.1f} C{L*0.35:.1f} {-w:.1f} {L*0.8:.1f} {-w:.1f} {L-w*0.4:.1f} {-w*0.55:.1f} "
             f"Q{L:.1f} {-w*0.2:.1f} {L+w*0.3:.1f} {w*0.35:.1f} Q{L-w*0.2:.1f} {w*0.7:.1f} {L-w*0.6:.1f} {w*0.6:.1f} C{L*0.8:.1f} {w:.1f} {L*0.35:.1f} {w:.1f} 0 {w*0.55:.1f} Z")
        return f'<path transform="translate({x} {y}) rotate({ang})" d="{d}"/>'
    # primaries (long), fanned from shoulder; drawn top -> bottom so lower ones overlap
    prim = [(212, 82, 9), (202, 80, 9), (192, 76, 9), (182, 70, 9), (172, 62, 9), (162, 54, 9), (152, 44, 9)]
    cov = [(205, 46, 11), (190, 44, 11), (175, 40, 11), (160, 34, 10)]
    wing = ''.join(feather(84, 100, a, L, w) for a, L, w in prim)
    wing += ''.join(feather(84, 100, a, L, w) for a, L, w in cov)
    wing_g = f'<g fill="{fill}" stroke="{line}" stroke-width="2" stroke-linejoin="round">{wing}</g>'
    mirror = 'transform="translate(200 0) scale(-1 1)"'
    body = "M74 96 C70 120 76 140 88 152 L94 166 L100 158 L106 166 L112 152 C124 140 130 120 126 96 Z"
    head = ("M70 92 C68 80 70 70 74 62 L66 40 L86 58 C95 55 105 55 114 58 L134 40 L126 62 "
            "C130 70 132 80 130 92 C126 106 114 112 100 112 C86 112 74 106 70 92 Z")
    outline = ''
    if edge:
        outline = (f'<g fill="{edge}" stroke="{edge}" stroke-width="7" stroke-linejoin="round">'
                   f'<g>{wing}</g><g {mirror}>{wing}</g><path d="{body}"/><path d="{head}"/></g>')
    return f'''
  <g class="owl">
    {outline}
    {wing_g}
    <g {mirror}>{wing_g}</g>
    <path d="{body}" fill="{fill}"/>
    <path d="{head}" fill="{fill}"/>
    <path d="M100 78 C94 70 78 68 76 80 C74 92 84 102 100 106 C116 102 126 92 124 80 C122 68 106 70 100 78 Z" fill="{face}"/>
    <circle cx="88" cy="84" r="8.5" fill="{accent}"/>
    <circle cx="112" cy="84" r="8.5" fill="{accent}"/>
    <circle cx="88" cy="85" r="4.2" fill="{fill}"/>
    <circle cx="112" cy="85" r="4.2" fill="{fill}"/>
    <path d="M74 72 L100 84 L126 72 L126 78 L100 90 L74 78 Z" fill="{fill}"/>
    <path d="M100 88 L95 95 L100 104 L105 95 Z" fill="{accent}"/>
    <path d="M90 120 L95 124 L100 120 L105 124 L110 120 M86 130 L93 135 L100 130 L107 135 L114 130 M90 141 L95 145 L100 141 L105 145 L110 141"
          fill="none" stroke="{line}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>
    <path d="M86 150 l-4 9 M90 151 l-1 10 M94 150 l2 9 M114 150 l4 9 M110 151 l1 10 M106 150 l-2 9"
          stroke="{accent}" stroke-width="2.6" stroke-linecap="round"/>
  </g>'''

def moon(cx, cy, r, fill=MOON, crater=MOON2, opacity=1):
    k = r / 70
    craters = [(-28, -22, 13), (20, -34, 8), (30, 8, 16), (-16, 26, 9), (-38, 10, 6), (6, 40, 6), (40, -12, 5)]
    c = ''.join(f'<circle cx="{cx+dx*k:.1f}" cy="{cy+dy*k:.1f}" r="{rr*k:.1f}" fill="{crater}"/>' for dx, dy, rr in craters)
    return f'<g opacity="{opacity}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>{c}</g>'

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'  <title>{title}</title>\n{body}\n</svg>\n')

def write(name, content):
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(content)
    print('wrote', name)

# ---------- 1. Icon / mark: owl over the moon (square) ----------
def mark(bg=True):
    b = f'<circle cx="100" cy="100" r="100" fill="{NAVY}"/>' if bg else ''
    return b + moon(100, 96, 64) + owl(edge=MOON)
write('owl-mark.svg', svg(200, 200, mark(), 'Night Owl Roadside Assistance'))
write('favicon.svg', svg(200, 200, mark(), 'Night Owl'))
write('owl-moon.svg', svg(200, 200, mark(bg=False), 'Night Owl Roadside Assistance'))

# ---------- 2. Round badge (shirts, hats, stickers) ----------
def badge(text_color=GOLD, ring=GOLD, bg=NAVY):
    W = 600; c = 300
    body = f'<circle cx="{c}" cy="{c}" r="296" fill="{bg}"/>'
    body += f'<circle cx="{c}" cy="{c}" r="282" fill="none" stroke="{ring}" stroke-width="6"/>'
    body += f'<circle cx="{c}" cy="{c}" r="196" fill="none" stroke="{ring}" stroke-width="3"/>'
    top = F.arc_text('NIGHT OWL', 80, c, c, 218, -90, 0.05)
    bot = F.arc_text('ROADSIDE ASSISTANCE', 46, c, c, 262, 90, 0.06, inside=True)
    body += f'<path d="{top}" fill="{text_color}"/><path d="{bot}" fill="{text_color}"/>'
    # stars on the sides
    for x in (c - 238, c + 238):
        body += f'<path transform="translate({x} {c+4})" d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4 Z" fill="{ring}"/>'
    body += f'<g transform="translate({c-190} {c-182}) scale(1.9)">{moon(100, 96, 64)}{owl(edge=MOON)}</g>'
    return svg(W, W, body, 'Night Owl Roadside Assistance badge')
write('badge.svg', badge())

# ---------- 3. Horizontal logo (website header, invoices, truck) ----------
def horizontal(on_dark=True):
    word = MOON if on_dark else NAVY
    w1 = max(F.width("NIGHT OWL", 150, 0.02), F.width("ROADSIDE ASSISTANCE", 52, 0.105))
    W, H = int(234 + w1 + 16), 240
    body = f'<g transform="translate(10 20)">{moon(100, 96, 64)}{owl(edge=MOON if on_dark else None)}</g>'
    body += f'<path d="{F.path("NIGHT OWL", 150, 232, 150, 0.02)}" fill="{word}"/>'
    w1 = F.width("NIGHT OWL", 150, 0.02)
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, 234, 210, 0.105)}" fill="{GOLD}"/>'
    return svg(W, H, body, 'Night Owl Roadside Assistance')
write('logo-horizontal-dark-bg.svg', horizontal(True))
write('logo-horizontal-light-bg.svg', horizontal(False))

# ---------- 4. Stacked logo (shirt front / back) ----------
def stacked(on_dark=True):
    word = MOON if on_dark else NAVY
    W, H = 600, 640
    body = f'<g transform="translate(120 0) scale(1.8)">{moon(100, 96, 64)}{owl(edge=MOON if on_dark else None)}</g>'
    body += f'<path d="{F.path("NIGHT OWL", 170, 300, 520, 0.02, "middle")}" fill="{word}"/>'
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, 300, 590, 0.12, "middle")}" fill="{GOLD}"/>'
    return svg(W, H, body, 'Night Owl Roadside Assistance')
write('logo-stacked-dark-bg.svg', stacked(True))
write('logo-stacked-light-bg.svg', stacked(False))

# ---------- 5. One-color versions (embroidery / screen print / vinyl) ----------
def one_color(color, name):
    # owl knocked out of a solid moon disc: owl drawn in bg-less style with transparent details
    W, H = 600, 640
    m = '<mask id="m"><rect width="200" height="200" fill="#fff"/>' + owl(fill='#000', face='#fff', accent='#fff', line='#fff') + '</mask>'
    o = owl(fill=color, face='#000', accent='#000', line='#000')
    # Owl body in color; cut-out details via mask so it prints as a single ink
    om = ('<mask id="o"><rect width="200" height="200" fill="#000"/>' +
          owl(fill='#fff', face='#000', accent='#000', line='#000') + '</mask>')
    ring = f'<circle cx="100" cy="96" r="64" fill="none" stroke="{color}" stroke-width="4"/>'
    body = (f'<defs>{om}</defs><g transform="translate(120 0) scale(1.8)">{ring}'
            f'<rect width="200" height="200" fill="{color}" mask="url(#o)"/></g>')
    body += f'<path d="{F.path("NIGHT OWL", 170, 300, 520, 0.02, "middle")}" fill="{color}"/>'
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, 300, 590, 0.12, "middle")}" fill="{color}"/>'
    write(name, svg(W, H, body, 'Night Owl Roadside Assistance (one color)'))
one_color('#ffffff', 'logo-1color-white.svg')
one_color('#000000', 'logo-1color-black.svg')
one_color(GOLD, 'logo-1color-gold.svg')
