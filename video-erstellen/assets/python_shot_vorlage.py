#!/usr/bin/env python3
"""Vorlage für den Python-Weg: Grafik-Shots mit matplotlib als Bildfolge, eingebettet in die HTML-Szenen.

Geeignet für Daten, die sich aufbauen (Kurven, Balken, Karten), mathematische Zusammenhänge und einen
gezeichneten Skizzenlook. Text, Titel und Schlussbild bleiben in der HTML-Seite, dort sind sie schärfer.
In den Projektordner kopieren (python/shots.py) und anpassen.

  python3 python/shots.py --timeline build/timeline.json --out frames                 alle Shots
  python3 python/shots.py --timeline build/timeline.json --out frames --shot kurve    nur ein Shot
  python3 python/shots.py --timeline build/timeline.json --out build/stills --shot kurve --still 1.0 3.5
                          (Standbilder, Sekunden innerhalb des Shots)

Ergebnis: frames/<shot>/<shot>_0001.png ... mit durchsichtigem Hintergrund (TRANSPARENT), in der Szene
abgespielt mit folge($('x_film'),'frames/<shot>/<shot>_%04d.png',t,FPS). FPS hier und --fps beim
Video-Render müssen gleich sein.

Grundregel wie überall: Jedes Bild ist eine reine Funktion der Zeit. Jede Shot-Funktion zeichnet das ganze
Bild aus t neu, ohne Zustand aus dem vorherigen Bild. Kein Zufall ohne festen Startwert.
"""
import argparse, json, logging, os, sys
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # keine Warnungen zu fehlenden Skizzenschriften

ap = argparse.ArgumentParser()
ap.add_argument("--timeline", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--shot", default="")
ap.add_argument("--still", type=float, nargs="*")
ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
args = ap.parse_args()

FPS = 30                 # gleiche Bildrate wie render_html.mjs --fps
XF, HOLD = 0.45, 2.2     # Überblendung der HTML-Szenen und Standzeit am Schluss, wie in render_html.mjs
W, H = 1920, 1080        # Bühne. Hochformat: 1080, 1920
TRANSPARENT = True       # Hintergrund kommt aus der HTML-Szene, Text darüber bleibt scharf
STIL = "skizze"          # "skizze": gezeichnete Linien (plt.xkcd), "sauber": klare Infografik

FARBE = {"ink": "#1B2230", "mute": "#8A93A3", "akzent": "#D9822B", "akzent2": "#2F6DB5"}


def clamp(x): return min(1.0, max(0.0, x))
def ease(x): return 1 - (1 - clamp(x)) ** 3
def eio(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def r(t, a, d=.6): return ease((t - a) / d)          # 0..1 ab Zeit a über Dauer d, wie r() in der HTML-Seite


def neue_figur():
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_alpha(0 if TRANSPARENT else 1)
    return fig


# ---------- Shots: eine Funktion pro Shot, Name = Szenen-id aus script.json ----------
# t = Sekunden seit Shot-Beginn, s[i] = Beginn von Satz i, d[i] = Dauer von Satz i, D = Szenenlänge

JAHRE = np.arange(2018, 2027)
WERTE = np.array([12, 15, 21, 26, 34, 41, 52, 61, 74])        # Beispielzahlen: durch belegte Daten ersetzen


def shot_kurve(fig, t, s, d, D):
    """Kurve zeichnet sich im Takt des ersten Satzes, der Endwert erscheint mit dem zweiten."""
    ax = fig.add_axes([.10, .16, .80, .58])                    # oben bleibt Platz für den HTML-Titel
    ax.patch.set_alpha(0)
    for k in ("top", "right"): ax.spines[k].set_visible(False)
    for k in ("left", "bottom"): ax.spines[k].set_color(FARBE["mute"]); ax.spines[k].set_linewidth(3)
    ax.tick_params(colors=FARBE["mute"], labelsize=30, width=3, length=10)
    ax.set_xlim(JAHRE[0] - .3, JAHRE[-1] + .6); ax.set_ylim(0, 85)
    ax.set_xticks(JAHRE[::2]); ax.set_yticks([0, 40, 80])

    p = eio((t - s[0]) / max(d[0], .1))                        # Anteil der gezeichneten Kurve
    xe = JAHRE[0] + p * (JAHRE[-1] - JAHRE[0])                 # bis hierhin ist die Kurve sichtbar
    # Die ganze Kurve wird in jedem Bild gleich gezeichnet und nur aufgedeckt (Clip). Würde man nur das
    # Stück bis xe zeichnen, wackelte der Skizzenstil die Linie bei jedem Bild neu.
    deck = Rectangle((JAHRE[0] - 1, -100), xe - JAHRE[0] + 1, 1000, transform=ax.transData)
    if p > 0:
        fl = ax.fill_between(JAHRE, WERTE, color=FARBE["akzent"], alpha=.12 * p, linewidth=0)
        ln, = ax.plot(JAHRE, WERTE, color=FARBE["akzent"], linewidth=9, solid_capstyle="round")
        fl.set_clip_path(deck); ln.set_clip_path(deck)
        ax.plot(xe, np.interp(xe, JAHRE, WERTE), "o", color=FARBE["akzent"], markersize=22)

    q = r(t, s[1], .5) if len(s) > 1 else 0                   # Endwert mit dem zweiten Satz
    if q > 0:
        ax.annotate(f"{round(WERTE[-1] * q)}", (JAHRE[-1], WERTE[-1]), xytext=(-40, 40), textcoords="offset points",
                    fontsize=72, fontweight="bold", color=FARBE["ink"], alpha=q, ha="right")


SHOTS = {"kurve": shot_kurve}


# ---------- ab hier nichts anpassen ----------

def laengen():
    sz = json.load(open(args.timeline, encoding="utf8"))["scenes"]
    out = {}
    for i, sc in enumerate(sz):
        ende = sz[i + 1]["start"] + XF if i + 1 < len(sz) else sc["end"] + HOLD
        out[sc["id"]] = dict(n=round((ende - sc["start"]) * FPS), s=sc["s"], d=sc["d"], D=sc["end"] - sc["start"])
    return out


def zeichne(job):
    sid, nr, t, info, pfad = job
    style = plt.xkcd(scale=1.2, length=120, randomness=2) if STIL == "skizze" else plt.rc_context()
    with style:
        if STIL == "skizze":
            plt.rcParams["path.effects"] = []                 # kein weisser Rand um Linien, der auf Dunkel stört
            plt.rcParams["font.family"] = ["Avenir Next", "Helvetica Neue", "DejaVu Sans"]
        fig = neue_figur()
        SHOTS[sid](fig, t, info["s"], info["d"], info["D"])
        fig.savefig(pfad, dpi=100, transparent=TRANSPARENT)
        plt.close(fig)
    return pfad


def main():
    L = laengen()
    wahl = [args.shot] if args.shot else list(SHOTS)
    for sid in wahl:
        if sid not in SHOTS: sys.exit(f"Shot {sid} ist in SHOTS nicht definiert.")
        if sid not in L: sys.exit(f"Shot {sid} gibt es nicht als Szene in {args.timeline}.")
    jobs = []
    for sid in wahl:
        info = L[sid]
        if args.still:
            os.makedirs(args.out, exist_ok=True)
            jobs += [(sid, 0, t, info, os.path.join(args.out, f"{sid}_t{t:05.2f}.png")) for t in args.still]
        else:
            ordner = os.path.join(args.out, sid); os.makedirs(ordner, exist_ok=True)
            for f in os.listdir(ordner):                     # alte Bilder weg, sonst bleibt ein längerer Rest liegen
                if f.endswith(".png"): os.remove(os.path.join(ordner, f))
            jobs += [(sid, k, (k - 1) / FPS, info, os.path.join(ordner, f"{sid}_{k:04d}.png")) for k in range(1, info["n"] + 1)]
    with Pool(args.jobs) as pool:
        for k, p in enumerate(pool.imap(zeichne, jobs, chunksize=4), 1):
            if args.still or k % 60 == 0 or k == len(jobs): print(p if args.still else f"{k}/{len(jobs)} Bilder", flush=True)
    if not args.still:
        for sid in wahl: print(f"{sid}: {L[sid]['n']} Bilder bei {FPS} fps in {os.path.join(args.out, sid)}")


if __name__ == "__main__":
    main()
