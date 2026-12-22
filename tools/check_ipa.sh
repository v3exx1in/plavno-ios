#!/bin/bash
set -euo pipefail
T=$(mktemp -d); unzip -q "$1" -d "$T"; A=$(ls -d "$T"/Payload/*.app); P="$A/Info.plist"
get(){ /usr/libexec/PlistBuddy -c "Print :$1" "$P"; }
echo "name=$(get CFBundleDisplayName) id=$(get CFBundleIdentifier) version=$(get CFBundleShortVersionString) min=$(get MinimumOSVersion)"
[ "$(get CFBundleDisplayName)" = Plavno ]; [ "$(get CFBundleIdentifier)" = app.plavno.messenger ]
lipo -archs "$A/$(get CFBundleExecutable)" | grep -qx arm64; echo "arm64 ok"
[ ! -d "$A/PlugIns" ] || [ -z "$(ls "$A/PlugIns")" ]; echo "без расширений"
grep -rq plavno_api_id "$A/Frameworks" "$A/$(get CFBundleExecutable)"; echo "код мода внутри"
codesign --verify --deep "$A" 2>&1 | tail -3 || true
ls -l "$1"
