#!/bin/bash
# bal.sh NOME [sementes...] : campanhas completas de robô em paralelo e o resumo
N=$1; shift; S=/tmp/claude-0/s/675644791085/scratchpad/bal; G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; mkdir -p $S; rm -f $S/${N}_*.txt; cd ${PROJ:-/home/user/kravenox-jogo-casual/godot}
for s in ${@:-1 2 3 4}; do (XDG_DATA_HOME=/tmp/kxd/bal_$N$s timeout ${TEMPO:-100} $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/balanco.gd -- --robo --semente=$s > $S/${N}_$s.txt 2>&1) & done; wait
python3 /home/user/ferr/testes/resumo_bal.py $S/$N; grep -h "SCRIPT ERROR" $S/${N}_*.txt | sort | uniq -c | head -5
