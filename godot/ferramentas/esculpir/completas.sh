#!/bin/bash
# completas.sh PASTA [nomes...] : todas as criaturas em versão completa para o MMO (uns 10 mil triângulos, texturas de 1024)
# PY = o Python com bpy. Depois: kit_criaturas.py PASTA ../../../../kravenox-jogar/kit-kravenox/criaturas
D=$(cd "$(dirname "$0")" && pwd); S=$1; shift; mkdir -p "$S"; PY=${PY:-python3}; export PY D S; rm -f "$S/feito.txt" "$S/pronto"
faz() { case $1 in reivazio) a="reivazio.py --passo=0.019 --altura=4.55 --sombra=0.7";; larvamae) a="larvamae.py --passo=0.019 --altura=3.12";; gigante) a="gigante.py corpo --passo=0.020 --altura=6.5";; gigante-punho) a="gigante.py punho --passo=0.017 --altura=3.2";;
  coisa) a="coisa.py --passo=0.017 --altura=3.86";; devorador) a="devorador.py --passo=0.017 --altura=3.97";; semrosto) a="semrosto.py --passo=0.017 --altura=4.45";; caos) a="caos.py --passo=0.013 --altura=4.0 --tri=11000";; primeiro) a="primeiro.py --passo=0.013 --altura=4.1 --tri=11000";;
  larva) a="larvamae.py --filhote --passo=0.019 --altura=1.16";; sentinela) a="semrosto.py --comum --passo=0.019 --altura=2.65";; esfera) h=1.43;; verme) h=1.43;; raiz) h=1.91;; eco) h=1.96;; fragmento) h=1.64;; soldado) h=2.49;; servo) h=1.85;; esac
  [ -z "$a" ] && a="menores.py $1 --passo=0.016 --altura=$h"; "$PY" "$D"/$a --glb="$S/$1.glb" > "$S/$1.log" 2>&1; [ -s "$S/$1.glb" ] && echo "$1" >> "$S/feito.txt" || echo "ERRO-$1" >> "$S/feito.txt"; }
export -f faz; printf '%s\n' ${@:-gigante coisa devorador reivazio larvamae semrosto caos primeiro gigante-punho larva sentinela esfera verme raiz eco fragmento soldado servo} | xargs -P${PAR:-3} -I{} bash -c 'faz {}'; touch "$S/pronto"
