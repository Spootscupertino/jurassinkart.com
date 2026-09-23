#!/usr/bin/env python3
"""The Living Past — export the cast as a LAYERED PSD for the Photoshop blending passes.

Eric, 2026-09-23: "we are going to blend everything in with photoshop passes." The code composite
in place_on_backdrop.py is a base layout, and its haze / water tint / contact shadow are exactly the
things a Photoshop pass does better by eye. So this hands over the pieces instead of the sum:

    bottom  BACKDROP                     the plate of record (backdrop_v9.png), untouched
            <organisms, far -> near>     one layer each: the isolated cutout, at true staging scale
                                          and position, with NO haze / tint applied
            <shadow layers>              the code's soft contact shadow, its own layer set to Multiply,
                                          directly under its animal — keep, retune or delete
    top     REFERENCE code composite     hidden; the flat result of place_on_backdrop.py, for A/B

Each organism layer's name carries what the code would have applied ("would add: sunset haze 0.29"),
so the treatment is a hint you can match by eye, not a baked-in decision. The organism id leads every
name (CR05 ...) so the layer maps 1:1 onto a field-guide entry and, later, onto the app's
recognition set.

Runs in a small venv because psd-tools is not in the system Python (PEP 668):

    tools/export_psd.sh                 # cast -> layers -> living_past/plates/LivingPast_VolV_layers.psd
"""
from __future__ import annotations

import json
import pathlib
import sys

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode


def main() -> int:
    src = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    m = json.loads((src / "manifest.json").read_text())
    W, H = m["size"]
    psd = PSDImage.new("RGB", (W, H))

    def add(img: Image.Image, name: str, x: int, y: int, visible=True, blend=None):
        layer = PixelLayer.frompil(img.convert("RGBA"), psd, name, top=y, left=x)
        layer.visible = visible
        if blend is not None:
            layer.blend_mode = blend
        psd.append(layer)
        return layer

    BM = dict(multiply=BlendMode.MULTIPLY, screen=BlendMode.SCREEN, normal=BlendMode.NORMAL)
    env = m.get("env", [])
    add(Image.open(src / "backdrop.png"), f"BACKDROP · {m['backdrop']}", 0, 0)
    # ORDER MATTERS: every cast shadow lies on the GROUND, so all of them go directly above the backdrop and below every
    # animal — otherwise the rex's shadow is multiplied across the Edmontosaurus standing in front of it.
    for v in env:
        if v["name"].endswith("cast shadow"):
            add(Image.open(src / v["file"]), v["name"], v["x"], v["y"], blend=BM[v["blend"]])
    for e in m["layers"]:
        if e.get("shadow"):
            add(Image.open(src / e["shadow"]), f"{e['id']} shadow (contact)", e["shadow_x"], e["shadow_y"],
                blend=BlendMode.MULTIPLY)
    for e in m["layers"]:
        where = f"{e['plane']} · {e['metres']:g} m · {e['px_wide']} px" + (" · 8x window" if e["magnified"] else "")
        hint = f" · would add: {e['treatment']}" if e["treatment"] != "none" else ""
        add(Image.open(src / e["file"]), f"{e['id']} {e['name']} · {where}{hint}", e["x"], e["y"])
        # light on the animal (rim, dust, caustics, bubbles) sits directly above the animal it belongs to
        for v in env:
            if v["id"] == e["id"] and not v["name"].endswith("cast shadow"):
                add(Image.open(src / v["file"]), v["name"], v["x"], v["y"], blend=BM[v["blend"]])
    add(Image.open(src / "reference_composite.png"), "REFERENCE code composite (hidden)", 0, 0, visible=False)
    psd.save(out)
    print(f"wrote {out}  ({len(m['layers'])} organisms, {len(psd)} layers, {W}x{H})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
