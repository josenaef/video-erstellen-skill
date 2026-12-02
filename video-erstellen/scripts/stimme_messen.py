#!/usr/bin/env python3
"""Zeigt je Satz, was man sonst nur hört: Dauer, Lautheit, Pegel an den Satzrändern und die Pause danach.

  python3 stimme_messen.py build/        liest build/voice.wav und build/timeline.json

Lesehilfe: Ein Satzrand lauter als etwa -40 dB kann wie ein Schnalzen klingen (harter Schnitt im Ton).
Ein erster Satz, der lauter ist als der Rest der Szene, schreckt auf. «Pause danach» zeigt, ob verlangte
Pausen wirklich im Ton sind. Ersetzt das Anhören nicht.
"""
import array, json, math, re, subprocess, sys, wave
from pathlib import Path

build = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
ton, tl = build / "voice.wav", json.loads((build / "timeline.json").read_text(encoding="utf8"))
with wave.open(str(ton), "rb") as w:
    R = w.getframerate(); a = array.array("h", w.readframes(w.getnframes()))
db = lambda seg: 20 * math.log10(max(max((abs(v) for v in seg), default=1), 1) / 32768)


def lufs(start, dauer):
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-ss", str(start), "-t", str(dauer), "-i", str(ton),
                        "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"^\s+I:\s+(-?[\d.]+)", r, re.M)
    return float(m[-1]) if m else float("nan")


print(f"{'Szene':<14}{'Satz':>4}{'Dauer':>8}{'LUFS':>8}{'Rand vorn':>11}{'Rand hinten':>13}{'Pause danach':>14}")
for sc in tl["scenes"]:
    for i, (s, d) in enumerate(zip(sc["s"], sc["d"])):
        x = sc["start"] + s; k0, k1 = int(x * R), int((x + d) * R)
        pause = f"{sc['s'][i + 1] - s - d:.2f} s" if i + 1 < len(sc["s"]) else "-"
        v, h = db(a[k0:k0 + R // 500]), db(a[max(k0, k1 - R // 500):k1])
        marke = "  <- Rand prüfen" if max(v, h) > -40 else ""
        print(f"{sc['id']:<14}{i + 1:>4}{d:>7.2f}s{lufs(x, d):>8.1f}{v:>9.1f}dB{h:>11.1f}dB{pause:>14}{marke}")
