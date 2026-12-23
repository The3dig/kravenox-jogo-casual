#!/bin/bash
# eco.sh NOME PROJETO MELHORIAS CAPS SEMENTES... : economia do cristal, em paralelo
N=$1; P=$2; M=$3; C=$4; shift 4; G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; cd $P; rm -f /tmp/kxd/eco/${N}_*.txt
for s in "$@"; do (XDG_DATA_HOME=/tmp/kxd/eco_$N$s timeout ${TEMPO:-300} $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/economia.gd -- --robo --semente=$s --caps=$C --melhorias=$M > /tmp/kxd/eco/${N}_$s.txt 2>&1) & done; wait
python3 /home/user/ferr/testes/resumo_eco.py /tmp/kxd/eco/${N}_*.txt; grep -h "SCRIPT ERROR" /tmp/kxd/eco/${N}_*.txt | sort | uniq -c | head -3
