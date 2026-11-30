# Stimme und Ton

## Warum die Stimme zuerst kommt

Die Länge jeder Szene ergibt sich aus der Sprechdauer ihres Textes. Wer zuerst das Bild baut und dann vertont, muss Bild oder Text nachträglich zurechtbiegen. `stimme.py` erzeugt darum Stimme, Zeitachse und Untertitel in einem Schritt, und alle Bildwege (HTML, Three.js, Python-Shots, Blender) lesen die Zeitachse.

## script.json

```json
[
 {"id": "problem", "sentences": ["Ein Satz.", "Noch ein Satz."]},
 {"id": "loesung", "sentences": ["Marke® macht es anders."], "say": ["Marke macht es anders."]}
]
```

- `sentences`: der Text, wie er in den Untertiteln steht. Ein Eintrag pro Satz.
- `say` (optional, gleich viele Einträge): wie der Satz gesprochen wird. Nur hier wird für die Aussprache umgeschrieben. (Das Feld heisst zufällig gleich wie die macOS-Engine unten, hat aber nichts mit ihr zu tun.)
- `pause` (optional, Sekunden): verlängert nur diese Szene nach dem letzten Satz, wenn das Bild mehr Zeit braucht als der Text.
- Die `id` ist der Name der HTML-Szene oder des Blender-Shots: nur Kleinbuchstaben, Ziffern und Unterstrich, beginnend mit einem Buchstaben.

## Stimmen

| Engine | Vorteil | Nachteil |
|---|---|---|
| `say` von macOS (Standard) | läuft ohne Internet und ohne Installation, der Text bleibt auf dem Rechner | nur macOS, nur hochdeutsche Stimmen, klingt etwas weniger natürlich |
| `edge` | natürlicher, auch Schweizer Stimmen (`de-CH-LeniNeural`, `de-CH-JanNeural`) und österreichische | braucht das Paket `edge-tts` und Internet, schickt den Sprechertext an einen Onlinedienst von Microsoft |

Die Engine `say` braucht eine Premium-Stimme (etwa «Petra (Premium)» oder «Anna (Premium)»). Die einfachen Stimmen klingen blechern. `umgebung_pruefen.sh` zeigt, was installiert ist, und wo man Premium-Stimmen lädt.

`edge` nur verwenden, wenn der Nutzer einverstanden ist, dass der Text an einen Onlinedienst geht, und das Paket nicht ohne Rückfrage installieren (`python3 -m pip install edge-tts`). Bei vertraulichen Inhalten (unveröffentlichte Produkte, Kundendaten) bei der lokalen Engine bleiben.

```bash
python3 "SKILL/scripts/stimme.py" --stimmen                      # zeigt auch die aktuelle Liste des Onlinedienstes
python3 "SKILL/scripts/stimme.py" --proben "Ein typischer Satz." --engine edge --out build/stimmproben --voices "de-CH-LeniNeural,de-CH-JanNeural,de-DE-SeraphinaMultilingualNeural"
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine edge --voice de-CH-LeniNeural
```

Das Angebot des Dienstes ändert sich. Die Stimme darum aus der Liste von `--stimmen` wählen. Ohne `--voice` nimmt die Engine `de-DE-SeraphinaMultilingualNeural`. Diese Stimme und `de-DE-FlorianMultilingualNeural` fehlten im Test in der Liste, liessen sich aber verwenden. Fällt eine Stimme weg, meldet das Skript «Keine Sprachausgabe erhalten». Für ein Projekt die gewählte Stimme und Engine im Konzept festhalten, damit spätere Fassungen gleich klingen.

Für die Endfassung eines Kundenvideos ist eine menschliche Sprecherin oder ein Sprecher oft die bessere Wahl. Das als Option nennen. `stimme.py` kann eine gelieferte Aufnahme nicht übernehmen: Die Zeitachse müsste dann aus den echten Satzlängen der Aufnahme neu geschrieben werden, das ist Handarbeit und mit dem Nutzer abzusprechen.

## Stimmproben und Aussprache

Du kannst das Ergebnis nicht hören. Darum entscheidet der Nutzer anhand von Proben:

```bash
# verschiedene Stimmen, derselbe Satz
python3 "SKILL/scripts/stimme.py" --proben "Ein typischer Satz aus dem Video." --out build/stimmproben --voices "Petra (Premium),Anna (Premium)"
# eine Stimme, verschiedene Schreibweisen eines heiklen Wortes
python3 "SKILL/scripts/stimme.py" --proben "Sie ist gelfrei." "Sie ist gehlfrei." "Sie ist Gel-frei." --out build/aussprache
```

Typische Problemwörter und was hilft:

- **Englische Markennamen in deutschem Text:** in Wörter trennen («Flow Frame») oder lautlich schreiben («Kap» für «Cup»). Mehrere Schreibweisen als Proben erzeugen. Im Ausgabeordner liegt eine `liste.txt`, die jede Datei ihrer Stimme und ihrem Text zuordnet.
- **Zusammensetzungen, die falsch betont werden:** Bindestrich oder Dehnungs-h einsetzen («gehlfrei»).
- **Schweizer Begriffe und Wörter französischer Herkunft** («Store», «Lamellenstore», «Coiffeur»): hochdeutsche Stimmen sprechen sie deutsch aus. Schweizer Stimme wählen oder lautlich umschreiben und prüfen lassen.
- **Zeichen wie ®, ™, %, &, /:** im `say`-Feld weglassen oder ausschreiben.
- **Abkürzungen und Zahlen:** ausschreiben («zum Beispiel», «zwanzig bis fünfundzwanzig»), wenn die Stimme sie falsch liest.
- **ss und ß:** In Untertiteln für Schweizer Kunden «ss». Liest die Stimme ein Wort mit «ss» zu kurz («Masse» statt «Maße»), im `say`-Feld «ß» schreiben.

## Tempo und Pausen

- `--speed 1.0` ist ruhiges Erklärtempo. Für Werbevideos bis etwa 1.1. Schneller wirkt gehetzt.
- `--lead` und `--tail` (Standard 0.45 und 0.40 s) geben jeder Szene Luft vor und nach dem Text. `--gap` (0.30 s) ist die Pause zwischen Sätzen.
- Diese drei Werte gelten für alle Szenen. Braucht eine einzelne Szene mehr Zeit für das Bild, bekommt sie in `script.json` das Feld `pause`. Stille Sekunden mitten im Video wirken wie ein Fehler, ausser das Bild trägt sie sichtbar, etwa eine Explosionsansicht, die sich öffnet.

## Kontrolle ohne Ohren

Falls `whisper` installiert ist:

```bash
whisper build/voice.wav --language de --output_format txt --output_dir build/kontrolle
```

Ist ein Sprachmodell vorhanden (`umgebung_pruefen.sh` zeigt es), dieses mit `--model <name>` angeben, dann wird nichts geladen. Den Text mit dem Sprechertext vergleichen. Dasselbe hilft bei der Vorauswahl von Aussprachevarianten: Erkennt das Transkript das gemeinte Wort, ist die Variante zumindest verständlich. Abweichungen zeigen verschluckte oder falsch gesprochene Wörter. Einzelne Verhörer («Sarge» statt «Zarge») sind normal und kein Beleg für einen Fehler. Beim ersten Lauf lädt whisper ein Sprachmodell aus dem Netz. Ist keines vorhanden, vorher fragen. In der Übergabe trotzdem schreiben, dass der Ton nicht angehört wurde.

## Musik

```bash
python3 "SKILL/scripts/musik.py" build/musik.wav 64
```

Erzeugt ein ruhiges Musikbett rein rechnerisch, ohne fremdes Material. Das ist für Entwürfe und interne Videos gedacht. Für die Endfassung eines Kundenvideos lizenzierte Musik vorschlagen. Liefert der Nutzer eine Musikdatei, wird sie gleich eingesetzt. Die Nutzungsrechte muss er klären.

Musik unter Sprache bleibt leise (`--pegel 0.5` oder weniger). `ton_mischen.py` und `schnitt.py` senken sie automatisch ab, sobald gesprochen wird, und normalisieren die Mischung auf -16 LUFS, den üblichen Wert für Onlinevideos.

Geräusche (Klick, Wischen) nur einsetzen, wenn der Nutzer sie wünscht und liefert.
