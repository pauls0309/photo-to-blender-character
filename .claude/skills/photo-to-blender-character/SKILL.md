---
name: photo-to-blender-character
description: Build a rigged, textured Blender character from reference pictures with this repo's scripts (GNM head fit, MPFB body, coded outfit, strand hair). Use when asked to turn pictures of a character into a 3D model, or to fit, fix or tune its face, body, clothes or hair.
---

# Pictures to a Blender character

Work in the `photo-to-blender-character` repo. `PLAYBOOK.md` has the process, the list of numbers to change per character and the known faults; `SETUP.md` has the install. Run the scripts in Git Bash from the repo root.

## Order

1. **Look at every picture first.** Say what is hidden or contradictory. Record each sheet's scale (metres per pixel), middle line, floor and eye row; every later script uses them.
2. `bash all.sh clothes` proves the install. If it fails, read `work/log_<step>.txt`.
3. Set `crops.py`, then `bash all.sh fit`. View `work/over_head.png`. Go on when the outline follows the jaw and the lids and lips do not double. Identity rms over about 1.6 means the face is outside what GNM knows: expect to lean on `warp.py`.
4. Body, then clothes, checked in front, side and back against the turnaround.
5. Face (below), then hair, then headwear, then `bash final.sh`.

Work on one stage at a time, and view the picture after every build. Each stage reads the `.blend` of the one before, so rerun everything after the stage you changed.

## Face

Never tune a face by eye from a beauty render.

1. `bash cmp.sh work/head.blend <tag>` renders it bare, through the reference's camera, in flat light. View `work/<tag>_big.png`.
2. Write down the differences, largest first: outline, eye shape and position, mouth height and opening, nose, then colour.
3. Measure the reference with `src/zoom.py <out> x0 y0 x1 y1 <picture>` (a grid in the 900 px window) and put the points in `warp.py`. Both sides share one half, given as pixels from the middle line.
4. `bash shape.sh` checks shape in seconds. Repeat until the overlay shows no doubled lids, lips or jaw.
5. Only then `bash all.sh head`: skin projection, makeup, lashes, brows.
6. Check three-quarter and side views as well; the pull works in the front view and can leave depth wrong.

The crop of the reference in `head.py`, `facecmp_sheet.py` and `shape.sh` must be the same box, and `facecmp.py` must use the same scale, or the comparison lies.

## Rules

- Metres, z up, she faces -y, +x is her left.
- The fit needs about 9 GB of memory. Run one heavy job at a time, and ask before filling someone's machine.
- MPFB is driven from `body.py`, without MCP. If the `mpfb` MCP tools are connected, use them to explore body shapes, then write the numbers into `body.py`, so the build stays repeatable. "Cannot connect to the MPFB Bridge" means its server is not started in Blender's add-on preferences.
- Keep reference pictures out of git unless the owner says they may be published. `fit3.npz` and the packed `.blend` contain parts of them.
- Report what still differs from the reference, and which views and poses were not checked.
