#!/bin/bash
# massacre.sh <pasta de saída> <ações> : roda macacos com perfis e sementes diferentes
S=$1; N=$2; G=/home/user/ferr/Godot_v4.5-stable_linux.x86_64; P=/home/user/kravenox-jogo-casual/godot
[ -n "$GODOT" ] && G=$GODOT
[ -n "$PROJ" ] && P=$PROJ
mkdir -p $S; cd $P
rodar() { # semente perfil idioma conta
  export XDG_DATA_HOME=/tmp/kxd/m$1; rm -rf $XDG_DATA_HOME; mkdir -p $XDG_DATA_HOME
  NO_PROXY='*' timeout 1500 $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/macaco.gd -- --semente=$1 --acoes=$N --perfil=$2 --idioma=$3 --conta=$4 --servidor-duelo=ws://127.0.0.1:8799 > $S/m$1-$2-$3.txt 2>&1
}
LISTA=${LISTA:-'11:novo:pt:- 12:meio:pt:- 13:fim:pt:- 21:novo:en:- 22:meio:en:- 23:fim:en:- 31:meio:pt:zz 32:fim:en:zz 33:novo:pt:zz'}
for x in $LISTA; do IFS=: read -r a b c d <<< "$x"; [ "$d" = "-" ] && d=; rodar $a $b $c $d & while [ $(jobs -rp | wc -l) -ge ${PAR:-4} ]; do sleep 0.3; done; done; wait
echo; echo "== resumo"; cat $S/m*.txt | grep -E "SCRIPT ERROR|USER ERROR|^ERROR" | sort | uniq -c | sort -rn | head -40
grep -h "MACACO fim" $S/m*.txt
