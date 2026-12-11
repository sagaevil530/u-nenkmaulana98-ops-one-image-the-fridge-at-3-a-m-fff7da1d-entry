#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Concept: the leftovers are having a secret hot-tub party in the soup pot
-- broccoli with cucumber slices on its eyes, a carrot in a towel turban,
a sausage leaning back, an egg in a shower cap, and a lemon pretending
to be the rubber duck. A pickle lookout on the top shelf has just spotted
you: the fridge light is on and every face is frozen, staring out.

Pure Python standard library. Writes one deterministic 1024x1024 PNG to
/output/entry.png (falling back to ./entry.png if /output is unavailable).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def blend(x, y, color, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + color[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + color[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, a=1.0):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    if a >= 1.0:
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1):
            for x in range(x0, x1):
                blend(x, y, color, a)


def ellipse(cx, cy, rx, ry, color, a=1.0):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y + 1, color, a)


def circle(cx, cy, r, color, a=1.0):
    ellipse(cx, cy, r, r, color, a)


def rrect(x0, y0, x1, y1, r, color, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, a)
    rect(x0, y0 + r, x1, y1 - r, color, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, a)


def poly(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, color, a)


def line(x1, y1, x2, y2, w, color, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, color, a)


def curve(points, w, color, a=1.0):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], w, color, a)


def glow(cx, cy, r, color, strength):
    for y in range(max(0, int(cy - r)), min(H, int(cy + r))):
        for x in range(max(0, int(cx - r)), min(W, int(cx + r))):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1:
                blend(x, y, color, strength * (1 - d) ** 2)


INK = (24, 28, 48)
WHITE = (255, 252, 244)


def eye(cx, cy, r=13, look=(0, 3)):
    circle(cx, cy, r + 3, INK)
    circle(cx, cy, r, WHITE)
    circle(cx + look[0], cy + look[1], r * 0.48, INK)
    circle(cx + look[0] - 3, cy + look[1] - 4, r * 0.16, WHITE)


def eyes(cx, cy, gap=34, r=13):
    eye(cx - gap // 2, cy, r)
    eye(cx + gap // 2, cy, r)


def mouth_o(cx, cy, r=10):
    ellipse(cx, cy, r, r * 1.25, (90, 32, 40))
    ellipse(cx, cy + r * 0.35, r * 0.55, r * 0.5, (205, 105, 110))


def blush(cx, cy):
    ellipse(cx - 42, cy, 15, 9, (244, 130, 130), 0.55)
    ellipse(cx + 42, cy, 15, 9, (244, 130, 130), 0.55)


def draw():
    # ---- dark kitchen -------------------------------------------------
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1,
             (int(10 + 14 * t), int(14 + 16 * t), int(34 + 26 * t)))
    # moonlit window, far left edge (3 a.m. cue, kept small)
    rrect(18, 120, 92, 300, 10, (30, 44, 82))
    circle(58, 168, 24, (238, 240, 210))
    circle(70, 158, 21, (30, 44, 82))
    line(55, 120, 55, 300, 6, (16, 22, 46))
    line(18, 212, 92, 212, 6, (16, 22, 46))

    # ---- fridge body --------------------------------------------------
    rrect(104, 44, 928, 986, 42, (38, 48, 78))          # outer shadow edge
    rrect(118, 56, 914, 974, 36, (140, 164, 192))       # door frame
    # interior: deep night blue, so the bulb's warm pool does the lighting
    for y in range(84, 946):
        t = (y - 84) / 862
        rect(146, y, 886, y + 1,
             (int(104 - 30 * t), int(132 - 34 * t), int(172 - 36 * t)))
    rect(146, 84, 196, 946, (66, 88, 128))
    rect(836, 84, 886, 946, (66, 88, 128))
    glow(516, 470, 520, (255, 232, 170), 0.42)
    glow(516, 640, 380, (255, 210, 140), 0.30)

    # shelves
    for sy in (330, 946):
        rect(146, sy, 886, sy + 16, (92, 116, 152))
        rect(146, sy, 886, sy + 5, (210, 228, 240))

    # fridge bulb, top centre, with halo
    glow(516, 128, 190, (255, 224, 140), 0.55)
    rrect(486, 84, 546, 112, 8, (120, 130, 150))
    circle(516, 140, 34, (255, 238, 170))
    circle(516, 140, 34, (255, 238, 170))
    ellipse(504, 128, 12, 9, (255, 255, 240))

    # little clock on the fridge wall: both hands near 3
    circle(252, 156, 46, INK)
    circle(252, 156, 39, WHITE)
    for ang in range(0, 360, 90):
        a = math.radians(ang)
        circle(252 + 30 * math.sin(a), 156 - 30 * math.cos(a), 4, INK)
    line(252, 156, 252, 130, 7, INK)          # minute hand up
    line(252, 156, 276, 156, 9, INK)          # hour hand on 3
    circle(252, 156, 5, (214, 64, 64))

    # ---- top shelf: bystanders frozen mid-whatever --------------------
    # cheese wedge, left, upright, caught holding a grape
    poly([(196, 330), (336, 330), (336, 196)], INK)
    poly([(206, 322), (328, 322), (328, 212)], (250, 196, 64))
    for hx, hy, hr in ((298, 296, 16), (258, 314, 11), (310, 252, 10)):
        circle(hx, hy, hr, (232, 164, 40))
    eyes(292, 278, 36, 13)
    mouth_o(292, 306, 8)
    blush(292, 298)
    line(328, 300, 356, 292, 13, (250, 196, 64))
    circle(366, 290, 24, (122, 62, 160))      # grape in its "hand"
    circle(357, 281, 8, (190, 150, 220))

    # milk carton, centre-left, straw in mouth, frozen
    poly([(412, 330), (412, 210), (448, 172), (508, 172), (508, 330)], INK)
    poly([(420, 324), (420, 216), (452, 182), (500, 182), (500, 324)],
         (248, 250, 252))
    poly([(420, 216), (452, 182), (500, 182), (500, 216)], (84, 150, 220))
    rect(420, 268, 500, 298, (84, 150, 220))
    circle(460, 283, 13, WHITE)
    line(474, 250, 512, 202, 10, (226, 70, 80))   # straw, behind the face
    eyes(456, 238, 38, 13)
    mouth_o(456, 262, 7)

    # pickle lookout, right: binoculars up, one arm pointing at YOU
    ellipse(660, 258, 52, 78, INK)
    ellipse(660, 258, 45, 71, (86, 160, 72))
    for bx, by in ((638, 214), (682, 232), (646, 292), (686, 306)):
        circle(bx, by, 6, (62, 128, 52))
    # binoculars
    rrect(612, 196, 656, 246, 10, INK)
    rrect(664, 196, 708, 246, 10, INK)
    rect(648, 212, 672, 228, INK)
    circle(634, 221, 15, (120, 200, 235))
    circle(686, 221, 15, (120, 200, 235))
    circle(628, 215, 5, WHITE)
    circle(680, 215, 5, WHITE)
    line(618, 268, 634, 240, 16, (86, 160, 72))       # arms to binoculars
    line(702, 268, 686, 240, 16, (86, 160, 72))
    mouth_o(660, 292, 12)                              # "they're awake!"
    blush(660, 278)
    # alarm mark bursting over the lookout's head
    for ox, oy, col in ((5, 5, INK), (0, 0, (250, 204, 64))):
        poly([(724 + ox, 128 + oy), (748 + ox, 128 + oy),
              (742 + ox, 196 + oy), (730 + ox, 196 + oy)], col)
        circle(736 + ox, 218 + oy, 11, col)

    # tomato, far right, wearing sunglasses pushed up
    circle(828, 282, 48, INK)
    circle(828, 282, 42, (228, 66, 56))
    ellipse(810, 262, 14, 10, (255, 150, 130))
    poly([(806, 244), (828, 224), (836, 246), (850, 228), (852, 250),
          (828, 240)], (62, 140, 66))
    eyes(828, 284, 36, 12)
    mouth_o(828, 310, 8)

    # ---- the soup-pot hot tub -----------------------------------------
    # (no steam: translucent strokes alpha-stack into solid horns;
    # the foam, shower cap and towel carry the hot bath instead)

    # bathers (drawn before the pot front so they sit IN the soup)
    # broccoli, left: cucumber slices pushed up on its forehead
    rect(268, 500, 312, 580, (150, 196, 120))          # stalk
    for bx, by, br in ((246, 478, 52), (300, 442, 62), (356, 476, 52),
                       (272, 506, 46), (332, 508, 46)):
        circle(bx, by, br + 5, (34, 92, 48))
    for bx, by, br in ((246, 478, 52), (300, 442, 62), (356, 476, 52),
                       (272, 506, 46), (332, 508, 46)):
        circle(bx, by, br, (62, 150, 76))
    for bx, by in ((262, 452), (322, 424), (352, 484), (238, 492)):
        circle(bx, by, 13, (96, 184, 96))
    # foam piled on the broccoli like a bubble-bath wig
    for bx, by, br in ((252, 420, 26), (300, 398, 32), (350, 420, 26),
                       (276, 436, 20), (326, 436, 20)):
        circle(bx, by, br, (240, 250, 255))
        circle(bx - 8, by - 8, br * 0.35, WHITE)
    # one cucumber slice sliding off the side of its head
    circle(392, 470, 22, (52, 140, 70))
    circle(392, 470, 16, (196, 232, 170))
    circle(392, 470, 5, (226, 244, 200))
    eyes(300, 492, 44, 15)
    mouth_o(300, 526, 10)
    blush(300, 516)

    # carrot, centre-left: wide end up, green tops poking from a towel wrap
    poly([(408, 600), (420, 452), (516, 452), (500, 600)], INK)
    poly([(418, 594), (428, 462), (508, 462), (492, 594)], (244, 128, 44))
    for lx, ly in ((440, 540), (458, 572)):
        line(lx, ly, lx + 30, ly - 6, 7, (204, 94, 30))
    for gx, gy, gr in ((438, 414, 20), (468, 400, 23), (498, 414, 20)):
        circle(gx, gy, gr, (62, 160, 76))             # leafy tops
    rrect(414, 428, 522, 478, 22, INK)
    rrect(420, 434, 516, 472, 18, WHITE)               # towel wrap band
    curve([(432, 452), (468, 440), (504, 452)], 6, (196, 212, 226))
    circle(516, 440, 17, WHITE)                        # towel knot
    eyes(468, 508, 42, 15)
    mouth_o(468, 542, 10)
    blush(468, 532)

    # sausage, centre-right: leaning back, arms along the rim later
    ellipse(622, 508, 50, 100, INK)
    ellipse(622, 508, 44, 94, (176, 74, 58))
    ellipse(602, 456, 13, 36, (214, 120, 96))
    eyes(622, 472, 40, 14)
    mouth_o(622, 506, 11)
    blush(622, 496)

    # egg, right: shower cap with bubbles
    ellipse(756, 518, 64, 80, INK)
    ellipse(756, 518, 58, 74, WHITE)
    ellipse(756, 534, 34, 38, (250, 196, 64))          # yolk belly/face
    ellipse(756, 458, 62, 36, (120, 200, 235))         # shower cap
    for bx, by, br in ((710, 444, 17), (756, 428, 22), (802, 444, 17),
                       (732, 458, 13), (782, 458, 13)):
        circle(bx, by, br, (190, 230, 250))
        circle(bx - 5, by - 5, br * 0.35, WHITE)
    eyes(756, 526, 40, 14)
    mouth_o(756, 560, 10)

    # pot body (shorter: room below for spa props on the fridge floor)
    poly([(196, 612), (836, 612), (800, 862), (232, 862)], INK)
    poly([(208, 620), (824, 620), (792, 850), (240, 850)], (58, 74, 104))
    poly([(208, 620), (824, 620), (814, 716), (218, 716)], (76, 94, 128))
    # handles
    curve([(206, 664), (150, 690), (160, 748), (222, 756)], 24, INK)
    curve([(206, 664), (150, 690), (160, 748), (222, 756)], 15, (58, 74, 104))
    curve([(826, 664), (882, 690), (872, 748), (810, 756)], 24, INK)
    curve([(826, 664), (882, 690), (872, 748), (810, 756)], 15, (58, 74, 104))
    # rivets + a warm reflection stripe
    for rx in (300, 516, 732):
        circle(rx, 664, 9, (170, 190, 212))
    poly([(330, 640), (392, 640), (378, 836), (326, 836)],
         (255, 240, 200), 0.16)

    # soup surface
    ellipse(516, 614, 322, 62, INK)
    ellipse(516, 614, 312, 54, (244, 166, 66))
    ellipse(516, 606, 280, 42, (252, 190, 92))
    # bubbles
    for bx, by, br in ((268, 612, 20), (352, 632, 15), (452, 600, 13),
                       (586, 634, 17), (688, 606, 14), (778, 626, 19),
                       (402, 646, 11), (640, 648, 11)):
        circle(bx, by, br, (255, 226, 160))
        circle(bx - br * 0.35, by - br * 0.35, br * 0.32, WHITE)
    # floating peas / herbs
    for bx, by in ((306, 640), (520, 646), (716, 640), (470, 628)):
        circle(bx, by, 9, (86, 170, 84))

    # foam clusters where each bather meets the soup (varied, not a row)
    for fx, fy, fr in ((272, 604, 19), (330, 598, 15), (440, 600, 16),
                       (500, 606, 18), (596, 602, 15), (652, 598, 17),
                       (724, 604, 16), (790, 600, 18)):
        circle(fx, fy, fr, (240, 250, 255))
    # egg caught mid-wave
    curve([(812, 540), (848, 500), (844, 452)], 21, INK)
    curve([(812, 540), (848, 500), (844, 452)], 14, WHITE)
    circle(844, 446, 15, INK)
    circle(844, 446, 11, WHITE)

    # lemon "rubber duck" floating front-centre
    ellipse(516, 640, 62, 40, INK)
    ellipse(516, 638, 56, 35, (250, 214, 64))
    circle(566, 606, 30, INK)
    circle(566, 606, 25, (250, 214, 64))
    poly([(586, 600), (624, 612), (586, 624)], (244, 128, 44))  # beak
    eye(560, 600, 10)
    curve([(478, 632), (512, 616), (544, 632)], 8, (232, 186, 40))  # wing

    # splash droplets frozen mid-air (they were just splashing!)
    for dx, dy, dr in ((240, 560, 10), (196, 600, 8), (812, 556, 10),
                       (856, 600, 8), (660, 560, 7), (392, 560, 7)):
        circle(dx, dy, dr, (170, 220, 245))
        circle(dx - 3, dy - 3, dr * 0.35, WHITE)

    # foam blobs piled along the front rim, one short drip each side
    for fx, fy, fr in ((262, 646, 27), (322, 660, 21), (706, 654, 25),
                       (762, 642, 20), (420, 658, 17), (612, 660, 16)):
        circle(fx, fy, fr, (240, 250, 255))
        circle(fx - 7, fy - 7, fr * 0.35, WHITE)
    ellipse(322, 692, 15, 26, (240, 250, 255))
    ellipse(706, 688, 14, 24, (240, 250, 255))

    # towel draped over the front of the pot, stripe and all
    poly([(588, 646), (688, 646), (680, 800), (596, 800)], INK)
    poly([(596, 652), (680, 652), (674, 792), (602, 792)], (240, 248, 252))
    rect(600, 736, 676, 756, (84, 170, 220))
    for fx in range(606, 672, 14):                     # fringe
        line(fx, 792, fx, 808, 5, (240, 248, 252))

    # spa props on the fridge floor, side view so they read at a glance:
    # a stack of folded towels, left
    for ty, col in ((912, (150, 205, 235)), (882, (250, 190, 205)),
                    (852, (240, 248, 252))):
        rrect(196, ty - 16, 336, ty + 16, 14, INK)
        rrect(202, ty - 11, 330, ty + 11, 10, col)
        line(300, ty - 10, 300, ty + 10, 5, (170, 190, 208))
    # slippers waiting by the tub, toes pointing out at the viewer
    for sx, sy in ((486, 918), (576, 918)):
        ellipse(sx, sy, 44, 17, INK)                   # sole
        ellipse(sx, sy - 3, 40, 14, (250, 190, 205))
        ellipse(sx - 8, sy - 16, 30, 17, INK)          # strap dome
        ellipse(sx - 8, sy - 18, 25, 13, (244, 150, 180))
        circle(sx - 8, sy - 30, 8, WHITE)              # pom-pom
    # a second, smaller pair for the egg
    for sx, sy in ((742, 922), (806, 922)):
        ellipse(sx, sy, 30, 12, INK)
        ellipse(sx, sy - 2, 27, 10, (150, 205, 235))
        ellipse(sx - 5, sy - 11, 20, 12, INK)
        ellipse(sx - 5, sy - 13, 16, 9, (110, 175, 220))

    # floor shadow under pot + cold mist at the fridge mouth
    ellipse(516, 880, 320, 18, (30, 44, 76), 0.45)
    for mx, my, mr in ((220, 940, 90), (430, 952, 110), (660, 940, 100),
                       (830, 950, 80)):
        ellipse(mx, my, mr, 20, (255, 255, 255), 0.35)

    # door edge at right, swung toward viewer
    poly([(886, 84), (962, 150), (962, 920), (886, 946)], (160, 182, 202))
    poly([(900, 150), (946, 196), (946, 880), (900, 906)], (196, 216, 230))
    for dy in (330, 560):
        rect(900, dy, 946, dy + 14, (150, 174, 196))
    poly([(910, 446), (922, 414), (934, 414), (946, 446)], INK)
    poly([(914, 444), (924, 420), (932, 420), (942, 444)], (228, 66, 56))
    rrect(902, 442, 954, 548, 14, INK)        # ketchup bottle in door
    rrect(908, 448, 948, 542, 11, (228, 66, 56))
    rect(908, 500, 948, 524, (250, 240, 220))
    eyes(928, 478, 24, 8)
    mouth_o(928, 512, 6)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    try:
        size = write_png(out)
    except OSError:
        out = "entry.png"
        size = write_png(out)
    print(f"wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
