# resumo_eco.py ARQUIVOS... : cristal por origem, trocas e sobra, por capítulo
import sys,re,ast,collections
C=collections.defaultdict(lambda: collections.defaultdict(float)); N=collections.Counter(); V=collections.Counter(); H=collections.defaultdict(list); F=collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f,errors='ignore'):
        m=re.match(r'ECO\s+cap (\d+)',l)
        if not m: continue
        c=int(m[1]); d=l[l.index('{'):] if '{' in l else ''
        if d:
            for k,v in ast.literal_eval(d.strip()).items(): C[c][k]+=v
            t=ast.literal_eval(d.strip()).get('-n_trocas',0)
            if 'entrou na luta' in l: F[c].append(t)
        if ' vitoria ' in l or ' derrota ' in l:
            N[c]+=1; V[c]+=' vitoria ' in l
            a=re.search(r'vida (-?\d+)/(\d+)',l); H[c].append(int(a[1])/int(a[2])); C[c]['sobra']+=int(re.search(r'sobrou (-?\d+)',l)[1])
        if 'começa com' in l: C[c]['inicio']+=int(re.search(r'com (\d+) de',l)[1])
print('cap  jogos venceu vida | inicio monstros fimonda fonte pedra raio ouro | TOTAL | compras trocas | nº trocas (pior loja) | sobra')
for c in sorted(N):
    n=N[c]; g=lambda k: C[c][k]/n
    tot=g('inicio')+sum(g(k) for k in ['monstros','fim de onda','fonte','pedra maldita','raio faminto','eco dourado','evento'])
    print(f"{c:3d} {n:5d} {V[c]/n:6.0%} {sum(H[c])/n:5.0%} | {g('inicio'):5.0f} {g('monstros'):7.0f} {g('fim de onda'):7.0f} {g('fonte'):6.0f} {g('pedra maldita'):5.0f} {g('raio faminto'):4.0f} {g('eco dourado'):4.0f} | {tot:5.0f} | {g('-comprar'):6.0f} {g('-trocar'):6.0f} | {g('-n_trocas'):6.0f} ({max(F[c])}) | {g('sobra'):5.0f}")
