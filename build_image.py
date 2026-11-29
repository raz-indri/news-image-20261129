"""Build the entry image for news-image-20261129.

Draws a one-page newspaper front page summing up Sunday 29 November
2026's world news, using only the Python standard library. The image is
1024x1024, drawn from scratch: a hand-written 5x7 bitmap font, simple
vector shapes, and a hand-written PNG encoder (zlib + struct).

Deterministic: the same input always produces the same bytes.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one string of 5 bits per row, top row first.
# Covers A-Z, a-z, 0-9 and common punctuation.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "00010"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "~": ("00000", "00000", "01101", "10110", "00000", "00000", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "`": ("01000", "00100", "00000", "00000", "00000", "00000", "00000"),
    "{": ("00110", "01000", "01000", "11110", "01000", "01000", "00110"),
    "}": ("01100", "00010", "00010", "01111", "00010", "00010", "01100"),
}

# ---------------------------------------------------------------- canvas
PAPER = (247, 243, 232)
INK = (22, 22, 26)
NAVY = (18, 33, 61)
RED = (178, 34, 34)
GOLD = (198, 156, 44)
GOLD_BG = (232, 196, 90)
BLUE = (31, 78, 121)
TEAL = (0, 120, 113)
GREY = (120, 115, 102)
LIGHT = (226, 221, 208)
WHITE = (255, 255, 255)
YELLOW = (240, 196, 25)
DARKRED = (140, 20, 20)


class Canvas:
    def __init__(self, w=W, h=H, bg=PAPER):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, color)

    def ellipse(self, cx, cy, rx, ry, color, fill=True):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) ** 2) / (rx * rx) + ((yy - cy) ** 2) / (ry * ry)
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, color)
                else:
                    if 0.85 <= v <= 1.0:
                        self.set(xx, yy, color)

    def poly(self, pts, color):
        # Filled polygon via scanline fill.
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    t = (yy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), yy, max(1, int(xs[k + 1]) - int(xs[k])), color)

    # ------------------------------------------------------------ text
    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        words = s.split(" ")
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, color, max_w, line_h=None):
        if line_h is None:
            line_h = 7 * scale + 4
        for i, line in enumerate(self.wrap(s, scale, max_w)):
            self.text(x, y + i * line_h, line, scale, color)
        return y + len(self.wrap(s, scale, max_w)) * line_h


# ------------------------------------------------------------------ png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    raw = bytearray()
    row = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * row:(y + 1) * row]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    return png

# ---------------------------------------------------------------- icons
# Each icon draws a small flat pictogram inside the box (x, y, w, h).

def icon_globe(c, x, y, r, fg, bg):
    c.circle(x, y, r, bg)
    c.circle(x, y, r, fg, fill=False)
    c.ellipse(x, y, r, r // 3, fg, fill=False)
    c.ellipse(x, y, r // 3, r, fg, fill=False)
    c.hline(x - r, y, 2 * r, fg, 2)
    # land blobs
    c.circle(x - r // 2, y - r // 3, r // 4, fg)
    c.circle(x + r // 3, y + r // 4, r // 5, fg)


def icon_ballot(c, x, y, w, h):
    # Ballot box with Spanish red-yellow-red stripes, paper going in.
    bx, by, bw, bh = x + w // 6, y + h // 3, w * 2 // 3, h * 2 // 3
    c.fill_rect(bx, by, bw, bh // 3, DARKRED)
    c.fill_rect(bx, by + bh // 3, bw, bh // 3, YELLOW)
    c.fill_rect(bx, by + 2 * bh // 3, bw, bh // 3, DARKRED)
    c.fill_rect(bx, by, bw, 3, INK)
    c.fill_rect(bx, by + bh - 3, bw, 3, INK)
    c.fill_rect(bx, by, 3, bh, INK)
    c.fill_rect(bx + bw - 3, by, 3, bh, INK)
    # slot + ballot paper
    c.fill_rect(bx + bw // 4, by - 4, bw // 2, 6, INK)
    px, py = bx + bw // 2 - 10, y + 2
    c.poly([(px, py), (px + 22, py - 4), (px + 26, py + 34), (px + 4, py + 38)],
           WHITE)
    c.line(px + 4, py + 8, px + 20, py + 6, RED, 2)
    c.line(px + 4, py + 16, px + 20, py + 14, INK, 2)
    c.line(px + 4, py + 24, px + 16, py + 22, INK, 2)


def icon_sun(c, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 4
    for k in range(12):
        import math
        a = k * math.pi / 6
        x1 = cx + int((r + 2) * math.cos(a))
        y1 = cy + int((r + 2) * math.sin(a))
        x2 = cx + int((r + 10) * math.cos(a))
        y2 = cy + int((r + 10) * math.sin(a))
        c.line(x1, y1, x2, y2, RED, 3)
    c.circle(cx, cy, r, RED)
    c.circle(cx, cy, r // 2, WHITE)


def icon_parliament(c, x, y, w, h):
    bx, by = x + w // 8, y + h // 4
    bw, bh = w * 3 // 4, h * 3 // 4
    # dome
    c.ellipse(bx + bw // 2, by + bh // 4, bw // 3, bh // 4, NAVY)
    c.fill_rect(bx, by + bh // 4, bw, bh // 8, NAVY)
    # columns
    for i in range(5):
        cx = bx + 8 + i * (bw - 16) // 4
        c.fill_rect(cx - 3, by + bh // 4 + bh // 8, 6, bh // 2, NAVY)
    # base
    c.fill_rect(bx - 4, by + bh // 4 + bh // 8 + bh // 2, bw + 8, bh // 8, NAVY)
    c.fill_rect(bx - 8, by + bh - bh // 12, bw + 16, bh // 12, NAVY)


def icon_tanker(c, x, y, w, h):
    # sea
    c.fill_rect(x, y + h * 3 // 4, w, h // 4, BLUE)
    # hull
    c.poly([(x + 4, y + h // 2), (x + w - 4, y + h // 2),
            (x + w - 12, y + h * 3 // 4), (x + 12, y + h * 3 // 4)], DARKRED)
    # containers
    c.fill_rect(x + w // 6, y + h // 4, w // 5, h // 4, YELLOW)
    c.fill_rect(x + w // 6 + w // 5 + 4, y + h // 4, w // 5, h // 4, TEAL)
    c.fill_rect(x + w // 6 + 2 * w // 5 + 8, y + h // 4, w // 5, h // 4, GOLD)
    # funnel smoke
    c.circle(x + w * 4 // 5, y + h // 6, 5, GREY)
    c.circle(x + w * 4 // 5 + 8, y + h // 6 - 6, 4, GREY)
    # mine spikes
    c.circle(x + w // 2, y + h * 5 // 6, 5, INK)


def icon_shield(c, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    c.poly([(cx - w // 3, cy - h // 3), (cx + w // 3, cy - h // 3),
            (cx + w // 3, cy), (cx, cy + h // 3),
            (cx - w // 3, cy)], BLUE)
    # missile crossing
    c.line(cx - w // 3, cy + h // 4, cx + w // 4, cy - h // 4, RED, 4)
    c.poly([(cx + w // 4, cy - h // 4), (cx + w // 3 + 4, cy - h // 4 + 2),
            (cx + w // 4 + 2, cy - h // 8)], RED)


def icon_quake(c, x, y, w, h):
    # seismograph strip
    c.fill_rect(x, y + h // 4, w, h // 2, WHITE)
    c.fill_rect(x, y + h // 4, w, 2, INK)
    c.fill_rect(x, y + h * 3 // 4, w, 2, INK)
    pts = [(x + 2, y + h // 2), (x + w // 6, y + h // 2),
           (x + w // 4, y + h // 3), (x + w // 3, y + h * 2 // 3),
           (x + w // 2, y + h // 4 + 4), (x + w * 2 // 3, y + h * 3 // 4 - 4),
           (x + w * 5 // 6, y + h // 2), (x + w - 2, y + h // 2)]
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], RED, 2)
    # cracked ground
    c.line(x, y + h - 6, x + w // 3, y + h - 10, INK, 2)
    c.line(x + w // 3, y + h - 10, x + w // 2, y + h - 4, INK, 2)
    c.line(x + w // 2, y + h - 4, x + w, y + h - 8, INK, 2)


def icon_school(c, x, y, w, h):
    bx, by, bw, bh = x + w // 6, y + h // 4, w * 2 // 3, h * 3 // 4
    c.poly([(bx - 6, by + bh // 3), (bx + bw // 2, by),
            (bx + bw + 6, by + bh // 3)], DARKRED)
    c.fill_rect(bx, by + bh // 3, bw, bh * 2 // 3, GOLD)
    c.fill_rect(bx + bw // 2 - 6, by + bh // 2, 12, bh // 2, NAVY)
    c.fill_rect(bx + 6, by + bh // 2, 10, 10, WHITE)
    c.fill_rect(bx + bw - 16, by + bh // 2, 10, 10, WHITE)
    # blast star
    cx, cy = x + w * 5 // 6, y + h // 5
    for dx, dy in [(0, -9), (7, -7), (9, 0), (7, 7), (0, 9), (-7, 7),
                   (-9, 0), (-7, -7)]:
        c.line(cx, cy, cx + dx, cy + dy, RED, 2)
    c.circle(cx, cy, 3, RED)


def icon_aid(c, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 3
    c.circle(cx, cy, r, WHITE)
    c.circle(cx, cy, r, RED, fill=False)
    c.fill_rect(cx - 4, cy - r + 6, 8, 2 * r - 12, RED)
    c.fill_rect(cx - r + 6, cy - 4, 2 * r - 12, 8, RED)


def icon_tennis(c, x, y, w, h):
    cx, cy, r = x + w // 3, y + h // 2, min(w, h) // 3
    c.circle(cx, cy, r, (150, 200, 60))
    c.circle(cx, cy, r, INK, fill=False)
    c.line(cx - r + 4, cy - r + 8, cx + r - 4, cy + r - 8, WHITE, 3)
    # trophy
    tx = x + w * 2 // 3
    c.fill_rect(tx - 2, y + h // 4, 4, h // 2, GOLD)
    c.ellipse(tx, y + h // 4 + 6, 14, 10, GOLD)
    c.fill_rect(tx - 12, y + h * 3 // 4, 24, 4, GOLD)
    c.line(tx - 14, y + h // 4 + 4, tx - 20, y + h // 4 + 14, GOLD, 3)
    c.line(tx + 14, y + h // 4 + 4, tx + 20, y + h // 4 + 14, GOLD, 3)


def icon_chess(c, x, y, w, h):
    s = min(w, h) // 5
    ox, oy = x + w // 2 - 2 * s, y + h // 2 - 2 * s
    for r in range(4):
        for col in range(4):
            colr = WHITE if (r + col) % 2 == 0 else INK
            c.fill_rect(ox + col * s, oy + r * s, s, s, colr)
    c.fill_rect(ox - 2, oy - 2, 4 * s + 4, 2, INK)
    c.fill_rect(ox - 2, oy + 4 * s, 4 * s + 4, 2, INK)
    # pawn on top
    px, py = ox + 2 * s, oy - s
    c.circle(px, py, s // 2, RED)
    c.poly([(px - s // 2, py + s // 2), (px + s // 2, py + s // 2),
            (px + s // 3, py + s)], RED)


def icon_balloon(c, x, y, w, h):
    cx, cy = x + w // 2, y + h // 3
    c.ellipse(cx, cy, w // 4, h // 4, RED)
    c.ellipse(cx, cy, w // 6, h // 6, (255, 120, 120))
    c.poly([(cx - 6, cy + h // 4), (cx + 6, cy + h // 4), (cx, cy + h // 4 + 8)],
           RED)
    c.line(cx, cy + h // 4 + 8, cx, y + h - 6, INK, 2)
    # small stars
    for sx, sy in [(x + 6, y + 8), (x + w - 10, y + 14)]:
        c.line(sx - 4, sy, sx + 4, sy, GOLD, 2)
        c.line(sx, sy - 4, sx, sy + 4, GOLD, 2)


def lead_illustration(c, x, y, w, h):
    # Big ballot box with Spanish stripes, a ballot dropping in,
    # and a small crowd below. Drawn flat, original art.
    bx, by, bw, bh = x + 30, y + 60, 210, 110
    c.fill_rect(bx, by, bw, bh // 3, DARKRED)
    c.fill_rect(bx, by + bh // 3, bw, bh // 3, YELLOW)
    c.fill_rect(bx, by + 2 * bh // 3, bw, bh // 3, DARKRED)
    c.fill_rect(bx, by, bw, 4, INK)
    c.fill_rect(bx, by + bh - 4, bw, 4, INK)
    c.fill_rect(bx, by, 4, bh, INK)
    c.fill_rect(bx + bw - 4, by, 4, bh, INK)
    c.fill_rect(bx + bw // 3, by - 6, bw // 3, 8, INK)
    # ballot paper sliding into the slot
    px, py = bx + bw // 2 - 16, y + 6
    c.poly([(px, py), (px + 36, py - 6), (px + 42, py + 52), (px + 6, py + 58)],
           WHITE)
    c.line(px + 8, py + 10, px + 34, py + 6, RED, 3)
    c.line(px + 8, py + 22, px + 34, py + 18, INK, 3)
    c.line(px + 8, py + 34, px + 28, py + 31, INK, 3)
    # "29N" on the box, navy on the yellow stripe for contrast
    c.text(bx + bw // 2 - 27, by + bh // 2 - 12, "29N", 3, NAVY)
    # crowd silhouettes, clear of the box
    base = y + h - 18
    for i, cx in enumerate([x + 40, x + 100, x + 170, x + 250, x + 320]):
        col = [NAVY, RED, TEAL, BLUE, (90, 60, 120)][i]
        c.circle(cx, base - 34, 13, col)
        c.ellipse(cx, base - 6, 18, 16, col)
    # sun rays behind the box
    import math
    cx, cy = bx + bw // 2, by - 4
    for k in range(9):
        a = math.pi * (0.15 + 0.09 * k)
        x1 = cx + int(150 * math.cos(a))
        y1 = cy - int(60 * math.sin(a))
        x2 = cx + int(170 * math.cos(a))
        y2 = cy - int(78 * math.sin(a))
        c.line(x1, y1, x2, y2, GOLD, 3)

# ---------------------------------------------------------------- layout
# Stories verified against reports published on Sunday 29 November 2026.
# Events are those that happened, or were first reported, on 29 Nov 2026
# in some time zone; several happened late on Saturday 28 Nov in their
# local time and were the morning's news across Asia on the 29th.

LEAD = {
    "kicker": "SPAIN DECIDES",
    "headline": "SPAIN VOTES",
    "sub": ("38.6 million Spaniards choose a new parliament in a snap "
            "election today. Polls put the centre-right PP ahead - but "
            "short of a majority without the far-right Vox."),
    "sub2": "350 seats in play, 176 to govern. Polls open 9am to 8pm.",
}

# Big cards: (kicker, headline, deck, icon function)
BIG = [
    ("TAIWAN", "KMT HOLDS 11 OF 22",
     "KMT 11, DPP 10, one independent. Nuclear vote passes, 62% yes.",
     icon_sun),
    ("ISRAEL", "NETANYAHU OFFERS RIVAL FIRST TURN",
     "Netanyahu offers Eisenkot the first turn as PM. Talks due today.",
     icon_parliament),
    ("THE GULF", "OPEC+ MEETS AS HORMUZ CRISIS",
     "Ministers meet today as Gulf oil stays in focus after mine claims.",
     icon_tanker),
    ("RIYADH", "HOUTHIS CLAIM RIYADH HIT",
     "Saudi defences stop a cruise missile aimed at Riyadh overnight.",
     icon_shield),
    ("LOS ANGELES", "M5.0 QUAKE HITS LOS ANGELES",
     "Strongest LA-area shake in 12 years. M4.5 aftershock follows.",
     icon_quake),
    ("KUNAR, AFGHANISTAN", "SCHOOL BLAST KILLS 10 CHILDREN",
     "Blast at a mining depot by a school kills 10 pupils, wounds 110.",
     icon_school),
]

# Small cards: (kicker, headline, deck, icon function)
SMALL = [
    ("GAZA", "MSF MOURNS TWO MORE",
     "Funerals in Gaza City for two watchmen killed outside a clinic.",
     icon_aid),
    ("DAVIS CUP", "DAVIS CUP FINAL TODAY",
     "Spain face Italy in Bologna. Alcaraz, 6-2, 6-1, beat Britain.",
     icon_tennis),
    ("CHESS", "CHESS LEVEL AT 2-2",
     "Gukesh-Sindarov draw game 4. Game 5 today, Sindarov White.",
     icon_chess),
    ("NEW YORK", "MACY'S 100TH PARADE",
     "A day late, after a storm forced the first postponement ever.",
     icon_balloon),
]

FOOTER_1 = ("ALSO: El Nino floods - Black Friday sales surge - "
            "Qatar GP: Russell on pole")
FOOTER_2 = "Compiled from reports published on Sunday, 29 November 2026"


def build_canvas():
    c = Canvas()

    # ---- masthead -------------------------------------------------
    c.fill_rect(0, 0, W, 124, NAVY)
    icon_globe(c, 66, 62, 40, GOLD, (30, 50, 90))
    c.text_center(512 + 30, 34, "THE SUNDAY GLOBE", 8, WHITE)
    c.hline(0, 124, W, GOLD, 4)

    # ---- date strip ------------------------------------------------
    c.fill_rect(0, 128, W, 32, GOLD_BG)
    c.text_center(512, 132, "SUNDAY, 29 NOVEMBER 2026", 4, NAVY)
    c.hline(0, 160, W, NAVY, 2)

    # ---- lead story -------------------------------------------------
    lx, ly = 24, 168
    c.text(lx, ly + 18, LEAD["kicker"], 3, RED)
    c.text(lx, ly + 46, LEAD["headline"], 8, INK)
    y = ly + 118
    y = c.paragraph(lx, y, LEAD["sub"], 2, INK, 560, line_h=19)
    y += 8
    c.paragraph(lx, y, LEAD["sub2"], 2, BLUE, 560, line_h=19)
    # divider + illustration
    c.vline(604, ly + 18, 220, LIGHT, 2)
    lead_illustration(c, 620, ly + 10, 380, 240)

    # ---- rules -------------------------------------------------------
    c.hline(24, 416, 976, INK, 3)

    # ---- big cards, two rows of three -------------------------------
    col_w, col_x = 318, [24, 354, 684]
    row_y = [424, 612]
    for i, (kicker, head, deck, icon) in enumerate(BIG):
        x = col_x[i % 3]
        y = row_y[i // 3]
        c.text(x, y, kicker, 2, RED)
        hy = y + 20
        head_lines = c.wrap(head, 3, col_w)
        for j, ln in enumerate(head_lines):
            c.text(x, hy + j * 26, ln, 3, INK)
        iy = hy + len(head_lines) * 26 + 8
        c.fill_rect(x, iy, 96, 64, LIGHT)
        c.fill_rect(x, iy, 96, 2, GREY)
        c.fill_rect(x, iy + 62, 96, 2, GREY)
        icon(c, x + 8, iy + 4, 80, 56)
        c.paragraph(x + 108, iy + 2, deck, 2, INK, col_w - 108, line_h=19)
        if i % 3 < 2:
            c.vline(x + col_w + 6, y, 172, LIGHT, 2)

    c.hline(24, 604, 976, LIGHT, 2)
    c.hline(24, 792, 976, INK, 3)

    # ---- small cards, one row of four -------------------------------
    scol_w, scol_x = 235, [24, 271, 518, 765]
    y = 800
    for i, (kicker, head, deck, icon) in enumerate(SMALL):
        x = scol_x[i]
        c.fill_rect(x, y, 48, 40, LIGHT)
        icon(c, x + 4, y + 2, 40, 36)
        c.text(x + 56, y + 2, kicker, 2, RED)
        hy = y + 46
        for j, ln in enumerate(c.wrap(head, 3, scol_w)):
            c.text(x, hy + j * 26, ln, 3, INK)
        c.paragraph(x, hy + 56, deck, 2, INK, scol_w, line_h=18)
        if i < 3:
            c.vline(x + scol_w + 6, y, 160, LIGHT, 2)

    # ---- footer -------------------------------------------------------
    c.hline(24, 972, 976, INK, 3)
    c.text_center(512, 982, FOOTER_1, 2, INK)
    c.text_center(512, 1000, FOOTER_2, 2, GREY)
    return c


def build_png_bytes():
    return encode_png(build_canvas())


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    data = build_png_bytes()
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))
