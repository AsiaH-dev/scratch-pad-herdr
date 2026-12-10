# The Scratch Pad

A cozy pastel cat room for [Herdr](https://herdr.dev): every coding agent is a chubby pixel-art cat.
Cats play with yarn while their agent works, puff up and tremble when it needs you, nap on the
cat tree when idle and sit proudly when they've finished.

![The Scratch Pad](preview.png)

## Install

Copy the three folders into Herdr's config folder (`~/.config/herdr-app`, on Windows
`C:\Users\<you>\.config\herdr-app`), keeping their paths:

```
layouts/scratchpad.json   layouts/scratchpad.svg
themes/scratchpad.json
mods/scratchpad/          (main.js, mod.json, art/)
```

Then pick **The Scratch Pad** in Settings → Look, or run:

```sh
herdr-app check ~/.config/herdr-app/mods/scratchpad
herdr-app do layout.switch --name scratchpad
```

`ctrl-shift-l` switches back to your other layouts. Deleting the files removes it.

## Using it

- **Click a cat** to visit its session. **Right-click a cat** to visit, rename its tab, archive or
  close it.
- **Rail** (the strip under the room): click the space name to switch spaces, click a tab pill to
  show it, right-click it to rename it, close it or open a new tab, hover a pill for its archive
  and close buttons, **+** to start a terminal or any installed agent, **Menu** for Settings, the
  command palette, help and the layout switcher.
- **Archive** puts a tab away (Herdr's `tab.settle`): it keeps running, and its cat hides in the
  cardboard box. Click the box to bring tabs back. A tab comes back by itself if its agent needs you.
- The shown tab's cat wears a pink name tag and holds still. It also wears a crown, or whatever
  you pick from the wardrobe at the top of any cat's right-click menu: a top hat, party hat,
  beanie, bow tie or nothing.

## Changing the art

All sprites are generated. Edit and rerun the scripts in `mods/scratchpad/art/`:

```sh
python mods/scratchpad/art/cats.py mods/scratchpad/art            # cats (add a 2nd arg for a preview PNG)
python mods/scratchpad/art/fluffy.py mods/scratchpad/art          # the long-haired fluffy cat
python mods/scratchpad/art/furniture.py mods/scratchpad/art       # room, box, crown, icons
python mods/scratchpad/art/preview.py ~/.config/herdr-app         # layouts/scratchpad.svg
```

### Drawing your own accessory

1. Draw it in any pixel-art app at its real size, one PNG pixel per art pixel, on a transparent
   background. A cat's head is 12 x 10, so a hat about 7 to 12 wide fits. Keep it left-right
   symmetric: the same file is worn by cats facing either way.
2. Turn it into a crisp SVG: `python mods/scratchpad/art/png2svg.py my_hat.png` writes
   `my_hat.svg` next to it. Add `--delete` to remove each PNG once its SVG is written. A PNG
   exported scaled up (say at 4x) is shrunk back to its real size. Put the SVG in
   `mods/scratchpad/art/`, under a name the scripts don't write (rerunning `furniture.py`
   overwrites `crown.svg`, `top_hat.svg` and the others it draws).
3. Add it to `WEAR` in `mods/scratchpad/main.js`: `{ key: "my_hat", label: "My hat", w: 9, h: 6,
   seat: 1 }`. `w` and `h` are the drawing's size. `seat` is how many rows of the head the hat's
   bottom edge sits into: 0 rests on the ear tips, 2 pulls it down over the ears. For something
   worn under the chin, put `chin: true` instead of `seat`.

See [RECIPE.md](RECIPE.md) for how it's built.
