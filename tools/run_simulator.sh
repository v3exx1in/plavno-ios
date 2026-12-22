#!/bin/bash
set -euo pipefail
O="$1"; T=$(mktemp -d); unzip -q "$O/Plavno-iOS.ipa" -d "$T"; A=$(ls -d "$T"/Payload/*.app); B=app.plavno.messenger
D=$(xcrun simctl list devices available | grep -m1 -oE "iPhone.*\([0-9A-F-]{36}\)" | grep -oE "[0-9A-F-]{36}"); echo "device $D"
xcrun simctl boot "$D"; xcrun simctl bootstatus "$D" > /dev/null; xcrun simctl install "$D" "$A"
alive(){ xcrun simctl spawn "$D" launchctl list | grep "$B" | awk '{print $1}' | grep -qE '^[0-9]+$'; }
xcrun simctl launch "$D" "$B"; sleep 25; xcrun simctl io "$D" screenshot "$O/1-start.png"; alive && echo "запуск: работает"
xcrun simctl terminate "$D" "$B"
for s in 0 5; do
  xcrun simctl launch "$D" "$B" -plavno_open_settings YES -plavno_style $s; sleep 20
  xcrun simctl io "$D" screenshot "$O/2-settings-$s.png"; alive && echo "настройки, стиль $s: работает"; xcrun simctl terminate "$D" "$B"
done
