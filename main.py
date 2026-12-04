#!/usr/bin/env python3
"""World in One Page - Thursday 3 December 2026.

A dense dated broadsheet drawn with the Python standard library only:
own 5x7 bitmap font, own raster canvas, own PNG encoder. No network,
no files read, deterministic bytes on every run. Writes entry.png to
$MAKEFUN_OUTPUT_DIR or /output.
"""
import os
import struct
import zlib

W = H = 1024

# palette
PAPER = (247, 242, 231)
INK = (20, 28, 45)
RED = (193, 18, 31)
TEAL = (0, 105, 110)
AMBER = (232, 145, 20)
SKY = (174, 205, 226)
NAVY = (16, 42, 74)
GREY = (92, 99, 112)
CREAM = (255, 251, 240)
GREEN = (46, 125, 72)
PURPLE = (94, 64, 140)

# 5x7 bitmap glyphs, rows top to bottom, '#' = ink
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
    "°": [".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def circle(self, cx, cy, r, c, fill=True, t=2):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill and d2 <= r * r:
                    self.set(x, y, c)
                elif not fill and (r - t) ** 2 <= d2 <= r * r:
                    self.set(x, y, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    nodes.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1] - nodes[i] + 1, 1, c)

    def text(self, x, y, s, scale=2, c=INK, bold=False, spacing=1):
        cx = x
        for ch in s.upper():
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale + (1 if bold else 0), scale, c)
            cx += (5 + spacing) * scale
        return cx - spacing * scale

    def text_w(self, s, scale=2, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def wrap(self, s, max_chars):
        lines, cur = [], ""
        for word in s.upper().split():
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, max_chars, scale=2, c=INK, leading=None, bold=False):
        leading = leading or (7 * scale + 4)
        for i, ln in enumerate(self.wrap(s, max_chars)):
            self.text(x, y + i * leading, ln, scale, c, bold)
        return y + len(self.wrap(s, max_chars)) * leading

    def png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


BRIEFS = [  # bodies kept to one short line so the 6-row grid stays legible
    ("RIYADH MISSILE DOWN", "Debris injures 4 people"),
    ("SEOUL: 5 YEARS UPHELD", "Kim Keon Hee loses appeal"),
    ("DENMARK-FRANCE PACT", "Nuclear deterrence deal"),
    ("INDONESIA CUTS SOES", "1,000 state firms to 70"),
    ("MUHYIDDIN ACQUITTED", "Ex-PM cleared of sedition"),
    ("HUANG FACES SENATE", "Chips smuggled to China"),
    ("GERMANY SPACE PLAN", "EUR6.7bn orbital defence"),
    ("ISRAEL ARROW-4 TEST", "Missile defence test OK"),
    ("MEASLES: 1,771 CASES", "Pennsylvania, 370 in hosp."),
    ("GAZA: 22,500 TENTS HIT", "Storm floods; child drowns"),
    ("RUBIO WARNS NATO", "Spillover 'unimaginable'"),
    ("HORMUZ TANKER MINE?", "Iran claims tanker ablaze"),
    ("KENYA PUMPS FIRST OIL", "Turkana crude trucked out"),
    ("UGANDA MOURNS SINGER", "Chameleone official burial"),
    ("MARKETS CLOSE MIXED", "Brent $92.94, Nasdaq up"),
    ("BITCOIN -14% IN A DAY", "Crypto value under $2tn"),
    ("MAURITANIA BOAT TRAGEDY", "100+ feared dead, 170 live"),
    ("US JOBS: ADP +76,000", "Below 80,000 forecast"),
]


def kicker(cv, x, y, s, c=RED):
    cv.rect(x, y + 1, 10, 10, c)
    cv.text(x + 16, y, s, 2, c, bold=True)


def kyiv_scene(cv, x, y, w, h):
    for i in range(6):
        cv.rect(x, y + i * h // 6, w, h // 6 + 1,
                (150 + i * 12, 175 + i * 9, 200 + i * 6))
    # smoke
    for cx, cy, r in [(x + 300, y + 38, 34), (x + 345, y + 26, 26),
                      (x + 262, y + 52, 24), (x + 385, y + 44, 20)]:
        cv.circle(cx, cy, r, (70, 72, 80))
        cv.circle(cx - 8, cy - 8, r * 2 // 3, (96, 98, 106))
    # skyline
    base = y + h
    for bx, bw, bh in [(0, 70, 92), (76, 54, 128), (136, 62, 80),
                       (430, 58, 118), (494, 66, 88), (556, 40, 132)]:
        cv.rect(x + bx, base - bh, bw, bh, NAVY)
        for wy in range(base - bh + 10, base - 12, 18):
            for wx in range(x + bx + 8, x + bx + bw - 8, 16):
                if (wx * 7 + wy * 13) % 5:
                    cv.rect(wx, wy, 7, 9, (250, 205, 110))
    # mall block, broken roof, flames
    cv.rect(x + 205, base - 74, 215, 74, (58, 64, 82))
    cv.poly([(x + 205, base - 74), (x + 285, base - 104),
             (x + 330, base - 82), (x + 420, base - 74)], (40, 44, 60))
    for wx in range(x + 218, x + 405, 26):
        cv.rect(wx, base - 58, 16, 22, (190, 220, 235))
    for fx, fh in [(255, 52), (300, 70), (348, 46)]:
        cv.poly([(x + fx, base - 60), (x + fx + 16, base - 60 - fh),
                 (x + fx + 32, base - 60)], (240, 110, 30))
        cv.poly([(x + fx + 8, base - 60), (x + fx + 16, base - 60 - fh * 2 // 3),
                 (x + fx + 24, base - 60)], (252, 190, 60))
    # drone
    dx, dy = x + 120, y + 34
    cv.line(dx - 20, dy - 12, dx + 20, dy + 12, INK, 4)
    cv.line(dx - 20, dy + 12, dx + 20, dy - 12, INK, 4)
    cv.rect(dx - 9, dy - 6, 18, 12, INK)
    cv.line(dx + 14, dy + 10, x + 290, base - 92, RED, 2)
    cv.rect(x, base - 6, w, 6, (44, 48, 58))


def flags_scene(cv, x, y):
    # China flag
    cv.rect(x, y, 86, 54, RED)
    cv.circle(x + 16, y + 14, 6, (255, 220, 80))
    for sx, sy in [(34, 8), (40, 16), (40, 26), (34, 34)]:
        cv.circle(x + sx, y + sy, 3, (255, 220, 80))
    cv.rect(x + 42, y + 54, 4, 34, INK)
    # North Korea flag
    nx = x + 104
    cv.rect(nx, y, 86, 54, CREAM)
    cv.rect(nx, y + 8, 86, 38, (30, 80, 170))
    cv.rect(nx, y + 14, 86, 26, RED)
    cv.circle(nx + 24, y + 27, 11, CREAM)
    cv.circle(nx + 24, y + 27, 6, RED)
    cv.rect(nx + 42, y + 54, 4, 34, INK)
    # train
    ty = y + 92
    cv.rect(x - 6, ty, 210, 20, TEAL)
    cv.rect(x + 188, ty + 4, 26, 16, NAVY)
    for wx in range(x + 4, x + 200, 24):
        cv.rect(wx, ty + 5, 14, 9, (210, 235, 245))
    cv.line(x - 10, ty + 24, x + 224, ty + 24, INK, 3)


def thermometer(cv, x, y):
    cv.rect(x + 14, y, 16, 64, CREAM)
    cv.frame(x + 14, y, 16, 64, INK, 2)
    cv.rect(x + 17, y + 14, 10, 50, RED)
    cv.circle(x + 22, y + 76, 17, RED)
    cv.circle(x + 22, y + 76, 17, INK, fill=False, t=2)
    for i, lab in enumerate(["2.05", "2.0", "1.5"]):
        ty = y + 10 + i * 24
        cv.line(x + 30, ty, x + 44, ty, INK, 2)
        cv.text(x + 48, ty - 6, lab, 1, INK, bold=True)


def clipper_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (10, 18, 44))
    for i in range(46):
        sx = x + (i * 67) % w
        sy = y + (i * 37) % h
        cv.rect(sx, sy, 2, 2, CREAM)
    ex, ey = x + 62, y + h // 2
    cv.circle(ex, ey, 30, (52, 120, 205))
    cv.circle(ex - 10, ey - 8, 12, GREEN)
    cv.circle(ex + 12, ey + 12, 10, GREEN)
    for i in range(61):
        t = i / 60
        ox = int(ex + 30 + t * (w - 130))
        oy = int(ey - 44 * (1 - (2 * t - 1) ** 2))
        cv.rect(ox, oy, 3, 3, AMBER)
    sx, sy = x + w // 2, y + 22
    cv.rect(sx - 8, sy - 6, 16, 12, (220, 224, 232))
    cv.rect(sx - 44, sy - 4, 34, 8, (90, 140, 220))
    cv.rect(sx + 10, sy - 4, 34, 8, (90, 140, 220))
    jx, jy = x + w - 42, y + h // 2 + 8
    cv.circle(jx, jy, 26, (216, 164, 110))
    cv.rect(jx - 26, jy - 6, 52, 7, (196, 120, 80))
    cv.rect(jx - 26, jy + 8, 52, 6, (240, 210, 170))


def world_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (196, 222, 236))
    for gx in range(1, 6):  # graticule, keeps the mini-map tidy
        cv.line(x + gx * w // 6, y, x + gx * w // 6, y + h, (170, 200, 220), 1)
    for gy in range(1, 4):
        cv.line(x, y + gy * h // 4, x + w, y + gy * h // 4, (170, 200, 220), 1)
    land = (120, 170, 120)
    # rough continent blobs, relative coords scaled into the panel
    blobs = [
        [(4, 18), (16, 8), (30, 10), (34, 20), (28, 32), (22, 40), (16, 34), (8, 30)],      # N America
        [(24, 44), (32, 44), (36, 56), (32, 76), (27, 84), (24, 62)],                        # S America
        [(46, 16), (56, 10), (62, 16), (58, 26), (50, 28), (45, 22)],                        # Europe
        [(47, 32), (58, 30), (64, 40), (60, 62), (54, 72), (49, 54), (45, 42)],              # Africa
        [(62, 12), (80, 8), (92, 16), (90, 30), (80, 34), (74, 46), (68, 34), (60, 24)],     # Asia
        [(78, 58), (90, 56), (94, 66), (86, 74), (78, 68)],                                  # Oceania
    ]
    for blob in blobs:
        cv.poly([(x + px * w // 100, y + py * h // 100) for px, py in blob], land)
    pins = [(57, 20, "KYIV", 8, -12), (82, 32, "BEIJING", -34, 8),
            (64, 40, "RIYADH", 8, 2), (87, 27, "SEOUL", 8, -4),
            (80, 54, "JAKARTA", 8, -4), (57, 48, "HORN", 8, -4),
            (60, 34, "GAZA", -30, -4), (56, 58, "KENYA", 8, -4),
            (28, 62, "ARGENTINA", 8, -4), (18, 26, "WASHINGTON", 8, -4),
            (44, 38, "MAURITANIA", -52, 6), (48, 17, "PARIS", -32, -4)]
    for px, py, lab, dx, dy in pins:
        cx, cy = x + px * w // 100, y + py * h // 100
        cv.circle(cx, cy, 6, RED)
        cv.circle(cx, cy, 2, CREAM)
        cv.text(cx + dx, cy + dy, lab, 1, INK, bold=True)


def draw():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, 10, RED)
    cv.text(16, 18, "THURSDAY", 3, RED, bold=True)
    t = "WORLD IN ONE PAGE"
    cv.text(1008 - cv.text_w(t, 3), 18, t, 3, NAVY, bold=True)
    cv.text(16, 42, "3 DECEMBER 2026", 7, INK, bold=True)
    cv.frame(668, 40, 340, 58, INK, 3)
    cv.text(684, 48, "31 STORIES - 16+ REGIONS", 2, INK, bold=True)
    cv.text(684, 70, "ONE DAY, ONE PAGE", 2, RED, bold=True)
    cv.rect(16, 106, 992, 4, INK)
    cv.text(16, 116, "KYIV MALL HIT + KIM ENDS CHINA VISIT + NOVEMBER BREAKS 2C + CLIPPER FLEW BY", 2, NAVY, bold=True)

    # lead row
    kyiv_scene(cv, 16, 140, 596, 158)
    cv.frame(16, 140, 596, 158, INK, 3)
    kicker(cv, 16, 306, "UKRAINE - LEAD STORY")
    cv.text(16, 326, "KYIV MALL STRIKE: 4 DEAD", 3, INK, bold=True)
    cv.para(16, 356, "Russian strike on a Kyiv shopping mall kills 4 and wounds "
                     "12; a second mall was also hit.", 49, 2)
    cv.text(16, 408, "+ KHARKIV, ODESA CARGO HIT; BERLIN SUMMONS ENVOY", 2, RED, bold=True)

    rx, rw = 628, 380
    kicker(cv, rx, 140, "CHINA / NORTH KOREA", TEAL)
    cv.text(rx, 160, "KIM ENDS CHINA VISIT", 3, INK, bold=True)
    cv.para(rx, 190, "Kim Jong Un tours Tianjin dairy and port, leaves by "
                     "train; ties at a 'new stage'.", 31, 2)
    flags_scene(cv, rx + 150, 244)

    kicker(cv, rx, 344, "CLIMATE", AMBER)
    thermometer(cv, rx, 368)
    cv.text(rx + 104, 366, "NOVEMBER FIRST", 2, INK, bold=True)
    cv.text(rx + 104, 384, "MONTH OVER 2C:", 2, INK, bold=True)
    cv.text(rx + 104, 402, "2.05C, 15 DAYS AT 2C+", 2, INK, bold=True)
    cv.text(rx + 104, 426, "WMO: STRONGEST EL NINO", 2, RED, bold=True)
    cv.text(rx + 104, 444, "SINCE 1950 PEAKS DEC-JAN", 2, RED)

    # map + space/famine row
    kicker(cv, 16, 460, "WHERE IT HAPPENED", NAVY)
    world_map(cv, 16, 482, 596, 140)
    cv.frame(16, 482, 596, 140, INK, 3)

    kicker(cv, rx, 460, "SPACE - FLYBY DONE 20:14 UTC", PURPLE)
    clipper_scene(cv, rx, 482, rw, 50)
    cv.text(rx, 538, "CLIPPER SWUNG BY EARTH", 2, INK, bold=True)
    cv.text(rx, 556, "3,228 KM ASSIST; JUPITER 2030", 2, GREY)

    kicker(cv, rx, 584, "FAMINE FLASHING RED - UN", RED)
    cv.text(rx, 604, "SUDAN 19M+ HUNGRY; S. SUDAN", 2, INK, bold=True)
    cv.text(rx, 622, "1.5M EMERGENCY; $2.8BN GAP", 2, INK, bold=True)

    # briefs grid: 3 columns x 6 rows, one-sentence briefs
    cv.rect(16, 646, 992, 3, INK)
    cv.text(16, 652, "THE DAY IN BRIEF", 2, NAVY, bold=True)
    cols = [16, 352, 688]
    for i, (head, body) in enumerate(BRIEFS):
        cx = cols[i % 3]
        cy = 670 + (i // 3) * 42
        cv.rect(cx, cy + 2, 8, 8, RED if i % 2 == 0 else TEAL)
        cv.text(cx + 14, cy, head, 2, INK, bold=True)
        cv.para(cx + 14, cy + 17, body, 26, 2, GREY, leading=15)

    cv.text(16, 928, "+ SERBIA WAIVER + FORT HOOD + ARGENTINA + POPE LEO + UAE QUITS QUAD", 2, RED, bold=True)

    # timeline + sources strip
    cv.rect(0, 952, W, 72, NAVY)
    cv.text(16, 962, "DAY TIMELINE (UTC): ASIA MARKETS > KYIV + KIM > HUANG TESTIFIES > CLIPPER 20:14", 2, CREAM, bold=True)
    cv.text(16, 988, "SOURCES: REUTERS, BBC, NASA, UN, WMO - 3 DEC REPORTS, SOME LATE 2 DEC UTC", 2, (170, 200, 230))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = draw().png()
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
