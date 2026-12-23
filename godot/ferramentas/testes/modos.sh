#!/bin/bash
# modos.sh : robôs dos 4 modos em paralelo, 5 níveis de progresso
G=/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64; cd /home/user/kravenox-jogo-casual/godot
for m in horda cacada colosso refugio; do (XDG_DATA_HOME=/tmp/kxd/md_$m timeout 80 $G --headless --path . --fixed-fps 60 -s /home/user/ferr/testes/modos.gd -- --robo --modo=$m --vezes=${1:-4} --caps=${2:-5,20,40,76} --niveis=${3:-1,3,5,7,9} > /tmp/kxd/md_$m.txt 2>&1) & done; wait
grep -h "SCRIPT ERROR" /tmp/kxd/md_*.txt | sort | uniq -c | head
python3 - <<'PY'
import re,collections
for m in ['horda','cacada','colosso','refugio']:
    d=collections.OrderedDict()
    for l in open(f'/tmp/kxd/md_{m}.txt',errors='ignore'):
        g=re.match(r'MODO \w+ cap (\d+) nv (\d+): (\w+) · pontos (\d+) · tempo (\d+) s · vida (-?\d+)% · torre (-?\d+)% · prêmio (\d+)',l)
        if g: d.setdefault(int(g[1]),collections.OrderedDict()).setdefault(int(g[2]),[]).append(g.groups()[2:])
    print('==',m)
    for c,q in d.items(): print(f'  cap {c}:', ' | '.join(f"nv{n} {sum(x[0]=='venceu' for x in v)}/{len(v)} (pts {sum(int(x[1]) for x in v)//len(v)}, vida {sum(int(x[3]) for x in v)//len(v)}%, prêmio {sum(int(x[5]) for x in v)//len(v)})" for n,v in q.items()))
PY
