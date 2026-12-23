#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A pure-stdlib vector-style illustration, rasterised at 2x and box-downsampled
to a 1024x1024 PNG at /output/entry.png (or ./entry.png when /output is absent).
The gag: a haloed orange tabby sits bolt upright, one paw raised in a solemn
oath, eyes rolled innocently away -- while a trail of coffee paw-prints leads
straight from the toppled mug to its own coffee-stained paw.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = 1024 * S
H = 1024 * S
buf = bytearray(W * H * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


def blend_span(y, x0, x1, col, alpha):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    if alpha >= 255:
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)
    else:
        r, g, b = col
        ia = 255 - alpha
        for _ in range(x0, x1 + 1):
            buf[i] = (r * alpha + buf[i] * ia) // 255
            buf[i + 1] = (g * alpha + buf[i + 1] * ia) // 255
            buf[i + 2] = (b * alpha + buf[i + 2] * ia) // 255
            i += 3


def poly(points, col, alpha=255):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]; x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                xs.append(x1 + (yc - yy1) / (yy2 - yy1) * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            blend_span(y, int(math.ceil(xs[i] - 0.5)), int(math.floor(xs[i + 1] - 0.5)), col, alpha)


def ellipse(cx, cy, rx, ry, col, alpha=255, rot=0.0):
    if rot:
        pts = []
        cr, sr = math.cos(rot), math.sin(rot)
        for i in range(72):
            a = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        poly(pts, col, alpha)
        return
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y + 0.5 - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        blend_span(y, int(math.ceil(cx - dx - 0.5)), int(math.floor(cx + dx - 0.5)), col, alpha)


def rect(x0, y0, x1, y1, col, alpha=255):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, alpha)


def rrect(x0, y0, x1, y1, r, col, alpha=255):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                       (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(13):
            a = math.radians(a0 + 90 * i / 12)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(pts, col, alpha)


def stamp(cx, cy, r, col, alpha=255):
    ellipse(cx, cy, r, r, col, alpha)


def line(points, width, col, alpha=255, closed=False):
    pts = list(points) + ([points[0]] if closed else [])
    r = width / 2
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, r * 0.45)))
        for i in range(steps + 1):
            t = i / steps
            stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col, alpha)


def bez(p0, p1, p2, p3, width, col, alpha=255):
    pts = []
    for i in range(61):
        t = i / 60; u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    line(pts, width, col, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, col, alpha=255):
    pts = []
    steps = max(8, int(abs(a1 - a0) / 4))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    line(pts, width, col, alpha)


def grad_rect(y0, y1, top, bot):
    for y in range(int(y0 * S), int(y1 * S)):
        t = (y / S - y0) / (y1 - y0)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        blend_span(y, 0, W - 1, col, 255)


INK = C("#4a2c1a")       # warm outline brown
FUR = C("#f59b3c")       # orange tabby
FUR_D = C("#dd7c22")
FUR_L = C("#ffb75e")
CREAM = C("#fff3df")
PINK = C("#f6a7a0")
COFFEE = C("#4b2410")
COFFEE_L = C("#7a3d18")


def scene():
    # ---- room: warm morning wall, sun patch, tiled splashback ----
    grad_rect(0, 1024, C("#fbe8c8"), C("#f3cf9e"))
    # sun patch from an unseen window (upper right)
    poly([(560, 0), (1024, 0), (1024, 430), (760, 560), (520, 300)], C("#fff6dc"), 90)
    poly([(640, 0), (1024, 0), (1024, 300), (820, 430), (620, 210)], C("#fffbe9"), 70)
    # splashback tiles
    for x in range(0, 1025, 128):
        line([(x, 470), (x, 712)], 3, C("#e8bd85"), 120)
    for y in (470, 550, 630, 712):
        line([(0, y), (1024, y)], 3, C("#e8bd85"), 120)
    # hanging plant, top-left corner
    line([(92, 0), (92, 66)], 5, INK)
    poly([(48, 66), (136, 66), (122, 128), (62, 128)], C("#c65b3a"))
    line([(48, 66), (136, 66), (122, 128), (62, 128)], 6, INK, closed=True)
    for dx, dy, rot in ((-38, -6, -0.7), (-16, -26, -0.3), (8, -32, 0.1),
                        (30, -20, 0.45), (44, 2, 0.8), (-46, 16, -1.0), (50, 22, 1.0)):
        ellipse(92 + dx, 66 + dy, 34, 14, C("#5d9b5a"), rot=rot)
        ellipse(92 + dx, 62 + dy, 26, 9, C("#77b56e"), rot=rot)
    # tilted picture of a fish, knocked askew (collateral damage)
    pic = [(742, 96), (950, 66), (978, 252), (770, 282)]
    poly(pic, C("#8a5a33")); line(pic, 8, INK, closed=True)
    inner = [(766, 118), (930, 92), (952, 232), (788, 258)]
    poly(inner, C("#bfe0e8"))
    ellipse(858, 176, 62, 30, C("#4f93a8"), rot=-0.13)
    poly([(912, 150), (948, 128), (946, 196), (914, 198)], C("#4f93a8"))
    stamp(818, 168, 7, C("#ffffff")); stamp(818, 168, 3.5, INK)
    arc(858, 176, 92, 52, 200, 320, 5, C("#ffffff"), 150)
    # wall clock, stopped at the moment of the crime
    ellipse(636, 150, 58, 58, C("#fff8ea")); arc(636, 150, 58, 58, 0, 360, 9, INK)
    for a in range(0, 360, 30):
        r0 = 44
        line([(636 + r0 * math.cos(math.radians(a)), 150 + r0 * math.sin(math.radians(a))),
              (636 + 52 * math.cos(math.radians(a)), 150 + 52 * math.sin(math.radians(a)))], 4, INK)
    line([(636, 150), (636, 112)], 8, INK)
    line([(636, 150), (668, 166)], 8, INK)
    stamp(636, 150, 8, C("#c65b3a"))

    # ---- table ----
    grad_rect(712, 1024, C("#b87a45"), C("#8a5527"))
    rect(0, 712, 1024, 726, C("#d99a5b"))
    for i, y in enumerate((790, 872, 956)):
        line([(0, y), (1024, y + 14)], 4, C("#7c4a20"), 110)
    for x, y in ((140, 830), (470, 912), (820, 826), (300, 980), (700, 982)):
        arc(x, y, 46, 10, 0, 360, 3, C("#7c4a20"), 70)
    # soft shadows under the actors
    ellipse(392, 872, 300, 52, C("#5e3612"), 90)
    ellipse(792, 884, 230, 46, C("#5e3612"), 90)

    # ---- the spill (drawn before mug + paws so they sit in it) ----
    blob = [(648, 806), (724, 772), (828, 780), (912, 824), (930, 884),
            (862, 940), (724, 952), (612, 922), (566, 866), (596, 824)]
    poly(blob, COFFEE)
    ellipse(748, 862, 190, 72, COFFEE)
    ellipse(610, 884, 96, 40, COFFEE)
    ellipse(516, 902, 62, 24, COFFEE)          # tongue of coffee reaching the cat
    ellipse(752, 856, 150, 52, COFFEE_L, 160)
    arc(700, 848, 120, 40, 150, 300, 10, C("#c98a4e"), 170)   # glossy sheen
    arc(828, 894, 84, 30, 20, 140, 8, C("#c98a4e"), 140)
    for x, y, r in ((560, 800, 13), (516, 842, 9), (958, 806, 11),
                    (972, 892, 8), (660, 962, 10), (452, 928, 8), (902, 958, 7)):
        ellipse(x, y, r, r * 0.62, COFFEE)
        stamp(x - r * 0.3, y - r * 0.25, r * 0.28, C("#d9a05e"))
    # incriminating paw-print trail: spill -> cat
    for x, y, rot in ((584, 902, 0.4), (516, 866, -0.3), (462, 902, 0.35)):
        ellipse(x, y, 17, 13, COFFEE, 215, rot=rot)
        for dx, dy in ((-20, -16), (-7, -22), (7, -22), (20, -16)):
            ellipse(x + dx, y + dy, 6.5, 8.5, COFFEE, 215)

    # ---- cat body: sitting bolt upright, chest puffed with innocence ----
    ellipse(392, 700, 238, 210, FUR)                       # haunches
    ellipse(392, 640, 188, 216, FUR)                       # torso
    ellipse(392, 676, 128, 168, CREAM)                     # cream chest
    arc(392, 700, 238, 210, 15, 165, 7, INK)               # outline hints
    arc(392, 640, 188, 216, 160, 380, 7, INK)
    # haunch stripes
    for sx in (-1, 1):
        for i in range(3):
            arc(392 + sx * 196, 640 + i * 62, 44, 30, 90 - sx * 55, 90 + sx * 55, 13, FUR_D)
    # hind paws peeking out, toes neatly aligned
    for sx in (-1, 1):
        ellipse(392 + sx * 196, 862, 86, 40, FUR)
        ellipse(392 + sx * 196, 862, 86, 40, FUR)
        arc(392 + sx * 196, 862, 86, 40, 0, 180, 6, INK)
        for toe in (-34, 0, 34):
            line([(392 + sx * 196 + toe, 838), (392 + sx * 196 + toe, 862)], 5, INK)
    # grounded front leg (the one that did it), paw planted in the evidence
    rrect(316, 640, 388, 856, 34, FUR)
    line([(316, 700), (316, 840)], 6, INK); line([(388, 700), (388, 840)], 6, INK)
    ellipse(352, 862, 52, 34, CREAM)
    arc(352, 862, 52, 34, 0, 180, 6, INK)
    for toe in (-24, 0, 24):
        line([(352 + toe, 840), (352 + toe, 864)], 5, INK)
    ellipse(352, 884, 46, 15, COFFEE, 200)                 # coffee ring round the paw

    # ---- head ----
    # ears
    for sx in (-1, 1):
        ear = [(392 + sx * 168, 300), (392 + sx * 196, 108), (392 + sx * 62, 196)]
        poly(ear, FUR); line(ear, 8, INK, closed=True)
        inner_ear = [(392 + sx * 150, 272), (392 + sx * 172, 150), (392 + sx * 88, 206)]
        poly(inner_ear, PINK)
    ellipse(392, 392, 216, 196, FUR)                       # skull
    arc(392, 392, 216, 196, 0, 360, 7, INK)
    # forehead tabby stripes
    for dx, ln in ((-72, 54), (-26, 70), (24, 70), (72, 54)):
        line([(392 + dx, 214), (392 + dx * 0.92, 214 + ln)], 15, FUR_D)
    # cheek stripes
    for sx in (-1, 1):
        for i in range(2):
            line([(392 + sx * 208, 420 + i * 46), (392 + sx * 152, 436 + i * 46)], 12, FUR_D)
    # cream muzzle
    ellipse(392, 500, 128, 88, CREAM)
    ellipse(318, 472, 66, 52, CREAM)
    ellipse(466, 472, 66, 52, CREAM)
    # huge innocent eyes, rolled up-and-away from the mug
    for sx in (-1, 1):
        ex = 392 + sx * 92
        ellipse(ex, 382, 62, 74, C("#ffffff"))
        arc(ex, 382, 62, 74, 0, 360, 7, INK)
        ellipse(ex - 22, 352, 34, 42, C("#e8a33d"))       # iris, glancing left-up
        ellipse(ex - 26, 348, 19, 27, C("#2a1608"))       # pupil
        stamp(ex - 36, 330, 11, C("#ffffff"))             # catchlights
        stamp(ex - 12, 366, 5, C("#ffffff"))
        # raised, pleading brows
        arc(ex, 300, 56, 34, 205, 335, 10, INK)
        # lower lid line, trembling sincerity
        arc(ex, 388, 58, 70, 35, 145, 5, INK)
    # nose + tiny "who, me?" mouth
    poly([(372, 470), (412, 470), (392, 494)], C("#e87a72"))
    line([(372, 470), (412, 470), (392, 494)], 5, INK, closed=True)
    line([(392, 494), (392, 508)], 5, INK)
    arc(374, 508, 19, 15, 15, 165, 6, INK)
    arc(410, 508, 19, 15, 15, 165, 6, INK)
    ellipse(392, 536, 13, 10, C("#8a4a3a"))                # small open gasp
    # blush of pure innocence + a coffee drop on one cheek
    ellipse(258, 478, 34, 18, PINK, 130, rot=-0.2)
    ellipse(526, 478, 34, 18, PINK, 130, rot=0.2)
    ellipse(512, 516, 9, 13, COFFEE)
    stamp(509, 510, 3, C("#d9a05e"))
    # whiskers, swept back in alarm
    for sx in (-1, 1):
        for i, dy in enumerate((-16, 6, 28)):
            bez((392 + sx * 96, 486 + dy), (392 + sx * 190, 470 + dy),
                (392 + sx * 258, 478 + dy + i * 6), (392 + sx * 312, 496 + dy + i * 10),
                5, C("#fff8ea"))
    # tilted halo of innocence
    arc(392, 128, 104, 30, 0, 360, 17, C("#f2c94c"))
    arc(392, 128, 104, 30, 180, 360, 17, C("#ffe08a"))
    for x, y in ((272, 96), (516, 88), (392, 66)):
        line([(x - 14, y), (x + 14, y)], 6, C("#f2c94c"))
        line([(x, y - 14), (x, y + 14)], 6, C("#f2c94c"))

    # ---- foreground spill: glossy, spreading toward the viewer ----
    fg = [(430, 918), (560, 884), (760, 884), (916, 916), (944, 966),
          (840, 1002), (590, 1006), (452, 976), (410, 944)]
    poly(fg, COFFEE)
    ellipse(690, 944, 250, 58, COFFEE)
    ellipse(690, 938, 205, 42, COFFEE_L, 150)
    arc(640, 930, 170, 42, 150, 305, 11, C("#c98a4e"), 175)
    arc(820, 962, 96, 28, 15, 140, 8, C("#c98a4e"), 150)
    for x, y, r in ((392, 946, 12), (966, 936, 9), (520, 990, 8)):
        ellipse(x, y, r, r * 0.6, COFFEE)
        stamp(x - r * 0.3, y - r * 0.25, r * 0.28, C("#d9a05e"))
    # paw-print trail across the spill, heading for the cat
    for x, y in ((806, 952), (700, 922), (596, 950), (500, 922)):
        ellipse(x, y, 18, 13, C("#2e1406"), 220)
        for dx, dy in ((-21, -15), (-7, -21), (7, -21), (21, -15)):
            ellipse(x + dx, y + dy, 6.5, 8.5, C("#2e1406"), 220)
        arc(x, y, 18, 13, 20, 160, 3, C("#c98a4e"), 160)

    # ---- tail curled in front, tip dipped in the coffee ----
    bez((574, 848), (660, 928), (560, 986), (404, 972), 54, FUR)
    for x, y in ((612, 906), (540, 952), (466, 970)):
        line([(x - 4, y - 26), (x + 16, y + 24)], 13, FUR_D)
    ellipse(398, 970, 36, 27, FUR, rot=0.15)
    ellipse(384, 978, 23, 16, COFFEE, 240, rot=0.15)

    # ---- raised paw: the solemn oath (drawn over the head) ----
    bez((516, 636), (632, 596), (652, 508), (644, 438), 68, FUR)
    arc(646, 500, 34, 70, -70, 70, 6, INK)
    ellipse(644, 404, 58, 68, CREAM, rot=0.10)
    arc(644, 404, 58, 68, 0, 360, 7, INK)
    ellipse(644, 432, 31, 27, PINK)
    for dx, dy in ((-38, -36), (-13, -50), (14, -50), (40, -34)):
        ellipse(644 + dx, 404 + dy, 13.5, 18, PINK, rot=dx / 90)
    ellipse(658, 450, 18, 12, COFFEE, 235, rot=0.4)   # coffee on the swearing paw
    stamp(634, 388, 6, COFFEE)

    # ---- the mug, freshly toppled, mouth toward the spill ----
    # handle first (behind body), arcing up-right
    arc(884, 742, 74, 92, -95, 130, 34, C("#c0392b"))
    arc(884, 742, 74, 92, -95, 130, 34, INK, 0)
    arc(884, 742, 74, 92, -95, 130, 8, INK)
    # body: a tapered cylinder lying on its side
    body = [(700, 716), (884, 664), (928, 706), (916, 856), (866, 896), (712, 884), (676, 800)]
    poly(body, C("#e04a38"))
    line(body, 8, INK, closed=True)
    # shading + cream band with a paw emblem
    poly([(700, 716), (884, 664), (900, 700), (716, 756), (690, 800), (676, 800)], C("#ef6a52"))
    poly([(806, 690), (856, 676), (852, 888), (802, 892)], CREAM)
    ellipse(828, 792, 21, 17, C("#e04a38"), rot=0.1)
    for dx, dy in ((-24, -22), (-8, -30), (9, -30), (24, -21)):
        ellipse(828 + dx, 792 + dy, 8, 10.5, C("#e04a38"))
    poly([(712, 884), (866, 896), (852, 856), (720, 844)], C("#b93426"), 170)
    # open mouth of the mug, coffee still inside
    ellipse(692, 800, 52, 92, C("#f6e3d3"), rot=0.10)
    arc(692, 800, 52, 92, 0, 360, 7, INK)
    ellipse(688, 800, 38, 76, COFFEE, rot=0.10)
    ellipse(680, 764, 20, 40, COFFEE_L, 200, rot=0.10)
    arc(688, 800, 30, 62, 120, 260, 7, C("#c98a4e"), 180)
    # last drip leaving the lip
    ellipse(646, 856, 10, 16, COFFEE)
    stamp(643, 848, 3.5, C("#d9a05e"))
    # steam curls rising off the spill
    for x, y, ph in ((700, 742, 0), (792, 720, 2), (618, 776, 4)):
        pts = [(x + 20 * math.sin(ph + t * 5.2), y - t * 118) for t in
               (i / 24 for i in range(25))]
        line(pts, 9, C("#ffffff"), 120)

    # ---- vignette to stage the joke ----
    for i in range(26):
        a = int(1.5 * (26 - i))
        arc(512, 512, 724 - i * 4, 724 - i * 4, 0, 360, 5, C("#7a4a1e"), a)


def write_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            raw.append((buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4)
            raw.append((buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4)
            raw.append((buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    size = write_png(out)
    print(f"wrote {out} 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
