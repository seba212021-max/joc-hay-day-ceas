#!/bin/sh
# Randează tot ce lipsește din cache, câte un proces pe nucleu, apoi face atlasele.
cd "$(dirname "$0")" || exit 1; N=$(nproc); i=0
while [ $i -lt "$N" ]; do python3 render.py lucru $i "$N" >"/tmp/render.$i.log" 2>&1 & i=$((i+1)); done; wait
grep -h -A3 Traceback /tmp/render.*.log; python3 render.py atlas
