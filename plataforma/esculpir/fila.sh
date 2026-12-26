#!/bin/bash
# fila.sh : dois trabalhadores que pegam uma linha por vez de /tmp/fila.txt e executam. Rode uma vez; ele fica esperando mais trabalho.
export KIT=/home/user/kravenox-jogar/kit-kravenox/herois/fonte KITS=${KITS:-/home/claude/the3dig/kit/kit-kravenox} OMP_NUM_THREADS=2 PY=/home/user/ferr/bl/bin/python; cd "$(dirname "$0")"; touch /tmp/fila.txt
trabalha() { while true; do l=$( (flock 9; head -n1 /tmp/fila.txt; sed -i 1d /tmp/fila.txt) 9>/tmp/fila.lock ); if [ -z "$l" ]; then sleep 2; else eval "$l"; fi; done; }
for i in $(seq ${1:-2}); do trabalha & done; wait
