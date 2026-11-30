# 3D im Browser: Three.js

Three.js rendert 3D direkt in der HTML-Seite. Gerendert wird mit demselben `render_html.mjs` wie im 2D-Weg, mit Stimme, Zeitachse, `seek(t)` und Prüfung wie gewohnt. Ein 3D-Video ist darum in Minuten fertig statt in Stunden, und Text liegt als HTML scharf über dem Bild. Die Bibliothek liegt im Skill (`SKILL/assets/three`, Version 0.187, MIT-Lizenz), es braucht kein Internet und keine Installation.

Getestet auf einem Mac mit Apple-Chip und Chrome: Schatten, Spiegelungen, Kamerafahrt, Bildfolgen aus Python in derselben Datei. 1080p mit 30 Bildern pro Sekunde rendert mit rund 18 Bildern pro Sekunde, ein 60-Sekunden-Video in etwa zwei Minuten. Standbild und Videobild sind identisch.

## Wann Three.js, wann Blender

| Three.js | Blender |
|---|---|
| sauberes, stilisiertes 3D: Produkt im Studio, Logo, Teile, die sich bewegen, abstrakte Räume, Daten in 3D | Fotorealismus: Glas, Flüssigkeit, Licht im Raum, Material in der Nahaufnahme |
| schnelle Runden: Änderung sehen in Sekunden | Renderzeit in Stunden, dafür echtes Raytracing |
| glTF-Modell oder einfache Formen | CAD (STEP) mit vielen Teilen, komplexe Materialien |

Faustregel: Three.js zuerst. Reicht der Look nicht (Glas sieht nach Plastik aus, Licht wirkt flach), den einen Shot in Blender rendern und als Bildfolge einbetten.

## Schritte

```bash
cp -R "SKILL/assets/three" assets/three                              # Bibliothek ins Projekt, läuft offline
cp "SKILL/assets/threejs_szenen_vorlage.html" szenen.html
node "SKILL/scripts/render_html.mjs" still szenen.html build/stills 1.0 5.5 9.5
node "SKILL/scripts/render_html.mjs" video szenen.html video/Projekt.mp4 --audio build/voice.wav
```

Alles Weitere zum Rendern (Musik, Hochformat, Ausschnitt mit `--von` und `--bis`) wie in `weg-html.md`. Die Vorlage enthält zwei 3D-Szenen (`held`, `detail`) und eine 2D-Szene (`schluss`). 2D- und 3D-Szenen dürfen sich in derselben Datei beliebig abwechseln.

## Die Grundregel für 3D

Wie im 2D-Weg ist jedes Bild eine reine Funktion der Zeit. Für 3D heisst das:

- Jede Szenenfunktion setzt Kamera, Positionen, Drehungen und Lichtwerte bei jedem Aufruf aus `t` und ruft am Ende `b.render()`. Kein `setAnimationLoop`, kein `requestAnimationFrame`, keine `THREE.Clock`.
- Animationen aus einem Modell über `mixer.setTime(t)` setzen, nie über `mixer.update(dt)`.
- Keine Physik und kein Zufall. Streuung mit festen Formeln.
- Der Renderer braucht `preserveDrawingBuffer: true` (setzt `buehne()`), sonst nimmt `render_html.mjs` ein leeres Bild auf.

## Aufbau der Vorlage

- `buehne(canvas, {hg, boden})` baut Renderer, Szene, Kamera, Führungslicht mit weichem Schatten, Kantenlicht von hinten, Boden und Studio-Spiegelungen (`RoomEnvironment`, ohne HDRI-Datei). Jede 3D-Szene bekommt eine eigene Bühne. Chrome erlaubt rund 16 gleichzeitige WebGL-Bühnen: Bei mehr als etwa acht 3D-Szenen eine Bühne für mehrere Szenen teilen, indem der Canvas mit `sectionEl.prepend(canvas)` in die gerade sichtbare Szene gehängt wird. Dann aber keine Überblendung zwischen diesen Szenen, sondern harte Schnitte. Hinweis zum Stand: Das Teilen einer Bühne ist nicht getestet, die Vorlage mit eigenen Bühnen schon.
- `blick(cam, pos, ziel)` führt die Kamera über Position und Zielpunkt.
- `versatz(cam, f)` rückt das Motiv seitlich, ohne die Perspektive zu ändern (`f = .2`: ein Fünftel der Bildbreite nach rechts). So bleibt links Platz für Text, ohne dass Titel und Produkt sich überlagern.
- `rund(punkte, radius)` rundet die Ecken eines Profils für `LatheGeometry`. Harte Knicke wirken nach Computergrafik, gebrochene Kanten fangen das Licht.
- `produkt()` ist ein Platzhalter (Flasche). Durch das echte Modell ersetzen.
- `HART` listet Szenen, die hart einsetzen statt einzublenden, siehe Filmlook unten.
- `folge()` spielt Bildfolgen aus Python oder Blender in einer Szene ab, wie im 2D-Weg.
- `#film` legt Vignette und feines Korn über alles (`FILM.korn`, `FILM.vignette`, für helle Szenen `FILM.vignetteHell`). Das Korn wechselt mit jedem Bild über einen festen Startwert und bleibt darum reproduzierbar.

## Ein echtes Modell laden

Three.js liest glTF (`.glb`). Blender exportiert es aus jeder importierten Datei, auch aus STEP (siehe `weg-blender.md`, Abschnitt 2): Datei, Exportieren, glTF 2.0, Format «glTF Binary». Massstab: Meter. Das Modell nach `assets/modell.glb`.

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const modell=(await new GLTFLoader().loadAsync('assets/modell.glb')).scene;    // Modul-Skript: await ist erlaubt
modell.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
console.log(modell.children.map(o=>o.name));                                     // Teilnamen für die Animation
B.held.scene.add(modell);
```

`await` oben im Modul-Skript genügt. Die Seite setzt `window.ready` und `window.seek` dann erst, wenn das Modell geladen ist, und `render_html.mjs` wartet bis zu 60 Sekunden darauf.

Explosionsansicht: Teile über ihren Namen holen, Ausgangslage merken und in der Szenenfunktion aus `t` setzen:

```js
const deckel=modell.getObjectByName('oben'), deckelStart=deckel.position.clone();   // einmal, oben im Skript
deckel.position.copy(deckelStart).addScaledVector(new THREE.Vector3(0,1,0), .6*rio(t,s[0],1.2));   // in der Szenenfunktion
```

Getestet mit einer zweiteiligen `.glb` aus Blender 5.3 (Export headless, Teilnamen bleiben erhalten, Blender-Achsen werden richtig umgerechnet): Laden, Bewegen eines Teils über den Namen, Standbild und Video.

## Look: was ein 3D-Bild hochwertig macht

- **Lange Brennweite.** Sichtwinkel 25 bis 35 Grad (`PerspectiveCamera(28, ...)`), wie in der Produktfotografie. Weitwinkel verzerrt das Produkt.
- **Licht mit Absicht.** Führungslicht schräg von vorn oben mit weichem Schatten, Kantenlicht von hinten, Studio-Spiegelungen für Glanz. Ein Licht, das zu Beginn der Szene aufgeht (`key.intensity = 2.6*r(t,0,1.2)`), wirkt filmischer als ein Bild, das einfach erscheint.
- **Tiefe.** Boden mit Schatten, Nebel in der Hintergrundfarbe (`scene.fog`), damit der Horizont verschwindet. Das Produkt steht, es schwebt nicht.
- **Material.** `MeshPhysicalMaterial` mit `clearcoat` für lackierten Kunststoff, `metalness .8 bis .9` mit `roughness .2 bis .35` für gebürstetes Metall. Reines Metall braucht etwas zum Spiegeln, das liefert die Umgebung.
- **Farbwiedergabe.** `ACESFilmicToneMapping` ist gesetzt und verhindert ausgefressene Lichter.
- **Nachbearbeitung** (Bloom, Schärfentiefe) liegt bei (`three/addons/postprocessing/`). Getestet ist nur, dass `EffectComposer`, `RenderPass`, `UnrealBloomPass` und `OutputPass` laden, nicht das Ergebnis im Bild. Wer sie nutzt, ruft in der Szenenfunktion `composer.render()` statt `b.render()` und prüft Standbild gegen Videobild. Sparsam einsetzen, Bloom nur für echte Lichtquellen.

## Bewegung

- **Eine Kamerafahrt pro Szene**, langsam, über die ganze Szenenlänge (`rio(t,0,D)`). Die Kamera bewegt sich wenige Dezimeter, das Produkt dreht sich höchstens um 20 bis 30 Grad.
- **Einstellungsgrössen wechseln:** Totale, Halbnah, Detail. Zwei Szenen hintereinander mit derselben Einstellung wirken wie ein Standbild.
- **Text an die Sätze hängen**, die 3D-Bewegung an die Szene. So bleibt die Kamera ruhig, auch wenn sich die Stimme ändert.

## Beschriftung, die einem Bauteil folgt

```js
modell.updateMatrixWorld(); const v=new THREE.Vector3(); deckel.getWorldPosition(v); v.project(b.cam);
$('h_lab').style.left=((v.x+1)/2*W)+'px'; $('h_lab').style.top=((1-v.y)/2*H)+'px';
```

Nach `blick()`, `versatz()` und `b.render()` aufrufen, damit Kamera und Teile schon stehen. Der Punkt ist die Mitte des Teils. Das Etikett mit `transform: translate(...)` daneben setzen, nicht darauf. Getestet, das Etikett folgt dem Teil auch während der Bewegung.

## Hochformat

`W, H = 1080, 1920` im Skript, `html, body` und `.gl` in CSS auf 1080 x 1920, Breite und Höhe der Canvas-Elemente und der Filmlook-Ebene (`#film svg` und `korn_r`) anpassen, mit `--size 1080x1920` rendern. Hinweis zum Stand: Hochformat ist für Three.js nicht getestet, erstes Standbild genau ansehen. Kamera näher heran oder Sichtwinkel etwas grösser, `versatz` auf 0, Text oben oder unten statt links.

## Fehlerbilder

| Was man sieht | Ursache | Abhilfe |
|---|---|---|
| Bild schwarz oder leer, Text sichtbar | `render()` fehlt in der Szenenfunktion oder kein `preserveDrawingBuffer` | `b.render()` am Ende jeder 3D-Szenenfunktion |
| Fehlermeldung «Kein WebGL» | Chrome ohne Grafik, etwa in einer virtuellen Maschine | anderen Rechner oder Blender-Weg |
| Seite lädt nicht, Fehler zu `import` | Bibliothek fehlt im Projekt oder Pfad in der Importmap falsch | `cp -R "SKILL/assets/three" assets/three` |
| Zwei Produkte geisterhaft übereinander | Überblendung zwischen zwei Einstellungen desselben Motivs | Szene in `HART` aufnehmen |
| Titel liegt über dem Produkt | Motiv in der Bildmitte | `versatz(cam, .2)` oder Text an den Rand |
| Kanten hart und künstlich | Profil ohne Rundung | `rund(...)` oder im Modell Fasen |
| Schatten pixelig | Schattenkarte zu klein für den Bildausschnitt | `key.shadow.camera` enger um das Produkt |
| Abbruch nach einigen Szenen, Bühnen verloren | zu viele WebGL-Bühnen | Bühnen teilen, siehe Aufbau |
