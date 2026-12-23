#!/bin/bash
# esperto.sh NOME PROJETO MELHORIAS CAPS SEMENTES... : resumo do robô esperto
N=$1; P=$2; M=$3; C=$4; shift 4; S=/tmp/claude-0/s/675644791085/scratchpad/bal; G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; mkdir -p $S; rm -f $S/e_${N}_*.txt; cd $P
printf '%s\n' "$@" | xargs -P4 -I{} sh -c "XDG_DATA_HOME=/tmp/kxd/e_$N{} timeout ${TEMPO:-90} $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/esperto.gd -- --robo --semente={} --caps=$C --melhorias=$M $EXTRA > $S/e_${N}_{}.txt 2>&1; rm -rf /tmp/kxd/e_$N{}"
python3 - $S/e_$N <<'PY'
import glob,sys,collections
R=collections.defaultdict(list)
for f in glob.glob(sys.argv[1]+'_*.txt'):
    for l in open(f,errors='ignore'):
        if l.startswith('ESP ') and 'travou' not in l:
            p=l.split(); R[int(p[1])].append((p[2]=='V',float(p[4]),int(p[5]),float(p[6]),float(p[7]) if len(p)>7 else 0))
        elif 'travou' in l: print('TRAVOU',f)
print('cap  jogos venceu  menor vida  trocas  força no chefe')
t=[0,0,0]
for c in sorted(R):
    r=R[c]; n=len(r); print(f"{c:3d} {n:5d} {sum(x[0] for x in r)/n:6.0%} {sum(max(0,x[1]) for x in r)/n:10.0%} {sum(x[2] for x in r)/n:8.0f} {sum(x[4] for x in r)/n:10.0f}"); t[0]+=n; t[1]+=sum(x[0] for x in r); t[2]+=sum(max(0,x[1]) for x in r)
print(f'média: venceu {t[1]/max(1,t[0]):.0%} · menor vida {t[2]/max(1,t[0]):.0%}')
PY
grep -h "SCRIPT ERROR" $S/e_${N}_*.txt | sort | uniq -c | head -3
