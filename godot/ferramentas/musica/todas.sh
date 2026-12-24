#!/bin/bash
# todas.sh SAIDA PROCESSOS [faixas...] : regrava várias faixas ao mesmo tempo
S=$1; N=$2; shift 2
F=${@:-abismo floresta antigo valdora primeiro origem alem guerra reiVazio guerraMundos primeiroMundo entre cidade biblioteca fortaleza estrelas semNome aster vale memoria seraphyne auren escolha despedida caos reino batalha chefe espinhos vitoria gameover}
echo $F | tr ' ' '\n' | xargs -P $N -I{} sh -c "OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 orquestra.py $S {} >> $S/log.txt 2>&1 || echo 'FALHOU {}' >> $S/log.txt"
echo TERMINOU >> $S/log.txt
