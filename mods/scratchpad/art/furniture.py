"""The Scratch Pad: pixel-art room furniture (cat tree, window, bookshelf, rug).
Usage: python furniture.py <out_dir> [preview.png]
One art pixel = one SVG unit; the mod scales everything by the same factor as the cats.
"""
import os, sys, random

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

PAL = {
    "K": "#7A6577",  # soft plum outline (matches the cats' warmth)
    "W": "#FFC8A2", "w": "#E8A982",            # wood (palette peach) + shade
    "C": "#CBAACB", "c": "#A983A9",            # carpet (palette lavender) + shade
    "S": "#F6EAC2", "s": "#DCCB9A",            # sisal rope
    "P": "#F3B0C3", "p": "#E39BB0",            # pink (pompom, curtains)
    "A": "#ABDEE6", "a": "#C9EBF0",            # sky + light sky
    "F": "#FFFDF8",                            # window frame / clouds
    "b": "#F6EAC2",                            # bookshelf back
    "G": "#97C1A9", "g": "#B6CFB6",            # plant leaves
    "T": "#FFAEA5",                            # terracotta pot
    "R": "#A2E1DB", "r": "#8FCACA", "m": "#CCE2CB",  # rug
}
BOOKS = ["#ABDEE6", "#CBAACB", "#FFFFB5", "#F3B0C3", "#97C1A9", "#FF968A", "#8FCACA", "#FFC8A2", "#55CBCD"]

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [[None] * w for _ in range(h)]
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.g[y][x] = c
    def rect(self, x0, y0, x1, y1, fill, outline=None):  # inclusive
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                edge = outline and (x in (x0, x1) or y in (y0, y1))
                self.px(x, y, outline if edge else fill)
    def svg(self):
        rects = []
        for y, row in enumerate(self.g):
            x = 0
            while x < self.w:
                c = row[x]
                if c is None: x += 1; continue
                x1 = x
                while x1 < self.w and row[x1] == c: x1 += 1
                col = PAL.get(c, c)
                rects.append(f'<rect x="{x}" y="{y}" width="{x1-x}" height="1" fill="{col}"/>')
                x = x1
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w*4}" height="{self.h*4}" shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")

# ---------------- cat tree: 40 x 78 ----------------
# Platform tops (where sleeping cats lie) are at y = 12, 36, 60; the mod uses these.
def cat_tree():
    c = Canvas(40, 78)
    # sisal post
    for y in range(4, 75):
        c.px(17, y, "K"); c.px(22, y, "K")
        for x in range(18, 22): c.px(x, y, "s" if y % 2 else "S")
    c.rect(17, 3, 22, 3, "K")
    # platforms: (x0, x1, top_y)
    for x0, x1, y in ((2, 30, 12), (12, 39, 36), (0, 26, 60)):
        c.rect(x0, y, x1, y + 4, "C", "K")
        for x in range(x0 + 1, x1): c.px(x, y + 3, "c")
    # base
    c.rect(4, 73, 36, 77, "C", "K")
    for x in range(5, 36): c.px(x, 76, "c")
    # dangling pompom toy under the top platform
    for y in range(17, 22): c.px(27, y, "c")
    c.rect(25, 22, 29, 26, "P", "K")
    c.px(25, 22, None); c.px(29, 22, None); c.px(25, 26, None); c.px(29, 26, None)
    c.px(26, 23, "F")
    for y in (23, 24, 25): c.px(28, y, "p")
    return c

# ---------------- window with curtains: 60 x 40 ----------------
def window():
    c = Canvas(60, 39)
    # glass + frame
    c.rect(8, 2, 51, 33, "A", "K")
    for x in range(9, 51):
        for y in range(3, 33):
            if y > 20: c.px(x, y, "a")
    c.rect(9, 3, 50, 4, "F"); c.rect(9, 31, 50, 32, "F")
    c.rect(9, 3, 10, 32, "F"); c.rect(49, 3, 50, 32, "F")
    c.rect(29, 3, 30, 32, "F"); c.rect(9, 17, 50, 18, "F")
    # clouds
    for (cx, cy) in ((17, 9), (38, 23)):
        c.rect(cx, cy, cx + 6, cy + 1, "F"); c.rect(cx + 2, cy - 1, cx + 4, cy - 1, "F")
    # sill
    c.rect(5, 33, 54, 36, "F", "K")
    # curtain rod
    c.rect(2, 0, 57, 1, "w")
    # curtains hanging straight down each side, with vertical folds
    for y in range(2, 38):
        for i in range(8):
            col = "p" if i in (2, 5) else "P"
            c.px(1 + i, y, col); c.px(58 - i, y, col)
        c.px(0, y, "K"); c.px(9, y, "K"); c.px(50, y, "K"); c.px(59, y, "K")
    for x in list(range(0, 10)) + list(range(50, 60)):
        c.px(x, 38, "K")
    return c

# ---------------- bookshelf with a plant: 40 x 62 ----------------
def bookshelf():
    rnd = random.Random(7)
    c = Canvas(40, 62)
    top = 8
    c.rect(0, top, 39, 61, "b", "K")
    for x in (1, 2, 37, 38):
        for y in range(top + 1, 61): c.px(x, y, "W")
    shelves = [top + 1, top + 18, top + 35, top + 51]
    for sy in shelves:
        c.rect(1, sy, 38, sy + 1, "W")
        for x in range(1, 39): c.px(x, sy + 1, "w")
    for sy, ny in zip(shelves[:-1], shelves[1:]):
        x = 3
        while x < 35:
            bw = rnd.choice((2, 3, 3, 4))
            if x + bw > 36: break
            bh = rnd.randint(9, ny - sy - 3)
            col = rnd.choice(BOOKS)
            c.rect(x, ny - bh, x + bw - 1, ny - 1, col, "K")
            if bw >= 3: c.px(x + 1, ny - bh + 2, "F")
            x += bw + (1 if rnd.random() < 0.25 else 0)
    # potted plant on top
    c.rect(26, 3, 33, 8, "T", "K")
    for (x, y) in ((28, 0), (27, 1), (29, 1), (31, 0), (30, 1), (32, 1), (25, 2), (34, 2)):
        c.px(x, y, "G")
    for x in range(26, 34): c.px(x, 2, "g")
    return c

# ---------------- oval rug: 96 x 14 ----------------
def rug():
    c = Canvas(96, 14)
    cx, cy, rx, ry = 47.5, 6.5, 47.5, 6.5
    for y in range(14):
        for x in range(96):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1:
                c.px(x, y, "K" if d > 0.86 else "r" if d > 0.66 else "m" if 0.38 < d <= 0.48 else "R")
    return c

# ---------------- what the active tab's cat wears (the user picks one) ----------------
# Keep each piece left-right symmetric: the same file sits on cats facing either way.
def sprite(rows, pal):
    c = Canvas(len(rows[0]), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".": c.px(x, y, pal[ch])
    return c

def crown():  # 9 x 6, tiny princess crown
    return sprite([
        "....o....",
        "...oJo...",
        ".o.oYo.o.",
        "oYoYYYoYo",
        "oYYYJYYYo",
        "ooooooooo",
    ], {"o": "#B98A3E", "Y": "#F6D77A", "J": "#F3B0C3"})

def top_hat():  # 9 x 8, plum with a pink band
    return sprite([
        "..ooooo..",
        "..oHhHo..",
        "..oHhHo..",
        "..oHHHo..",
        "..oPPPo..",
        "..oHHHo..",
        "ooooooooo",
        "ooooooooo",
    ], {"o": "#3E3448", "H": "#6B5A7A", "h": "#8E7C9E", "P": "#F3B0C3"})

def party_hat():  # 7 x 9, striped cone with a pompom
    return sprite([
        "..oYo..",
        "..oYo..",
        "...o...",
        "..oAo..",
        "..oBo..",
        ".oAAAo.",
        ".oBBBo.",
        "oAAAAAo",
        "ooooooo",
    ], {"o": "#7A6577", "Y": "#F6D77A", "A": "#ABDEE6", "B": "#F3B0C3"})

def beanie():  # 10 x 7, sage knit with a cream pompom
    return sprite([
        "...oooo...",
        "...oYYo...",
        "..oooooo..",
        ".oMMmMMMo.",
        "oMMmMMMmMo",
        "oNoNoNoNoo",
        "oooooooooo",
    ], {"o": "#5E7F6B", "Y": "#FFFDF8", "M": "#97C1A9", "m": "#B6CFB6", "N": "#CCE2CB"})

def bow_tie():  # 9 x 5, teal (no fur is near it, so it shows on every cat), worn under the chin
    return sprite([
        "oo.....oo",
        "oBBoooBBo",
        "oBbo#obBo",
        "oBBoooBBo",
        "oo.....oo",
    ], {"o": "#2F6B6B", "B": "#55CBCD", "b": "#A2E1DB", "#": "#3FA9AB"})

# ---------------- cardboard box where archived cats hide: 26 x 17 ----------------
BOX = {"o": "#8A6A4E", "B": "#E8C39A", "b": "#D4A97C", "d": "#B98D66", "t": "#F6EAC2"}
class BoxCanvas(Canvas):
    """Canvas whose letter colors come from BOX (hex colors pass straight through)."""
    def px(self, x, y, c):
        super().px(x, y, BOX.get(c, c) if c else c)

PEEK = [  # a cat's head peeking over the rim (rows below the eyes are hidden by the box)
    ".K....K.",
    "KOK..KOK",
    "KOOKKOOK",
    "KOOOOOOK",
    "KOEOOEOK",
]
def box(full):
    c = BoxCanvas(30, 20)
    RIM = 8
    if full:  # a grey cat and an orange cat peeking out
        for (x0, fur) in ((6, ("#AEB4BF", "#3B404B")), (16, ("#F2A65E", "#5A3A22"))):
            for dy, row in enumerate(PEEK):
                for dx, ch in enumerate(row):
                    if ch != ".":
                        c.px(x0 + dx, RIM - 5 + dy, {"K": fur[1], "O": fur[0], "E": "#2E2A30"}[ch])
    # open flaps, leaning outwards
    for k in range(1, 4):
        y = RIM - k
        for x in range(2 - k + 1, 8 - k): c.px(x, y, "b")
        for x in range(23 + k, 29 + k - 1): c.px(x, y, "b")
        c.px(2 - k, y, "o"); c.px(8 - k, y, "o"); c.px(22 + k, y, "o"); c.px(28 + k - 1, y, "o")
    for x in range(-1 + 0, 6): c.px(x, RIM - 4, "o")
    for x in range(25, 31): c.px(x, RIM - 4, "o")
    c.rect(1, RIM, 28, RIM + 2, "b", "o")          # rim
    c.rect(2, RIM + 2, 27, 19, "B", "o")           # front
    for x in range(3, 27): c.px(x, RIM + 3, "d")
    c.rect(12, RIM + 2, 17, 18, "t")               # tape
    for y in range(RIM + 2, 19): c.px(12, y, "b"); c.px(17, y, "b")
    return c

PIECES = {"cat_tree": cat_tree, "window": window, "bookshelf": bookshelf, "rug": rug, "crown": crown,
          "top_hat": top_hat, "party_hat": party_hat, "beanie": beanie, "bow_tie": bow_tie,
          "box_empty": lambda: box(False), "box_full": lambda: box(True)}

# one-color UI icons (drawn by the mod with svg(), tinted to the text color)
ICONS = {
    "icon_archive": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M2 3h12v3H2zM3 7h10v6H3zM6 9h4v1.4H6z" fill="#000" fill-rule="evenodd"/></svg>\n',
    "icon_menu": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M2 3.5h12v1.8H2zM2 7.1h12v1.8H2zM2 10.7h12v1.8H2z" fill="#000"/></svg>\n',
    "icon_check": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M2.5 8.5l1.3-1.3 2.7 2.7 5.7-5.7 1.3 1.3-7 7z" fill="#000"/></svg>\n',
    "icon_close": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M4 3l4 4 4-4 1 1-4 4 4 4-1 1-4-4-4 4-1-1 4-4-4-4z" fill="#000"/></svg>\n',
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    built = {}
    for name, fn in PIECES.items():
        built[name] = fn()
        with open(os.path.join(OUT, f"{name}.svg"), "w") as fh: fh.write(built[name].svg())
    for name, text in ICONS.items():
        with open(os.path.join(OUT, f"{name}.svg"), "w") as fh: fh.write(text)
    print("wrote", ", ".join([*PIECES, *ICONS]), "to", OUT)
    if len(sys.argv) > 2:  # quick look: box (empty, full) and crown, scaled up
        import struct, zlib
        sheet = [(built["box_empty"], 0), (built["box_full"], 32), (built["crown"], 64)]
        sw, sh, k = 74, 20, 10
        grid = [[(254, 225, 232)] * sw for _ in range(sh)]
        for cv, ox in sheet:
            for y in range(cv.h):
                for x in range(cv.w):
                    col = cv.g[y][x]
                    if col: h = PAL.get(col, col); grid[y][ox + x] = tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
        raw = b"".join(b"\x00" + b"".join(bytes(p) * k for p in row) for row in grid for _ in range(k))
        ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        open(sys.argv[2], "wb").write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", sw*k, sh*k, 8, 2, 0, 0, 0))
                                      + ck(b"IDAT", zlib.compress(raw)) + ck(b"IEND", b""))
