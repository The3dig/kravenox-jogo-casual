#!/bin/bash
# Roda num Mac: põe o app no simulador de iPhone, abre e tira fotos.
APP=$1; B=io.github.the3dig.kravenox.quadros; mkdir -p fotos
xcrun simctl list devices available | grep iPhone | head -12
ID=$(xcrun simctl list devices available | grep -E "iPhone (17|16) Pro \(" | head -1 | grep -oE '[0-9A-F-]{36}'); [ -z "$ID" ] && ID=$(xcrun simctl list devices available | grep iPhone | head -1 | grep -oE '[0-9A-F-]{36}')
echo "aparelho $ID"; xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b | tail -2
xcrun simctl install "$ID" "$APP" || exit 1
foto() { xcrun simctl io "$ID" screenshot fotos/$1.png > /dev/null 2>&1; echo "foto $1"; }
(xcrun simctl launch --console-pty "$ID" $B > fotos/abertura.txt 2>&1 &); sleep 45; foto 1-abertura; sleep 5; foto 2-abertura
xcrun simctl terminate "$ID" $B; sleep 2
(xcrun simctl launch --console-pty "$ID" $B -- --robo --cap=60 > fotos/robo.txt 2>&1 &); sleep 40; foto 3-luta; sleep 12; foto 4-luta; sleep 12; foto 5-luta
xcrun simctl terminate "$ID" $B
echo "== registro da abertura"; tail -30 fotos/abertura.txt | cut -c1-220; echo "== registro da luta"; tail -30 fotos/robo.txt | cut -c1-220
exit 0
