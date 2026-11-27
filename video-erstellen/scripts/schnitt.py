#!/usr/bin/env python3
"""Gerenderte Shots (Bildfolgen aus Blender) zu einem Video schneiden: Überblendungen, Texttafeln,
Logos, Sprecherstimme und Musikbett. Gesteuert über eine JSON-Datei (Vorlage: assets/schnitt_vorlage.json).

  python3 schnitt.py schnitt.json <bilderordner> <ausgabe_basis>
  python3 schnitt.py schnitt.json /tmp/frames video/Mein_Video
      ohne Musik: video/Mein_Video.mp4
      mit Musik:  video/Mein_Video_mit_musik.mp4 und video/Mein_Video_nur_stimme.mp4 (statt Mein_Video.mp4)
  python3 schnitt.py schnitt.json /tmp/frames video/Test --nur-grafik     nur die Texttafeln als PNG erzeugen
                                                                          (braucht die fertigen Bildfolgen)

Erwartet pro Shot <bilderordner>/<id>/<id>_0001.png ... (so legt render_shots.sh sie ab).
Pfade in der JSON-Datei gelten relativ zur JSON-Datei. Braucht ffmpeg und Pillow.

Felder der JSON-Datei:
  fps, groesse [b, h], ueberblendung (s)      müssen zur Blender-Szene passen
  shots         Reihenfolge der Shot-ids. Statt einer id auch {"id": "schluss", "standbild": "schluss_f0001.png",
                "dauer": 6, "zoom": 0.045} für ein Standbild mit langsamem Zoom. Die Datei liegt in
                <bilderordner>/schluss/ (Blender-Modus still mit --scale 1.0 und --out <bilderordner>/schluss)
  zeitachse     timeline.json aus stimme.py (nur nötig für Texte mit "szene"/"satz")
  stimme        voice.wav, beginnt bei 0
  musik, musik_pegel (0.5)                    Musik wird unter der Stimme automatisch leiser. Fehlt die Datei,
                                              wird ohne Musik geschnitten
  schrift, schrift_index, akzent (Farbe der kurzen Linie über dem Text, z. B. die Markenfarbe "#0A64C8")
  texte         [{"zeilen": ["...", "..."], "von": 1.0, "bis": 4.5}]  oder an die Stimme gekoppelt:
                {"zeilen": [...], "szene": "held", "satz": 1, "nachlauf": 0.4}   (satz zählt hier ab 1,
                anders als s[0] in den HTML-Szenen)
                optional: "x", "y_unten", "ausrichtung" ("l" oder "r"), "groesse", "platte" (true = dunkle
                Platte hinter dem Text, für helle Bildstellen), "bis_ende" (true)
  bilder        [{"datei": "logo.png", "von": 20, "bis_ende": true, "x": 110, "y": 820, "hoehe": 110}]
  look          true = leichte Vignette und Kontrast (Standard), false = unverändert
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg-Fehler:\n" + r.stderr.strip()[-1500:])


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    cfg_path, FR, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
    nur_grafik = "--nur-grafik" in sys.argv
    cfg = json.loads(cfg_path.read_text(encoding="utf8"))
    rel = lambda p: (cfg_path.parent / p).resolve() if p and not os.path.isabs(p) else (Path(p) if p else None)
    FPS = cfg.get("fps", 24); W, H = cfg.get("groesse", [1920, 1080]); XF = cfg.get("ueberblendung", 0.5)
    OV = FR / "_grafik"; OV.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------------- Shots und Startzeiten
    shots = []
    for s in cfg["shots"]:
        s = {"id": s} if isinstance(s, str) else dict(s)
        if s.get("standbild"):
            p = FR / s["id"] / s["standbild"]
            if not p.exists():
                sys.exit(f"Standbild fehlt: {p}")
            s["n"] = round(s.get("dauer", 5.0) * FPS); s["pfad"] = p
        else:
            n = len(list((FR / s["id"]).glob(f"{s['id']}_[0-9][0-9][0-9][0-9].png")))
            if n == 0:
                sys.exit(f"Keine Bilder für Shot {s['id']} in {FR / s['id']}")
            s["n"] = n; s["pfad"] = FR / s["id"] / f"{s['id']}_%04d.png"
        shots.append(s)
    t = 0.0
    for i, s in enumerate(shots):
        s["start"] = t
        t += s["n"] / FPS - (XF if i < len(shots) - 1 else 0)
    TOTAL = t
    print("Shots: " + ", ".join(f"{s['id']} ab {s['start']:.2f} s ({s['n']} Bilder)" for s in shots) + f" | gesamt {TOTAL:.2f} s")

    tl = None
    if cfg.get("zeitachse"):
        tl = {sc["id"]: sc for sc in json.loads(rel(cfg["zeitachse"]).read_text(encoding="utf8"))["scenes"]}
        for s in shots:
            if s["id"] in tl and abs(tl[s["id"]]["start"] - s["start"]) > 0.15:
                print(f"  ACHTUNG: Shot {s['id']} beginnt bei {s['start']:.2f} s, die Stimme dazu bei {tl[s['id']]['start']:.2f} s. "
                      "Bild und Ton laufen auseinander: Shot-Längen aus der Zeitachse neu rendern oder fps/ueberblendung angleichen.")

    # ---------------------------------------------------------------- Grafiken
    font_path = cfg.get("schrift") or next((p for p in ("/System/Library/Fonts/Avenir Next.ttc",
                "/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "C:/Windows/Fonts/arialbd.ttf") if os.path.exists(p)), None)
    if not font_path:
        sys.exit("Keine Schrift gefunden. In der JSON-Datei 'schrift' auf eine .ttf/.otf/.ttc-Datei setzen.")
    f_idx = cfg.get("schrift_index", 2 if font_path.endswith("Avenir Next.ttc") else 0)
    font = lambda size: ImageFont.truetype(font_path, size, index=f_idx)
    akzent = hexrgb(cfg.get("akzent", "#FFFFFF"))

    def tafel(k, tx):
        size = tx.get("groesse", 54); f = font(size); lh = int(size * 1.2)
        x = tx.get("x", 110 if tx.get("ausrichtung", "l") == "l" else W - 110)
        al = tx.get("ausrichtung", "l"); lines = tx["zeilen"]
        y0 = tx.get("y_unten", H - 130) - lh * len(lines)
        probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        ws = [probe.textlength(l, font=f) for l in lines]
        xs = [x if al == "l" else x - w for w in ws]
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        if tx.get("platte"):
            sd.rounded_rectangle([min(xs) - 28, y0 - 40, max(a + b for a, b in zip(xs, ws)) + 28, y0 + lh * len(lines) + 16],
                                 radius=12, fill=(22, 16, 12, 205))
        for i, l in enumerate(lines):
            sd.text((xs[i] + 2, y0 + i * lh + 3), l, font=f, fill=(0, 0, 0, 180))
        img = sh.filter(ImageFilter.GaussianBlur(7))
        d = ImageDraw.Draw(img)
        for i, l in enumerate(lines):
            d.text((xs[i], y0 + i * lh), l, font=f, fill=(255, 255, 255, 255))
        xa = x if al == "l" else x - 64
        d.rectangle([xa, y0 - 22, xa + 64, y0 - 18], fill=(*akzent, 255))     # kurze Akzentlinie über dem Text
        p = OV / f"text_{k:02d}.png"; img.save(p)
        return p

    def zeiten(tx):
        if "szene" in tx:
            if not tl or tx["szene"] not in tl:
                sys.exit(f"Text verweist auf Szene {tx['szene']}, die in der Zeitachse fehlt.")
            sc = tl[tx["szene"]]; i = tx.get("satz", 1) - 1
            a = sc["start"] + sc["s"][i] + tx.get("vorlauf", 0.0)
            b = sc["start"] + sc["s"][i] + sc["d"][i] + tx.get("nachlauf", 0.4)
        else:
            a, b = tx["von"], tx.get("bis", TOTAL)
        return a, (TOTAL if tx.get("bis_ende") else min(b, TOTAL))

    overlays = []   # (pfad, start, dauer, bleibt_bis_ende)
    for k, tx in enumerate(cfg.get("texte", [])):
        a, b = zeiten(tx)
        overlays.append((tafel(k, tx), a, b - a, bool(tx.get("bis_ende"))))
    for k, bi in enumerate(cfg.get("bilder", [])):
        im = Image.open(rel(bi["datei"])).convert("RGBA")
        if bi.get("hoehe"):
            im = im.resize((round(im.width * bi["hoehe"] / im.height), bi["hoehe"]), Image.LANCZOS)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(im, (bi.get("x", 110), bi.get("y", 110)))
        p = OV / f"bild_{k:02d}.png"; lay.save(p)
        a, b = zeiten(bi)
        overlays.append((p, a, b - a, bool(bi.get("bis_ende"))))
    print(f"Grafiken: {len(overlays)} in {OV}")
    if nur_grafik:
        return

    # ---------------------------------------------------------------- Bild
    inputs, fc = [], []
    for i, s in enumerate(shots):
        if s.get("standbild"):
            inputs += ["-loop", "1", "-framerate", FPS, "-t", f"{s['n'] / FPS:.3f}", "-i", s["pfad"]]
            z = s.get("zoom", 0.045)
            fc.append(f"[{i}:v]scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='1+{z}*on/{s['n']}':x='iw/2-(iw/zoom/2)':"
                      f"y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},format=yuv420p,setsar=1[s{i}]")
        else:
            inputs += ["-framerate", FPS, "-start_number", "1", "-i", s["pfad"]]
            fc.append(f"[{i}:v]scale={W}:{H}:flags=lanczos,format=yuv420p,setsar=1,fps={FPS}[s{i}]")
    prev = "s0"
    for i in range(1, len(shots)):
        fc.append(f"[{prev}][s{i}]xfade=transition=fade:duration={XF}:offset={shots[i]['start']:.3f}[x{i}]"); prev = f"x{i}"
    look = "vignette=angle=PI/6,eq=contrast=1.04:saturation=1.06," if cfg.get("look", True) else ""
    fc.append(f"[{prev}]{look}fade=in:st=0:d=0.7,fade=out:st={TOTAL - 0.9:.3f}:d=0.9,format=rgba[b]")
    cur = "b"
    for k, (p, a, dur, keep) in enumerate(overlays):
        j = len(shots) + k
        inputs += ["-loop", "1", "-framerate", FPS, "-t", f"{dur:.3f}", "-i", p]
        fo = "" if keep else f",fade=out:st={max(0.0, dur - 0.45):.3f}:d=0.45:alpha=1"
        fc.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.45:alpha=1{fo},setpts=PTS+{a:.3f}/TB[o{k}]")
        fc.append(f"[{cur}][o{k}]overlay=0:0:eof_action=pass[c{k}]"); cur = f"c{k}"
    fc.append(f"[{cur}]format=yuv420p[vout]")
    stumm = OUT.with_name(OUT.name + "_stumm.mp4")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]",
         "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", stumm])

    # ---------------------------------------------------------------- Ton
    stimme, musik = rel(cfg.get("stimme")), rel(cfg.get("musik"))
    if musik and not musik.exists():
        print(f"  Hinweis: Musikdatei {musik} fehlt, es wird ohne Musik geschnitten."); musik = None
    if stimme and not stimme.exists():
        sys.exit(f"Stimme fehlt: {stimme}. Zuerst stimme.py laufen lassen.")
    norm = "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.89"
    fertig = []

    def mux(wav, ziel):
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", stumm, "-i", wav, "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{TOTAL:.3f}", ziel])
        fertig.append(ziel)

    if not stimme and not musik:
        ziel = OUT.with_name(OUT.name + ".mp4"); os.replace(stumm, ziel); fertig.append(ziel)
    else:
        tmp = OV / "_ton.wav"; pad = f"apad=whole_dur={TOTAL:.3f},aformat=channel_layouts=stereo"
        if stimme:
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", stimme, "-af", f"{pad},{norm}",
                 "-t", f"{TOTAL:.3f}", "-ar", "48000", tmp])
            mux(tmp, OUT.with_name(OUT.name + ("_nur_stimme.mp4" if musik else ".mp4")))
        if musik:
            peg = cfg.get("musik_pegel", 0.5)
            if stimme:
                # Die Stimme steuert einen Kompressor auf der Musik: Unter Sprache wird die Musik leiser
                af = (f"[0:a]{pad},asplit=2[vo][key];[1:a]volume={peg},afade=t=out:st={TOTAL - 2.5:.3f}:d=2.5[m];"
                      f"[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=700[md];"
                      f"[vo][md]amix=inputs=2:normalize=0,{norm}[out]")
                run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", stimme, "-stream_loop", "-1", "-i", musik,
                     "-filter_complex", af, "-map", "[out]", "-t", f"{TOTAL:.3f}", "-ar", "48000", tmp])
                mux(tmp, OUT.with_name(OUT.name + "_mit_musik.mp4"))
            else:
                run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stream_loop", "-1", "-i", musik, "-af",
                     f"afade=t=out:st={TOTAL - 2.5:.3f}:d=2.5,{norm}", "-t", f"{TOTAL:.3f}", "-ar", "48000", tmp])
                mux(tmp, OUT.with_name(OUT.name + ".mp4"))
        os.remove(stumm); os.remove(tmp)
    for z in fertig:
        print("OK", z)


if __name__ == "__main__":
    main()
