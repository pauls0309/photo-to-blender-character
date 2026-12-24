# Playbook: how this was made, and how to make yours

Written for someone with Claude Code who hasn't seen this project before. Set up your computer with [SETUP.md](SETUP.md) first.

## The short version

A head model that already knows human faces is fitted to the pictures. That gets close, but not to a stylised face. So the face is then **measured on the picture and pulled onto it point by point**. A free body is posed to match, the clothes and hair are built by code from measurements, and every round is checked by rendering through the same camera as the reference.

The whole thing is scripts. Nobody modelled by hand in Blender, which is why it can be rebuilt, and why Claude can change it.

## What was used, and what wasn't

### Skills

A skill is a text file that tells Claude how to do a job. Three were loaded, all private notes from a separate game project. None is needed: what mattered was moved into this repo.

| Skill loaded | What came from it |
|---|---|
| Player head from photos | The most useful one. It gave `fit.py`, `over.py`, `rast.py`, the long camera lens for the fit, and the rule to judge a face only through the reference's own camera |
| Player hair | The idea of growing hair as separate strands. The hair code here is new |
| Player body | Read, not used. That body tool has licence limits, so a free MakeHuman body took its place |

This repo has **its own skill**, [photo-to-blender-character](.claude/skills/photo-to-blender-character/SKILL.md), with the lessons from the whole job. That is the one to use.

### MCP servers

An MCP server gives Claude extra tools, here for controlling a program.

| Server | What happened |
|---|---|
| **mpfb** (MakeHuman characters in Blender) | The only one tried for this. Its Blender side was not answering, so every call failed. `src/body.py` calls MPFB from a script instead, and that made the finished character |

So **no MCP server is needed to rebuild this**. The setup script still installs `mpfb`, because it's handy for trying body shapes by chat ("make her taller, narrower shoulders") before you write the numbers into `body.py`. Skip it with `-SkipMcp`.

### Programs

| Program | Its job here |
|---|---|
| Claude Code (Claude Opus 5.6) | wrote the scripts, measured the pictures, looked at renders, fixed what was off |
| Google GNM | first 3D head, from three pictures |
| Blender 5.0 with MPFB 2 | body, rig, clothes, hair, renders |
| Python (NumPy, SciPy, OpenCV, Numba, Pillow) | face shaping, skin, lace and cloth textures |

## The process, step by step

| # | Step | Script | Check before going on |
|---|---|---|---|
| 1 | Cut front, side and three-quarter heads out of the pictures | `crops.py` | the heads fill the crops |
| 2 | Fit the GNM head to them | `fit.py` | open `work/over_head.png`: the outline follows the jaw, eyes and lips don't double |
| 3 | Measure the outlines of body and hair | `measure.py` | numbers match what you see |
| 4 | Make the body and pose it like the reference | `body.py` | same height, shoulders and stance |
| 5 | Draw lace, knit, leather and cloth textures | `textures.py` | look at `tex/` |
| 6 | Build the clothes, 184 pieces, from picture measurements | `outfit.py` | front, side and back against the reference |
| 7 | Pull the face onto the reference, paint the skin | `warp.py`, `head.py` | `bash shape.sh`, then `bash cmp.sh` |
| 8 | Add eyes, teeth, lashes, brows; join the neck | `head_build.py` | `bash cmp.sh work/head.blend a1` |
| 9 | Grow the hair: 877 locks, about 78,000 strands | `hair.py` | `bash heads.sh` |
| 10 | Add the headdress and bows | `headwear.py` | `bash heads.sh` |
| 11 | Final pictures, packed file, rig test | `final.sh` | nothing tears when she moves |

## The turning point: the face

The first face looked like a doll. The eyes were enlarged by a guess and the makeup was painted by eye. More tuning by eye didn't help. What fixed it:

1. **Same camera.** Render the model at exactly the position and size of the reference picture, in flat light, without hair. Put the two side by side.
2. **Measure.** Put a grid over the picture (`zoom.py`) and read off points in pixels: 14 along the upper eyelid, 12 along the lower, four lip lines, the jaw, a few on the nose. They are at the top of `warp.py`.
3. **Pull.** `warp.py` finds the same points on the 3D head and moves them onto the measured ones. Everything between follows smoothly.
4. **Then colour.** With the shape matching, each spot on the skin lands on the right spot in the picture, so the picture can supply blush and lip colour. Its light is divided out first. Hair in front of the face is masked and filled from the other side.
5. **Makeup last,** drawn in the same pixel positions.

**If you remember one thing: get the shape right through the same camera before touching colour or makeup.**

## Your own character

1. Collect pictures as described in [refs/README.md](refs/README.md).
2. Start Claude Code in this folder and give it the first prompt below.
3. Work in the order of the table above and look at the check picture each time. Expect several rounds; the face takes the most.

These numbers belong to our character and must change for yours:

| File | What to change |
|---|---|
| `crops.py` | the crop boxes for the three heads |
| `kit.py` | `S`, `F`, `Z`, `Y` near the top: metres per pixel, middle line and floor of the full-body picture |
| `body.py` | `mac` (age, weight, height, proportions) and the arm and leg angles |
| `outfit.py` | all of it, unless you want the same outfit; reuse the helpers in `kit.py` |
| `warp.py` | `CX`, `LID_U`, `LID_L`, `IRIS`, `LIP`, `JAW`, `PTS`: the measured face points |
| `head.py` | `SC` and `EYE` (head size and eye position), the crop of `bone1.png`, `BASE` (skin colour), liner, crease, brow and iris colours |
| `head_build.py` | `BASE`, the same as in `head.py`; brow line and lashes |
| `facecmp.py`, `facecmp_sheet.py`, `shape.sh` | the same crop as in `head.py`, so the comparison stays honest |
| `hair.py` | the outline table, fringe list, layers and the three colours |
| `headwear.py` | leave out or replace |

### Prompts to start with

> Read PLAYBOOK.md and the photo-to-blender-character skill. My reference pictures are in refs. Look at them, tell me what is missing or unclear, then measure them and set up the crops and scales. Stop after the face fit and show me the overlay.

> Now match the face. Compare it with the reference through the same camera, without hair. List the differences, largest first, and fix shape before colour. Show me the side-by-side after each round.

> Build this outfit: [describe it, and say which picture shows each part]. Check it from the front, side and back against the reference.

Say what is wrong in plain words ("the eyes stare", "the grin is too toothy"). That works better than asking for "more realistic".

## Lessons that cost time

- **The face model knows real faces.** On a stylised one the fit stays off (identity error 2.13 here; 1.2 to 1.6 is good). Use it as a start, not as the answer.
- **Bigger eyes need bigger eyeballs.** Stretching only the eyelids leaves gaps. `warp.py` makes a larger, flatter ball and lays the lids on it.
- **A black outline must be black.** Shine on the skin turned the eyeliner grey until the shine was switched off there.
- **Skin projected from a picture carries its shadows.** Smudges beside the nose were hair strands. Mask generously.
- **Hide the body under the clothes.** Those faces are deleted, so skin can't poke through.
- **Render from behind too.** Our first back view was blank because the studio wall was in the way.
- **Don't trust a nice render.** A head looks plausible from any random angle. Only the matched view shows what is wrong.

## What still isn't right

Kept here so you don't copy the faults: the expression is more neutral than in the pictures, the hair is straighter and less feathered, the bows are stiff, and the knees and lower thighs are too red. From behind, a little arm skin shows through the cuffs and the upper white skirt trim has a dark gap. The rig was tested in one pose.
