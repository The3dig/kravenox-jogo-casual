#!/bin/bash
# lajes_todas.sh PASTA TAMANHO AMOSTRAS VARIACOES : as 24 lajes em quatro partes ao mesmo tempo (PY = python com bpy)
PY=${PY:-python}; cd "$(dirname "$0")"; mkdir -p "$1"; rm -f "$1/pronto" "$1/log.txt"
printf '%s\n' ${5:-1,5,9,13,17,21 2,6,10,14,18,22 3,7,11,15,19,23 4,8,12,16,20,24} | xargs -P4 -I{} sh -c "$PY lajes.py --mundo={} --variacao=${4:-0,1,2} --saida=$1 --tam=${2:-320} --am=${3:-24} 2>&1 | grep -E 'Error|line [0-9]|^laje' >> $1/log.txt"
touch "$1/pronto"
