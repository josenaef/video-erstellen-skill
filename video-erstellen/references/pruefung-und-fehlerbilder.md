# Prüfung und typische Fehlerbilder

## Vorgehen

1. `python3 "SKILL/scripts/pruefen.py" video/Projekt.mp4 --out build/pruefung` laufen lassen und den Bericht lesen.
2. Den Kontaktbogen öffnen: Stimmt die Abfolge, fehlt eine Szene, steht irgendwo ein leeres oder dunkles Bild?
3. Vollbilder an den heiklen Stellen erzeugen (`--voll 12.5 24.0 ...`) und einzeln ansehen. Heikel sind: jede Texttafel, jede Beschriftung, jede Stelle, an der sich Teile berühren, jede Nahaufnahme, Anfang und Ende jeder Überblendung, das Schlussbild.
4. Bei Bewegungen, die schiefgehen können (Zusammenfügen, Ausfahren), mehrere Bilder in kurzem Abstand ansehen, nicht nur eines.
5. Text im Bild Wort für Wort lesen: Tippfehler, Umlaute, Schreibweise der Marke, Übereinstimmung mit der Aussagenliste.
6. Eine nummerierte Fehlerliste schreiben und abarbeiten. Was nicht behoben wird, steht in der Übergabe.

Die ehrliche Frage bei jedem Bild: Würde das in einer Firmenpräsentation neben professionellem Material bestehen? Wenn nein, was genau stört?

## Was sich nicht automatisch prüfen lässt

- **Klang:** Stimme, Aussprache, Musik. Immer dem Nutzer überlassen und das ausdrücklich sagen.
- **Fachliche Richtigkeit** der Darstellung. Ein Mensch mit Produktkenntnis muss bestätigen, dass Aufbau und Funktion stimmen.
- **Rechte und Freigaben:** Logos, Marken, Musik, Aussagen. Im Konzept festhalten, was freigegeben ist und was nicht.

## Fehlerbilder im Bild

| Was man sieht | Wahrscheinliche Ursache | Abhilfe |
|---|---|---|
| Bild fast weiss, Flächen ausgefressen | zu viel Licht | globalen Lichtfaktor `LIGHT` senken, nicht jede Lampe einzeln |
| Nahaufnahme säuft im Dunkeln ab | Grundlicht erreicht das Detail nicht | kleines Zusatzlicht nahe der Kamera, nur diesen Shot neu rendern |
| Metallfläche schwarz oder fleckig | reines Metall ohne helles Gegenüber | Licht gegenüberstellen oder Metallwert senken |
| Flimmern, Funkeln auf Metall im Video | feine Struktur auf rauer Fläche, Spiegelung auf rauem Material | Struktur entfernen, `trace_max_roughness` begrenzen |
| Aussenseite eines Blechs dunkel, Innenseite hell | Materialseiten vertauscht | `flip=True` beim Profil |
| Objekt schwebt | kein Boden oder Objekt nicht aufgesetzt | Hohlkehle, Höhe prüfen. Schweben nur mit Absicht, etwa in der Explosionsansicht |
| Teile durchdringen sich beim Bewegen | Weg führt durch ein anderes Teil | Bewegung in zwei Etappen, Zwischenbilder ansehen |
| Hinter einer Öffnung ist nur eine Fläche zu sehen | Hilfsfläche verdeckt den Inhalt | Rückwand in Stücke teilen oder entfernen |
| Motiv klein und verloren im Bild | Kamera zu weit weg, Brennweite zu kurz | näher heran, längere Brennweite, Motiv füllt gut die halbe Bildhöhe |
| Weisse Schrift kaum lesbar | heller Bildteil dahinter | Text an ruhige dunkle Stelle setzen, dunkle Platte oder stärkerer Schatten, Hintergrund dunkler |
| Beschriftung zeigt ins Leere oder fehlt | Ankerpunkt ausserhalb des Bildes oder verdeckt | Punkt versetzen, Positionen der Track-Datei prüfen |
| Text ragt aus dem Bild oder bricht um | Zeile zu lang | kürzen, höchstens zwei Zeilen |
| Erste Bilder zeigen andere Schrift (2D) | Schrift nicht in `window.ready` geladen | `document.fonts.load(...)` für jede Schrift und jeden Schnitt ergänzen |
| Standbild und Video unterscheiden sich (2D) | Szenenfunktion hängt von Vorgeschichte ab | alle Eigenschaften bei jedem Aufruf setzen, keine CSS-Übergänge |
| Element bleibt nach einem Sprung sichtbar (2D) | Anfangszustand wird nicht gesetzt | Eigenschaft immer aus `t` berechnen, auch wenn sie 0 ist |
| Ruckeln an Shot-Grenzen | Kamera beschleunigt und bremst in jedem Shot | lineare Interpolation für Kamerafahrten |
| Schwarzbild mitten im Video | Bildfolge kürzer als geplant, Shot fehlt | Bildzahl jedes Shots prüfen, Render-Log lesen |

Fehlerbilder für 3D im Browser stehen in `weg-threejs.md`, für Python-Shots in `weg-python.md`. Die wichtigsten zusätzlich:

| Was man sieht | Wahrscheinliche Ursache | Abhilfe |
|---|---|---|
| 3D-Szene schwarz, Text sichtbar | `b.render()` fehlt in der Szenenfunktion | am Ende jeder 3D-Szenenfunktion rendern |
| Zwei Ansichten desselben Produkts geisterhaft übereinander | Überblendung zwischen zwei Einstellungen desselben Motivs | harter Schnitt (`HART` in der Three.js-Vorlage) |
| Skizzenlinie zittert, während sie wächst | Linie wird jedes Bild nur bis zur aktuellen Länge gezeichnet | ganze Linie zeichnen und mit einem Clip aufdecken |
| Grafik-Shot ruckelt oder ist zu kurz | Bildrate von Python-Shot und Video verschieden, Shot nach Stimmänderung nicht neu gerendert | gleiche `FPS`, `shots.py` neu laufen lassen |
| Video wirkt wie eine Präsentation | Kamera steht, gleiche Einstellungsgrösse, nur Text erscheint | SKILL.md, «Filmlook statt Folienlook» |

## Fehlerbilder im Ton

| Hinweis | Ursache | Abhilfe |
|---|---|---|
| Lautheit weit von -16 LUFS | Mischung ohne Normalisierung | über `ton_mischen.py` oder `schnitt.py` mischen |
| Stille mitten im Video | Szene länger als ihr Text | Satz ergänzen, Pausen anpassen oder Bild verkürzen |
| Stimme und Bild laufen auseinander | Shot-Längen nicht aus der Zeitachse, Text nach dem Render geändert | Shots mit `--timeline` neu rendern, Warnung von `schnitt.py` beachten |
| Transkript weicht stark vom Text ab | Stimme verschluckt oder verliest Wörter | Schreibweise im `say`-Feld ändern, Probe erzeugen |
| Musik überdeckt die Stimme (Rückmeldung des Nutzers) | Pegel zu hoch | `musik_pegel` senken |

## Fehler im Ablauf

- **`stimme.py` meldet «say antwortet nicht».** Die macOS-Sprachausgabe hängt gelegentlich. Das Skript versucht es selbst dreimal. Bleibt es dabei, kurz warten und neu starten, nicht mehrere Läufe gleichzeitig anstossen.

- **Alles gerendert, dann abgelehnt.** Standbilder vor dem langen Render zeigen.
- **Zwei Renderläufe gleichzeitig gestartet.** Bringt keine Zeit, nur Verwirrung. Nacheinander.
- **Einzelbilder im Cloud-Ordner.** Bremst Synchronisation und Render. Ausserhalb ablegen.
- **Einzelbilder verschwunden.** Temporäre Ordner werden geleert. Im Konzept festhalten, wie lange ein Neurender dauert.
- **Wegen einer Kleinigkeit alles neu gerendert.** Text und Ton brauchen nur einen neuen Schnitt, ein Shot nur seinen eigenen Render.
- **Neue Datei für jede Fassung.** Projektregeln beachten. Viele Projekte wollen Änderungen in der bestehenden Datei statt Kopien mit Zusätzen wie «_final».
