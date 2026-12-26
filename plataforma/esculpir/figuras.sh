#!/bin/bash
# figuras.sh PASTA : todos os quadros do Kravenox (formas 0 a 1) e dos bichos da fase 1, um depois do outro. Marcador PASTA/PRONTO
export KIT=/home/user/kravenox-jogar/kit-kravenox/herois/fonte OMP_NUM_THREADS=4; cd "$(dirname "$0")"; D=$1; mkdir -p $D; rm -f $D/PRONTO; PY=/home/user/ferr/bl/bin/python
while [ -n "$2" ] && [ ! -f "$2" ]; do sleep 5; done
$PY kx_mov.py --forma=0 --saida=$D/kx0 --u=26 --am=16 > $D/kx0.log 2>&1
$PY bicho_mov.py --bicho=larva --saida=$D/larva --u=76 --am=14 --passo=.018 > $D/larva.log 2>&1
$PY bicho_mov.py --bicho=longa --saida=$D/longa --u=76 --am=14 --passo=.018 --lu=5.0 --cx=-.3 > $D/longa.log 2>&1
$PY bicho_mov.py --bicho=eco --saida=$D/eco --u=80 --am=14 --passo=.016 --lu=3.0 --au=2.9 > $D/eco.log 2>&1
$PY bicho_mov.py --bicho=larvamae --saida=$D/larvamae --u=150 --am=14 --passo=.014 --lu=4.2 --au=3.0 > $D/larvamae.log 2>&1
touch $D/PRONTO
