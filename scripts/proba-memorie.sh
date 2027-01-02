#!/bin/bash
# Intră și iese din joc de N ori, fără degete, și arată ce a rămas în memorie. Utilizare: proba-memorie.sh <DerivedData> [ture] ["scene"]
set -uo pipefail
N=${2:-12}; ID=ro.fermadebuzunar.joc.proba.colectie
W=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=json.load(sys.stdin)['devices']; r=sorted((k,x['udid']) for k in d for x in d[k] if x['name']=='Apple Watch Series 10 (46mm)'); print(r[-1][1] if r else '')")
[ -n "$W" ] || W=$(xcrun simctl create "Apple Watch Series 10 (46mm)" com.apple.CoreSimulator.SimDeviceType.Apple-Watch-Series-10-46mm)
xcrun simctl boot "$W" 2>/dev/null; xcrun simctl bootstatus "$W" -b >/dev/null; xcrun simctl install "$W" "$1/Build/Products/Release-watchsimulator/Colectie.app" || exit 1
R=0
for s in ${3:-plina}; do
  P=$(xcrun simctl launch --terminate-running-process "$W" $ID -ture "$N" -scena "$s" | awk '{print $NF}'); F="$(xcrun simctl get_app_container "$W" $ID data)/tmp/ture.txt"
  for k in $(seq 60); do sleep 5; grep -q "^$N " "$F" 2>/dev/null && break; done; echo "== $s (pid $P): tură memorie;procesor;dosare"; cat "$F"
  heap "$P" 2>/dev/null | grep -E 'FermaJoc|Colectie\.|AVAudio|SKTexture|SKView|SKScene|SKSprite|UIImage|CGImage|CGDataProvider|All zones' | head -50
  [ -z "${DETALII:-}" ] || { vmmap -summary "$P" 2>/dev/null | grep -A45 'REGION TYPE' | head -60; leaks "$P" 2>/dev/null | head -60 | cut -c1-200; }
  python3 - "$F" <<'P' || R=1
import sys
m = {int(l.split()[0]): float(l.split()[1].split(';')[0]) for l in open(sys.argv[1]) if l.strip()}; n = max(m); g = (m[n] - m[2]) / (n - 2)
print(f'MEMORIE: {m[2]:.0f} -> {m[n]:.0f} MB, {g:.1f} MB la fiecare intrare'); sys.exit(0 if g < 1 else 1)
P
  xcrun simctl terminate "$W" $ID; rm -f "$F"
done
exit $R
