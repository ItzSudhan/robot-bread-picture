"""Writes entry.png: a tiny, floury kitchen robot proudly hugging its very
first sourdough loaf, which rose on one side only, and which it has awarded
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

RX = 596          # the robot's centre line
BASE = 702        # the loaf's flat bottom
XL, XR = 150, 790  # the loaf's ends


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


# ------------------------------------------------------------- the kitchen

def background(c):
    c.full(stops((0, 0), (0, 820), [hexc('F6E0C2'), hexc('FBEBD4'), hexc('F3D3AC')]))
    c.fill(circle(500, 470, 440), hexc('FFF8EA'), alpha=0.85, blur=110)
    for row in range(10):
        y = 30 + row * 84
        off = 0 if row % 2 == 0 else 84
        c.line([(0, y), (W, y)], 2.2, hexc('EACFAD'), alpha=0.45)
        for col in range(-1, 7):
            x = off + col * 168
            c.line([(x, y), (x, y + 84)], 2.2, hexc('EACFAD'), alpha=0.45)
    # butcher-block counter
    c.fill([(0, 840), (W, 840), (W, 950), (0, 950)],
           linear((0, 840), (0, 950), hexc('E3AF74'), hexc('D39858')))
    for x in range(-40, W + 80, 92):
        c.line([(x, 840), (x - 16, 950)], 2.5, hexc('C98B4E'), alpha=0.45)
    c.fill([(0, 835), (W, 835), (W, 846), (0, 846)], hexc('C98E55'), alpha=0.6, blur=3)
    c.fill([(0, 950), (W, 950), (W, H), (0, H)],
           linear((0, 950), (0, H), hexc('B5743F'), hexc('8F5530')))
    c.fill([(0, 948), (W, 948), (W, 957), (0, 957)], hexc('F0C28A'), alpha=0.7)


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


def loaf_shape():
    """A boule that rose on one side only: a towering dome at the left end,
    a flat, slumped bump at the right, all on one flat bottom."""
    dome = [(x, min(y, BASE)) for x, y in egg(316, 512, 176, 196, -112, 0.12, -6)]
    slump = [(x, min(y, BASE)) for x, y in egg(640, 628, 166, 92, -150, 0.12, 4)]
    saddle = [(x, min(y, BASE)) for x, y in ellipse(486, 616, 110, 84)]
    base = rrect(XL, 600, XR, BASE, 50)
    return [dome, saddle, slump, base]


def loaf(c):
    shape = loaf_shape()
    c.fill([[(x + 6, y + 14) for x, y in k] for k in shape], hexc('6E4224'), alpha=0.35, blur=16)
    m = c.fill(shape, radial(300, 380, 440, hexc('EDB46C'), hexc('8E4A1C'), ry=330))
    # volume: a dark underside, a soft shadow where the dome meets the slump
    c.fill(ellipse(470, BASE + 20, 330, 54), hexc('4A230C'), alpha=0.7, blur=24, clip=m)
    c.fill(ellipse(520, 610, 40, 90, rot=0.5), hexc('5A2A0E'), alpha=0.35, blur=22, clip=m)
    # floury tops, like a banneton-proofed sourdough
    c.fill(ellipse(300, 340, 120, 50, rot=-0.2), hexc('F7EAD2'), alpha=0.85, blur=22, clip=m)
    c.fill(ellipse(300, 326, 70, 22, rot=-0.2), WHITE, alpha=0.7, blur=12, clip=m)
    c.fill(ellipse(640, 560, 100, 22), hexc('F7EAD2'), alpha=0.7, blur=12, clip=m)
    dust(c, 300, 340, 100, 36, 46, clip=m, seed=23, alpha=0.6)
    dust(c, 640, 560, 80, 16, 16, clip=m, seed=29, alpha=0.55)
    # the score burst open on the tall side: golden crumb, a proud dark ear
    cut = smooth_open([(176, 452), (214, 390), (276, 352), (350, 350), (420, 392)], 10)
    c.fill(lens(cut, 44), linear((0, 430), (0, 520), hexc('E8A653'), hexc('B86A28')), clip=m)
    ear = [(x - 2, y - 18 * math.sin(math.pi * i / (len(cut) - 1))) for i, (x, y) in enumerate(cut)]
    c.fill(lens(ear, 16), hexc('5E2A0C'), alpha=0.9, clip=m)
    c.fill(lens([(x, y - 4) for x, y in ear], 6), hexc('F2B66A'), alpha=0.85, clip=m)
    # a sad little wrinkle along the side that never rose
    c.line(smooth_open([(560, 668), (620, 660), (690, 664), (760, 672)], 8), 4, hexc('6A3412'), alpha=0.5, clip=m)
    return m


def rosette(c):
    # the first-prize rosette the baker awarded itself, pinned to the dome
    cx, cy = 330, 572
    blue, blue_d = hexc('2F6FD0'), hexc('1F4C96')
    for sx, rot in ((-1, 0.18), (1, -0.18)):
        tail = [(cx + sx * 10, cy + 20), (cx + sx * 46, cy + 20), (cx + sx * 64, cy + 150),
                (cx + sx * 44, cy + 134), (cx + sx * 26, cy + 156)]
        c.fill(transform(tail, rot=rot, ox=cx, oy=cy), blue_d)
    petals = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        petals.append(ellipse(cx + 54 * math.cos(a), cy + 54 * math.sin(a), 22, 14, rot=a))
    c.fill([(x + 3, y + 5) for x, y in circle(cx, cy, 74)], hexc('3A1A08'), alpha=0.35, blur=8)
    c.fill(petals, blue)
    c.fill(circle(cx, cy, 58), blue_d)
    c.fill(circle(cx, cy, 50), radial(cx - 14, cy - 16, 66, hexc('FFE08A'), hexc('E2A631')))
    c.fill(circle(cx, cy, 44), hexc('F7C84E'))
    c.text('1ST', cx, cy - 17, 34, 7.5, hexc('1F3E7A'), align='center', spacing=1.2)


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


def robot_body(c):
    c.fill(ellipse(RX - 20, 904, 300, 22), hexc('8A5A30'), alpha=0.45, blur=16)
    for x in (RX - 40, RX + 40):
        c.fill(rrect(x - 16, 800, x + 16, 892, 10),
               linear((x - 16, 0), (x + 16, 0), hexc('6C7A86'), hexc('3F4A55')))
        c.fill(ellipse(x + (-6 if x < RX else 6), 896, 32, 15),
               linear((0, 880), (0, 912), hexc('5C6B78'), hexc('34404B')))
        dust(c, x, 890, 26, 8, 10, seed=19 + x, alpha=0.7)
    # body, chest puffed out, with a little apron
    bm = c.fill(rrect(RX - 96, 470, RX + 96, 818, 48), linear((RX - 96, 0), (RX + 96, 0), MINT_L, MINT_D))
    c.fill(ellipse(RX - 60, 520, 30, 50), WHITE, alpha=0.35, blur=14, clip=bm)
    apron = smooth_closed([(RX - 62, 522), (RX + 62, 522), (RX + 70, 660), (RX, 720), (RX - 70, 660)], 8)
    c.fill(apron, hexc('FFF8EE'), clip=bm)
    c.line([(RX - 96, 528), (RX + 96, 528)], 7, hexc('F2B6A0'), clip=bm)
    hx, hy = RX, 590
    heart = smooth_closed([(hx, hy + 38), (hx - 30, hy + 8), (hx - 30, hy - 10), (hx - 16, hy - 20),
                           (hx, hy - 8), (hx + 16, hy - 20), (hx + 30, hy - 10), (hx + 30, hy + 8)], 8)
    c.fill(heart, hexc('F48A8A'))
    dust(c, RX - 40, 500, 40, 14, 22, clip=bm, seed=11)
    dust(c, RX + 60, 760, 30, 16, 16, clip=bm, seed=13)
    c.fill(ellipse(RX, 478, 80, 9), WHITE, alpha=0.6, blur=4, clip=bm)
    # flour settled thick on both shoulders and down the front
    for sx, seed in ((-1, 71), (1, 73)):
        c.fill(ellipse(RX + sx * 70, 486, 34, 16), WHITE, alpha=0.8, blur=5, clip=bm)
        dust(c, RX + sx * 70, 490, 30, 14, 20, clip=bm, seed=seed, alpha=0.95)
    for x in (RX - 40, RX + 40):
        dust(c, x, 840, 14, 26, 10, seed=x + 5, alpha=0.85)
    # neck
    c.fill(rrect(RX - 26, 448, RX + 26, 480, 8), hexc('53606C'))
    return bm


def robot_head(c):
    # tipped back a little, chin up: the proudest robot in the kitchen
    ox, oy = RX, 452
    tilt = -7

    def T(pts):
        return transform(pts, rot=tilt, ox=ox, oy=oy)
    head = T(rrect(RX - 134, 236, RX + 134, 456, 70))
    hm = c.fill(head, linear((RX - 134, 236), (RX + 134, 456), MINT_L, MINT_D))
    c.fill(T(ellipse(RX - 84, 270, 52, 24, rot=-0.3)), WHITE, alpha=0.45, blur=14, clip=hm)
    for x in (RX - 138, RX + 138):
        c.fill(T(circle(x, 350, 26)), radial(x - 8, 342, 32, hexc('FFC66B'), hexc('D9822B')))
        c.fill(T(circle(x, 350, 10)), hexc('B5651E'))
        c.fill(T(ellipse(x, 332, 16, 6)), WHITE, alpha=0.75, blur=3)
    sm = c.fill(T(rrect(RX - 108, 262, RX + 108, 430, 48)), linear((0, 262), (0, 430), hexc('24344A'), hexc('121C2A')))
    glow = hexc('8FF4FF')
    # eyes squeezed shut with pride
    for ex in (RX - 50, RX + 50):
        a = T(arc_pts(ex, 344, 28, 24, 200, 340))
        c.line(a, 24, glow, alpha=0.35, blur=8, clip=sm)
        c.line(a, 12, glow, clip=sm)
    # a huge open grin
    grin = T(arc_pts(RX, 366, 46, 40, 0, 180) + [(RX - 46, 366)])
    c.fill(grin, glow, alpha=0.35, blur=8, clip=sm)
    gm = c.fill(grin, glow, clip=sm)
    c.fill(T(ellipse(RX, 394, 24, 11)), hexc('FF8FA8'), clip=gm)
    for bx in (RX - 82, RX + 82):
        c.fill(T(ellipse(bx, 384, 20, 11)), hexc('FF7FA0'), alpha=0.75, blur=6, clip=sm)
    c.fill(T(ellipse(RX - 70, 280, 30, 8, rot=-0.3)), WHITE, alpha=0.22, blur=3, clip=sm)
    # dusted in flour: a swipe across the screen and a mitt-print on the cheek
    c.fill(T(ellipse(RX + 74, 290, 46, 18, rot=0.55)), WHITE, alpha=0.5, blur=9, clip=sm)
    dust(c, *T([(RX + 74, 290)])[0], 34, 14, 18, clip=sm, seed=41, alpha=0.8)
    c.fill(T(ellipse(RX - 120, 300, 18, 28, rot=0.2)), WHITE, alpha=0.75, blur=4, clip=hm)
    dust(c, *T([(RX + 110, 436)])[0], 26, 14, 20, clip=hm, seed=3)
    dust(c, *T([(RX - 110, 250)])[0], 30, 14, 24, clip=hm, seed=5)
    # and a whole puff of it on the top of the head, under the hat
    c.fill(T(ellipse(RX - 40, 244, 90, 14)), WHITE, alpha=0.75, blur=5, clip=hm)
    dust(c, *T([(RX - 40, 246)])[0], 80, 12, 30, clip=hm, seed=77, alpha=0.95)
    # chef's hat, knocked crooked
    hox, hoy = RX + 10, 238
    pts = [(RX - 44, 186, 38), (RX + 8, 164, 46), (RX + 60, 182, 38), (RX + 8, 196, 42)]
    puffs = [transform(circle(x, y, r), rot=-16, ox=hox, oy=hoy) for x, y, r in pts]
    c.fill([transform(circle(x + 5, y + 7, r), rot=-16, ox=hox, oy=hoy) for x, y, r in pts[:3]],
           hexc('B9A58C'), alpha=0.35, blur=8)
    band = transform(rrect(RX - 64, 196, RX + 80, 250, 12), rot=-16, ox=hox, oy=hoy)
    c.fill(puffs, radial(RX - 30, 140, 180, WHITE, hexc('E2DACF')))
    c.fill(band, linear((0, 196), (0, 250), WHITE, hexc('E9E2D7')))
    for px in (RX - 34, RX + 8, RX + 50):
        c.line(transform([(px, 204), (px, 244)], rot=-16, ox=hox, oy=hoy), 3, hexc('DCD3C5'))


def arms_and_mitts(c):
    # one arm stretches all the way under the heavy end; the other props up the slump
    arm(c, [(RX - 90, 520), (RX - 200, 610), (330, 700), (232, 712)])
    arm(c, [(RX + 92, 520), (RX + 150, 610), (RX + 168, 680), (RX + 150, 712)])
    mitt(c, 230, 712, -0.1, flip=False)
    mitt(c, RX + 150, 712, 0.1, flip=True)


def flourishes(c):
    # steam curling off the tall side
    for k, x in enumerate((270, 330, 390)):
        pts = [(x - 40 + 12 * math.sin(t / 6 + k * 1.7), 270 - t * 3) for t in range(0, 30)]
        c.line(smooth_open(pts[::3], 6), 7, WHITE, alpha=0.6, blur=2)
    # ta-da sparkles
    for x, y, r in ((790, 300, 28), (130, 330, 22), (840, 470, 16), (470, 180, 14), (190, 470, 12)):
        c.fill(star4(x, y, r), hexc('FFD978'), alpha=0.55, blur=7)
        c.fill(star4(x, y, r), hexc('FFF7DC'))
    # flour drifting down and puffed up round the feet
    for x, y, r in ((760, 560, 4), (800, 620, 3), (120, 560, 4), (452, 230, 3), (760, 180, 3.5),
                    (840, 380, 3), (150, 640, 3.5)):
        c.fill(circle(x, y, r), WHITE, alpha=0.9)
    for x, y, rx in ((430, 880, 70), (770, 884, 60)):
        c.fill(ellipse(x, y, rx, 14), WHITE, alpha=0.8, blur=8)


def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    c = Canvas(W, H)
    background(c)
    robot_body(c)
    robot_head(c)
    arms_and_mitts(c)
    loaf(c)
    rosette(c)
    mitt(c, 230, 712, -0.1, flip=False)
    mitt(c, RX + 150, 712, 0.1, flip=True)
    flourishes(c)
    size = save(c, os.path.join(out, 'entry.png'))
    print('wrote entry.png', size, 'bytes')


if __name__ == '__main__':
    main()
