#!/bin/bash
# obj.sh PASTA ESPERA : objetos em qualidade final, depois que o marcador ESPERA aparecer
export OMP_NUM_THREADS=4; cd "$(dirname "$0")"; rm -f $1/PRONTO; while [ -n "$2" ] && [ ! -f "$2" ]; do sleep 5; done; /home/user/ferr/bl/bin/python objetos3d.py --saida=$1 --am=24 > $1.log 2>&1; touch $1/PRONTO
