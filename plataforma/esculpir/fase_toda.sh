#!/bin/bash
# fase_toda.sh FASE PASTA [px am procs] : fotografa todos os pedaços da fase que têm caminho (16 x 15 casas cada). Marcador PASTA/PRONTO
export KIT=/home/user/kravenox-jogar/kit-kravenox/herois/fonte KITS=${KITS:-/home/claude/the3dig/kit/kit-kravenox} OMP_NUM_THREADS=2; cd "$(dirname "$0")"; F=$1; D=$2; PX=${3:-80}; AM=${4:-9}; mkdir -p $D; rm -f $D/PRONTO
/home/user/ferr/bl/bin/python - "$F" <<'PY' > $D/lista.txt
import sys,json; D=json.load(open(f'../fases/{sys.argv[1]}.json')).get('decor',[]); L=open(f'../fases/{sys.argv[1]}.txt').read().split('MAPA\n')[1].split('\n'); L=[l for l in L if l][::-1]; W,H=max(map(len,L)),len(L)
for cz in range(0,H,15):
    for cx in range(0,W,16):
        R=[L[z][x] for z in range(max(0,cz-1),min(H,cz+16)) for x in range(max(0,cx-1),min(W,cx+17))]
        if set(R)=={'#'}: continue      # pedra maciça
        if set(R)=={'.'} and not any(cx-5<d[1][0]<cx+21 and d[1][-1]<cz+15 and d[1][-1]+(9 if d[0] in ('casa','arvore','torre','campanario','arvorec','arvoref','arco') else 5)>cz for d in D): continue      # céu vazio
        print(cx,cz)
PY
[ -n "$SO_LISTA" ] && exit 0
xargs -P ${5:-2} -L1 bash -c '[ -f '$D'/$0_$1.png ] || timeout 900 /home/user/ferr/bl/bin/python fase3d.py --fase='$F' --x=$0 --z=$1 --larg=16 --alt=15 --px='$PX' --am='$AM' --passo=.062 --saida='$D'/$0_$1.png > '$D'/$0_$1.log 2>&1' < $D/lista.txt; touch $D/PRONTO
