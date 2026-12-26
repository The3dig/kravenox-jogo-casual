#!/bin/bash
# bonecos.sh PASTA nome nome ... : todos os quadros de cada figura do kit, duas de cada vez. Pula a que já tem _ficha.json
export KITS=${KITS:-/home/claude/the3dig/kit/kit-kravenox} OMP_NUM_THREADS=2; cd "$(dirname "$0")"; D=$1; shift; mkdir -p $D
printf '%s\n' "$@" | xargs -P ${PAR:-2} -I{} bash -c '[ -f '$D'/{}/_ficha.json ] || /home/user/ferr/bl/bin/python boneco.py --fig={} --saida='$D'/{} --am='${AM:-10}' > '$D'/{}.log 2>&1'
