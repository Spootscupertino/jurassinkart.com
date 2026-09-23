#!/usr/bin/env python3
"""The Living Past — export where every organism IS on the plate, for the annotation layer (and the app).

Reads working/psd_layers/manifest.json (written by `place_on_backdrop.py --layers-dir`) and measures
each organism's real footprint from its layer PNG's alpha, then writes living_past/annotations.json:

    { plate: [W, H],
      organisms: [ {id, num, name, section, x, y, w, h, cx, cy, mag, true_size}, ... ],
      windows:   [ {name, mag, ids, note}, ... ] }

Coordinates are in PLATE pixels. Two consumers, one file:
  - poster_mockup_live.html draws the circled callout numerals from it (vector furniture, SCOPE §2)
  - the field-guide app will use the same boxes to resolve a tap / a recognised region to an organism

    python3 tools/export_annotations.py            # after tools/export_psd.sh
"""
import json, pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAYERS = ROOT / "working/psd_layers"
roster = {o["id"]: o for o in json.loads((ROOT / "living_past/volume_v.json").read_text())["organisms"]}
man = json.loads((LAYERS / "manifest.json").read_text())

# what a `mag` plane means: the declared magnification of the window it lives in
MAG = {"macro": 100, "shorewin": 8, "shorewat": 8, "burrow": 6}
WIN = {"macro": "The log", "shorewin": "The river margin", "shorewat": "The river margin", "burrow": "The burrow"}

out = []
for e in man["layers"]:
    a = np.array(Image.open(LAYERS / e["file"]).convert("RGBA"))[..., 3] > 24
    ys, xs = np.where(a)
    x, y = e["x"] + int(xs.min()), e["y"] + int(ys.min())
    w, h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    r = roster[e["id"]]
    out.append(dict(id=e["id"], num=int(e["id"][2:]), name=r["commonName"], sci=r["scientificName"],
                    section=r["section"], x=x, y=y, w=w, h=h, cx=x + w // 2, cy=y + h // 2,
                    plane=e["plane"], mag=MAG.get(e["plane"]), window=WIN.get(e["plane"]),
                    true_size=r["size"]))
out.sort(key=lambda o: o["num"])

wins = {}
for o in out:
    if o["mag"]:
        wins.setdefault(o["window"], dict(name=o["window"], mag=o["mag"], items=[]))["items"].append(
            dict(id=o["id"], name=o["name"], true_size=o["true_size"]))
(ROOT / "living_past/annotations.json").write_text(json.dumps(
    dict(plate=man["size"], organisms=out, windows=list(wins.values())), indent=1))
print(f"wrote living_past/annotations.json  ({len(out)} organisms, {len(wins)} magnified windows)")

# the scale key's true-scale silhouette: the Mosasaurus, filled flat brass (SCOPE §7: human lives only in the key)
mos = next(e for e in man["layers"] if e["id"] == "CR25")
m = Image.open(LAYERS / mos["file"]).convert("RGBA")
bb = m.getchannel("A").point(lambda v: 255 if v > 24 else 0)
m = m.crop(bb.getbbox()); sil = Image.new("RGBA", m.size, (216, 181, 122, 255)); sil.putalpha(m.getchannel("A"))
sil.save(ROOT / "living_past/plates/key_mosasaurus_silhouette.png")
print("wrote living_past/plates/key_mosasaurus_silhouette.png", sil.size)
