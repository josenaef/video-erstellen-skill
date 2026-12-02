#!/bin/bash
# Prüft, welche Werkzeuge für die Videoproduktion vorhanden sind. Installiert nichts.
#   umgebung_pruefen.sh
ok()   { printf "  ok     %-22s %s\n" "$1" "$2"; }
fehlt(){ printf "  FEHLT  %-22s %s\n" "$1" "$2"; }
opt()  { printf "  -      %-22s %s\n" "$1" "$2"; }

echo "Für beide Wege:"
command -v ffmpeg  >/dev/null && ok ffmpeg "$(ffmpeg -version | head -1 | cut -d' ' -f3)" || fehlt ffmpeg "brew install ffmpeg"
command -v ffprobe >/dev/null && ok ffprobe "" || fehlt ffprobe "kommt mit ffmpeg"
if command -v python3 >/dev/null; then
  ok python3 "$(python3 -V 2>&1 | cut -d' ' -f2)"
  python3 -c "import PIL" 2>/dev/null && ok "Pillow" "" || fehlt "Pillow" "python3 -m pip install Pillow (für Schnitt und Kontaktbogen)"
  python3 -c "import numpy" 2>/dev/null && ok "numpy" "" || opt "numpy" "nur für musik.py nötig"
else
  fehlt python3 ""
fi

echo "Stimme:"
if command -v say >/dev/null; then
  ST=$(say -v '?' | grep -E " de_[A-Z]{2} " | sed -E 's/ +de_[A-Z]{2}.*//' | sed -E 's/ +$//')
  PREM=$(echo "$ST" | grep -E "Premium|Enhanced" | tr '\n' ',' | sed 's/,$//; s/,/, /g')
  if [ -n "$PREM" ]; then ok "macOS-Stimmen" "$PREM"
  elif [ -n "$ST" ]; then opt "macOS-Stimmen" "nur einfache Qualität. Premium-Stimme laden: Systemeinstellungen > Bedienungshilfen > Gesprochene Inhalte > Systemstimme > Stimmen verwalten"
  else fehlt "macOS-Stimmen" "keine deutsche Stimme installiert"; fi
else
  opt "say" "kein macOS: Stimme nur über edge-tts"
fi
python3 -c "import edge_tts" 2>/dev/null && ok "edge-tts" "Onlinestimmen verfügbar (Text geht an Microsoft)" \
  || opt "edge-tts" "nicht installiert. Optional, natürlichere und Schweizer Stimmen. Nur nach Rückfrage installieren."
if [ -s "$HOME/.config/elevenlabs/api_key" ] || [ -n "${ELEVENLABS_API_KEY:-}" ]; then
  ok "ElevenLabs" "Schlüssel abgelegt: natürlichste Stimmen, mit Regie (Text geht an ElevenLabs)"
else opt "ElevenLabs" "kein Schlüssel abgelegt. Optional, natürlichste Stimmen mit Regie. Braucht ein Konto des Nutzers."; fi
if command -v whisper >/dev/null; then
  MOD=$(ls ~/.cache/whisper/*.pt 2>/dev/null | xargs -n1 basename 2>/dev/null | sed 's/\.pt$//' | tr '\n' ' ')
  [ -n "$MOD" ] && ok "whisper" "Modelle vorhanden: $MOD(mit --model <name> verwenden)" \
    || opt "whisper" "installiert, aber kein Sprachmodell geladen. Der erste Lauf lädt eines aus dem Netz: vorher fragen."
else opt "whisper" "nicht installiert. Optional für die Kontrolle der Stimme."; fi

echo "HTML-Weg (2D) und Three.js (3D im Browser):"
if command -v node >/dev/null; then
  V=$(node -v | sed 's/v//'); MAJ=${V%%.*}
  [ "$MAJ" -ge 22 ] && ok node "$V" || fehlt node "Version $V ist zu alt, nötig ist 22 oder neuer"
else fehlt node "Node 22 oder neuer installieren"; fi
CH=""
for p in "${CHROME_PATH:-}" "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" "/Applications/Chromium.app/Contents/MacOS/Chromium" \
         "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
         /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser; do
  [ -n "$p" ] && [ -x "$p" ] && CH="$p" && break
done
[ -n "$CH" ] && ok "Chrome" "$CH" || fehlt "Chrome" "Google Chrome installieren oder CHROME_PATH setzen"

SK="$(cd "$(dirname "$0")/.." && pwd)"
[ -f "$SK/assets/three/build/three.module.js" ] && ok "Three.js" "$(cat "$SK/assets/three/HERKUNFT.txt" 2>/dev/null | head -1 | cut -d, -f1) im Skill, offline" \
  || fehlt "Three.js" "assets/three fehlt im Skill. Nur für den Three.js-Weg nötig."

echo "Python-Shots (Daten, Skizzenlook):"
if command -v python3 >/dev/null; then
  python3 -c "import matplotlib" 2>/dev/null && ok "matplotlib" "$(python3 -c 'import matplotlib;print(matplotlib.__version__)')" \
    || fehlt "matplotlib" "python3 -m pip install matplotlib (nur nach Rückfrage)"
  python3 -c "import numpy" 2>/dev/null || fehlt "numpy" "kommt mit matplotlib"
  python3 -c "import manim" 2>/dev/null && ok "manim" "" || opt "manim" "nicht installiert. Optional für Formelumformungen, nur nach Rückfrage."
fi

echo "Blender-Weg (3D, fotorealistisch):"
BL="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
[ -x "$BL" ] || BL="$(command -v blender || true)"
if [ -n "$BL" ] && [ -x "$BL" ]; then ok "Blender" "$("$BL" --version 2>/dev/null | head -1) ($BL)"
else fehlt "Blender" "von blender.org laden (Version 5.1 oder neuer). Nur für den 3D-Weg nötig."; fi
