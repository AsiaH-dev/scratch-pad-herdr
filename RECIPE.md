# The Scratch Pad

A cozy pastel cat room across the top of the window where every agent is a chubby pixel-art cat
with its own random fur (orange, tabby, grey, white with black spots, black, tuxedo, tortie,
calico, or a long-haired fluffy orange) and name. Cats play,
panic, nap or preen to show what their agent is doing; below them, a lavender rail and the shown
tab's terminals, dark with pastel text, in soft pastel frames.

![The Scratch Pad](preview.png)

## What you see

Top to bottom, filling the window (system title bar kept):

1. **The cat room** (`weight 0.43` ≈ 30% of the height, min 150px). Laid out on a grid of "art
   pixels" 100 tall, everything scaled by `s = room height / 100`.
   - Wall `#FEE1E8` with 7-px stripes `#FFE9EE` every 22; floor from y=60 `#FFDBBE` with plank
     lines `#F6CBA6` every 8; a white skirting board `#FFFDF8` outlined `#7A6577`.
   - Pixel-art furniture (all SVG, outline `#7A6577`): a lavender-carpeted cat tree at x=4
     (40×78, three perches) on the left; a sign "The Scratch Pad" with counts
     ("2 playing · 1 needs you · 1 proud · 3 napping", colored dots) next to it; a cardboard box
     against the wall left of the window; a sky-blue window with straight pink curtains (60×39)
     at 46% across; a turquoise oval rug (96×14) centered; a bookshelf with pastel books and a
     plant (40×62) on the right wall.
   - Cats are 36×26 art pixels. Floor cats stand with their feet at y=82 and a name + tab label
     underneath.
2. **The rail** (30px, `#CBAACB`, text `#3E3448`): the space name (click: space switcher), one
   pill per unsettled tab of the shown space (`#ECD5E3`, shown tab `#FFFDF8`, status dot), a **+**
   pill, the hint "click a cat to visit its session", and a **Menu** pill on the right.
3. **Terminals** (rest): the shown tab, background `#ECD5E3`, 10px padding and gap. Panes have a
   3px border `#CBAACB` (`#F3B0C3` when focused), radius 8, and a 28px header: the cat's face,
   its name, the program name, and its mood word on the right. Header `#ECD5E3`, focused `#F3B0C3`.

Theme `scratchpad`: background `#2A2533`, text `#ECEAE4`, cursor `#F3B0C3`, ANSI colors from the
pastel palette (every text color ≥ 5:1 on the background). Pastel palette: `#ABDEE6 #CBAACB
#FFFFB5 #FFCCB6 #F3B0C3 #C6DBDA #FEE1E8 #FED7C3 #F6EAC2 #ECD5E3 #FFC5BF #FF968A #FFAEA5 #FFDBBE
#FFC8A2 #8FCACA #CCE2CB #B6CFB6 #97C1A9 #FCB9AA #FFDBCC #ECEAE4 #A2E1DB #55CBCD`.

## How it behaves

| Status | Cat | Where | Motion |
|---|---|---|---|
| working | standing, batting a lavender yarn ball | wanders the middle of the floor | 2 frames every 760ms; walks 15–65 art px every 3.4s, facing its direction (mirrored sprites) |
| blocked | arched, bristling fur, fluffy tail, ears flat | front and center on the rug; playing cats keep out of that band | 2 frames every 260ms, trembles ±0.6 px; red "! needs you" bubble bobbing above |
| done | sitting upright, happy closed eyes, blush | grouped at the right, 28 art px apart | tail flick every 2.2s; a pink heart bobs above |
| idle | curled loaf, eyes closed | the three cat-tree perches, then the floor beside the tree | breathing every 3.2s; "z z Z" |

- Each agent's fur and name are picked at random the first time it appears and stored in shared
  state (`scratchpad.cats`, keyed by terminal address), so they never change for that agent.
  Entries for agents gone more than a day are forgotten. Names are unique while unused ones remain.
- **The shown tab's cat** (agent's tab = active tab of the active space) holds still on frame A,
  stops wandering, wears the wardrobe pick and a pink (`#F3B0C3`) name tag, always visible.
- **Wardrobe:** the cat right-click popup opens with a row of tiles: crown (the default), top hat,
  party hat, beanie, bow tie, or none. The pick is one setting for whichever cat is shown, kept in
  `shared("scratchpad.wear")`. Hats sit on the head (`HEAD` holds each pose's head position);
  the bow tie goes under the chin, or on the ear of a sleeping cat, whose chin is on the ground.
- **Click a cat:** `agent.focus`. **Right-click:** a popup with Visit session, Rename tab…
  (`tab.rename`, Herdr asks for the name), Archive (put in the box), Close session… (asks
  "Close "tab"? Everything running in it ends." first).
- **Archive = `tab.settle`.** Settled tabs' cats leave the room and the rail; the box shows cats
  peeking out and a pink count badge. Click the box: a list of settled tabs (cat face, tab, cats'
  names, space) with Bring back (`tab.unsettle`) and × (close, with confirm).
- **Rail:** right-clicking a tab pill opens a pastel menu: Rename (`tab.rename`, Herdr asks for
  the name), New tab, Close… (asks "Close "name"? Everything running in it ends." first);
  hovering a tab pill shows archive and × icons (× turns the pill into "Close "name"?
  Yes / No"). **+**: Terminal, every agent from `knownAgents()` (installed first, 1–9 shortcuts;
  up to two not-installed greyed), New space, New/Open worktree. **Space name**: every space with a
  check on the shown one and its tab count, plus New space. **Menu**: Settings, Command palette,
  Shortcuts & help, the layouts (check on the current one, click to switch), What's new, Send
  feedback. Menus show each command's global key binding.
- Labels of cats on the tree show on hover only (always for the shown tab's cat); above the cat,
  or below it if above would leave the room.

## Built from

- **Layout** `layouts/scratchpad.json`: root column, `theme: "scratchpad"`, `ui_font: Geist`,
  `font_size 14`, `terminal_padding [8, 10]`; children: block `scratchpad-room` (mod `scratchpad`,
  no props), block `scratchpad-rail` (30px, props `{role: "rail"}`), block `scratchpad-terminals`
  (`tab: "active"`, pane frame as above, header mod `scratchpad` with `{role: "pane"}`).
  `preview: layouts/scratchpad.svg`.
- **One mod** `mods/scratchpad/main.js` (`mod.json`: `{"place":"none"}`), by `role`: none = room,
  `rail`, `pane`, and popups opened with `openOverlay({kind: "popup", at: "pointer"})`: `menu`
  (cat right-click), `box` (archive list), `new` (+), `spaces`, `app` (Menu), `tab` (tab pill
  right-click).
- **Data:** `agents()`, `spaces()` (active/settled tabs), `panes()`, `knownAgents()`, `keys()`,
  `layouts()`, `shared()/setShared()`, `settings().zoom`.
- **Commands:** `agent.focus`, `tab.select`, `tab.new`, `tab.rename`, `tab.settle`, `tab.unsettle`, `tab.close`
  (`confirmed: true`, after the mod's own confirm), `space.select`, `space.new`, `layout.switch`,
  `app.settings`, `app.palette`, `app.help`, `app.whats_new`, `app.feedback`; `setAgentOrder`
  (blocked, working, done, idle, archived).
- **Art** (`mods/scratchpad/art/`, all generated): `cats.py` writes `<fur>_<pose>_<0|1>.svg` for
  furs orange/tabby/grey/spotted/void/tuxedo/tortie/calico and poses play/scared/sleep/sit,
  mirrored `_l` play frames, and `<fur>_face.svg`. A fur is a palette; one with a face pattern the
  palette can't express (the tuxedo's blaze, the calico's two-colored ears) also gets a `MARKINGS`
  overlay laid on every pose's head, and a patched coat (tortie, calico) gets `PATCHES`: blobs from
  smooth noise fixed per body part, so they sit still from frame to frame. The all-black furs
  (void, tuxedo) take an outline lighter than the fur; the rest a darker one. A fur whose closed
  eyes would vanish against it sets `C`, the closed-eye color (the tortie does).
  `fluffy.py` writes the fluffy cat the same way, from whole hand-drawn frames instead of parts
  (only in orange). Its head is 12 wide at the ears like the others, with a column of cheek fluff
  each side; its face is padded to the other faces' 12:10 shape so headers don't squash it.
  `furniture.py` writes `furniture.py` writes cat_tree, window, bookshelf, rug, crown, top_hat,
  party_hat, beanie, bow_tie, box_empty,
  box_full and one-color icons (icon_archive, icon_close, icon_menu, icon_check); `preview.py`
  writes the layout preview. Sprites are SVG rects with `shape-rendering="crispEdges"`.
  `png2svg.py` turns hand-drawn pixel-art PNGs (drawn at 1x) into the same kind of SVG, using only
  the standard library.

## Watch out

- **Frame animation:** Herdr has no image-frame flipping. Each pose stacks frame A and B with
  linear `.loop("opacity", …)`: A (underneath) from 1000 to -999, B (on top) from -997 to 1002.
  Opacity clamps, so each frame is fully on or off apart from a brief fade. The fades are
  staggered so one frame is always fully drawn: B fades in before A fades out, and A returns
  before B fades out. Fading both at once leaves them half transparent together, and a redraw
  landing then shows the room through the cat. Keep the range wide so the fades stay short.
  Don't animate with timers.
- Wandering is the only timer (3.4s, skipped while the window is hidden and when nobody works).
- Popups get the theme's dark frame; each popup paints its own pastel background with `size_full()`.
- A layout's `herdr-app check` renders only the no-props role; check the popups live.
- Keep identity assignment in the room copy only (pane headers only read), or copies race.
- Never prune identities on an empty `agents()` list: that's startup.
- Room fits about 12 cats comfortably; playing cats get pushed apart (34 art px) and around the
  scared cats' band, and can crowd past that.
- Agents report status with OSC 7501 (`ESC ]7501;state=working:app=x ESC \`); a script that
  prints that is the easiest way to see every pose.

## Done when

- Every agent not in a settled tab is a cat in the pose for its status, with its name and tab.
- A cat keeps its fur and name across status changes and restarts.
- Blocked cats stand center with a bubble; done cats sit right with hearts; idle cats fill the tree
  then the floor; working cats wander without overlapping blocked cats.
- The shown tab's cat wears the wardrobe pick and the pink tag, and stays still.
- Archiving a tab (rail or right-click) moves its cat into the box; the box lists it and brings it back.
- Closing from the rail, the menu or the box asks first and then closes the tab.
- +, the space name and Menu open their popups and each item runs its command.
- `herdr-app check mods/scratchpad` passes; switching layouts away and back works.
