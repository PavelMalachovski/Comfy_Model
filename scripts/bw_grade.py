"""Black-and-white editorial grade for studio frames: grayscale, gentle S-curve, soft film grain.

  .venv/bin/python scripts/bw_grade.py out/dev/fv-studio            # every *.png without _bw / _skeleton
  .venv/bin/python scripts/bw_grade.py out/dev/fv-studio/st-b-p01-recline_1.png --grain 0.04

Writes <name>_bw.png next to each source; existing files are skipped.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


def s_curve(strength: float) -> list[int]:
    """Lookup table: mild contrast S-curve around mid grey (0 = identity)."""
    lut = []
    for i in range(256):
        x = i / 255
        y = x + strength * math.sin(2 * math.pi * x) * -0.5 / math.pi
        lut.append(max(0, min(255, round(y * 255))))
    return lut


def grade(src: Path, dest: Path, contrast: float, grain: float) -> None:
    img = ImageOps.grayscale(Image.open(src).convert("RGB"))
    img = ImageOps.autocontrast(img, cutoff=0.5)
    img = img.point(s_curve(contrast))
    if grain > 0:
        noise = Image.effect_noise(img.size, 64).point(lambda v: 128 + (v - 128) * grain * 4)
        img = ImageChops.add(img, noise, scale=1.0, offset=-128)
    img.save(dest)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--contrast", type=float, default=0.35, help="S-curve strength, 0..1")
    ap.add_argument("--grain", type=float, default=0.02, help="film grain amount, 0 = off")
    a = ap.parse_args()
    files: list[Path] = []
    for p in a.paths:
        files += sorted(p.glob("*.png")) if p.is_dir() else [p]
    for f in files:
        if f.stem.endswith(("_bw", "_skeleton")):
            continue
        dest = f.with_name(f"{f.stem}_bw.png")
        if dest.exists():
            print("skip", dest.name)
            continue
        grade(f, dest, a.contrast, a.grain)
        print("saved", dest, flush=True)


if __name__ == "__main__":
    main()
