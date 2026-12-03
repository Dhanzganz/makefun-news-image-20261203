#!/usr/bin/env python3
"""news-image-20261203: sum up the world news of Thursday 3 December 2026
in one image.

Pure standard library: own rasterizer, own 5x7 bitmap font, own PNG
encoder. No network, no randomness, no time dependence: two runs write
byte-identical output. Output: <MAKEFUN_OUTPUT_DIR>/entry.png
(1024x1024, well under 1 MiB).

Stories covered (all reported 3 December 2026, per Reuters / AP /
Financial Times / BBC summaries):
  1. Kim Jong Un welcomed by Xi Jinping in Beijing - first state visit
     to China in 15 years.
  2. Investing legend Warren Buffett dies at 96; tributes pour in.
  3. Pentagon confirms China tested a space weapon.
  4. Hundreds feared dead as a migrant boat capsizes off Mauritania.
  5. Markets: yen breaks 160 per dollar; Brent oil tops $96.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 pixel font, rows top to bottom, "#" = on, "." = off.
_FONT_ROWS = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}

# 5-bit row values, computed once at import.
FONT = {
    ch: tuple(int(row, 2) for row in rows)
    for ch, rows in _FONT_ROWS.items()
}


def text_width(text, scale):
    """Pixel width of text at the given scale (1px gap between glyphs)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, b

    def rect_outline(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for a in range(0, 360):
            rad = math.radians(a)
            for k in range(t):
                self.set(
                    int(cx + (r - k) * math.cos(rad)),
                    int(cy + (r - k) * math.sin(rad)),
                    color,
                )

    def ellipse(self, cx, cy, rx, ry, color, t=2):
        for a in range(0, 360):
            rad = math.radians(a)
            for k in range(t):
                self.set(
                    int(cx + (rx - k) * math.cos(rad)),
                    int(cy + (ry - k) * math.sin(rad)),
                    color,
                )

    def poly(self, pts, color):
        """Scanline fill of a simple polygon."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def star(self, cx, cy, r_out, r_in, color, rot=-90):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = math.radians(rot + i * 36)
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.poly(pts, color)

    def text(self, x, y, s, scale, color, align="left"):
        s = s.upper()
        w = text_width(s, scale)
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(
                            x + col * scale, y + row * scale, scale, scale, color
                        )
            x += 6 * scale
        return w


# ---------------------------------------------------------------- png
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    row_len = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * row_len:(y + 1) * row_len]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (22, 22, 26)
NAVY = (18, 32, 63)
NAVY_DK = (11, 30, 58)
RED = (164, 31, 36)
RED_LT = (196, 52, 44)
GOLD = (212, 160, 23)
GOLD_LT = (232, 184, 64)
TEAL = (15, 118, 110)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)
GREY = (90, 92, 98)
SKY = (122, 178, 224)


# ---------------------------------------------------------------- icons
def draw_china_flag(c, x, y, w, h):
    c.fill_rect(x, y, w, h, RED)
    c.star(x + int(w * 0.22), y + int(h * 0.28), int(h * 0.20), int(h * 0.08), GOLD_LT)
    for sx, sy in ((0.62, 0.12), (0.78, 0.24), (0.78, 0.44), (0.62, 0.56)):
        c.star(x + int(w * sx), y + int(h * sy), int(h * 0.08), int(h * 0.03), GOLD_LT)


def draw_nk_flag(c, x, y, w, h):
    band = h // 6
    c.fill_rect(x, y, w, band, (20, 80, 180))
    c.fill_rect(x, y + band, w, band // 2, WHITE)
    c.fill_rect(x, y + band + band // 2, w, h - 2 * band - band // 2, RED)
    c.fill_rect(x, y + h - band - band // 2, w, band // 2, WHITE)
    c.fill_rect(x, y + h - band, w, band, (20, 80, 180))
    c.circle(x + w // 2, y + h // 2, int(h * 0.24), WHITE)
    c.star(x + w // 2, y + h // 2, int(h * 0.20), int(h * 0.08), RED)


def draw_coin(c, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 6
    c.circle(cx, cy, r, GOLD)
    c.ring(cx, cy, r - 4, (160, 115, 10), 3)
    c.circle(cx, cy, r - 14, GOLD_LT)
    c.text(cx, cy - 18, "96", 5, (122, 84, 6), align="center")


def draw_satellite(c, x, y, w, h):
    c.fill_rect(x, y, w, h, NAVY_DK)
    for sx, sy in ((12, 18), (30, 44), (w - 16, 26), (w - 34, 60), (20, h - 20), (w - 24, h - 14)):
        c.circle(x + sx, y + sy, 2, WHITE)
    c.ellipse(x + w // 2, y + h // 2, w // 2 - 6, h // 2 - 10, (90, 130, 190), 2)
    # solar panels
    c.fill_rect(x + 8, y + h // 2 - 15, 30, 30, (46, 110, 190))
    c.fill_rect(x + w - 38, y + h // 2 - 15, 30, 30, (46, 110, 190))
    c.fill_rect(x + 38, y + h // 2 - 10, 10, 20, (150, 150, 150))
    c.fill_rect(x + w // 2 - 20, y + h // 2 - 20, 40, 40, (200, 200, 205))
    c.line(x + w // 2, y + h // 2 - 20, x + w // 2 + 12, y + h // 2 - 36, GOLD_LT, 3)
    c.circle(x + w // 2 + 12, y + h // 2 - 36, 5, GOLD_LT)


def draw_boat(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (16, 90, 110))
    # waves
    for k, wy in enumerate((h - 46, h - 30, h - 14)):
        col = (210, 235, 245) if k % 2 == 0 else (140, 200, 225)
        for px in range(0, w, 8):
            yy = y + wy + int(4 * math.sin(px / 14.0 + k))
            c.fill_rect(x + px, yy, 8, 3, col)
    # hull + mast + sail
    c.poly(
        [(x + 22, y + h - 52), (x + w - 22, y + h - 52),
         (x + w - 38, y + h - 30), (x + 38, y + h - 30)],
        (120, 70, 30),
    )
    c.line(x + w // 2, y + h - 52, x + w // 2, y + 22, (240, 235, 220), 4)
    c.poly(
        [(x + w // 2 + 4, y + 26), (x + w // 2 + 4, y + h - 56),
         (x + w - 30, y + h - 56)],
        WHITE,
    )
    c.poly(
        [(x + w // 2 - 4, y + 34), (x + w // 2 - 4, y + h - 56),
         (x + 34, y + h - 56)],
        (235, 220, 190),
    )


def draw_chart(c, x, y, w, h):
    c.fill_rect(x, y, w, h, CREAM)
    # axes
    c.line(x + 14, y + 12, x + 14, y + h - 16, GREY, 2)
    c.line(x + 14, y + h - 16, x + w - 10, y + h - 16, GREY, 2)
    # yen: falling red line
    yen = [(18, 30), (38, 44), (58, 40), (78, 62), (98, 58), (118, 84), (138, 96)]
    for i in range(len(yen) - 1):
        c.line(x + yen[i][0], y + yen[i][1], x + yen[i + 1][0], y + yen[i + 1][1], RED, 4)
    # oil: rising green line
    oil = [(18, 96), (38, 88), (58, 92), (78, 70), (98, 66), (118, 44), (138, 30)]
    for i in range(len(oil) - 1):
        c.line(x + oil[i][0], y + oil[i][1], x + oil[i + 1][0], y + oil[i + 1][1], TEAL, 4)
    c.text(x + 18, y + 8, "YEN", 2, RED)
    c.text(x + w - 46, y + 8, "OIL", 2, TEAL)


# ---------------------------------------------------------------- layout
def draw_panel(c, x, y, w, h, bar_color, icon_fn, headline, sub):
    c.fill_rect(x, y, w, h, WHITE)
    c.fill_rect(x, y, w, 8, bar_color)
    c.rect_outline(x, y, w, h, (200, 192, 172), 2)
    icon_fn(c, x + 14, y + 22, 150, h - 36)
    tx = x + 182
    tw = w - 196
    lines = wrap_text(headline, 4, tw)
    yy = y + 26
    for ln in lines[:3]:
        c.text(tx, yy, ln, 4, INK)
        yy += 34
    sub_lines = wrap_text(sub, 2, tw)
    yy += 6
    for ln in sub_lines[:3]:
        c.text(tx, yy, ln, 2, GREY)
        yy += 18


def draw():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.fill_rect(0, 0, W, 116, NAVY)
    c.text(W // 2, 16, "THE WORLD IN ONE DAY", 6, WHITE, align="center")
    c.text(W // 2, 74, "THURSDAY, 3 DECEMBER 2026", 3, GOLD_LT, align="center")
    c.fill_rect(0, 116, W, 6, RED)

    # ---- hero: Kim in Beijing
    hx, hy, hw, hh = 24, 134, 976, 384
    c.fill_rect(hx, hy, hw, hh, RED)
    c.rect_outline(hx, hy, hw, hh, GOLD, 3)
    # flags
    draw_china_flag(c, hx + 48, hy + 52, 210, 140)
    draw_nk_flag(c, hx + 300, hy + 52, 210, 140)
    c.line(hx + 48, hy + 52, hx + 48, hy + 230, (240, 235, 220), 5)
    c.line(hx + 300, hy + 52, hx + 300, hy + 230, (240, 235, 220), 5)
    c.circle(hx + 48, hy + 48, 8, GOLD_LT)
    c.circle(hx + 300, hy + 48, 8, GOLD_LT)
    # gold rule + caption under the flags
    c.fill_rect(hx + 48, hy + 232, 462, 4, GOLD)
    c.text(hx + 279, hy + 252, "XI JINPING - KIM JONG UN", 2, GOLD_LT, align="center")
    c.star(hx + 279, hy + 322, 28, 11, GOLD_LT)
    # headline + subhead
    tx = hx + 590
    c.text(tx, hy + 44, "ASIA - DIPLOMACY", 3, GOLD_LT)
    c.text(tx, hy + 84, "KIM IN", 9, WHITE)
    c.text(tx, hy + 158, "BEIJING", 9, WHITE)
    c.text(tx, hy + 240, "KIM JONG UN WELCOMED", 3, WHITE)
    c.text(tx, hy + 268, "BY XI JINPING", 3, WHITE)
    c.text(tx, hy + 306, "FIRST STATE VISIT TO", 2, (240, 210, 150))
    c.text(tx, hy + 326, "CHINA IN 15 YEARS", 2, (240, 210, 150))

    # ---- four story panels
    draw_panel(
        c, 24, 534, 480, 208, GOLD, draw_coin,
        "BUFFETT DIES AT 96",
        "Investing legend, 96. Tributes pour in from world leaders.",
    )
    draw_panel(
        c, 520, 534, 480, 208, NAVY, draw_satellite,
        "CHINA TESTS SPACE WEAPON",
        "Pentagon confirms the test as the arms race in orbit grows.",
    )
    draw_panel(
        c, 24, 758, 480, 208, TEAL, draw_boat,
        "BOAT DISASTER OFF MAURITANIA",
        "Hundreds feared dead as a migrant boat capsizes.",
    )
    draw_panel(
        c, 520, 758, 480, 208, RED, draw_chart,
        "YEN BREAKS 160",
        "Yen weakest since July. Brent oil tops $96.",
    )

    # ---- footer
    c.fill_rect(0, 982, W, 42, NAVY)
    c.text(
        W // 2, 996,
        "SOURCES: REUTERS - AP - FINANCIAL TIMES - BBC",
        2, (200, 205, 220), align="center",
    )
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, draw())
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
