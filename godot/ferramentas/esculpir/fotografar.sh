#!/bin/bash
# fotografar.sh PASTA [nomes...] : esculpe e fotografa as criaturas em alta (uns 20 min para todas).
# PY = o Python com bpy, numpy, scipy, scikit-image e pillow. Depois: acabamento.py PASTA ../../assets/arte
D=$(cd "$(dirname "$0")" && pwd); S=$1; shift; mkdir -p "$S"; PY=${PY:-python3}; AM=${AM:-72}
for n in ${@:-coisa devorador reivazio caos primeiro larvamae semrosto gigante punho larva sentinela esfera verme raiz eco fragmento soldado servo}; do
  case $n in
    coisa) a="coisa.py --w=1106 --h=900 --passo=0.0115";; devorador) a="devorador.py --w=1161 --h=900 --passo=0.0115";;
    reivazio) a="reivazio.py --w=929 --h=950 --passo=0.011";; caos) a="caos.py --w=1080 --h=1080 --passo=0.0098";; primeiro) a="primeiro.py --w=1100 --h=990 --passo=0.0095";; larvamae) a="larvamae.py --w=1210 --h=900 --passo=0.0115";;
    gigante) a="gigante.py corpo --w=1166 --h=1056 --passo=0.0145";; punho) a="gigante.py punho --w=572 --h=836 --passo=0.0145";;
    larva) a="larvamae.py --filhote --w=1022 --h=760 --passo=0.0125";; sentinela) a="semrosto.py --comum --w=656 --h=820 --passo=0.0125";;
    semrosto) a="semrosto.py --w=768 --h=960 --passo=0.0115";; *) a="menores.py $n --h=760 --passo=0.0105";;
  esac
  "$PY" "$D"/$a --am=$AM --saida="$S/$n.png" > "$S/$n.log" 2>&1 && echo "$n pronto" || echo "$n ERRO"
done
