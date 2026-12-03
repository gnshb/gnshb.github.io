"""Draws the tree that runs down the right of every page, in the spirit of
Enid Blyton's Faraway Tree. Original drawings; the hand-sketch look comes from
seeded random wobble, so the output is the same every run.

Everything is drawn twice, in night colours and in day colours, into
static/images/tree/night/ and static/images/tree/day/:
  top.svg     the ladder and the canopy (the sky itself is in the page)
  bark.svg    bare trunk, repeated behind everything for as long as the page is
  NN-name.svg trunk sections, one per resident, shown top to bottom in name
              order; the page shows as many whole ones as fit
  roots.svg   the foot of the tree

A few Seinfeld details are tucked in: a puffy shirt on the washing line, a
marble rye on a fishing line, a falling Junior Mint, a Vandelay Industries
sign and a Festivus pole.

Run from the site folder:  python3 tools/draw-tree.py
"""
import math, os, random, subprocess, sys

THEME = os.environ.get('TREE_THEME')
if not THEME:                       # draw both sets, identical apart from colour
    for theme in ('night', 'day'):
        subprocess.run([sys.executable, __file__], env=dict(os.environ, TREE_THEME=theme), check=True)
    sys.exit()

R = random.Random(11)
if THEME == 'night':                # slightly muted, so the tree sits back from the text
    LINE, DIM, TRUNK, HOLE, BAR = '#a9afb5', '#4b525a', '#17191d', '#0b0d0f', '#17191d'
    G1, G2, G3, LEAF = '#6a9a74', '#86ab8c', '#7aa697', .34
    GLOW, RED, BLUE, TAN, PINK, SKIN = '#d6b25e', '#bf675f', '#5c9db2', '#ad906a', '#c99aa6', '#d8b99a'
    CLOUD, CLOUD_FILL, CLOUD2, CLOUD2_FILL = '#c6cbd0', '#2c3138', '#8a9199', '#23272d'
else:
    LINE, DIM, TRUNK, HOLE, BAR = '#6a625a', '#b9aa98', '#e4d8c8', '#3d362f', '#8a6f3c'
    G1, G2, G3, LEAF = '#4f8f5c', '#6fa276', '#5a9a82', .42
    GLOW, RED, BLUE, TAN, PINK, SKIN = '#e0aa35', '#c9574d', '#3f93ad', '#9a7648', '#d07f95', '#dcb694'
    CLOUD, CLOUD_FILL, CLOUD2, CLOUD2_FILL = '#aab4bd', '#ffffff', '#c0c8cf', '#f4f7f9'
W, XL, XR = 260, 102, 158          # drawing width; trunk edges where sections meet
OUT = 'static/images/tree/%s/' % THEME


def f(v): return ('%.1f' % v).rstrip('0').rstrip('.')
def jit(a): return R.uniform(-a, a)

def smooth(pts, close=False):
    n = len(pts); d = 'M%s %s' % (f(pts[0][0]), f(pts[0][1]))
    def P(i): return pts[i % n] if close else pts[max(0, min(n - 1, i))]
    for i in range(n if close else n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += 'C%s %s %s %s %s %s' % tuple(f(v) for v in (*c1, *c2, *p2))
    return d + ('Z' if close else '')

def path(d, stroke=LINE, fill='none', sw=2, extra=''):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" %s/>' % (d, fill, stroke, sw, extra)
def line(pts, j=1.2, **k):
    pts = [pts[0]] + [(x + jit(j), y + jit(j)) for x, y in pts[1:-1]] + [pts[-1]]
    return path(smooth(pts), **k)
def circ(x, y, r, fill, stroke=LINE, sw=1.5):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (f(x), f(y), f(r), fill, stroke, sw)
def ell(x, y, rx, ry, fill, stroke=LINE, sw=1.5, rot=0, op=1):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s" transform="rotate(%s %s %s)"/>' % (f(x), f(y), f(rx), f(ry), fill, op, stroke, sw, rot, f(x), f(y))
def dot(x, y, r=1, c=HOLE): return circ(x, y, r, c, stroke='none')

def scallop(cx, cy, r, colour=G1, fill=None, fill_op=LEAF, sw=1.7, squash=1.0, n=None, marks=True):
    """A bumpy blob: a clump of leaves, or a cloud."""
    n = n or max(6, int(r / 4.2)); a0 = R.uniform(0, 6.28)
    pts = [(cx + r * math.cos(a0 + i * 2 * math.pi / n) * (1 + jit(.06)),
            cy + squash * r * math.sin(a0 + i * 2 * math.pi / n) * (1 + jit(.06))) for i in range(n)]
    d = 'M%s %s' % (f(pts[0][0]), f(pts[0][1]))
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        k = 0.42 + jit(.08)
        d += 'Q%s %s %s %s' % (f(mx + (mx - cx) * k), f(my + (my - cy) * k), f(b[0]), f(b[1]))
    out = '<path d="%sZ" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s"/>' % (d, fill or colour, fill_op, colour, sw)
    if marks:                       # a few little leaf strokes so a clump doesn't look hollow
        for _ in range(max(2, int(r / 6))):
            x, y, a = cx + jit(r * .55), cy + jit(r * .5), R.choice((-1, 1))
            out += path('M%s %sq%s %s %s 0' % (f(x - 3), f(y), 3, f(-3.2 * a), 6), stroke=colour, sw=1.1)
    return out

def cloud(cx, cy, w, stroke, fill, sw=1.8):
    """A proper cloud: round lumps on a flat-ish base."""
    lumps = [(-.31, -.02, .15), (-.1, -.15, .21), (.13, -.1, .18), (.32, -.01, .13)]
    base = (cx - .44 * w, cy - .02 * w, .88 * w, .15 * w)
    rect = '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
    out = [rect % (f(base[0]), f(base[1]), f(base[2]), f(base[3]), f(base[3] / 2), fill, stroke, sw)]
    out += [circ(cx + dx * w, cy + dy * w, r * w, fill, stroke=stroke, sw=sw) for dx, dy, r in lumps]
    k = sw / 2                       # second pass hides the outlines where the shapes overlap
    out.append(rect % (f(base[0] + k), f(base[1] + k), f(base[2] - sw), f(base[3] - sw), f(base[3] / 2 - k), fill, 'none', 0))
    out += [circ(cx + dx * w, cy + dy * w, r * w - k, fill, stroke='none') for dx, dy, r in lumps]
    return out

def bush(cx, cy, s, colour=G1, fruit=None, n=4):
    """A bushy clump: a few overlapping scallops, kept inside the drawing."""
    s *= 1.3; n += 1
    out, spots = [], [(cx, cy, s)] + [(cx + jit(s * .9), cy + jit(s * .6), s * R.uniform(.55, .8)) for _ in range(n - 1)]
    fruit = fruit or R.choice((RED, GLOW, PINK))
    for x, y, r in spots:
        x = min(max(x, r * 1.5 + 3), W - r * 1.5 - 3)
        out.append(scallop(x, y, r, colour=colour))
        for _ in range(2): out.append(dot(x + jit(r * .5), y + jit(r * .45), 2.5, fruit))
    return out

class Section:
    """One piece of trunk, with branches and whatever lives there."""
    def __init__(self, h):
        self.h, self.back, self.front, self.gl, self.gr = h, [], [], [], []
    def branch(self, side, y, length, th=15, lift=14, rise=26):
        x0 = XL + 2 if side < 0 else XR - 2
        x1, y1 = x0 + side * length, y - rise
        mx, my = (x0 + x1) / 2, (y + y1) / 2 - lift
        top = [(x0, y - th / 2), (mx + jit(2), my - th / 3), (x1, y1)]
        bot = [(x1, y1), (mx + jit(2), my + th / 3), (x0, y + th / 2)]
        self.back.append(path(smooth(top) + smooth(bot).replace('M', 'L', 1), fill=TRUNK, sw=2))
        (self.gl if side < 0 else self.gr).append((y - th / 2 - 1, y + th / 2 + 1))
        def on(t):  # a point on top of the branch, t from 0 (trunk) to 1 (tip)
            return (x0 + (x1 - x0) * t, y + (y1 - y) * t - lift * 4 * t * (1 - t) * .5 - th / 3 * (1 - t))
        return on
    def add(self, *items):
        for i in items: self.front += i if isinstance(i, list) else [i]
    def bark(self, n, avoid=()):
        for _ in range(n):
            x, y, l = R.uniform(XL + 7, XR - 7), R.uniform(8, self.h - 30), R.uniform(10, 22)
            if any(abs(x - ax) < ar + 4 and ay - ar - 6 < y + l / 2 < ay + ar + 6 for ax, ay, ar in avoid): continue
            self.back.append(('bark', line([(x, y), (x + jit(1.5), y + l / 2), (x + jit(1), y + l)], j=0, stroke=DIM, sw=1.3)))
    def svg(self, name, avoid=(), barks=14):
        h = self.h; ys = list(range(0, h + 1, 40))
        if ys[-1] != h: ys.append(h)
        L = [(XL + (0 if y in (0, h) else jit(3.5)), y) for y in ys]
        Rr = [(XR + (0 if y in (0, h) else jit(3.5)), y) for y in ys]
        self.bark(barks, avoid)
        body = [b for b in self.back if not isinstance(b, tuple)]
        body.append(path(smooth(L) + smooth(Rr[::-1]).replace('M', 'L', 1) + 'Z', stroke='none', fill=TRUNK))
        for edge, gaps in ((L, self.gl), (Rr, self.gr)):
            dash = ''
            if gaps:
                segs, y = [], 0
                for a, b in sorted(gaps): segs += [a - y, b - a]; y = b
                dash = 'pathLength="%s" stroke-dasharray="%s"' % (h, ' '.join(f(s) for s in segs + [h * 2, 0]))
            body.append('<path d="%s" fill="none" stroke="%s" stroke-width="2.2" %s/>' % (smooth(edge), LINE, dash))
        body += [b[1] for b in self.back if isinstance(b, tuple)] + self.front
        write(name, h, body)

def write(name, h, body):
    os.makedirs(OUT, exist_ok=True)
    open(OUT + name, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" fill="none" stroke-linecap="round" stroke-linejoin="round">\n%s\n</svg>\n' % (W, h, '\n'.join(body)))

def star(x, y, s, c=GLOW):
    return path('M%s %sh%sM%s %sv%s' % (f(x - s), f(y), f(2 * s), f(x), f(y - s), f(2 * s)), stroke=c, sw=1.3)
def lantern(x, y):
    return [path('M%s %sv12' % (x, y), stroke=TAN, sw=1.2), path('M%s %sh10v12h-10Z' % (x - 5, y + 12), fill=GLOW, stroke=TAN, sw=1.4), path('M%s %sl6-4 6 4' % (x - 6, y + 12), stroke=TAN, sw=1.4)]
def bird(x, y, c=BLUE, flip=1):
    return [ell(x, y, 7, 5, c, sw=1.3, rot=-12 * flip), path('M%s %sl%s-1 %s 3.5' % (f(x - 6 * flip), f(y - 2), -5 * flip, 4 * flip), fill=GLOW, stroke=GLOW, sw=1),
            dot(x - 3.5 * flip, y - 1.5, .9), path('M%s %sl%s 3M%s %sv4M%s %sv4' % (f(x + 6 * flip), f(y + 2), 8 * flip, f(x + 1), f(y + 5), f(x - 2), f(y + 5)), sw=1.1)]
def zzz(x, y):
    return [path('M%s %sh%sl%s %sh%s' % (f(x + i * 9), f(y - i * 10), 4 + i, -4 - i, 5 + i, 4 + i), stroke=CLOUD, sw=1.2) for i in range(3)]



# ── small things that live on the tree ───────────────────────────────────────
WOOD, METAL, EGG = '#3a3128', '#7f868d', '#e8e2d0'
def rope_ladder(x, y0, y1, w=12):
    out = [path('M%s %sV%sM%s %sV%s' % (x, y0, y1, x + w, y0, y1), stroke=TAN, sw=1.4)]
    return out + [path('M%s %sh%s' % (x, y, w), stroke=TAN, sw=1.3) for y in range(y0 + 8, y1 - 2, 10)]
def ivy(side, y0, y1):
    x = XL if side < 0 else XR
    pts = [(x + side * (2 if i % 2 else -3), y) for i, y in enumerate(range(y0, y1 + 1, 13))]
    out = [path(smooth(pts), stroke=G1, sw=1.3)]
    return out + [ell(px + side * 5, py - 2, 4.2, 2.6, G2, stroke=G1, sw=1, rot=side * (30 if i % 2 else -30), op=.7) for i, (px, py) in enumerate(pts[1:])]
def bunting(p, q, sag=16):
    c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + sag)
    out = [path('M%s %sQ%s %s %s %s' % (f(p[0]), f(p[1]), f(c[0]), f(c[1] + sag), f(q[0]), f(q[1])), stroke=TAN, sw=1.1)]
    for i, t in enumerate((.14, .32, .5, .68, .86)):
        x = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c[0] + t * t * q[0]
        y = (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * (c[1] + sag) + t * t * q[1]
        out.append(path('M%s %sh7l-3.5 8Z' % (f(x - 3.5), f(y)), fill=(RED, GLOW, BLUE, PINK, G2)[i], sw=.9))
    return out
def stovepipe(side, y):
    x = XL if side < 0 else XR
    d = 'M%s %sh%sv-12h%sv5h%sv7Z' % (x, y, 16 * side, -7 * side, -9 * side)
    out = [path(d, fill=METAL, sw=1.3)]
    return out + [circ(x + side * (13 + i * 3 + jit(1)), y - 20 - i * 11, 3 + i * 1.3, 'none', stroke=CLOUD2, sw=1.2) for i in range(3)]
def hive(x, y):
    out = [path('M%s %sv9' % (x, y), stroke=TAN, sw=1.2)]
    out += [ell(x, y + 12 + i * 5, w, 3.4, GLOW, stroke=TAN, sw=1.1) for i, w in enumerate((5, 7.5, 8, 6))]
    out.append(dot(x, y + 23, 1.5))
    for dx, dy in ((-15, 8), (14, 20), (-11, 30), (17, 2)):
        out += [dot(x + dx, y + dy, 1.6, GLOW), path('M%s %sl-2.5-3M%s %sl2.5-3' % (f(x + dx), f(y + dy - 1), f(x + dx), f(y + dy - 1)), stroke=CLOUD, sw=.9)]
    return out
def web(x, y, side):
    out = [path('M%s %sl%s %s' % (x, y, f(side * 26 * math.cos(a)), f(26 * math.sin(a))), stroke=DIM, sw=.9) for a in (.15, .55, .95, 1.35)]
    for r in (9, 17, 25):
        out.append(path('M%s %sA%s %s 0 0 %s %s %s' % (f(x + side * r * math.cos(.15)), f(y + r * math.sin(.15)), r, r, 1 if side > 0 else 0, f(x + side * r * math.cos(1.35)), f(y + r * math.sin(1.35))), stroke=DIM, sw=.9))
    return out + [path('M%s %sv14' % (f(x + side * 14), f(y + 14)), stroke=DIM, sw=.8), dot(x + side * 14, y + 29, 1.8)]
def kite(x, y):
    return [path('M%s %sl9 12-9 16-9-16Z' % (x, y), fill=RED, sw=1.2), path('M%s %sv28M%s %sh18' % (x, y, x - 9, y + 12), stroke=LINE, sw=.8),
            line([(x, y + 28), (x + 5, y + 38), (x - 4, y + 47), (x + 3, y + 56)], j=1, stroke=TAN, sw=1.1), path('M%s %sl4 2-4 2ZM%s %sl-4 2 4 2Z' % (x + 4, y + 36, x - 3, y + 45), fill=GLOW, stroke=GLOW, sw=.8)]
def minidoor(x, y, c):
    return [path('M%s %sV%sa6 6 0 0 1 12 0V%sZ' % (x - 6, y, y - 13, y), fill=c, sw=1.4), dot(x + 3, y - 8, 1), line([(x - 10, y + 1.5), (x, y + 2.5), (x + 10, y + 1.5)], j=.3, sw=1.3)]
def sign(x, y, w=26):
    return [path('M%s %sh%sv10h%sZ' % (f(x - w / 2), y, w, -w), fill=TAN, sw=1.2), path('M%s %sh%sM%s %sh%s' % (f(x - w / 2 + 4), y + 3.5, w - 8, f(x - w / 2 + 4), y + 6.5, w - 14), stroke=HOLE, sw=.9)]
def nest(x, y):
    return [circ(x - 4, y - 2, 2.6, EGG, sw=.9), circ(x + 1, y - 3, 2.6, EGG, sw=.9), circ(x + 5, y - 1.5, 2.4, EGG, sw=.9),
            path('M%s %sq11 11 22 0Z' % (f(x - 11), f(y - 1)), fill=TAN, sw=1.2), path('M%s %sl4 3M%s %sl-3 4M%s %sl3 2' % (f(x - 6), f(y), f(x + 6), f(y), f(x), f(y + 1)), stroke=WOOD, sw=.8)]
def butterfly(x, y, c):
    return [ell(x - 3.5, y, 4, 2.6, c, sw=.9, rot=35), ell(x + 3.5, y, 4, 2.6, c, sw=.9, rot=-35), path('M%s %sv5' % (x, f(y - 2.5)), stroke=HOLE, sw=1)]
def snail(x, y, flip=1):
    return [path('M%s %sh%sq%s 0 %s -6' % (f(x - 9 * flip), y, 18 * flip, 5 * flip, 4 * flip), stroke=SKIN, sw=2.6), circ(x - 1 * flip, y - 5, 5, TAN, sw=1.1),
            path('M%s %sa2.5 2.5 0 1 1 2.5 2.5' % (f(x - 2 * flip), f(y - 5)), stroke=WOOD, sw=.9), path('M%s %sl%s -5M%s %sl%s -5' % (f(x + 12 * flip), f(y - 6), 1 * flip, f(x + 13 * flip), f(y - 6), 3 * flip), stroke=SKIN, sw=1)]
def knot(x, y):
    return [ell(x, y, 6, 8.5, 'none', stroke=DIM, sw=1.4), ell(x, y + .5, 2.6, 4, 'none', stroke=DIM, sw=1.2)]
def fungus(side, y, n=3):
    x, out = (XL if side < 0 else XR), []
    for i in range(n):
        yy, w = y + i * 11, 13 - i * 2 + jit(1)
        out.append(path('M%s %sq%s -1 %s 4q%s 2.5 %s 1Z' % (x, f(yy), f(side * w), f(side * (w + 1)), f(-side * w / 2), f(-side * (w + 1))), fill='#cdbfa6', sw=1.1))
    return out
def round_window(x, y, r=8):
    return [circ(x, y, r, GLOW, sw=1.5), path('M%s %sv%sM%s %sh%s' % (x, y - r, 2 * r, x - r, y, 2 * r), stroke=BAR, sw=1.1)]
def gulls(x, y, z=7):
    return [path('M%s %sq%s %s %s 0q%s %s %s 0' % (f(x + dx), f(y + dy), f(z / 2), f(-z / 2), z, f(z / 2), f(-z / 2), z), stroke=LINE, sw=1.2) for dx, dy in ((0, 0), (18, -9), (30, 4))]

# ── a few things from a show about nothing ───────────────────────────────────
RYE, MINT, ALU = '#9a6a44', '#5a3a28', ('#b4bbc2' if THEME == 'night' else '#8f979e')
def puffy_shirt(cx, ty):
    out = [ell(cx - 11, ty + 7, 5.5, 7.5, EGG, sw=1, rot=20), ell(cx + 11, ty + 7, 5.5, 7.5, EGG, sw=1, rot=-20)]
    out.append(path('M%s %sh14l2 22h-18Z' % (f(cx - 7), ty), fill=EGG, sw=1.1))
    out.append(path('M%s %sl4 4 4-4' % (f(cx - 4), ty), sw=1))                                      # collar
    out.append(path('M%s %sl-2.5 3 5 3-5 3 5 3-2.5 3' % (cx, ty + 4), sw=.9))                        # the ruffle
    out.append(path('M%s %sq2 3 4 0q2 3 4 0M%s %sq2 3 4 0q2 3 4 0' % (f(cx - 18), ty + 14, f(cx + 10), ty + 14), sw=.9))  # cuffs
    return out
def marble_rye(x0, y0, x1, y1, drop):
    """A fishing rod out of a window, and the loaf on the end of the line."""
    out = [path('M%s %sL%s %s' % (x0, y0, x1, y1), stroke=TAN, sw=1.6), path('M%s %sv%s' % (x1, y1, drop), stroke=CLOUD, sw=.8)]
    y = y1 + drop + 5
    out.append(ell(x1, y, 9, 5.5, RYE, sw=1.1))
    out.append(path('M%s %sq3-5 6 0t5 0M%s %sq2 3 5 0' % (f(x1 - 6), f(y + 1), f(x1 - 3), f(y + 2.5)), stroke='#4a3426', sw=1))
    return out
def junior_mint(x, y):
    return [path('M%s %sv-7M%s %sv-5' % (f(x - 2), f(y - 8), f(x + 2.5), f(y - 7)), stroke=CLOUD2, sw=.9),
            ell(x, y, 4.2, 3.4, MINT, sw=1, rot=-15), path('M%s %sq2-2 4-1' % (f(x - 2.5), f(y - .5)), stroke=CLOUD, sw=.8)]
def festivus_pole(x, y, h=64):
    return [path('M%s %sh12' % (x - 6, y), stroke=ALU, sw=2), path('M%s %sv%s' % (x, y, -h), stroke=ALU, sw=2.6),
            path('M%s %sv%s' % (f(x - .6), y - 4, -h + 8), stroke='#e3e7ea', sw=.7)]
def vandelay(x, y, w=58, h=22):
    text = '<text x="%s" y="%s" text-anchor="middle" font-family="sans-serif" font-size="8" font-weight="700" fill="%s" stroke="none">%s</text>'
    return [path('M%s %sV%s' % (x, y + h + 27, y + h), stroke=TAN, sw=2), path('M%s %sh%sv%sh%sZ' % (f(x - w / 2), y, w, h, -w), fill=TAN, sw=1.2),
            text % (x, y + 9.5, HOLE, 'vandelay'), text % (x, y + 18.5, HOLE, 'industries')]

# ── bare bark, repeated behind the sections ──────────────────────────────────
s = Section(400)
# only things inside the trunk's outline: anything sticking out would show beside the sections drawn over the bark
s.add(knot(124, 70), round_window(134, 250, 7), knot(138, 350), minidoor(124, 170, BLUE))
s.svg('bark.svg', barks=22, avoid=[(124, 70, 10), (134, 250, 11), (138, 350, 10), (124, 164, 12)])

# ── 01 moon-face: round door at the top of the tree, and the slippery-slip ───
s = Section(310)
a = s.branch(-1, 232, 78); b = s.branch(1, 70, 74)
s.add(bush(*a(.95), 19, G1, fruit=GLOW, n=5), bush(*b(.95), 20, G2, n=5), lantern(*[round(v) for v in b(.5)]))
s.add(circ(130, 128, 21, HOLE, sw=2.2))                                   # round doorway
s.add(path('M112 117a21 21 0 0 0 0 22a9 21 0 0 0 0 -22Z', fill=GLOW, sw=1.6))  # the door, ajar
s.add(circ(133, 130, 13, '#ddd3a6', sw=1.4), dot(128.5, 127, 1.3), dot(137.5, 127, 1.3), path('M127 133q6 6 12 0', stroke=HOLE, sw=1.3))
s.add(path('M124 121q4-3 8-1M135 120q4-2 7 1', stroke=HOLE, sw=1))
s.add(line([(106, 152), (130, 156), (154, 152)], j=.6), line([(111, 158), (130, 161), (149, 158)], j=.6, stroke=DIM, sw=1.4))
s.add(ell(121, 188, 7, 4.5, RED, sw=1.2, rot=-10), ell(138, 192, 7, 4.5, BLUE, sw=1.2, rot=8))   # cushions for the slide
s.add(rope_ladder(84, 14, 196), stovepipe(1, 156), round_window(130, 262, 8), fungus(1, 232), butterfly(46, 262, PINK), butterfly(214, 118, BLUE), knot(118, 60), bunting((162, 86), (232, 62)), snail(*[round(v) for v in (a(.5)[0], a(.5)[1] - 3)], flip=-1))
s.svg('01-moon-face.svg', avoid=[(130, 130, 26), (130, 190, 14), (130, 262, 12), (118, 60, 10)])

# ── 02 silky: the yellow door, and silky on her branch ───────────────────────
s = Section(300)
a = s.branch(1, 190, 84, lift=10, rise=18); b = s.branch(-1, 84, 70)
s.add(bush(*b(.95), 20, G3, fruit=PINK, n=5), bush(a(1)[0] - 4, a(1)[1] - 8, 16, G1, n=4))
s.add(path('M117 172V140a13 13 0 0 1 26 0v32Z', fill=GLOW, sw=2), dot(138, 156, 1.6), path('M117 150h26', stroke='#a98a40', sw=1))
s.add(line([(112, 174), (130, 176), (148, 174)], j=.4))
x, y = a(.52); y -= 2                                                     # silky
s.add(ell(x - 9, y - 22, 9, 5, BLUE, stroke=BLUE, sw=1, rot=-35, op=.3), ell(x + 9, y - 22, 9, 5, BLUE, stroke=BLUE, sw=1, rot=35, op=.3))
s.add(path('M%s %sl-8 20h16Z' % (f(x), f(y - 22)), fill=PINK, sw=1.3))
s.add(path('M%s %sq-9 4-7 22M%s %sq9 4 7 22' % (f(x - 4), f(y - 33), f(x + 4), f(y - 33)), stroke=GLOW, sw=3.2))
s.add(circ(x, y - 28, 5.5, SKIN, sw=1.2), dot(x - 2, y - 28.5, .8), dot(x + 2, y - 28.5, .8), path('M%s %sq5-6 11-1' % (f(x - 5.5), f(y - 30)), stroke=GLOW, sw=3))
s.add(path('M%s %sv-4M%s %sv-4' % (f(x - 3), f(y + 2), f(x + 3), f(y + 2)), sw=1.2))
s.add(ivy(-1, 130, 290), hive(*[round(v) for v in (b(.55)[0], b(.55)[1] + 8)]), butterfly(206, 66, GLOW), butterfly(226, 104, PINK), round_window(130, 62, 8), fungus(1, 236), knot(140, 250), minidoor(118, 262, BLUE), gulls(180, 30),
      path('M150 172v-7M150 165q-4-6-7-1q3 2 7 1M150 165q4-6 7-1q-3 2-7 1', stroke=G1, sw=1.2), dot(150, 160, 2.2, PINK), path('M146 172h8l-1.500 6h-5Z', fill=RED, sw=1))
s.add(marble_rye(137, 60, 180, 46, 46))
s.svg('02-silky.svg', avoid=[(130, 154, 24), (130, 62, 12), (140, 250, 10), (118, 256, 12)])

# ── 03 dame washalot: washing line one side, wash-water down the other ───────
s = Section(330)
a = s.branch(1, 108, 80, th=17, lift=8, rise=14); b = s.branch(-1, 96, 84, rise=30)
s.add(bush(*b(1), 17, G2, n=4), bush(a(1)[0] - 2, a(1)[1] - 6, 15, G1, n=3))
x, y = a(.5)
s.add(path('M%s %sl-7 20h18l-5-20Z' % (f(x - 2), f(y - 30)), fill=BLUE, sw=1.3))                    # dame washalot
s.add(circ(x, y - 36, 6, SKIN, sw=1.2), circ(x + 1, y - 43.5, 3.6, CLOUD, sw=1.1), dot(x - 2.5, y - 36, .8), dot(x + 2, y - 36, .8), path('M%s %sq2 2 4 0' % (f(x - 2), f(y - 33)), stroke=HOLE, sw=1))
s.add(path('M%s %sh24l-3 13h-18Z' % (f(x + 8), f(y - 14)), fill='#3a3128', stroke=TAN, sw=1.5), path('M%s %sq5-5 10-1q5-4 9 1' % (f(x + 10), f(y - 15)), stroke=CLOUD, sw=1.3))
wx = x + 34                                                                # the water going over the side
for i, dx in enumerate((0, 6, -5)):
    s.add(line([(wx + dx, y - 6 + i * 4), (wx + dx + 4, y + 40), (wx + dx - 3, y + 90), (wx + dx + 3, y + 140 + i * 14)], j=2.5, stroke=BLUE, sw=1.5))
for dx, dy in ((2, 168), (-6, 182), (8, 190), (0, 204), (-3, 150)):
    s.add(path('M%s %sq-3 5 0 7q3-2 0-7Z' % (f(wx + dx), f(y + dy)), fill=BLUE, stroke=BLUE, sw=.8))
p, q = b(.92), b(.12)                                                      # the washing line
s.add(path('M%s %sQ%s %s %s %s' % (f(p[0]), f(p[1] + 6), f((p[0] + q[0]) / 2), f(q[1] + 30), f(q[0]), f(q[1] + 12)), stroke=TAN, sw=1.2))
s.add(path('M34 92l10 3-3 14-10-3Z', fill=RED, sw=1.1), path('M50 101l9 2-1.5 11-3.5-1 .5-4.5-5-1Z', fill=GLOW, sw=1.1))
s.add(puffy_shirt(76, 104))
s.add(path('M120 208V192a10 10 0 0 1 20 0v16Z', fill=GLOW, sw=1.7), path('M130 182v26M120 196h20', stroke=BAR, sw=1.3))
s.add(knot(124, 262), fungus(-1, 222), minidoor(138, 312, RED), sign(130, 150, 30), bird(*[round(v) for v in (a(.88)[0], a(.88)[1] - 30)], c=GLOW, flip=-1), rope_ladder(70, 150, 300), butterfly(40, 210, BLUE), stovepipe(-1, 60))
s.svg('03-dame-washalot.svg', avoid=[(130, 196, 16), (124, 262, 10), (138, 304, 12), (130, 155, 16)])

# ── 04 mr watzisname asleep in his deckchair, and the saucepan man ───────────
s = Section(320)
a = s.branch(-1, 132, 86, th=17, lift=6, rise=10); b = s.branch(1, 236, 82, th=16, lift=8, rise=16)
s.add(bush(a(1)[0] + 4, a(1)[1] - 8, 16, G1, n=4), bush(b(1)[0] - 4, b(1)[1] - 10, 17, G3, fruit=RED, n=4))
x, y = a(.55)                                                              # deckchair
s.add(path('M%s %sl26-30M%s %sl-20-34M%s %sl8-14' % (f(x - 16), f(y), f(x + 14), f(y), f(x + 4), f(y)), stroke=TAN, sw=1.8))
s.add(path('M%s %sq10 16 28 22' % (f(x - 6), f(y - 33)), stroke=RED, sw=4.5), path('M%s %sq10 16 28 22' % (f(x - 6), f(y - 33)), stroke=CLOUD, sw=1, extra='stroke-dasharray="3 5"'))
s.add(ell(x + 6, y - 20, 11, 7.5, G3, sw=1.2, rot=35), circ(x - 5, y - 33, 5.5, SKIN, sw=1.2))
s.add(path('M%s %sq5 9 10 0q-5 4-10 0Z' % (f(x - 10), f(y - 31)), fill=CLOUD, sw=1), path('M%s %sh3M%s %sh3' % (f(x - 8), f(y - 35), f(x - 3), f(y - 35)), stroke=HOLE, sw=1))
s.add(zzz(x - 26, y - 42))
x, y = b(.5)                                                               # the saucepan man
s.add(path('M%s %sv-5M%s %sv-5' % (f(x - 3), f(y + 1), f(x + 4), f(y + 1)), sw=1.3))
s.add(ell(x, y - 15, 8, 11, TAN, sw=1.3), circ(x, y - 31, 5.5, SKIN, sw=1.2), dot(x - 2, y - 31.5, .8), dot(x + 2, y - 31.5, .8), path('M%s %sq2 2 4 0' % (f(x - 2), f(y - 29)), stroke=HOLE, sw=1))
s.add(path('M%s %sh13v-7h-13ZM%s %sh8' % (f(x - 6.5), f(y - 35), f(x + 6.5), f(y - 39)), fill=CLOUD, stroke=LINE, sw=1.2))
for dx, dy, r in ((-13, -14, 4.5), (12, -18, 4), (-9, -3, 3.6), (13, -6, 4.6), (0, -8, 3.4)):
    s.add(circ(x + dx, y + dy, r, '#7f868d', sw=1.1), path('M%s %sl%s %s' % (f(x + dx + (r if dx > 0 else -r)), f(y + dy), 6 if dx > 0 else -6, -2), sw=1.4))
s.add(circ(130, 70, 10, GLOW, sw=1.6), path('M130 60v20M120 70h20', stroke=BAR, sw=1.2))
s.add(knot(134, 176), fungus(-1, 228), minidoor(124, 300, GLOW), kite(214, 126), hive(*[round(v) for v in (b(.35)[0], b(.35)[1] + 8)]), web(162, 78, 1), ivy(1, 20, 62), bunting((98, 186), (30, 214), sag=10), round_window(126, 232, 7), snail(*[round(v) for v in (b(.75)[0], b(.75)[1] - 5)]))
s.svg('04-watzisname-and-saucepan-man.svg', avoid=[(130, 70, 14), (134, 176, 10), (124, 294, 12), (126, 232, 11)])

# ── 05 the angry pixie's tiny window, and the barn owl next door ─────────────
s = Section(320)
a = s.branch(-1, 250, 76); b = s.branch(1, 60, 66)
s.add(bush(*a(.95), 19, G2, fruit=GLOW, n=5), bush(*b(.95), 18, G1, n=4), bird(*[round(v) for v in (a(.45)[0], a(.45)[1] - 7)]))
s.add(path('M120 124v-18h20v18Z', fill=GLOW, sw=1.8), line([(116, 126), (130, 127.5), (144, 126)], j=.4))   # tiny window
s.add(path('M124 117l6-13 6 13Z', fill=RED, sw=1.1), circ(130, 119, 4.2, SKIN, sw=1.1), path('M126.5 117.5l3 1.2M133.5 117.5l-3 1.2', stroke=HOLE, sw=1.1), path('M128 122q2-1.6 4 0', stroke=HOLE, sw=1))
s.add(path('M141 112Q176 84 196 122', stroke=BLUE, sw=1.8), path('M143 116Q172 96 186 132', stroke=BLUE, sw=1.2))        # the cold water
for wx, wy in ((198, 132), (190, 142), (204, 144), (184, 124), (196, 154)):
    s.add(path('M%s %sq-3 5 0 7q3-2 0-7Z' % (wx, wy), fill=BLUE, stroke=BLUE, sw=.8))
s.add(ell(131, 196, 12, 14, HOLE, sw=1.8))                                                                    # the barn owl
s.add(ell(131, 198, 8, 9.5, '#cfc6b4', stroke='none'), circ(127.5, 195, 2.6, HOLE, stroke=GLOW, sw=1.2), circ(134.5, 195, 2.6, HOLE, stroke=GLOW, sw=1.2), path('M130 199.5l1 2.4 1-2.4', stroke=TAN, sw=1.2))
s.add(sign(130, 138, 30), ivy(1, 190, 300), nest(*[round(v) for v in (b(.55)[0], b(.55)[1] - 6)]), fungus(-1, 44), butterfly(52, 196, PINK), butterfly(72, 176, GLOW), minidoor(126, 262, BLUE), knot(140, 56), rope_ladder(72, 60, 190), web(98, 258, -1), round_window(138, 292, 6))
s.svg('05-angry-pixie-and-owl.svg', avoid=[(130, 116, 16), (131, 196, 16), (130, 143, 16), (126, 256, 12), (140, 56, 10), (138, 292, 10)])

# ── 06 moon-face's rope and washing-basket, for pulling things up the tree ───
s = Section(300)
a = s.branch(1, 56, 72, rise=22); b = s.branch(-1, 150, 80)
s.add(bush(a(1)[0] - 4, a(1)[1] - 8, 17, G3, n=4), bush(*b(.95), 20, G1, fruit=RED, n=5))
x, y = a(.62)
s.add(path('M%s %sV198' % (f(x), f(y)), stroke=TAN, sw=1.3), path('M%s 198l-12 12M%s 198l12 12' % (f(x), f(x)), stroke=TAN, sw=1.1))
s.add(ell(x - 5, 208, 6, 4, RED, sw=1.1, rot=-15), ell(x + 5, 207, 6, 4, GLOW, sw=1.1, rot=12))
s.add(path('M%s 210h28l-4 16h-20Z' % f(x - 14), fill='#3a3128', stroke=TAN, sw=1.5), path('M%s 216h23M%s 221h20' % (f(x - 11.5), f(x - 10)), stroke=TAN, sw=.9))
s.add(circ(130, 226, 9, GLOW, sw=1.6), path('M130 217v18M121 226h18', stroke=BAR, sw=1.2))
s.add(lantern(*[round(v) for v in b(.5)]))
s.add(minidoor(130, 86, RED), knot(122, 126), rope_ladder(76, 172, 292), stovepipe(1, 276), bunting((160, 120), (228, 96), sag=8), snail(*[round(v) for v in (b(.42)[0], b(.42)[1] - 4)], flip=-1), fungus(1, 150, 2), butterfly(226, 150, BLUE), nest(138, 268), ivy(-1, 20, 110))
s.svg('06-rope-and-basket.svg', avoid=[(130, 226, 13), (130, 80, 12), (122, 126, 10), (138, 266, 14)])

# ── top: the ladder down into the canopy (drawn 110 lower, then shifted up) ─ ───────────────────────
H = 420
b = []
def limb(x0, y0, x1, y1, th, lift=4):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - lift
    return path(smooth([(x0, y0 - th / 2), (mx, my - th / 3), (x1, y1)]) + smooth([(x1, y1), (mx, my + th / 3), (x0, y0 + th / 2)]).replace('M', 'L', 1), fill=TRUNK, sw=2)
b += [limb(116, 330, 50, 232, 22), limb(144, 330, 212, 230, 22), limb(130, 310, 130, 210, 16, lift=0)]
Lp = [(118, 260), (114 + jit(2), 300), (107 + jit(2), 350), (103 + jit(2), 390), (XL, H)]
Rp = [(142, 260), (146 + jit(2), 300), (153 + jit(2), 350), (157 + jit(2), 390), (XR, H)]
b.append(path(smooth(Lp) + smooth(Rp[::-1]).replace('M', 'L', 1) + 'Z', stroke='none', fill=TRUNK))
b += [path(smooth(Lp[1:]), sw=2.2), path(smooth(Rp[1:]), sw=2.2)]
for x, y, l in ((122, 322, 18), (136, 352, 20), (118, 380, 16), (144, 388, 14), (130, 298, 14)):
    b.append(line([(x, y), (x + 1, y + l / 2), (x, y + l)], j=.8, stroke=DIM, sw=1.3))
# the ladder, rising out of the top of the tree into the sky
b.append(path('M121 216L124.500 128M139 216L135.500 128', stroke=TAN, sw=1.8))
for y in range(138, 212, 12):
    k = (y - 84) / 132; b.append(path('M%s %sH%s' % (f(126 - 5 * k), y, f(134 + 5 * k)), stroke=TAN, sw=1.5))
# canopy: big and bushy
for x, y, r, c in ((52, 278, 34, G1), (208, 280, 35, G1), (130, 300, 28, G3), (30, 232, 22, G2), (230, 230, 22, G2), (84, 252, 36, G1), (178, 250, 37, G1),
                   (62, 204, 30, G2), (198, 202, 31, G2), (130, 226, 38, G1), (100, 182, 27, G3), (160, 180, 28, G3), (130, 264, 30, G2)):
    b.append(scallop(x, y, r, colour=c))
for x, y, c in ((70, 264, RED), (190, 276, RED), (150, 232, GLOW), (48, 226, GLOW), (212, 216, RED), (110, 288, GLOW), (96, 200, PINK), (168, 194, GLOW), (132, 252, RED),
                (36, 290, PINK), (222, 296, GLOW), (84, 228, RED), (176, 262, PINK), (124, 196, GLOW)):
    b.append(dot(x, y, 2.7, c))
b += round_window(130, 350, 8) + fungus(1, 376, 2) + knot(124, 396) + gulls(170, 150, 6) + bird(98, 166, c=RED) + butterfly(232, 180, GLOW) + butterfly(24, 196, PINK) + junior_mint(192, 368)
write('top.svg', H - 110, ['<g transform="translate(0 -110)">'] + b + ['</g>'])

# ── roots: the trapdoor at the bottom of the slippery-slip, and the squirrel ─
H = 200
b = []
Lp = [(XL, 0), (100 + jit(2), 60), (92, 104), (72, 136), (38, 152)]
Rp = [(XR, 0), (160 + jit(2), 60), (168, 104), (188, 136), (222, 152)]
b.append(path(smooth(Lp) + 'L222 152' + smooth(Rp[::-1]).replace('M', 'L', 1) + 'Z', stroke='none', fill=TRUNK))
b += [path(smooth(Lp), sw=2.2), path(smooth(Rp), sw=2.2)]
b += [line([(114, 112), (104, 136), (84, 154)], j=1, stroke=DIM, sw=1.5), line([(148, 114), (158, 138), (180, 155)], j=1, stroke=DIM, sw=1.5)]
for x, y, l in ((114, 12, 18), (142, 34, 20), (126, 58, 14), (150, 72, 12), (110, 78, 14)):
    b.append(line([(x, y), (x + 1, y + l / 2), (x, y + l)], j=.8, stroke=DIM, sw=1.3))
b.append(path('M118 154V128a12 12 0 0 1 24 0v26Z', fill=HOLE, sw=2))                               # the trapdoor, open
b.append(path('M142 154V128a12 12 0 0 0-4-9l13-4a13 13 0 0 1 5 11v26Z', fill=RED, sw=1.6))
b.append(ell(128, 150, 7, 4.2, GLOW, sw=1.1, rot=-8))                                               # a cushion that just came down
b.append(line([(0, 156), (40, 153), (90, 156), (130, 155), (176, 157), (226, 153), (260, 156)], j=1, stroke=DIM, sw=1.6))
x, y = 84, 154                                                                                      # the red squirrel
b.append(path('M%s %sq-16-4-12-22q3-10 12-6q-7 5-3 14q2 6 6 10Z' % (x - 6, y - 2), fill='#b5683f', stroke=LINE, sw=1.1))
b.append(ell(x, y - 8, 6.5, 8.5, '#b5683f', sw=1.1)); b.append(circ(x + 4, y - 19, 4.6, '#b5683f', sw=1.1))
b.append(path('M%s %sl1-5 2.5 4' % (x + 2, y - 23), fill='#b5683f', stroke=LINE, sw=1)); b.append(dot(x + 5.5, y - 19.5, .9))
b.append(ell(x + 10, y - 8, 5.5, 3.6, BLUE, sw=1, rot=20))                                          # ...carrying a cushion back up
for x in (10, 30, 56, 196, 218, 240, 170):
    b.append(path('M%s 155l-3-9M%s 155l1-11M%s 155l4-8' % (x, x + 2, x + 4), stroke=G1, sw=1.4))
for x, y, z in ((44, 155, 1), (206, 156, .8), (232, 155, .6)):
    b.append(path('M%s %sv%s' % (x, y, f(-9 * z)), stroke=CLOUD, sw=2.4))
    b.append(path('M%s %sq%s %s %s 0Z' % (f(x - 8 * z), f(y - 9 * z), f(8 * z), f(-13 * z), f(16 * z)), fill=RED, stroke=LINE, sw=1.3))
b.append(path('M122 160q-8 14-4 34M140 160q10 14 8 34', stroke=DIM, sw=1.3, extra='stroke-dasharray="3 5"'))
b += vandelay(32, 106) + festivus_pole(250, 156) + snail(196, 153) + butterfly(214, 118, BLUE) + round_window(130, 70, 8) + fungus(-1, 30, 2) + ivy(1, 10, 70)
write('roots.svg', H, b)
