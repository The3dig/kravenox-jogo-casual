# A bancada das fases: cada fase é uma fila de trechos (chão, fosso, túnel, chaminé, arena...) postos um depois do outro. Grava N.txt (o mapa) e N.json (o que mora nele).
# Coisas num trecho: 'tipo[:arg]@dx[,dz][xN][~]' separadas por espaço (dz conta do chão; xN = quantas moedas; ~ = em arco). Enfeites: 'peça@dx[,dz][/k=v/k=v]'.
# Pulo simples: 2,9 de altura e 5 de distância; duplo: 5 e 9. Garras na parede: da fase 2 em diante.
import json, os, re, random
AQ = os.path.dirname(os.path.abspath(__file__)); VOA = dict(eco=2.4, fragmento=2.2, servo=3.4); ARG = dict(ovo='d', memoria='n', encontro='id', cristal='g')
class Obra:
    def __init__(s, n, nome, W, H=30, cap=1, z=6, tema=None): s.n, s.nome, s.W, s.H, s.cap, s.z, s.x, s.x0, s.z0 = n, nome, W, H, cap, z, 0, 0, z; s.G = [['.'] * W for _ in range(H)]; s.A, s.V, s.S = [], [], []; s.E, s.D, s.L, s.R = [], [], [], random.Random(n * 77); s.t = s.cume = s.fundo = 0; s.plano = []
    def poe(s, x0, z0, x1, z1, c='#'):
        for z in range(max(0, z0), min(s.H - 1, z1) + 1):
            for x in range(max(0, x0), min(s.W - 1, x1) + 1): s.G[z][x] = c
    def e(s, t, x, z, **k): s.E.append(dict(t=t, x=round(x, 2), z=round(z, 2), **k)); return s
    def _base(s, n, t=None, cume=None):
        if t is not None: s.t = t
        if cume is not None: s.cume = cume
        s.x0, s.z0 = s.x, s.z; s.x += n
        if s.t: s.poe(s.x0, s.z + s.t, s.x - 1, (s.cume or s.H) - 1)
    def coisas(s, txt):
        for q in txt.split():
            m = re.match(r'(\w+)(?::([\w-]+))?@([\d.]+)(?:,(-?[\d.]+))?(?:x(\d+))?(~)?$', q); assert m, q; t, a, x, dz, n, arco = m.groups(); k = {}
            if a: k[ARG.get(t, 'a')] = int(a) if a.isdigit() else a
            if n: k['n'] = int(n)
            if arco: k['arco'] = 1
            s.e(t, s.x0 + float(x), s.z0 + (float(dz) if dz else VOA.get(t, 1.2 if t == 'moeda' else 0)), **k)
        return s
    def dec(s, txt):
        for q in txt.split():
            a, *k = q.split('/'); nome, p = a.split('@'); p = [float(v) for v in p.split(',')]; k = {i.split('=')[0]: float(i.split('=')[1]) if '.' in i else int(i.split('=')[1]) for i in k}; x, z = s.x0 + p[0], s.z0 + (p[1] if len(p) > 1 else 0)
            if nome in ('casa', 'arvore', 'raizona', 'cipo', 'coluna', 'arco', 'cristalzao', 'tumulo', 'sino', 'campanario', 'estandarte', 'costelas', 'cranio', 'torre', 'entulho', 'poco', 'arvorec', 'arvoref'): k.setdefault('sem', int(x * 3) % 97)
            xy = [x, z] if nome not in ('cerca', 'ponte') else [x, x + k.pop('l', 4), z]; s.D.append([nome, [round(v, 2) for v in xy], k])
        return s
    # ---- trechos
    def chao(s, n, c='', d='', **k): s._base(n, **k); s.poe(s.x0, 0, s.x - 1, s.z - 1); s.plano.append((s.x0, s.x, s.z)); return s.coisas(c).dec(d)
    def fosso(s, n, c='', d='', **k): s._base(n, **k); f = max(0, s.z - s.fundo) if s.fundo else 0; s.poe(s.x0, 0, s.x - 1, f); s.poe(s.x0, f + 1, s.x - 1, f + 2, '~'); return s.coisas(c).dec(d)
    def pontas(s, n, c='', d='', **k): s._base(n, **k); s.poe(s.x0, 0, s.x - 1, s.z - 2); s.poe(s.x0, s.z - 1, s.x - 1, s.z - 1, '^'); return s.coisas(c).dec(d)
    def sobe(s, d): s.z += d; return s
    def desce(s, d): s.z -= d; return s
    def escada(s, n, d, l=3, c=''): [s.sobe(d).chao(l) for _ in range(n)]; return s.coisas(c)
    # poço para subir com as garras: h de altura entre duas paredes; o chão continua lá em cima
    def chamine(s, w, h, c='', d=''): s._base(w, t=0); s.poe(s.x0, 0, s.x - 1, s.z - 1); s.coisas(c).dec(d); s.z += h; return s
    # nicho escondido atrás de uma parede rachada, cavado por baixo do último trecho
    def nicho(s, z, l=5, alt=3, c=''): u = s.z0; s.poe(s.x0, z, s.x0 + l - 1, z + alt - 1, '.'); s.z0 = z; s.rachada(0, alt); s.coisas(c); s.z0 = u; return s
    def buraco(s, w, h, c='', d=''): s._base(w, t=0); s.z -= h; s.z0 = s.z; s.poe(s.x0, 0, s.x - 1, s.z - 1); return s.coisas(c).dec(d)
    # ---- o que fica no ar, contando do começo do último trecho
    def pedra(s, dx, alt, l=3, e=1): x = int(s.x0 + dx); s.poe(x, s.z0 + alt - e, x + l - 1, s.z0 + alt - 1); return s
    def tab(s, *L): [s.e('tabua', s.x0 + dx, s.z0 + alt) for dx, alt in L]; return s
    def lousa(s, dx, alt, ax=0, az=0, v=.8): return s.e('lousa', s.x0 + dx, s.z0 + alt, dx=ax, dz=az, v=v)
    def lajes(s, dx, alt, n): [s.e('laje', s.x0 + dx + i + .5, s.z0 + alt) for i in range(n)]; return s
    def rachada(s, dx, h=3, alt=0, so=0): x = int(s.x0 + dx); s.poe(x, s.z0 + alt, x, s.z0 + alt + h - 1, 'Q'); return s.e('rachada', x, s.z0 + alt, h=h, **(dict(so=1) if so else {}))
    def arena(s, w, quem, alt=13, cx=None, porta=3, plats=(), d='', muro=0, c=''):
        """a arena: portão à esquerda, parede à direita que só abre com o chefe no chão; plats = de onde fugir por cima"""
        s._base(1, t=5, cume=s.z + alt); s.poe(s.x0, 0, s.x - 1, s.z - 1); g = s.x0; s._base(w, t=0); s.poe(s.x0, 0, s.x - 1, s.z - 1); s.plano.append((s.x0, s.x, s.z)); s.coisas(c).dec(d); x1 = s.x
        for t, dx, z, *k in plats: s.e(t, s.x0 + dx, s.z + z, **(k[0] if k else dict(dx=0, dz=.08, v=1.0) if t == 'lousa' else {}))
        s.e('portao', g, s.z, h=5, x1=x1); s.e('chefe', s.x0 + (cx or w * .72), s.z, quem=quem); s._base(2, t=porta, cume=s.z + alt); s.poe(s.x0, 0, s.x - 1, s.z - 1); s.rachada(0, porta, 0, 1); s.rachada(1, porta, 0, 1); s.t = 0; return s
    # ---- o que cada lugar tem de diferente (jogo/lugares.js); tudo conta do começo do último trecho
    def _p(s, t, a_, b_, **k): return s.e(t, s.x0 + a_, s.z0 + b_, **k)
    def pend(s, *L, l=4.2, a=1.0, v=1.9): [s._p('pendulo', dx, alt, l=l, a=a, v=v, f=round(i * 1.3, 2)) for i, (dx, alt) in enumerate(L)]; return s
    def feixe(s, dx, alt, ax=0, az=0, p=3.0, n=1.2, f=0.0, id=0): return s._p('feixe', dx, alt, dx=ax, dz=az, p=p, n=n, f=f, **(dict(id=id) if id else {}))
    def labareda(s, dx, alt, h=3.4, p=3.0, n=1.2, f=0.0): return s._p('labareda', dx, alt, h=h, p=p, n=n, f=f)      # fogo que sobe e some
    def pulso(s, *L, p=3.2): [s.e('tabua', s.x0 + dx, s.z0 + alt, pulso=p, lado=k) for dx, alt, k in L]; return s      # chão que existe só em metade das batidas
    def olho(s, dx, alt, cada=2.2, f=0.0, **k): return s._p('olho', dx, alt, cada=cada, f=f, **k)
    def pedras(s, dx, l, alt, cada=1.0): return s._p('pedras', dx, alt, l=l, cada=cada)
    def selo(s, dx, alt, id=1): return s._p('selo', dx, alt, id=id)
    def porta(s, dx, id=1, h=3, alt=0, teto=1): x = int(s.x0 + dx); z = s.z0 + alt; s.poe(x, z, x, z + h - 1, 'Q'); (teto and s.poe(x, z + h, x, next((q for q in range(z + h, s.H) if s.G[q][x] == '#'), s.H) - 1)); return s.e('porta', x, z, h=h, id=id)
    def cerco(s, dx, w, ondas): return s.e('cerco', int(s.x0 + dx) + .5, s.z0, x1=int(s.x0 + dx) + w + .5, ondas=ondas)
    def fuga(s, dx, l, v=5.0, txt='Corra!'): return s._p('fuga', dx, 0, x1=round(s.x0 + dx + l, 2), v=v, txt=txt)
    def sobefuga(s, dx, h, v=3.0, txt='Suba!', alt=1.5, larg=0): return s._p('fuga', dx, 0, y1=round(s.z0 + h, 2), gat=alt, v=v, txt=txt, cima=1, x1=round(s.x0 + (larg or s.x - s.x0 + 2), 2))
    def veus(s, *L): [s.e('tabua', s.x0 + dx, s.z0 + alt, veu=1) for dx, alt in L]; return s      # chão que só aparece de perto
    def lago(s, x0, x1, z0, z1): s.A.append([x0, x1, z0, z1]); return s
    def aviso(s, dx, n): return s._p('aviso', dx, 0, n=n)
    def agua(s, dx, w, z0, z1): s.A.append([s.x0 + dx, s.x0 + dx + w, z0, z1]); return s
    def mare(s, ate, v=1.4, dx=0, sobe=None, i=None): return s._p('mare', dx, 0, i=len(s.A) - 1 if i is None else i, ate=ate, v=v, **(dict(sobe=sobe) if sobe else {}))
    def vento(s, dx, w, z0, z1, vx=0, vy=0, p=0): s.V.append([s.x0 + dx, s.x0 + dx + w, z0, z1, vx, vy] + ([p] if p else [])); return s
    def escuro(s, x0, x1, z0=0, z1=99, k=.93): s.S.append([x0, x1, z0, z1, k]); return s
    def saida(s, n=14, c='', d=''): s.chao(n, c, d); s.e('luz', s.x - 3, s.z + 2.2); s.e('saida', s.x - 3, s.z); return s
    # enfeites sorteados pelo chão livre: pecas = [(peso, texto)]
    def enfeita(s, pecas, passo=(3.2, 6.5), de=0, ate=1e9):
        for a, b, z in s.plano:
            x = a + s.R.uniform(.8, 2.4)
            while x < b - 1:
                if de < x < ate and not any(abs(q[1][0] - x) < (3.4 if q[0] in ('casa', 'torre', 'campanario') else 1.6) for q in s.D): i = s.R.choices(pecas, [p for p, _ in pecas])[0][1]; u, v = s.x0, s.z0; s.x0, s.z0 = x, z; nome, *k = i.split('/'); s.dec('/'.join([nome + '@0'] + k)); s.x0, s.z0 = u, v
                x += s.R.uniform(*passo)
        return s
    def tampa(s, alto=16, raio=14):
        # céu que ninguém vê não precisa ser esculpido: fecha tudo o que fica bem acima do ponto mais alto de cada lugar
        T = []
        for x in range(s.W):
            z = max((q for q in range(1, s.H) if s.G[q][x] == '.' and s.G[q - 1][x] != '.' and q < s.H - 6), default=0); T.append(z)
        for e in s.E:
            if 0 <= int(e['x']) < s.W and e['t'] not in ('vento',): T[int(e['x'])] = max(T[int(e['x'])], int(e['z']))
        for x in range(s.W):
            m = max(T[max(0, x - raio):x + raio + 1]) + alto
            for z in range(m, s.H): s.G[z][x] = '#'
        return s
    def fim(s):
        s.poe(s.x, 0, s.W - 1, s.H - 1); assert s.x <= s.W, (s.x, s.W); s.W = min(s.W, (s.x + 15) // 16 * 16 if s.x + 1 < s.W else s.W); s.G = [l[:s.W] for l in s.G]
        open(f'{AQ}/{s.n}.txt', 'w').write('\n'.join([s.nome, 'MAPA'] + [''.join(l) for l in s.G[::-1]]) + '\n'); json.dump(dict(nome=s.nome, cap=s.cap, W=s.W, H=s.H, coisas=s.E, decor=s.D, luzes=s.L, **{k: v for k, v in (('aguas', s.A), ('ventos', s.V), ('escuros', s.S)) if v}), open(f'{AQ}/{s.n}.json', 'w'), ensure_ascii=False); return s
    def mostra(s):
        M = [l[:] for l in s.G]
        for e in s.E:
            x, z = int(e['x']), int(e['z'])
            if 0 <= z < s.H and 0 <= x < s.W and M[z][x] in '.~': M[z][x] = {'moeda': '*', 'pendulo': 'J', 'feixe': '+', 'olho': '@', 'selo': 'o', 'cerco': '(', 'fuga': 'F', 'pedras': ':', 'cristal': 'c', 'ovo': '0', 'memoria': 'M', 'ponto': 'P', 'laje': '=', 'lousa': '-', 'tabua': '_', 'inicio': 'K', 'estaca': 'v', 'chefe': 'B', 'saida': 'S', 'portao': '|', 'encontro': '@', 'mola': 'm', 'luz': 'o'}.get(e['t'], e['t'][0])
        for a in range(0, s.W, 160): print(''.join(str(x // 10 % 10) if x % 10 == 0 else ' ' for x in range(a, min(s.W, a + 160)))); print('\n'.join(''.join(l[a:a + 160]) for l in M[::-1] if set(''.join(l[a:a + 160])) != {'.'}))
