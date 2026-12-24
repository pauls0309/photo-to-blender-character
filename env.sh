# Where Blender and the GNM Python are. Sourced by every script. Set BLENDER or GNM_PY yourself if the guesses miss.
export PYTHONUTF8=1 PYTHONWARNINGS=ignore
if [ -z "$BLENDER" ]; then for b in "/c/Program Files/Blender Foundation/Blender 5.0/blender.exe" "/Applications/Blender.app/Contents/MacOS/Blender" "$(command -v blender)"; do [ -x "$b" ] && BLENDER="$b" && break; done; fi
if [ -z "$GNM_PY" ]; then for p in tools/venv/Scripts/python.exe tools/venv/bin/python; do [ -x "$p" ] && GNM_PY="$PWD/$p" && break; done; fi
[ -x "$BLENDER" ] || { echo "Blender not found: install 5.0 or set BLENDER (SETUP.md)"; exit 1; }
