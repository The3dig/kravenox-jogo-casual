#!/bin/bash
# enfila.sh FASE [frente] : põe na fila tudo o que a fase precisa (camada do meio, objetos na cor dela e os pedaços). "frente" passa na frente dos outros
cd "$(dirname "$0")"; F=$1; D=/tmp/f$F; mkdir -p $D /tmp/fundos/$F /tmp/obj$F; T=$(mktemp)
[ -f /tmp/fundos/$F/b.png ] || echo "\$PY fundo_b.py --fase=$F --saida=/tmp/fundos/$F/b.png > /tmp/fundos/$F/b.log 2>&1" >> $T
[ -f /tmp/obj$F/machado-00.png ] || echo "\$PY objetos3d.py --tema=$F --saida=/tmp/obj$F --am=9 --so=ponto,laje,lousa,estaca,rachada,grade,onda,pedra,tabua,mola,zespinho,machado > /tmp/obj$F.log 2>&1" >> $T
SO_LISTA=1 ./fase_toda.sh $F $D; while read x z; do [ -f $D/${x}_$z.png ] || echo "\$PY fase3d.py --fase=$F --x=$x --z=$z --larg=16 --alt=15 --px=80 --am=5 --passo=.07 --ricochete=2 --saida=$D/${x}_$z.png > $D/${x}_$z.log 2>&1" >> $T; done < $D/lista.txt
( flock 9; if [ "$2" = frente ]; then cat $T /tmp/fila.txt > /tmp/fila.novo; else cat /tmp/fila.txt $T > /tmp/fila.novo; fi; mv /tmp/fila.novo /tmp/fila.txt ) 9>/tmp/fila.lock; wc -l < $T; rm $T
