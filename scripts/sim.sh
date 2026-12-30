#!/bin/sh
# Simularea de economie cu cei trei jucători în paralel. Utilizare: scripts/sim.sh [zile]
cd "$(dirname "$0")/../Packages/Ferma" || exit 1
D=${1:-60}; O=$(mktemp -d); ../../scripts/swift.sh build -c release --product ferma-sim | tail -1
run() { if command -v swift >/dev/null 2>&1; then timeout ${LIM:-300} .build/release/ferma-sim "$@"; else docker run --rm --network none -v "$PWD":/w:ro swift:6.2-noble timeout ${LIM:-300} /w/.build/release/ferma-sim "$@"; fi; }
for p in rar mediu des; do (run "$D" $p >"$O/$p" 2>&1; echo $? >"$O/$p.cod") & done; wait
bad=0; for p in rar mediu des; do cat "$O/$p"; [ "$(cat "$O/$p.cod")" = 0 ] || { echo "$p: cod $(cat "$O/$p.cod")"; bad=1; }; done; rm -r "$O"; exit $bad
