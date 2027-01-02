#!/bin/bash
# Instalează jocul peste el însuși, cu o fermă jucată în salvare: ferma trebuie să rămână. Așa arată reînnoirea de la 7 zile.
# Utilizare: proba-reinstalare.sh <DerivedData> <salvare.fermasave>
set -euo pipefail
ID=ro.fermadebuzunar.joc.watchkitapp; APP="$1/Build/Products/Release-watchsimulator/WatchApp.app"
W=$(xcrun simctl list devices booted -j | python3 -c "
import json,sys
print([x['udid'] for d in json.load(sys.stdin)['devices'].values() for x in d if 'Watch' in x['name']][0])")
dosar() { echo "$(xcrun simctl get_app_container "$W" $ID data)/Library/Application Support/Ferma"; }
xcrun simctl install "$W" "$APP"; xcrun simctl terminate "$W" $ID 2>/dev/null || true
rm -rf "$(dosar)"; mkdir -p "$(dosar)"; cp "$2" "$(dosar)/ferma.fermasave"
for k in 1 2; do
  xcrun simctl install "$W" "$APP"; xcrun simctl launch "$W" $ID >/dev/null; sleep 20; xcrun simctl terminate "$W" $ID
  python3 - "$2" "$(dosar)/ferma.fermasave" <<'P'
import json, sys
a, b = (json.loads(open(p, 'rb').read().split(b'\n', 1)[1]) for p in sys.argv[1:3])
# experiența și banii pot doar să crească: camionul plecat se întoarce între timp
rau = [k for k in ('created', 'tutorial', 'zones', 'cleared') if a.get(k) != b.get(k)] + [k for k in ('xp', 'coins') if b[k] < a[k]] + (['things'] if {t['id'] for t in a['things']} != {t['id'] for t in b['things']} else [])
print('instalare peste: xp', b['xp'], 'monede', b['coins'], 'lucruri', len(b['things'])); sys.exit('S-a schimbat: ' + ', '.join(rau) if rau else 0)
P
done
rm -rf "$(dosar)"; echo "TRECUT: ferma a rămas după două instalări peste"
