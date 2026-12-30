#!/bin/sh
# render.sh [prefixe,separate,cu,virgulă]: randează ce lipsește din cache, câte un proces pe nucleu, apoi face atlasele.
cd "$(dirname "$0")" || exit 1; N=$(nproc); i=0; T=${TMPDIR:-/tmp}
while [ $i -lt "$N" ]; do python3 render.py lucru $i "$N" "$1" >"$T/render.$i.log" 2>&1 & i=$((i+1)); done; wait
grep -h -A6 Traceback "$T"/render.*.log; python3 render.py atlas
