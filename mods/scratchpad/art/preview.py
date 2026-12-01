"""Draws layouts/scratchpad.svg, the picture herdr's settings show for this layout.
Usage: python preview.py <herdr-app home>"""
import os, re, sys

HOME = sys.argv[1]
ART = os.path.join(HOME, "mods", "scratchpad", "art")
W, H = 320, 200
s = 0.6  # room art pixels -> preview px (room band is 60px tall = 100 art px)

def inner(name):
    t = open(os.path.join(ART, name + ".svg")).read()
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', t)
    body = t[t.index(">") + 1: t.rindex("</svg>")]
    return int(vb.group(1)), int(vb.group(2)), body

def place(name, x, y):
    w, h, body = inner(name)
    return f'<g transform="translate({x*s:.2f},{y*s:.2f}) scale({s})">{body}</g>'

parts = [
    f'<rect width="{W}" height="{H}" fill="#ECD5E3"/>',
    f'<rect width="{W}" height="{36}" fill="#FEE1E8"/>',          # wall (FLOOR_Y = 60 art px)
    f'<rect y="36" width="{W}" height="24" fill="#FFDBBE"/>',      # floor
    f'<rect y="35" width="{W}" height="1.2" fill="#FFFDF8"/>',
    place("window", 230, 6), place("bookshelf", 480, 6), place("rug", 250, 69),
    place("cat_tree", 4, 5),
    place("orange_sleep_0", 4, -9), place("grey_sleep_0", 14, 15),
    place("tabby_play_0", 120, 57), place("orange_scared_0", 250, 57),
    place("grey_play_0_l", 360, 57), place("spotted_sit_0", 430, 57),
    f'<rect y="60" width="{W}" height="18" fill="#CBAACB"/>',      # rail
    f'<rect x="8" y="65" width="34" height="8" rx="4" fill="#FFFDF8"/>',
    f'<rect x="46" y="65" width="26" height="8" rx="4" fill="#ECD5E3"/>',
    # two terminal panes: pastel frame, header, dark body with pastel text lines
]
for i, x in enumerate((8, 166)):
    parts += [
        f'<rect x="{x}" y="84" width="146" height="108" rx="5" fill="{"#F3B0C3" if i == 0 else "#CBAACB"}"/>',
        f'<rect x="{x+2}" y="86" width="142" height="12" rx="3" fill="{"#F3B0C3" if i == 0 else "#ECD5E3"}"/>',
        f'<rect x="{x+2}" y="98" width="142" height="92" fill="#2A2533"/>',
    ]
    for j, (col, ln) in enumerate((("#ABDEE6", 70), ("#ECEAE4", 110), ("#97C1A9", 54), ("#ECEAE4", 92), ("#F3B0C3", 40), ("#ECEAE4", 100))):
        parts.append(f'<rect x="{x+8}" y="{104 + j*12}" width="{ln}" height="4" rx="2" fill="{col}"/>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'shape-rendering="crispEdges">' + "".join(parts) + "</svg>\n")
open(os.path.join(HOME, "layouts", "scratchpad.svg"), "w").write(svg)
print("wrote layouts/scratchpad.svg")
