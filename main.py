"""Writes entry.png: a tiny, floury kitchen robot proudly hoisting its very
first sourdough boule, which rose lopsided, and which it has already awarded
first prize. Pure standard library."""

import math
import os
import sys

# the grader runs `python3 -P`, which leaves this folder off sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from draw import (Canvas, circle, ellipse, rrect, smooth_closed, smooth_open,
                  transform, linear, radial, stops, hexc, save, arc_pts)

W = H = 1024

MINT_L = hexc('A6EBDF')
MINT_D = hexc('4FA79A')
STEEL_L = hexc('9FADB8')
STEEL_D = hexc('56636F')
WHITE = hexc('FFFFFF')

CX = 512                 # the robot's centre line
HEAD = (512, 566)        # centre of the head
LOAF_FLOOR = 332         # the boule's flat underside
MITT_L, MITT_R = (292, 318), (732, 304)


def star4(cx, cy, r, k=0.28):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class Rand:
    """Small deterministic generator, so every run draws the same dust."""

    def __init__(self, seed):
        self.s = seed

    def __call__(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7fffffff
        return self.s / 0x7fffffff


def dust(c, cx, cy, rx, ry, n, clip=None, seed=1, alpha=0.75):
    """A soft patch of flour with speckles."""
    rnd = Rand(seed)
    c.fill(ellipse(cx, cy, rx, ry), WHITE, alpha=alpha * 0.55, blur=max(rx, ry) * 0.35, clip=clip)
    for _ in range(n):
        a = rnd() * 2 * math.pi
        d = rnd() ** 0.6
        x, y = cx + math.cos(a) * rx * d * 1.2, cy + math.sin(a) * ry * d * 1.2
        c.fill(circle(x, y, 1.2 + rnd() * 2.2, 10), WHITE, alpha=alpha, clip=clip)


def lens(pts, width):
    """A tapered stroke: widest in the middle, pointed at both ends."""
    n = len(pts)
    top, bot = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        w = width / 2 * math.sin(math.pi * i / (n - 1)) ** 0.8
        top.append((x - dy / L * w, y + dx / L * w))
        bot.append((x + dy / L * w, y - dx / L * w))
    return top + bot[::-1]


def egg(cx, cy, rx, ry, big, k, rot, n=200):
    """An ellipse fattened towards angle `big` (degrees), then rotated."""
    pts = []
    b = math.radians(big)
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1 + k * math.cos(a - b)
        pts.append((rx * f * math.cos(a), ry * f * math.sin(a)))
    return transform([(cx + x, cy + y) for x, y in pts], rot=rot, ox=cx, oy=cy)


# ------------------------------------------------------------- the kitchen

def background(c):
    c.full(stops((0, 0), (0, 860), [hexc('F6E0C2'), hexc('FBEBD4'), hexc('F3D3AC')]))
    c.fill(circle(512, 420, 440), hexc('FFF8EA'), alpha=0.85, blur=110)
    for row in range(11):
        y = 30 + row * 84
        off = 0 if row % 2 == 0 else 84
        c.line([(0, y), (W, y)], 2.2, hexc('EACFAD'), alpha=0.45)
        for col in range(-1, 7):
            x = off + col * 168
            c.line([(x, y), (x, y + 84)], 2.2, hexc('EACFAD'), alpha=0.45)
    # butcher-block counter
    c.fill([(0, 870), (W, 870), (W, 960), (0, 960)],
           linear((0, 870), (0, 960), hexc('E3AF74'), hexc('D39858')))
    for x in range(-40, W + 80, 92):
        c.line([(x, 870), (x - 14, 960)], 2.5, hexc('C98B4E'), alpha=0.45)
    c.fill([(0, 865), (W, 865), (W, 876), (0, 876)], hexc('C98E55'), alpha=0.6, blur=3)
    c.fill([(0, 960), (W, 960), (W, H), (0, H)],
           linear((0, 960), (0, H), hexc('B5743F'), hexc('8F5530')))
    c.fill([(0, 958), (W, 958), (W, 967), (0, 967)], hexc('F0C28A'), alpha=0.7)


# --------------------------------------------------------------- the loaf

def boule_shape():
    """A round sourdough boule that rose lopsided: the right shoulder puffed
    up high where the score burst, the left shoulder sagged low."""
    dome = [(x, min(y, LOAF_FLOOR)) for x, y in egg(590, 222, 164, 128, -70, 0.16, -4)]
    spread = [(x, min(y, LOAF_FLOOR)) for x, y in egg(430, 292, 150, 54, -120, 0.2, 0)]
    return [dome, spread]


def loaf(c):
    shape = boule_shape()
    c.fill([[(x + 6, y + 14) for x, y in k] for k in shape], hexc('6E4224'), alpha=0.35, blur=16)
    m = c.fill(shape, radial(520, 150, 360, hexc('EDBB72'), hexc('8A461A'), ry=260))
    # volume: a deep-baked underside, a sag line where the dough spread out,
    # and a warm rim light on the high side
    c.fill(ellipse(510, LOAF_FLOOR + 6, 260, 44), hexc('4A230C'), alpha=0.75, blur=20, clip=m)
    c.fill(ellipse(450, 250, 90, 14, rot=-0.1), hexc('6A3412'), alpha=0.45, blur=8, clip=m)
    c.fill(ellipse(730, 210, 34, 80, rot=0.3), hexc('F6C98A'), alpha=0.35, blur=18, clip=m)
    # crust texture: tiny dark blisters and pale flecks
    rnd = Rand(91)
    for _ in range(170):
        x, y = 280 + rnd() * 480, 70 + rnd() * 260
        col = hexc('6A3210') if rnd() < 0.6 else hexc('F7D8A0')
        c.fill(circle(x, y, 1.4 + rnd() * 2.4, 10), col, alpha=0.45, clip=m)
    # flour rings left by the proofing basket
    for r, a in ((70, 0.42), (112, 0.34), (154, 0.26)):
        c.line(arc_pts(590, 232, r, r * 0.66, 160, 380, 48), 5, WHITE, alpha=a, blur=2, clip=m)
    c.fill(ellipse(570, 170, 130, 44, rot=-0.1), WHITE, alpha=0.25, blur=22, clip=m)
    dust(c, 560, 180, 150, 60, 60, clip=m, seed=23, alpha=0.5)
    dust(c, 400, 270, 90, 18, 24, clip=m, seed=29, alpha=0.6)
    # the score: neat on the left, burst wide open on the right, which is
    # exactly why this side shot up. Pale open crumb inside, a dark proud ear.
    cut = smooth_open([(470, 168), (526, 122), (600, 100), (676, 108), (736, 146)], 12)
    opening = lens(cut, 54)
    om = c.fill(opening, linear((0, 90), (0, 170), hexc('F8E7C0'), hexc('DDB67C')), clip=m)
    for x, y, rx in ((560, 112, 7), (606, 102, 6), (650, 112, 5), (586, 120, 4), (690, 124, 4),
                     (630, 92, 4), (540, 128, 3)):
        c.fill(ellipse(x, y, rx, rx * 0.7), hexc('C9965A'), alpha=0.8, clip=om)
    ear = [(x, y - 21 * math.sin(math.pi * i / (len(cut) - 1)) ** 0.8) for i, (x, y) in enumerate(cut)]
    c.fill(lens(ear, 18), hexc('5E2A0C'), alpha=0.95, clip=m)
    c.fill(lens([(x, y - 5) for x, y in ear], 7), hexc('F2B66A'), alpha=0.9, clip=m)
    return m


def rosette(c):
    # the first-prize rosette the baker awarded itself, pinned to the loaf
    cx, cy = 440, 276
    blue, blue_d = hexc('2F6FD0'), hexc('1F4C96')
    for sx, rot in ((-1, 0.2), (1, -0.2)):
        tail = [(cx + sx * 6, cy + 14), (cx + sx * 34, cy + 14), (cx + sx * 46, cy + 112),
                (cx + sx * 31, cy + 100), (cx + sx * 18, cy + 118)]
        c.fill(transform(tail, rot=rot, ox=cx, oy=cy), blue_d)
    petals = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        petals.append(ellipse(cx + 40 * math.cos(a), cy + 40 * math.sin(a), 17, 11, rot=a))
    c.fill([(x + 3, y + 5) for x, y in circle(cx, cy, 56)], hexc('3A1A08'), alpha=0.35, blur=8)
    c.fill(petals, blue)
    c.fill(circle(cx, cy, 44), blue_d)
    c.fill(circle(cx, cy, 38), radial(cx - 10, cy - 12, 50, hexc('FFE08A'), hexc('E2A631')))
    c.fill(circle(cx, cy, 33), hexc('F7C84E'))
    c.text('1ST', cx, cy - 13, 26, 6, hexc('1F3E7A'), align='center', spacing=1.2)


# -------------------------------------------------------------- the robot

def mitt(c, cx, cy, rot, flip=False):
    s = -1 if flip else 1

    def place(pts):
        return transform([(cx + s * x, cy + y) for x, y in pts], rot=rot, ox=cx, oy=cy)
    body = place(smooth_closed([(-30, -28), (8, -40), (34, -22), (36, 14), (16, 36), (-22, 34), (-38, 6)], 8))
    thumb = place(ellipse(32, -36, 14, 22, rot=0.5))
    bm = c.mask([body, thumb])
    c.fill(None, radial(cx - 10, cy - 16, 70, hexc('F26B4F'), hexc('B8352A')), mask=bm)
    for k in (-12, 6):
        c.line(place([(-30, k), (30, k + 4)]), 2.5, hexc('FFB3A1'), alpha=0.6, clip=bm)
    c.fill(place(rrect(-36, 24, 26, 46, 10)), hexc('FFF5EA'))
    c.fill(ellipse(cx + s * 4, cy - 12, 16, 10), WHITE, alpha=0.6, blur=5, clip=bm)
    dust(c, cx, cy - 6, 22, 14, 10, clip=bm, seed=int(cx), alpha=0.8)


ARM_L = [(452, 708), (380, 660), (320, 560), (296, 450), (294, 344)]
ARM_R = [(572, 708), (650, 660), (712, 560), (738, 450), (734, 330)]


def arm(c, pts):
    p = smooth_open(pts, 10)
    c.line(p, 32, STEEL_D)
    c.line(p, 22, STEEL_L)
    for i in range(3, len(p) - 2, 4):
        (x0, y0), (x1, y1) = p[i - 1], p[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * 12, dx / L * 12
        c.line([(p[i][0] + nx, p[i][1] + ny), (p[i][0] - nx, p[i][1] - ny)], 3, hexc('6F7D89'), alpha=0.8)
    rnd = Rand(int(pts[0][0]))
    for (x, y) in p[2::3]:
        c.fill(circle(x + (rnd() - 0.5) * 16, y + (rnd() - 0.5) * 10, 2.5 + rnd() * 3, 10), WHITE, alpha=0.85)


def robot_body(c):
    c.fill(ellipse(CX, 912, 190, 20), hexc('8A5A30'), alpha=0.45, blur=16)
    for x in (CX - 34, CX + 34):
        c.fill(rrect(x - 15, 840, x + 15, 900, 10),
               linear((x - 15, 0), (x + 15, 0), hexc('6C7A86'), hexc('3F4A55')))
        c.fill(ellipse(x + (-6 if x < CX else 6), 902, 30, 14),
               linear((0, 888), (0, 916), hexc('5C6B78'), hexc('34404B')))
        dust(c, x, 896, 22, 8, 10, seed=19 + x, alpha=0.7)
    bm = c.fill(rrect(CX - 80, 684, CX + 80, 858, 40), linear((CX - 80, 0), (CX + 80, 0), MINT_L, MINT_D))
    c.fill(ellipse(CX - 48, 720, 24, 40), WHITE, alpha=0.35, blur=14, clip=bm)
    apron = smooth_closed([(CX - 50, 726), (CX + 50, 726), (CX + 56, 810), (CX, 850), (CX - 56, 810)], 8)
    c.fill(apron, hexc('FFF8EE'), clip=bm)
    c.line([(CX - 80, 730), (CX + 80, 730)], 6, hexc('F2B6A0'), clip=bm)
    hx, hy = CX, 778
    heart = smooth_closed([(hx, hy + 28), (hx - 24, hy + 6), (hx - 24, hy - 8), (hx - 12, hy - 16),
                           (hx, hy - 6), (hx + 12, hy - 16), (hx + 24, hy - 8), (hx + 24, hy + 6)], 8)
    c.fill(heart, hexc('F48A8A'))
    for sx, seed in ((-1, 71), (1, 73)):
        c.fill(ellipse(CX + sx * 54, 694, 28, 12), WHITE, alpha=0.8, blur=5, clip=bm)
        dust(c, CX + sx * 54, 698, 26, 12, 18, clip=bm, seed=seed, alpha=0.95)
    dust(c, CX + 46, 830, 24, 14, 14, clip=bm, seed=13)
    c.fill(rrect(CX - 22, 664, CX + 22, 692, 8), hexc('53606C'))


def robot_head(c):
    # tipped back a little, chin up: the proudest robot in the kitchen
    hx, hy = HEAD

    def T(pts):
        return transform(pts, rot=-6, ox=hx, oy=hy + 100)
    hm = c.fill(T(rrect(hx - 116, hy - 96, hx + 116, hy + 96, 60)),
                linear((hx - 116, hy - 96), (hx + 116, hy + 96), MINT_L, MINT_D))
    c.fill(T(ellipse(hx - 70, hy - 66, 44, 20, rot=-0.3)), WHITE, alpha=0.45, blur=14, clip=hm)
    for x in (hx - 120, hx + 120):
        c.fill(T(circle(x, hy, 23)), radial(x - 8, hy - 8, 30, hexc('FFC66B'), hexc('D9822B')))
        c.fill(T(circle(x, hy, 9)), hexc('B5651E'))
        c.fill(T(ellipse(x, hy - 16, 14, 5)), WHITE, alpha=0.75, blur=3)
    sm = c.fill(T(rrect(hx - 92, hy - 74, hx + 92, hy + 72, 42)),
                linear((0, hy - 74), (0, hy + 72), hexc('24344A'), hexc('121C2A')))
    glow = hexc('8FF4FF')
    # eyes squeezed shut with pride, and a huge open grin
    for ex in (hx - 42, hx + 42):
        a = T(arc_pts(ex, hy - 6, 24, 20, 200, 340))
        c.line(a, 22, glow, alpha=0.35, blur=8, clip=sm)
        c.line(a, 11, glow, clip=sm)
    grin = T(arc_pts(hx, hy + 14, 40, 34, 0, 180) + [(hx - 40, hy + 14)])
    c.fill(grin, glow, alpha=0.35, blur=8, clip=sm)
    gm = c.fill(grin, glow, clip=sm)
    c.fill(T(ellipse(hx, hy + 38, 21, 10)), hexc('FF8FA8'), clip=gm)
    for bx in (hx - 70, hx + 70):
        c.fill(T(ellipse(bx, hy + 30, 18, 10)), hexc('FF7FA0'), alpha=0.75, blur=6, clip=sm)
    # dusted in flour: a swipe across the screen, a mitt-print on the cheek
    c.fill(T(ellipse(hx + 60, hy - 54, 40, 16, rot=0.55)), WHITE, alpha=0.5, blur=9, clip=sm)
    dust(c, *T([(hx + 60, hy - 54)])[0], 30, 12, 16, clip=sm, seed=41, alpha=0.8)
    c.fill(T(ellipse(hx - 104, hy - 40, 16, 24, rot=0.2)), WHITE, alpha=0.75, blur=4, clip=hm)
    dust(c, *T([(hx + 96, hy + 84)])[0], 24, 12, 18, clip=hm, seed=3)
    dust(c, *T([(hx - 60, hy - 92)])[0], 60, 12, 30, clip=hm, seed=5, alpha=0.9)
    # chef's hat, knocked crooked
    ox, oy = hx + 10, hy - 96
    pts = [(hx - 40, hy - 148, 32), (hx + 6, hy - 166, 38), (hx + 52, hy - 150, 32), (hx + 6, hy - 136, 36)]
    puffs = [transform(T(circle(x, y, r)), rot=-12, ox=ox, oy=oy) for x, y, r in pts]
    c.fill([transform(T(circle(x + 5, y + 7, r)), rot=-12, ox=ox, oy=oy) for x, y, r in pts[:3]],
           hexc('B9A58C'), alpha=0.35, blur=8)
    band = transform(T(rrect(hx - 58, hy - 140, hx + 72, hy - 92, 12)), rot=-12, ox=ox, oy=oy)
    c.fill(puffs, radial(hx - 30, hy - 200, 170, WHITE, hexc('E2DACF')))
    c.fill(band, linear((0, hy - 140), (0, hy - 92), WHITE, hexc('E9E2D7')))
    for px in (hx - 30, hx + 8, hx + 46):
        c.line(transform(T([(px, hy - 134), (px, hy - 98)]), rot=-12, ox=ox, oy=oy), 3, hexc('DCD3C5'))


def flourishes(c):
    # steam curling off the fresh loaf
    for k, x in enumerate((470, 540, 610)):
        pts = [(x + 12 * math.sin(t / 6 + k * 1.7), 96 - t * 2.4) for t in range(0, 30)]
        c.line(smooth_open(pts[::3], 6), 7, WHITE, alpha=0.6, blur=2)
    # ta-da sparkles
    for x, y, r in ((236, 210, 26), (812, 250, 24), (220, 470, 16), (830, 520, 16), (300, 90, 13)):
        c.fill(star4(x, y, r), hexc('FFD978'), alpha=0.55, blur=7)
        c.fill(star4(x, y, r), hexc('FFF7DC'))
    # flour drifting down and puffed up round the feet
    for x, y, r in ((260, 380, 4), (780, 400, 3), (250, 600, 3.5), (790, 640, 4), (390, 420, 3),
                    (650, 430, 3), (300, 720, 3), (740, 760, 3.5)):
        c.fill(circle(x, y, r), WHITE, alpha=0.9)
    for x, y, rx in ((420, 906, 56), (612, 910, 50)):
        c.fill(ellipse(x, y, rx, 12), WHITE, alpha=0.8, blur=8)


def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    c = Canvas(W, H)
    background(c)
    arm(c, ARM_L)
    arm(c, ARM_R)
    robot_body(c)
    robot_head(c)
    loaf(c)
    rosette(c)
    mitt(c, *MITT_L, -0.25)
    mitt(c, *MITT_R, 0.25, flip=True)
    flourishes(c)
    size = save(c, os.path.join(out, 'entry.png'))
    print('wrote entry.png', size, 'bytes')


if __name__ == '__main__':
    main()
