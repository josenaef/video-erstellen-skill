#!/usr/bin/env python3
"""Sprecherstimme, Zeitachse und Untertitel aus einem Sprechertext erzeugen.

Die Stimme entsteht zuerst, das Bild richtet sich danach: Jede Szene dauert so lange,
wie ihr Text gesprochen wird. Beide Wege (HTML und Blender) lesen dieselbe Zeitachse.

  python3 stimme.py script.json build/                    Stimme, timeline.json/.js, Untertitel
  python3 stimme.py script.json build/ --voice "Anna (Premium)" --speed 1.05 --name Mein_Video
  python3 stimme.py --stimmen                             verfügbare deutsche Stimmen auflisten
  python3 stimme.py --proben "Satz eins" "Satz zwei" --out proben/ --voices "Petra (Premium),Anna (Premium)"

script.json: Liste von Szenen
  [{"id": "problem", "sentences": ["Sichtbarer Satz.", "..."], "say": ["So gesprochen.", "..."]}]
  "sentences" steht in den Untertiteln. "say" ist optional und ersetzt nur die Aussprache
  (gleiche Anzahl Einträge), z. B. "gehlfrei" für "gelfrei" oder "Flow Frame" für "flowframe".
  "pause" (optional, Sekunden) verlängert nur diese Szene nach dem letzten Satz, wenn das Bild Zeit braucht.
  Die id darf nur Kleinbuchstaben, Ziffern und Unterstrich enthalten und beginnt mit einem Buchstaben:
  Sie wird HTML-id, Funktionsname und Dateiname.

Engines:
  say   macOS-Stimmen, läuft ohne Internet und ohne Installation (Standard).
  edge  Microsoft-Stimmen über das Paket edge-tts. Klingt natürlicher und kennt Schweizer
        Stimmen (de-CH-LeniNeural, de-CH-JanNeural), schickt den Text aber an einen Onlinedienst.

Ausgabe im Zielordner: voice.wav (48 kHz, -16 LUFS), timeline.json, timeline.js (window.TL=...),
<name>.srt, satz_<szene>_<n>.wav. Zeiten in Sekunden:
  scenes[i] = {id, start, end, s: [Satzbeginn relativ zur Szene], d: [Satzdauer]}
"""
import argparse, json, re, shutil, subprocess, sys, time, wave
from pathlib import Path

RATE = 48000
SAY_PREF = ["Petra (Premium)", "Anna (Premium)", "Petra (Enhanced)", "Anna (Enhanced)", "Anna"]
EDGE_DEFAULT = "de-DE-SeraphinaMultilingualNeural"


def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Fehler bei: {' '.join(str(x) for x in a[:3])} ...\n{r.stderr.strip()[-800:]}")
    return r.stdout


def say_voices(lang="de"):
    out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines():
        m = re.match(r"^(.*?)\s+([a-z]{2}_[A-Z]{2})\s+#", line)
        if m and m.group(2).startswith(lang):
            res.append((m.group(1).strip(), m.group(2)))
    return res


def pick_say_voice(lang="de"):
    names = [n for n, _ in say_voices(lang)]
    for v in SAY_PREF:
        if v in names:
            return v
    if not names:
        sys.exit("Keine deutsche macOS-Stimme gefunden. Systemeinstellungen > Bedienungshilfen > "
                 "Gesprochene Inhalte > Systemstimme > Stimmen verwalten, dort eine Premium-Stimme laden.")
    return names[0]


def to_wav(src, dst):
    """48 kHz mono, Stille am Anfang und Ende abgeschnitten, damit die Satzdauer stimmt."""
    trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02"
    run("ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"{trim},areverse,{trim},areverse",
        "-ar", RATE, "-ac", 1, "-c:a", "pcm_s16le", dst)


def synth(text, dst, engine, voice, speed):
    tmp = Path(dst).with_suffix(".tmp")
    if engine == "say":
        src = tmp.with_suffix(".aiff")
        # Die macOS-Sprachausgabe bleibt gelegentlich ohne Fehlermeldung hängen: Zeitgrenze und neuer Versuch
        for n in range(3):
            try:
                r = subprocess.run(["say", "-v", voice, "-r", str(round(170 * speed)), "-o", str(src), "--", text],
                                   capture_output=True, text=True, timeout=30 + len(text) // 4)
                if r.returncode == 0 and src.exists() and src.stat().st_size > 4000:
                    break
                print("  say meldet:", r.stderr.strip()[:200])
            except subprocess.TimeoutExpired:
                print(f"  say antwortet nicht, Versuch {n + 2} von 3")
            time.sleep(1 + n)
        else:
            sys.exit(f"Die macOS-Sprachausgabe liefert nichts für: {text[:50]}. Stimme «{voice}» installiert? "
                     "Sonst kurz warten und erneut starten.")
    else:
        try:
            import edge_tts
        except ImportError:
            sys.exit("Das Paket edge-tts ist nicht installiert. Entweder --engine say verwenden oder nach "
                     "Rückfrage beim Nutzer installieren: python3 -m pip install edge-tts")
        import asyncio
        src = tmp.with_suffix(".mp3")
        for n in range(5):   # der Dienst antwortet gelegentlich leer
            try:
                asyncio.run(edge_tts.Communicate(text, voice, rate=f"{round((speed - 1) * 100):+d}%").save(str(src)))
                if src.exists() and src.stat().st_size > 800:
                    break
            except Exception as e:
                print("  erneuter Versuch:", e)
            time.sleep(2 + 2 * n)
        else:
            sys.exit(f"Keine Sprachausgabe erhalten für: {text[:50]}. Netz vorhanden? Stimme «{voice}» noch im Angebot? "
                     "Liste mit --stimmen prüfen.")
    to_wav(src, dst)
    Path(src).unlink(missing_ok=True)


def read_pcm(p):
    with wave.open(str(p), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 1, 2), p
        return w.readframes(w.getnframes())


def silence(sec):
    return b"\x00\x00" * round(sec * RATE)


def stamp(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def chunks(text, limit=84):
    """Lange Sätze für die Untertitel an Satzzeichen teilen."""
    parts, cur = [], ""
    for piece in re.split(r"(?<=[,:;])\s", text):
        if cur and len(cur) + len(piece) + 1 > limit:
            parts.append(cur); cur = piece
        else:
            cur = f"{cur} {piece}".strip()
    return parts + [cur]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("build", nargs="?")
    ap.add_argument("--engine", choices=["say", "edge"], default="say")
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--name", default="video")
    ap.add_argument("--lead", type=float, default=0.45, help="Luft vor dem ersten Satz jeder Szene")
    ap.add_argument("--tail", type=float, default=0.40, help="Luft nach dem letzten Satz jeder Szene")
    ap.add_argument("--gap", type=float, default=0.30, help="Pause zwischen zwei Sätzen")
    ap.add_argument("--stimmen", action="store_true")
    ap.add_argument("--proben", nargs="+", metavar="TEXT")
    ap.add_argument("--voices", help="kommagetrennte Stimmen für --proben")
    ap.add_argument("--out", help="Ordner für --proben")
    a = ap.parse_args()

    if a.stimmen:
        print("macOS (say):")
        for n, loc in say_voices():
            print(f"  {n}  [{loc}]")
        try:
            import asyncio, edge_tts
            liste = asyncio.run(edge_tts.list_voices())
            print("edge-tts (Onlinedienst, aktuelle Liste):")
            for v in sorted((v for v in liste if v["Locale"].startswith("de-")), key=lambda v: v["ShortName"]):
                print(f"  {v['ShortName']}  [{v['Locale']}, {'Frau' if v['Gender'] == 'Female' else 'Mann'}]")
            print("  Ohne Eintrag in der Liste, im Test aber verfügbar: de-DE-SeraphinaMultilingualNeural, "
                  "de-DE-FlorianMultilingualNeural")
        except ImportError:
            print("edge-tts: Paket nicht installiert (optional, Onlinestimmen, auch schweizerisch).")
        except Exception as e:
            print("edge-tts: Liste nicht abrufbar (kein Netz?):", e)
        return

    voice = a.voice or (pick_say_voice() if a.engine == "say" else EDGE_DEFAULT)

    if a.proben:
        out = Path(a.out or "stimmproben"); out.mkdir(parents=True, exist_ok=True)
        voices = [v.strip() for v in a.voices.split(",")] if a.voices else [voice]
        liste = []
        for vi, v in enumerate(voices):
            for ti, text in enumerate(a.proben):
                safe = re.sub(r"[^A-Za-z0-9]+", "_", v).strip("_")
                wav = out / f"probe_{vi + 1}_{safe}_{ti + 1}.wav"
                synth(text, wav, a.engine, v, a.speed)
                m4a = wav.with_suffix(".m4a")
                run("ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", RATE,
                    "-c:a", "aac", "-b:a", "160k", m4a)
                wav.unlink()
                print(f"{m4a}  |  {v}  |  {text}")
                liste.append(f"{m4a.name}\n  Stimme: {v}\n  Text:   {text}\n")
        (out / "liste.txt").write_text("\n".join(liste), encoding="utf8")     # Übersicht für den Menschen, der anhört
        return

    if not a.script or not a.build:
        ap.error("script.json und Zielordner angeben (oder --stimmen / --proben)")
    script = json.loads(Path(a.script).read_text(encoding="utf8"))
    build = Path(a.build); build.mkdir(parents=True, exist_ok=True)
    ids = [sc["id"] for sc in script]
    assert len(ids) == len(set(ids)), "Jede Szene braucht eine eindeutige id"
    for i_ in ids:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", i_):
            sys.exit(f"Ungültige Szenen-id '{i_}': nur Kleinbuchstaben, Ziffern, Unterstrich, Beginn mit Buchstabe.")

    t, pcm, scenes, cues = 0.0, [], [], []
    for sc in script:
        spoken = sc.get("say", sc["sentences"])
        assert len(spoken) == len(sc["sentences"]), f"{sc['id']}: 'say' braucht gleich viele Einträge wie 'sentences'"
        pcm.append(silence(a.lead)); pos = a.lead
        s, d = [], []
        for i, (text, shown) in enumerate(zip(spoken, sc["sentences"])):
            wav = build / f"satz_{sc['id']}_{i + 1}.wav"
            synth(text, wav, a.engine, voice, a.speed)
            data = read_pcm(wav); dur = len(data) / 2 / RATE
            if i:
                pcm.append(silence(a.gap)); pos += a.gap
            s.append(round(pos, 3)); d.append(round(dur, 3))
            parts = chunks(shown); total = sum(len(p) for p in parts); c0 = t + pos
            for p in parts:
                c1 = c0 + dur * len(p) / total
                cues.append([c0, c1, p]); c0 = c1
            pcm.append(data); pos += dur
        ende = a.tail + float(sc.get("pause", 0))
        pcm.append(silence(ende)); pos += ende
        scenes.append({"id": sc["id"], "start": round(t, 3), "end": round(t + pos, 3), "s": s, "d": d})
        t += pos

    raw = build / "voice_roh.wav"
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(pcm))
    run("ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", RATE, "-ac", 1, "-c:a", "pcm_s16le", build / "voice.wav")
    raw.unlink()

    tl = {"total": round(t, 3), "engine": a.engine, "voice": voice, "speed": a.speed, "scenes": scenes}
    (build / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf8")
    (build / "timeline.js").write_text("window.TL=" + json.dumps(tl, ensure_ascii=False) + ";\n", encoding="utf8")
    srt = [f"{i + 1}\n{stamp(c0)} --> {stamp(min(c1, cues[i + 1][0]) if i + 1 < len(cues) else c1)}\n{p}\n"
           for i, (c0, c1, p) in enumerate(cues)]
    (build / f"{a.name}.srt").write_text("\n".join(srt), encoding="utf8")
    print(f"Stimme: {voice} ({a.engine}), Gesamtlänge {t:.1f} s")
    for s_ in scenes:
        print(f"  {s_['id']:<16} {s_['start']:7.2f} bis {s_['end']:7.2f} s  ({s_['end'] - s_['start']:.1f} s, {len(s_['s'])} Sätze)")
    print(f"Dateien in {build}: voice.wav, timeline.json, timeline.js, {a.name}.srt")


if __name__ == "__main__":
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg fehlt.")
    main()
