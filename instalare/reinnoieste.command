#!/bin/bash
# Pentru Mac: compilează, semnează cu Apple ID-ul din Xcode și instalează peste jocul existent, pe iPhone și pe ceas.
set -euo pipefail
D="$HOME/Ferma de Buzunar"; REPO=https://github.com/seba212021-max/joc-hay-day-ceas; XG=2.45.4
xcodebuild -version >/dev/null 2>&1 || { echo "Instalează Xcode din App Store, deschide-l o dată și adaugă Apple ID-ul în Settings > Accounts."; exit 1; }
# Codul se ia de la ultima versiune publicată (eticheta v...), nu de pe o ramură în lucru. Fără internet rămâne copia de pe Mac.
V=$(git ls-remote --tags --refs --sort=-v:refname "$REPO" 'v*' 2>/dev/null | head -1 | sed 's|.*refs/tags/||') || V=""
if [ ! -d "$D/.git" ]; then [ -n "$V" ] || { echo "Prima dată este nevoie de internet."; exit 1; }; git clone -q --depth 1 --branch "$V" "$REPO" "$D"
elif [ -n "$V" ]; then git -C "$D" fetch -q --depth 1 origin "refs/tags/$V:refs/tags/$V" && git -C "$D" checkout -q "$V"; fi
cd "$D"; echo "Versiunea: $(git describe --tags --always)"
if ! command -v xcodegen >/dev/null; then
  [ -x .unelte/xcodegen/bin/xcodegen ] || { mkdir -p .unelte && curl -fsSL -o .unelte/x.zip "https://github.com/yonaskolb/XcodeGen/releases/download/$XG/xcodegen.zip" && unzip -qo .unelte/x.zip -d .unelte; }
  export PATH="$PWD/.unelte/xcodegen/bin:$PATH"
fi
xcodegen generate
if [ -z "${ECHIPA:-}" ]; then
  [ -f .unelte/echipa ] && ECHIPA=$(cat .unelte/echipa) || { read -rp "Team ID (Xcode > Settings > Accounts > echipa ta): " ECHIPA; mkdir -p .unelte; echo "$ECHIPA" > .unelte/echipa; }
fi
xcrun devicectl list devices; read -rp "Identificatorul iPhone-ului: " TEL; read -rp "Identificatorul ceasului: " CEAS
xcodebuild -project FermaDeBuzunar.xcodeproj -scheme PhoneHost -configuration Release -destination 'generic/platform=iOS' -derivedDataPath build -allowProvisioningUpdates -allowProvisioningDeviceRegistration DEVELOPMENT_TEAM="$ECHIPA" CODE_SIGN_STYLE=Automatic build
A=build/Build/Products/Release-iphoneos/PhoneHost.app
xcrun devicectl device install app --device "$TEL" "$A"; xcrun devicectl device install app --device "$CEAS" "$A/Watch/WatchApp.app"
echo "Gata. Cu Apple ID gratuit expiră: $(date -v+7d '+%d.%m.%Y %H:%M')"
