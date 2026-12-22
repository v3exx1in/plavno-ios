#!/bin/bash
set -euo pipefail
O="$1"; T=$(mktemp -d); unzip -q "$O/Plavno-iOS.ipa" -d "$T"; A=$(ls -d "$T"/Payload/*.app); B=app.plavno.messenger
xcrun simctl list devices available > "$T/devices.txt"; cat "$T/devices.txt"
D=$(grep -E "iPhone" "$T/devices.txt" | sed -nE 's/.*\(([0-9A-F-]{36})\).*/\1/p' | sed -n 1p); echo "device $D"; [ -n "$D" ]
xcrun simctl boot "$D"; xcrun simctl bootstatus "$D" > /dev/null; xcrun simctl install "$D" "$A"
F=0
check(){ # имя, снимок, ключи запуска
  local name="$1" shot="$2"; shift 2
  xcrun simctl launch "$D" "$B" "$@"; sleep 25; xcrun simctl io "$D" screenshot "$O/$shot"
  xcrun simctl spawn "$D" launchctl list > "$T/list.txt"
  if grep "$B" "$T/list.txt" | grep -qE '^[0-9]+'; then echo "$name: работает"; else echo "$name: ПРОЦЕСС ЗАВЕРШИЛСЯ"; F=1; fi
  xcrun simctl terminate "$D" "$B" || true
}
check "запуск" 1-start.png
check "настройки" 2-settings.png -plavno_open_settings YES
check "настройки, 3D и отскок" 3-settings-3d.png -plavno_open_settings YES -plavno_style 5 -plavno_bounce 0.6
find "$HOME/Library/Logs/DiagnosticReports" -name '*.ips' -newer "$T/devices.txt" -exec cp {} "$O/" \; || true
exit $F
