import sys,glob,collections
def ler(pref):
    r=[]
    for f in sorted(glob.glob(pref+'_*.txt')):
        d=collections.OrderedDict()
        for l in open(f,errors='ignore'):
            if l.startswith('BAL ') and not l.startswith('BAL FIM'):
                p=l.split()[1:]
                d.setdefault(int(p[0]),[]).append((p[1],float(p[3]),float(p[4]),int(p[5]),int(p[6])))
        r.append(d)
    return r
rs=ler(sys.argv[1])
print('campanhas',len(rs),'capítulos vencidos',[max(d) if d else 0 for d in rs],'derrotas',[sum(1 for c in d for t in d[c] if t[0]=='D') for d in rs])
print('tempo total (min, 1x)',[round(sum(t[1] for c in d for t in d[c])/60) for d in rs])
blocos=[(1,4),(5,8),(9,12),(13,16),(17,20),(21,28),(29,36),(37,48),(49,60),(61,76)]
for a,b in blocos:
    der=[];tv=[];hp=[]
    for d in rs:
        for c in range(a,b+1):
            if c in d:
                der.append(sum(1 for t in d[c] if t[0]=='D'))
                v=[t for t in d[c] if t[0]=='V']
                if v: tv.append(v[-1][1]); hp.append(v[-1][2])
    if der: print(f'cap {a}-{b}: derrotas por cap {sum(der)/len(der):.2f} · tempo de onda na vitória {sum(tv)/len(tv):.0f}s · menor vida {sum(hp)/len(hp):.0%}')
det=[(sum(sum(1 for t in d.get(c,[]) if t[0]=='D') for d in rs),c) for c in range(1,77)]
print('mais difíceis:',[f'cap {c}: {n}' for n,c in sorted(det,reverse=True)[:10]])
