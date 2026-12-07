"""Turn pixel-art PNGs into crisp SVGs like the rest of The Scratch Pad's art.
Usage: python png2svg.py [--delete] drawing.png [more.png ...]
Writes drawing.svg next to each PNG. With --delete, each PNG is removed once its SVG is written.
One art pixel becomes one SVG unit. Draw at the art's real size (the crown is 9 x 6). A PNG
exported scaled up (each pixel a k x k block) is shrunk back to 1x on its own, even if a few
edge pixels are off by one.
Colors a step or two apart (export noise, invisible) are merged into one.
Fully transparent pixels are left out; any other alpha is kept as fill-opacity.
Needs only the Python standard library.
"""
import struct, sys, zlib, os

def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n": sys.exit(f"{path}: not a PNG")
    pos, idat, plte, trns = 8, b"", None, None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8]); body = data[pos + 8:pos + 8 + n]; pos += 12 + n
        if kind == b"IHDR": w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE": plte = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b"tRNS": trns = body
        elif kind == b"IDAT": idat += body
    if interlace: sys.exit(f"{path}: interlaced PNGs aren't supported; save without interlacing")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    if depth == 16: sys.exit(f"{path}: 16-bit PNGs aren't supported; save as 8-bit")
    bpp = max(1, channels * depth // 8)                      # bytes per pixel, for the filters
    stride = (w * channels * depth + 7) // 8
    raw, rows, prev = zlib.decompress(idat), [], bytearray(stride)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], prev[i - bpp] if i >= bpp else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    def samples(line):  # unpack 1/2/4/8-bit samples
        if depth == 8: return list(line)
        per, mask = 8 // depth, (1 << depth) - 1
        return [(byte >> (8 - depth * (k + 1))) & mask for byte in line for k in range(per)]
    scale = 255 // ((1 << depth) - 1)
    out = []
    for line in rows:
        s, px = samples(line), []
        for x in range(w):
            if ctype == 3:
                i = s[x]; r, g, b = plte[i]; al = trns[i] if trns and i < len(trns) else 255
            elif ctype in (0, 4):
                v = s[x * channels] * scale; r = g = b = v
                al = s[x * 2 + 1] if ctype == 4 else 255
            else:
                r, g, b = s[x * channels:x * channels + 3]; al = s[x * 4 + 3] if ctype == 6 else 255
            # apps often keep stray color in fully transparent pixels; drop it so they all match
            px.append((r, g, b, al) if al else (0, 0, 0, 0))
        out.append(px)
    return w, h, out

NOISE = 2   # colors this close on every channel count as the same color

def close(a, b): return all(abs(p - q) <= NOISE for p, q in zip(a, b))

STRAY = 0.01   # share of pixels that may miss their block: an export's edges can be a pixel off

def unscale(w, h, px):
    """Shrink an export where each art pixel is a k x k block back to one pixel per block, taking
    each block's most common color. Tries the biggest k first."""
    from collections import Counter
    for k in range(min(w, h), 1, -1):
        if w % k or h % k: continue
        out, off = [], 0
        for by in range(0, h, k):
            row = []
            for bx in range(0, w, k):
                c, n = Counter(px[by + j][bx + i] for j in range(k) for i in range(k)).most_common(1)[0]
                row.append(c); off += k * k - n
            out.append(row)
            if off > STRAY * w * h: break
        if off <= STRAY * w * h: return w // k, h // k, out, k
    return w, h, px, 1

def denoise(px):
    """Snap each color to the most used color within NOISE of it, so one shade stays one shade."""
    from collections import Counter
    seen, snap = Counter(c for row in px for c in row), {}
    reps = []
    for c, _ in seen.most_common():
        snap[c] = next((r for r in reps if close(r, c)), None) or (reps.append(c) or c)
    return [[snap[c] for c in row] for row in px]

def to_svg(w, h, px):
    rects = []
    for y, row in enumerate(px):
        x = 0
        while x < w:
            c = row[x]
            if c[3] == 0: x += 1; continue
            x1 = x
            while x1 < w and row[x1] == c: x1 += 1
            op = "" if c[3] == 255 else f' fill-opacity="{c[3] / 255:.3f}"'
            rects.append(f'<rect x="{x}" y="{y}" width="{x1 - x}" height="1" fill="#{c[0]:02X}{c[1]:02X}{c[2]:02X}"{op}/>')
            x = x1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 4}" height="{h * 4}" '
            'shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")

if __name__ == "__main__":
    args = sys.argv[1:]
    delete = "--delete" in args
    paths = [a for a in args if a != "--delete"]
    if not paths: sys.exit(__doc__)
    for path in paths:
        w, h, px = read_png(path)   # exits on a bad PNG, before anything is deleted
        w, h, px, k = unscale(w, h, denoise(px))
        dest = os.path.splitext(path)[0] + ".svg"
        with open(dest, "w") as fh: fh.write(to_svg(w, h, px))
        note = f", shrunk from {k}x" if k > 1 else ""
        if delete:
            os.remove(path); note += f", deleted {os.path.basename(path)}"
        print(f"wrote {dest} ({w} x {h}{note})")
