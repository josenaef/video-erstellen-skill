# 2D-Weg: HTML-Szenen

Das Video ist eine einzige HTML-Seite mit einer festen Bühne von 1920 x 1080 Pixeln. Jede Szene ist ein Abschnitt der Seite. Eine Funktion `seek(t)` stellt die ganze Seite auf einen Zeitpunkt. Der Renderer ruft `seek` für jedes Einzelbild auf, macht ein Bildschirmfoto und reicht es an ffmpeg weiter. Es braucht dafür nur Node 22, Chrome und ffmpeg, keine weiteren Pakete und keine Lizenz.

## Schritte

```bash
cp "SKILL/assets/szenen_vorlage.html" szenen.html         # in den Projektordner, daneben liegt build/ aus stimme.py
node "SKILL/scripts/render_html.mjs" still szenen.html build/stills 1.0 5.5 9.5
node "SKILL/scripts/render_html.mjs" video szenen.html video/Projekt.mp4 --audio build/voice.wav
```

Die Zeiten im Modus `still` sind Sekunden im ganzen Video. Die Szenengrenzen stehen in `build/timeline.json` und in der Ausgabe von `stimme.py`.

Mit Musik: einmal mit Stimme rendern, dann die gemischte Tonspur in eine Kopie einsetzen. Das Bild wird nicht neu gerendert.

```bash
python3 "SKILL/scripts/musik.py" build/musik.wav 64       # Länge: total aus timeline.json plus 2.2 s, aufgerundet
python3 "SKILL/scripts/ton_mischen.py" build/voice.wav build/musik.wav build/mix.wav
node "SKILL/scripts/render_html.mjs" video szenen.html video/Projekt_nur_stimme.mp4 --audio build/voice.wav
ffmpeg -y -v error -i video/Projekt_nur_stimme.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video/Projekt_mit_musik.mp4
```

Weitere Optionen von `render_html.mjs video`: `--fps 30`, `--size 1080x1920` (Hochformat), `--von 20 --bis 32` (nur einen Ausschnitt rendern, zum schnellen Ansehen einer Szene).

Das Video ist so lang wie die Zeitachse plus `--hold` (Standard 2,2 Sekunden Standzeit des Schlussbilds). In der letzten Sekunde blendet es ins Schwarz aus (`--fade 1`, mit 0 abschaltbar). Wer `--hold` ändert, gibt `ton_mischen.py` die neue Gesamtlänge mit `--laenge`. Eine längere Standzeit erzeugt Stille am Ende und ist kein Mittel, um auf eine Ziellänge zu kommen.

Alte Standbilder in `build/stills` vor einem neuen Durchgang löschen, wenn sich die Zeitachse geändert hat: Die Dateinamen tragen nur die Zeit.

Richtwert Renderzeit: rund 20 Bilder pro Sekunde, ein 90-Sekunden-Video ist in zwei bis drei Minuten fertig. Darum hier nicht sparen: nach jeder grösseren Änderung ein Entwurfsvideo rendern und mit `pruefen.py` ansehen.

## Die Grundregel: jedes Bild ist eine reine Funktion der Zeit

Der Renderer springt auf beliebige Zeitpunkte, in beliebiger Reihenfolge. Was die Seite bei `seek(12.5)` zeigt, muss immer gleich sein, egal was vorher war. Darum:

- Keine CSS-Transitions und keine CSS-Animationen. Jede Eigenschaft wird in der Szenenfunktion aus `t` berechnet und direkt gesetzt.
- Kein `setTimeout`, `setInterval`, `requestAnimationFrame`.
- Kein `Math.random()`. Für Streuung feste Formeln wie `(i*61.8)%380` verwenden.
- Jede Szenenfunktion setzt bei jedem Aufruf **alle** Eigenschaften, die sie je verändert, auch den Anfangszustand. Wer nur «ab Sekunde 3 einblenden» setzt, hat bei einem Sprung zurück ein falsches Bild.

Wird diese Regel verletzt, stimmen Standbilder und fertiges Video nicht überein, und Fehler lassen sich nicht mehr gezielt suchen.

## Aufbau der Vorlage

- Jede Szene ist `<section class="s" id="...">` mit derselben id wie in `script.json`. Fehlt zu einer Szene der Abschnitt oder die Funktion, meldet die Seite das beim Laden. Die drei Beispielszenen der Vorlage (`problem`, `loesung`, `schluss`) durch die eigenen ersetzen.
- `R` enthält pro Szene eine Funktion `(t, s, d, D)`: `t` Sekunden seit Szenenbeginn, `s[i]` Beginn von Satz i, `d[i]` Dauer von Satz i, `D` Szenenlänge. Gezählt wird ab 0: `s[0]` ist der erste Satz.
- Helfer: `r(t, a, dauer)` läuft ab Zeit `a` weich von 0 auf 1. `rio` ist an beiden Enden weich. `show(el, p, dy)` blendet ein Element mit leichtem Hochrutschen ein.
- Szenen blenden automatisch ineinander über (`XF`), die letzte bleibt stehen.

**Überschrift und Hauptmotiv erscheinen mit der Szene** (`r(t, .15)`), nicht erst mit dem ersten Satz. Sonst steht am Szenenbeginn ein leeres Bild. Stichwörter und Details hängen an den Sätzen.

**Bewegung an die Stimme hängen, nicht an feste Sekunden.** `r(t, s[1] + .2)` heisst: kurz nach Beginn des zweiten Satzes. Drei Stichworte im Takt eines Satzes: `[.35,.55,.78].forEach((f,i) => show(el[i], r(t, s[1] + d[1]*f, .4)))`. Ändert sich Text, Stimme oder Tempo, bleibt alles synchron. Nur wenn eine Szene mehr oder weniger Sätze bekommt, muss ihre Funktion angepasst werden.

## Gestaltung

- **Eine Aussage pro Szene.** Grosse Überschrift, wenig Text. Was der Sprecher sagt, muss nicht noch einmal ganz dastehen.
- **Schriftgrössen:** Überschriften 100 bis 160 px, Fliesstext 44 bis 66 px, nichts unter 28 px. Ränder 120 px. Kleiner ist im Video auf dem Handy nicht lesbar.
- **Farben und Schrift der Marke** als CSS-Variablen oben setzen. Hausschrift als Datei in `assets/` legen und per `@font-face` einbinden. Eine Schrift von einem Onlinedienst nachladen funktioniert, macht den Render aber vom Netz abhängig. In `window.ready` muss jede Schrift ausdrücklich geladen werden (`document.fonts.load('800 40px Name')`), sonst rendern die ersten Bilder mit Ersatzschrift.
- **Ruhe und Rhythmus:** helle und dunkle Szenen abwechseln, pro Szene ein Hauptmotiv. Elemente nacheinander einblenden, im Takt der Sätze.
- **Kamera statt Folie.** Szenen in Ebenen bauen (Hintergrund, Motiv, Text) und die Ebenen über die Szenenlänge unterschiedlich schnell verschieben, etwa Hintergrund `translateX(${-20*clamp(t/D)}px)`, Motiv `-50px`. Das wirkt wie eine Kamerafahrt mit Tiefe. Mehr in SKILL.md, «Filmlook statt Folienlook».
- **Nichts steht ganz still.** Ein langsamer Zoom von 3 Prozent über die Szenenlänge (`scale(1 + clamp(t/D)*.03)`) lässt ein Foto lebendig wirken.
- **Produktfotos** freigestellt als PNG mit weichem Schlagschatten (`filter: drop-shadow(...)`). Fotos nie verzerren. Zum Freistellen gibt es hier kein Werkzeug: den Nutzer um freigestellte Bilder bitten, oder ein Foto mit ruhigem Hintergrund unverändert in eine Karte mit runden Ecken setzen.
- **Software zeigen:** Screenshots als Bild einsetzen und auf den Bereich zoomen, um den es geht. Ein ganzer Bildschirm ist im Video unlesbar. Oft wirkt eine vereinfacht nachgebaute Oberfläche (wenige Felder, grosse Schrift, ein hervorgehobener Knopf) klarer als der echte Screenshot. Als Nachbau erkennbar halten und keine erfundenen Funktionen zeigen.
- **Erklärgrafiken als SVG** direkt in der Seite: Schichtaufbau, vereinfachter Querschnitt, Diagramm, Zähler, Fortschrittsring, Kurve, die sich zeichnet (`pathLength="1"` und `stroke-dashoffset` von 1 nach 0). Ein Schema als «schematische Darstellung» beschriften. Den Innenaufbau nur nach einer Unterlage des Nutzers zeichnen, nicht erfinden.
- **Anwendung am Menschen:** ohne Fotos der Anwendung die Schritte als Piktogramme oder mit dem Produktfoto zeigen. Menschen werden nicht gezeichnet oder nachgebaut.
- **Zahlen zählen hoch** statt einfach zu erscheinen: `el.textContent = Math.max(1, Math.round(wert * r(t, a, .9)))`. Das Element erst mit dem Zählen einblenden und kurz zählen lassen. Ein Standbild mit «0» oder einem halben Wert neben der Aussage liest sich wie eine falsche Angabe.
- **Fussnoten** für Studien und Einschränkungen unten in der Szene, lesbar und so lange sichtbar wie die Aussage.

## Bildfolgen einbetten (gemischter Weg)

Ein Blender-Shot oder ein Python-Shot (`weg-python.md`) läuft als Bildfolge in einer HTML-Szene, Text und Grafik liegen darüber. Für 3D ohne Bildfolge, direkt in der Seite, siehe `weg-threejs.md`. Am Beispiel eines Blender-Shots:

```html
<section class="s d" id="aufbau">
  <img class="a" id="au_film" style="inset:0;width:1920px;height:1080px">
  <div class="a x" id="au_t" style="left:120px;top:110px;font-size:100px">So ist es aufgebaut</div>
</section>
```
```js
aufbau(t,s,d){ folge($('au_film'),'frames/aufbau/aufbau_%04d.png',t,24); show($('au_t'),r(t,s[0]+.2)); }
```

- `folge(img, muster, t, fps)` zeigt das zur Zeit passende Einzelbild, `seek` wartet, bis es geladen ist. `fps` ist die Bildrate, mit der Blender gerendert hat.
- Den Shot in Blender mit `--timeline build/timeline.json` rendern. Dann ist er genau so lang wie die Szene samt Überblendung, und er passt sich einer geänderten Stimme beim nächsten Render an.
- Das Video mit derselben Bildrate rendern wie die Shots (`--fps 24`), sonst ruckelt die Bewegung leicht.
- Der Pfad gilt relativ zur HTML-Datei. Liegen die Einzelbilder ausserhalb des Projekts, im Projekt einen symbolischen Link anlegen: `ln -s ~/Videoarbeit/Projekt/frames frames`.
- **Vor dem langen Render:** Fehlt die Bildfolge, meldet die Seite «Bild fehlt». Für den Aufbau der Szene und die Freigabe den Shot zuerst klein vorrendern (`SCALE=0.25 ... render_shots.sh`, wenige Minuten). Der Endrender ersetzt die Bilder später im selben Ordner.

**Beschriftung, die einem Bauteil folgt.** Blender schreibt für angemeldete Punkte die Bildposition jedes Einzelbilds in `track_<shot>.js` (siehe `weg-blender.md`, Abschnitt 8):

```html
<script src="frames/aufbau/track_aufbau.js"></script>        <!-- vor dem Hauptskript einbinden -->
<div class="a h" id="au_lab" style="font-size:40px;transform:translate(24px,-70px)">Kern</div>   <!-- in der Szene -->
```
```js
// in der Szenenfunktion: Bild i des Shots, Position in Pixeln der Bühne
const p=TRACK.aufbau.kern, i=Math.min(p.length-1,Math.floor(t*24));
$('au_lab').style.left=p[i][0]+'px'; $('au_lab').style.top=p[i][1]+'px'; $('au_lab').style.opacity=r(t,s[0]+.5);
```

## Hochformat und weitere Fassungen

Für 9:16 eine zweite HTML-Datei mit eigener Anordnung anlegen (Bühne 1080 x 1920, Elemente untereinander statt nebeneinander) und mit `--size 1080x1920` rendern. Stimme und Zeitachse bleiben dieselben. Damit die Szenenfunktionen nicht doppelt gepflegt werden, das Skript am Ende der Seite in eine Datei `szenen.js` auslagern, die beide HTML-Dateien einbinden. Die ids der Elemente müssen dann in beiden Dateien gleich heissen. Nicht einfach das Querformat beschneiden, Text und Motiv fallen sonst aus dem Bild.

Untertitel liegen als `build/<name>.srt` vor und werden bei der Übergabe neben das Video kopiert. Die meisten Plattformen nehmen die Datei direkt an. Eingebrannte Untertitel nur auf Wunsch, sie konkurrieren mit dem Text im Bild. Dafür braucht ffmpeg den Filter `subtitles`, der nicht in jeder Installation enthalten ist (`ffmpeg -filters | grep subtitles`). Fehlt er, die Untertitel als eigene HTML-Ebene bauen: ein Element am unteren Rand, dessen Text `seek` aus den Satzzeiten der Zeitachse setzt.
