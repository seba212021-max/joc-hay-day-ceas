#!/bin/bash
# Împerechează un iPhone și un ceas simulate, deschide jocul pe ceas și rulează testele aplicației de pe iPhone.
# Semnătura locală („-”) contează: fără ea, sistemul nu leagă cele două aplicații între ele.
# Utilizare: proba-telefon.sh <DerivedData> <folder capturi>
set -uo pipefail
DD="$1"; OUT="$2"; mkdir -p "$OUT"; ID=ro.fermadebuzunar.joc
RT() { xcrun simctl list runtimes -j | python3 -c "
import json,sys
r=[x for x in json.load(sys.stdin)['runtimes'] if x['isAvailable'] and x['platform']==sys.argv[1]]; r.sort(key=lambda x:[int(n) for n in x['version'].split('.')]); print(r[-1]['identifier'])" "$1"; }
TIP=$(xcrun simctl list devicetypes -j | python3 -c "
import json,sys
print([x['identifier'] for x in json.load(sys.stdin)['devicetypes'] if x['name'].startswith('iPhone 1') and 'Pro' not in x['name']][-1])")
P=$(xcrun simctl create "Telefon de proba" "$TIP" "$(RT iOS)"); W=$(xcrun simctl create "Ceas de proba" com.apple.CoreSimulator.SimDeviceType.Apple-Watch-Series-10-46mm "$(RT watchOS)")
echo "telefon $TIP $P; ceas $W"; xcrun simctl pair "$W" "$P" || exit 1
xcodebuild -project FermaDeBuzunar.xcodeproj -scheme ProbaTelefon -configuration Release -destination "platform=iOS Simulator,id=$P" -derivedDataPath "$DD" ARCHS=arm64 CODE_SIGN_IDENTITY=- build-for-testing >tel.log 2>&1 || { grep -E 'error:' tel.log | head -20; tail -30 tel.log; exit 1; }
A=$(find "$DD/Build/Products" -maxdepth 2 -name PhoneHost.app | head -1); C="$A/Watch/WatchApp.app"; [ -d "$C" ] || { echo "Ceasul lipsește din aplicație"; exit 1; }
xcrun simctl boot "$P"; xcrun simctl boot "$W"; xcrun simctl bootstatus "$P" -b >/dev/null; xcrun simctl bootstatus "$W" -b >/dev/null
codesign -dv "$A" 2>&1 | grep -E 'Identifier|Signature'; codesign -dv "$C" 2>&1 | grep -E 'Identifier|Signature'
# Telefonul află cu întârziere ce este instalat pe ceas: se încearcă pe rând așteptarea și repornirea amândurora.
vede() { xcrun simctl launch --terminate-running-process "$P" $ID >/dev/null; xcrun simctl launch "$W" $ID.watchkitapp >/dev/null; for k in $(seq 6); do sleep 10; xcrun simctl spawn "$P" log show --last 15s --style compact --predicate 'process == "PhoneHost" AND subsystem BEGINSWITH "com.apple.wc"' 2>/dev/null | grep -q 'appInstalled: YES' && { echo "telefon vede jocul: $1"; return 0; }; done; echo "telefon nu vede jocul: $1"; return 1; }
porneste() { for d in "$P" "$W"; do xcrun simctl boot "$d" 2>/dev/null; xcrun simctl bootstatus "$d" -b >/dev/null; done; }
xcrun simctl install "$W" "$C" && xcrun simctl install "$P" "$A" || exit 1
vede "ceasul instalat primul" || { xcrun simctl shutdown "$W"; xcrun simctl shutdown "$P"; porneste; vede "după repornire"; } || { xcrun simctl uninstall "$W" $ID.watchkitapp; sleep 5; xcrun simctl install "$P" "$A"; sleep 20; xcrun simctl install "$W" "$C"; vede "reinstalat pe ceas"; }
xcrun simctl list pairs | grep -A2 '(active, connected)'
xcodebuild -project FermaDeBuzunar.xcodeproj -scheme ProbaTelefon -configuration Release -destination "platform=iOS Simulator,id=$P" -derivedDataPath "$DD" -resultBundlePath build/telefon.xcresult test-without-building 2>&1 | tee proba-tel.log | grep -E "error:|Test Case|\*\*"; R=${PIPESTATUS[0]}
[ "$R" = 0 ] || { echo "== legătura, văzută de telefon"; xcrun simctl spawn "$P" log show --last 6m --style compact --predicate 'process == "wcd" OR (process == "PhoneHost" AND subsystem BEGINSWITH "com.apple.wc")' 2>/dev/null | grep -iE 'ferma|paired|installed|error|fail' | cut -c1-400 | tail -60; }
xcrun simctl io "$W" screenshot "$OUT/ceas impreuna cu telefonul.png" >/dev/null 2>&1
xcrun xcresulttool export attachments --path build/telefon.xcresult --output-path build/atasate-tel && python3 scripts/capturi-teste.py build/atasate-tel "$OUT"
exit "$R"
