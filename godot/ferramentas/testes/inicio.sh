#!/bin/bash
# inicio.sh NOME ATE [n sementes] : só o começo da campanha, muitas sementes; derrotas por capítulo
N=$1; A=$2; Q=${3:-16}; S=/tmp/claude-0/s/675644791085/scratchpad/bal; G=/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64; rm -f $S/ini_${N}_*.txt; cd /home/user/kravenox-jogo-casual/godot
seq 1 $Q | xargs -P 4 -I{} sh -c "XDG_DATA_HOME=/tmp/kxd/ini_{} timeout 60 $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/balanco.gd -- --robo --semente={} --ate=$A > $S/ini_${N}_{}.txt 2>&1"
python3 - "$S/ini_$N" $A <<'PY'
import sys,glob,collections
d=collections.Counter(); v=collections.defaultdict(list); n=0
for f in glob.glob(sys.argv[1]+'_*.txt'):
    n+=1
    for l in open(f,errors='ignore'):
        if l.startswith('BAL ') and 'FIM' not in l:
            p=l.split(); c=int(p[1])
            if p[2]=='D': d[c]+=1
            else: v[c].append(float(p[5]))
print('campanhas',n,'· derrotas por capítulo (média) e vida mínima na vitória')
print(' '.join(f'{c}:{d[c]/n:.2f}({sum(v[c])/max(1,len(v[c])):.0%})' for c in range(1,int(sys.argv[2])+1)))
PY
