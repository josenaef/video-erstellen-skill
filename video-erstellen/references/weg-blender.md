# 3D-Weg: Blender

Blender läuft ohne Fenster, gesteuert von einem Python-Skript, das jede Einstellung (Shot) jedes Mal komplett neu aufbaut. Es braucht kein Add-on und keine Verbindung zu einer offenen Blender-Sitzung. Getestet mit Blender 5.3 und Eevee auf einem Mac mit Apple-Chip.

## Inhalt

1. Schritte
2. Vorlagen für die Geometrie: CAD, Bilder, Grenzen
3. Das Szenenskript
4. Look: was ein Bild professionell macht
5. Bewegung
6. Renderzeit
7. Schnitt
8. Mitlaufende Beschriftungen
9. Hochformat
10. Grenzen

## 1. Schritte

```bash
mkdir -p blender video
cp "SKILL/assets/blender_szene_vorlage.py" blender/szene.py
B=/Applications/Blender.app/Contents/MacOS/Blender
FR=~/Videoarbeit/Projekt/frames          # Einzelbilder: ausserhalb von Cloud-Laufwerken, nicht in /tmp

# Standbild eines Shots, halbe Auflösung, wenige Sekunden. --frame zählt innerhalb des Shots.
"$B" -b --factory-startup -P blender/szene.py -- --shot held --mode still --frame 60 --scale 0.5 --out "$FR/stills" --timeline build/timeline.json

# Endrender aller Shots nacheinander, im Hintergrund starten
TIMELINE=build/timeline.json bash "SKILL/scripts/render_shots.sh" blender/szene.py "$FR" held aufbau

# Schnitt mit Text, Stimme und Musik
cp "SKILL/assets/schnitt_vorlage.json" schnitt.json
python3 "SKILL/scripts/schnitt.py" schnitt.json "$FR" video/Projekt
```

**Zuerst die Shot-ids angleichen.** Die Vorlagen enthalten die Beispiel-Shots `held` und `aufbau`. Im eigenen Projekt heissen die Shots wie die Szenen in `script.json`. Anzupassen sind im Szenenskript `SHOT_SEK`, `SHOTS` und die Funktionen `shot_<id>`, in `schnitt.json` die Liste `shots` und die Verweise `szene` in den Texten.

`--factory-startup` sorgt dafür, dass keine persönlichen Blender-Einstellungen das Ergebnis verändern. Es schaltet auch alle Erweiterungen aus, siehe Abschnitt 2 zum CAD-Import.

## 2. Vorlagen für die Geometrie: CAD, Bilder, Grenzen

Das Skript baut Bühne, Licht, Materialien, Kamera und Bewegung zuverlässig. Bei der Form des Produkts kommt es auf die Vorlage an.

**CAD-Daten vorhanden (bester Fall).** Das Modell wird einmal in eine Blender-Datei umgewandelt und von dort bei jedem Lauf geladen:

1. Der Nutzer öffnet Blender, installiert einmalig die kostenlose Erweiterung «STEP Importer» (Einstellungen, Erweiterungen holen), importiert die STEP-Datei und speichert sie als `assets/modell.blend`. Alternativ exportiert die Konstruktion direkt ein Format, das Blender ohne Erweiterung liest (glTF, OBJ, STL, FBX). Immer mit einer Kopie der CAD-Daten arbeiten.
2. Das Szenenskript holt die Teile mit `lade_blend("assets/modell.blend")` in die Szene. Das braucht keine Erweiterung und läuft darum auch mit `--factory-startup`. Zurück kommt ein Verzeichnis Objektname zu Objekt.
3. Zuerst die Namen ausgeben (`print(sorted(teile))`), dann Massstab prüfen (CAD ist oft in Millimetern, die Szene in Metern: Wurzelobjekt mit 0.001 skalieren), Materialien zuweisen und die Teile für die Animation ansprechen.

Hinweis zum Stand: Das Laden aus einer Blender-Datei ist getestet. Der STEP-Import selbst wurde beim Erstellen dieses Skills nicht getestet, weil die Erweiterung nicht installiert war. Schlägt er fehl oder kommen die Teile als ein einziger Körper an, die Konstruktion um einen Export mit getrennten Einzelteilen bitten.

**Nur Fotos, Pläne oder Broschürenbilder.** Das Produkt wird aus Grundformen und Profilen nachgebaut. Das Ergebnis ist stilisiert und nicht masstreu. Das genügt, um ein Prinzip zu zeigen, aber nicht für technische Dokumentation. Im Konzept und bei der Übergabe ausdrücklich sagen.

**Organische oder textile Formen ohne 3D-Daten.** Aus Grundformen kaum glaubwürdig zu bauen. Diese Szenen im 2D-Weg mit Fotos und einem Prinzipschema lösen.

Masse, Passungen und Proportionen stimmen nicht von selbst. Bekannte Masse als Konstanten oben ins Skript schreiben und alles davon ableiten. Ob eine Mechanik technisch richtig dargestellt ist, muss ein Mensch mit Produktkenntnis bestätigen.

## 3. Das Szenenskript

Die Teile, die ein Projekt ändert:

- **Konstanten oben:** Bildrate, Grösse, Überblendung, Masse des Produkts.
- **`build_materials()`:** alle Materialien entstehen im Skript, nichts wird heruntergeladen.
- **`produkt()`:** hier das echte Produkt aufbauen oder laden, parametrisch (zum Beispiel `spreizung`, `oeffnung`, `schnitt_x`), damit dieselbe Funktion alle Shots bedient.
- **`shot_<id>()`:** eine Funktion pro Shot: Licht, Produkt, Kamera, Keyframes.
- **`SHOTS`:** Zuordnung id zu Funktion.

Helfer in der Vorlage: `box` (Quader mit gebrochenen Kanten), `cyl`, `profile` (Blech oder Strangprofil aus einem Linienzug, mit Sichtseite, Rückseite und heller Schnittkante), `lade_blend`, `area` (Flächenlicht mit Zielpunkt), `studio` (Grundlicht mit Hohlkehle), `camera` (Kamera mit Zielobjekt und optionaler Schärfentiefe), `key_loc` (Position), `key_rot` (Drehung), `set_interp`.

Mit `--timeline build/timeline.json` übernimmt das Skript die Länge jedes Shots aus der Stimme: Ein Shot läuft vom Beginn seiner Szene bis zum Beginn der nächsten plus Überblendung, der letzte bis 2,2 Sekunden nach dem letzten Wort. Innerhalb eines Shots Bewegungen als Anteil der Shot-Länge `N` setzen, nicht als feste Bildnummern. Braucht eine Bewegung mehr Zeit als der Text hergibt, der Szene in `script.json` eine `pause` geben.

Unsichere Blender-Einstellungen in `try/except` setzen und die Ausgabe lesen: Namen von Eigenschaften ändern sich zwischen Versionen. Im Zweifel die Blender-Dokumentation der installierten Version prüfen statt raten.

## 4. Look: was ein Bild professionell macht

Die erste Fassung eines Produkts aus nackten Grundformen, die im leeren Raum schweben, wirkt wie ein Platzhalter und wird abgelehnt. Diese Punkte machen den Unterschied, und sie gehören vor die Animation:

- **Boden und Schatten.** Eine Hohlkehle (Boden, der rund in die Rückwand übergeht) gibt dem Objekt Halt. Ohne Schatten schwebt alles.
- **Gebrochene Kanten.** Jede Kante bekommt eine kleine Fase. Erst sie fängt das Licht und zeichnet die Form.
- **Wandstärke.** Bleche und Gehäuse haben Dicke, Innenseiten sind dunkler, Schnittkanten hell. So liest man einen Aufschnitt sofort.
- **Licht mit Absicht.** Führungslicht schräg von vorn oben, Aufhellung von der anderen Seite, Kantenlicht von hinten, dazu ein Lichtfleck auf der Rückwand. Erst das Führungslicht einstellen, dann den Rest.
- **Helligkeit über einen Faktor.** Alle Flächenlichter laufen über `LIGHT`. Ist das Bild ausgebrannt oder zu dunkel, zuerst dort drehen.
- **Gedämpfter Hintergrund.** Mittleres bis dunkles, leicht warmes Grau. Weisser Hintergrund frisst helle Produkte und weisse Schrift.
- **Metall braucht etwas zum Spiegeln.** Reines Metall zeigt nur seine Umgebung. Flächen ohne helles Gegenüber werden fast schwarz. Entweder ein Licht gegenüberstellen oder den Metallwert senken.
- **Keine feine Struktur auf rauem Metall** und `trace_max_roughness` begrenzt lassen. Sonst flimmert die Fläche von Bild zu Bild.
- **Nahaufnahmen eigens ausleuchten.** Was in der Totale gut aussieht, säuft im Makro ab. Ein kleines Zusatzlicht nahe der Kamera auf das Detail richten.
- **Schärfentiefe sparsam.** Für Makros Blende 3 bis 5, in der Totale keine oder sehr wenig.
- **Bildaufbau.** Das Motiv füllt die Bildhöhe zu gut der Hälfte. Wo später Text steht, im Bild Platz lassen. Ein Objekt, das klein in der Mitte steht, wirkt verloren.
- **Farbwiedergabe.** AgX mit mittlerem Kontrast ist voreingestellt und verhindert ausgefressene Lichter.

Referenzbilder des Herstellers (Broschüre, Website) öffnen und daneben halten: Farbton, Glanz, Blickwinkel, Hintergrund. Das eigene Standbild muss daneben bestehen.

## 5. Bewegung

- **Kamerafahrten langsam und gleichmässig** (`set_interp("LINEAR")`), wenige Zentimeter bis Dezimeter pro Shot. Die Kamera wird über ihre Position und ihren Zielpunkt geführt, nicht über Drehwinkel.
- **Teile fahren weich an und bremsen weich** (Bezier, Standard). Leicht gestaffelt starten, nicht alle im selben Bild. Drehende Teile mit `key_rot`.
- **Explosionsansicht:** Teile entlang ihrer Montageachse verschieben, in der Reihenfolge, in der man sie auch zusammenbauen würde. Beim Zusammenfügen den Weg jedes Teils auf Durchdringungen prüfen: erst vor die Öffnung, dann hinein.
- **Aufschnitt:** die Geometrie parametrisch an einer Ebene enden lassen (`schnitt_x`), statt mit Booleschen Operationen zu schneiden. Das ist robuster und die Schnittkante bekommt ihr eigenes Material. Bei geladenen CAD-Teilen stattdessen einzelne Teile ausblenden oder zur Seite fahren.
- **Pro Shot eine Idee.** Ein Shot zeigt eine Sache aus einem Blickwinkel. Die nächste Sache ist der nächste Shot.

## 6. Renderzeit

Vor dem Endrender messen: drei Bilder eines typischen Shots in voller Auflösung rendern und die Zeit nehmen.

```bash
time START=30 END=32 TIMELINE=build/timeline.json bash "SKILL/scripts/render_shots.sh" blender/szene.py "$FR/zeitmessung" held
```

Davon gehen einige Sekunden für den Start von Blender ab. Zeit pro Bild mal Bildzahl aller Shots ergibt die Renderdauer. Dem Nutzer nennen.

- Richtwert Eevee, 1920 x 1080, 20 Samples, Apple M2: rund 3,5 Sekunden pro Bild bei einer detailreichen Szene. Ein 50-Sekunden-Video mit 24 Bildern pro Sekunde braucht dann etwa 70 Minuten.
- 20 Samples genügen. 32 sehen gleich aus und dauern deutlich länger.
- Shots nacheinander rendern. Zwei Blender-Prozesse gleichzeitig teilen sich die Grafikkarte und sind zusammen nicht schneller.
- Testbilder mit `--scale 0.5`. Den Endrender mit 1.0 (Standard von `render_shots.sh`).
- Cycles nur für einzelne Standbilder (Titelbild, Schlussbild) erwägen, es braucht ein Vielfaches der Zeit.
- Sobald die ersten Bilder des Endrenders da sind, eines in voller Auflösung ansehen: Ein Fehler, der nach zehn Bildern auffällt, spart eine Stunde.
- Muss nur ein Shot korrigiert werden, nur diesen neu rendern. Mit `START` und `END` lässt sich auch nur ein Abschnitt eines Shots ersetzen.

## 7. Schnitt

`schnitt.py` liest `schnitt.json` (liegt im Projektordner, Pfade darin gelten relativ zu dieser Datei): Reihenfolge der Shots, Texttafeln, Logos, Stimme, Musik. Es legt die Shots mit Überblendung aneinander, blendet Text ein und aus und mischt den Ton. Ohne Musik entsteht `<name>.mp4`, mit Musik entstehen `<name>_mit_musik.mp4` und `<name>_nur_stimme.mp4`.

- **Musik:** `python3 "SKILL/scripts/musik.py" build/musik.wav <Länge>`. Die Länge ist die Gesamtlänge, die `schnitt.py` in der ersten Zeile ausgibt (Stimme plus 2,2 Sekunden), aufgerundet. Ohne Musik die Zeile `musik` aus `schnitt.json` entfernen.
- **Texttafeln an die Stimme koppeln:** `{"zeilen": [...], "szene": "held", "satz": 2}` zeigt den Text, während der zweite Satz der Szene gesprochen wird (hier zählt `satz` ab 1). Feste Zeiten gehen mit `von` und `bis`.
- **Zwei Zeilen, wenige Wörter**, unten links oder rechts, dort wo das Bild ruhig ist. Über hellen Bildstellen `"platte": true` setzen.
- **Schlussbild als Standbild:** Ein Shot kann ein Standbild mit langsamem Zoom sein: `{"id": "schluss", "standbild": "schluss_f0001.png", "dauer": 6}`. Das Bild in voller Auflösung in den Shot-Ordner rendern: `--shot schluss --mode still --frame 1 --scale 1.0 --out "$FR/schluss"`. Die Dauer mindestens so lang wählen wie der Text der Szene plus Standzeit. Darüber Claim, Logo und Adresse als `texte` und `bilder` mit `"bis_ende": true`, gestaffelt eingeblendet.
- **Logos** als PNG mit Transparenz. Ein dunkles Logo auf dunklem Grund vorher in eine helle Fassung umrechnen. Logos nur verwenden, wenn der Nutzer sie liefert oder freigibt, und das bei der Übergabe erwähnen.
- `fps`, `groesse` und `ueberblendung` müssen mit dem Szenenskript übereinstimmen. `schnitt.py` warnt, wenn ein Shot nicht dort beginnt, wo seine Stimme beginnt.
- `--nur-grafik` erzeugt nur die Texttafeln als PNG, zum Prüfen von Umbruch und Schreibweise. Es braucht die fertigen Bildfolgen.

Während der Render läuft, lassen sich `schnitt.json`, Musik und Konzept vorbereiten. Schneiden geht erst mit den fertigen Bildern.

Alternative für gemischte Videos und für Beschriftungen, die mitlaufen: die Shots als Bildfolge in HTML-Szenen einbetten (siehe `weg-html.md`). Dann entsteht aller Text in HTML und `schnitt.py` wird nicht gebraucht.

## 8. Mitlaufende Beschriftungen

Soll ein Etikett einem Bauteil folgen, während Kamera oder Teil sich bewegen:

1. Im Shot den Punkt anmelden: `TRACK["kern"] = (objekt, Vector((x, y, z)))` (Punkt in lokalen Koordinaten des Objekts).
2. `render_shots.sh` schreibt in den Shot-Ordner `track_<shot>.json` und `track_<shot>.js`: für jedes Bild die Pixelposition jedes Punktes (Ursprung oben links).
3. Den Shot als Bildfolge in eine HTML-Szene einbetten und dort ein Element pro Bild an die Position setzen. Der Code dazu steht in `weg-html.md` im Abschnitt zum Einbetten.

`schnitt.py` selbst kann keine mitlaufenden Etiketten. Wer sie braucht, nimmt den gemischten Weg.

Vor dem Verwenden prüfen, ob die Positionen im Bild liegen (0 bis 1920, 0 bis 1080). Ein Ankerpunkt ausserhalb des Bildes oder hinter einem anderen Teil ist der häufigste Fehler. An einem Standbild mit Etikett kontrollieren.

## 9. Hochformat

Für 9:16 im Szenenskript `BREITE, HOEHE = 1080, 1920` setzen, die Kamera näher oder mit kürzerer Brennweite führen und alle Shots ein zweites Mal rendern. Das verdoppelt die Renderzeit. Darum vor dem ersten Render klären, ob Hochformat gebraucht wird, und dem Nutzer den Mehraufwand nennen. In `schnitt.json` `groesse` und die Position der Texte anpassen.

## 10. Grenzen

- Menschen, Hände, Haut, Stoff in Bewegung, Schüttgut, Flüssigkeiten und fotorealistische Umgebungen sind auf diesem Weg nicht glaubwürdig zu bauen. Solche Szenen im 2D-Weg lösen, mit echtem Bildmaterial des Nutzers oder als Schema, oder weglassen.
- Gebäude und Umgebungen stark vereinfachen: eine Fassade aus wenigen Flächen genügt, um ein Fenster im Zusammenhang zu zeigen.
- Ein KI-Videodienst für gefilmt wirkende Hintergründe ist möglich, gehört aber nicht zu diesem Skill. Das exakte Produkt bleibt in jedem Fall in Blender, weil solche Dienste Produkte nicht formtreu wiedergeben.
