#!/bin/bash
# fundos.sh PASTA ESPERA : as três camadas de fundo em qualidade final
export OMP_NUM_THREADS=4; cd "$(dirname "$0")"; mkdir -p $1; rm -f $1/PRONTO; while [ -n "$2" ] && [ ! -f "$2" ]; do sleep 5; done; PY=/home/user/ferr/bl/bin/python
$PY fundo3d.py --camada=c --px=36 --am=14 --saida=$1/c.png > $1/c.log 2>&1; $PY fundo3d.py --camada=a --px=64 --am=28 --saida=$1/a.png > $1/a.log 2>&1; $PY fundo3d.py --camada=b --px=60 --am=28 --saida=$1/b.png > $1/b.log 2>&1; touch $1/PRONTO
