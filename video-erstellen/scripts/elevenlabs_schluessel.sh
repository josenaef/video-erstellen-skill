#!/bin/zsh
# Legt den ElevenLabs-Schlüssel in ~/.config/elevenlabs/api_key ab.
# Quelle: Zwischenablage, sonst verdeckte Eingabe. Steuerzeichen vom Einfügen werden entfernt.
# Danach werden Zeilen mit einem Schlüssel aus dem Shell-Verlauf gelöscht.
finde() { print -rn -- "$1" | LC_ALL=C grep -o 'sk_[A-Za-z0-9]\{20,\}' | head -1; }

k=$(finde "$(pbpaste 2>/dev/null)")
if [[ -z "$k" ]]; then
  echo "Schlüssel jetzt hier einfügen (cmd+V) und Enter drücken. Die Eingabe bleibt unsichtbar:"
  IFS= read -rs roh
  echo
  k=$(finde "$roh"); unset roh
fi
if [[ -z "$k" ]]; then
  echo "Kein ElevenLabs-Schlüssel erkannt (beginnt mit sk_). Nichts gespeichert. Einfach nochmals starten."
  exit 1
fi
umask 077
mkdir -p ~/.config/elevenlabs && chmod 700 ~/.config/elevenlabs
print -rn -- "$k" > ~/.config/elevenlabs/api_key
chmod 600 ~/.config/elevenlabs/api_key
unset k
print -rn -- "" | pbcopy 2>/dev/null
for f in ~/.zsh_history ~/.zsh_sessions/*.history(N); do
  LC_ALL=C sed -i '' '/sk_[A-Za-z0-9]\{20,\}/d' "$f" 2>/dev/null
done
echo "Gespeichert in ~/.config/elevenlabs/api_key (nur für dich lesbar). Verlauf bereinigt."
