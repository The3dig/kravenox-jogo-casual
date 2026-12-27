# Peças de cenário esculpidas por código: casas, árvores mortas, colunas, túmulos, sinos, cristais com gente dentro... Ficam atrás do caminho.
# Cada peça junta malhas por material em P (um dicionário); poe(P, tema) vira objetos do Blender. Medidas em casas do mapa: x para o lado, y para o fundo, z para cima.
from rocha import *
import glob as _glob
KITS = os.environ.get('KITS', '/home/claude/the3dig/kit/kit-kravenox')
RS = lambda n=0: np.random.RandomState(abs(int(n)) % 2 ** 31)


# ---------------------------------------------------------------- malhas simples
def _chanfro():
    """a caixa de quinas cortadas: 24 pontos (sinais e qual eixo recua) e as faces"""
    from scipy.spatial import ConvexHull
    S = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float); V = np.repeat(S, 3, 0); R = np.tile(np.eye(3), (8, 1)); q = V * (1 - .2 * (1 - R)); h = ConvexHull(q); f = h.simplices.copy(); n = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); f[(n * q[f].mean(1)).sum(1) < 0] = f[(n * q[f].mean(1)).sum(1) < 0][:, ::-1]; return V, 1 - R, f
_V, _R, _F = _chanfro()
def caixas(L, b=.035, sem=0, treme=.0):
    """L = [(cx, cy, cz, lx, ly, lz, giro em graus no plano xz, giro em z)]: muitas caixas numa malha só, com o atributo 'tom' sorteado por caixa"""
    L = np.array([tuple(l) + (0,) * (8 - len(l)) for l in L], float); n = len(L); r = RS(sem); h = L[:, None, 3:6] / 2; bb = np.minimum(b, h * .45); v = _V[None] * (h - bb * _R[None]); v = v * (1 + r.uniform(-treme, treme, (n, 24, 3))); g = np.radians(L[:, 6])[:, None]; c, s = np.cos(g), np.sin(g); x, z = v[..., 0] * c - v[..., 2] * s, v[..., 0] * s + v[..., 2] * c; y = v[..., 1]; g = np.radians(L[:, 7])[:, None]; c, s = np.cos(g), np.sin(g); x, y = x * c - y * s, x * s + y * c
    v = np.stack([x, y, z], -1) + L[:, None, :3]; f = (_F[None] + 24 * np.arange(n)[:, None, None]).reshape(-1, 3); return v.reshape(-1, 3), f, {'tom': np.repeat(r.uniform(0, 1, n), 24)}
def torno(perfil, c, m=24, tom=.5):
    """sólido de revolução em volta de z: perfil = [(raio, z)]"""
    p = np.array(perfil, float); a = np.linspace(0, 2 * np.pi, m, endpoint=False); v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], m, 1)], -1).reshape(-1, 3) + np.array(c, float); f = []
    for i in range(len(p) - 1):
        for j in range(m): k = (j + 1) % m; f += [(i * m + j, i * m + k, (i + 1) * m + k), (i * m + j, (i + 1) * m + k, (i + 1) * m + j)]
    return v, np.array(f), {'tom': np.full(len(v), tom)}
def tubo_(pts, r0, r1, sem=0, n=7, m=9, treme=.4, **k): v, f, a = raiz(pts, [r0, (r0 + r1) / 2, r1], sem, 4, .14, 4.0, .10, n, m, treme); return v, f, a
def le_glb(nome, _c={}):
    """os pontos e as faces de um modelo do kit, com a altura 1 e o pé no chão"""
    if nome not in _c:
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=sorted(_glob.glob(KITS + nome))[0], loglevel=50); novos = [o for o in bpy.data.objects if o not in antes]; L = []
        for o in novos:
            if o.type == 'MESH' and len(o.data.vertices) > 200:
                me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); L.append((v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], f.reshape(-1, 3), {}))
        for o in novos: bpy.data.objects.remove(o)
        v, f, _ = junta(L); v = v / v[:, 2].max(); _c[nome] = (v, f)
    return _c[nome]
def modelo(nome, x, y, z, h, giro=0, vira=1):
    v, f = le_glb(nome); g = math.radians(giro); q = v * h; q = np.stack([q[:, 0] * math.cos(g) - q[:, 1] * math.sin(g), q[:, 0] * math.sin(g) + q[:, 1] * math.cos(g), q[:, 2]], 1) + (x, y, z); return q, f, {'tom': np.full(len(q), .5)}


# ---------------------------------------------------------------- as peças
def muro(P, x0, z0, x1, z1, y=1.4, lx=.52, lz=.30, grossa=.35, sem=0, falha=.0, mat='bloco', topo=0.0):
    r = RS(sem); L = []
    for i, z in enumerate(np.arange(z0, z1 - .05, lz)):
        x = x0 - (lx / 2 if i % 2 else 0)
        while x < x1 - .04:
            l = lx * r.uniform(.8, 1.2); a, b = max(x, x0), min(x + l, x1); alto = (z - z0) / max(.1, z1 - z0)
            if b - a > .08 and r.uniform() > falha * alto ** 2 * 3 and z < z1 - topo * (.5 + .5 * math.sin(a * 2.1 + sem)): L.append(((a + b) / 2, y + r.uniform(-.03, .03), z + lz / 2, b - a - .022, grossa + r.uniform(-.05, .05), min(lz, z1 - z) - .022, r.uniform(-.8, .8)))
            x += l
    if L: P.setdefault(mat, []).append(caixas(L, .035, sem, .015))
def janela(P, x, z, y, w=.55, h=.8, acesa=1, arco=True):
    P.setdefault('janela' if acesa else 'breu', []).append(caixas([(x, y, z + h / 2, w, .06, h)], .02)); L = [(x, y - .05, z + h / 2, .05, .06, h), (x, y - .05, z + h * .55, w, .06, .05), (x - w / 2 - .04, y - .06, z + h / 2, .10, .14, h + .16), (x + w / 2 + .04, y - .06, z + h / 2, .10, .14, h + .16), (x, y - .06, z - .04, w + .24, .18, .09), (x, y - .06, z + h + .05, w + .2, .14, .10)]; P.setdefault('madeira', []).append(caixas(L, .015, int(x * 7)))
def casa(P, x, z, y=1.5, w=4.2, h=2.5, sem=0, luz=1, raizes=5, rota=.0):
    r = RS(sem * 7 + 3); t = r.uniform(-.035, .035); Q = {}; muro(Q, -w / 2, 0, w / 2, .62, y, .42, .22, .5, sem); Q.setdefault('reboco', []).append(caixas([(0, y + .12, .6 + (h - .6) / 2, w - .1, .3, h - .6)], .03)); V = []
    for q in np.linspace(-w / 2 + .1, w / 2 - .1, max(3, int(w / 1.3) + 1)): V.append((q, y - .06, h / 2 + .25, .17, .22, h - .5, r.uniform(-1.4, 1.4)))
    V += [(0, y - .07, .66, w + .06, .24, .16), (0, y - .07, h - .04, w + .3, .30, .20), (0, y - .07, h * .60, w, .16, .12)]
    for q in (-1, 1): V.append((q * w * .31, y - .055, h * .80, .11, .15, h * .46, q * 42))
    Q.setdefault('madeira', []).append(caixas(V, .025, sem, .03)); np_ = 1 if w < 3.4 else 2; px = r.choice([-1, 1]) * w * .20; Q['madeira'].append(caixas([(px + k * .16, y - .05, .78, .15, .12, 1.5) for k in range(-2, 3)] + [(px, y - .12, .45, .8, .06, .10), (px, y - .12, 1.15, .8, .06, .10), (px - .48, y - .08, .8, .13, .2, 1.65), (px + .48, y - .08, .8, .13, .2, 1.65), (px, y - .08, 1.62, 1.15, .22, .15)], .015, sem + 3)); Q.setdefault('ferro', []).append(caixas([(px + .26, y - .14, .82, .07, .07, .12)], .01))
    for k in range(np_): qx = -px * (1.1 if np_ == 1 else 1) + (k * 1.15 if np_ == 2 else 0) * (-np.sign(px)) * .9; janela(Q, np.clip(qx, -w / 2 + .5, w / 2 - .5), 1.0, y - .06, .5, .62, luz and (k == 0 or r.uniform() < .5))
    # telhado: fileiras de telhas subindo para o fundo
    ha, L = w * .30 + .5, []; n = max(5, int(ha / .20))
    for i in range(n):
        u = i / n; zz, yy = h + u * ha, y - .35 + u * 1.3; k0 = -w / 2 - .35 + u * .25; k1 = -k0
        for a in np.arange(k0, k1, .30):
            if r.uniform() < rota * (.4 + u): continue
            L.append((a + .15 + (.15 if i % 2 else 0), yy + r.uniform(-.02, .02), zz + r.uniform(-.03, .03) - .10 * math.sin((a - k0) / (k1 - k0) * math.pi) * (1 + rota * 3), .285, .10, .30, r.uniform(-4, 4)))
    Q.setdefault('telha', []).append(caixas(L, .02, sem + 5, .05)); Q['madeira'].append(caixas([(0, y + .92, h + ha, w + .5, .2, .16)] + [(q * (w / 2 + .30), y + .1, h + ha / 2, .13, .16, ha + .2, 0) for q in (-1, 1)] + [(a, y + .35, h + ha * .5, .10, .10, ha, 0) for a in np.linspace(-w / 2 + .3, w / 2 - .3, 5)], .02, sem + 6))
    cx = r.choice([-1, 1]) * w * .28; muro(Q, cx - .28, h + ha * .5, cx + .28, h + ha + .65, y + .6, .28, .17, .5, sem + 9)
    for k in range(raizes):
        a = r.uniform(-w / 2, w / 2); b = np.clip(a + r.uniform(-1.4, 1.4), -w / 2 - .3, w / 2 + .3); H = r.uniform(.6, 1.15) * h; Q.setdefault('raiz', []).append(tubo_([(a + r.uniform(-.8, .8), y - .7, -.15), (a, y - .32, .15), ((a + b) / 2 + r.uniform(-.4, .4), y - .22, H * .5), (b, y - .22, H), (b + r.uniform(-.7, .7), y - .22, H + r.uniform(.1, .7))], r.uniform(.07, .13), .018, sem * 9 + k))
    for m, L in Q.items():
        for v, f, a in L: v = np.array(v); v[:, 0] += t * v[:, 2]; P.setdefault(m, []).append((v + (x, 0, z), f, a))
def arvore(P, x, z, y=1.7, h=6.0, sem=0, grossa=1.0, cristais=0):
    r = RS(sem * 13 + 1); L = P.setdefault('casca', []); inc = r.uniform(-.8, .8); tr = [(x, y, z - .3), (x + inc * .15, y, z + h * .22), (x + inc * .4 + r.uniform(-.25, .25), y, z + h * .5), (x + inc, y + .1, z + h * .78), (x + inc * 1.5 + r.uniform(-.3, .3), y + .1, z + h * 1.02)]; L.append(raiz(tr, [.42 * grossa, .30 * grossa, .22 * grossa, .10 * grossa, .012], sem, 6, .20, 5, .16, 12, 16, .5))
    def galho(p, d, c, g, n):
        d = d / np.linalg.norm(d); q = p + d * c * .5 + r.uniform(-.16, .16, 3) * c; e = p + d * c + np.array((0, 0, r.uniform(-.1, .22) * c)); L.append(tubo_([tuple(p), tuple(q), tuple(e)], g, g * .35, int(r.randint(999)), 5, 7))
        if n:
            for _ in range(r.randint(2, 4)): a = d + r.uniform(-.8, .8, 3) * (1, .35, .8); galho(p + (e - p) * r.uniform(.45, .98), a, c * r.uniform(.45, .7), g * .42, n - 1)
    c = curva(tr, 8)
    for k in range(6): i = int(len(c) * (.42 + .56 * k / 6)); s_ = -1 if k % 2 else 1; galho(c[min(i, len(c) - 1)], np.array((s_ * r.uniform(.6, 1.1), r.uniform(-.25, .2), r.uniform(.25, .9))), h * r.uniform(.22, .36), .12 * grossa * (1.1 - .6 * k / 6), 2)
    for k in range(6): a = k * 1.05 + r.uniform(-.2, .2); e = np.array((math.cos(a) * 1.5, math.sin(a) * .5 - .15, 0)) * grossa; L.append(tubo_([(x, y, z + .5), (x + e[0] * .45, y + e[1] * .5, z + .16), (x + e[0], y + e[1], z - .12)], .19 * grossa, .03, sem * 5 + k, 6, 9))
    for k in range(cristais): i = int(r.uniform(.05, .6) * len(c)); p = c[i]; s_ = r.choice([-1, 1]); P.setdefault('vivo', []).append(cristal((p[0] + s_ * .16, p[1] - .22, p[2]), (p[0] + s_ * r.uniform(.4, .7), p[1] - .4, p[2] + r.uniform(.25, .6)), r.uniform(.06, .11), 6, k))
def raizona(P, x, z, l=3.0, h=1.6, y=1.2, sem=0, mat='raiz', n=5):
    r = RS(sem * 17 + 5)
    for k in range(n): a, b = x + r.uniform(-l / 2, 0), x + r.uniform(0, l / 2); t = r.uniform(.3, 1) * h; yy = y + r.uniform(-.5, .5); P.setdefault(mat, []).append(tubo_([(a - .3, yy, z - .3), (a, yy, z + t * .5), ((a + b) / 2, yy - .1, z + t), (b, yy, z + t * .45), (b + .3, yy, z - .3)], r.uniform(.10, .24), .05, sem * 3 + k, 8, 11))
def cipo(P, x, z, c=3.0, y=1.0, sem=0, mat='raiz'): r = RS(sem + 77); P.setdefault(mat, []).append(tubo_([(x, y, z + .2), (x + r.uniform(-.3, .3), y - .1, z - c * .35), (x + r.uniform(-.5, .5), y, z - c * .7), (x + r.uniform(-.6, .6), y - .1, z - c)], r.uniform(.07, .14), .015, sem, 7, 8))
def coluna(P, x, z, h=4.5, y=1.5, r_=.42, quebrada=0, sem=0, mat='bloco'):
    r = RS(sem + 31); n = int(h / .62); L = []
    for k in range(n): L.append(torno([(r_ * .97, k * .62), (r_, k * .62 + .04), (r_ * .97, k * .62 + .58), (r_ * .90, k * .62 + .61)], (x + r.uniform(-.015, .015), y, z + .35), 20, r.uniform()))
    P.setdefault(mat, []).extend(L); P[mat].append(caixas([(x, y, z + .10, r_ * 2.7, r_ * 2.7, .22), (x, y, z + .28, r_ * 2.35, r_ * 2.35, .16)], .03, sem))
    if not quebrada: P[mat].append(caixas([(x, y, z + .42 + n * .62, r_ * 2.3, r_ * 2.3, .16), (x, y, z + .62 + n * .62, r_ * 2.8, r_ * 2.8, .24)], .03, sem + 1))
    else: P[mat].append(caixas([(x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), z + .38 + n * .62 + r.uniform(0, .2), r.uniform(.2, .5), r.uniform(.2, .5), r.uniform(.2, .5), r.uniform(-30, 30)) for _ in range(5)], .04, sem + 2))
def arco(P, x, z, w=3.4, h=5.0, y=1.8, grossa=.42, sem=0, vitral=0, mat='bloco', ponta=1.25):
    """arco gótico; vitral = 1 acende o vidro por dentro"""
    hr = h - w * .5 * ponta; L = []
    for s_ in (-1, 1):
        for k in range(int(hr / .42)): L.append((x + s_ * w / 2, y, z + .21 + k * .42, grossa, .6, .40, 0))
        m = 9
        for k in range(m): t = (k + .5) / m; a = t * math.pi / 2; px, pz = math.cos(a) ** .82 * w / 2, math.sin(a) ** 1.0 * w * .5 * ponta; L.append((x + s_ * px, y, z + hr + pz, grossa, .6, w * .16, s_ * math.degrees(a) * .85))
    L.append((x, y - .04, z + h + .05, .5, .7, .55, 45)); P.setdefault(mat, []).append(caixas(L, .04, sem, .02))
    if vitral:
        U = np.linspace(-1, 1, 13); G = np.array([[(x + u * (w / 2 - .15), y + .2, z + .1 + v * (hr + (1 - abs(u) ** 1.7) * w * .5 * ponta - .3)) for u in U] for v in np.linspace(0, 1, 8)]); P.setdefault('vitral', []).append(pano(G)); P.setdefault('ferro', []).append(caixas([(x + u * w / 4, y + .12, z + hr * .55, .05, .06, hr * 1.1) for u in (-1, 0, 1)] + [(x, y + .12, z + k * .75 + .5, w - .3, .06, .045) for k in range(int(hr / .75) + 1)], .01))
def cristalzao(P, x, z, h=3.2, y=1.4, sem=0, gente=1, cor_='vitrina'):
    r = RS(sem + 5); t = r.uniform(-.5, .5); P.setdefault(cor_, []).append(cristal((x, y, z - .3), (x + t, y, z + h), h * .235, 7, sem, .66, .82))
    for k in range(4): s_ = -1 if k % 2 else 1; P.setdefault('vivo', []).append(cristal((x + s_ * h * .16, y - .15, z - .2), (x + s_ * h * r.uniform(.28, .5), y - .25, z + h * r.uniform(.22, .5)), h * r.uniform(.06, .10), 6, sem * 4 + k))
    if gente: L = P.setdefault('vulto', []); q = h * .52; xx = x + t * .25; L.append(torno([(.01, 0), (.17 * q, .05 * q), (.13 * q, .42 * q), (.15 * q, .62 * q), (.17 * q, .72 * q), (.06 * q, .79 * q), (.05 * q, .82 * q)], (xx, y - h * .12, z + h * .16), 14)); L.append(torno([(.01, .80 * q), (.075 * q, .84 * q), (.088 * q, .90 * q), (.06 * q, .97 * q), (.005, q)], (xx, y - h * .12, z + h * .16), 14))
def tumulo(P, x, z, y=1.2, sem=0):
    r = RS(sem + 11); h = r.uniform(.7, 1.25); P.setdefault('bloco', []).append(caixas([(x, y + .15, z + h / 2 - .1, r.uniform(.5, .75), .16, h, r.uniform(-9, 9)), (x, y + .13, z + .05, .95, .32, .16)], .06, sem)); a = np.linspace(0, math.pi, 9); G = np.array([[(x + r.uniform(-.01, .01) + math.cos(b) * .75, y - .55 + v * .9, z - .12 + math.sin(b) * .30 * math.sin(math.pi * min(1, v + .12))) for b in a] for v in np.linspace(0, 1, 7)]); P.setdefault('terra', []).append(pano(G))
def sino(P, x, z, r_=.6, y=1.4, corda=1.2, sem=0):
    p = [(.02, 0), (.30, -.03), (.42, -.12), (.47, -.35), (.55, -.75), (.72, -1.05), (.95, -1.22), (1.0, -1.30), (.90, -1.30), (.70, -1.05)]; P.setdefault('bronze', []).append(torno([(a * r_, b * r_) for a, b in p], (x, y, z - corda), 28)); P['bronze'].append(torno([(.01, -1.55 * r_), (.14 * r_, -1.48 * r_), (.14 * r_, -1.36 * r_), (.03 * r_, -1.25 * r_), (.03 * r_, -.5 * r_)], (x, y, z - corda), 12)); P.setdefault('ferro', []).append(caixas([(x, y, z - corda / 2, .05, .05, corda + .1)], .01))
def campanario(P, x, z, h=6, y=1.7, sem=0):
    for s_ in (-1, 1): P.setdefault('madeira', []).append(caixas([(x + s_ * .8, y, z + h / 2, .24, .28, h, s_ * 2.5)], .04, sem))
    P['madeira'].append(caixas([(x, y, z + h * .93, 2.3, .3, .26), (x, y, z + h * .45, 1.7, .16, .16, 8), (x, y, z + h * .62, 1.7, .14, .14, -9)], .04, sem + 1)); P.setdefault('telha', []).append(caixas([(x + s_ * (.35 + k * .33), y + .1, z + h + .55 - k * .22, .42, .8, .09, -s_ * 34) for s_ in (-1, 1) for k in range(4)], .02, sem)); sino(P, x, z + h * .9, .52, y, .25, sem)
def estatua(P, x, z, y=1.5, h=2.0, giro=0):
    """os dois irmãos de pedra na praça: um com a lâmina, o outro com o cajado"""
    muro(P, x - 1.7, z, x + 1.7, z + .55, y - .1, .6, .28, 1.3, 4); P['bloco'].append(caixas([(x, y - .1, z + .66, 3.7, 1.6, .2)], .05)); P.setdefault('estatua', []).append(modelo('/evolucoes/01-*/modelo.glb', x - .85, y - .1, z + .74, h, 24)); P['estatua'].append(modelo('/herois/thornox/01-*/modelo.glb', x + .95, y - .1, z + .74, h * 1.02, -24)); P['estatua'].append(cristal((x - 1.55, y - .55, z + 1.25), (x - 1.75, y - .75, z + 3.3), .10, 4, 2, .8, .7))
def pai_de_pedra(P, x, z, y=1.6, h=2.8): muro(P, x - 1.2, z, x + 1.2, z + .8, y, .5, .28, 1.2, 9); P.setdefault('estatua', []).append(modelo('/criaturas/sentinela.glb', x, y, z + .8, h, 10))
def corrente(P, x0, z0, x1, z1, y=1.2, cai=.6, elo=.17):
    n = max(3, int(math.hypot(x1 - x0, z1 - z0) / elo * 1.05)); L = []
    for k in range(n): t = (k + .5) / n; px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t - cai * math.sin(math.pi * t); d = math.degrees(math.atan2((z1 - z0) - cai * math.pi * math.cos(math.pi * t), (x1 - x0) or 1e-6)); L.append((px, y, pz, elo * 1.25, .05 if k % 2 else .12, .12 if k % 2 else .05, d))
    P.setdefault('ferro', []).append(caixas(L, .02))
def estandarte(P, x, z, w=.9, h=2.6, y=1.3, sem=0):
    r = RS(sem); G = np.array([[(x + u * w / 2 + .05 * math.sin(v * 7 + u), y + .07 * math.sin(v * 5 + u * 3 + sem), z - v * (h - .35 * abs(u) ** 1.5 - r.uniform(0, .18))) for u in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 12)]); P.setdefault('pano', []).append(pano(G)); P.setdefault('madeira', []).append(caixas([(x, y, z + .05, w + .4, .1, .1)], .02))
def costelas(P, x, z, l=4.0, h=2.6, y=1.4, sem=0, n=6):
    r = RS(sem + 3); L = P.setdefault('osso', []); L.append(tubo_([(x - l / 2, y + .5, z + h * .8), (x, y + .6, z + h), (x + l / 2, y + .5, z + h * .72)], .20, .10, sem, 8, 10))
    for k in range(n): a = x - l / 2 + (k + .5) * l / n; H = h * (1 - .18 * abs(k - n / 2 + .5) / (n / 2)); L.append(tubo_([(a, y + .5, z + H * .93), (a + .1, y - .35, z + H * .86), (a + .16, y - .75, z + H * .45), (a + r.uniform(-.1, .2), y - .55, z - .15)], .11, .035, sem + k, 8, 8))
def cranio(P, x, z, r_=.5, y=1.0, sem=0):
    V = Volume((-1.2, -1.2, -1.0), (1.2, 1.3, 1.2), .07); V.bola((0, .1, .25), (.78, .88, .75), .1); V.bola((0, -.55, -.30), (.46, .42, .42), .2); [V.bola((s_ * .32, -.80, .10), (.22, .30, .24), .05, tira=True) for s_ in (-1, 1)]; V.bola((0, -.98, -.22), (.10, .2, .15), .04, tira=True); v, f, *a = V.malha(); P.setdefault('osso', []).append((np.asarray(v) * r_ + (x, y, z + r_ * .75), f, {'comp': np.full(len(v), .6)}))
def torre(P, x, z, w=2.6, h=8, y=2.0, sem=0, luz=2, telhado=1, falha=0.0):
    muro(P, x - w / 2, z, x + w / 2, z + h, y, .56, .32, .7, sem, falha); r = RS(sem)
    for k in range(luz): janela(P, x + r.uniform(-.25, .25) * w, z + h * (.35 + .5 * k / max(1, luz)), y - .36, .34, .8, 1)
    P['bloco'].append(caixas([(x, y - .05, z + h + .10, w + .5, 1.0, .24)] + [(x + a, y - .25, z + h + .42, .34, .4, .42) for a in np.arange(-w / 2, w / 2 + .01, w / max(2, round(w / .62)))], .035, sem))
    if telhado:
        n = 9; H = w * 1.25
        for i in range(n): u = i / n; l = (w + .5) * (1 - u); P.setdefault('telha', []).append(caixas([(x - l / 2 + (j + .5) * l / max(1, int(l / .3)), y - .3 + u * .6, z + h + .5 + u * H, .29, .12, H / n + .06, r.uniform(-3, 3)) for j in range(max(1, int(l / .3)))], .02, sem + i))
        P.setdefault('ferro', []).append(espinho((x, y + .3, z + h + H + .3), (x, y + .3, z + h + H + 1.4), .06))
def entulho(P, x, z, l=2.0, y=1.0, sem=0, n=14, mat='bloco'): r = RS(sem + 41); P.setdefault(mat, []).append(caixas([(x + r.normal() * l * .3, y + r.uniform(-.5, .5), z + r.uniform(0, .32) * max(0, 1 - i / n) + .08, r.uniform(.18, .55), r.uniform(.2, .5), r.uniform(.14, .36), r.uniform(-35, 35)) for i in range(n)], .04, sem, .05))
def poco(P, x, z, y=1.1, sem=0): muro(P, x - .7, z, x + .7, z + .75, y, .36, .22, 1.0, sem); P.setdefault('madeira', []).append(caixas([(x - .6, y, z + 1.3, .12, .14, 1.3, 2), (x + .6, y, z + 1.3, .12, .14, 1.3, -2), (x, y, z + 1.75, 1.4, .1, .1)], .02)); P.setdefault('telha', []).append(caixas([(x + a, y - .1 + b * .4, z + 2.0 + b * .35, .28, .1, .3, 0) for a in np.arange(-.75, .76, .28) for b in range(2)], .02, sem))
def cerca(P, x0, x1, z, y=.95, sem=0): r = RS(sem + 9); P.setdefault('madeira', []).append(caixas([(a, y, z + .45, .13, .09, r.uniform(.75, 1.05), r.uniform(-9, 9)) for a in np.arange(x0, x1, .34) if r.uniform() > .16] + [((x0 + x1) / 2, y + .05, z + .35, x1 - x0, .07, .09, r.uniform(-1.5, 1.5)), ((x0 + x1) / 2, y + .05, z + .68, x1 - x0, .07, .09, r.uniform(-1.5, 1.5))], .02, sem))
def lampiao(P, x, z, y=1.0, h=2.4): P.setdefault('ferro', []).append(caixas([(x, y, z + h / 2, .10, .10, h), (x + .25, y, z + h, .6, .07, .07), (x + .5, y, z + h - .42, .26, .26, .05), (x + .5, y, z + h - .08, .30, .30, .06)], .02)); P.setdefault('janela', []).append(caixas([(x + .5, y, z + h - .25, .18, .18, .28)], .03))
def ponte_ossos(P, x0, x1, z, sem=0):
    """a Ponte dos Mortos: vértebras no piso e costelas penduradas; fica na altura do caminho, por baixo dele"""
    r = RS(sem + 2); L = P.setdefault('osso', [])
    for a in np.arange(x0, x1, .52): L.append(tubo_([(a + r.uniform(-.1, .1), -.55, z - .10), (a + r.uniform(-.1, .1), .3, z - .04), (a + r.uniform(-.1, .1), 1.2, z - .1)], .19, .16, int(a * 5), 5, 9))
    for a in np.arange(x0 + .4, x1, 1.3): L.append(tubo_([(a, -.5, z - .15), (a - .1, -.62, z - .9), (a + .15, -.35, z - 1.5)], .10, .03, int(a * 7), 7, 8)); L.append(tubo_([(a, 1.1, z), (a + .1, 1.3, z + .7), (a - .1, 1.2, z + 1.25)], .09, .025, int(a * 9), 7, 8))
    L.append(tubo_([(x0 - .5, .3, z - .42), ((x0 + x1) / 2, .3, z - .5), (x1 + .5, .3, z - .42)], .26, .26, 3, 14, 10))
def arvore_folhas(P, x, z, h=8, y=1.9, sem=0): arvore_cristal(P, x, z, h, y, sem, 'casca', 2)      # viva, de copa cheia: só no novo Reino
def trono(P, x, z, y=1.7, h=4.0): P.setdefault('bloco', []).append(caixas([(x, y, z + .35, 2.6, 1.4, .7), (x, y, z + 1.0, 1.7, 1.2, .6), (x, y + .4, z + h * .55, 1.7, .4, h * .9), (x - .95, y, z + 1.6, .32, 1.1, .8), (x + .95, y, z + 1.6, .32, 1.1, .8)], .06)); [P.setdefault('ferro', []).append(espinho((x + a, y + .4, z + h * .95), (x + a * 1.9, y + .4, z + h * (1.45 - .3 * abs(a))), .12)) for a in (-.75, -.4, 0, .4, .75)]
def arvore_cristal(P, x, z, h=9, y=2.2, sem=0, mat='vitrina', folhas=1):
    r = RS(sem + 3); c = curva([(x, y, z - .3), (x + .3, y, z + h * .3), (x - .2, y, z + h * .6)], 10); P.setdefault(mat, []).append(raiz([(x, y, z - .3), (x + .3, y, z + h * .3), (x - .2, y, z + h * .62)], [.9, .55, .35], sem, 6, .2, 5, .12, 12, 18, .4))
    def g(p, d, c_, e, n):
        d = d / np.linalg.norm(d); q = p + d * c_; P[mat].append(tubo_([tuple(p), tuple(p + d * c_ * .5 + r.uniform(-.1, .1, 3) * c_), tuple(q)], e, e * .4, int(r.randint(999)), 5, 7))
        if n: [g(p + (q - p) * r.uniform(.5, 1), d + r.uniform(-.8, .8, 3) * (1, .3, .7), c_ * r.uniform(.5, .72), e * .45, n - 1) for _ in range(3)]
        elif folhas == 2: [P.setdefault('copa', []).append(cristal(tuple(q + r.normal(0, .30, 3)), tuple(q + r.normal(0, .42, 3) + (0, 0, .1)), .13, 4, int(r.randint(99)))) for _ in range(16)]
        elif folhas: [P.setdefault('folha', []).append(cristal(tuple(q), tuple(q + r.uniform(-.35, .35, 3) + (0, 0, .12)), .07, 4, int(r.randint(99)))) for _ in range(3)]
    for k in range(7): g(c[int(len(c) * (.55 + .06 * k))], np.array(((-1 if k % 2 else 1) * r.uniform(.5, 1.1), r.uniform(-.3, .3), r.uniform(.3, 1.0))), h * r.uniform(.2, .3), .24 * (1.1 - k * .09), 2)
    for k in range(7): a = k * .9; P[mat].append(tubo_([(x, y, z + .7), (x + math.cos(a) * 1.3, y + math.sin(a) * .5, z + .25), (x + math.cos(a) * 2.6, y + math.sin(a) * .8, z - .2)], .35, .05, k, 7, 9))


# ---------------------------------------------------------------- tintas das peças e o tema da fase
def _simples(nome, c0, c1, rug=.8, esc=6.0, relevo=.5, metal=0.0, tom=True, claro=None, emite=None, forca=0.0, ao=.5):
    m = Material(nome); n = m.barulho(esc, 7, .66); k = m.faixa(n, .3, .7); k = m.conta('ADD', m.conta('MULTIPLY', k, .6), m.conta('MULTIPLY', m.atributo('tom'), .4)) if tom else k; c = m.mistura(k, cor(c0), cor(c1))
    if claro: c = m.mistura(m.conta('MULTIPLY', m.faixa(m.quina(), .505, .57), .8), c, cor(claro))
    o = m.no('AmbientOcclusion', {'Distance': ao}, samples=4).outputs['AO']; c = m.mistura(m.faixa(o, .2, .95, .88, 0), c, (.002, .002, .004, 1)); p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': rug, 'Metallic': metal, 'Normal': m.relevo(m.barulho(esc * 5, 6, .7), relevo, .03)})
    if emite: p.inputs['Emission Color'].default_value = cor(emite); p.inputs['Emission Strength'].default_value = forca
    return m.liga(p.outputs[0])
def _luzida(c, f): m = Material('luzida'); n = m.barulho(5, 3); return m.liga(m.no('Emission', {'Color': cor(c), 'Strength': m.faixa(n, .3, .7, f * .55, f * 1.2)}).outputs[0])
def _vidro(c0, c1, br, al=.55):
    m = Material('vidro'); t = m.atributo('comp'); f = m.no('LayerWeight', {'Blend': .30}).outputs['Facing']; c = m.mistura(m.faixa(t, 0, 1), cor(c0), cor(c1)); p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': .10, 'Coat Weight': .7, 'Emission Color': cor(c1), 'Emission Strength': m.conta('ADD', br * .15, m.conta('MULTIPLY', m.conta('POWER', f, 2.0), br)), 'Alpha': m.faixa(f, .0, .8, al, 1.0)}); return m.liga(p.outputs[0])
def tintas(t):
    g = lambda k, *p: t.get(k, p)
    return dict(bloco=lambda: _simples('bloco', *g('bloco', '#1c1a22', '#4c4654'), .85, 5, .6, claro=t.get('claro', '#a89a9e')), reboco=lambda: _simples('reboco', *g('reboco', '#2a2526', '#5a4e48'), .95, 3, .7), madeira=lambda: _simples('madeira', *g('madeira', '#17100e', '#3a2a22'), .8, 7, .6, claro=g('madeira2', '#7a6050')[0]),
                telha=lambda: _simples('telha', *g('telha', '#15131c', '#3c3648'), .75, 6, .5, claro=g('telha2', '#7c7488')[0]), terra=lambda: _simples('terra', *g('terra', '#14110f', '#3a322c'), 1, 7, .9, tom=False), ferro=lambda: _simples('ferro', '#0a090c', '#2e2a32', .42, 9, .3, .8), bronze=lambda: _simples('bronze', *g('bronze', '#2a1a0c', '#8a5a28'), .38, 8, .3, .85), estatua=lambda: _simples('estatua', *g('estatua', '#3a3844', '#8a8490'), .8, 9, .45, claro='#d0c8cc'),
                raiz=lambda: _casca(*g('raiz', '#050306', '#1c1218', '#4a3040')), casca=lambda: _casca(*g('casca', '#0a0807', '#2a221e', '#6a5a4c')), osso=lambda: _osso(*g('osso', '#3a2e26', '#cbbda0')), janela=lambda: _luzida(*g('janela', '#ff9a3c', 7.0)), breu=lambda: _luzida('#050308', .1), vitral=lambda: _luzida(*g('vitral', '#8a5cff', 3.0)), pano=lambda: _simples('pano', *g('pano', '#2a0a12', '#7a1420'), .9, 4, .5, tom=False),
                copa=lambda: _simples('copa', *g('copa', '#1c4426', '#8ccf78'), .8, 3, .2), vivo=lambda: _vidro(*g('vivo', '#12020a', '#ff2814', 4.0), 1.0), vitrina=lambda: _vidro(*g('vitrina', '#10203a', '#58b8ff', 2.6), .42), folha=lambda: _vidro(*g('folha', '#304060', '#c8ecff', 4.0), 1.0), vulto=lambda: _simples('vulto', *g('vulto', '#06080c', '#1a2230'), .9, 5, .2))
def _casca(a, b, c):
    m = Material('casca'); n = m.barulho(9, 7, .7, .6); x = m.mistura(m.faixa(n, .3, .7), cor(a), cor(b)); s = m.atributo('sulco'); x = m.mistura(m.faixa(m.conta('ADD', s, m.conta('MULTIPLY', n, .8)), .6, 1.7), x, cor(c)); p = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .6, 'Normal': m.relevo(m.barulho(38, 6, .7, 1.0), .8, .02)}); return m.liga(p.outputs[0])
def _osso(a, b): m = Material('osso'); n = m.barulho(14, 7, .65, .4); o = m.no('AmbientOcclusion', {'Distance': .35}, samples=4).outputs['AO']; x = m.mistura(m.faixa(n, .3, .75), cor(a), cor(b)); x = m.mistura(m.faixa(o, .2, .9, .8, 0), x, (.006, .004, .004, 1)); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .55, 'Normal': m.relevo(n, .5, .03)}).outputs[0])
def pinta(nome, tema):
    c = tema.get('pecas', {}); return dict(capim=lambda: _simples('capim', *c.get('capim', ('#1c1a16', '#6a6048')), .9, 6, .3, tom=False), cogumelo=lambda: _vidro(*c.get('cogumelo', ('#1a2420', '#70ffb0', 1.6)), 1.0), ponta=lambda: _simples('ponta', *c.get('ponta', ('#0c080c', '#4a3440')), .42, 8, .4, claro=c.get('ponta2', '#c8a0a0')))[nome]()
def poe(P, tema, tinta_=None):
    T = tintas(tema.get('pecas', {}))
    for k, L in P.items():
        L = [(v, f, {q: a[q] for q in a}) for v, f, a in L]; n = {q for _, _, a in L for q in a}; L = [(v, f, {q: a.get(q, np.full(len(v), .5)) for q in n}) for v, f, a in L]; objeto(k, inclina(junta(L)), T[k](), k in ('raiz', 'casca', 'osso', 'pano', 'estatua', 'bronze', 'terra', 'vulto'))
FAZ = dict(casa=casa, arvore=arvore, arvoref=arvore_folhas, raizona=raizona, cipo=cipo, coluna=coluna, arco=arco, cristalzao=cristalzao, tumulo=tumulo, sino=sino, campanario=campanario, estatua=estatua, pai=pai_de_pedra, corrente=corrente, estandarte=estandarte, costelas=costelas, cranio=cranio, torre=torre, entulho=entulho, poco=poco, cerca=cerca, lampiao=lampiao, ponte=ponte_ossos, muro=muro, trono=trono, arvorec=arvore_cristal, janela=janela)
ALCANCE = dict(casa=4, arvore=5, torre=4, arvorec=7, arvoref=7, estatua=3, costelas=4)      # quanto a peça passa para os lados do lugar dela
def monta(lista, x0, x1, z0, z1):
    """as peças da fase que aparecem neste pedaço"""
    P = {}
    for nome, a, k in lista:
        al = ALCANCE.get(nome, 3); xs = [a[0]] + ([a[2]] if nome in ('corrente', 'muro') else [a[1]] if nome in ('cerca', 'ponte') else [])
        if min(xs) - al < x1 and max(xs) + al > x0: FAZ[nome](P, *a, **k)
    return P
