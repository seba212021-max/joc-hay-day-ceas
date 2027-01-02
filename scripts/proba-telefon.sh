#!/bin/bash
# Împerechează un iPhone și un ceas simulate, deschide jocul pe ceas și rulează testele aplicației de pe iPhone.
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
xcodebuild -project FermaDeBuzunar.xcodeproj -scheme ProbaTelefon -configuration Release -destination "platform=iOS Simulator,id=$P" -derivedDataPath "$DD" ARCHS=arm64 CODE_SIGNING_ALLOWED=NO build-for-testing >tel.log 2>&1 || { grep -E 'error:' tel.log | head -20; tail -30 tel.log; exit 1; }
A=$(find "$DD/Build/Products" -maxdepth 2 -name PhoneHost.app | head -1); C="$A/Watch/WatchApp.app"; [ -d "$C" ] || { echo "Ceasul lipsește din aplicație"; exit 1; }
xcrun simctl boot "$P"; xcrun simctl boot "$W"; xcrun simctl bootstatus "$P" -b >/dev/null; xcrun simctl bootstatus "$W" -b >/dev/null
xcrun simctl install "$P" "$A" && xcrun simctl install "$W" "$C" && xcrun simctl launch "$W" $ID.watchkitapp || exit 1
sleep 20; xcrun simctl list pairs
xcodebuild -project FermaDeBuzunar.xcodeproj -scheme ProbaTelefon -configuration Release -destination "platform=iOS Simulator,id=$P" -derivedDataPath "$DD" -resultBundlePath build/telefon.xcresult CODE_SIGNING_ALLOWED=NO test-without-building 2>&1 | tee proba-tel.log | grep -E "error:|Test Case|\*\*"; R=${PIPESTATUS[0]}
xcrun simctl io "$W" screenshot "$OUT/ceas impreuna cu telefonul.png" >/dev/null 2>&1
xcrun xcresulttool export attachments --path build/telefon.xcresult --output-path build/atasate-tel && python3 scripts/capturi-teste.py build/atasate-tel "$OUT"
exit "$R"
