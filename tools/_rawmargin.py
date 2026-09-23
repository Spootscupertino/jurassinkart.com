#!/usr/bin/env python3
"""Measure how far a raw MJ plate's subject sits from each frame edge.

The isolated cutouts are pre-trimmed to content, so their bounding box always touches the edges
and cannot say whether the ORIGINAL animal was clipped. This reads the untrimmed plate instead:
background = median of the frame border, subject = anything that differs from it.
    python3 tools/_rawmargin.py working/mj_pull/CR17_borealosuchus.png [--floor 0.72]
"""
import sys
import numpy as np
from PIL import Image

def main():
    p = sys.argv[1]
    floor = float(sys.argv[sys.argv.index("--floor") + 1]) if "--floor" in sys.argv else 1.0
    im = np.array(Image.open(p).convert("RGB")).astype(float)
    H, W, _ = im.shape
    b = 20
    bg = np.median(np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3),
                                   im[:, :b].reshape(-1, 3), im[:, -b:].reshape(-1, 3)]), axis=0)
    m = np.abs(im - bg).sum(2) > 70
    m[int(H * floor):] = False
    cols = np.where(m.sum(0) > 3)[0]
    rows = np.where(m.sum(1) > 3)[0]
    print(f"{W}x{H}  margins  L {cols.min()}  R {W-1-cols.max()}  T {rows.min()}  B {H-1-rows.max()}")

main()
