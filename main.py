"""Funniest Screenshot On Your Phone - round 2 entry.

Draws a phone lock screen: the Notification Centre on payday morning.
Five bank notifications, four minutes apart, tell the whole story in
numbers - the salary arrives, the bills eat it, and $3.12 is left.

Everything is drawn from scratch with the Python standard library only:
a tiny 5x7 bitmap font, a pixel buffer, and a hand-rolled PNG encoder
(zlib). No image files are read, no network, no clock, no randomness -
the output is byte-identical on every run.

The program writes one image to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""

import os
import struct
import zlib

W, H = 576, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font: '#' is ink, '.' is empty. Seven rows per glyph.
FONT = {
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "$": ["..#..", ".####", "#.#...", ".###.", "...#.", "####..", "..#.."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#..#", "#..##"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "0": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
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
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
}

# ------------------------------------------------------------ pixel buffer
# buf is a bytearray of W*H*3 (RGB). All drawing is deterministic.
buf = bytearray(W * H * 3)


def put(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def blend(x, y, r, g, b, a):
    """Blend colour (r,g,b) over the pixel at (x,y) with alpha a (0..1)."""
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + r * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + g * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + b * a)


def fill_rect(x0, y0, x1, y1, col):
    r, g, b = col
    for y in range(max(0, y0), min(H, y1)):
        base = (y * W + max(0, x0)) * 3
        for x in range(max(0, x0), min(W, x1)):
            buf[base] = r
            buf[base + 1] = g
            buf[base + 2] = b
            base += 3


def round_rect(x0, y0, x1, y1, rad, col, alpha=1.0):
    """Filled rounded rectangle, optionally translucent."""
    r, g, b = col
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(x0 + rad - x, 0, x - (x1 - 1 - rad))
            dy = max(y0 + rad - y, 0, y - (y1 - 1 - rad))
            if dx * dx + dy * dy <= rad * rad:
                if alpha >= 1.0:
                    put(x, y, r, g, b)
                else:
                    blend(x, y, r, g, b, alpha)


def circle_filled(cx, cy, rad, col, alpha):
    r, g, b = col
    for y in range(cy - rad, cy + rad + 1):
        for x in range(cx - rad, cx + rad + 1):
            d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if d2 <= rad * rad:
                a = alpha * max(0.0, 1.0 - (d2 ** 0.5) / rad)
                blend(x, y, r, g, b, a)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, col, bold=False):
    r, g, b = col
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for c in range(5):
                if bits[c] == "#":
                    for dy in range(scale):
                        for dx in range(scale):
                            put(cx + c * scale + dx, y + row * scale + dy, r, g, b)
                            if bold:
                                put(cx + c * scale + dx + 1, y + row * scale + dy, r, g, b)
        cx += 6 * scale


def draw_text_centered(cx, y, s, scale, col, bold=False):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, col, bold)


# ------------------------------------------------------------------ scene
def paint_background():
    top = (11, 16, 44)
    bottom = (46, 30, 88)
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        base = y * W * 3
        for x in range(W):
            buf[base] = r
            buf[base + 1] = g
            buf[base + 2] = b
            base += 3
    # soft warm glow top-left, cool glow bottom-right
    circle_filled(110, 170, 260, (255, 150, 80), 0.20)
    circle_filled(480, 900, 280, (60, 180, 220), 0.16)
    circle_filled(500, 110, 170, (150, 90, 255), 0.14)


def paint_status_bar():
    white = (255, 255, 255)
    draw_text(28, 16, "9:04", 2, white, bold=True)
    # signal bars
    bx = 452
    for i, h in enumerate((6, 10, 14, 18)):
        fill_rect(bx + i * 7, 34 - h, bx + i * 7 + 5, 34, white)
    # battery: outline + 80% fill + nub
    fill_rect(492, 18, 530, 32, white)
    fill_rect(494, 20, 528, 30, (11, 16, 44))
    fill_rect(496, 22, 522, 28, white)
    fill_rect(532, 22, 535, 28, white)


def paint_lock_icon():
    white = (255, 255, 255)
    dark = (11, 16, 44)
    # shackle: arc of dots, tighter than the body so it reads as a lock
    cx, cy, rad = 288, 60, 11
    for deg in range(180, 361, 3):
        import math
        a = math.radians(deg)
        for t in range(3):
            put(int(cx + (rad + t - 1) * math.cos(a)),
                int(cy + (rad + t - 1) * math.sin(a)), *white)
    round_rect(274, 60, 302, 82, 6, white)
    # keyhole
    for y in range(68, 75):
        for x in range(286, 291):
            dx, dy = x - 288, y - 71
            if dx * dx + dy * dy <= 6:
                put(x, y, *dark)
    fill_rect(287, 72, 290, 78, dark)


def paint_card(y0, height, icon_col, icon_glyph, app, when,
               title, amount, amount_col, subline=None):
    x0, x1 = 24, 552
    round_rect(x0, y0, x1, y0 + height, 26, (242, 242, 247), alpha=0.93)
    # icon
    round_rect(x0 + 20, y0 + 24, x0 + 80, y0 + 84, 16, icon_col)
    gw = text_width(icon_glyph, 5)
    draw_text(x0 + 50 - gw // 2, y0 + 24 + (60 - 35) // 2,
              icon_glyph, 5, (255, 255, 255), bold=True)
    # app name + time
    draw_text(x0 + 96, y0 + 22, app, 2, (85, 85, 92), bold=True)
    tw = text_width(when, 2)
    draw_text(x1 - 20 - tw, y0 + 22, when, 2, (120, 120, 128))
    # title
    draw_text(x0 + 96, y0 + 48, title, 3, (20, 20, 26), bold=True)
    # amount
    ascale = 5 if subline else 4
    ay = y0 + 76 if subline else y0 + 78
    draw_text(x0 + 96, ay, amount, ascale, amount_col, bold=True)
    if subline:
        draw_text(x0 + 96, y0 + 120, subline, 2, (85, 85, 92))


def paint():
    paint_background()
    paint_status_bar()
    paint_lock_icon()
    white = (255, 255, 255)
    draw_text_centered(288, 92, "Sunday, December 6", 2, (225, 225, 235))
    draw_text_centered(288, 120, "9:04", 11, white, bold=True)

    green = (48, 194, 79)
    red = (244, 63, 49)
    dark_red = (196, 30, 26)
    dark_green = (24, 140, 62)
    dark = (20, 20, 26)
    # Payday, four minutes: 2400.00 in, 1850.00 + 212.50 + 334.38 out,
    # 3.12 left. The maths checks out exactly.
    y = 250
    paint_card(y, 118, green, "$", "BANK", "9:00 AM",
               "Salary received", "+$2,400.00", dark_green)
    y += 132
    paint_card(y, 118, green, "$", "BANK", "9:01 AM",
               "Rent paid", "-$1,850.00", dark_red)
    y += 132
    paint_card(y, 118, green, "$", "BANK", "9:02 AM",
               "Electric bill", "-$212.50", dark_red)
    y += 132
    paint_card(y, 118, green, "$", "BANK", "9:03 AM",
               "Groceries", "-$334.38", dark_red)
    y += 132
    paint_card(y, 150, red, "!", "BANK", "9:04 AM",
               "Low balance alert", "$3.12", dark_red,
               subline="Have a great day!")

    draw_text_centered(288, 962, "Swipe up to open", 2, (210, 210, 220))
    round_rect(246, 1000, 330, 1006, 3, white)


# --------------------------------------------------------------------- png
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    paint()
    data = png_bytes()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
