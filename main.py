#!/usr/bin/env python3
"""Loaf Achieved (Barely).

One deterministic 1200x900 PNG, drawn with nothing but the Python
standard library: my own scanline rasterizer on a supersampled RGB
buffer, box-downscaled and written out as PNG via zlib/struct.

The scene: a small kitchen robot, apron, face and crooked chef hat
dusted white after losing a war with a flour sack (now tipped over,
spilling a drift across the floor to its feet), proudly hoists a
tilted board overhead. One glowing eye squints with pride. The
golden sourdough, meanwhile, is already sliding off the low edge,
shedding crumbs. Triumph and disaster, same moment, no caption.
"""
import math
import os
import random
import struct
import zlib

W, H = 1200, 900
SS = 2                       # supersampling factor
CW, CH = W * SS, H * SS
rng = random.Random(20261217)

# warm kitchen / teal robot / golden loaf / white flour
WALL_A = (250, 226, 188)
WALL_B = (236, 186, 140)
TILE = (234, 202, 164)
FLOOR = (178, 120, 76)
FLOOR_D = (148, 95, 57)
WOOD = (198, 140, 86)
WOOD_D = (156, 102, 58)
WOOD_L = (220, 168, 110)
CREAM = (255, 246, 226)
FLOUR = (255, 252, 244)
FLOUR_SH = (236, 224, 204)
TEAL = (62, 158, 158)
TEAL_D = (38, 112, 118)
TEAL_L = (124, 204, 198)
CORAL = (240, 110, 88)
CORAL_D = (202, 78, 62)
VISOR = (36, 42, 56)
VISOR_L = (66, 78, 100)
GLOW = (255, 198, 66)
GLOW_L = (255, 234, 166)
LOAF = (208, 140, 68)
LOAF_D = (162, 96, 40)
LOAF_L = (234, 178, 104)
INK = (70, 48, 36)
SACK = (216, 190, 154)
SACK_D = (180, 152, 112)
GREEN = (96, 156, 92)
SHADOW = (150, 96, 58)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class Painter:
    """Tiny scanline rasterizer over a supersampled RGB bytearray."""

    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def span(self, y, x0, x1, color, alpha=255):
        """Fill one horizontal run in supersampled coordinates."""
        if y < 0 or y >= CH:
            return
        x0 = max(0, x0)
        x1 = min(CW, x1)
        if x1 <= x0:
            return
        i = (y * CW + x0) * 3
        n = x1 - x0
        if alpha >= 242:
            self.px[i:i + n * 3] = bytes(color) * n
        else:
            inv = 255 - alpha
            buf = self.px
            r, g, b = color
            for k in range(i, i + n * 3, 3):
                buf[k] = (r * alpha + buf[k] * inv) // 255
                buf[k + 1] = (g * alpha + buf[k + 1] * inv) // 255
                buf[k + 2] = (b * alpha + buf[k + 2] * inv) // 255

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self.span(y, int(x0 * SS), int(x1 * SS), color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        top, bot = int((cy - ry) * SS), int((cy + ry) * SS)
        for y in range(top, bot + 1):
            t = (y / SS - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, int((cx - dx) * SS), int((cx + dx) * SS) + 1,
                      color, alpha)

    def disc(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring_ellipse(self, cx, cy, rx, ry, width, color, alpha=255):
        self.ellipse(cx, cy, rx, ry, color, alpha)
        # caller overpaints the middle; kept explicit at call sites

    def polygon(self, points, color, alpha=255):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        edges = list(zip(pts, pts[1:] + pts[:1]))
        for y in range(int(min(ys)), int(max(ys)) + 1):
            hits = []
            for (ax, ay), (bx, by) in edges:
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    hits.append(ax + (y - ay) * (bx - ax) / (by - ay))
            hits.sort()
            for a, b in zip(hits[::2], hits[1::2]):
                self.span(y, int(a), int(b) + 1, color, alpha)

    def stroke(self, points, width, color, alpha=255):
        """Thick polyline: stamp discs along every segment."""
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            steps = max(2, int(math.hypot(bx - ax, by - ay) / max(2.0, width * 0.22)))
            for s in range(steps + 1):
                t = s / steps
                self.disc(ax + (bx - ax) * t, ay + (by - ay) * t,
                          width / 2, color, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, alpha=255):
        """Elliptical arc stroke, angles in degrees (0 = +x, cw = +y)."""
        steps = max(8, int(abs(a1 - a0) * 1.5))
        pts = []
        for s in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * s / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.stroke(pts, width, color, alpha)

    def rounded(self, x0, y0, x1, y1, r, color, alpha=255):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, color, alpha)

    def rounded_outline(self, x0, y0, x1, y1, r, width, fill, edge):
        self.rounded(x0, y0, x1, y1, r, edge)
        self.rounded(x0 + width, y0 + width, x1 - width, y1 - width,
                     max(2, r - width), fill)

    def tilted_ellipse(self, cx, cy, rx, ry, deg, color, alpha=255):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for s in range(72):
            t = math.tau * s / 72
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        self.polygon(pts, color, alpha)

    def tilted_rect(self, cx, cy, w, h, deg, color, alpha=255):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for ex, ey in ((-w / 2, -h / 2), (w / 2, -h / 2),
                       (w / 2, h / 2), (-w / 2, h / 2)):
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        self.polygon(pts, color, alpha)
        return pts

    def splat(self, cx, cy, r, seed, color=FLOUR, alpha=235):
        """Irregular flour hit: overlapping blobs plus satellite drops."""
        r2 = random.Random(seed)
        for _ in range(9):
            a = r2.uniform(0, math.tau)
            dist = r2.uniform(0, r * 0.55)
            rr = r * r2.uniform(0.35, 0.7)
            self.ellipse(cx + math.cos(a) * dist,
                         cy + math.sin(a) * dist * 0.8,
                         rr, rr * 0.8, color, alpha)
        for _ in range(7):
            a = r2.uniform(0, math.tau)
            dist = r * r2.uniform(1.0, 1.7)
            rr = r * r2.uniform(0.07, 0.16)
            self.disc(cx + math.cos(a) * dist,
                      cy + math.sin(a) * dist * 0.8, rr, color, alpha)

    def sparkle(self, cx, cy, r, color=GLOW):
        pts = []
        for s in range(8):
            a = math.pi / 4 * s - math.pi / 2
            rad = r if s % 2 == 0 else r * 0.22
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.polygon(pts, color)


# 5x7 bitmap glyphs, just enough to label the flour sack
GLYPHS = {
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    " ": ("00000",) * 7,
}


def draw_text(p, text, cx, cy, cell, deg, color):
    """Centred bitmap text, rotated with the sack it is printed on."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    width = len(text) * 6 * cell - cell
    for n, ch in enumerate(text):
        glyph = GLYPHS[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit != "1":
                    continue
                ex = -width / 2 + (n * 6 + gx) * cell
                ey = -3.5 * cell + gy * cell
                px = cx + ex * ca - ey * sa
                py = cy + ex * sa + ey * ca
                p.tilted_rect(px + cell / 2 * ca, py + cell / 2 * sa,
                              cell * 1.04, cell * 1.04, deg, color)


def scene(p):
    # ---------------------------------------------------------- kitchen
    for y in range(0, 700, 4):                     # warm wall gradient
        p.rect(0, y, W, y + 4, mix(WALL_A, WALL_B, y / 760))
    for x in range(0, W, 100):                     # faint wall tiles
        p.rect(x, 0, x + 2, 648, TILE)
    for y in range(60, 648, 84):
        p.rect(0, y, W, y + 2, TILE)

    # window, left, late-afternoon sun
    p.rounded_outline(52, 84, 292, 392, 26, 10, (255, 226, 170), WOOD_D)
    p.disc(228, 146, 34, (255, 196, 92))
    p.polygon([(66, 378), (150, 300), (216, 348), (278, 306), (278, 378)],
              (238, 176, 120))
    p.stroke([(172, 92), (172, 386)], 9, WOOD_D)
    p.stroke([(58, 238), (286, 238)], 9, WOOD_D)
    p.polygon([(52, 84), (106, 84), (94, 252), (52, 288)], CORAL)
    p.polygon([(292, 84), (238, 84), (250, 252), (292, 288)], CORAL)

    # shelf with jars and a plant, right
    p.rect(872, 268, 1148, 288, WOOD_D)
    p.rect(872, 268, 1148, 278, WOOD)
    for jx, jh, jc in [(892, 92, (244, 200, 120)), (962, 118, (226, 150, 110)),
                       (1040, 84, (170, 205, 170))]:
        p.rounded_outline(jx, 268 - jh, jx + 58, 268, 12, 3, jc, INK)
        p.rect(jx + 6, 268 - jh - 14, jx + 52, 268 - jh + 2, CORAL_D)
        p.ellipse(jx + 20, 268 - jh / 2, 9, jh / 3, (255, 255, 255), alpha=90)
    p.polygon([(1108, 268), (1116, 228), (1146, 228), (1154, 268)], CORAL)
    for ang in (-0.9, -0.45, 0, 0.45, 0.9):
        ex, ey = 1131 + math.sin(ang) * 34, 228 - math.cos(ang) * 40
        p.stroke([(1131, 232), (ex, ey)], 7, GREEN)
        p.ellipse(ex, ey, 12, 8, GREEN)
    # hanging utensils
    for ux, kind in [(1096, "ladle"), (1140, "spatula")]:
        p.stroke([(ux, 330), (ux, 394)], 6, INK)
        if kind == "ladle":
            p.ellipse(ux, 414, 21, 23, INK)
            p.ellipse(ux, 414, 17, 19, (198, 202, 210))
        else:
            p.rounded_outline(ux - 19, 392, ux + 19, 446, 8, 3,
                              (198, 202, 210), INK)

    # back counter and cabinets
    p.rect(0, 596, W, 640, WOOD)
    p.rect(0, 596, W, 608, WOOD_L)
    p.rect(0, 640, W, 700, (146, 176, 168))
    for cx in range(30, W, 190):
        p.rounded(cx, 652, cx + 150, 692, 8, (110, 142, 134))
        p.rounded(cx + 4, 656, cx + 146, 688, 6, (146, 176, 168))
        p.disc(cx + 75, 672, 7, WOOD_D)
    p.polygon([(96, 560), (216, 560), (196, 600), (116, 600)], CORAL)
    for ex in (124, 156, 188):                     # bowl of eggs
        p.ellipse(ex, 547, 18, 20, (222, 198, 168))
        p.ellipse(ex, 547, 15, 17, CREAM)
    p.rounded(742, 548, 798, 598, 10, TEAL)        # mug
    p.arc(800, 573, 20, 17, -80, 80, 8, TEAL_D)

    # floor planks with perspective seams and grain
    p.rect(0, 700, W, H, FLOOR)
    for y in range(724, H, 44):
        p.rect(0, y, W, y + 3, FLOOR_D)
    for x in range(-200, W + 200, 170):
        p.stroke([(x, 700), (x - 90, H)], 3, FLOOR_D, alpha=150)
    for _ in range(220):
        x, y = rng.uniform(0, W), rng.uniform(706, H)
        p.stroke([(x, y), (x + rng.uniform(8, 34), y + rng.uniform(-2, 2))],
                 2, FLOOR_D, alpha=rng.randint(50, 110))
    p.ellipse(505, 848, 265, 42, mix(FLOOR, SHADOW, 0.55))  # shadow pool
    p.ellipse(1005, 842, 170, 34, mix(FLOOR, SHADOW, 0.45))

    # ------------------------------------------- the defeated flour sack
    # tipped 24 degrees, mouth up-left, flour spilling toward the robot
    sack_cx, sack_cy, tilt = 1006, 688, 24
    p.tilted_rect(sack_cx, sack_cy, 238, 312, tilt, SACK_D)
    p.tilted_rect(sack_cx, sack_cy, 226, 300, tilt, SACK)
    a = math.radians(tilt)
    def sack_pt(ex, ey):
        return (sack_cx + ex * math.cos(a) - ey * math.sin(a),
                sack_cy + ex * math.sin(a) + ey * math.cos(a))
    cuff = [sack_pt(-113, -150), sack_pt(113, -150),
            sack_pt(106, -96), sack_pt(-106, -96)]
    p.polygon(cuff, SACK_D)
    mx, my = sack_pt(0, -152)
    p.tilted_ellipse(mx, my, 92, 27, tilt, FLOUR)          # flour mouth
    p.tilted_ellipse(mx, my, 70, 18, tilt, FLOUR_SH)
    for _ in range(70):                                    # burlap weave
        ex, ey = rng.uniform(-104, 104), rng.uniform(-88, 140)
        x1, y1 = sack_pt(ex, ey)
        x2, y2 = sack_pt(ex + rng.uniform(7, 18), ey)
        p.stroke([(x1, y1), (x2, y2)], 2, SACK_D, alpha=110)
    lx, ly = sack_pt(0, 26)
    p.tilted_rect(lx, ly, 142, 96, tilt, SACK_D)
    p.tilted_rect(lx, ly, 134, 88, tilt, CREAM)
    tx, ty = sack_pt(0, 12)
    draw_text(p, "FLOUR", tx, ty, 4.4, tilt, INK)
    tx, ty = sack_pt(0, 52)
    draw_text(p, "5 kg", tx, ty, 3.0, tilt, (140, 112, 84))
    for _ in range(26):                                    # dust on sack
        ex, ey = rng.uniform(-108, 108), rng.uniform(-140, 142)
        x, y = sack_pt(ex, ey)
        p.disc(x, y, rng.uniform(3, 12), FLOUR, alpha=150)
    # spilled drift crawling from the sack to the robot's boots
    for cx, cy, r in [(905, 816, 98), (812, 842, 80), (712, 858, 62),
                      (982, 784, 72), (640, 870, 44)]:
        p.ellipse(cx, cy, r, r * 0.34, FLOUR)
        p.ellipse(cx, cy - r * 0.12, r * 0.62, r * 0.26, FLOUR_SH, alpha=130)
    p.splat(858, 764, 34, seed=11)
    p.splat(762, 814, 26, seed=12)

    # rolling pin abandoned on the floor, left
    p.stroke([(120, 838), (300, 806)], 30, WOOD)
    p.stroke([(120, 838), (300, 806)], 12, WOOD_L)
    p.stroke([(92, 844), (128, 838)], 13, WOOD_D)
    p.stroke([(294, 807), (332, 800)], 13, WOOD_D)
    p.splat(210, 820, 22, seed=13)

    # ------------------------------------------------------------ robot
    RX = 470
    for lx, floury in [(398, False), (520, True)]:         # legs + boots
        p.rounded(lx, 742, lx + 52, 826, 16, TEAL_D)
        p.ellipse(lx + 33, 834, 50, 23, CORAL_D)
        p.ellipse(lx + 33, 828, 50, 20, CORAL)
        if floury:
            p.splat(lx + 36, 830, 26, seed=21)
    for fx, fy, fr in [(700, 868, 20), (628, 850, 18), (566, 870, 18)]:
        p.ellipse(fx, fy, fr, fr * 0.5, FLOUR, alpha=205)  # floury prints

    # torso
    p.rounded_outline(RX - 138, 468, RX + 138, 776, 58, 6, TEAL, TEAL_D)
    p.ellipse(RX - 112, 622, 20, 128, mix(TEAL, TEAL_L, 0.35))
    for ry in (520, 730):
        for rx in (RX - 112, RX + 112):
            p.disc(rx, ry, 7, TEAL_D)

    # apron: main casualty of the flour war
    p.polygon([(RX - 96, 512), (RX + 96, 512), (RX + 118, 764),
               (RX - 118, 764)], (216, 196, 168))
    p.polygon([(RX - 92, 516), (RX + 92, 516), (RX + 113, 760),
               (RX - 113, 760)], CREAM)
    p.stroke([(RX - 96, 512), (RX - 60, 466)], 13, CORAL)  # neck straps
    p.stroke([(RX + 96, 512), (RX + 60, 466)], 13, CORAL)
    p.rect(RX - 116, 586, RX + 116, 604, CORAL)            # waist tie
    p.rounded_outline(RX - 58, 648, RX + 58, 736, 14, 4,
                      (250, 238, 214), (216, 196, 168))    # pocket
    p.stroke([(RX + 30, 652), (RX + 52, 608)], 9, WOOD_D)  # spoon
    p.ellipse(RX + 53, 600, 14, 15, WOOD)
    p.splat(RX - 52, 556, 40, seed=31)
    p.splat(RX + 66, 700, 34, seed=32)
    p.splat(RX + 8, 628, 24, seed=33)
    hx, hy = RX - 66, 690                                  # white handprint
    p.ellipse(hx, hy, 18, 20, FLOUR, alpha=242)
    for i, dx in enumerate((-20, -8, 5, 17)):
        p.stroke([(hx + dx, hy - 8),
                  (hx + dx * 1.25, hy - 34 - (i % 2) * 6)],
                 9, FLOUR, alpha=242)

    # arms straining up to the board (board + hands painted over them)
    for shoulder, elbow, hand in [((RX - 122, 540), (238, 664), (272, 586)),
                                  ((RX + 122, 540), (714, 698), (852, 660))]:
        p.stroke([shoulder, elbow, hand], 44, TEAL_D)
        p.stroke([shoulder, elbow, hand], 32, TEAL)
        for jx, jy, jr in (shoulder + (34,), elbow + (27,)):
            p.disc(jx, jy, jr, CORAL_D)
            p.disc(jx, jy, jr - 5, CORAL)
        p.splat(elbow[0] + 8, elbow[1] - 14, 17, seed=int(elbow[0]) % 97)

    # head: rounded tin, side knobs, one antenna light
    for kx in (RX - 174, RX + 174):
        p.disc(kx, 352, 25, CORAL_D)
        p.disc(kx, 352, 20, CORAL)
    p.rounded_outline(RX - 168, 196, RX + 168, 486, 74, 6, TEAL, TEAL_D)
    p.ellipse(RX - 140, 340, 22, 108, mix(TEAL, TEAL_L, 0.3))
    p.stroke([(RX + 128, 216), (RX + 168, 152)], 9, TEAL_D)
    p.disc(RX + 169, 139, 19, CORAL_D)
    p.disc(RX + 169, 139, 15, GLOW)

    # chef hat knocked crooked, dusted white
    for cx, cy, r in [(RX - 118, 150, 72), (RX - 28, 112, 86),
                      (RX + 66, 140, 70), (RX - 72, 168, 66),
                      (RX + 18, 166, 66)]:
        p.disc(cx, cy, r, (216, 196, 168))
        p.disc(cx, cy, r - 4, CREAM)
    p.tilted_rect(RX - 26, 196, 238, 58, 7, (216, 196, 168))
    p.tilted_rect(RX - 26, 194, 230, 50, 7, (250, 240, 220))
    for _ in range(30):
        p.disc(rng.uniform(RX - 180, RX + 130), rng.uniform(48, 214),
               rng.uniform(3, 12), FLOUR, alpha=185)

    # face screen
    p.rounded_outline(RX - 132, 252, RX + 132, 442, 56, 6, VISOR, TEAL_D)
    p.rounded(RX - 126, 258, RX + 126, 330, 50, mix(VISOR, VISOR_L, 0.35))
    # THE eye: one glowing amber squint of pure pride, with a soft halo
    for width, alpha in ((46, 30), (36, 55)):
        p.arc(RX, 352, 78, 54, 192, 348, width, GLOW, alpha=alpha)
    p.arc(RX, 352, 80, 56, 192, 348, 17, GLOW)
    p.arc(RX, 352, 80, 56, 208, 332, 8, GLOW_L)
    p.stroke([(RX - 84, 338), (RX - 106, 322)], 10, GLOW)  # eyelid ticks
    p.stroke([(RX + 84, 338), (RX + 106, 322)], 10, GLOW)
    p.arc(RX, 392, 34, 26, 25, 155, 10, GLOW)              # smug smile
    for vx in (-92, 92):                                   # blush
        p.ellipse(RX + vx, 402, 23, 15, CORAL, alpha=150)
    p.splat(RX + 104, 286, 34, seed=41)                    # direct hit
    p.splat(RX - 138, 452, 26, seed=42)
    p.splat(RX - 96, 232, 20, seed=43)

    # -------------------------------------- tilted board + escaping loaf
    # board slopes down to the right; the loaf rides the low edge
    board = [(205, 536), (912, 628), (912, 690), (205, 598)]
    p.polygon(board, WOOD_D)
    inner = [(211, 542), (906, 634), (906, 684), (211, 592)]
    p.polygon(inner, WOOD)
    p.polygon([(211, 542), (906, 634), (906, 650), (211, 558)], WOOD_L)
    p.stroke([(240, 578), (880, 666)], 3, WOOD_D, alpha=130)
    for _ in range(46):                                    # flour on board
        t = rng.random()
        x = 230 + t * 650
        y = 544 + t * 88 + rng.uniform(2, 26)
        p.ellipse(x, y, rng.uniform(2, 9), rng.uniform(1.5, 5),
                  FLOUR, alpha=190)

    # the sourdough: golden boule, scored, tilted, halfway off the edge
    p.ellipse(790, 618, 140, 20, (120, 76, 40), alpha=110)  # contact shadow
    p.tilted_ellipse(784, 530, 154, 98, 13, LOAF_D)
    p.tilted_ellipse(784, 518, 154, 98, 13, LOAF)
    p.tilted_ellipse(748, 476, 96, 44, 13, mix(LOAF, LOAF_L, 0.45))
    p.arc(784, 524, 138, 84, 18, 150, 15, LOAF_D, alpha=165)  # toasted base
    for sx, sy in [(668, 484), (730, 464), (794, 464)]:      # scoring
        slash = [(sx, sy), (sx + 28, sy + 22), (sx + 64, sy + 34)]
        p.stroke([(x, y + 7) for x, y in slash], 15, LOAF_D)
        p.stroke(slash, 13, CREAM)
        p.stroke([(x, y - 3) for x, y in slash], 6, (255, 252, 240))
    for _ in range(90):                                       # crust dust
        x, y = rng.gauss(784, 82), rng.gauss(514, 50)
        if ((x - 784) / 148) ** 2 + ((y - 518) / 92) ** 2 < 0.9:
            col = FLOUR if rng.random() < 0.55 else LOAF_D
            p.disc(x, y, rng.uniform(2, 6), col, alpha=170)

    # hands gripping the board edges, fingers curled over the top
    for hx, hy, flip in [(272, 586, 1), (852, 660, -1)]:
        p.disc(hx, hy, 38, TEAL_D)
        p.disc(hx, hy, 33, TEAL)
        for i in range(3):
            fx = hx + flip * (i * 19 - 6)
            p.stroke([(fx, hy - 14), (fx + flip * 22, hy - 36)], 15, TEAL)
            p.disc(fx + flip * 22, hy - 38, 10, TEAL_D)
            p.disc(fx + flip * 22, hy - 38, 7, TEAL_L)
        p.splat(hx + 10, hy + 8, 15, seed=int(hx) % 89)

    # crumbs and motion arcs as the loaf escapes rightward
    for cx, cy, r in [(938, 612, 10), (962, 656, 8), (934, 700, 7),
                      (966, 732, 6), (944, 772, 5)]:
        p.disc(cx, cy, r, LOAF)
        p.disc(cx - r * 0.3, cy - r * 0.3, r * 0.55, LOAF_L)
    for i, (ax, ay) in enumerate([(918, 478), (950, 528), (968, 580)]):
        p.arc(ax, ay, 42, 42, 300, 30, 7, CORAL, alpha=200 - i * 45)
    p.sparkle(884, 356, 26)
    p.sparkle(950, 424, 18)
    p.sparkle(238, 420, 20)
    p.sparkle(302, 330, 14)

    # flour dust hanging in the air
    for cx, cy, r, alpha in [(668, 286, 74, 24), (282, 536, 64, 20),
                             (896, 624, 78, 26)]:
        for _ in range(7):
            a = rng.uniform(0, math.tau)
            dist = rng.uniform(0, r * 0.6)
            rr = r * rng.uniform(0.3, 0.6)
            p.ellipse(cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.7,
                      rr, rr * 0.75, FLOUR, alpha=alpha)
    for _ in range(340):
        x, y = rng.gauss(560, 330), rng.gauss(470, 260)
        if 0 <= x < W and 0 <= y < H:
            p.disc(x, y, rng.uniform(1.2, 4.2), FLOUR,
                   alpha=rng.randint(90, 220))


def downscale(p):
    """Box-average the supersampled buffer down to W x H."""
    src, out = p.px, bytearray(W * H * 3)
    row = CW * 3
    for y in range(H):
        top = (y * SS) * row
        dst = y * W * 3
        for x in range(W):
            i = top + x * SS * 3
            j = dst + x * 3
            out[j] = (src[i] + src[i + 3] + src[i + row] +
                      src[i + row + 3]) >> 2
            out[j + 1] = (src[i + 1] + src[i + 4] + src[i + row + 1] +
                          src[i + row + 4]) >> 2
            out[j + 2] = (src[i + 2] + src[i + 5] + src[i + row + 2] +
                          src[i + row + 5]) >> 2
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    painter = Painter()
    scene(painter)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale(painter))


if __name__ == "__main__":
    main()
