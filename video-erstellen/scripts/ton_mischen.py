#!/usr/bin/env python3
"""Sprecherstimme und Musikbett zu einer Tonspur mischen. Die Musik wird unter der Stimme automatisch leiser.

  python3 ton_mischen.py <voice.wav> <musik.wav> <ausgabe.wav> [--pegel 0.5] [--laenge 62.5]

--laenge: Gesamtlänge des Videos in Sekunden (Stimme plus Standzeit des Schlussbilds). Ohne Angabe
Länge der Stimme plus 2.2 s. Ist die Musik kürzer, wird sie wiederholt. Ergebnis: 48 kHz Stereo, -16 LUFS.
Immer auch eine Fassung nur mit Stimme abgeben: Ob die Musik gefällt, entscheidet der Mensch.
"""
import argparse, re, subprocess, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("stimme"); ap.add_argument("musik"); ap.add_argument("ausgabe")
ap.add_argument("--pegel", type=float, default=0.5)
ap.add_argument("--laenge", type=float)
a = ap.parse_args()
T = a.laenge
if not T:
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.stimme],
                       capture_output=True, text=True).stdout.strip()
    T = float(d) + 2.2
af = (f"[0:a]apad=whole_dur={T:.3f},aformat=channel_layouts=stereo,asplit=2[vo][key];"
      f"[1:a]volume={a.pegel},afade=t=out:st={T - 2.5:.3f}:d=2.5[m];"
      f"[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=700[md];"
      f"[vo][md]amix=inputs=2:normalize=0[out]")
roh = a.ausgabe + ".roh.wav"
r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.stimme, "-stream_loop", "-1", "-i", a.musik,
                    "-filter_complex", af, "-map", "[out]", "-t", f"{T:.3f}", "-ar", "48000", "-c:a", "pcm_f32le", roh],
                   capture_output=True, text=True)
if r.returncode != 0:
    sys.exit("ffmpeg-Fehler:\n" + r.stderr[-1200:])
# Feste Verstärkung auf -16 LUFS statt loudnorm in einem Durchgang: Diese Regelung hebt leise Stellen an
# und drückt so den Anfang hoch. Der Begrenzer fängt nur die Spitzen ab.
m = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", roh, "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True)
pegel = float(re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", m.stderr, re.M)[-1])
r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", roh, "-af",
                    f"volume={-16 - pegel:.2f}dB,aresample=192000,alimiter=limit=0.79:level=0:attack=5:release=100,aresample=48000",
                    "-ar", "48000", "-c:a", "pcm_s16le", a.ausgabe], capture_output=True, text=True)
subprocess.run(["rm", "-f", roh])
if r.returncode != 0:
    sys.exit("ffmpeg-Fehler:\n" + r.stderr[-1200:])
print(f"OK {a.ausgabe} ({T:.1f} s)")
