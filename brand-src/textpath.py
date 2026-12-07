"""Convert text set in Bebas Neue into SVG path data (outlined text for print-ready logos)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

class Font:
    def __init__(self, path):
        self.f = TTFont(path)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f['head'].unitsPerEm

    def width(self, text, size, tracking=0):
        s = size / self.upm
        w = 0
        for i, ch in enumerate(text):
            g = self.cmap[ord(ch)]
            w += self.gs[g].width * s
            if i < len(text) - 1:
                w += tracking * size
        return w

    def path(self, text, size, x=0, y=0, tracking=0, anchor='start'):
        """Return path 'd' for text with baseline at y. anchor: start|middle|end."""
        tw = self.width(text, size, tracking)
        if anchor == 'middle':
            x -= tw / 2
        elif anchor == 'end':
            x -= tw
        s = size / self.upm
        out = []
        for ch in text:
            g = self.cmap[ord(ch)]
            pen = SVGPathPen(self.gs)
            tp = TransformPen(pen, (s, 0, 0, -s, x, y))
            self.gs[g].draw(tp)
            out.append(pen.getCommands())
            x += self.gs[g].width * s + tracking * size
        return ' '.join(o for o in out if o)

    def cap_height(self, size):
        return self.f['OS/2'].sCapHeight * size / self.upm

    def glyph_path(self, ch, size, x, y, angle_deg=0):
        """Single glyph, centered horizontally at x, baseline y, rotated about (x,y)."""
        import math
        s = size / self.upm
        g = self.cmap[ord(ch)]
        w = self.gs[g].width * s
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        # local: (u,v) font units -> (u*s - w/2, -v*s) then rotate then translate
        m = (s * ca, s * sa, s * sa, -s * ca, x + (-w/2) * ca, y + (-w/2) * sa)
        # careful: rotation of local point (lx, ly): X = lx*ca - ly*sa, Y = lx*sa + ly*ca
        # lx = u*s - w/2, ly = -v*s
        # X = u*s*ca + v*s*sa - w/2*ca ; Y = u*s*sa - v*s*ca - w/2*sa
        m = (s * ca, s * sa, s * sa, -s * ca, x - w/2 * ca, y - w/2 * sa)
        pen = SVGPathPen(self.gs)
        self.gs[g].draw(TransformPen(pen, m))
        return pen.getCommands(), w

    def arc_text(self, text, size, cx, cy, r, center_deg=-90, tracking=0.05, inside=False):
        """Text along a circle. center_deg: angle (deg, svg coords) where the text is centered.
        Top arc reads clockwise (inside=False). Bottom arc reads counter-clockwise (inside=True means
        baseline on the inner side, letters upright at bottom)."""
        import math
        total = self.width(text, size, tracking)
        sweep = total / r  # radians
        out = []
        s = size / self.upm
        if not inside:
            ang = math.radians(center_deg) - sweep / 2
            for ch in text:
                g = self.cmap[ord(ch)]
                w = self.gs[g].width * s
                mid = ang + (w / 2) / r
                px, py = cx + r * math.cos(mid), cy + r * math.sin(mid)
                d, _ = self.glyph_path(ch, size, px, py, math.degrees(mid) + 90)
                out.append(d)
                ang += (w + tracking * size) / r
        else:
            ang = math.radians(center_deg) + sweep / 2
            for ch in text:
                g = self.cmap[ord(ch)]
                w = self.gs[g].width * s
                mid = ang - (w / 2) / r
                px, py = cx + r * math.cos(mid), cy + r * math.sin(mid)
                d, _ = self.glyph_path(ch, size, px, py, math.degrees(mid) - 90)
                out.append(d)
                ang -= (w + tracking * size) / r
        return ' '.join(out)
