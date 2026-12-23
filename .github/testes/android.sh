#!/bin/bash
# Roda dentro do emulador de Android: instala o app, joga um pouco, usa o botão
# voltar, sai e volta, fecha e abre de novo. As fotos ficam em fotos/.
P=io.github.the3dig.kravenox.quadros; mkdir -p fotos
abre() { adb shell am start -W -n "$ATIV" 2>&1 | tr '\r\n' '  '; echo; }
foto() { adb exec-out screencap -p > fotos/$1.png; echo "foto $1"; }
adb shell getprop ro.build.version.release; adb shell getconf PAGE_SIZE
adb install -r teste.apk || exit 1
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell cmd locale set-app-locales $P --locales pt-BR   # em português, como no celular do Rone
read W H < <(adb shell wm size | tail -1 | grep -oE '[0-9]+x[0-9]+' | tr x ' '); echo "tela $W x $H"
toque() { adb shell input tap $((W * $1 / 1000)) $((H * $2 / 1000)); sleep ${3:-2}; }
ATIV=$(adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER $P | tail -1 | tr -d '\r'); echo "atividade $ATIV"
adb logcat -c; abre; sleep 16; foto 1-abertura
# o primeiro toque abre a abertura animada; outro toque pula
toque 500 600 4; foto 2a-abertura-animada; sleep 4; foto 2b-abertura-animada
# quem é novo cai direto na página do livro (1 toque mostra o texto todo, outro fecha) e na luta
toque 500 600 4; foto 2c-pagina-do-livro
toque 500 600 2; toque 500 600 4; foto 3-batalha
# arrasta o primeiro poder da loja até um quadro do caminho e começa a onda
arrasta() { adb shell input swipe $((W * $1 / 1000)) $((H * $2 / 1000)) $((W * $3 / 1000)) $((H * $4 / 1000)) 800; sleep 2; }
arrasta 190 885 300 390; arrasta 500 885 500 390; foto 4-arrastou
toque 740 965 11; foto 5-onda
adb shell input keyevent 4; sleep 2; foto 6-voltar-abre-a-pausa   # confere a trava do aviso dobrado
adb shell input keyevent 3; sleep 3; abre; sleep 5; foto 7-saiu-e-voltou
adb shell am force-stop $P; sleep 1; abre; sleep 20; toque 500 600 6; foto 8-fechou-e-abriu
echo "== memória"; adb shell dumpsys meminfo $P | grep -E "TOTAL PSS|Graphics:|Native Heap:" | head -4
echo "== registro"; adb logcat -d > fotos/tudo.txt; grep -iE "godot|AndroidRuntime|FATAL|SCRIPT ERROR|Force finishing" fotos/tudo.txt | grep -vE "GodotFragment|onGodot" | cut -c1-200 | tail -30
exit 0
