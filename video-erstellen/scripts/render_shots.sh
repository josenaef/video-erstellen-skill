#!/bin/bash
# Rendert Blender-Shots nacheinander in voller Auflösung und exportiert die Label-Positionen.
#
#   render_shots.sh <szene.py> <bilderordner> <shot> [<shot> ...]
#   TIMELINE=build/timeline.json SAMPLES=20 SCALE=1.0 render_shots.sh szene.py /tmp/frames held aufbau
#
# Den Bilderordner AUSSERHALB von Cloud-Ordnern (Google Drive, OneDrive, iCloud) wählen: Tausende PNGs
# bremsen die Synchronisation und den Render. Nacheinander rendern: zwei Blender-Prozesse gleichzeitig
# teilen sich dieselbe Grafikkarte und sind zusammen nicht schneller als einer.
# Pro Shot entstehen <ordner>/<shot>/<shot>_0001.png ... und <ordner>/<shot>/track_<shot>.json (und .js),
# dazu die Protokolle <ordner>/log_<shot>.txt und log_track_<shot>.txt.
# Nur einen Abschnitt neu rendern: START=40 END=80 render_shots.sh szene.py <ordner> held
# Vorschau in kleiner Auflösung: SCALE=0.25 render_shots.sh ...
set -u
SZENE="$1"; FR="$2"; shift 2
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
command -v "$BLENDER" >/dev/null 2>&1 || [ -x "$BLENDER" ] || BLENDER="$(command -v blender || true)"
[ -n "$BLENDER" ] || { echo "Blender nicht gefunden. Pfad über BLENDER=... angeben."; exit 2; }
EXTRA=(--samples "${SAMPLES:-20}")       # nie leer: bash 3.2 auf dem Mac verträgt kein leeres Array mit set -u
[ -n "${TIMELINE:-}" ] && EXTRA+=(--timeline "$TIMELINE")
TEIL=(--scale "${SCALE:-1.0}")
[ -n "${START:-}" ] && TEIL+=(--start "$START")
[ -n "${END:-}" ] && TEIL+=(--end "$END")
mkdir -p "$FR"
FEHLER=0
for s in "$@"; do
  st=$(date +%s)
  "$BLENDER" -b --factory-startup -P "$SZENE" -- --shot "$s" --mode anim "${TEIL[@]}" \
     --out "$FR/$s" "${EXTRA[@]}" > "$FR/log_$s.txt" 2>&1
  "$BLENDER" -b --factory-startup -P "$SZENE" -- --shot "$s" --mode track --out "$FR/$s" "${EXTRA[@]}" \
     > "$FR/log_track_$s.txt" 2>&1
  n=$(ls "$FR/$s" 2>/dev/null | grep -c '\.png$')
  if grep -q "^FERTIG $s anim" "$FR/log_$s.txt"; then
    echo "Shot $s: $n Bilder in $(( $(date +%s) - st )) s"
  else
    echo "Shot $s: FEHLER, siehe $FR/log_$s.txt"; grep -E "Error|Traceback" "$FR/log_$s.txt" | tail -3; FEHLER=1
  fi
done
[ $FEHLER -eq 0 ] && echo "ALLE FERTIG: $*" || { echo "MIT FEHLERN BEENDET"; exit 1; }
