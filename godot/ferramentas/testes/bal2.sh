#!/bin/bash
# bal2.sh NOME PROJETO ATE SEMENTES : muitas campanhas de robô, 4 por vez, e o resumo por capítulo
N=$1; P=$2; A=$3; shift 3; S=/tmp/claude-0/s/675644791085/scratchpad/bal; G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; mkdir -p $S; rm -f $S/${N}_*.txt; cd $P
printf '%s\n' "$@" | xargs -P4 -I{} sh -c "XDG_DATA_HOME=/tmp/kxd/b2_$N{} timeout ${TEMPO:-100} $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/balanco.gd -- --robo --semente={} --ate=$A > $S/${N}_{}.txt 2>&1; rm -rf /tmp/kxd/b2_$N{}"
python3 /home/user/ferr/testes/resumo_bal.py $S/$N | cut -c1-230; python3 - "$S/$N" <<'PY'
import glob,sys,collections
D=collections.Counter(); T=collections.Counter(); M=collections.Counter()
for f in glob.glob(sys.argv[1]+'_*.txt'):
    for l in open(f,errors='ignore'):
        if l.startswith('BAL ') and 'FIM' not in l:
            p=l.split(); T[int(p[1])]+=p[2]=='V'; D[int(p[1])]+=p[2]=='D'; M[int(p[1])]=max(M[int(p[1])],int(p[3]))
print('derrotas por vitória:',' '.join(f'{c}:{D[c]/max(1,T[c]):.2f}' for c in sorted(T) if c<=20))
print('mais tentativas seguidas num capítulo:',max(M.values()) if M else '-')
PY
grep -h "SCRIPT ERROR" $S/${N}_*.txt | sort | uniq -c | head -3
