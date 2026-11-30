---
name: video-erstellen
description: Erstellt Werbe-, Produkt- und Erklärvideos als fertiges MP4 mit Sprecherstimme, Untertiteln und Musikbett, vom Briefing bis zum geprüften Video, mit Filmlook statt Folienlook. Wählt das Werkzeug nach Inhalt und Look, auch gemischt, 2D mit HTML-Szenen (Abläufe, Zahlen, Produktfotos), 3D im Browser mit Three.js (Produkt im Studio, Kamerafahrt, Explosionsansicht), Python-Shots (Datenanimation, Mathematik, Skizzenlook) oder Blender (Fotorealismus, CAD). Immer verwenden, wenn ein Video, Clip, Spot, Erklärfilm, Produktanimation, 3D-Animation, Datenanimation, Motion Graphics oder Reel erstellt, überarbeitet, neu vertont oder umformatiert werden soll, auch bei «mach ein Video zu», «Werbevideo», «soll wie ein Animationsfilm aussehen, nicht wie PowerPoint», «Blender», «Three.js», «Manim», «Remotion», «Motion Canvas», «Explosionsansicht», «Storyboard verfilmen», «Sprecherstimme hinzufügen» oder wenn ein Videoprojekt weitergeführt wird. Nicht für reinen Videoschnitt von gefilmtem Material ohne erzeugte Bilder.
---

# Videos erstellen

Dieser Skill führt von der Idee zum fertigen, geprüften MP4. Das Video entsteht aus Code: Die Stimme wird zuerst erzeugt und gibt den Takt vor, das Bild wird als HTML-Szenen (2D), mit Three.js (3D im Browser), mit Python (Grafik-Shots) oder in Blender (fotorealistisches 3D) gebaut, ein Renderer macht Einzelbilder, ffmpeg macht den Film. Ob ein Video wie ein Animationsfilm oder wie eine Präsentation wirkt, entscheiden vor allem zwei Dinge: das passende Werkzeug und die Regeln für den Filmlook in Abschnitt 2. Alles ist wiederholbar, jede Änderung ist ein neuer Lauf desselben Skripts.

**Pfade in den Befehlen:** `SKILL` ist ein Platzhalter für das Basisverzeichnis dieses Skills. Beim Ausführen den echten Pfad einsetzen und in Anführungszeichen schreiben, weil Pfade Leerzeichen enthalten können. Alle Befehle laufen im Projektordner. Gibt es noch keinen, einen anlegen oder den Nutzer nach dem Ort fragen. Die Skripte in `SKILL/scripts/` werden von dort aufgerufen und nicht verändert. Die Vorlagen in `SKILL/assets/` werden in den Projektordner kopiert und dort angepasst.

## Ablauf

1. Briefing klären
2. Werkzeug wählen: nach Inhalt und Look, auch gemischt
3. Konzept mit geprüften Aussagen, Storyboard und Sprechertext schreiben. **Freigabe 1.**
4. Stimme erzeugen, sie liefert die Zeitachse
5. Bild bauen, Standbilder selbst prüfen und nachbessern. **Freigabe 2.**
6. Rendern und schneiden
7. Prüfen: Bild, Ton, Inhalt
8. Übergeben, mit klarer Angabe, was geprüft ist und was nicht

Die zwei Freigaben sind der wichtigste Zeitsparer. Ein Video, das nach einem langen Render inhaltlich oder optisch abgelehnt wird, kostet den ganzen Render noch einmal. Ein abgelehntes Standbild kostet Sekunden.

Daneben gibt es kleine Entscheide, die nur der Nutzer treffen kann: die Wahl der Stimme, die Aussprache heikler Wörter, Installationen und die Nutzung von Onlinediensten. Diese möglichst früh und gebündelt klären, am besten im Briefing.

Will der Nutzer ausdrücklich ohne Rückfragen durcharbeiten lassen, alle Freigaben und Entscheide überspringen, die Standardwerte nehmen (Stimme lokal, erste Premium-Stimme, nichts installieren) und die getroffenen Annahmen bei der Übergabe nennen.

## 1. Briefing

Nur erfragen, was nicht schon aus Gespräch, Projektordner oder Unterlagen hervorgeht:

- **Zweck und Zielgruppe.** Wer soll nach dem Video was tun oder verstanden haben?
- **Kernbotschaft.** Ein Satz. Ein Video trägt eine Botschaft, nicht fünf. Nennt der Nutzer mehrere Inhalte, fragen, welcher der wichtigste ist.
- **Kanal, Format, Länge.** Zum Beispiel LinkedIn 16:9, 45 Sekunden. Hochformat 9:16 braucht ein eigenes Layout und in Blender einen eigenen Render, es wird darum von Anfang an mitgeplant.
- **Material.** CAD-Daten (STEP, als getrennte Einzelteile und nicht als ein verschmolzener Körper), Produktfotos (am besten freigestellt), Screenshots bei Software, Logo, Farben, Schrift, bestehende Texte.
- **Quellen für Aussagen.** Website, Broschüre, Gebrauchsanweisung, Studie.
- **Stimme.** Hochdeutsch lokal auf dem Rechner oder natürlicher und auch schweizerisch über einen Onlinedienst, dem der Sprechertext geschickt wird. Bei unveröffentlichten Produkten lokal bleiben.
- **Look.** Sauber und grafisch, handgezeichnet, hochwertiges Studio-3D oder fotorealistisch? Ein Referenzvideo oder Bild hilft mehr als Adjektive. Ohne Angabe: sauber und grafisch, mit Filmlook.
- **Musik.** Keine, das rechnerisch erzeugte Musikbett (für Entwürfe) oder eine gelieferte, lizenzierte Datei.
- **Freigabe.** Wer bestätigt Aussagen und fachliche Richtigkeit vor der Veröffentlichung?

Richtwerte für die Länge: Werbevideo 30 bis 60 Sekunden, Produktvideo 30 bis 90, Erklärvideo 60 bis 120. Für den Sprechertext mit rund 2 Wörtern pro Sekunde Videolänge rechnen, Pausen und Schlussbild sind darin enthalten: 45 Sekunden sind etwa 85 bis 90 Wörter. Die echte Länge zeigt erst die Stimme: Das Video dauert so lange wie die Zeitachse plus 2,2 Sekunden Standzeit des Schlussbilds. Weicht das deutlich vom Ziel ab, in dieser Reihenfolge nachstellen: Text kürzen oder ergänzen (dem Nutzer die Änderung nennen), einzelnen Szenen eine `pause` geben, das Tempo (`--speed`) leicht anpassen. Die Standzeit am Schluss ist kein Mittel, um Länge zu gewinnen. Eine Szene sollte mindestens drei bis vier Sekunden dauern, sonst bleibt keine Zeit, den Text im Bild zu lesen.

## 2. Werkzeug wählen

Zuerst entscheidet der Inhalt, welche Werkzeuge in Frage kommen, dann der gewünschte Look, welches davon. Nicht das eindrucksvollste Werkzeug nehmen, sondern das einfachste, das den Look erreicht. Alle vier Wege nutzen dieselbe Stimme, dieselbe Zeitachse und dieselben Prüfschritte und lassen sich in einem Video mischen: Die HTML-Seite ist immer der Rahmen, Python- und Blender-Shots laufen darin als Bildfolge.

| Weg | Stärke | Typische Szenen | Renderzeit | Anleitung |
|---|---|---|---|---|
| **2D, HTML-Szenen** | klar, scharf, Änderungen billig | Abläufe, Schritte, Zahlen, Vergleiche, Produktfoto mit Text, Software, Prinzipschema als SVG | Minuten | `weg-html.md` |
| **3D im Browser, Three.js** | sauberes Studio-3D, Kamerafahrt, Licht und Schatten | Produkt im Raum, Explosionsansicht aus glTF, Logo, abstrakte 3D-Welt | Minuten | `weg-threejs.md` |
| **Grafik-Shots, Python** | Daten und Mathematik, auf Wunsch handgezeichnet | Kurve, die sich zeichnet, wachsende Balken, Funktionen, Skizzenlook | Sekunden | `weg-python.md` |
| **3D, Blender** | Fotorealismus | Glas, Flüssigkeit, Material in Nahaufnahme, CAD mit vielen Teilen, Licht im Raum | Stunden | `weg-blender.md` |

- **Keine Szene braucht Raum:** 2D, bei Daten mit Python-Shots.
- **Das Produkt und sein Aufbau sind die Botschaft:** Three.js. Blender nur, wenn der Look echtes Raytracing braucht (Glas, Spiegelungen im Raum, Materialnahaufnahme) und die Renderzeit von Stunden vertretbar ist. Oft genügt ein einzelner Blender-Shot an der richtigen Stelle.
- **3D braucht eine Vorlage:** ein glTF- oder CAD-Modell oder gute Referenzbilder aus mehreren Winkeln. Ohne Modell wird die Form stilisiert nachgebaut und ist nicht masstreu. Das dem Nutzer vor dem Start sagen und im Konzept festhalten. Ein organisches oder textiles Produkt ohne 3D-Daten wird im 2D-Weg als freigestelltes Foto mit Prinzipschema gezeigt. Ein grober Nachbau schadet dem Produkt mehr, als er erklärt.
- **Motion Canvas und Remotion** sind Programme für denselben Zweck wie der 2D-Weg (Szenen aus Code, Zeit als Funktion). Der 2D-Weg deckt das ohne Installation ab. Remotion lohnt sich erst für Serien gleicher Videos aus Daten in einem bestehenden React-Projekt und verlangt für Firmen ab einer gewissen Grösse eine kostenpflichtige Lizenz. Nur auf ausdrücklichen Wunsch und nach Prüfung der aktuellen Lizenzbedingungen.
- **Manim** (Python, Formelumformungen) ist nicht installiert. matplotlib reicht für fast alles, siehe `weg-python.md`.

### Filmlook statt Folienlook

Ein Video wirkt wie eine Präsentation, wenn Text auf ruhigem Hintergrund erscheint und Szenen nacheinander einblenden. Es wirkt wie ein Film, wenn eine Kamera da ist, Licht, Tiefe und Schnitt. Für jeden Weg:

1. **Die Kamera bewegt sich, nicht nur die Elemente.** Jede Szene hat eine langsame Fahrt oder einen Zoom über ihre ganze Länge. Im 2D-Weg Ebenen in unterschiedlichem Tempo verschieben (Vordergrund schneller als Hintergrund), das ergibt Tiefe.
2. **Einstellungsgrössen wechseln:** Totale, Halbnah, Detail. Zwei Szenen mit gleichem Bildausschnitt hintereinander wirken wie eine Folie.
3. **Schnitt mit Absicht.** Zwischen zwei Einstellungen desselben Motivs hart schneiden, überblenden nur bei Orts- oder Themenwechsel. Ein Überblenden zwischen zwei Ansichten desselben Produkts sieht geisterhaft aus.
4. **Licht und Tiefe.** Vordergrund, Motiv, Hintergrund. Schatten, Nebel oder Unschärfe trennen die Ebenen. Licht darf aufgehen, statt dass das Bild einfach erscheint.
5. **Das Bild erzählt, der Text setzt das Stichwort.** Keine Aufzählungen als Hauptinhalt. Pro Szene ein Motiv, das sich bewegt, Text klein daneben.
6. **Textur und Farbe konsequent.** Eine Farbstimmung für das ganze Video, feines Korn und leichte Vignette (in der Three.js-Vorlage eingebaut, im 2D-Weg übernehmbar), gerundete statt harte Kanten.
7. **Bewegung mit Gewicht.** Elemente laufen weich aus (`ease`), Kamerafahrten gleichmässig. Nichts springt, nichts steht ganz still.

Das Werkzeug dem Nutzer mit einem Satz Begründung nennen, bei mehreren Wegen pro Szene. Dann:

1. `bash "SKILL/scripts/umgebung_pruefen.sh"` laufen lassen. Fehlt etwas, das der gewählte Weg braucht, dem Nutzer sagen, was fehlt, und vor einer Installation fragen.
2. Die Anleitungen der gewählten Wege lesen, immer auch `references/weg-html.md`, weil die HTML-Seite der Rahmen ist (ausser im reinen Blender-Weg mit `schnitt.py`). Dazu `references/stimme-und-ton.md`. Ergeben sich weitere Fragen an den Nutzer (zum Beispiel zu CAD-Daten oder Zahlenquellen), diese jetzt stellen.

## 3. Konzept, Aussagen, Sprechertext

`SKILL/assets/konzept_vorlage.md` in den Projektordner kopieren und ausfüllen. Das Konzept enthält Eckdaten, die Liste der Aussagen mit Quelle, das Storyboard und den Sprechertext.

**Aussagen prüfen, bevor sie ins Video kommen.** Jede Sachaussage (Zahl, Vergleich, Eigenschaft, Zulassung) braucht eine Quelle, die du gelesen hast. Gibt der Nutzer eine Aussage ausdrücklich vor, ohne Unterlage, als Quelle «Vorgabe des Nutzers» eintragen und bei der Übergabe erwähnen. Wo möglich den Originalwortlaut der Quelle verwenden. Was nicht belegt ist, kommt in den Abschnitt «Was das Video nicht sagt». Typische Fallen: Superlative («das erste», «das einzige»), «patentiert» für das ganze Produkt, wenn nur ein Teil patentiert ist, Messwerte ohne Prüfung, Studienergebnisse ohne Angabe der Studiengrösse. Bei Medizinprodukten, Finanz- und Rechtsthemen im Konzept vermerken, dass eine fachliche Freigabe vor der Veröffentlichung nötig ist, und Einschränkungen als Fussnote ins Bild nehmen.

**Sprechertext schreiben.** Kurze Sätze, ein Gedanke pro Satz, für das Ohr geschrieben. Pro Szene ein bis drei Sätze. Der Text im Bild wiederholt nicht den ganzen Satz, sondern setzt das Stichwort: pro Textelement höchstens zwei Zeilen und wenige Wörter, eine Aufzählung höchstens drei kurze Punkte. In Deutsch für Schweizer Kunden «ss» statt «ß» schreiben. Projektregeln zum Schreibstil (etwa eine AGENTS.md) gehen vor.

Den Sprechertext als `script.json` anlegen (Vorlage: `SKILL/assets/script_vorlage.json`). Diese Datei ist die massgebende Fassung, das Storyboard im Konzept wird bei Änderungen nachgeführt. Jede Szene bekommt eine `id` aus Kleinbuchstaben, Ziffern und Unterstrich, beginnend mit einem Buchstaben. Dieselbe id heisst später die HTML-Szene oder der Blender-Shot. Braucht das Bild einer Szene länger als ihr Text, bekommt die Szene das Feld `"pause": 2.0` (Sekunden nach dem letzten Satz).

**Freigabe 1:** Konzept mit Storyboard und Sprechertext dem Nutzer zeigen und auf sein Okay warten.

## 4. Stimme zuerst

```bash
python3 "SKILL/scripts/stimme.py" --stimmen                                   # welche Stimmen gibt es?
python3 "SKILL/scripts/stimme.py" --proben "Ein typischer Satz aus dem Video." --out build/stimmproben --voices "Petra (Premium),Anna (Premium)"
python3 "SKILL/scripts/stimme.py" script.json build --name Projektname        # Stimme, Zeitachse, Untertitel
```

- Beim ersten Video eines Projekts zwei bis vier **Stimmproben** erzeugen und den Nutzer wählen lassen. Du kannst nicht hören. Ob eine Stimme angenehm ist, entscheidet der Mensch.
- **Marken- und Fremdwörter** sprechen Computerstimmen oft falsch aus. Dafür gibt es in `script.json` das Feld `say`: Es ersetzt nur die Aussprache, die Untertitel behalten die richtige Schreibweise. Bei heiklen Wörtern zwei bis vier Schreibvarianten als Proben erzeugen und wählen lassen.
- Das Ergebnis `build/timeline.json` enthält für jede Szene Beginn und Ende und für jeden Satz Beginn und Dauer. Das Bild richtet sich danach. Ändert sich später der Text, läuft `stimme.py` neu und die Zeiten verschieben sich mit.

## 5. Bild bauen

Nach der Anleitung des gewählten Wegs arbeiten. Für beide Wege gilt dieselbe Schleife:

1. Eine Szene bauen.
2. **Standbilder** an zwei bis drei Zeitpunkten rendern und selbst ansehen (Bilddatei mit dem Read-Werkzeug öffnen).
3. Eine **nummerierte Fehlerliste** schreiben: Was sieht falsch, unecht, unlesbar oder unruhig aus? Ehrlich sein. Die Frage ist nicht «läuft das Skript», sondern «würde ein Gestalter das so abgeben».
4. Nur die Punkte der Liste beheben, neu rendern, wieder ansehen. Nicht neu anfangen.
5. Erst wenn die Szene stimmt, die nächste.

Dem Nutzer bei eigenem Feedback höchstens ein bis zwei Änderungen pro Runde zumuten und danach ein neues Standbild zeigen.

**Freigabe 2**, bevor ein langer Render startet:

- **Blender und gemischt mit Blender:** je ein bis zwei Standbilder pro Shot zu einem Kontaktbogen zusammensetzen und dem Nutzer schicken (Datei senden oder Pfad nennen). Dazusagen, dass Texttafeln und Ton erst im Schnitt dazukommen.
  `python3 "SKILL/scripts/kontaktbogen.py" build/freigabe.jpg <bild1> <bild2> ...`
- **2D, Three.js und Python-Shots:** Der Render dauert nur Minuten. Statt Standbildern gleich ein Entwurfsvideo rendern, selbst prüfen und zeigen.

## 6. Rendern und schneiden

Die Befehle stehen in der Anleitung des jeweiligen Wegs. Für lange Render gilt:

- Vorher die Dauer messen und dem Nutzer nennen. Dauert es länger als etwa eine Viertelstunde, kurz sein Okay abwarten, sofern er nicht ohne Rückfragen arbeiten lässt.
- Im Hintergrund starten und in der Zwischenzeit weiterarbeiten.
- Einzelbilder aus Blender in einen Ordner ausserhalb von Cloud-Laufwerken (Google Drive, OneDrive, iCloud) legen, der nicht von selbst geleert wird, zum Beispiel `~/Videoarbeit/<Projekt>/frames`. Ins Projekt kommen nur Skripte, Konzept, Ton und fertige Videos. 2D und Three.js legen keine Einzelbilder ab, Python-Shots nur wenige und kleine.

Mit Musik immer zwei Fassungen abgeben, eine mit Musik und eine nur mit Stimme. Ob die Musik gefällt, kannst du nicht beurteilen.

## 7. Prüfen

```bash
python3 "SKILL/scripts/pruefen.py" video/Projekt.mp4 --out build/pruefung --voll 12.5 24.0
```

Der Bericht nennt Länge, Auflösung, Lautheit (Ziel -16 LUFS), Schwarzbilder und Stille. Den Kontaktbogen ansehen und zusätzlich **Vollbilder** an den heiklen Stellen: überall, wo Text über hellem oder unruhigem Bild liegt, wo Teile sich berühren oder durchdringen könnten, bei Nahaufnahmen und am Schlussbild. Ein Kontaktbogen in Briefmarkengrösse verbirgt genau die Fehler, die später auffallen. Die Liste typischer Fehler und ihrer Ursachen steht in `references/pruefung-und-fehlerbilder.md`.

Gibt es zwei Fassungen, das Bild an einer prüfen und den Bericht (Lautheit) für beide laufen lassen.

Den Ton kannst du nicht hören. Als grobe Kontrolle die Stimme zurück in Text wandeln und mit dem Sprechertext vergleichen (siehe `references/stimme-und-ton.md`). Das fängt verschluckte Wörter, beweist aber keine schöne Aussprache.

Zum Schluss den Text im Bild noch einmal gegen die Aussagenliste im Konzept lesen.

## 8. Übergabe

Die Untertiteldatei `build/<name>.srt` neben das Video in `video/` kopieren. Das fertige Video dem Nutzer schicken oder den Pfad nennen. In der Antwort steht zuerst, was er selbst prüfen muss, weil du es nicht kannst: wie die Stimme klingt, wie Markennamen ausgesprochen werden, ob die Musik passt. Danach knapp: was geprüft wurde, was offen ist (fehlende Freigaben, nicht masstreue Geometrie, Ersatzschrift, verwendete Logos) und wo die Quelldateien liegen. Nichts als geprüft bezeichnen, was nicht geprüft wurde.

Führt das Projekt ein Logbuch oder eigene Regeln, diese befolgen. Im Konzept nachtragen, wie das Video neu gebaut wird (Befehle, Renderzeit, Ort der Einzelbilder), damit die nächste Fassung nicht bei null beginnt.

## Änderungen an einem bestehenden Video

Immer nur den betroffenen Teil neu erzeugen:

- **Text im Bild, Musik:** HTML-Seite neu rendern (Minuten, auch bei Three.js), Blender nur neu schneiden.
- **Sprechertext oder Stimme:** `stimme.py` neu, danach das Bild. Im 2D- und Three.js-Weg folgen die Szenen der neuen Zeitachse von selbst. Python-Shots neu rendern (Sekunden). In Blender ändern sich die Shot-Längen: betroffene Shots neu rendern.
- **Aussehen einer Szene:** nur diesen Shot neu rendern, die anderen Bildfolgen bleiben.

Vorher prüfen, ob die Einzelbilder noch vorhanden sind. Fehlen sie, ist ein voller Render nötig. Das dem Nutzer mit der geschätzten Dauer sagen, bevor der Render startet.

## Ablage im Projektordner

```
Konzept <Projekt>.md      Konzept, Aussagen, Storyboard, Befehle zum Neubauen
script.json               Sprechertext (massgebend)
szenen.html               HTML-Szenen (2D und Three.js), Rahmen für alle Bildfolgen
python/shots.py           Grafik-Shots mit matplotlib
blender/szene.py          Blender-Shots
schnitt.json              Schnittliste für den Blender-Weg (im Projektordner, nicht in blender/)
assets/                   Fotos, Logos, Schriften, Modelle (.glb), three/ (Kopie aus SKILL/assets/three)
build/                    Zwischenergebnisse: voice.wav, timeline.json, timeline.js, Untertitel, Musik,
                          Stimmproben, Standbilder, Prüfbilder
video/                    fertige MP4 und Untertiteldatei
```

## Skripte

| Skript | Zweck |
|---|---|
| `umgebung_pruefen.sh` | zeigt, welche Werkzeuge vorhanden sind |
| `stimme.py` | Stimmproben, Sprecherstimme, Zeitachse, Untertitel |
| `musik.py` | rechnerisch erzeugtes Musikbett |
| `ton_mischen.py` | Stimme und Musik mischen (HTML-Seite) |
| `render_html.mjs` | HTML-Szenen zu Standbildern oder MP4 (2D, Three.js, Rahmen für Python- und Blender-Bildfolgen) |
| `render_shots.sh` | Blender-Shots rendern |
| `schnitt.py` | Blender-Shots ohne HTML-Seite mit Text, Stimme und Musik schneiden |
| `kontaktbogen.py` | Standbilder zu einer Übersicht zusammensetzen |
| `pruefen.py` | Bericht, Kontaktbogen und Vollbilder zu einem fertigen Video |

Jedes Skript erklärt seine Optionen im Kopfkommentar.

## Vorlagen

| Vorlage in `SKILL/assets/` | Zweck |
|---|---|
| `konzept_vorlage.md`, `script_vorlage.json` | Konzept und Sprechertext |
| `szenen_vorlage.html` | 2D-Szenen |
| `threejs_szenen_vorlage.html` und Ordner `three/` | 3D im Browser, mit 2D-Szenen mischbar, Filmlook-Ebene eingebaut |
| `python_shot_vorlage.py` | Grafik-Shots mit matplotlib, Skizzenstil |
| `blender_szene_vorlage.py`, `schnitt_vorlage.json` | Blender-Shots und Schnitt |
