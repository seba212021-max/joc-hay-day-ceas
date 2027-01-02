#!/bin/bash
# Face ZIP-ul pentru PC. Utilizare: pachet-pc.sh <folder cu IPA și sumă> <ieșire.zip>
set -euo pipefail
cd "$(dirname "$0")/.."; T=$(mktemp -d); O=$(realpath -m "$2"); rm -f "$O"
(cd "$1" && sha256sum -c FermaDeBuzunar.ipa.sha256)
cp "$1"/FermaDeBuzunar.ipa "$1"/FermaDeBuzunar.ipa.sha256 instalare/REINNOIESTE.bat instalare/reinnoieste.ps1 INSTALARE.md "$T/"
mkdir "$T/cod"; git archive HEAD | tar -x -C "$T/cod"; rm -rf "$T/cod/capturi/ci"
sed 's/$/\r/' > "$T/CITESTE-MA.txt" <<'X'
FERMA DE BUZUNAR (pe ceas: Farm, pe iPhone: Pocket Farm)

1. Instalarea pe ceas: dublu-click pe REINNOIESTE.bat. Pașii sunt în INSTALARE.md.
   Jocul este deja în acest folder (FermaDeBuzunar.ipa); din internet se ia doar unealta de semnare.
2. După 7 zile, cu Apple ID gratuit, rulează din nou REINNOIESTE.bat. Nu dezinstala jocul, altfel pierzi ferma.
   Ce trebuie încercat pe ceasul real scrie în cod\TESTE-ACASA.md.
3. Codul complet este în folderul "cod". Pentru o aplicație cu mai multe jocuri, începe cu cod\INTEGRARE.md.
X
(cd "$T" && python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1][:-4], 'zip', '.')" "$O"); rm -rf "$T"; ls -la "$O"
