#!/bin/bash
# Re-place the whole cast, dump each organism as its own layer, and write the layered PSD.
# psd-tools lives in .venv_psd (the system Python is PEP-668 locked):
#   python3 -m venv .venv_psd && .venv_psd/bin/pip install psd-tools pillow numpy
cd "$(dirname "$0")/.." || exit 1
OUT=${1:-living_past/plates/LivingPast_VolV_layers.psd}
LAYERS=working/psd_layers
# close every open document in Photoshop first: rewriting a PSD it has open raises a modal
# "disk copy changed" dialog that silently blocks every later script
osascript -e 'tell application "System Events" to set r to (name of processes) contains "Adobe Photoshop 2026"' -e 'if r then tell application "Adobe Photoshop 2026" to do javascript "while(app.documents.length) app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);"' >/dev/null 2>&1
rm -rf "$LAYERS"
tools/_cast.sh --layers-dir "$LAYERS" | grep -E "wrote|^  CR" || exit 1
.venv_psd/bin/python tools/enviro_layers.py
.venv_psd/bin/python tools/export_psd.py "$LAYERS" "$OUT"
python3 tools/export_annotations.py
