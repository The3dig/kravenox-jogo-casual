#!/bin/bash
# Roda num Mac: põe o app no simulador de iPhone, abre e tira fotos.
APP=$1; B=io.github.the3dig.kravenox.quadros; mkdir -p fotos
xcrun simctl list devices available | grep iPhone | head -12
ID=$(xcrun simctl list devices available | grep -E "iPhone (17|16) Pro \(" | head -1 | grep -oE '[0-9A-F-]{36}'); [ -z "$ID" ] && ID=$(xcrun simctl list devices available | grep iPhone | head -1 | grep -oE '[0-9A-F-]{36}')
echo "aparelho $ID"; xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b | tail -2
xcrun simctl install "$ID" "$APP" || exit 1
foto() { xcrun simctl io "$ID" screenshot fotos/$1.png > /dev/null 2>&1; echo "foto $1"; }
# em português, como no celular do Rone; a 1ª foto pega a tela de carregamento
# (storyboard/image_scale_mode=3 no export_presets.cfg: com 0 ela saía pequena)
PT=(-AppleLanguages "(pt-BR)" -AppleLocale pt_BR)
(xcrun simctl launch --console-pty "$ID" $B "${PT[@]}" > fotos/abertura.txt 2>&1 &); sleep 3; foto 1-carregando; sleep 5; foto 2-carregando; sleep 40; foto 3-abertura
xcrun simctl terminate "$ID" $B; sleep 2
# de novo, já com tudo guardado
(xcrun simctl launch --console-pty "$ID" $B "${PT[@]}" > fotos/abertura2.txt 2>&1 &); sleep 45; foto 4a-reabriu; sleep 45; foto 4b-reabriu   # o Mac do GitHub é lento: com 30 s ainda estava carregando
# sai para a tela inicial do iPhone: mostra o ícone e o nome
xcrun simctl terminate "$ID" $B; sleep 3; foto 5-tela-inicial
echo "== registro"; tail -25 fotos/abertura.txt | cut -c1-220
exit 0
