"""Cat on the keyboard, caught mid-crime, denying everything.

Stdlib-only picture: writes one 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import struct
import zlib

TITLE = "I did not send 'jjjjjjjj' to your boss at 9:04 — I was asleep on the warm keys, and the paw in the webcam frame is circumstantial."
W = H = 1024

# palette
BG_TOP = (24, 48, 74)
BG_BOT = (10, 24, 44)
SCREEN = (13, 32, 48)
SCREEN_BAR = (27, 66, 92)
GLOW = (255, 214, 64)
WHITE = (255, 252, 244)
INK = (28, 24, 38)
RED = (232, 48, 64)
ORANGE = (246, 144, 44)
ORANGE_D = (214, 104, 28)
CREAM = (255, 232, 196)
PINK = (248, 132, 152)
TEAL = (38, 178, 170)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00010", "00000", "00010", "00010", "00010", "10010", "01100"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    ";": ("00000", "00100", "00100", "00000", "00100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000",) * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(max(0, int(y0)), min(H, int(y1))):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y + 1, c)

    def ring(self, cx, cy, rx, ry, thick, c):
        self.ellipse(cx, cy, rx, ry, c)
        self.ellipse(cx, cy, rx - thick, ry - thick, SCREEN if False else c)
        # caller overpaints centre when a true ring is needed

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.rect(a, y, b, y + 1, c)

    def line(self, x1, y1, x2, y2, thick, c):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                         thick / 2, thick / 2, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, c)

    def text(self, s, x, y, scale, c, spacing=2):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + (gx + 1) * scale, y + (gy + 1) * scale, c)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale, spacing=2):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(png)


def draw():
    cv = Canvas()
    # background gradient + glow
    for y in range(H):
        t = y / H
        cv.rect(0, y, W, y + 1,
                tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3)))
    cv.ellipse(512, 300, 470, 300, (34, 84, 104))

    # ---- monitor with the incriminating message ----
    cv.rrect(78, 42, 946, 512, 34, INK)
    cv.rrect(104, 68, 920, 486, 22, SCREEN)
    cv.rect(104, 68, 920, 140, SCREEN_BAR)
    cv.text("TO: BOSS", 140, 88, 6, WHITE)
    cv.rrect(612, 80, 904, 130, 24, RED)
    cv.text("SENT 9:04!", 632, 92, 4, WHITE)
    # glowing gibberish, huge so it reads at thumbnail size
    for dx, dy in ((3, 3), (-3, 0), (0, -3)):
        cv.text("jjjjjjjj", 150 + dx, 172 + dy, 15, (120, 92, 10))
    cv.text("jjjjjjjj", 150, 172, 15, GLOW)
    cv.text("jjjj asdf;lkj", 152, 300, 6, (140, 240, 210))
    cv.rect(452, 512, 572, 552, INK)          # monitor neck

    # ---- cat body (behind keyboard) ----
    cv.ellipse(512, 830, 300, 172, ORANGE)
    cv.ellipse(512, 852, 190, 138, CREAM)

    # ears, flattened back in alarm
    cv.poly([(268, 470), (238, 262), (430, 372)], ORANGE)
    cv.poly([(756, 470), (786, 262), (594, 372)], ORANGE)
    cv.poly([(292, 440), (276, 318), (398, 384)], PINK)
    cv.poly([(732, 440), (748, 318), (626, 384)], PINK)

    # head
    cv.ellipse(512, 590, 272, 238, ORANGE)
    cv.ellipse(512, 668, 188, 138, CREAM)      # muzzle / chest blaze
    # tabby stripes on forehead and cheeks
    for x in (408, 478, 548, 618):
        cv.line(x, 392, x - 12, 452, 20, ORANGE_D)
    for sx, sy, ex, ey in ((262, 600, 338, 622), (762, 600, 686, 622),
                           (278, 668, 350, 676), (746, 668, 674, 676)):
        cv.line(sx, sy, ex, ey, 16, ORANGE_D)

    # tilted halo: innocent, allegedly
    cv.ellipse(512, 322, 128, 34, GLOW)
    cv.ellipse(512, 322, 104, 20, SCREEN)

    # ---- face: wide innocent eyes, pupils slid toward the screen ----
    for cx in (402, 622):
        cv.ellipse(cx, 572, 76, 92, WHITE)
        cv.ellipse(cx + 26, 548, 34, 46, INK)          # pupil looking up-right
        cv.ellipse(cx + 38, 530, 12, 16, WHITE)        # highlight
    # raised worried brows, arched high over the eyes
    cv.line(336, 474, 402, 448, 13, INK)
    cv.line(402, 448, 468, 474, 13, INK)
    cv.line(556, 474, 622, 448, 13, INK)
    cv.line(622, 448, 688, 474, 13, INK)
    # nose + tiny caught "o" mouth
    cv.poly([(482, 664), (542, 664), (512, 696)], PINK)
    cv.ellipse(512, 736, 30, 38, (120, 44, 52))
    cv.ellipse(512, 748, 18, 20, PINK)
    # blush + whiskers
    cv.ellipse(322, 690, 52, 28, (250, 170, 140))
    cv.ellipse(702, 690, 52, 28, (250, 170, 140))
    for sx, sy, ex, ey in ((380, 682, 196, 648), (380, 706, 202, 716),
                           (644, 682, 828, 648), (644, 706, 822, 716)):
        cv.line(sx, sy, ex, ey, 7, WHITE)
    # sweat drops of the falsely accused
    for cx, cy in ((226, 470), (798, 470)):
        cv.poly([(cx, cy - 52), (cx - 26, cy + 22), (cx + 26, cy + 22)], (140, 220, 250))
        cv.ellipse(cx, cy + 24, 26, 24, (140, 220, 250))

    # ---- speech bubble: the denial ----
    cv.poly([(238, 392), (330, 472), (150, 452)], WHITE)
    cv.rrect(36, 226, 330, 410, 44, WHITE)
    cv.text("NOT", 92, 252, 9, INK)
    cv.text("ME!", 92, 330, 9, RED)

    # ---- raised paw, palm out: "stop, wasn't me" ----
    cv.line(300, 820, 196, 668, 92, ORANGE)
    cv.ellipse(186, 622, 86, 96, ORANGE)
    cv.ellipse(186, 646, 44, 48, PINK)                  # main pad
    for tx, ty in ((122, 556), (172, 532), (224, 540), (258, 584)):
        cv.ellipse(tx, ty, 24, 30, PINK)                # toe beans

    # ---- keyboard the cat is sitting on ----
    cv.poly([(52, 856), (972, 856), (1004, 1006), (20, 1006)], (36, 40, 58))
    keys = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM"]
    for row, letters in enumerate(keys):
        y = 876 + row * 44
        x = 84 + row * 34
        for ch in letters:
            hot = ch == "J"
            cv.rrect(x, y, x + 72, y + 36, 8, GLOW if hot else (226, 232, 240))
            cv.text(ch, x + 24, y + 8, 3, INK)
            x += 82
    cv.rrect(806, 964, 964, 1000, 8, RED)               # ENTER, under the tail
    cv.text("ENTER", 830, 972, 3, WHITE)

    # planted paw, still on the glowing J key
    cv.line(700, 800, 742, 896, 96, ORANGE)
    cv.ellipse(748, 912, 92, 58, ORANGE)
    for tx in (688, 736, 784, 826):
        cv.ellipse(tx, 946, 24, 22, ORANGE_D)
    cv.ellipse(748, 900, 40, 26, PINK)

    # tail curled round, tip pressing ENTER (how it got sent)
    pts = [(800, 860), (900, 830), (962, 876), (930, 940), (884, 966)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        cv.line(x1, y1, x2, y2, 52, ORANGE)
    for x, y in ((918, 842), (956, 892)):
        cv.ellipse(x, y, 30, 20, ORANGE_D)              # tail stripes
    cv.ellipse(884, 966, 34, 26, CREAM)                 # tail tip on ENTER
    return cv


def main():
    cv = draw()
    try:
        cv.save("/output/entry.png")
    except OSError:
        cv.save(os.path.join("output", "entry.png"))


if __name__ == "__main__":
    main()
