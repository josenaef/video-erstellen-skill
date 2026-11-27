#!/usr/bin/env python3
"""Fertiges oder halbfertiges Video prüfen: Eckdaten, Lautheit, Schwarzbilder, Stille, Kontaktbogen.

  python3 pruefen.py video.mp4                      Bericht und Kontaktbogen mit 24 Bildern
  python3 pruefen.py video.mp4 --bilder 36          dichterer Kontaktbogen
  python3 pruefen.py video.mp4 --zeiten 2 5.5 12    Kontaktbogen an bestimmten Sekunden
  python3 pruefen.py video.mp4 --voll 12.5 24.5     zusätzlich Vollbilder (1:1) zum genauen Hinsehen
  python3 pruefen.py video.mp4 --soll-lufs -16      Ziel für die Lautheit (Standard -16, Toleranz 1.5)

Legt alles in <video>_pruefung/ neben dem Video ab, besser mit --out build/pruefung. Der Kontaktbogen zeigt nur den
Überblick: Lesbarkeit von Text, Durchdringungen und Details immer an Vollbildern beurteilen.
Braucht ffmpeg, ffprobe und Pillow.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path


def out_of(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    return r.stdout + r.stderr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--bilder", type=int, default=24)
    ap.add_argument("--zeiten", type=float, nargs="+")
    ap.add_argument("--voll", type=float, nargs="+", default=[])
    ap.add_argument("--spalten", type=int, default=4)
    ap.add_argument("--soll-lufs", type=float, default=-16.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    v = Path(a.video)
    if not v.exists():
        sys.exit(f"Nicht gefunden: {v}")
    out = Path(a.out) if a.out else v.with_name(v.stem + "_pruefung")
    out.mkdir(parents=True, exist_ok=True)
    for alt in list(out.glob("voll_*.png")) + list(out.glob("kontaktbogen.jpg")):
        alt.unlink()      # keine Bilder eines früheren Stands stehen lassen
    warn = []

    info = json.loads(out_of("ffprobe", "-v", "error", "-show_entries",
                             "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,channels,sample_rate",
                             "-of", "json", v) or "{}")
    dur = float(info.get("format", {}).get("duration", 0))
    vs = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), None)
    au = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)
    print(f"Datei     {v.name}  ({int(info['format']['size']) / 1e6:.1f} MB)")
    print(f"Länge     {dur:.2f} s")
    if vs:
        n, d = vs["r_frame_rate"].split("/")
        print(f"Bild      {vs['width']} x {vs['height']}, {float(n) / float(d):.2f} Bilder/s, {vs['codec_name']}")
    else:
        warn.append("Keine Bildspur gefunden.")
    if au:
        print(f"Ton       {au['codec_name']}, {au['channels']} Kanal/Kanäle, {au['sample_rate']} Hz")
        lo = out_of("ffmpeg", "-hide_banner", "-nostats", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")
        summ = lo[lo.rfind("Summary:"):]
        g = lambda pat: (re.search(pat, summ) or [None, None])[1]
        i_, lra, tp = g(r"I:\s+(-?[\d.]+) LUFS"), g(r"LRA:\s+(-?[\d.]+) LU"), g(r"Peak:\s+(-?[\d.]+) dBFS")
        print(f"Lautheit  {i_} LUFS integriert, Dynamik {lra} LU, Spitze {tp} dBFS")
        if i_ and abs(float(i_) - a.soll_lufs) > 1.5:
            warn.append(f"Lautheit {i_} LUFS weicht vom Ziel {a.soll_lufs} ab.")
        if tp and float(tp) > -1.0:
            warn.append(f"Spitzenpegel {tp} dBFS ist zu hoch (Ziel höchstens -1).")
        sil = out_of("ffmpeg", "-hide_banner", "-nostats", "-i", v, "-vn", "-af", "silencedetect=noise=-45dB:d=2.5", "-f", "null", "-")
        for m in re.finditer(r"silence_start: ([\d.]+)", sil):
            end = re.search(rf"silence_start: {re.escape(m.group(1))}[\s\S]*?silence_end: ([\d.]+)", sil)
            e = float(end.group(1)) if end else dur
            if float(m.group(1)) < dur - 3.0:   # Stille im Abspann ist normal
                grund = " Am Ende: Standzeit des Schlussbilds (--hold) länger als nötig?" if e > dur - 0.5 else " Szene länger als ihr Text?"
                warn.append(f"Stille von {float(m.group(1)):.1f} bis {e:.1f} s. Gewollt?" + grund)
    else:
        warn.append("Keine Tonspur.")
    if vs:
        bl = out_of("ffmpeg", "-hide_banner", "-nostats", "-i", v, "-an", "-vf", "blackdetect=d=0.4:pix_th=0.06", "-f", "null", "-")
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", bl):
            s, e = float(m.group(1)), float(m.group(2))
            if s > 0.3 and e < dur - 0.3:
                warn.append(f"Schwarzbild von {s:.1f} bis {e:.1f} s mitten im Video.")

        from PIL import Image, ImageDraw
        times = a.zeiten or [dur * (i + 0.5) / a.bilder for i in range(a.bilder)]
        tw = 480; th = round(tw * vs["height"] / vs["width"]); pad = 6
        rows = -(-len(times) // a.spalten)
        sheet = Image.new("RGB", (a.spalten * (tw + pad) + pad, rows * (th + pad) + pad), "white")
        tmp = out / "_f.jpg"
        for i, t in enumerate(times):
            out_of("ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={tw}:{th}", "-q:v", "3", tmp)
            if not tmp.exists():
                continue
            im = Image.open(tmp).convert("RGB")
            ImageDraw.Draw(im).rectangle([0, 0, 78, 24], fill=(0, 0, 0))
            ImageDraw.Draw(im).text((6, 5), f"{t:6.1f} s", fill=(255, 255, 255))
            sheet.paste(im, (pad + (i % a.spalten) * (tw + pad), pad + (i // a.spalten) * (th + pad)))
            tmp.unlink()
        kb = out / "kontaktbogen.jpg"
        sheet.save(kb, quality=88)
        print(f"Kontaktbogen  {kb}")
        for t in a.voll:
            p = out / f"voll_{t:07.2f}.png"
            out_of("ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", p)
            print(f"Vollbild      {p}")

    print("\nHinweise:" if warn else "\nKeine automatischen Auffälligkeiten.")
    for w in warn:
        print("  -", w)
    print("Nicht automatisch prüfbar: Lesbarkeit der Texte, Aussprache, Bildfehler, inhaltliche Richtigkeit.")


if __name__ == "__main__":
    main()
