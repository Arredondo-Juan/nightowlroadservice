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
MOON2 = '#d3d9e3'

def feather(x, y, ang, L, w):
    d = (f"M0 {-w*0.5:.1f} C{L*0.35:.1f} {-w:.1f} {L*0.75:.1f} {-w:.1f} {L-w*0.5:.1f} {-w*0.7:.1f} "
         f"Q{L:.1f} {-w*0.55:.1f} {L+w*0.15:.1f} {-w*0.1:.1f} "
         f"Q{L-w*0.1:.1f} {w*0.55:.1f} {L-w*0.9:.1f} {w*0.55:.1f} "
         f"C{L*0.7:.1f} {w*0.8:.1f} {L*0.3:.1f} {w*0.8:.1f} 0 {w*0.5:.1f} Z")
    return f'<path transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})" d="{d}"/>'

def owl(fill=INK, face=MOON, accent=GOLD, line=None, edge=None, hi='#ffffff'):
    line = line or face
    # primaries: roots along the arm, fanning out
    prim = []
    n = 7
    for i in range(n):
        t = i/(n-1)
        ang = 204 - t*58          # 204 (up-left) -> 146 (down-left)
        L = 74 - t*36
        rx = 74 - t*6; ry = 94 + t*16
        prim.append(feather(rx, ry, ang, L, 8.5))
    # coverts: a solid shoulder mass with a scalloped trailing edge
    covert = ("M86 90 C74 80 58 70 36 64 C34 70 36 76 40 80 "
              "C46 84 48 90 46 96 C52 96 56 100 56 106 C62 104 66 108 66 114 "
              "C72 112 76 116 78 122 L86 118 Z")
    cov_lines = "M44 80 C56 84 70 92 82 100 M52 98 C62 100 72 106 80 112"
    wing = ''.join(prim)
    mir = 'transform="translate(200 0) scale(-1 1)"'
    body = "M74 98 C68 122 74 144 90 154 L100 160 L110 154 C126 144 132 122 126 98 Z"
    tail = "M89 150 L84 172 L93 167 L100 175 L107 167 L116 172 L111 150 Z"
    head = "M68 90 C66 72 78 60 100 60 C122 60 134 72 132 90 C130 106 116 114 100 114 C84 114 70 106 68 90 Z"
    tuft = "M76 70 C72 60 66 52 58 44 C64 44 69 46 73 49 C72 44 70 39 67 34 C78 41 86 51 92 62 Z"
    disc = "M100 77 C92 66 74 66 73 82 C72 97 88 107 100 110 C112 107 128 97 127 82 C126 66 108 66 100 77 Z"
    sil = f'<path d="{body}"/><path d="{tail}"/><path d="{head}"/><path d="{tuft}"/><path d="{tuft}" {mir}/>'
    wing_all = f'{wing}<path d="{covert}"/>'
    outline = ''
    if edge:
        outline = (f'<g fill="{edge}" stroke="{edge}" stroke-width="7" stroke-linejoin="round">'
                   f'<g>{wing_all}</g><g {mir}>{wing_all}</g>{sil}</g>')
    wing_g = (f'<g fill="{fill}" stroke="{line}" stroke-width="1.8" stroke-linejoin="round">{wing}</g>'
              f'<path d="{covert}" fill="{fill}" stroke="{line}" stroke-width="1.8" stroke-linejoin="round"/>')
    # chest scallops
    sc = ''
    for row, (y, xs) in enumerate([(122, [86, 94, 102, 110]), (131, [90, 98, 106]), (140, [86, 94, 102, 110]), (149, [94, 102])]):
        for x in xs:
            sc += f'M{x-1} {y} a4.5 4.5 0 0 0 9 0 '
    claws = ''
    for cx, d in ((90, 1), (110, -1)):
        for dx in (-4, 0, 4):
            bx = cx + dx
            claws += f'M{bx} 150 C{bx - d*1.5} 155 {bx - d*1} 159 {bx + d*2.5} 162 '
    return f'''
  <g class="owl">
    {outline}
    {wing_g}
    <g {mir}>{wing_g}</g>
    <path d="{tail}" fill="{fill}" stroke="{line}" stroke-width="1.8" stroke-linejoin="round"/>
    <path d="{body}" fill="{fill}"/>
    <path d="{tuft}" fill="{fill}"/><path d="{tuft}" fill="{fill}" {mir}/>
    <path d="{head}" fill="{fill}"/>
    <path d="{disc}" fill="{face}"/>
    <circle cx="88" cy="85" r="9" fill="{accent}"/>
    <circle cx="112" cy="85" r="9" fill="{accent}"/>
    <circle cx="88.5" cy="86" r="4.6" fill="{fill}"/>
    <circle cx="111.5" cy="86" r="4.6" fill="{fill}"/>
    <circle cx="86.6" cy="84.2" r="1.5" fill="{hi}"/>
    <circle cx="109.6" cy="84.2" r="1.5" fill="{hi}"/>
    <path d="M72 72 L100 85 L128 72 L128 78.5 L100 91.5 L72 78.5 Z" fill="{fill}"/>
    <path d="M100 89 L95 96 L100 105 L105 96 Z" fill="{accent}"/>
    <path d="{sc}" fill="none" stroke="{line}" stroke-width="1.9" stroke-linecap="round" opacity=".8"/>
    <path d="{claws}" fill="none" stroke="{accent}" stroke-width="2.8" stroke-linecap="round"/>
  </g>'''

def moon(cx, cy, r, fill=MOON, crater=MOON2):
    k = r/70
    cr = [(30, 8, 13), (40, -14, 5), (-44, -8, 6)]
    c = ''.join(f'<circle cx="{cx+dx*k:.1f}" cy="{cy+dy*k:.1f}" r="{rr*k:.1f}" fill="{crater}"/>' for dx, dy, rr in cr)
    return f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>{c}</g>'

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
    art = moon(100, 96, 64) + owl(edge=MOON)
    if bg:  # keep wing tips inside the round icon
        art = f'<g transform="translate(100 104) scale(.88) translate(-100 -104)">{art}</g>'
    return b + art
write('owl-mark.svg', svg(200, 200, mark(), 'Night Owl Roadside Assistance'))
write('favicon.svg', svg(200, 200, mark(), 'Night Owl'))
write('owl.svg', svg(200, 200, owl(edge=MOON), 'Night Owl'))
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
    # Owl body in color; cut-out details via mask so it prints as a single ink
    om = ('<mask id="o"><rect width="200" height="200" fill="#000"/>' +
          owl(fill='#fff', face='#000', accent='#000', line='#000', hi='#000') + '</mask>')
    ring = f'<circle cx="100" cy="96" r="64" fill="none" stroke="{color}" stroke-width="4"/>'
    body = (f'<defs>{om}</defs><g transform="translate(120 0) scale(1.8)">{ring}'
            f'<rect width="200" height="200" fill="{color}" mask="url(#o)"/></g>')
    body += f'<path d="{F.path("NIGHT OWL", 170, 300, 520, 0.02, "middle")}" fill="{color}"/>'
    body += f'<path d="{F.path("ROADSIDE ASSISTANCE", 52, 300, 590, 0.12, "middle")}" fill="{color}"/>'
    write(name, svg(W, H, body, 'Night Owl Roadside Assistance (one color)'))
one_color('#ffffff', 'logo-1color-white.svg')
one_color('#000000', 'logo-1color-black.svg')
one_color(GOLD, 'logo-1color-gold.svg')
