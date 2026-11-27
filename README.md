# Skill «video-erstellen»

Ein Skill für Claude, der Werbe-, Produkt- und Erklärvideos als fertiges MP4 erstellt: mit Sprecherstimme, Untertiteln und Musikbett, vom Briefing über Konzept und Sprechertext bis zum geprüften Video.

Das Video entsteht aus Code. Je nach Inhalt wählt der Skill den passenden Weg:

- **3D mit Blender:** Produkt im Raum, Explosionsansicht, Schnittbild, Material und Mechanik.
- **2D mit HTML-Szenen:** Abläufe, Anwendungsschritte, Zahlen, Vergleiche, Produktfotos.
- **Gemischt:** ein 2D-Video mit einzelnen 3D-Szenen.

Vorgestellt an der 36. KI-Erfa am 27. November 2026 von José Näf, InnoSpark Lab.

## Installieren

**Claude Code (Desktop-App oder Terminal)**

1. Dieses Repo herunterladen («Code» → «Download ZIP») oder klonen.
2. Den Ordner `video-erstellen` nach `~/.claude/skills/` kopieren.
3. Claude neu starten. Danach genügt ein Satz wie «Mach mir ein Erklärvideo zu unserem Produkt».

**Claude.ai (Web oder App)**

1. Die Datei [`video-erstellen.skill`](video-erstellen.skill) herunterladen.
2. In Claude in den Einstellungen bei den Skills hochladen.

## Was es auf dem Rechner braucht

- **Blender** für den 3D-Weg. Kostenlos auf [blender.org](https://www.blender.org). Claude kann es auf Wunsch auch installieren und bedient es dann selbst.
- **ffmpeg** für den Schnitt, zum Beispiel mit `brew install ffmpeg`.
- **Python 3** mit Pillow, für den 2D-Weg zusätzlich **Node.js 22** und Google Chrome.
- **Stimme:** auf dem Mac die eingebauten Stimmen, optional die Onlinestimmen über edge-tts.

Das Skript `video-erstellen/scripts/umgebung_pruefen.sh` zeigt, was vorhanden ist und was fehlt. Es installiert nichts.

## Gut zu wissen

- Der Skill fragt vor zwei Schritten nach: nach dem Konzept mit Sprechertext und nach den ersten Standbildern. So muss nie ein langer Render wegen einer falschen Aussage wiederholt werden.
- Ohne CAD-Daten baut Blender das Produkt aus Fotos und Broschüre nach. Das sieht gut aus, ist aber nicht masstreu.
- Aussagen im Video sollten vor einer Veröffentlichung fachlich geprüft werden. Computerstimme und erzeugte Musik eignen sich für Entwürfe; für die Endfassung eine professionelle Stimme und lizenzierte Musik einsetzen.

## Lizenz

MIT-Lizenz, siehe [LICENSE](LICENSE). Der Skill darf frei genutzt, angepasst und weitergegeben werden, solange der Lizenzhinweis erhalten bleibt.

## Fragen

José Näf, [InnoSpark Lab](https://www.innosparklab.com/)
