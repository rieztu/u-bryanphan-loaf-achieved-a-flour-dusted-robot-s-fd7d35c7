#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's triumph.

Draws one deterministic PNG with PIL: a small earnest kitchen robot,
apron and face dusted white after losing a war with a flour sack,
proudly lifting a tilted sourdough loaf that is already sliding off
its board. No big caption -- the squinting glowing eye, the flour
everywhere and the escaping loaf tell the joke at thumbnail size.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 900
SS = 2  # supersample, then downscale for smooth edges
rng = random.Random(20261217)

# palette -- warm kitchen, teal robot, golden loaf, white flour
WALL_TOP = (250, 226, 188)
WALL_BOT = (238, 190, 145)
TILE = (232, 198, 160)
FLOOR = (178, 120, 76)
FLOOR_DARK = (150, 97, 59)
WOOD = (196, 138, 84)
WOOD_DARK = (158, 104, 60)
CREAM = (255, 246, 226)
FLOUR = (255, 252, 244)
FLOUR_SHADE = (238, 228, 210)
TEAL = (62, 158, 158)
TEAL_DARK = (40, 116, 122)
TEAL_LIGHT = (116, 199, 194)
CORAL = (240, 110, 88)
CORAL_DARK = (205, 80, 64)
VISOR = (38, 44, 58)
VISOR_LIGHT = (62, 74, 96)
GLOW = (255, 196, 64)
LOAF = (206, 138, 66)
LOAF_DARK = (164, 98, 42)
LOAF_LIGHT = (232, 176, 102)
INK = (70, 48, 36)
SACK = (214, 188, 152)
SACK_DARK = (182, 154, 114)
GREEN = (96, 156, 92)

img = Image.new("RGB", (W * SS, H * SS), WALL_TOP)
d = ImageDraw.Draw(img, "RGBA")


def s(v):
    return v * SS


def box(b):
    return [s(v) for v in b]


def pts(p):
    return [(s(x), s(y)) for x, y in p]


def ell(b, **kw):
    d.ellipse(box(b), **kw)


def rrect(b, r, **kw):
    d.rounded_rectangle(box(b), radius=s(r), **kw)


def rect(b, **kw):
    d.rectangle(box(b), **kw)


def poly(p, **kw):
    d.polygon(pts(p), **kw)


def line(p, wdt, fill):
    d.line(pts(p), width=int(s(wdt)), fill=fill, joint="curve")
    for x, y in (p[0], p[-1]):  # round caps
        r = wdt / 2
        ell([x - r, y - r, x + r, y + r], fill=fill)


def arc(b, a0, a1, wdt, fill):
    d.arc(box(b), a0, a1, fill=fill, width=int(s(wdt)))


def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def splat(cx, cy, r, color=FLOUR, alpha=235, seed=1):
    """Irregular flour splat: a blob of overlapping circles + droplets."""
    r2 = random.Random(seed)
    for _ in range(9):
        a = r2.uniform(0, math.tau)
        dist = r2.uniform(0, r * 0.55)
        rr = r * r2.uniform(0.35, 0.7)
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.8
        ell([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8],
            fill=color + (alpha,))
    for _ in range(7):
        a = r2.uniform(0, math.tau)
        dist = r * r2.uniform(1.0, 1.7)
        rr = r * r2.uniform(0.07, 0.16)
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.8
        ell([x - rr, y - rr, x + rr, y + rr], fill=color + (alpha,))


def puff(cx, cy, r, alpha=90, seed=2):
    """Soft flour-dust cloud, drawn blurred on its own layer."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    r2 = random.Random(seed)
    for _ in range(12):
        a = r2.uniform(0, math.tau)
        dist = r2.uniform(0, r * 0.6)
        rr = r * r2.uniform(0.4, 0.85)
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.7
        ld.ellipse(box([x - rr, y - rr * 0.75, x + rr, y + rr * 0.75]),
                   fill=FLOUR + (alpha,))
    img.paste(Image.alpha_composite(
        Image.new("RGBA", img.size, (0, 0, 0, 0)),
        layer.filter(ImageFilter.GaussianBlur(s(9)))), (0, 0),
        layer.filter(ImageFilter.GaussianBlur(s(9))))


def sparkle(cx, cy, r, color=GLOW):
    poly([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
          (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
          (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
          (cx - r * 0.22, cy - r * 0.22)], fill=color + (255,))


# ---------------------------------------------------------------- kitchen
for y in range(H):  # warm wall gradient
    t = y / H
    d.line([(0, s(y)), (s(W), s(y))], fill=lerp(WALL_TOP, WALL_BOT, t))
for x in range(0, W, 100):  # faint wall tiles
    line([(x, 0), (x, 648)], 2, TILE + (110,))
for y in range(60, 648, 84):
    line([(0, y), (W, y)], 2, TILE + (90,))

# window, left, late-afternoon light
rrect([52, 84, 292, 392], 26, fill=(255, 214, 150), outline=WOOD_DARK,
      width=int(s(10)))
rect([66, 98, 278, 378], fill=(255, 226, 170))
ell([196, 112, 262, 178], fill=(255, 196, 92))          # sun
poly([(66, 378), (150, 300), (216, 348), (278, 306), (278, 378)],
     fill=(238, 176, 120))                              # rooftops/hills
line([(172, 92), (172, 386)], 9, WOOD_DARK + (255,))
line([(58, 238), (286, 238)], 9, WOOD_DARK + (255,))
poly([(52, 84), (104, 84), (92, 250), (52, 286)], fill=CORAL + (235,))
poly([(292, 84), (240, 84), (252, 250), (292, 286)], fill=CORAL + (235,))
# light shaft spilling toward the robot
shaft = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(shaft).polygon(
    pts([(90, 392), (290, 392), (620, 700), (300, 720)]),
    fill=(255, 224, 160, 46))
img.paste(shaft.filter(ImageFilter.GaussianBlur(s(16))), (0, 0),
          shaft.filter(ImageFilter.GaussianBlur(s(16))))
d = ImageDraw.Draw(img, "RGBA")

# shelf with jars, right
rect([872, 268, 1148, 288], fill=WOOD_DARK)
rect([872, 268, 1148, 278], fill=WOOD)
for jx, jh, jc in [(892, 92, (244, 200, 120)), (962, 118, (226, 150, 110)),
                   (1040, 84, (170, 205, 170))]:
    rrect([jx, 268 - jh, jx + 58, 268], 12, fill=jc + (255,),
          outline=INK + (90,), width=int(s(3)))
    rect([jx + 6, 268 - jh - 14, jx + 52, 268 - jh + 2], fill=CORAL_DARK)
    ell([jx + 10, 268 - jh + 16, jx + 30, 268 - 26],
        fill=(255, 255, 255, 70))
# little plant on the shelf
poly([(1108, 268), (1116, 228), (1146, 228), (1154, 268)], fill=CORAL)
for a in (-0.9, -0.45, 0, 0.45, 0.9):
    ex, ey = 1131 + math.sin(a) * 34, 228 - math.cos(a) * 40
    line([(1131, 232), (ex, ey)], 7, GREEN + (255,))
    ell([ex - 11, ey - 8, ex + 11, ey + 8], fill=GREEN + (255,))

# hanging utensils, far right
for ux, kind in [(1096, "ladle"), (1140, "spatula")]:
    line([(ux, 330), (ux, 392)], 6, INK + (200,))
    if kind == "ladle":
        ell([ux - 20, 392, ux + 20, 436], fill=(196, 200, 208),
            outline=INK + (120,), width=int(s(3)))
    else:
        rrect([ux - 19, 392, ux + 19, 446], 8, fill=(196, 200, 208),
              outline=INK + (120,), width=int(s(3)))

# back counter + cabinets
rect([0, 596, W, 640], fill=WOOD)
rect([0, 596, W, 608], fill=(216, 164, 108))
rect([0, 640, W, 700], fill=(146, 176, 168))
for cx in range(30, W, 190):
    rrect([cx, 652, cx + 150, 692], 8, outline=(110, 142, 134, 255),
          width=int(s(4)))
    ell([cx + 68, 666, cx + 82, 680], fill=WOOD_DARK)
# bowl of eggs on the counter, left; a mug, right
poly([(96, 560), (216, 560), (196, 600), (116, 600)], fill=CORAL)
for ex in (124, 156, 188):
    ell([ex - 17, 528, ex + 17, 566], fill=CREAM,
        outline=(222, 198, 168, 255), width=int(s(3)))
rrect([742, 548, 798, 598], 10, fill=TEAL)
arc([784, 558, 824, 590], -80, 80, 8, TEAL_DARK + (255,))

# floor: planks with perspective seams
rect([0, 700, W, H], fill=FLOOR)
for i, y in enumerate(range(724, H, 44)):
    line([(0, y), (W, y)], 3, FLOOR_DARK + (160,))
for x in range(-200, W + 200, 170):
    line([(x, 700), (x - 90, H)], 3, FLOOR_DARK + (110,))
for _ in range(260):  # wood grain speckle
    x, y = rng.uniform(0, W), rng.uniform(706, H)
    ln = rng.uniform(8, 34)
    line([(x, y), (x + ln, y + rng.uniform(-2, 2))], 2,
         FLOOR_DARK + (rng.randint(40, 100),))

# soft shadow pool under the hero
shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(shadow).ellipse(box([250, 800, 760, 892]),
                               fill=(96, 58, 34, 120))
img.paste(shadow.filter(ImageFilter.GaussianBlur(s(14))), (0, 0),
          shadow.filter(ImageFilter.GaussianBlur(s(14))))
d = ImageDraw.Draw(img, "RGBA")

# ------------------------------------------------- the defeated flour sack
sack = Image.new("RGBA", (s(340), s(420)), (0, 0, 0, 0))
sd = ImageDraw.Draw(sack, "RGBA")


def sbox(b):
    return [v * SS for v in b]


sd.rounded_rectangle(sbox([70, 90, 300, 400]), radius=s(34),
                     fill=SACK + (255,), outline=SACK_DARK + (255,),
                     width=int(s(5)))
sd.polygon([(s(70), s(150)), (s(300), s(150)), (s(292), s(96)),
            (s(80), s(96))], fill=SACK_DARK + (255,))   # folded cuff
sd.ellipse(sbox([96, 74, 276, 128]), fill=FLOUR + (255,))  # flour mouth
for _ in range(60):  # burlap weave
    x, y = rng.uniform(82, 290), rng.uniform(160, 390)
    sd.line([(s(x), s(y)), (s(x + rng.uniform(6, 18)), s(y))],
            fill=SACK_DARK + (90,), width=int(s(2)))
sd.rounded_rectangle(sbox([118, 210, 254, 300]), radius=s(10),
                     fill=CREAM + (255,), outline=SACK_DARK + (255,),
                     width=int(s(3)))
try:
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(s(34)))
    small = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(s(19)))
except OSError:
    font = small = ImageFont.load_default()
sd.text((s(186), s(238)), "FLOUR", font=font, anchor="mm", fill=INK)
sd.text((s(186), s(272)), "5 kg", font=small, anchor="mm",
        fill=(140, 112, 84))
for _ in range(26):  # flour dusted over the sack itself
    x, y = rng.uniform(76, 296), rng.uniform(96, 396)
    r = rng.uniform(3, 13)
    sd.ellipse(sbox([x - r, y - r, x + r, y + r]), fill=FLOUR + (150,))
sack = sack.rotate(24, resample=Image.BICUBIC, expand=True)  # tipped over
sack = sack.resize((int(sack.width * 0.84), int(sack.height * 0.84)),
                   Image.LANCZOS)
img.paste(sack, (s(868), s(492)), sack)
d = ImageDraw.Draw(img, "RGBA")
# spilled flour: a drift from the sack mouth toward the robot's feet
for cx, cy, r in [(905, 812, 95), (812, 838, 78), (712, 856, 60),
                  (980, 780, 70), (640, 868, 42)]:
    ell([cx - r, cy - r * 0.34, cx + r, cy + r * 0.34], fill=FLOUR)
    ell([cx - r * 0.6, cy - r * 0.4, cx + r * 0.6, cy + r * 0.2],
        fill=FLOUR_SHADE + (120,))
splat(858, 760, 34, seed=11)
splat(760, 812, 26, seed=12)

# rolling pin abandoned on the floor, left
line([(120, 838), (300, 806)], 30, WOOD + (255,))
line([(120, 838), (300, 806)], 12, (216, 164, 108, 255))
line([(92, 844), (126, 838)], 13, WOOD_DARK + (255,))
line([(296, 807), (332, 800)], 13, WOOD_DARK + (255,))
splat(210, 820, 22, seed=13)

# ------------------------------------------------------------------- robot
RX = 470  # robot centre x
# stubby legs and boots, one foot planted in the flour
for lx, floury in [(398, False), (520, True)]:
    rrect([lx, 742, lx + 52, 824], 16, fill=TEAL_DARK)
    ell([lx - 16, 812, lx + 82, 856], fill=CORAL_DARK)
    ell([lx - 16, 812, lx + 82, 840], fill=CORAL)
    if floury:
        splat(lx + 34, 828, 26, seed=21)
# floury footprints trailing from the sack to the robot
for fx, fy, fr in [(700, 866, 20), (628, 848, 18), (566, 868, 18)]:
    ell([fx - fr, fy - fr * 0.5, fx + fr, fy + fr * 0.5],
        fill=FLOUR + (200,))

# torso
rrect([RX - 138, 468, RX + 138, 776], 58, fill=TEAL,
      outline=TEAL_DARK, width=int(s(6)))
rrect([RX - 138, 468, RX - 92, 776], 58, fill=TEAL_LIGHT + (90,))
for ry in (520, 730):  # rivets
    for rx in (RX - 112, RX + 112):
        ell([rx - 7, ry - 7, rx + 7, ry + 7], fill=TEAL_DARK)

# apron: the main casualty of the flour war
poly([(RX - 96, 512), (RX + 96, 512), (RX + 118, 764), (RX - 118, 764)],
     fill=CREAM, outline=(216, 196, 168, 255), width=int(s(4)))
line([(RX - 96, 512), (RX - 60, 466)], 13, CORAL + (255,))   # neck straps
line([(RX + 96, 512), (RX + 60, 466)], 13, CORAL + (255,))
rect([RX - 118, 586, RX + 118, 604], fill=CORAL)             # waist tie
rrect([RX - 58, 648, RX + 58, 736], 14, fill=(250, 238, 214),
      outline=(216, 196, 168, 255), width=int(s(4)))         # pocket
line([(RX + 30, 652), (RX + 52, 606)], 9, WOOD_DARK + (255,))  # spoon
ell([RX + 40, 588, RX + 66, 616], fill=WOOD)
splat(RX - 52, 560, 40, seed=31)                             # flour hits
splat(RX + 66, 700, 34, seed=32)
splat(RX + 8, 626, 24, seed=33)
# a white handprint slapped on the apron
hx, hy = RX - 66, 688
ell([hx - 17, hy - 14, hx + 17, hy + 20], fill=FLOUR + (240,))
for i, dx in enumerate((-20, -8, 5, 17)):
    line([(hx + dx, hy - 8), (hx + dx * 1.25, hy - 34 - (i % 2) * 6)],
         9, FLOUR + (240,))

# arms raised, straining under the board (drawn before board + hands)
for shoulder, elbow, hand in [((RX - 122, 540), (238, 662), (272, 562)),
                              ((RX + 122, 540), (712, 694), (852, 636))]:
    line([shoulder, elbow, hand], 44, TEAL_DARK + (255,))
    line([shoulder, elbow, hand], 32, TEAL + (255,))
    ell([elbow[0] - 27, elbow[1] - 27, elbow[0] + 27, elbow[1] + 27],
        fill=CORAL, outline=CORAL_DARK, width=int(s(5)))
    ell([shoulder[0] - 34, shoulder[1] - 34, shoulder[0] + 34,
         shoulder[1] + 34], fill=CORAL, outline=CORAL_DARK,
        width=int(s(5)))
    splat(elbow[0] + 8, elbow[1] - 14, 17, seed=int(elbow[0]) % 97)

# head: big rounded tin, side knobs, one antenna light
ell([RX - 196, 318, RX - 152, 386], fill=CORAL, outline=CORAL_DARK,
    width=int(s(5)))
ell([RX + 152, 318, RX + 196, 386], fill=CORAL, outline=CORAL_DARK,
    width=int(s(5)))
rrect([RX - 168, 196, RX + 168, 486], 74, fill=TEAL,
      outline=TEAL_DARK, width=int(s(6)))
rrect([RX - 168, 196, RX - 104, 486], 74, fill=TEAL_LIGHT + (80,))
line([(RX + 128, 214), (RX + 168, 150)], 9, TEAL_DARK + (255,))
ell([RX + 152, 122, RX + 186, 156], fill=GLOW, outline=CORAL_DARK,
    width=int(s(4)))
# chef hat, knocked crooked, dusted white
hat = Image.new("RGBA", (s(420), s(240)), (0, 0, 0, 0))
hd = ImageDraw.Draw(hat, "RGBA")
for cx, cy, r in [(120, 120, 74), (210, 86, 88), (300, 120, 74),
                  (166, 140, 70), (256, 140, 70)]:
    hd.ellipse(sbox([cx - r, cy - r, cx + r, cy + r]), fill=CREAM + (255,),
               outline=(216, 196, 168, 255), width=int(s(4)))
hd.rounded_rectangle(sbox([96, 150, 326, 216]), radius=s(18),
                     fill=(250, 240, 220, 255),
                     outline=(216, 196, 168, 255), width=int(s(4)))
for _ in range(30):
    x, y = rng.uniform(60, 360), rng.uniform(30, 200)
    r = rng.uniform(3, 12)
    hd.ellipse(sbox([x - r, y - r, x + r, y + r]), fill=FLOUR + (190,))
hat = hat.rotate(9, resample=Image.BICUBIC, expand=True)
img.paste(hat, (s(RX - 216), s(28)), hat)
d = ImageDraw.Draw(img, "RGBA")

# face screen
rrect([RX - 132, 252, RX + 132, 442], 56, fill=VISOR,
      outline=TEAL_DARK, width=int(s(6)))
rrect([RX - 132, 252, RX + 132, 330], 56, fill=VISOR_LIGHT + (70,))
# THE eye: one glowing amber squint of pure pride (happy arc + glow)
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.arc(box([RX - 78, 288, RX + 78, 404]), 195, 345, fill=GLOW + (255,),
       width=int(s(30)))
img.paste(glow.filter(ImageFilter.GaussianBlur(s(13))), (0, 0),
          glow.filter(ImageFilter.GaussianBlur(s(13))))
d = ImageDraw.Draw(img, "RGBA")
arc([RX - 80, 292, RX + 80, 410], 192, 348, 31, GLOW + (255,))
arc([RX - 80, 292, RX + 80, 410], 208, 332, 11, (255, 232, 160, 255))
# eyelid ticks at the ends of the squint, and a smug little smile
line([(RX - 84, 336), (RX - 104, 322)], 10, GLOW + (255,))
line([(RX + 84, 336), (RX + 104, 322)], 10, GLOW + (255,))
arc([RX - 34, 374, RX + 34, 426], 25, 155, 10, GLOW + (255,))
for vx in (-92, 92):  # blushing cheeks
    ell([RX + vx - 22, 388, RX + vx + 22, 416], fill=CORAL + (150,))
# flour splat across one corner of the face -- he took a direct hit
splat(RX + 104, 286, 34, seed=41)
splat(RX - 138, 452, 26, seed=42)
splat(RX - 96, 232, 20, seed=43)

# ------------------------------------------- board + escaping sourdough
board = Image.new("RGBA", (s(760), s(420)), (0, 0, 0, 0))
bd = ImageDraw.Draw(board, "RGBA")
bd.rounded_rectangle(sbox([80, 292, 680, 346]), radius=s(25),
                     fill=WOOD + (255,), outline=WOOD_DARK + (255,),
                     width=int(s(6)))
bd.rounded_rectangle(sbox([80, 292, 680, 314]), radius=s(18),
                     fill=(216, 164, 108, 255))
for gy in (324, 336):  # wood grain
    bd.line([(s(102), s(gy)), (s(658), s(gy + rng.randint(-4, 4)))],
            fill=WOOD_DARK + (130,), width=int(s(3)))
for _ in range(46):  # flour dusting on the board
    x, y = rng.uniform(100, 660), rng.uniform(296, 342)
    r = rng.uniform(2, 9)
    bd.ellipse(sbox([x - r, y - r * 0.6, x + r, y + r * 0.6]),
               fill=FLOUR + (190,))

# the loaf: golden boule, scored, tilted, sliding off the low edge
loaf = Image.new("RGBA", (s(400), s(310)), (0, 0, 0, 0))
ld = ImageDraw.Draw(loaf, "RGBA")
ld.ellipse(sbox([44, 62, 356, 282]), fill=LOAF_DARK + (255,))
ld.ellipse(sbox([44, 42, 356, 264]), fill=LOAF + (255,),
           outline=LOAF_DARK + (255,), width=int(s(5)))
ld.ellipse(sbox([92, 56, 292, 156]), fill=LOAF_LIGHT + (80,))
ld.arc(sbox([62, 104, 338, 278]), 16, 164, fill=LOAF_DARK + (170,),
       width=int(s(15)))  # toasted bottom crust
ld.arc(sbox([70, 58, 330, 240]), 196, 300, fill=(244, 198, 128, 200),
       width=int(s(10)))  # lit top rim
for sx, sy in [(112, 104), (172, 88), (234, 90)]:  # scoring slashes
    slash = [(s(sx), s(sy)), (s(sx + 26), s(sy + 20)),
             (s(sx + 60), s(sy + 30))]
    ld.line([(x, y + s(6)) for x, y in slash],
            fill=LOAF_DARK + (255,), width=int(s(15)), joint="curve")
    ld.line(slash, fill=CREAM + (255,), width=int(s(13)), joint="curve")
    ld.line([(x, y - s(3)) for x, y in slash],
            fill=(255, 252, 240, 255), width=int(s(6)), joint="curve")
for _ in range(80):  # crust speckle + flour dust on top
    x = rng.gauss(200, 82)
    y = rng.gauss(148, 56)
    if ((x - 200) / 154) ** 2 + ((y - 153) / 108) ** 2 < 0.92:
        r = rng.uniform(2, 6)
        col = FLOUR if rng.random() < 0.55 else LOAF_DARK
        ld.ellipse(sbox([x - r, y - r, x + r, y + r]), fill=col + (170,))
loaf = loaf.rotate(-15, resample=Image.BICUBIC, expand=True)
bd.ellipse(sbox([420, 282, 700, 322]), fill=(120, 76, 40, 110))
board.paste(loaf, (s(352), s(8)), loaf)
board = board.rotate(-7, resample=Image.BICUBIC, expand=True)
img.paste(board, (s(175), s(235)), board)
d = ImageDraw.Draw(img, "RGBA")

# hands gripping the board edges, fingers curled over the top
for hx, hy, flip in [(272, 562, 1), (852, 636, -1)]:
    ell([hx - 34, hy - 24, hx + 34, hy + 32], fill=TEAL,
        outline=TEAL_DARK, width=int(s(5)))
    for i in range(3):  # fingers curled inward over the board's top edge
        fx = hx + flip * (i * 19 - 6)
        line([(fx, hy - 14), (fx + flip * 22, hy - 34)], 15,
             TEAL + (255,))
        ell([fx + flip * 22 - 9, hy - 43, fx + flip * 22 + 9, hy - 25],
            fill=TEAL_LIGHT, outline=TEAL_DARK, width=int(s(3)))
    splat(hx + 10, hy + 6, 15, seed=int(hx) % 89)

# crumbs + motion trail as the loaf makes its escape to the right
for cx, cy, r in [(922, 596, 10), (946, 640, 8), (918, 684, 7),
                  (952, 714, 6), (930, 756, 5)]:
    ell([cx - r, cy - r, cx + r, cy + r], fill=LOAF)
    ell([cx - r * 0.5, cy - r * 0.6, cx + r * 0.4, cy], fill=LOAF_LIGHT)
for i, (ax, ay) in enumerate([(902, 472), (934, 520), (954, 570)]):
    arc([ax - 42, ay - 42, ax + 42, ay + 42], 300, 30, 7,
        CORAL + (200 - i * 45,))
sparkle(868, 352, 26)
sparkle(936, 420, 18)
sparkle(238, 420, 20)
sparkle(300, 330, 14)

# flour dust hanging in the air + drifting specks everywhere
puff(640, 300, 90, alpha=64, seed=51)
puff(300, 560, 80, alpha=56, seed=52)
puff(920, 660, 100, alpha=70, seed=53)
d = ImageDraw.Draw(img, "RGBA")
for _ in range(340):
    x = rng.gauss(560, 330)
    y = rng.gauss(470, 260)
    if 0 <= x < W and 0 <= y < H:
        r = rng.uniform(1.2, 4.2)
        ell([x - r, y - r, x + r, y + r],
            fill=FLOUR + (rng.randint(90, 220),))

# gentle vignette to keep the eye on robot + loaf
vig = Image.new("L", img.size, 0)
vd = ImageDraw.Draw(vig)
vd.ellipse(box([-260, -200, W + 260, H + 240]), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(s(120)))
dark = Image.new("RGB", img.size, (112, 66, 40))
img = Image.composite(img, Image.blend(img, dark, 0.32), vig)

out = img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out.save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
