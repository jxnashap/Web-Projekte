"""Vektorisiert ein einfarbiges Logo mit Transparenz (PNG/WebP) zu einem SVG.

Das Logo von Bruns Automobile ist ein Schriftzug in einer Farbe (#23353F) auf
transparentem Grund. Deshalb reicht die Deckkraft (Alpha) als Maske: 6× hoch-
skalieren, bei 50 % schwellen, mit potrace nachzeichnen. Die Füllfarbe ist
`currentColor`, damit dasselbe SVG auf hellen und dunklen Flächen funktioniert
(Farbe per CSS `color`). Zusätzlich entsteht eine Datei mit fester Farbe.

Aufruf:  python3 trace_logo_einfarbig.py <logo.webp> <ziel.svg> [#farbe] [teil]
  teil = "oben": nur „BRUNS“ · teil = "b": nur das „B“ (Favicon)
Benötigt: pip install potracer numpy pillow
"""
import sys
import numpy as np
from PIL import Image
import potrace

SCALE = 6


def trace(src, dst, farbe=None, teil=None):
    im = Image.open(src).convert("RGBA")
    a = im.getchannel("A")
    if teil == "oben":
        a = a.crop((0, 0, a.width, int(a.height * 0.66)))
    elif teil == "b":  # nur das „B" aus „BRUNS" (Favicon)
        a = a.crop((0, 0, int(a.width * 0.205), int(a.height * 0.66)))
    bbox = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    a = a.crop(bbox)
    big = a.resize((a.width * SCALE, a.height * SCALE), Image.LANCZOS)
    mask = np.array(big) <= 127   # potracer zeichnet die False-Flächen nach
    bm = potrace.Bitmap(mask)
    path = bm.trace(turdsize=8, alphamax=1.0, opticurve=True, opttolerance=0.2)
    parts = []
    for curve in path:
        sp = curve.start_point
        d = [f"M{sp.x:.1f} {sp.y:.1f}"]
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.1f} {seg.c.y:.1f}L{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
            else:
                d.append(f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} "
                         f"{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
        d.append("Z")
        parts.append("".join(d))
    w, h = big.size
    fill = farbe or "currentColor"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'role="img" aria-label="Bruns Automobile">'
           f'<path fill="{fill}" fill-rule="evenodd" d="{"".join(parts)}"/></svg>\n')
    with open(dst, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{dst}: {len(svg) // 1024} KB, {len(parts)} Pfade, {w}×{h}")


if __name__ == "__main__":
    trace(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None,
          sys.argv[4] if len(sys.argv) > 4 else None)
