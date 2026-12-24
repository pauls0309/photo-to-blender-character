# Set up your computer

Built and tested on Windows 11 with Blender 5.0.1 and Python 3.12. The PC already had Git, Python, Blender and Claude Code, so the script's installs of those four are untested; if one fails, install it by hand and run the script again. macOS and Linux notes are at the end and are untested.

**You need:** about 15 GB of free disk space, 16 GB of memory (the face fit alone uses about 9 GB), and a Claude account if you want Claude Code to do the work. No graphics card is needed; everything here runs on the processor.

## 1. Get this repo

Install [Git](https://git-scm.com/download/win) if you don't have it, then in PowerShell:

```powershell
git clone https://github.com/pauls0309/photo-to-blender-character.git
cd photo-to-blender-character
```

## 2. Run the setup script

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -Check   # shows what is missing, changes nothing
powershell -ExecutionPolicy Bypass -File setup.ps1          # installs it
```

It skips what you already have, so run it again if something fails halfway. The MakeHuman assets come from a slow server and can take 40 minutes; a broken download continues where it stopped. Windows may ask for permission during the installs.

| It installs | What it is for | Where |
|---|---|---|
| Git with Git Bash | downloads, and running the `.sh` scripts | normal program |
| Python 3.12 | runs the face fit and texture painting | normal program |
| Blender 5.0.1 | builds and renders the model | normal program, beside any other version |
| Claude Code | the AI that does the measuring and tuning | normal program |
| Google GNM | turns pictures of a face into a 3D head | `tools\gnm`, `tools\venv` |
| MPFB 2 | makes the body and rig inside Blender | Blender add-on |
| MakeHuman system assets | skin for the arms and legs | MPFB's data folder |
| mpfb-mcp and MPFB Bridge | optional: lets Claude drive MPFB directly | `tools\mpfb-mcp`, Blender add-on |

Leave out the last row with `-SkipMcp`. If Blender is somewhere else, add `-Blender "D:\path\blender.exe"` here and set `BLENDER` to the same path in Git Bash.

## 3. Test it

Open **Git Bash** in this folder:

```bash
bash all.sh clothes
```

It should end with lines starting `OUTFIT` and leave `work/outfit.blend`. Open that in Blender to see the headless, dressed body. This tests Blender, MPFB, the assets and Python without any pictures.

The first face fit also downloads Google's face models, up to 3.4 GB, into `.cache\gnm` in your user folder.

## 4. Connect Claude Code

```powershell
claude          # sign in the first time
```

Start it from this folder and it loads the skill in `.claude\skills`. To use the skill from any folder, copy `photo-to-blender-character` into `.claude\skills` in your user folder.

**Optional, the MPFB MCP server.** The setup script prints this command with your path filled in:

```powershell
claude mcp add --scope user mpfb -- "C:\...\tools\mpfb-mcp\.venv\Scripts\mpfb-mcp.exe"
```

Then, **each time you start Blender**: *Edit > Preferences > Add-ons > MPFB Bridge > Start MPFB Bridge server*. Ask Claude to run `mpfb_get_status`; the answer should say `ok`. If it says it can't connect, that button is almost always why.

## If something goes wrong

| You see | Do this |
|---|---|
| `Blender not found` | In Git Bash: `export BLENDER="/c/path/to/blender.exe"` |
| `GNM Python not found` | Run `setup.ps1` again; it stopped before the Python step finished |
| `StopIteration` in `body.py` | MPFB isn't switched on: *Edit > Preferences > Add-ons*, tick MPFB |
| `BODY skin picture False` | The MakeHuman assets are missing: run `setup.ps1` again |
| The fit stops without a message | Usually out of memory: close other programs |
| An error about `LLVM-C.dll` | `winget install -e --id LLVM.LLVM`, then set `DRJIT_LIBLLVM_PATH` to `C:\Program Files\LLVM\bin\LLVM-C.dll` |
| Any other Blender error | Read `work/log_<step>.txt`, or give it to Claude |

## macOS and Linux (untested)

1. Install Git, Python 3.12, Blender 5.0 and Claude Code.
2. `git clone https://github.com/google/gnm.git tools/gnm`, then `git -C tools/gnm checkout 69a73d4e70c0daacdb2af9e71cc8e52260868781`.
3. `python3.12 -m venv tools/venv`, then `tools/venv/bin/pip install -e "tools/gnm[all]"` and `tools/venv/bin/pip install -r requirements.txt`. GNM's README has the LLVM steps for macOS.
4. In Blender: *Preferences > Get Extensions*, install MPFB. Download the [system assets](https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) and load the zip in MPFB under *Apply assets > Library settings > Load pack from zip file*.
5. For the MCP server, follow [its own guide](https://github.com/makehumancommunity/mpfb-mcp/blob/master/INSTALL.md).
