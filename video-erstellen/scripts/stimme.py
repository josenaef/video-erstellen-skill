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
  "speed" (optional) setzt das Tempo nur dieser Szene, z. B. 0.85 für einen ruhigen Schluss.
  "gap" (optional, Sekunden) setzt die Pause zwischen den Sätzen nur dieser Szene, als Zahl
  oder als Liste mit einer Pause je Übergang, z. B. [0.5, 0.5, 0.9] für länger werdende Pausen.
  Wer eine Pause mitten im Satz will, teilt den Satz in zwei Einträge.
  "lead" (optional, Sekunden) setzt die Stille vor dem ersten Satz nur dieser Szene, z. B. 1.2 für einen
  ruhigen Einstieg, bei dem das Bild zuerst steht.
  "gain" (optional, dB) macht die Sätze dieser Szene leiser (negativ) oder lauter, als Zahl oder als
  Liste mit einem Wert je Satz, z. B. [-4, 0] für einen ersten Satz, der sonst aufschreckt. Die Lautheit
  der Satzdateien misst: ffmpeg -i build/satz_x_1.wav -af ebur128 -f null -
  Jeder Satz wird zuerst auf dieselbe Lautheit gebracht, "gain" verschiebt ihn davon aus. Mit ElevenLabs zusätzlich "stability" (0 lebhaft bis 1 gleichmässig)
  nur für diese Szene.

  "regie" (optional, nur ElevenLabs mit eleven_v4 oder eleven_v3): gleich viele Einträge wie "sentences",
  mit Regieanweisungen in eckigen Klammern, GROSSBUCHSTABEN für Betonung und "…" für Pausen, z. B.
  "[calm, warm] Ideen als Theorie fassen …". Die Szene wird dann am Stück gesprochen und anhand der
  Zeitmarken in Sätze geteilt; die Lautheit wird je Szene statt je Satz angeglichen, damit die Betonung
  bleibt. Die Untertitel kommen weiter aus "sentences". Gesprochen wird der Text aus "regie": Zahlen und
  heikle Wörter dort so schreiben, wie sie gesprochen werden. "speed" wirkt nicht, "say" dient nur noch
  als Vergleichstext. Weicht der Wortlaut der Regie vom Sprechertext ab oder enthält sie Ziffern, bricht
  das Skript ab, bevor etwas gesprochen wird. Wie man Regie schreibt: references/stimme-und-ton.md.

Vor dem Sprechen prüfen: --pruefen liest nur script.json, meldet Fehler und nennt Sätze, Wörter und
  Zeichen (bei Onlinediensten die Kosten). Es wird nichts gesprochen und nichts geschrieben.

Hörprobe vor dem ganzen Lauf: --hoerprobe einstieg,schluss spricht nur diese Szenen und legt
  build/hoerprobe.m4a ab. Nach der Freigabe spricht --behalten einstieg,schluss alle übrigen Szenen und
  übernimmt die freigegebenen Aufnahmen unverändert (jeder neue Lauf klingt etwas anders).

Nur einzelne Szenen oder Sätze neu sprechen: --nur schluss,ki erzeugt nur diese Szenen neu
  (--nur was:2,was:3 nur die Sätze 2 und 3 der Szene was) und übernimmt
  für alle anderen die vorhandenen build/satz_<id>_<n>.wav. So bleibt eine abgenommene Aufnahme
  gleich, und bei Onlinediensten wird nur der geänderte Text verrechnet. --nur keine setzt nur neu
  zusammen (etwa nach einer Änderung an pause, gap, lead oder gain) und spricht nichts neu.
  Die id darf nur Kleinbuchstaben, Ziffern und Unterstrich enthalten und beginnt mit einem Buchstaben:
  Sie wird HTML-id, Funktionsname und Dateiname.

Engines:
  say   macOS-Stimmen, läuft ohne Internet und ohne Installation (Standard).
  edge  Microsoft-Stimmen über das Paket edge-tts. Klingt natürlicher und kennt Schweizer
        Stimmen (de-CH-LeniNeural, de-CH-JanNeural), schickt den Text aber an einen Onlinedienst.
  elevenlabs  ElevenLabs über die API, die natürlichsten Stimmen, auch geklonte eigene Stimmen.
        Braucht ein Konto und einen API-Schlüssel in ~/.config/elevenlabs/api_key (eine Zeile,
        chmod 600) oder in der Umgebungsvariable ELEVENLABS_API_KEY. --voice ist die Voice-ID
        oder der Name einer Stimme im Konto, --model wählt das Modell. Standard ist eleven_v4: Es versteht
        Regieanweisungen (Feld "regie"), kennt aber kein Tempo. eleven_multilingual_v2 kennt --speed und
        spricht Satz für Satz, wobei jeder Satz den davor und danach kennt.
        Der Ton kommt verlustfrei als PCM 48 kHz; erlaubt das Abo das nicht, als MP3 128 kbit/s.

Ausgabe im Zielordner: voice.wav (48 kHz, -16 LUFS), timeline.json, timeline.js (window.TL=...),
<name>.srt, satz_<szene>_<n>.wav. Zeiten in Sekunden:
  scenes[i] = {id, start, end, s: [Satzbeginn relativ zur Szene], d: [Satzdauer]}
"""
import argparse, array, json, math, re, shutil, subprocess, sys, time, wave
from pathlib import Path

RATE = 48000
SAY_PREF = ["Petra (Premium)", "Anna (Premium)", "Petra (Enhanced)", "Anna (Enhanced)", "Anna"]
EDGE_DEFAULT = "de-DE-SeraphinaMultilingualNeural"
EL_MODEL = "eleven_v4"           # versteht Regieanweisungen; eleven_multilingual_v2 kennt dafür Tempo (--speed)
EL_REGIE = ("eleven_v3", "eleven_v4")
EL_KEYFILE = Path.home() / ".config" / "elevenlabs" / "api_key"


def el_key():
    import os
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k and EL_KEYFILE.exists():
        k = EL_KEYFILE.read_text(encoding="utf8").strip()
    if not k:
        sys.exit(f"Kein ElevenLabs-Schlüssel gefunden. Den Schlüssel in {EL_KEYFILE} ablegen (eine Zeile, chmod 600) "
                 "oder ELEVENLABS_API_KEY setzen. Den Schlüssel nie in den Chat kopieren.")
    return k


def el_request(path, body=None, query=""):
    import urllib.request, urllib.error
    url = f"https://api.elevenlabs.io{path}{query}"
    data = json.dumps(body).encode("utf8") if body is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if body is not None else "GET",
                                 headers={"xi-api-key": el_key(), "Content-Type": "application/json",
                                          "Accept": "audio/mpeg" if body is not None else "application/json"})
    try:
        import ssl
        try:
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except ImportError:   # python.org-Python ohne Zertifikate: die des Systems nehmen
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem" if Path("/etc/ssl/cert.pem").exists() else None)
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        info = e.read().decode("utf8", "replace")[:400]
        raise RuntimeError(f"ElevenLabs meldet {e.code}: {info}")


def el_voices():
    return json.loads(el_request("/v1/voices"))["voices"]


def el_voice_id(voice):
    """Voice-ID direkt oder Name einer Stimme im Konto."""
    if re.fullmatch(r"[A-Za-z0-9]{20}", voice or ""):
        return voice
    for v in el_voices():
        if v["name"].lower() == (voice or "").lower() or v["name"].lower().startswith((voice or "").lower() + " "):
            return v["voice_id"]
    sys.exit(f"ElevenLabs-Stimme «{voice}» nicht im Konto. Liste mit --engine elevenlabs --stimmen.")


EL_OPTS = {"model": EL_MODEL, "stability": 0.5, "similarity": 0.75, "style": 0.0}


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


def synth(text, dst, engine, voice, speed, before="", after=""):
    tmp = Path(dst).with_suffix(".tmp")
    if engine == "elevenlabs":
        body = {"text": text, "model_id": EL_OPTS["model"],
                "voice_settings": {"stability": EL_OPTS["stability"], "similarity_boost": EL_OPTS["similarity"]}}
        if EL_OPTS["model"] not in EL_REGIE:              # die älteren Modelle kennen Tempo, Stil und Nachbarsätze
            body["voice_settings"].update(style=EL_OPTS["style"], use_speaker_boost=True, speed=max(0.7, min(1.2, speed)))
            if before:
                body["previous_text"] = before
            if after:
                body["next_text"] = after
        # Verlustfrei als PCM 48 kHz (ohne MP3-Verluste und ohne Umrechnung der Abtastrate). Erlaubt das
        # Abo das Format nicht, einmal auf MP3 128 kbit/s wechseln.
        for n in range(4):
            fmt = EL_OPTS.get("format", "pcm_48000")
            try:
                daten = el_request(f"/v1/text-to-speech/{el_voice_id(voice)}", body, f"?output_format={fmt}")
                if fmt.startswith("pcm_"):
                    roh = tmp.with_suffix(".pcm"); roh.write_bytes(daten); src = tmp.with_name(tmp.stem + "_pcm.wav")
                    run("ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", fmt.split("_")[1], "-ac", 1, "-i", roh, src)
                    roh.unlink()
                else:
                    src = tmp.with_suffix(".mp3"); src.write_bytes(daten)
                if src.stat().st_size > 800:
                    break
            except RuntimeError as e:
                if "subscription_required" in str(e) and fmt != "mp3_44100_128":
                    print(f"  Format {fmt} im Abo nicht verfügbar, weiter mit MP3 128 kbit/s")
                    EL_OPTS["format"] = "mp3_44100_128"; continue
                if " 401" in str(e) or " 402" in str(e) or " 403" in str(e) or " 422" in str(e):
                    sys.exit(str(e))
                print("  erneuter Versuch:", e)
            time.sleep(2 + 2 * n)
        else:
            sys.exit(f"Keine Sprachausgabe von ElevenLabs für: {text[:50]}")
    elif engine == "say":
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


SATZ_LUFS = -23.0   # Zwischenstufe: alle Sätze gleich laut, das Ganze danach auf -16 LUFS


def synth_stueck(texte, wavs, voice):
    """Eine Szene mit Regieanweisungen am Stück sprechen und an der leisesten Stelle zwischen den Sätzen teilen."""
    import base64
    text, start = "", []
    for tx in texte:
        text += " " if text else ""
        start.append(len(text)); text += tx
    body = {"text": text, "model_id": EL_OPTS["model"],
            "voice_settings": {"stability": EL_OPTS["stability"], "similarity_boost": EL_OPTS["similarity"]}}
    fmt = EL_OPTS.get("format", "pcm_48000")
    try:
        r = json.loads(el_request(f"/v1/text-to-speech/{el_voice_id(voice)}/with-timestamps", body, f"?output_format={fmt}"))
    except RuntimeError as e:
        if "subscription_required" not in str(e) or fmt == "mp3_44100_128":
            sys.exit(str(e))
        print(f"  Format {fmt} im Abo nicht verfügbar, weiter mit MP3 128 kbit/s")
        fmt = EL_OPTS["format"] = "mp3_44100_128"
        r = json.loads(el_request(f"/v1/text-to-speech/{el_voice_id(voice)}/with-timestamps", body, f"?output_format={fmt}"))
    al = r["alignment"]
    if "".join(al["characters"]) != text:
        sys.exit("Zeitmarken passen nicht zum Text, Szene bitte satzweise sprechen: " + text[:60])
    ton = base64.b64decode(r["audio_base64"])
    if not fmt.startswith("pcm_"):
        ton = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "pipe:1"],
                             input=ton, capture_output=True, check=True).stdout
    arr = array.array("h", ton)
    ta, te = al["character_start_times_seconds"], al["character_end_times_seconds"]
    gesprochen = []                                       # Zeichen ausserhalb der Klammern, nur Buchstaben und Ziffern
    tief = 0
    for i, c in enumerate(text):
        tief += c == "["
        if not tief and c.isalnum():
            gesprochen.append(i)
        tief -= c == "]"
    schnitte = [0]
    for k in start[1:]:
        von = te[max(i for i in gesprochen if i < k)]; bis = ta[min(i for i in gesprochen if i >= k)]
        schnitte.append(leiseste_stelle(arr, von, bis))
    schnitte.append(len(arr))
    for wav, a0, a1 in zip(wavs, schnitte, schnitte[1:]):
        roh = Path(wav).with_name(Path(wav).stem + "_stueck.wav")
        with wave.open(str(roh), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(arr[a0:a1].tobytes())
        to_wav(roh, wav); roh.unlink()


def leiseste_stelle(arr, von, bis, fenster=0.02):
    """Index der leisesten 20 ms zwischen zwei Zeitpunkten, bei Gleichstand möglichst in der Mitte."""
    f = int(fenster * RATE); a0, a1 = int(von * RATE), int(bis * RATE)
    if a1 - a0 <= f:
        return (a0 + a1) // 2
    mitte = (a0 + a1 - f) / 2
    kand = range(a0, a1 - f, f // 4)
    return min(kand, key=lambda k: (round(math.log10(1 + sum(x * x for x in arr[k:k + f]) / f), 1), abs(k - mitte))) + f // 2


def woerter(text):
    """Nur die gesprochenen Wörter, klein geschrieben: zum Vergleich von Regie und Sprechertext."""
    return re.findall(r"\w+", text.lower())


def lautheit(src, vorfilter=""):
    """Integrierte Lautheit in LUFS (EBU R128)."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", str(src), "-af",
                        (vorfilter + "," if vorfilter else "") + "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    werte = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", r.stderr, re.M)
    if not werte:
        sys.exit(f"Lautheit von {src} nicht messbar:\n{r.stderr[-600:]}")
    return float(werte[-1])


# Endbearbeitung der Stimme wie im Rundfunk: Tiefen unter 80 Hz weg, sanfter Kompressor (ab -24 dBFS,
# 3:1, weiche Kennlinie), dann feste Verstärkung auf -16 LUFS. Der Begrenzer fängt nur noch seltene Spitzen
# um wenige dB ab. Keine Regelung über die Zeit (loudnorm in einem Durchgang hebt den Anfang an), kein
# harter, schneller Begrenzer (verzerrt Plosivlaute hörbar).
KETTE = "highpass=f=80,acompressor=threshold=0.063:ratio=3:attack=8:release=200:knee=6"
# Vierfache Abtastrate, damit der Begrenzer auch Spitzen zwischen den Abtastwerten (True Peak) erfasst
BEGRENZER = "aresample=192000,alimiter=limit=0.79:level=0:attack=5:release=100,aresample=48000"


def endbearbeitung(src, dst, ziel=-16.0):
    pegel = lautheit(src, KETTE)
    run("ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"{KETTE},volume={ziel - pegel:.2f}dB,{BEGRENZER}",
        "-ar", RATE, "-ac", 1, "-c:a", "pcm_s16le", dst)


def weich(data, faktor=1.0, ein=0.010, aus=0.040):
    """Pegel anpassen und den Satz weich ein- und ausblenden (Kosinus, 10 ms und 40 ms). Sprachdienste
    liefern Sätze oft mit hartem Ende; der Sprung auf Stille klingt wie ein Schnalzen oder Klicken."""
    arr = array.array("h", data); n = len(arr)
    ne, na = min(int(ein * RATE), n // 4), min(int(aus * RATE), n // 4)
    def g(k):
        h = 1.0
        if k < ne:
            h = 0.5 - 0.5 * math.cos(math.pi * k / ne)
        if k >= n - na:
            h *= 0.5 - 0.5 * math.cos(math.pi * (n - 1 - k) / na)
        return h
    return array.array("h", (max(-32768, min(32767, round(x * faktor * g(k)))) for k, x in enumerate(arr))).tobytes()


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
    ap.add_argument("--engine", choices=["say", "edge", "elevenlabs"], default="say")
    ap.add_argument("--model", default=EL_MODEL, help="ElevenLabs-Modell (Standard eleven_v4, mit Regieanweisungen)")
    ap.add_argument("--hoerprobe", metavar="IDS", help="nur diese Szenen sprechen (kommagetrennt) und als "
                    "build/hoerprobe.m4a ablegen, ohne Zeitachse; die Satzdateien bleiben für den späteren Lauf liegen")
    ap.add_argument("--behalten", metavar="IDS", help="Gegenstück zu --nur: diese Szenen aus build/ übernehmen "
                    "(etwa die freigegebene Hörprobe), alle anderen neu sprechen")
    ap.add_argument("--stability", type=float, default=0.5, help="ElevenLabs: 0 lebhaft bis 1 gleichmässig")
    ap.add_argument("--style", type=float, default=0.0, help="ElevenLabs: Ausdruck 0 bis 1")
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--name", default="video")
    ap.add_argument("--lead", type=float, default=0.45, help="Luft vor dem ersten Satz jeder Szene")
    ap.add_argument("--tail", type=float, default=0.40, help="Luft nach dem letzten Satz jeder Szene")
    ap.add_argument("--gap", type=float, help="Pause zwischen zwei Sätzen (Standard 0.30, in Szenen mit Regie 0.45)")
    ap.add_argument("--nur", help="kommagetrennte Szenen-ids (ganze Szene) oder id:n (nur Satz n), die neu gesprochen "
                    "werden; die übrigen Sätze aus build/ übernehmen; 'keine' setzt nur neu zusammen")
    ap.add_argument("--pruefen", action="store_true", help="script.json nur prüfen und Umfang nennen, nichts sprechen")
    ap.add_argument("--modelle", action="store_true", help="ElevenLabs: Modelle des Kontos mit Sprachausgabe auflisten")
    ap.add_argument("--stimmen", action="store_true")
    ap.add_argument("--proben", nargs="+", metavar="TEXT")
    ap.add_argument("--voices", help="kommagetrennte Stimmen für --proben")
    ap.add_argument("--out", help="Ordner für --proben")
    a = ap.parse_args()

    EL_OPTS.update(model=a.model, stability=a.stability, style=a.style)
    if a.modelle:
        print("ElevenLabs, Modelle mit Sprachausgabe (Modell | Deutsch | Feld regie vom Skript unterstützt):")
        for m in json.loads(el_request("/v1/models")):
            if m.get("can_do_text_to_speech"):
                de = any(l.get("language_id") == "de" for l in m.get("languages", []))
                print(f"  {m['model_id']} | {'ja' if de else 'nein'} | {'ja' if m['model_id'] in EL_REGIE else 'nein'}")
        return
    if a.stimmen and a.engine == "elevenlabs":
        print("ElevenLabs, Stimmen im Konto (Name | Voice-ID | Merkmale):")
        for v in sorted(el_voices(), key=lambda v: v["name"]):
            lab = v.get("labels") or {}
            print(f"  {v['name']} | {v['voice_id']} | {v.get('category', '')}, "
                  f"{', '.join(str(x) for x in lab.values() if x)}")
        return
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

    if a.engine == "elevenlabs" and not a.voice and not a.voices and not a.pruefen:
        ap.error("Mit --engine elevenlabs eine Stimme angeben (--voice Name oder Voice-ID)")
    voice = a.voice or (pick_say_voice() if a.engine == "say" else EDGE_DEFAULT if a.engine == "edge" else "")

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
                fertig = wav.with_name(wav.stem + "_fertig.wav"); endbearbeitung(wav, fertig)
                run("ffmpeg", "-y", "-v", "error", "-i", fertig, "-c:a", "aac", "-b:a", "192k", m4a)
                wav.unlink(); fertig.unlink()
                print(f"{m4a}  |  {v}  |  {text}")
                liste.append(f"{m4a.name}\n  Stimme: {v}\n  Text:   {text}\n")
        (out / "liste.txt").write_text("\n".join(liste), encoding="utf8")     # Übersicht für den Menschen, der anhört
        return

    if not a.script or not (a.build or a.pruefen):
        ap.error("script.json und Zielordner angeben (oder --stimmen / --proben / --pruefen)")
    script = json.loads(Path(a.script).read_text(encoding="utf8"))
    ids = [sc["id"] for sc in script]
    assert len(ids) == len(set(ids)), "Jede Szene braucht eine eindeutige id"
    for i_ in ids:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", i_):
            sys.exit(f"Ungültige Szenen-id '{i_}': nur Kleinbuchstaben, Ziffern, Unterstrich, Beginn mit Buchstabe.")

    mit_regie = [sc["id"] for sc in script if sc.get("regie")]
    if mit_regie and a.engine == "elevenlabs" and a.model not in EL_REGIE:
        print(f"Hinweis: Das Modell {a.model} versteht keine Regieanweisungen, das Feld 'regie' wird nicht verwendet.")
    if mit_regie and a.engine != "elevenlabs":
        print(f"Hinweis: Die Engine {a.engine} kennt keine Regieanweisungen, das Feld 'regie' wird nicht verwendet.")
    regie_aktiv = a.engine == "elevenlabs" and a.model in EL_REGIE
    fehler = []                         # alles prüfen, bevor der erste Satz gesprochen und verrechnet wird
    for sc in script:
        n = len(sc["sentences"])
        if "say" in sc and len(sc["say"]) != n:
            fehler.append(f"{sc['id']}: 'say' braucht gleich viele Einträge wie 'sentences' ({n})")
        if isinstance(sc.get("gain"), list) and len(sc["gain"]) != n:
            fehler.append(f"{sc['id']}: 'gain' als Liste braucht einen Wert je Satz ({n})")
        if isinstance(sc.get("gap"), list) and len(sc["gap"]) != n - 1:
            fehler.append(f"{sc['id']}: 'gap' als Liste braucht eine Pause je Übergang ({n - 1})")
        if not sc.get("regie") or not regie_aktiv:      # die Regie darf den Wortlaut nicht verändern
            continue
        if len(sc["regie"]) != len(sc["sentences"]):
            fehler.append(f"{sc['id']}: 'regie' braucht gleich viele Einträge wie 'sentences'"); continue
        for i, (rg, soll) in enumerate(zip(sc["regie"], sc.get("say", sc["sentences"]))):
            ohne = re.sub(r"\[[^\]]*\]", " ", rg)
            if woerter(ohne) != woerter(soll):
                fehler.append(f"{sc['id']} Satz {i + 1}: Die Regie spricht einen anderen Wortlaut als der Sprechertext.\n"
                              f"    Regie: {rg}\n    Text:  {soll}")
            if re.search(r"\d", ohne):
                fehler.append(f"{sc['id']} Satz {i + 1}: Ziffern in der Regie. Zahlen ausschreiben, 'say' wirkt hier nicht.")
    if fehler:
        sys.exit("script.json hat Fehler, es wurde nichts gesprochen:\n  " + "\n  ".join(fehler) +
                 "\nWird ein Wort bewusst anders gesprochen als geschrieben, dieselbe Schreibweise auch ins Feld 'say' setzen.")
    if a.pruefen:
        saetze = sum(len(sc["sentences"]) for sc in script)
        wort = sum(len(woerter(" ".join(sc["sentences"]))) for sc in script)
        zeichen = sum(len(" ".join(sc["regie"] if regie_aktiv and sc.get("regie") else sc.get("say", sc["sentences"]))) for sc in script)
        ohne = [sc["id"] for sc in script if not sc.get("regie")]
        print(f"script.json ist in Ordnung: {len(script)} Szenen, {saetze} Sätze, {wort} Wörter, {zeichen} Zeichen an die Stimme.")
        if regie_aktiv and ohne:
            print(f"Ohne Regie: {', '.join(ohne)}. Diese Szenen werden Satz für Satz in neutralem Ton gesprochen.")
        return
    build = Path(a.build); build.mkdir(parents=True, exist_ok=True)
    if a.hoerprobe:
        wahl = [x.strip() for x in a.hoerprobe.split(",")]
        if set(wahl) - set(ids):
            sys.exit(f"--hoerprobe: unbekannte Szenen {', '.join(sorted(set(wahl) - set(ids)))}")
        script = [sc for sc in script if sc["id"] in wahl]; a.nur = None; a.behalten = None
    if a.behalten:
        if a.nur:
            sys.exit("--nur und --behalten schliessen sich aus")
        fest = set(x.strip() for x in a.behalten.split(","))
        if fest - set(ids):
            sys.exit(f"--behalten: unbekannte Szenen {', '.join(sorted(fest - set(ids)))}")
        a.nur = ",".join(i_ for i_ in ids if i_ not in fest) or "keine"
    nur = (set() if a.nur.strip() == "keine" else set(x.strip() for x in a.nur.split(","))) if a.nur else None
    if nur and {x.split(":")[0] for x in nur} - set(ids):
        sys.exit(f"--nur: unbekannte Szenen {', '.join(sorted({x.split(':')[0] for x in nur} - set(ids)))}")
    t, pcm, scenes, cues = 0.0, [], [], []
    for sc in script:
        speed = float(sc.get("speed", a.speed))
        hat_regie = bool(sc.get("regie")) and a.engine == "elevenlabs" and a.model in EL_REGIE
        # Mit Regie wird ruhiger gesprochen, und die natürliche Pause am Satzrand wird weggeschnitten: mehr Luft
        gap = sc.get("gap", a.gap if a.gap is not None else (0.45 if hat_regie else 0.30))
        lead = float(sc.get("lead", a.lead)); g = sc.get("gain", 0)
        gains = [10 ** (float(x) / 20) for x in (g if isinstance(g, list) else [g] * len(sc["sentences"]))]
        assert len(gains) == len(sc["sentences"]), f"{sc['id']}: 'gain' als Liste braucht einen Wert je Satz"
        EL_OPTS["stability"] = float(sc.get("stability", a.stability))
        gaps = [float(g) for g in gap] if isinstance(gap, list) else [float(gap)] * max(0, len(sc["sentences"]) - 1)
        assert len(gaps) == len(sc["sentences"]) - 1, f"{sc['id']}: 'gap' als Liste braucht eine Pause je Übergang ({len(sc['sentences']) - 1})"
        spoken = sc.get("say", sc["sentences"])
        assert len(spoken) == len(sc["sentences"]), f"{sc['id']}: 'say' braucht gleich viele Einträge wie 'sentences'"
        pcm.append(silence(lead)); pos = lead
        s, d = [], []
        regie = sc.get("regie") if a.engine == "elevenlabs" and a.model in EL_REGIE else None
        if regie:
            wavs = [build / f"satz_{sc['id']}_{i + 1}.wav" for i in range(len(regie))]
            if nur is None or sc["id"] in nur:
                synth_stueck(regie, wavs, voice)
            elif any(x.startswith(sc["id"] + ":") for x in nur):
                sys.exit(f"--nur: Szene {sc['id']} hat 'regie' und wird am Stück gesprochen, --nur {sc['id']} verwenden")
            szene = build / f"szene_{sc['id']}.tmp.wav"
            with wave.open(str(szene), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"".join(read_pcm(x) for x in wavs))
            szenenpegel = lautheit(szene); szene.unlink()
        for i, (text, shown) in enumerate(zip(spoken, sc["sentences"])):
            wav = build / f"satz_{sc['id']}_{i + 1}.wav"
            if regie:
                pass
            elif nur is not None and sc["id"] not in nur and f"{sc['id']}:{i + 1}" not in nur:
                if not wav.exists():
                    sys.exit(f"--nur: {wav.name} fehlt, Szene {sc['id']} zuerst ohne --nur oder mit --nur {sc['id']} erzeugen")
            else:
                synth(text, wav, a.engine, voice, speed,
                      before=" ".join(spoken[:i])[-300:], after=" ".join(spoken[i + 1:])[:300])
            data = read_pcm(wav); dur = len(data) / 2 / RATE
            # Jeden Satz auf dieselbe Lautheit bringen (Aufnahmen schwanken um mehrere dB), dann "gain" anwenden
            # Szenen mit Regie: eine gemeinsame Anpassung, damit die gesprochene Dynamik bleibt
            faktor = 10 ** ((SATZ_LUFS - (szenenpegel if regie else lautheit(wav))) / 20) * gains[i]
            data = weich(data, faktor)
            if i:
                pcm.append(silence(gaps[i - 1])); pos += gaps[i - 1]
            s.append(round(pos, 3)); d.append(round(dur, 3))
            parts = chunks(shown); total = sum(len(p) for p in parts); c0 = t + pos
            for p in parts:
                c1 = c0 + dur * len(p) / total
                cues.append([c0, c1, p]); c0 = c1
            pcm.append(data); pos += dur
        ende = a.tail + float(sc.get("pause", 0))
        pcm.append(silence(ende)); pos += ende
        scene = {"id": sc["id"], "start": round(t, 3), "end": round(t + pos, 3), "s": s, "d": d}
        for k in ("speed", "gain", "stability", "lead"):
            if k in sc:
                scene[k] = sc[k]
        scenes.append(scene)
        t += pos

    if a.hoerprobe:
        raw = build / "hoerprobe_roh.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes(b"".join(pcm))
        endbearbeitung(raw, build / "hoerprobe.wav"); raw.unlink()
        run("ffmpeg", "-y", "-v", "error", "-i", build / "hoerprobe.wav", "-c:a", "aac", "-b:a", "192k", build / "hoerprobe.m4a")
        print(f"Hörprobe: {build / 'hoerprobe.m4a'} ({t:.1f} s, Szenen {', '.join(sc['id'] for sc in script)})")
        print(f"Nach der Freigabe den ganzen Text sprechen mit: --behalten {','.join(sc['id'] for sc in script)}")
        return

    raw = build / "voice_roh.wav"
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(pcm))
    endbearbeitung(raw, build / "voice.wav")
    # voice_roh.wav bleibt liegen: Damit lässt sich die Endbearbeitung ohne neue Aufnahmen wiederholen

    tl = {"total": round(t, 3), "engine": a.engine, "voice": voice, "speed": a.speed, "scenes": scenes}
    if a.engine == "elevenlabs":
        tl["model"] = a.model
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
