# Grafik-Shots mit Python: Daten, Mathematik, Skizzenlook

Python zeichnet mit matplotlib einzelne Shots als Bildfolge. Die Bildfolge läuft in einer HTML-Szene (2D- oder Three.js-Weg), Titel und Text liegen als HTML darüber. Das ist der Weg für alles, was sich aus Zahlen aufbaut: Kurven, die sich zeichnen, Balken, die wachsen, Verteilungen, Funktionen, geometrische Konstruktionen. Mit `STIL = "skizze"` sieht die Grafik von Hand gezeichnet aus, was ein Erklärvideo wärmer und weniger nach Präsentation wirken lässt.

Getestet: 199 Bilder in 1080p in 2,6 Sekunden (sieben Prozesse parallel), Skizzenstil reproduzierbar (dasselbe Bild zweimal gerendert ist identisch, Achsen und aufgedeckte Kurve zittern nicht von Bild zu Bild).

## Wann Python statt SVG im HTML

- **Python:** echte Datenreihen, Achsen mit Skalen, mathematische Kurven, viele Datenpunkte, Skizzenlook. Die Daten können aus CSV oder Excel kommen (`pandas`, falls installiert).
- **SVG im HTML:** einfache Schemas, ein Zähler, ein Fortschrittsring, wenige Balken. Bleibt in einer Datei und ist schneller angepasst.

## Schritte

```bash
mkdir -p python && cp "SKILL/assets/python_shot_vorlage.py" python/shots.py
python3 python/shots.py --timeline build/timeline.json --out build/stills --shot kurve --still 1.0 4.0
python3 python/shots.py --timeline build/timeline.json --out frames                 # alle Shots
node "SKILL/scripts/render_html.mjs" video szenen.html video/Projekt.mp4 --audio build/voice.wav
```

In der HTML-Szene:

```html
<section class="s l" id="kurve">
  <img class="a" id="k_film" style="inset:0;width:1920px;height:1080px">
  <div class="a x" id="k_t" style="left:120px;top:90px;font-size:100px">Nachfrage wächst</div>
</section>
```
```js
kurve(t,s,d){ folge($('k_film'),'frames/kurve/kurve_%04d.png',t,30); show($('k_t'),r(t,.15,.7),30); },
```

Die Standbilder aus `--still` haben einen durchsichtigen Hintergrund. Zum Beurteilen darum das Standbild der HTML-Seite rendern, nicht nur die PNG ansehen.

## Regeln

- **Shot heisst wie die Szene.** Die Funktion `shot_<id>` und der Eintrag in `SHOTS` tragen die id aus `script.json`. Die Länge kommt aus der Zeitachse: Szenenlänge plus Überblendung, beim letzten Shot plus Standzeit. Ändert sich die Stimme, den Shot neu rendern (Sekunden).
- **Reine Funktion der Zeit.** Jede Shot-Funktion baut das ganze Bild aus `t` neu, mit `s`, `d`, `D` wie in der HTML-Seite. Bewegung an die Sätze hängen: `eio((t - s[0]) / d[0])` zeichnet die Kurve genau während des ersten Satzes.
- **Bildrate gleich wie beim Video-Render.** `FPS` in `shots.py`, `folge(..., 30)` in der Szene und `--fps` von `render_html.mjs` stimmen überein.
- **Hintergrund durchsichtig, Text im HTML.** Python zeichnet Achsen, Linien und Zahlen. Titel und Fussnote stehen in der HTML-Seite, dort sind Schrift und Farben der Marke gesetzt. Für Achsenbeschriftungen gilt dieselbe Mindestgrösse wie überall: 28 px, in matplotlib `labelsize=30`.
- **Echte Daten mit Quelle.** Eine Kurve ist eine Sachaussage. Die Zahlen kommen aus einer gelesenen Quelle und stehen in der Aussagenliste des Konzepts. Die Beispielwerte der Vorlage ersetzen.
- **Zahlen zählen hoch**, wie im 2D-Weg, und erscheinen erst mit dem Satz, der sie nennt.
- **Einzelbilder** wie im 3D-Weg ausserhalb von Cloud-Laufwerken ablegen, wenn sie gross werden, und im Projekt `frames` als symbolischen Link anlegen. Kurze Shots dürfen im Projekt liegen.

## Skizzenstil

`STIL = "skizze"` schaltet `plt.xkcd()` ein: leicht gewellte Linien, wie mit dem Stift gezogen. Was sich nicht verändert (Achsen, fertige Linien), bleibt von Bild zu Bild ruhig. **Eine Linie, die wächst, würde dagegen bei jedem Bild neu gewellt und zittern.** Darum wachsende Linien und Flächen immer ganz zeichnen und nur aufdecken: ein Rechteck als Clip, das mit der Zeit breiter wird (`set_clip_path`, siehe `shot_kurve` in der Vorlage). Dasselbe gilt für Balken: in voller Höhe zeichnen und von unten aufdecken. Die Vorlage nimmt die typische Comic-Schrift heraus und setzt die Systemschrift, damit die Grafik zur Marke passt. Für einen stärker gezeichneten Eindruck `scale` und `randomness` in `plt.xkcd(...)` erhöhen. Ganz gerade Linien: `STIL = "sauber"`.

## Manim

Manim ist eine Python-Bibliothek für mathematische Erklärvideos (Formeln, die sich umformen, geometrische Konstruktionen). Sie ist nicht installiert und braucht zusätzliche Systembibliotheken. Nur vorschlagen, wenn ein Video wirklich Formelumformungen oder viel Geometrie zeigt, und vor der Installation fragen. Für die Einbindung Manim Einzelbilder schreiben lassen (`--format png`), die Längen der Animationen aus `build/timeline.json` setzen und die Bildfolge mit `folge()` abspielen. Hinweis zum Stand: nicht getestet. In allen anderen Fällen reicht matplotlib.
