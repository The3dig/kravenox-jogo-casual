#!/bin/bash
# Roda num Mac: põe o app no simulador de iPhone, abre, fecha e abre de novo, e tira fotos.
# A cada abertura diz se o app continua vivo; se caiu, traz o relatório de queda do Mac.
APP=$1; B=io.github.the3dig.kravenox.quadros; mkdir -p fotos
xcrun simctl list devices available | grep iPhone | head -12
ID=$(xcrun simctl list devices available | grep -E "iPhone (17|16) Pro \(" | head -1 | grep -oE '[0-9A-F-]{36}'); [ -z "$ID" ] && ID=$(xcrun simctl list devices available | grep iPhone | head -1 | grep -oE '[0-9A-F-]{36}')
echo "aparelho $ID"; xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b | tail -2
xcrun simctl install "$ID" "$APP" || exit 1
foto() { xcrun simctl io "$ID" screenshot fotos/$1.png > /dev/null 2>&1; echo "$(date +%T) foto $1"; }
vivo() { if xcrun simctl spawn "$ID" launchctl list 2>/dev/null | grep -i "$B" | grep -qE '^[0-9]+'; then echo "$(date +%T) $1: vivo"; else echo "$(date +%T) $1: NÃO está rodando"; return 1; fi; }
# em português, como no celular do Rone
PT=(-AppleLanguages "(pt-BR)" -AppleLocale pt_BR)
abre() {   # NOME ESPERAS... : abre o app e olha de tempos em tempos
	local n=$1; shift; echo "$(date +%T) == abrindo ($n)"
	(xcrun simctl launch --console-pty "$ID" $B "${PT[@]}" > fotos/$n.txt 2>&1; echo "saiu com código $?" >> fotos/$n.txt) &
	local k=0; for s in "$@"; do sleep "$s"; k=$((k + 1)); vivo "$n" ; foto "$n-$k"; done
}
fecha() { xcrun simctl terminate "$ID" $B 2>&1 | head -1; sleep 4; }
abre 1-primeira 4 12 40; fecha
abre 2-com-save 30 45; fecha
abre 3-de-novo 30 45; fecha
foto 5-tela-inicial
for n in 1-primeira 2-com-save 3-de-novo; do echo "== registro $n"; tail -20 fotos/$n.txt | cut -c1-240; done
echo "== quedas"; ls -t ~/Library/Logs/DiagnosticReports 2>/dev/null | head -8
for f in $(ls -t ~/Library/Logs/DiagnosticReports/Kravenox* 2>/dev/null | head -2); do
	echo "-- $f"; python3 - "$f" <<'PY'
import json, sys
t = open(sys.argv[1], errors='ignore').read().split('\n', 1)
try:
    d = json.loads(t[1]); print('quando', d.get('captureTime'), '· exceção', d.get('exception'), '· fim', d.get('termination'))
    im = d.get('usedImages', [])
    for th in d.get('threads', []):
        if th.get('triggered'):
            for q in th['frames'][:22]: print('   ', im[q['imageIndex']].get('name', '?') if q.get('imageIndex', -1) < len(im) else '?', q.get('symbol', hex(q.get('imageOffset', 0))), q.get('symbolLocation', ''))
except Exception as e: print('não li:', e); print(t[-1][:3000])
PY
done
exit 0
