#!/usr/bin/env python3
"""The Living Past — environment-integration layers for every organism (2026-09-23).

Eric: "make the creatures look like they are actually living in their environments." A cutout that only sits
on a plate is a sticker. What makes an animal belong is what the world does TO it and what it does to the
world: a shadow that falls the way the light does, warm light catching the lit edge, dust kicked up at the
feet, caustic light and drifting particulate on a swimmer. Those are generated here as SEPARATE, named,
editable layers (never baked into the cutout), each anchored to the animal's true footprint:

    CR## cast shadow   Multiply   a sheared, blurred, distance-faded projection of the silhouette along the light
    CR## rim light     Screen     the light edge, in the key colour of the scene the animal is in
    CR## dust          Normal     soft kicked-up ground haze at the feet (big grounded animals only)
    CR## caustics      Screen     dappled light + light-from-above rim on a swimmer, fading with depth
    CR## bubbles       Screen     a few rising bubbles at the mouth end (swimmers over ~1 m)

Light: the low sunset key comes from the UPPER RIGHT on the land and shore (shadows fall left); inside the burrow
the light comes in from the tunnel mouth at the upper LEFT (shadows fall right); under water it falls from above.
Reads working/psd_layers/manifest.json, appends to it, writes PNGs beside the organism layers.
"""
import json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAY = ROOT / "working/psd_layers"
man = json.loads((LAY / "manifest.json").read_text())
rng = np.random.default_rng(66)

WATER = {"shelf", "deep", "abyss"}
GROUND_PLANES = {"fg", "mid", "far", "rise", "shore", "shorewin", "burrow"}
LIGHT = {  # plane -> (direction the SHADOW falls: -1 left / +1 right, rim colour, rim strength, shadow strength)
    "fg": (-1, (255, 196, 120), .80, .95), "mid": (-1, (255, 196, 120), .70, .90), "far": (-1, (255, 200, 130), .55, .75),
    "rise": (-1, (255, 190, 110), .85, 1.0), "shore": (-1, (255, 196, 120), .55, .7),
    "shorewin": (-1, (255, 190, 110), .65, .9), "burrow": (+1, (255, 170, 80), .85, .95),
    "macro": (+1, (255, 190, 110), .55, .30),
}

def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255

def to_rgba(color, alpha, size=None):
    h, w = alpha.shape
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = color; out[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def cast_shadow(alpha, direction, strength, size_px):
    """Project the silhouette onto the ground along the light: sheared, squashed, faded with height."""
    h, w = alpha.shape
    pad = int(h * 1.6) + 8
    canvas = np.zeros((h + 4, w + 2 * pad), np.float32); canvas[:h, pad:pad + w] = alpha
    Hc, Wc = canvas.shape
    bottom = h - 1
    k, sq = 2.3, min(0.24, 62.0 / max(h, 1))       # long and low: depth on the ground is capped, or a big animal throws a tall smear up the picture                       # shear (shadow length per unit height) and vertical squash onto the ground plane
    inv = 1.0 / sq
    d = float(direction)
    # output(x',y') samples input(x,y): x = x' - d*k*inv*(bottom-y') ... (shadow leans along `d`), y = bottom - inv*(bottom-y')
    a, b, c = 1.0, d * k * inv, -d * k * inv * bottom
    e, f = inv, bottom - inv * bottom
    im = Image.fromarray((canvas * 255).astype(np.uint8)).transform((Wc, Hc), Image.AFFINE, (a, b, c, 0, e, f), Image.BILINEAR)
    s = np.asarray(im, np.float32) / 255
    # fade with distance from the feet: contact is dark, the far tip of the shadow dissolves
    yy = np.arange(Hc, dtype=np.float32)[:, None]
    fade = np.clip(1.0 - (bottom - yy) / (bottom * sq + 1e-3), 0, 1) ** 0.8
    s = np.clip(s * (0.45 + 0.75 * fade), 0, 1)
    s = blur(s, max(1.5, size_px / 70))
    return s * strength, pad

def caustics(shape, seed, scale=1.0):
    """Dappled bright net — cheap cellular caustics, from the min of a few displaced sine fields."""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.random.default_rng(seed); v = np.zeros(shape, np.float32)
    for i in range(3):
        fx, fy, ph = r.uniform(.05, .12) * scale, r.uniform(.05, .12) * scale, r.uniform(0, 6.28)
        v += np.sin(xx * fx + np.sin(yy * fy * 1.7 + ph) * 2.2 + ph) * np.sin(yy * fy + np.sin(xx * fx * 1.3 + ph) * 2.0)
    v = 1 - np.abs(v / 3)
    return np.clip((v - .55) / .45, 0, 1) ** 2.2

added = []
def save(name, im, x, y, blend, base):
    fn = f"{base}_{name.replace(' ', '_')}.png"; im.save(LAY / fn)
    added.append(dict(kind="env", id=base[:4], name=f"{base[:4]} {name}", file=fn, x=int(x), y=int(y), blend=blend))

for e in list(man["layers"]):
    base = e["file"].rsplit(".", 1)[0]
    src = Image.open(LAY / e["file"]).convert("RGBA")
    al = np.asarray(src.getchannel("A"), np.float32) / 255
    if e["px_wide"] < 40 and e["plane"] not in WATER:      # specks: the contact shadow that already exists is enough
        continue
    h, w = al.shape
    plane = e["plane"]
    if plane in WATER:
        depth = {"shelf": .25, "deep": .45, "abyss": .8}[plane]
        if e["px_wide"] >= 60:
            # caustics: dappled light from above, strongest on the upper body, fading with depth
            c = caustics((h, w), hash(base) % 9999, scale=min(1.0, 160.0 / max(w, 1)))   # big animals get big, slow caustics, not a scale-pattern net
            top = np.clip(1.0 - np.arange(h, dtype=np.float32)[:, None] / (h * .9), 0, 1) ** 1.3
            save("caustics", to_rgba((150, 225, 235), c * top * al * (0.42 * (1 - depth) + .06)), e["x"], e["y"], "screen", base)
            # top rim: sun-through-water on the dorsal edge
            up = np.clip(al - np.roll(al, 2, 0), 0, 1)
            save("rim light", to_rgba((170, 235, 240), blur(up, 1.0) * al * .7 * (1 - depth * .7)), e["x"], e["y"], "screen", base)
        if e["px_wide"] >= 120 and e["metres"] >= 1.0 and plane != "abyss":
            # a few rising bubbles at the head end
            bw, bh = int(w * .5), int(h * 3)
            b = np.zeros((bh, bw), np.float32)
            for i in range(9):
                cx, cy = rng.uniform(0, bw * .5), rng.uniform(0, bh * .9); r = rng.uniform(1.2, 3.6)
                yy, xx = np.ogrid[:bh, :bw]; ring = np.abs(np.hypot(xx - cx, yy - cy) - r)
                b = np.maximum(b, np.clip(1 - ring / 1.1, 0, 1) * .6)
            save("bubbles", to_rgba((220, 245, 250), blur(b, .6) * (1 - depth)), e["x"], e["y"] - bh + int(h * .4), "screen", base)
        continue
    dirn, rimc, rims, shs = LIGHT.get(plane, (-1, (255, 196, 120), .6, .45))
    # ---- cast shadow
    if plane in GROUND_PLANES and e["px_wide"] >= 60:
        sh, pad = cast_shadow(al, dirn, shs, e["px_wide"])
        shadow = to_rgba((14, 10, 8), sh)
        gx = e["x"] - pad; gy = e["y"] + h - 1 - (sh.shape[0] - 4) if False else e["y"]
        # the projection is squashed onto the ground: it occupies the band just above the feet, so anchor the canvas top at the animal top
        save("cast shadow", shadow, gx, gy, "multiply", base)
    # ---- rim light on the edge that faces the sun
    edge = np.clip(al - np.roll(al, -3 if dirn < 0 else 3, 1), 0, 1)       # edge on the lit side
    save("rim light", to_rgba(rimc, blur(edge, 1.3) * al * rims), e["x"], e["y"], "screen", base)
    # ---- dust at the feet (bigger grounded animals only)
    if plane in GROUND_PLANES and e["px_wide"] >= 140 and e["metres"] >= 2:
        dw, dh = int(w * 1.15), max(24, int(h * .22))
        n = blur(rng.random((dh, dw)).astype(np.float32), 5)
        n = (n - n.mean()) / (n.std() + 1e-6)                      # blurred noise has tiny variance: normalise it, or the whole rectangle tints
        yy, xx = np.mgrid[0:dh, 0:dw].astype(np.float32)
        env = np.exp(-(((xx - dw / 2) / (dw * .46)) ** 2 + ((yy - dh * .72) / (dh * .38)) ** 2))
        dust = np.clip((n - .5) * .5, 0, 1) * env * .42
        save("dust", to_rgba((188, 150, 108), dust), e["x"] - int(w * .075), e["y"] + h - int(dh * .8), "normal", base)

man["env"] = added
(LAY / "manifest.json").write_text(json.dumps(man, indent=1))
print(f"env layers: {len(added)} ({sum(a['name'].endswith('shadow') for a in added)} cast shadows) -> {LAY}")
