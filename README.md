# Skill «video-erstellen»

Ein Skill für Claude, der Werbe-, Produkt- und Erklärvideos als fertiges MP4 erstellt: mit Sprecherstimme, Untertiteln und Musikbett, vom Briefing über Konzept und Sprechertext bis zum geprüften Video.

Das Video entsteht aus Code. Ob es am Ende wie ein Animationsfilm oder wie eine Präsentation wirkt, hängt vor allem am passenden Werkzeug. Der Skill wählt es nach Inhalt und gewünschtem Look:

| Weg | Wofür | Renderzeit |
|---|---|---|
| **2D mit HTML-Szenen** | Abläufe, Anwendungsschritte, Zahlen, Vergleiche, Produktfotos | Minuten |
| **3D im Browser mit Three.js** | Produkt im Studio, Kamerafahrt, Explosionsansicht aus einem glTF-Modell | Minuten |
| **Grafik-Shots mit Python** | Kurven, die sich zeichnen, Daten, Mathematik, auf Wunsch im handgezeichneten Skizzenlook | Sekunden |
| **3D mit Blender** | Fotorealismus: Glas, Material in der Nahaufnahme, CAD mit vielen Teilen | Stunden |

Die Wege lassen sich in einem Video mischen. Dazu kommen Regeln für den Filmlook: Die Kamera bewegt sich, die Einstellungsgrössen wechseln, zwischen zwei Ansichten desselben Motivs wird hart geschnitten statt überblendet.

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

- **Blender** nur für den fotorealistischen 3D-Weg. Kostenlos auf [blender.org](https://www.blender.org). Claude kann es auf Wunsch auch installieren und bedient es dann selbst.
- **ffmpeg** für den Schnitt, zum Beispiel mit `brew install ffmpeg`.
- **Python 3** mit Pillow, für die Python-Shots zusätzlich matplotlib.
- **Node.js 22** und **Google Chrome** für den 2D- und den Three.js-Weg. Three.js selbst liegt im Skill bei, es braucht kein Internet.
- **Stimme:** auf dem Mac die eingebauten Stimmen, optional Onlinestimmen über edge-tts oder ElevenLabs mit eigenem Konto. Mit ElevenLabs schreibt Claude zu jedem Satz eine Regieanweisung (Tonfall, Betonung, Pausen) und lässt zuerst eine Hörprobe freigeben.

Das Skript `video-erstellen/scripts/umgebung_pruefen.sh` zeigt, was vorhanden ist und was fehlt. Es installiert nichts.

## Gut zu wissen

- Der Skill fragt vor zwei Schritten nach: nach dem Konzept mit Sprechertext und nach den ersten Standbildern. So muss nie ein langer Render wegen einer falschen Aussage wiederholt werden.
- Ohne CAD- oder glTF-Daten wird das Produkt aus Fotos und Broschüre nachgebaut. Das sieht gut aus, ist aber nicht masstreu.
- Aussagen im Video sollten vor einer Veröffentlichung fachlich geprüft werden. Computerstimme und erzeugte Musik eignen sich für Entwürfe; für die Endfassung eine professionelle Stimme und lizenzierte Musik einsetzen.

## Lizenz

MIT-Lizenz, siehe [LICENSE](LICENSE). Der Skill darf frei genutzt, angepasst und weitergegeben werden, solange der Lizenzhinweis erhalten bleibt.

Mitgeliefert ist ein Auszug aus [Three.js](https://threejs.org) (Version 0.187), ebenfalls unter MIT-Lizenz, siehe [`video-erstellen/assets/three/LICENSE`](video-erstellen/assets/three/LICENSE).

## Fragen

José Näf, [InnoSpark Lab](https://www.innosparklab.com/)
