"""The Scratch Pad: chubby pixel cats. Writes SVG frames (for the mod) and a PNG preview sheet.
Usage: python sprites.py <out_dir>
"""
import os, sys, struct, zlib

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
W, H = 36, 26  # every frame shares this canvas; feet on the bottom row

COMMON = {
    "P": "#F3B0C3",  # inner ear / nose (palette pink)
    "B": "#FFAEA5",  # blush (palette)
    "W": "#FFFFFF",
    "Y": "#CBAACB",  # yarn (palette lavender)
    "y": "#A983A9",  # yarn strands
    "k": "#6B4F6B",  # yarn outline
}
FURS = {
    "orange": {"K": "#5A3A22", "O": "#F2A65E", "D": "#D9813F", "L": "#FFF0DC", "E": "#3A2A2A"},
    "tabby":  {"K": "#46382B", "O": "#B89D7C", "D": "#6F5A45", "L": "#F1E6D2", "E": "#3A2F26"},
    "grey":   {"K": "#3B404B", "O": "#AEB4BF", "D": "#8A909C", "L": "#E8EAEE", "E": "#2E3340"},
    "spotted": {"K": "#4A4650", "O": "#F7F4EE", "D": "#F7F4EE", "L": "#FFFFFF", "E": "#3A2A2A", "S": "#3E3B47"},
    # all-black cat with green eyes, from a hand-drawn face. Mostly-black cats take a lighter
    # outline than their fur, like light catching the edge: it keeps closed eyes, chin and paws
    # readable. Stripes, belly and muzzle all match the fur.
    "void":   {"K": "#55534F", "O": "#000101", "D": "#000101", "L": "#000101", "E": "#6FD9A0", "W": "#FEFFFF"},
    # black with a white blaze, muzzle, chest and paws (L), from a hand-drawn face; M is the white
    # marking MARKINGS paints on its head
    "tuxedo": {"K": "#55534F", "O": "#000101", "D": "#000101", "L": "#FFFFFF", "M": "#FFFFFF", "E": "#6FD9A0", "W": "#FFFFFF"},
    # black mottled with ginger (R) and brown (N) all over, green eyes. Enough ginger to hold a dark
    # outline like the other cats; closed eyes (C) get a light gray so they don't vanish on black
    "tortie": {"K": "#2A1A12", "C": "#8E8C88", "O": "#1A1414", "D": "#1A1414", "L": "#1A1414", "S": "#1A1414",
               "R": "#D9813F", "N": "#7A4A2A", "E": "#6FD9A0", "W": "#FFFFFF"},
    # white with black (S) and orange (R) patches on the back, face and tail; white belly and paws;
    # warm brown eyes and a dark warm brown outline
    "calico": {"K": "#3A2A22", "O": "#F7F4EE", "D": "#F7F4EE", "L": "#FFFFFF", "S": "#3E3B47",
               "R": "#F2A65E", "E": "#8A5A2B"},
}

# ---------- parts ----------
HEAD = [
    ".KK......KK.",
    "KSSK....KOOK",
    "KSPSKKKKOPOK",
    "KSSSODDOOOOK",
    "KSSSOOOOOOOK",
    "KOEWOOOOEWOK",
    "KOEEOOOOEEOK",
    "KOLLLPPLLLOK",
    ".KLLLLLLLLK.",
    "..KKKKKKKK..",
]
class Head(list): pass   # a head sprite, so a fur's MARKINGS can find it in a pose

def head(eyes=None, mouth=None, ears=None, cheeks=None):
    h = Head(HEAD)
    if ears: h[0:3] = ears
    if eyes: h[5:7] = eyes
    if cheeks: h[7] = cheeks
    if mouth: h[8] = mouth
    return h

# closed eyes are drawn in C, which is the outline color unless a fur needs them lighter
HEAD_SLEEP = head(eyes=["KOOOOOOOOOOK", "KOCCOOOOCCOK"])
HEAD_HAPPY = head(eyes=["KOOCOOOOCOOK", "KOCOCOOCOCOK"], cheeks="KBLLLPPLLLBK")
HEAD_SCARED = head(
    ears=["............", "KKK......KKK", "KPSKKKKKKOPK"],
    eyes=["KOEWOOOOEWOK", "KOEEOOOOEEOK"],
    mouth=".KLLLKKLLLK.",
)

BODY_SIDE = [  # 18x9 chubby
    "...KKKKKKKKKKKK...",
    ".KKOODSSSDOOOOOKK.",
    "KOOODSSSDOOSSSSOOK",
    "KOOODOSSDOOOSSSOOK",
    "KOOOOOOOOOOOOSSOOK",
    "KOOOOOOOOOOOOOOOOK",
    "KLOOOOOOOOOOOOOOLK",
    ".KLLLLLLLLLLLLLLK.",
    "..KKKKKKKKKKKKKK..",
]
LEG = ["KOK", "KLK", "KKK"]
PAW_REACH = ["..KKK", ".KOLK", "KOKK.", "KOK.."]
TAIL_UP_A = [".KK..", "KSSK.", "KODK.", "KOK..", "KOK..", "KOOK.", ".KOOK", "..KOK"]
TAIL_UP_B = ["..KK.", ".KSSK", ".KDOK", "KOK..", "KOK..", "KOOK.", ".KOOK", "..KOK"]
YARN_A = [".kkkk.", "kYyYYk", "kYYyYk", "kyYYyk", "kYyYYk", ".kkkk."]
YARN_B = [".kkkk.", "kyYYyk", "kYyYYk", "kYYyYk", "kyYYyk", ".kkkk."]
STRAND = ["yy....", "..yyy."]

BODY_SIT = [  # 14x9 front-facing, round
    "..KKKKKKKKKK..",
    ".KSSSOOOOOOOK.",
    "KSSSLLLLLLOOOK",
    "KDSLLLLLLLLODK",
    "KOOLLLLLLLLOOK",
    "KDOLLLLLLLLODK",
    "KOOOLLLLLLOOOK",
    "KOOKLLKKLLKOOK",
    ".KKKKKKKKKKKK.",
]
TAIL_SIT_A = ["....KK", "...KSK", "...KDK", "KKKKOK", "OODOK.", "KKKK.."]
TAIL_SIT_B = [".KK...", "KSSK..", "KDK...", "KOKKKK", "OODOK.", "KKKK.."]

BODY_LOAF = [  # 18x9 round loaf
    "....KKKKKKKKKK....",
    "..KKOSSDOOODSSKK..",
    ".KOSSDOOODOSSSOOK.",
    "KOOODOOODOOSSSOOOK",
    "KOOOOOOOOOOOOOOOOK",
    "KOOOOOOOOOOOOOOOOK",
    "KOOOOOOOOOOOOOOOOK",
    "KLLLLLLLLLLLLLLLLK",
    ".KKKKKKKKKKKKKKKK.",
]
BODY_LOAF_BREATH = BODY_LOAF[:4] + [BODY_LOAF[4]] + BODY_LOAF[4:]  # one row taller
TAIL_WRAP = [
    ".KK.............",
    "KSSK............",
    "KODKKKKKKKKKKKK.",
    ".KOODODODODODOOK",
    "..KKKKKKKKKKKKK.",
]
ARM_SWIPE = ["KKKKKKKKK.", "KOOOOOLLLK", "KKKKKKKKK."]

# ---------- procedural fluff for the scared pose ----------
TAIL_MASK = [
    "..#..",
    ".###.",
    "#####",
    "#####",
    "#####",
    "#####",
    "#####",
    "#####",
    "#####",
    ".###.",
    ".###.",
    "..#..",
    "..#..",
    "..#..",
]
ARCH_MASK = [
    "......########......",
    "....############....",
    "..################..",
    ".##################.",
    "####################",
    "####################",
    "####################",
    "####################",
    ".##################.",
    "..###..........###..",
    "..###..........###..",
    "..###..........###..",
    "..###..........###..",
    "..###..........###..",
]

def fluffy(mask, phase, tuft_rows, color, length=1, period=2):
    """Turn a '#' mask into a sprite with a bristling outline: every `period`-th
    edge pixel grows a tuft `length` pixels long, pointing away from the body."""
    m = length + 1
    h, w = len(mask) + 2 * m, len(mask[0]) + 2 * m
    fill = {(x + m, y + m) for y, r in enumerate(mask) for x, c in enumerate(r) if c == "#"}
    DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
    def edge(s):
        out = set()
        for (x, y) in s:
            for dx, dy in DIRS:
                p = (x + dx, y + dy)
                if p not in s and 0 <= p[0] < w and 0 <= p[1] < h: out.add(p)
        return out
    body = set(fill)
    for (x, y) in edge(fill):
        if (y - m) not in tuft_rows or (x + y + phase) % period: continue
        for dx, dy in DIRS:  # grow outward, away from the neighbouring fill pixel
            if (x - dx, y - dy) in fill:
                for k in range(length):
                    p = (x + dx * k, y + dy * k)
                    if 0 <= p[0] < w and 0 <= p[1] < h: body.add(p)
                break
    g = [["."] * w for _ in range(h)]
    for (x, y) in body: g[y][x] = color(x - m, y - m, len(mask))
    for (x, y) in edge(body): g[y][x] = "K"
    return ["".join(r) for r in g]

def tail_color(x, y, n):
    if y <= 2: return "S"                          # dark tail tip (spotted cat)
    return "D" if y % 3 == 1 and 0 < x < 4 else "O"

def arch_color(x, y, n):
    if y >= 13: return "L"                      # paws
    if y >= 7 and 3 <= x <= 16: return "L"       # belly
    if (4 <= x <= 7 and 1 <= y <= 3) or (11 <= x <= 14 and 3 <= y <= 5): return "S"  # patches
    if y <= 4 and x % 4 == 1: return "D"         # back stripes
    return "O"

SCARED_TAIL = [fluffy(TAIL_MASK, p, range(-3, 12), tail_color, length=1, period=2) for p in (0, 1)]
SCARED_BODY = [fluffy(ARCH_MASK, p, range(-1, 9), arch_color) for p in (0, 1)]

BODY_ARCH = [  # 20x11, arched, bristling
    ".....KKKKKKKKK......",
    "....KOOODOOODOK.....",
    "...KOOODOOODOOOK....",
    "..KOOODOOODOOOOOK...",
    ".KOOOODOOODOOOOOOK..",
    "KOOOOOOOOOOOOOOOOOK.",
    "KOOOOOOOOOOOOOOOOOK.",
    "KOOLLLLLLLLLLLLLOOK.",
    ".KOOK.........KOOK..",
    "..KOK.........KOK...",
    "..KOK.........KOK...",
]
SPIKES_A = ["....K.K.K.K.K.K.....", "...K.............K..", "..K...............K."]
SPIKES_B = [".....K.K.K.K.K.K....", "..K...............K.", ".K.................K"]
LEG_TALL = ["KOK", "KOK", "KOK", "KOK", "KLK", "KKK"]
TAIL_FLUFF_A = [
    "K.K.K.K.K",
    ".KOKOKOK.",
    "KOOOOOOOK",
    ".KOODOOK.",
    "KOOOOOOOK",
    ".KODOOOK.",
    "KOOOOOOOK",
    ".KOOODOK.",
    "KOOOOOOOK",
    ".KOOOOOK.",
    "..KOOOK..",
    "...KOK...",
]
TAIL_FLUFF_B = [
    ".K.K.K.K.",
    "KOKOKOKOK",
    ".KOOOOOK.",
    "KOOODOOOK",
    ".KOOOOOK.",
    "KOODOOOOK",
    ".KOOOOOK.",
    "KOOOODOOK",
    ".KOOOOOK.",
    "KOOOOOOOK",
    "..KOOOK..",
    "...KOK...",
]

# ---------- poses: list of (sprite, x, y), drawn in order ----------
def play(f):
    tail = TAIL_UP_A if f == 0 else TAIL_UP_B
    L = [(BODY_SIDE, 2, 15), (tail, 0, 8), (LEG, 5, 23), (LEG, 9, 23), (LEG, 13, 23)]
    if f == 0:   # paw down, yarn just ahead
        L += [(LEG, 16, 23), (head(), 17, 8), (YARN_A, 29, 20)]
    else:        # swipe: front paw shoots out under the chin, yarn rolls away
        L += [(head(), 17, 9), (ARM_SWIPE, 19, 19), (YARN_B, 30, 19)]
    return L

def scared(f):
    return [
        (SCARED_TAIL[f], 2, 1), (SCARED_BODY[f], 7, H - 19),
        (HEAD_SCARED, 24, 10 if f == 0 else 9),
    ]

def sleep(f):
    body = BODY_LOAF if f == 0 else BODY_LOAF_BREATH
    return [(body, 5, H - len(body)), (HEAD_SLEEP, 20, 16), (TAIL_WRAP, 2, 21)]

def sit(f):
    tail = TAIL_SIT_A if f == 0 else TAIL_SIT_B
    return [(tail, 22, 18 if f == 0 else 17), (BODY_SIT, 11, 17), (HEAD_HAPPY, 12, 8)]

POSES = {"play": play, "scared": scared, "sleep": sleep, "sit": sit}

def compose(layers):
    g = [["."] * W for _ in range(H)]
    for spr, x0, y0 in layers:
        for dy, row in enumerate(spr):
            for dx, ch in enumerate(row):
                if ch != "." and 0 <= y0 + dy < H and 0 <= x0 + dx < W:
                    g[y0 + dy][x0 + dx] = ch
    return g

def colors(fur):
    c = dict(COMMON); c.update(FURS[fur])
    c.setdefault("S", c["O"])  # patches only show on the spotted cat
    c.setdefault("C", c["K"])  # closed eyes match the outline unless a fur sets them
    return c

def to_svg(g, pal):
    w, h = len(g[0]), len(g)
    rects = []
    for y, row in enumerate(g):
        x = 0
        while x < w:
            ch = row[x]
            if ch == ".": x += 1; continue
            x1 = x
            while x1 < w and row[x1] == ch: x1 += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{x1-x}" height="1" fill="{pal[ch]}"/>')
            x = x1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*4}" height="{h*4}" '
            f'shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")

def hexrgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)

def write_png(path, grid, pal, scale, bg):
    raw = bytearray()
    for row in grid:
        line = bytearray()
        for ch in row:
            line += bytes(hexrgb(pal[ch]) if ch in pal else bg) * scale
        for _ in range(scale): raw += b"\x00" + line
    hh, ww = len(grid), len(grid[0])
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", ww*scale, hh*scale, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))

os.makedirs(OUT, exist_ok=True)
frames = {}
# Per-fur head markings, laid over every pose's head. A letter paints fur (O, D, L, S) that color
# from the fur's palette ("M" for the tuxedo's white); "O" turns muzzle or stripes (L, D, S) back
# into plain fur. Eyes, nose, cheeks, mouth and outline are never touched.
MARKINGS = {
    "tuxedo": [   # a blaze from the forehead to a small white muzzle
        "............",
        "............",
        "............",
        ".....MM.....",
        ".....MM.....",
        ".....MM.....",
        ".....MM.....",
        "..OOM..MOO..",
        "..OOMMMMOO..",
        "............",
    ],
    "tortie": [   # ginger over the right eye and ear, brown flecks on the left
        "............",
        "..N......RR.",
        "...N....R.R.",
        ".......RRRR.",
        "..N.....RRR.",
        "..........R.",
        "....N.....R.",
        "..R.....RR..",
        "...RR.......",
        "............",
    ],
    "calico": [   # black left ear and eye (the S patch), orange right ear, white blaze and muzzle
        "............",
        "........RR..",
        "........R.R.",
        ".......RRRR.",
        "........RRR.",
        ".S........R.",
        ".S........R.",
        "............",
        "............",
        "............",
    ],
}

# Per-fur body patches: (letters they may repaint, [(patch letter, blob size, how much)]). Blobs come
# from smooth noise fixed per body part, so a patch sits in the same place in both frames.
PATCHES = {
    "tortie": ("ODLS", [("R", 3, 0.36), ("N", 2, 0.30)]),   # small, mottled
    "calico": ("ODS", [("S", 5, 0.34), ("R", 5, 0.42)]),    # big patches; belly and paws stay white
}

def _hash(*v):
    h = 2166136261
    for c in repr(v): h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF

def _noise(seed, x, y, size):
    """Smooth value noise in [0, 1): random values on a grid `size` pixels apart, blended between."""
    gx, gy = x / size, y / size
    x0, y0 = int(gx // 1), int(gy // 1)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    v = lambda i, j: _hash(seed, x0 + i, y0 + j)
    top = v(0, 0) * (1 - fx) + v(1, 0) * fx
    bot = v(0, 1) * (1 - fx) + v(1, 1) * fx
    return top * (1 - fy) + bot * fy

def _part(spr):
    """A stable name for a body part, shared by its two frames, so both get the same patches."""
    for name, val in globals().items():
        if val is spr: return name.removesuffix("_A").removesuffix("_B").removesuffix("_BREATH")
        if name in ("SCARED_TAIL", "SCARED_BODY") and any(spr is f for f in val): return name
    return "part"

def marked(layers, fur):
    mask, patches = MARKINGS.get(fur), PATCHES.get(fur)
    if not mask and not patches: return layers
    def paint_head(h):
        out = []
        for r, row in enumerate(h):
            cells = list(row)
            for c, want in enumerate(mask[r]):
                if want == "O":
                    if cells[c] in "DLS": cells[c] = "O"
                elif want != "." and cells[c] in "ODLS": cells[c] = want
            out.append("".join(cells))
        return out
    def paint_body(spr):
        allowed, blobs = patches
        part = _part(spr)
        out = []
        for y, row in enumerate(spr):
            cells = list(row)
            for x, ch in enumerate(cells):
                if ch not in allowed: continue
                for letter, size, amount in blobs:
                    if _noise((fur, part, letter), x, y, size) < amount: cells[x] = letter; break
            out.append("".join(cells))
        return out
    res = []
    for spr, x, y in layers:
        if isinstance(spr, Head): spr = paint_head(spr) if mask else spr
        elif patches: spr = paint_body(spr)
        res.append((spr, x, y))
    return res

for fur in FURS:
    for pose, fn in POSES.items():
        for f in (0, 1):
            g = compose(marked(fn(f), fur))
            frames[(fur, pose, f)] = g
            with open(os.path.join(OUT, f"{fur}_{pose}_{f}.svg"), "w") as fh:
                fh.write(to_svg(g, colors(fur)))
            if pose == "play":  # mirrored, for cats chasing the yarn leftwards
                with open(os.path.join(OUT, f"{fur}_{pose}_{f}_l.svg"), "w") as fh:
                    fh.write(to_svg([row[::-1] for row in g], colors(fur)))
    # face for pane headers
    with open(os.path.join(OUT, f"{fur}_face.svg"), "w") as fh:
        fh.write(to_svg([list(r) for r in marked([(head(), 0, 0)], fur)[0][0]], colors(fur)))

if len(sys.argv) < 3:
    print("wrote", len(frames), "frames to", OUT); sys.exit(0)

# preview sheet: rows = furs, cols = pose frames; pastel wall background
pad = 2
cols = [(p, f) for p in POSES for f in (0, 1)]
SW, SH = len(cols) * (W + pad) + pad, len(FURS) * (H + pad) + pad
bg = hexrgb("#FEE1E8")
sheet_pal = {}
sheet = [["."] * SW for _ in range(SH)]
codes = iter("ABCDEFGHIJMNQRSTUVXZabcdefghijlmnopqrstuvwxz0123456789")
code_of = {}
for r, fur in enumerate(FURS):
    pal = colors(fur)
    for c, (pose, f) in enumerate(cols):
        g = frames[(fur, pose, f)]
        for y in range(H):
            for x in range(W):
                ch = g[y][x]
                if ch == ".": continue
                col = pal[ch]
                if col not in code_of:
                    code_of[col] = next(codes); sheet_pal[code_of[col]] = col
                sheet[pad + r*(H+pad) + y][pad + c*(W+pad) + x] = code_of[col]
sheet_name = sys.argv[2] if len(sys.argv) > 2 else "preview_sheet.png"
write_png(os.path.join(OUT, sheet_name), sheet, sheet_pal, 6, bg)
print("wrote", len(frames), "frames to", OUT)
