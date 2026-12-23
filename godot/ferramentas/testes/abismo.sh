#!/bin/bash
# abismo.sh PROJETO NOME : ondas e dano médios do robô
G=/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64
for c in 8 20 40 60; do (XDG_DATA_HOME=/tmp/kxd/ab_$2$c timeout ${3:-50} $G --headless --path $1 --fixed-fps 60 -s /home/user/ferr/testes/abismo.gd -- --robo --caps=$c --vezes=8 2>&1 | grep -E "^ABI|SCRIPT ERR" > /tmp/kxd/abi_$2_$c.txt) & done; wait
cat /tmp/kxd/abi_$2_*.txt | awk -v n=$2 '/ABI/{o[$2]+=$3;d[$2]+=$4;q[$2]++} /SCRIPT/{e++} END{for(c in q) printf "%s cap %d: onda %.1f · dano %.2f mi (%d partidas)\n",n,c,o[c]/q[c],d[c]/q[c]/1e6,q[c]; if(e) print "ERROS",e}' | sort -t' ' -k3,3n
