"""Writes entry.png: a tiny, floury kitchen robot proudly hoisting its very
first, very lopsided sourdough loaf. Pure standard library."""

import math
import os
import sys

# the grader runs `python3 -P`, which leaves this folder off sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from draw import (Canvas, circle, ellipse, rrect, smooth_closed, smooth_open,
                  transform, linear, radial, stops, hexc, save, arc_pts)

W = H = 1024


def star4(cx, cy, r, k=0.28):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class Lifted:
    """Draws onto a canvas shifted by (0, dy), gradients included, so a
    whole group (the loaf, its mitts and flag) can be raised as one."""

    def __init__(self, c, dy):
        self.c, self.dy = c, dy

    def _pts(self, contours):
        if contours is None:
            return None
        if contours and isinstance(contours[0], tuple):
            return [(x, y + self.dy) for x, y in contours]
        return [self._pts(k) for k in contours]

    def _paint(self, paint):
        if callable(paint):
            dy = self.dy
            return lambda x, y: paint(x, y - dy)
        return paint

    def mask(self, contours, ss=4):
        return self.c.mask(self._pts(contours), ss)

    def fill(self, contours, paint, alpha=1.0, blur=0, clip=None, mask=None, mode='normal'):
        return self.c.fill(self._pts(contours), self._paint(paint), alpha, blur, clip, mask, mode)

    def line(self, pts, width, paint, alpha=1.0, closed=False, blur=0, clip=None):
        return self.c.line(self._pts(pts), width, self._paint(paint), alpha, closed, blur, clip)

    def text(self, s, x, y, size, width, paint, alpha=1.0, spacing=1.5, align='left', rot=0.0,
             clip=None, blur=0):
        return self.c.text(s, x, y + self.dy, size, width, self._paint(paint), alpha, spacing,
                           align, rot, clip, blur)


LIFT = -36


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
    c.fill(ellipse(cx, cy, rx, ry), hexc('FFFFFF'), alpha=alpha * 0.55, blur=max(rx, ry) * 0.35, clip=clip)
    for _ in range(n):
        a = rnd() * 2 * math.pi
        d = rnd() ** 0.6
        x, y = cx + math.cos(a) * rx * d * 1.2, cy + math.sin(a) * ry * d * 1.2
        c.fill(circle(x, y, 1.2 + rnd() * 2.2, 10), hexc('FFFFFF'), alpha=alpha, clip=clip)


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


# ------------------------------------------------------------- the kitchen

def background(c):
    c.full(stops((0, 0), (0, 800), [hexc('F6E0C2'), hexc('FBEBD4'), hexc('F3D3AC')]))
    c.fill(circle(520, 470, 430), hexc('FFF8EA'), alpha=0.8, blur=100)
    for row in range(10):
        y = 30 + row * 84
        off = 0 if row % 2 == 0 else 84
        c.line([(0, y), (W, y)], 2.2, hexc('EACFAD'), alpha=0.5)
        for col in range(-1, 7):
            x = off + col * 168
            c.line([(x, y), (x, y + 84)], 2.2, hexc('EACFAD'), alpha=0.5)
    # butcher-block counter
    c.fill([(0, 800), (W, 800), (W, 930), (0, 930)],
           linear((0, 800), (0, 930), hexc('E3AF74'), hexc('D39858')))
    for x in range(-40, W + 80, 92):
        c.line([(x, 800), (x - 18, 930)], 2.5, hexc('C98B4E'), alpha=0.45)
    c.fill([(0, 795), (W, 795), (W, 806), (0, 806)], hexc('C98E55'), alpha=0.6, blur=3)
    c.fill([(0, 930), (W, 930), (W, H), (0, H)],
           linear((0, 930), (0, H), hexc('B5743F'), hexc('8F5530')))
    c.fill([(0, 928), (W, 928), (W, 937), (0, 937)], hexc('F0C28A'), alpha=0.7)


def flour_bag(c):
    sack = smooth_closed([(-40, 190), (60, 150), (170, 160), (252, 190), (272, 380),
                          (282, 620), (290, 840), (220, 872), (60, 878), (-40, 870)], 10)
    c.fill([(10, 860), (330, 860), (330, 890), (10, 890)], hexc('B9844F'), alpha=0.4, blur=14)
    c.fill(sack, linear((-30, 0), (290, 0), hexc('D9BD94'), hexc('F1DFC0')))
    c.fill(sack, hexc('B39670'), alpha=0.4, blur=30,
           clip=c.mask([(240, 140), (330, 140), (330, 900), (240, 900)]))
    for pts in ([(40, 300), (60, 420), (50, 520)], [(210, 260), (230, 360)], [(220, 700), (240, 820)]):
        c.line(smooth_open(pts, 8), 5, hexc('C9AD86'), alpha=0.6, blur=2)
    c.fill(ellipse(120, 172, 152, 38), hexc('C4A67B'))
    c.fill(ellipse(118, 166, 134, 28), hexc('FFFFFF'))
    c.fill(ellipse(104, 156, 84, 22), hexc('F1EEE8'), alpha=0.8, blur=8)
    c.fill(rrect(22, 430, 262, 650, 26), hexc('4A7FB5'))
    c.fill(rrect(34, 442, 250, 638, 20), hexc('F8F2E6'))
    c.text('FLOUR', 142, 474, 42, 9, hexc('3E6FA3'), align='center', spacing=1.3)
    gold = hexc('D9A441')
    c.line([(142, 612), (142, 556)], 6, gold)
    for k in range(4):
        y = 562 + k * 12
        c.fill(ellipse(133, y, 6, 11, rot=0.6), gold)
        c.fill(ellipse(151, y, 6, 11, rot=-0.6), gold)
    c.fill(ellipse(142, 550, 6, 11), gold)
    # spilled flour
    c.fill(ellipse(290, 878, 110, 20), hexc('FFFFFF'), alpha=0.9, blur=6)
    c.fill(ellipse(345, 872, 64, 12), hexc('FFFFFF'), alpha=0.8, blur=7)


def recipe_book(c):
    # the cookbook shows the loaf it was *supposed* to be
    c.fill([(760, 858), (1000, 858), (1000, 880), (760, 880)], hexc('B9844F'), alpha=0.4, blur=12)
    c.fill([(792, 590), (960, 590), (985, 862), (768, 862)], hexc('8E5A35'))
    c.fill([(780, 572), (972, 572), (992, 848), (760, 848)], hexc('FFFBF2'))
    c.line([(876, 572), (876, 848)], 3, hexc('E3D6C2'))
    ink = hexc('7A5A44')
    c.text('PERFECT', 826, 600, 17, 3.8, ink, align='center', spacing=1.3)
    c.text('LOAF', 826, 626, 17, 3.8, ink, align='center', spacing=1.3)
    c.fill(ellipse(823, 726, 44, 32), radial(810, 706, 58, hexc('E6A85A'), hexc('A96229')))
    c.fill(ellipse(818, 712, 24, 9), hexc('FFFFFF'), alpha=0.4, blur=4)
    c.fill(lens(arc_pts(823, 732, 30, 22, 205, 335), 7), hexc('F6D9A6'))
    for i in range(4):
        c.line([(896, 612 + i * 22), (956, 612 + i * 22)], 4, hexc('CDBBA4'))
    for i in range(4):
        c.line([(896, 720 + i * 22), (948 + (i % 2) * 8, 720 + i * 22)], 4, hexc('CDBBA4'))


# --------------------------------------------------------------- the loaf

def egg(cx, cy, rx, ry, big, k, rot, n=180):
    """An ellipse fattened towards angle `big` (degrees), then rotated."""
    pts = []
    b = math.radians(big)
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1 + k * math.cos(a - b)
        pts.append((rx * f * math.cos(a), ry * f * math.sin(a)))
    return transform([(cx + x, cy + y) for x, y in pts], rot=rot, ox=cx, oy=cy)


def lopsided(xl, xr, base, hl, hr, n=160):
    """A boule that rose on one side only: flat base, rounded ends,
    a low slumped left shoulder and a towering, bulging right side."""
    top = []
    for i in range(n + 1):
        t = i / n
        hgt = hl + (hr - hl) * math.sin(math.pi * t ** 2.1) ** 0.7
        f = max(0.0, 1 - abs(2 * t - 1) ** 3.0) ** (1 / 3.0)
        x = xl + (xr - xl) * t
        y = base - hgt * f
        # the high side bellies outwards a little
        x += 26 * (t ** 6) * math.sin(math.pi * min(1.0, (base - y) / hr))
        top.append((x, y))
    bottom = [(xr - 8, base + 4), ((xl + xr) / 2, base + 8), (xl + 8, base + 4)]
    return top + bottom


def loaf(c):
    big = [(x, min(y, 390.0)) for x, y in egg(632, 278, 148, 146, -70, 0.14, -8)]
    hump = [(x, min(y, 390.0)) for x, y in ellipse(446, 334, 100, 74)]
    base = rrect(352, 330, 752, 394, 36)
    shape = [big, hump, base]
    m = c.fill(shape, radial(630, 190, 340, hexc('DDA15A'), hexc('7E3D15'), ry=260))
    # volume: dark underside and the shadow under the overhang
    c.fill(ellipse(560, 418, 270, 50), hexc('4A230C'), alpha=0.7, blur=22, clip=m)
    c.fill(ellipse(540, 300, 26, 70, rot=0.3), hexc('5A2A0E'), alpha=0.4, blur=16, clip=m)
    # floury tops, like a banneton-proofed sourdough
    c.fill(ellipse(640, 190, 120, 60, rot=-0.15), hexc('F7EAD2'), alpha=0.85, blur=20, clip=m)
    c.fill(ellipse(650, 172, 84, 32, rot=-0.15), hexc('FFFFFF'), alpha=0.7, blur=12, clip=m)
    c.fill(ellipse(440, 290, 70, 30, rot=-0.1), hexc('F7EAD2'), alpha=0.8, blur=14, clip=m)
    dust(c, 640, 190, 100, 44, 40, clip=m, seed=23, alpha=0.6)
    dust(c, 440, 288, 60, 22, 18, clip=m, seed=29, alpha=0.55)
    # the score bloomed open: golden crust inside, a dark proud ear on top
    cut = smooth_open([(560, 232), (610, 196), (670, 180), (730, 190), (770, 220)], 10)
    c.fill(lens(cut, 42), linear((0, 190), (0, 290), hexc('E8A653'), hexc('B86A28')), clip=m)
    ear = [(x - 2, y - 17 * math.sin(math.pi * i / (len(cut) - 1))) for i, (x, y) in enumerate(cut)]
    c.fill(lens(ear, 16), hexc('5E2A0C'), alpha=0.9, clip=m)
    c.fill(lens([(x, y - 4) for x, y in ear], 6), hexc('F2B66A'), alpha=0.85, clip=m)
    return m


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
    c.fill(ellipse(cx + s * 4, cy - 12, 16, 10), hexc('FFFFFF'), alpha=0.6, blur=5, clip=bm)


def arm(c, pts):
    p = smooth_open(pts, 10)
    c.line(p, 32, hexc('56636F'))
    c.line(p, 22, hexc('9FADB8'))
    # springy segments
    for i in range(3, len(p) - 2, 4):
        (x0, y0), (x1, y1) = p[i - 1], p[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * 12, dx / L * 12
        c.line([(p[i][0] + nx, p[i][1] + ny), (p[i][0] - nx, p[i][1] - ny)], 3, hexc('6F7D89'), alpha=0.8)


def robot(c):
    mint_d = hexc('4FA79A')
    c.fill(ellipse(522, 888, 150, 18), hexc('8A5A30'), alpha=0.45, blur=14)
    for x in (490, 550):
        c.fill(rrect(x - 15, 830, x + 15, 884, 10),
               linear((x - 15, 0), (x + 15, 0), hexc('6C7A86'), hexc('3F4A55')))
        c.fill(ellipse(x + (-6 if x < 520 else 6), 886, 30, 14),
               linear((0, 872), (0, 900), hexc('5C6B78'), hexc('34404B')))
    # arms reaching up to the loaf
    arm(c, [(458, 700), (390, 596), (368, 470), (382, 398 + LIFT)])
    arm(c, [(582, 700), (662, 596), (702, 480), (700, 400 + LIFT)])
    # body with a little apron
    bm = c.fill(rrect(448, 664, 592, 846, 38), linear((448, 0), (592, 0), hexc('9BE3D6'), mint_d))
    c.fill(ellipse(472, 700, 28, 40), hexc('FFFFFF'), alpha=0.35, blur=14, clip=bm)
    apron = smooth_closed([(474, 712), (566, 712), (572, 800), (520, 840), (468, 800)], 8)
    am = c.fill(apron, hexc('FFF8EE'), clip=bm)
    c.line([(448, 716), (592, 716)], 6, hexc('F2B6A0'), clip=bm)
    heart = smooth_closed([(520, 792), (496, 768), (494, 752), (506, 744), (520, 754),
                           (534, 744), (546, 752), (544, 768)], 8)
    c.fill(heart, hexc('F48A8A'))
    c.fill(ellipse(540, 772, 30, 18, rot=0.4), hexc('FFFFFF'), alpha=0.7, blur=6, clip=bm)
    # a floury mitt-print on the apron
    c.fill(ellipse(488, 812, 14, 9), hexc('E9DCCB'), alpha=0.8, clip=am)
    # neck
    c.fill(rrect(496, 648, 544, 676, 8), hexc('53606C'))
    # head
    head = rrect(404, 486, 636, 662, 64)
    hm = c.fill(head, linear((404, 486), (636, 662), hexc('A6EBDF'), mint_d))
    c.fill(ellipse(452, 522, 48, 24, rot=-0.3), hexc('FFFFFF'), alpha=0.45, blur=14, clip=hm)
    for x in (400, 640):
        c.fill(circle(x, 576, 24), radial(x - 8, 568, 30, hexc('FFC66B'), hexc('D9822B')))
        c.fill(circle(x, 576, 9), hexc('B5651E'))
    sm = c.fill(rrect(428, 510, 612, 640, 44), linear((0, 510), (0, 640), hexc('24344A'), hexc('121C2A')))
    glow = hexc('8FF4FF')
    for ex in (476, 564):
        a = arc_pts(ex, 572, 26, 22, 200, 340)
        c.line(a, 22, glow, alpha=0.35, blur=8, clip=sm)
        c.line(a, 11, glow, clip=sm)
    grin = arc_pts(520, 590, 36, 32, 0, 180) + [(484, 590)]
    c.fill(grin, glow, alpha=0.35, blur=8, clip=sm)
    gm = c.fill(grin, glow, clip=sm)
    c.fill(ellipse(520, 612, 20, 9), hexc('FF8FA8'), clip=gm)
    for bx in (450, 590):
        c.fill(ellipse(bx, 604, 18, 10), hexc('FF7FA0'), alpha=0.75, blur=6, clip=sm)
    c.fill(ellipse(454, 526, 26, 8, rot=-0.3), hexc('FFFFFF'), alpha=0.22, blur=3, clip=sm)
    # dusted in flour from head to toe
    c.line(smooth_open([(566, 520), (594, 532), (606, 552)], 8), 15, hexc('FFFFFF'), alpha=0.45, blur=4, clip=hm)
    dust(c, 618, 636, 26, 16, 22, clip=hm, seed=3)
    dust(c, 426, 508, 30, 16, 26, clip=hm, seed=5)
    dust(c, 420, 630, 18, 14, 14, clip=hm, seed=7)
    dust(c, 470, 684, 26, 14, 20, clip=bm, seed=11)
    dust(c, 576, 820, 22, 14, 16, clip=bm, seed=13)
    dust(c, 520, 836, 40, 10, 18, clip=bm, seed=17, alpha=0.6)
    for x in (490, 550):
        dust(c, x, 876, 22, 8, 10, seed=19 + x, alpha=0.7)
    # a floury swipe across the face screen, and flour settled on every ledge
    c.fill(ellipse(590, 534, 46, 20, rot=0.55), hexc('FFFFFF'), alpha=0.5, blur=9, clip=sm)
    c.fill(ellipse(446, 622, 30, 12, rot=-0.3), hexc('FFFFFF'), alpha=0.32, blur=8, clip=sm)
    # a floury mitt-print on the side of the head, and flour on the ear bolts
    c.fill(ellipse(422, 548, 20, 30, rot=0.2), hexc('FFFFFF'), alpha=0.75, blur=4, clip=hm)
    dust(c, 422, 548, 18, 24, 14, clip=hm, seed=53, alpha=0.9)
    for x in (400, 640):
        c.fill(ellipse(x, 560, 16, 6), hexc('FFFFFF'), alpha=0.75, blur=3)
    dust(c, 590, 534, 34, 16, 18, clip=sm, seed=41, alpha=0.8)
    c.fill(ellipse(520, 490, 110, 12), hexc('FFFFFF'), alpha=0.7, blur=5, clip=hm)
    c.fill(ellipse(520, 668, 70, 9), hexc('FFFFFF'), alpha=0.6, blur=4, clip=bm)
    dust(c, 520, 672, 64, 10, 26, clip=bm, seed=43, alpha=0.85)
    rnd = Rand(47)
    for pts in ([(458, 700), (390, 596), (368, 470), (382, 398 + LIFT)],
                [(582, 700), (662, 596), (702, 480), (700, 400 + LIFT)]):
        for (x, y) in smooth_open(pts, 10)[2::3]:
            c.fill(circle(x + (rnd() - 0.5) * 18, y + (rnd() - 0.5) * 10, 2.5 + rnd() * 3, 10),
                   hexc('FFFFFF'), alpha=0.85)
    # chef's hat, knocked crooked
    ox, oy = 520, 494
    puffs = [transform(p, rot=-9, ox=ox, oy=oy) for p in
             (circle(472, 436, 34), circle(520, 418, 40), circle(568, 434, 34), circle(520, 446, 38))]
    c.fill([transform(p, dx=5, dy=7, rot=-9, ox=ox, oy=oy) for p in
            (circle(472, 436, 34), circle(520, 418, 40), circle(568, 434, 34))],
           hexc('B9A58C'), alpha=0.35, blur=8)
    band = transform(rrect(454, 440, 586, 498, 12), rot=-9, ox=ox, oy=oy)
    c.fill(puffs, radial(480, 390, 170, hexc('FFFFFF'), hexc('E2DACF')))
    c.fill(band, linear((0, 440), (0, 498), hexc('FFFFFF'), hexc('E9E2D7')))
    for px in (480, 520, 560):
        c.line(transform([(px, 448), (px, 492)], rot=-9, ox=ox, oy=oy), 3, hexc('DCD3C5'))
    # a floury thumbprint on the brim, where it was pushed back on
    hb = c.mask(band)
    c.fill(ellipse(572, 470, 16, 11, rot=-0.2), hexc('E6DCCB'), alpha=0.9, clip=hb)
    dust(c, 572, 470, 14, 9, 8, clip=hb, seed=61, alpha=0.9)


def flag(c):
    # a toothpick flag, planted with great ceremony in the slumped side
    c.line([(436, 300), (436, 112)], 6, hexc('C9A27A'))
    c.line([(436, 300), (436, 112)], 2, hexc('E8CDA8'))
    cloth = [(436, 116), (300, 106), (306, 160), (436, 172)]
    c.fill(transform(cloth, dx=4, dy=6), hexc('A0703F'), alpha=0.25, blur=6)
    c.fill(cloth, linear((300, 0), (436, 0), hexc('FFF9EE'), hexc('F4E6D0')))
    c.text('MY 1ST', 369, 115, 16, 3.4, hexc('D2473A'), align='center', spacing=1.3, rot=4)
    c.text('LOAF!', 369, 138, 16, 3.4, hexc('D2473A'), align='center', spacing=1.3, rot=4)


def wobble(c):
    # the tall side is teetering, and everyone can tell except the baker
    for r, a in ((36, 0.8), (54, 0.55)):
        c.line(arc_pts(790, 170, r, r, -60, 10, 12), 5, hexc('B07A4A'), alpha=a)


def flourishes(c, up):
    # steam curling off the fresh loaf
    for k, x in enumerate((560, 610, 660)):
        pts = [(x + 12 * math.sin(t / 6 + k * 1.7), 150 - t * 2.6) for t in range(0, 30)]
        up.line(smooth_open(pts[::3], 6), 7, hexc('FFFFFF'), alpha=0.6, blur=2)
    # ta-da sparkles
    for x, y, r in ((300, 290, 26), (812, 300, 22), (300, 420, 15), (500, 112, 13)):
        up.fill(star4(x, y, r), hexc('FFD978'), alpha=0.55, blur=7)
        up.fill(star4(x, y, r), hexc('FFF7DC'))
    # flour drifting down, and floury footprints
    for x, y, r in ((330, 470, 4), (350, 520, 3), (705, 470, 4), (720, 540, 3), (450, 160, 3),
                    (690, 140, 3.5), (318, 340, 3), (742, 380, 3.5), (520, 470, 3)):
        c.fill(circle(x, y, r), hexc('FFFFFF'), alpha=0.9)
    for x, y in ((420, 900), (378, 896), (640, 904), (684, 900)):
        c.fill(ellipse(x, y, 16, 5), hexc('FFFFFF'), alpha=0.55, blur=2)


def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    c = Canvas(W, H)
    background(c)
    flour_bag(c)
    recipe_book(c)
    robot(c)
    up = Lifted(c, LIFT)
    flag(up)
    loaf(up)
    wobble(up)
    mitt(up, 382, 372, -12)
    mitt(up, 708, 380, 12, flip=True)
    flourishes(c, up)
    size = save(c, os.path.join(out, 'entry.png'))
    print('wrote entry.png', size, 'bytes')


if __name__ == '__main__':
    main()
