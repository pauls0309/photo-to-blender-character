# Photo to Blender character

Reference pictures in, a rigged and textured Blender character out. This is the full working code for one finished character, a script that sets up a Windows PC, and a playbook for doing the same with your own pictures.

## Start here

1. **[SETUP.md](SETUP.md)**: install everything. One script does most of it.
2. **[PLAYBOOK.md](PLAYBOOK.md)**: how the character was made, what each skill and MCP server did, and how to do it with your pictures.
3. Open this folder in Claude Code and ask for what you want. It finds [the skill](.claude/skills/photo-to-blender-character/SKILL.md) in this repo by itself.

## What to expect

- **This is not a one-click converter.** The tools are general, but the measurements in the scripts (eyelid points, skirt lengths, hair outline) belong to this character. For yours, you or Claude measure your pictures and change them. The playbook says which ones.
- The hair is real strands for Blender's Cycles renderer. `src/game.py` makes a lighter version for Unreal: one mesh, hair cards, and bones named like Unreal's mannequin.
- The rig moves the body and head. The face has no expression controls.
- The reference pictures, renders and the finished `.blend` are not included, so the head and hair steps need [your own pictures](refs/README.md). The body and outfit build without any.

## Commands

Run these in Git Bash, in this folder.

| Command | What it does |
|---|---|
| `bash all.sh clothes` | body and outfit only; needs no pictures, so it is a good first test |
| `bash all.sh` | everything, into `work/full.blend` |
| `bash all.sh fit`, `head` or `hair` | one stage again |
| `bash shape.sh` | face shape only, laid over the reference, without Blender |
| `bash cmp.sh work/full.blend a1` | the face beside the reference, same camera and size |
| `bash heads.sh work/full.blend a1` | front, side, back and three-quarter head |
| `bash build.sh [stage]` | everything after the face fit, stages side by side; stops at the first error |
| `bash shots.sh r1` | seven fixed views beside the reference, and an outline overlay with a match score |
| `bash run.sh work/full.blend clip` | counts garment faces that cross, standing and posed |
| `bash run.sh work/full.blend topo` | face types, stray points and bones a point |
| `bash run.sh work/full.blend game` | the Unreal version; then run `unreal/1_` to `4_` with `python -X utf8 unreal/ue_py.py <file>` while the editor is open |
| `bash final.sh` | final pictures, a packed `character.blend` and a rig test |

## Licences

The code here is under the [MIT licence](LICENSE). It downloads these, which keep their own:

| Part | Licence |
|---|---|
| [Google GNM](https://github.com/google/GNM) (head model and face fitting) | Apache 2.0 |
| [MPFB 2](https://github.com/makehumancommunity/mpfb2) (body and rig, in Blender) | code GPL 3.0 or later |
| MakeHuman system assets (skin of the arms and legs) | CC0 |
| [ambientCG Fabric036](https://ambientcg.com/view?id=Fabric036) (weave of the black cloth) | CC0 |
| [mpfb-mcp](https://github.com/makehumancommunity/mpfb-mcp) (optional) | GPL 3.0 or later |
| [Blender](https://www.blender.org) | GPL |

Only use pictures you have the right to use, and don't make a model of a real person without their OK.
