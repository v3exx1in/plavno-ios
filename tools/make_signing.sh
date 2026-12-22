#!/bin/bash
# Одноразовый самоподписанный сертификат: без подписи сборка не проходит, а настоящую ставит Sideloadly или AltStore.
set -euo pipefail
OUT="$1"; mkdir -p "$OUT/certs" "$OUT/profiles"; T=$(mktemp -d)
cat > "$T/c.cnf" <<C
[req]
distinguished_name=dn
x509_extensions=ext
prompt=no
[dn]
CN=Plavno Local Signing
OU=PLAVNO0000
[ext]
keyUsage=critical,digitalSignature
extendedKeyUsage=critical,codeSigning
C
/usr/bin/openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -config "$T/c.cnf" -keyout "$T/key.pem" -out "$T/cert.pem"
/usr/bin/openssl x509 -in "$T/cert.pem" -outform der -out "$T/cert.der"
/usr/bin/openssl pkcs12 -export -inkey "$T/key.pem" -in "$T/cert.pem" -passout pass:plavno -out "$T/id.p12"
python3 - "$T/cert.der" "$T/profile.plist" <<'P'
import sys,plistlib,datetime,uuid
now=datetime.datetime(2026,1,1); team='PLAVNO0000'; bid='app.plavno.messenger'
plistlib.dump({'AppIDName':'Plavno','ApplicationIdentifierPrefix':[team],'CreationDate':now,'Platform':['iOS'],
 'DeveloperCertificates':[open(sys.argv[1],'rb').read()],'ExpirationDate':datetime.datetime(2036,1,1),
 'Entitlements':{'application-identifier':f'{team}.{bid}','aps-environment':'production','com.apple.developer.team-identifier':team,
  'com.apple.security.application-groups':[f'group.{bid}'],'get-task-allow':False,'keychain-access-groups':[f'{team}.*']},
 'Name':'Plavno','TeamIdentifier':[team],'TeamName':'Plavno','TimeToLive':3650,'UUID':str(uuid.uuid4()),'Version':1},open(sys.argv[2],'wb'))
P
/usr/bin/openssl smime -sign -binary -nodetach -signer "$T/cert.pem" -inkey "$T/key.pem" -in "$T/profile.plist" -outform der -out "$OUT/profiles/Telegram.mobileprovision"
KC="$HOME/Library/Keychains/plavno.keychain-db"
security create-keychain -p plavno "$KC"; security set-keychain-settings "$KC"; security unlock-keychain -p plavno "$KC"
security list-keychains -d user -s "$KC" $(security list-keychains -d user | tr -d '"')
security import "$T/id.p12" -k "$KC" -P plavno -T /usr/bin/codesign -T /usr/bin/security
security set-key-partition-list -S apple-tool:,apple: -s -k plavno "$KC" > /dev/null
rm -rf "$T"; security find-identity -p codesigning "$KC"; security cms -D -i "$OUT/profiles/Telegram.mobileprovision" > /dev/null && echo "profile ok"
