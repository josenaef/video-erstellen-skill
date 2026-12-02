# Stimme und Ton

Inhalt: script.json · Stimmen · ElevenLabs einrichten · Regie führen · Stimmproben und Aussprache · Tempo und Pausen · Einzelne Szenen neu sprechen · Kontrolle ohne Ohren · Musik

## Warum die Stimme zuerst kommt

Die Länge jeder Szene ergibt sich aus der Sprechdauer ihres Textes. Wer zuerst das Bild baut und dann vertont, muss Bild oder Text nachträglich zurechtbiegen. `stimme.py` erzeugt darum Stimme, Zeitachse und Untertitel in einem Schritt, und alle Bildwege (HTML, Three.js, Python-Shots, Blender) lesen die Zeitachse.

## script.json

```json
[
 {"id": "problem", "sentences": ["Ein Satz.", "Noch ein Satz."]},
 {"id": "loesung", "sentences": ["Marke® macht es anders."], "say": ["Marke macht es anders."]},
 {"id": "schluss", "sentences": ["Klein anfangen.", "Klar entscheiden."],
  "regie": ["[calm, warm, slowly] Klein anfangen …", "[calm, slower, confident] KLAR entscheiden."], "gap": 0.8}
]
```

| Feld | Bedeutung |
|---|---|
| `id` | Name der HTML-Szene oder des Blender-Shots: nur Kleinbuchstaben, Ziffern und Unterstrich, beginnend mit einem Buchstaben |
| `sentences` | der Text, wie er in den Untertiteln steht, ein Eintrag pro Satz |
| `say` | optional, gleich viele Einträge: wie der Satz gesprochen wird. Nur hier wird für die Aussprache umgeschrieben. (Das Feld heisst zufällig gleich wie die macOS-Engine, hat aber nichts mit ihr zu tun.) |
| `regie` | optional, gleich viele Einträge, nur ElevenLabs: der Satz mit Regieanweisungen, siehe «Regie führen» |
| `pause` | Sekunden: verlängert die Szene nach dem letzten Satz, wenn das Bild mehr Zeit braucht als der Text |
| `gap` | Sekunden: Pause zwischen den Sätzen dieser Szene, als Zahl oder als Liste mit einem Wert je Übergang (ohne Angabe 0.30, mit Regie 0.45) |
| `lead` | Sekunden: Stille vor dem ersten Satz dieser Szene |
| `gain` | dB: macht die Sätze dieser Szene leiser oder lauter, als Zahl oder als Liste mit einem Wert je Satz |
| `speed`, `stability` | Tempo (nicht mit eleven_v4) und Gleichmässigkeit (nur ElevenLabs) nur für diese Szene |

Die Zahl der Sätze einer Szene ist für das Bild verbindlich: Die Szenenfunktionen greifen mit `s[0]`, `s[1]` auf die Satzzeiten zu. Wer einen Satz teilt oder zusammenlegt, passt die Szene im Bild an.

## Stimmen

| Engine | Vorteil | Nachteil |
|---|---|---|
| `say` von macOS (Standard) | läuft ohne Internet und ohne Installation, der Text bleibt auf dem Rechner | nur macOS, nur hochdeutsche Stimmen, klingt am wenigsten natürlich |
| `edge` | natürlicher, auch Schweizer Stimmen (`de-CH-LeniNeural`, `de-CH-JanNeural`) und österreichische | braucht das Paket `edge-tts` und Internet, schickt den Sprechertext an einen Onlinedienst von Microsoft |
| `elevenlabs` | klingt am natürlichsten, grosse Stimmbibliothek, eigene geklonte Stimme möglich, Betonung über Regieanweisungen steuerbar | braucht ein Konto des Nutzers mit API-Schlüssel, kostet pro Zeichen, schickt den Sprechertext an einen Onlinedienst |

Die Engine `say` braucht eine Premium-Stimme (etwa «Petra (Premium)» oder «Anna (Premium)»). Die einfachen Stimmen klingen blechern. `umgebung_pruefen.sh` zeigt, was installiert ist, wo man Premium-Stimmen lädt und ob ein ElevenLabs-Schlüssel abgelegt ist.

Onlinedienste (`edge`, `elevenlabs`) nur verwenden, wenn der Nutzer einverstanden ist, dass der Text an den Dienst geht. Bei vertraulichen Inhalten (unveröffentlichte Produkte, Kundendaten) bei der lokalen Engine bleiben. Das Paket `edge-tts` nicht ohne Rückfrage installieren (`python3 -m pip install edge-tts`).

Ist ein ElevenLabs-Schlüssel abgelegt, ist ElevenLabs für alles, was der Nutzer veröffentlichen will, die erste Empfehlung. Die Stimmen von macOS und Microsoft klingen hörbar künstlicher, das fällt bei einem Video für Kundschaft oder Öffentlichkeit schnell auf.

```bash
python3 "SKILL/scripts/stimme.py" --stimmen                      # zeigt auch die aktuelle Liste von edge
python3 "SKILL/scripts/stimme.py" --proben "Ein typischer Satz." --engine edge --out build/stimmproben --voices "de-CH-LeniNeural,de-CH-JanNeural,de-DE-SeraphinaMultilingualNeural"
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine edge --voice de-CH-LeniNeural
```

Das Angebot von `edge` ändert sich. Die Stimme darum aus der Liste von `--stimmen` wählen. Ohne `--voice` nimmt die Engine `de-DE-SeraphinaMultilingualNeural`. Diese Stimme und `de-DE-FlorianMultilingualNeural` fehlten im Test in der Liste, liessen sich aber verwenden. Fällt eine Stimme weg, meldet das Skript «Keine Sprachausgabe erhalten». Für ein Projekt Stimme, Engine und Modell im Konzept festhalten, damit spätere Fassungen gleich klingen.

Für die Endfassung eines Kundenvideos ist eine menschliche Sprecherin oder ein Sprecher oft die bessere Wahl. Das als Option nennen. `stimme.py` kann eine gelieferte Aufnahme nicht übernehmen: Die Zeitachse müsste dann aus den echten Satzlängen der Aufnahme neu geschrieben werden, das ist Handarbeit und mit dem Nutzer abzusprechen.

## ElevenLabs einrichten

- **Schlüssel.** `stimme.py` liest ihn aus `~/.config/elevenlabs/api_key` (eine Zeile, nur für den Nutzer lesbar) oder aus der Umgebungsvariable `ELEVENLABS_API_KEY`. Fehlt er, legt der Nutzer ihn in seinem Konto an (Rechte: Text to Speech, Voices, Models, User) und legt ihn selbst ab: `zsh "SKILL/scripts/elevenlabs_schluessel.sh"` im Terminal starten (macOS mit zsh), dann den Schlüssel kopieren oder verdeckt einfügen. Das Skript leert danach die Zwischenablage und löscht Zeilen mit einem Schlüssel aus dem zsh-Verlauf. Der Schlüssel gehört nie in den Chat, in ein Protokoll oder ins Projekt, und der Inhalt der Datei wird nie ausgegeben. ElevenLabs zeigt einen Schlüssel nur einmal an: Geht er vor dem Ablegen verloren, braucht es einen neuen.
- **Stimmen.** `python3 "SKILL/scripts/stimme.py" --stimmen --engine elevenlabs` listet die Stimmen im Konto mit ihrer Voice-ID. Stimmen aus der Bibliothek muss der Nutzer zuerst in sein Konto übernehmen (auf der Website unter «Voices», oder nach seinem Ja über die Schnittstelle `POST /v1/voices/add/{public_owner_id}/{voice_id}`). Für die Vorauswahl in der Bibliothek nach Sprache, Verwendung («informative_educational», «narrative_story») und Nutzung sortieren und die Beschreibung lesen: «calm», «warm» passt zu Erklärvideos, «sharp», «dynamic», «loud» wirkt schnell aufdringlich, vor allem am Anfang eines Videos.
- **Modell.** Standard ist `eleven_v4`. Es versteht Regieanweisungen, kennt aber kein Tempo und keinen Stilregler. `--model eleven_multilingual_v2` ist das ältere Modell mit `--speed`, ohne Regie. Meldet der Dienst, das Modell sei im Konto nicht verfügbar, zeigt `python3 "SKILL/scripts/stimme.py" --modelle`, welche Modelle das Konto hat, welche Deutsch können und welche das Skript mit Regie unterstützt.
- **Kosten.** Abgerechnet wird pro Zeichen, die Regieanweisungen zählen mit. Als Grössenordnung: Ein Erklärvideo von 80 Sekunden hat rund 900 Zeichen Sprechertext und mit Regie rund 1'200 Zeichen. `--pruefen` nennt die genaue Zahl. Darum nur neu sprechen lassen, was sich geändert hat (siehe «Einzelne Szenen neu sprechen»).
- **Tonqualität.** Das Skript holt den Ton verlustfrei (PCM 48 kHz) und weicht auf MP3 aus, wenn das Abo das nicht erlaubt.

## Regie führen (ElevenLabs)

Ohne Regie liest die Stimme jeden Satz in derselben Haltung. Mit Regie klingt die Einstiegsfrage wie eine Frage, die Zahl bekommt Gewicht und der Schluss kommt zur Ruhe. Im direkten Vergleich derselben Stimme mit und ohne Regie ist der Unterschied deutlich zu hören. Darum gilt: **Wer mit ElevenLabs vertont, schreibt die Regie gleich mit**, für jede Szene, ohne dass der Nutzer es verlangt. Du bist dabei die Regisseurin oder der Regisseur: Du entscheidest aus dem Inhalt, wie jeder Satz gemeint ist, und der Nutzer hört das Ergebnis in einer Hörprobe und korrigiert.

### So wird Regie geschrieben

Das Feld `regie` enthält jeden Satz noch einmal, mit drei Mitteln:

- **Tonfall in eckigen Klammern** vor dem Satz, auf Englisch, zwei bis drei Eigenschaften: `[calm, warm, gently curious]`. Die Klammer beschreibt, wie die Stimme klingt, und gilt, bis eine neue kommt. Nötig ist sie am Anfang jeder Szene und dort, wo der Tonfall wechselt. Ein Folgesatz im selben Ton braucht keine.
- **Ein Wort in GROSSBUCHSTABEN** bekommt die Betonung. Höchstens eines pro Eintrag, und zwar das Wort, das die Aussage trägt. Wer drei Wörter betont, betont keines. Soll ein Merksatz zwei Wörter betonen («Erst FRAGEN, dann BAUEN»), wird er in zwei Einträge geteilt.
- **«…»** nach einem Satz oder Satzteil gibt eine kurze Atempause und Gewicht.

```json
{"id": "einstieg", "sentences": ["Was ist ein Kundeninterview?", "Ein Gespräch, bevor man baut.", "Es zeigt, welches Problem die Kundschaft wirklich hat."],
 "regie": ["[calm, warm, gently curious] Was ist ein Kundeninterview? …", "[calm, clear] Ein Gespräch, BEVOR man baut. …", "Es zeigt, welches Problem die Kundschaft WIRKLICH hat."],
 "lead": 1.2, "gain": [-4, 0, 0], "gap": [0.45, 0.7]}
```

Den Tonfall aus der Aufgabe des Satzes ableiten:

| Aufgabe des Satzes | Tonfall | Betonung |
|---|---|---|
| Einstiegsfrage | `[calm, warm, gently curious]` | keine, die Frage trägt sich selbst |
| Erklärung, Definition | `[calm, clear]` | der neue Begriff |
| Zahl, Beleg, Ergebnis | `[calm, clear]` | das Ergebniswort («HÄUFIGER»), nicht die Zahl |
| Einwand, Risiko, Wendung | `[calm, serious]` | die Verneinung oder das Gegenwort («NICHT») |
| Auflösung, Nutzen | `[calm, warm, confident]` | das Lösungswort |
| Schlusssatz, Merksatz | `[calm, warm, slowly]`, für die letzte Zeile `[calm, slower, confident]` | je Eintrag das Wort, das hängen bleiben soll |

Das erste Wort jeder Klammer ist der **Grundton des Videos** und bleibt in allen Szenen gleich, sonst springt die Stimme von Szene zu Szene. Nur die weiteren Eigenschaften wechseln. Erprobt ist der ruhige Grundton `calm` für Erklärvideos. Für ein Werbevideo liegt `upbeat` oder `friendly` nahe, für ein Produktvideo `confident`. Diese Grundtöne sind nicht erprobt und werden zuerst in der Hörprobe geprüft.

### Was man wissen muss

- **Jede Szene beginnt mit einer Klammer.** Das Skript spricht jede Szene in einem eigenen Aufruf am Stück und teilt sie danach anhand der Zeitmarken in Sätze. Eine Szene ohne Klammer am Anfang fällt in den neutralen Ton zurück.
- **Der Wortlaut bleibt gleich.** Die Regie ändert, wie gesprochen wird, nicht was. `stimme.py` vergleicht die Wörter mit `say` beziehungsweise `sentences` und bricht bei Abweichungen oder Ziffern ab, bevor etwas gesprochen und verrechnet wird. `--pruefen` macht nur diese Prüfung und nennt die Zeichenzahl. Wird ein Wort bewusst lautlich geschrieben, steht dieselbe Schreibweise in `say` und in `regie`. Untertitel kommen weiter aus `sentences`.
- **Gesprochen wird der Text aus `regie`.** Zahlen und heikle Wörter stehen dort so, wie sie gesprochen werden («dreihundertzwanzig»). `say` wird nicht mehr gesprochen und dient nur als Vergleichstext für die Prüfung. `speed` wirkt nicht: Tempo steuert der Tonfall (`slowly`, `slower`) zusammen mit kurzen Sätzen.
- **Keine Geräusche bestellen.** Klammern wie `[sighs]`, `[laughs]` oder `[pause]` kann das Modell als Geräusch ausführen. Ein Seufzer im Erklärvideo ist ein Fehler, und die Rückprüfung mit whisper findet ihn nicht. Nur Eigenschaften der Stimme verwenden.
- **Pausen zwischen Sätzen bestimmt `gap`, nicht «…».** Das Skript schneidet die Stille an den Satzrändern weg und setzt dafür `gap` ein. «…» wirkt darum nur auf den Tonfall (der Satz klingt aus) und auf Pausen innerhalb eines Eintrags, dort gemessen rund 0,4 Sekunden. Eine Pause, die der Nutzer hören soll, entsteht so: den Satz an der Stelle in zwei Einträge teilen und `gap` setzen. In Szenen mit Regie ist der Grundwert darum 0.45 statt 0.30 Sekunden, das ruhigere Sprechen braucht mehr Luft.
- **Sätze enden mit einem Satzzeichen oder «…».** Das Skript schneidet in der leisesten Stelle zwischen zwei Sätzen. Gehen zwei Einträge ohne Pause ineinander über, landet der Schnitt im Wort.
- **Jeder Lauf klingt anders.** Eine Aufnahme, die dem Nutzer gefallen hat, wird nicht neu gesprochen, sondern übernommen (`--behalten`, `--nur`).
- **Ruhiger Einstieg.** Der erste Satz eines Videos wirkt schnell zu stark, weil vorher Stille war. `"lead": 1.2` lässt zuerst das Bild stehen, `"gain": [-3, 0]` nimmt den ersten Satz etwas zurück.

### Hörprobe, dann der ganze Text

Du kannst nicht hören, ob die Regie trägt. Darum hört der Nutzer zuerst den Einstieg und den Schluss, dort ist die Betonung am heikelsten:

```bash
# 1. Regie für alle Szenen in script.json schreiben und prüfen (spricht nichts, kostet nichts)
python3 "SKILL/scripts/stimme.py" script.json --pruefen --engine elevenlabs
# dann Einstieg und Schluss sprechen lassen
python3 "SKILL/scripts/stimme.py" script.json build --engine elevenlabs --voice <Voice-ID> --hoerprobe einstieg,schluss
# 2. build/hoerprobe.m4a dem Nutzer schicken, zusammen mit dem Regietext dieser Szenen
# 3. Nach der Freigabe den Rest sprechen, die freigegebenen Aufnahmen bleiben
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine elevenlabs --voice <Voice-ID> --behalten einstieg,schluss
```

Dem Nutzer den Regietext zur Hörprobe zeigen, dann kann er sagen, welche Anweisung nicht passt. Bei der Übergabe sagen, welche Szenen er schon aus der Hörprobe kennt und welche neu sind. Will der Nutzer ohne Rückfragen arbeiten lassen, entfällt die Hörprobe, die Regie nicht.

Ist die Stimme noch nicht gewählt, kommen zuerst die Stimmproben. Dafür einen Satz mit Regie verwenden, damit die Proben so klingen wie später das Video:

```bash
python3 "SKILL/scripts/stimme.py" --engine elevenlabs --proben "[calm, warm] Ein typischer Satz aus dem VIDEO." --out build/stimmproben --voices "<ID 1>,<ID 2>,<ID 3>"
```

### Rückmeldungen in Regie übersetzen

| Der Nutzer sagt | Änderung |
|---|---|
| «Der Anfang ist zu stark, man schreckt auf» | `lead` 1.2, `gain` -3 bis -4 für den ersten Satz, Tonfall um `gently` ergänzen |
| «Zu schnell», «der Schluss soll langsamer werden» | `slowly` oder `slower` in den Tonfall, lange Sätze in kurze teilen, `gap` gegen Schluss wachsen lassen (etwa 0.5, 0.45, 0.45, 1.0, 0.85) |
| «Zwischen A und B fehlt die Pause» | den Satz an dieser Stelle in zwei Einträge teilen, `gap` 0.7 bis 0.8, Bild an die neue Satzzahl anpassen |
| «Das Wort wird falsch ausgesprochen» | in `say` und in der Regie gleich lautlich schreiben und als Probe prüfen lassen |
| «Klingt eintönig» | pro Szene eine zweite Eigenschaft wechseln, ein Wort gross schreiben, `stability` senken (etwa 0.35) |
| «Klingt übertrieben, gespielt» | Grossbuchstaben streichen, `stability` erhöhen (etwa 0.65), Tonfall auf `[calm, clear]` zurücknehmen |

Die ersten drei Zeilen sind erprobt. Die übrigen sind Ansätze, die noch niemand gehört hat: zuerst an einer Hörprobe prüfen. Nach jeder Änderung nur die betroffene Szene neu sprechen (`--nur <id>`).

## Stimmproben und Aussprache

Du kannst das Ergebnis nicht hören. Darum entscheidet der Nutzer anhand von Proben:

```bash
# verschiedene Stimmen, derselbe Satz
python3 "SKILL/scripts/stimme.py" --proben "Ein typischer Satz aus dem Video." --out build/stimmproben --voices "Petra (Premium),Anna (Premium)"
# eine Stimme, verschiedene Schreibweisen eines heiklen Wortes
python3 "SKILL/scripts/stimme.py" --proben "Sie ist gelfrei." "Sie ist gehlfrei." "Sie ist Gel-frei." --out build/aussprache
```

Im Ausgabeordner liegt eine `liste.txt`, die jede Datei ihrer Stimme und ihrem Text zuordnet. Die Dateien vor dem Senden so benennen, dass der Nutzer sie zuordnen kann («Probe_1_Anna.m4a»).

Typische Problemwörter und was hilft:

- **Englische Markennamen in deutschem Text:** in Wörter trennen («Flow Frame») oder lautlich schreiben («Kap» für «Cup»). Mehrere Schreibweisen als Proben erzeugen. ElevenLabs spricht englische Fachbegriffe in deutschem Text meist richtig, dort zuerst die normale Schreibweise prüfen.
- **Zusammensetzungen, die falsch betont werden:** Bindestrich oder Dehnungs-h einsetzen («gehlfrei»).
- **Schweizer Begriffe und Wörter französischer Herkunft** («Store», «Lamellenstore», «Coiffeur»): hochdeutsche Stimmen sprechen sie deutsch aus. Schweizer Stimme wählen oder lautlich umschreiben und prüfen lassen.
- **Zeichen wie ®, ™, %, &, /:** im `say`-Feld weglassen oder ausschreiben.
- **Abkürzungen und Zahlen:** ausschreiben («zum Beispiel», «zwanzig bis fünfundzwanzig»), wenn die Stimme sie falsch liest.
- **ss und ß:** In Untertiteln für Schweizer Kunden «ss». Liest die Stimme ein Wort mit «ss» zu kurz («Masse» statt «Maße»), im `say`-Feld «ß» schreiben.

## Tempo und Pausen

- `--speed 1.0` ist ruhiges Erklärtempo. Für Werbevideos bis etwa 1.1. Schneller wirkt gehetzt. Mit `eleven_v4` gibt es kein Tempo, dort steuert die Regie. Bei den anderen ElevenLabs-Modellen dehnt ein Wert unter 0.85 nur die Silben und klingt schleppend: Ein ruhiger Abschnitt entsteht besser durch kurze Sätze mit Pausen.
- `--lead` und `--tail` (Standard 0.45 und 0.40 s) geben jeder Szene Luft vor und nach dem Text. `--gap` (0.30 s, in Szenen mit Regie 0.45 s) ist die Pause zwischen Sätzen. Für einzelne Szenen überschreiben `lead`, `gap` und `pause` in `script.json` diese Werte.
- Stille Sekunden mitten im Video wirken wie ein Fehler, ausser das Bild trägt sie sichtbar, etwa eine Explosionsansicht, die sich öffnet.
- Zeigt eine Szene während eines gesprochenen Satzes ein leeres Bild, weil ihre Elemente erst mit dem nächsten Satz erscheinen, fällt das nach jeder Änderung der Satzlängen neu auf. Im Kontaktbogen darauf achten.

Die Lautheit regelt das Skript selbst: Jeder Satz (mit Regie jede Szene) kommt auf dieselbe Lautheit, das Ganze wird sanft komprimiert und fest auf -16 LUFS verstärkt, und jeder Satz wird wenige Millisekunden ein- und ausgeblendet, damit harte Satzränder nicht klicken.

## Einzelne Szenen neu sprechen

```bash
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine elevenlabs --voice <ID> --nur kurs          # nur diese Szene neu
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine elevenlabs --voice <ID> --nur kurs:2,kurs:3 # nur einzelne Sätze (nicht bei Szenen mit Regie)
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine elevenlabs --voice <ID> --behalten einstieg,schluss  # alles ausser diesen
python3 "SKILL/scripts/stimme.py" script.json build --name Projekt --engine elevenlabs --voice <ID> --nur keine         # nichts neu, nur neu zusammensetzen
```

Die übrigen Sätze kommen aus `build/satz_<id>_<n>.wav`. So bleibt eine abgenommene Aufnahme gleich, und der Onlinedienst verrechnet nur den geänderten Text. `--nur keine` genügt nach Änderungen an `pause`, `gap`, `lead` oder `gain`. Ein Lauf ohne `--nur` oder `--behalten` spricht alles neu und überschreibt abgenommene Aufnahmen: Vor einem solchen Lauf `build/satz_*.wav` und das fertige Video sichern.

## Kontrolle ohne Ohren

Falls `whisper` installiert ist:

```bash
whisper build/voice.wav --language de --output_format txt --output_dir build/kontrolle
python3 "SKILL/scripts/stimme_messen.py" build        # je Satz: Dauer, Lautheit, Pegel an den Rändern, Pause danach
```

Ist ein Sprachmodell vorhanden (`umgebung_pruefen.sh` zeigt es), dieses mit `--model <name>` angeben, dann wird nichts geladen. Den Text mit dem Sprechertext vergleichen. Dasselbe hilft bei der Vorauswahl von Aussprachevarianten: Erkennt das Transkript das gemeinte Wort, ist die Variante zumindest verständlich. Abweichungen zeigen verschluckte oder falsch gesprochene Wörter. Einzelne Verhörer («Sarge» statt «Zarge») sind normal und kein Beleg für einen Fehler. In der Stille am Ende erfindet whisper manchmal Wörter: Mit `ffmpeg -ss <Ende> -i build/voice.wav -af volumedetect -f null -` prüfen, ob dort wirklich Ton ist. Beim ersten Lauf lädt whisper ein Sprachmodell aus dem Netz. Ist keines vorhanden, vorher fragen.

Mit Regie zusätzlich prüfen: Steht im Transkript ein Wort aus einer Klammer («calm», «slowly»), hat die Stimme die Anweisung vorgelesen. Dann die Szene neu sprechen lassen.

`stimme_messen.py` zeigt, was man sonst nur hört: Ein Satzrand lauter als etwa -40 dB klingt wie ein Schnalzen, ein erster Satz, der lauter ist als der Rest der Szene, schreckt auf, und die Spalte «Pause danach» belegt, ob die verlangten Pausen im Ton sind.

In der Übergabe trotzdem schreiben, dass der Ton nicht angehört wurde.

## Musik

```bash
python3 "SKILL/scripts/musik.py" build/musik.wav 64
```

Erzeugt ein ruhiges Musikbett rein rechnerisch, ohne fremdes Material. Das ist für Entwürfe und interne Videos gedacht. Für die Endfassung eines Kundenvideos lizenzierte Musik vorschlagen. Liefert der Nutzer eine Musikdatei, wird sie gleich eingesetzt. Die Nutzungsrechte muss er klären.

Musik unter Sprache bleibt leise (`--pegel 0.5` oder weniger). `ton_mischen.py` und `schnitt.py` senken sie automatisch ab, sobald gesprochen wird, und bringen die Mischung auf -16 LUFS, den üblichen Wert für Onlinevideos.

Geräusche (Klick, Wischen) nur einsetzen, wenn der Nutzer sie wünscht und liefert.
