#!/bin/sh
# Rulează Swift Package Manager pe pachetul jocului; fără Swift local folosește imaginea oficială Docker.
cd "$(dirname "$0")/../Packages/Ferma" || exit 1
if command -v swift >/dev/null 2>&1; then exec swift "$@"; fi
exec docker run --rm --network none -v "$PWD":/w -w /w swift:6.2-noble swift "$@"
