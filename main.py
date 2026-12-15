"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

One editorial cartoon, drawn by a tiny pure-stdlib scanline rasteriser
(no PIL in the grader image is guaranteed, so nothing third-party):
a golden retriever sits bolt upright and chin-high in the exact middle
of a teal sofa whose centre cushion has exploded. White stuffing drifts
across the floor, hangs in the air, sits on his head and on his nose.
He looks sideways, half-lidded, utterly calm. Caption delivers denial:
"IT WAS LIKE THAT WHEN I GOT HERE."
Writes /output/entry.png, 1024x1024, supersampled 2x then box-averaged.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024
SW, SH = W * S, H * S
px = bytearray(SW * SH * 3)

INK = (38, 34, 48)
WALL = (250, 236, 205)
WALL_D = (238, 218, 178)
FLOOR = (196, 138, 92)
FLOOR_D = (170, 114, 72)
TEAL = (34, 112, 118)
TEAL_L = (52, 140, 146)
TEAL_D = (24, 82, 90)
GOLD = (238, 172, 74)
GOLD_D = (204, 132, 46)
GOLD_L = (250, 200, 112)
CREAM = (255, 240, 214)
WHITE = (255, 255, 255)
FLUFF_SH = (198, 210, 220)
RED = (205, 52, 60)
PINK = (248, 168, 160)


def _row(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _row(y, int(x0 * S), int(x1 * S), col)


def ellipse(cx, cy, rx, ry, col, outline=None, ow=6):
    if outline is not None:
        ellipse(cx, cy, rx + ow, ry + ow, outline)
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        dy = (yy / S - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        _row(yy, int((cx - dx) * S), int((cx + dx) * S), col)


def circle(cx, cy, r, col, outline=None, ow=5):
    ellipse(cx, cy, r, r, col, outline, ow)


def polygon(pts, col, outline=None, ow=6):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _row(yy, int(nodes[i] * S), int(nodes[i + 1] * S), col)
    if outline is not None:
        for i in range(len(pts)):
            line(pts[i], pts[(i + 1) % len(pts)], ow, outline)


def line(a, b, w, col):
    dist = math.hypot(b[0] - a[0], b[1] - a[1])
    steps = max(1, int(dist * 2))
    for i in range(steps + 1):
        t = i / steps
        circle(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, w / 2, col)


def polyline(pts, w, col):
    for i in range(len(pts) - 1):
        line(pts[i], pts[i + 1], w, col)


def arc(cx, cy, rx, ry, a0, a1, w, col):
    steps = 48
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            line(prev, p, w, col)
        prev = p


def rrect(x0, y0, x1, y1, r, col, outline=None, ow=6):
    if outline is not None:
        rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def fluff(cx, cy, r):
    """One cotton-ball puff: grey-rimmed overlapping white lobes."""
    for dx, dy, rr in ((-0.52, 0.2, 0.6), (0.52, 0.2, 0.6),
                       (0, -0.26, 0.74), (0, 0.28, 0.68)):
        circle(cx + dx * r, cy + dy * r, rr * r, WHITE, FLUFF_SH, 2)


def drift(cx, cy, r):
    """A piled drift of stuffing on a surface."""
    for dx, dy, rr in ((-1.05, 0.28, 0.52), (-0.5, 0.02, 0.68),
                       (0, -0.18, 0.78), (0.5, 0.02, 0.68),
                       (1.05, 0.28, 0.52), (0, 0.34, 0.62)):
        fluff(cx + dx * r, cy + dy * r, rr * r)


def room():
    rect(0, 0, W, H, WALL)
    rect(0, 800, W, 900, FLOOR)
    for x in range(0, W, 128):
        line((x, 800), (x - 34, 900), 4, FLOOR_D)
    line((0, 800), (W, 800), 6, FLOOR_D)
    # crooked picture, knocked sideways by the blast
    polygon([(92, 96), (268, 66), (292, 216), (116, 248)], CREAM, INK, 7)
    polygon([(122, 118), (246, 96), (262, 198), (140, 222)], TEAL_L)
    circle(196, 140, 26, GOLD_L)
    polygon([(140, 222), (196, 160), (262, 198)], TEAL_D)
    # tilted clock on the other side
    circle(852, 150, 66, WHITE, INK, 7)
    line((852, 150), (852, 104), 8, INK)
    line((852, 150), (890, 168), 8, INK)
    circle(852, 150, 8, RED)


def sofa_back():
    rrect(118, 372, 906, 730, 56, TEAL, INK, 7)
    rrect(150, 402, 386, 660, 40, TEAL_L, TEAL_D, 5)
    rrect(638, 402, 874, 660, 40, TEAL_L, TEAL_D, 5)
    # centre back cushion: intact above, seam ripped open low
    rrect(398, 402, 626, 660, 40, TEAL_L, TEAL_D, 5)
    for cx in (268, 512, 756):
        circle(cx, 520, 10, TEAL_D)


def sofa_front():
    # seat cushions left and right, smugly intact
    rrect(196, 668, 402, 792, 34, TEAL_L, INK, 6)
    rrect(622, 668, 828, 792, 34, TEAL_L, INK, 6)
    # exploded centre cushion: dark cavity, torn flaps, burst seam
    polygon([(398, 668), (626, 668), (646, 792), (378, 792)], (18, 52, 58))
    polygon([(398, 668), (472, 700), (410, 792), (378, 792)], TEAL, INK, 5)
    polygon([(626, 668), (552, 700), (614, 792), (646, 792)], TEAL, INK, 5)
    polygon([(430, 668), (512, 716), (594, 668), (560, 640), (464, 640)],
            TEAL_D, INK, 5)
    # stitch dashes along the ripped seam
    for i in range(7):
        x = 414 + i * 32
        line((x, 682), (x + 16, 692), 5, CREAM)
    # base + legs
    rrect(150, 784, 874, 862, 26, TEAL_D, INK, 6)
    rect(196, 862, 232, 896, INK)
    rect(792, 862, 828, 896, INK)
    # big arms
    rrect(76, 556, 218, 838, 52, TEAL, INK, 7)
    rrect(806, 556, 948, 838, 52, TEAL, INK, 7)
    ellipse(147, 566, 66, 30, TEAL_L, INK, 5)
    ellipse(877, 566, 66, 30, TEAL_L, INK, 5)


def ear(side):
    """Long floppy retriever ear, a tapering chain of lobes."""
    cx = 512 + side * 176
    for i in range(8):
        t = i / 7
        x = cx + side * 20 * math.sin(t * 2.0)
        y = 292 + t * 158
        circle(x, y, 56 - 18 * t + 6, INK)
    for i in range(8):
        t = i / 7
        x = cx + side * 20 * math.sin(t * 2.0)
        y = 292 + t * 158
        circle(x, y, 56 - 18 * t, GOLD_D)
    for i in range(3):
        arc(cx + side * 6, 348 + i * 42, 28, 18, 20, 160, 5, GOLD)


def dog():
    # feathered tail sweeping out to the right, through the fluff
    for i in range(11):
        t = i / 10
        x = 640 + t * 190
        y = 742 - 66 * math.sin(t * 2.6)
        circle(x, y, 44 - 16 * t + 6, INK)
    for i in range(11):
        t = i / 10
        x = 640 + t * 190
        y = 742 - 66 * math.sin(t * 2.6)
        circle(x, y, 44 - 16 * t, GOLD_L if i > 6 else GOLD)
    # haunches planted wide in the wreckage
    ellipse(372, 716, 104, 92, GOLD, INK, 7)
    ellipse(652, 716, 104, 92, GOLD, INK, 7)
    ellipse(348, 786, 66, 30, GOLD_L, INK, 6)   # back paws splayed
    ellipse(676, 786, 66, 30, GOLD_L, INK, 6)
    for dx in (-24, 0, 24):
        line((348 + dx, 770), (348 + dx, 792), 5, GOLD_D)
        line((676 + dx, 770), (676 + dx, 792), 5, GOLD_D)
    # upright proud torso
    ellipse(512, 580, 172, 212, GOLD, INK, 7)
    ellipse(512, 606, 104, 168, CREAM)
    for i in range(4):  # chest feathering
        arc(512, 520 + i * 52, 62 - i * 6, 30, 25, 155, 5, GOLD_L)
    # front legs ramrod straight, paws together like a statue
    rrect(424, 596, 488, 796, 30, GOLD, INK, 6)
    rrect(536, 596, 600, 796, 30, GOLD, INK, 6)
    ellipse(456, 800, 46, 26, GOLD_L, INK, 6)
    ellipse(568, 800, 46, 26, GOLD_L, INK, 6)
    for dx in (-16, 16):
        line((456 + dx, 786), (456 + dx, 806), 5, GOLD_D)
        line((568 + dx, 786), (568 + dx, 806), 5, GOLD_D)
    ear(-1)
    ear(1)
    # head held high
    ellipse(512, 330, 198, 160, GOLD, INK, 7)
    ellipse(512, 258, 132, 78, GOLD_L)
    ellipse(512, 330, 198, 160, GOLD)  # repaint, keep ink rim only
    ellipse(430, 420, 44, 26, PINK)    # faint cheek warmth
    ellipse(594, 420, 44, 26, PINK)
    # muzzle
    ellipse(512, 428, 118, 78, CREAM, INK, 5)
    ellipse(512, 392, 44, 30, INK)
    ellipse(496, 382, 14, 9, WHITE)
    line((512, 420), (512, 448), 7, INK)
    # smug little smirk, curving up on one side
    arc(478, 438, 36, 26, 15, 105, 7, INK)
    arc(548, 434, 38, 28, 60, 168, 7, INK)
    # half-lidded side-eye: looking firmly at nothing, over there
    for cx in (438, 586):
        ellipse(cx, 332, 34, 24, WHITE, INK, 5)
        circle(cx - 13, 336, 15, INK)          # pupils averted left
        circle(cx - 18, 330, 5, WHITE)
        polygon([(cx - 38, 306), (cx + 38, 306), (cx + 34, 330),
                 (cx - 34, 330)], GOLD)        # heavy lowered lids
        arc(cx, 330, 36, 26, 180, 360, 7, INK)
        arc(cx, 292, 38, 20, 195, 345, 8, GOLD_D)  # raised brows
    # red collar + tag, the picture of a respectable dog
    arc(512, 452, 128, 66, 25, 155, 26, RED)
    circle(512, 528, 24, GOLD_L, INK, 5)
    circle(512, 528, 9, GOLD_D)


def torn_flaps():
    """Jagged remains of the centre cushion, flung out either side."""
    # the two halves of the burst cushion, slumped outward, torn
    # inner edges spilling white stuffing toward the dog
    polygon([(232, 668), (378, 644), (410, 700), (372, 724),
             (412, 756), (368, 792), (244, 798)], TEAL_L, INK, 6)
    polygon([(792, 668), (646, 644), (614, 700), (652, 724),
             (612, 756), (656, 792), (780, 798)], TEAL_L, INK, 6)
    polygon([(378, 644), (410, 700), (372, 724), (412, 756),
             (368, 792), (352, 716)], WHITE, FLUFF_SH, 3)
    polygon([(646, 644), (614, 700), (652, 724), (612, 756),
             (656, 792), (672, 716)], WHITE, FLUFF_SH, 3)
    for i in range(4):  # ripped stitching along each torn seam
        line((356, 664 + i * 32), (374, 678 + i * 32), 5, CREAM)
        line((668, 664 + i * 32), (650, 678 + i * 32), 5, CREAM)
    # a strip of cushion cover dangling off the left arm
    polygon([(196, 600), (238, 616), (224, 720), (204, 676), (188, 724)],
            TEAL_D, INK, 5)


def stuffing_everywhere():
    torn_flaps()
    # mound he is enthroned on, spilling over the sofa front
    drift(512, 834, 78)
    drift(300, 838, 62)
    drift(724, 838, 62)
    drift(512, 884, 76)
    drift(150, 896, 54)
    drift(874, 896, 54)
    # airborne puffs, still settling
    for cx, cy, r in ((150, 330, 34), (250, 250, 26), (330, 150, 30),
                      (700, 140, 28), (800, 250, 36), (890, 360, 30),
                      (110, 470, 26), (920, 500, 24), (210, 610, 30),
                      (820, 620, 32), (420, 110, 22), (620, 96, 24),
                      (300, 430, 20), (730, 430, 20), (512, 70, 20),
                      (180, 180, 20)):
        fluff(cx, cy, r)
    # evidence on the suspect himself
    fluff(512, 168, 34)      # tuft balanced on his head
    fluff(560, 386, 17)      # one puff stuck to his nose
    fluff(420, 640, 22)      # caught in his chest fur
    fluff(676, 700, 24)      # on a haunch
    fluff(147, 556, 26)      # on both sofa arms
    fluff(877, 556, 26)


FONT = {
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    ".": ["0", "0", "0", "0", "0", "0", "1"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def caption():
    rect(0, 900, W, H, WHITE)
    line((0, 900), (W, 900), 6, INK)
    unit = 7
    for li, text in enumerate(("IT WAS LIKE THAT", "WHEN I GOT HERE.")):
        widths = [len(FONT[c][0]) for c in text]
        total = (sum(widths) + len(text) - 1) * unit
        x = (W - total) // 2
        y = 908 + li * (7 * unit + 12)
        for c, wch in zip(text, widths):
            for r, row in enumerate(FONT[c]):
                for ci, bit in enumerate(row):
                    if bit == "1":
                        rect(x + ci * unit, y + r * unit,
                             x + (ci + 1) * unit - 1,
                             y + (r + 1) * unit - 1, INK)
            x += (wch + 1) * unit


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * SW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes((acc[0] // 4, acc[1] // 4, acc[2] // 4))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    room()
    sofa_back()
    sofa_front()
    dog()
    stuffing_everywhere()
    caption()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    write_png(out)


if __name__ == "__main__":
    main()

