#!/usr/bin/env python3
"""Mehrere Standbilder zu einem Kontaktbogen zusammensetzen, z. B. für die Freigabe vor dem langen Render.

  python3 kontaktbogen.py <ausgabe.jpg> <bild1> <bild2> ... [--spalten 3] [--breite 640]

Unter jedem Bild steht sein Dateiname. Für ein fertiges Video stattdessen pruefen.py verwenden. Braucht Pillow.
"""
import argparse, os, sys
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ausgabe"); ap.add_argument("bilder", nargs="+")
ap.add_argument("--spalten", type=int, default=3); ap.add_argument("--breite", type=int, default=640)
a = ap.parse_args()
ims = []
for p in a.bilder:
    if not os.path.exists(p):
        sys.exit(f"Nicht gefunden: {p}")
    im = Image.open(p).convert("RGB")
    ims.append((im.resize((a.breite, round(a.breite * im.height / im.width)), Image.LANCZOS), os.path.basename(p)))
h = max(im.height for im, _ in ims); pad, lab = 8, 26
zeilen = -(-len(ims) // a.spalten)
sheet = Image.new("RGB", (a.spalten * (a.breite + pad) + pad, zeilen * (h + lab + pad) + pad), "white")
d = ImageDraw.Draw(sheet)
for i, (im, name) in enumerate(ims):
    x, y = pad + (i % a.spalten) * (a.breite + pad), pad + (i // a.spalten) * (h + lab + pad)
    sheet.paste(im, (x, y)); d.text((x + 2, y + h + 6), name, fill=(40, 40, 40))
os.makedirs(os.path.dirname(os.path.abspath(a.ausgabe)), exist_ok=True)
sheet.save(a.ausgabe, quality=88)
print("OK", a.ausgabe, f"({len(ims)} Bilder)")
