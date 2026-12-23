#!/bin/bash
# abismo2.sh NOME PROJETO CAPS SEMENTES... : muitas partidas de Abismo, 4 por vez
N=$1; P=$2; C=$3; shift 3; G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; rm -f /tmp/kxd/ab2_${N}_*.txt; cd $P
for c in ${C//,/ }; do for s in "$@"; do echo "$c $s"; done; done | xargs -P4 -L1 sh -c "XDG_DATA_HOME=/tmp/kxd/ab2h_$N\$0_\$1 timeout 60 $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/abismo.gd -- --robo --caps=\$0 --vezes=1 --semente=\$1 2>&1 | grep -E '^ABI|SCRIPT ERR' > /tmp/kxd/ab2_${N}_\$0_\$1.txt; rm -rf /tmp/kxd/ab2h_$N\$0_\$1"
