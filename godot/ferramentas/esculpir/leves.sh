#!/bin/bash
# leves.sh PASTA [nomes...] : os nove monstros comuns, o Caos e o Primeiro Irmão em versão leve para o MMO (2.500 a 3.500
# triângulos, texturas de 512, sem relevo)
# PY = o Python com bpy. As alturas são as mesmas de kit-kravenox/criaturas. Depois: kit_criaturas.py --leves
D=$(cd "$(dirname "$0")" && pwd); S=$1; shift; mkdir -p "$S"; PY=${PY:-python3}; export PY D S; rm -f "$S/feito.txt"
faz() { case $1 in larva) a="larvamae.py --filhote --passo=0.015 --altura=1.16 --tri=2500";; sentinela) a="semrosto.py --comum --passo=0.015 --altura=2.65 --tri=2700";;
  eco) a="menores.py eco --passo=0.013 --altura=1.96 --tri=2500";; raiz) a="menores.py raiz --passo=0.013 --altura=1.91 --tri=3000";; fragmento) a="menores.py fragmento --passo=0.013 --altura=1.64 --tri=2500";;
  esfera) a="menores.py esfera --passo=0.013 --altura=1.43 --tri=2500";; verme) a="menores.py verme --passo=0.013 --altura=1.43 --tri=2500";; soldado) a="menores.py soldado --passo=0.013 --altura=2.49 --tri=3000";; servo) a="menores.py servo --passo=0.013 --altura=1.85 --tri=2500";;
  caos) a="caos.py --passo=0.015 --altura=4.0 --tri=3500";; primeiro) a="primeiro.py --passo=0.015 --altura=4.1 --tri=3500";; esac
  "$PY" "$D"/$a --glb="$S/$1.glb" --textura=512 --relevo=0 > "$S/$1.log" 2>&1; [ -s "$S/$1.glb" ] && echo "$1" >> "$S/feito.txt" || echo "ERRO-$1" >> "$S/feito.txt"; }
export -f faz; printf '%s\n' ${@:-larva sentinela eco raiz fragmento esfera verme soldado servo caos primeiro} | xargs -P3 -I{} bash -c 'faz {}'; touch "$S/pronto"
