# Os cenários dos três mapas dos irmãos, esculpidos em camadas (longe, meio, perto):
#   20 a Árvore Branca (Lyra) · 21 o Eclipse (Seraphyne) · 22 a Primeira Cidade (Thornox)
#   python cenarios.py --mapa=20 --camada=meio --saida=PASTA      depois: python3 cenarios_monta.py PASTA
# O meio da tela fica calmo e enevoado de propósito: é onde passa o caminho de quadros.
# Medidas: 9,23 de largura por 20 de altura; z = para cima, y = para o fundo.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
from lajes import m_pedra, m_liso, m_grad, folha, bolota, fora, moldura
A = lambda *a: np.array(a, F)


def torno(perfil, c, m=40, estrias=0, fundo=.0):
    """peça de torno: perfil = [(raio, altura)...] em volta do eixo z"""
    p = np.array(perfil, F); g = np.linspace(0, 2 * np.pi, m, endpoint=False); k = 1 - fundo * np.abs(np.sin(g * estrias / 2)) ** .6 if estrias else np.ones(m); P = np.stack([np.cos(g)[None] * p[:, :1] * k[None], np.sin(g)[None] * p[:, :1] * k[None], np.repeat(p[:, 1:], m, 1)], 2) + A(*c); v, f, at = pano(P, fecha=True); return v, fora(v, f), at


def bloco(c, meia, r=.04, passo=None, rocha=None, sem=0):
    c, meia = A(*c), A(*meia); h = passo or max(.03, float(meia.max()) / 34); V = Volume(c - meia - .12, c + meia + .12, h); V.caixa(c, meia, r, 0); at = {}
    if rocha: at['fenda'] = V.rocha(*rocha, sem, .4, .05)
    v, f, a = V.malha(at, .01); a.setdefault('fenda', np.zeros(len(v), F)); a['miolo'] = np.zeros(len(v), F); return v, f, a


def rochedo(c, r, sem, tam=.6, relevo=.12):
    c, r = A(*c), A(*r); V = Volume(c - r - .35, c + r + .35, max(.035, float(r.max()) / 30)); V.bola(c, r, 0); fe = V.rocha(tam, relevo, .06, .05, sem, .7, .2); v, f, a = V.malha({'fenda': fe}, .02); a['miolo'] = np.zeros(len(v), F); return v, f, a


def arvore(base, alto, raio, sem, niveis=5, abre=.62):
    """galhos que se dividem; devolve os galhos e as pontas"""
    rs = np.random.RandomState(sem); G, P = [], []
    def cresce(p, d, l, r, n):
        d = d / np.linalg.norm(d); lado_ = np.cross(d, rs.normal(0, 1, 3)); lado_ /= np.linalg.norm(lado_); q = p + d * l * .5 + lado_ * l * .10; f = p + d * l; G.append(raiz([p, q, f], [r, r * .84, r * .66], rs.randint(9999), 5, .16, 3, .10, 6, 12 if n > 2 else 8)); 
        if n <= 0: P.append((f, d)); return
        k = 3 if rs.rand() < .45 or n == niveis else 2; a0 = rs.uniform(0, 6.28); u = np.cross(d, (.3, .9, .2)); u /= np.linalg.norm(u); w = np.cross(d, u)
        for i in range(k): a = a0 + i * 6.283 / k; ab = abre * rs.uniform(.75, 1.2); e = d * math.cos(ab) + (u * math.cos(a) + w * math.sin(a)) * math.sin(ab); e = e * (1, .55, 1) + (0, 0, .10); cresce(f, e, l * rs.uniform(.70, .84), r * .64, n - 1)
        if n < niveis - 1: P.append((f, d))
    cresce(A(*base), A(.03, 0, 1), alto, raio, niveis); return G, P


def folhas(P, tam, sem, cada=7, cai=.25):
    rs = np.random.RandomState(sem); L = []
    for f, d in P:
        for _ in range(cada): v = rs.normal(0, 1, 3) * (1, .6, .8) + d * .6 - (0, 0, cai); v /= np.linalg.norm(v); b = f + rs.normal(0, 1, 3) * tam * .8; L.append(folha(b, b + v * tam * rs.uniform(.7, 1.3), tam * .24, .35, 0, 5))
    return junta(L)


def cena(w, camada):
    """devolve [(malha, material)] de uma camada"""
    L = []; por = lambda m, mat: L.append((m, getattr(mat, 'm', mat))); rs = np.random.RandomState(w * 7 + len(camada))
    if w == 20:
        br = m_casca('#7f8cb0', '#d6e0f4', '#ffffff'); fo = m_grad(['#0636b0', '#0f9cff', '#aef0ff'], 1.25, .2); pe = m_pedra('#16243f', '#30507e', '#9cc4f0', ('#1f9cff', '#c8f0ff'), 3.0)
        if camada == 'longe':
            for x, z, s in ((-3.5, 12.2, .55), (3.4, 11.4, .62), (-1.9, 10.2, .34), (2.0, 10.0, .30)): por(rochedo((x, 0, z), (1.0 * s * 1.5, .6, .55 * s), int(z * 9), .4 * s + .15, .08), pe); g, p = arvore((x, 0, z + .35 * s), 1.05 * s, .20 * s, int(z * 5), 4); por(junta(g), br); por(folhas(p, .26 * s + .06, int(z), 6), fo)
        elif camada == 'meio':
            por(rochedo((0, .3, 10.2), (2.6, 1.3, .75), 3, .7, .14), pe); g, p = arvore((0, 0, 10.5), 2.15, .52, 12, 6, .60); por(junta(g), br); por(folhas(p, .34, 4, 8), fo)
            for i in range(9): a = -2.4 + i * .6; x1 = a * rs.uniform(1.0, 1.35); por(raiz([(a * .16, -.2, 10.9), (a * .55, -.9, 10.75), (a * .95, -1.0, 10.1), (x1, -.8, 9.2 - rs.uniform(0, .8)), (x1 * 1.06, -.7, 8.2 - rs.uniform(0, 1.2))], [.30, .22, .16, .10, .015], i, 5, .2, 4, .14, 12, 14), br)
            for i in range(26): x, z = rs.uniform(-3.4, 3.4), rs.uniform(6.6, 9.8); v = A(rs.normal(0, .5), rs.normal(0, .4), rs.normal(0, .6)); v /= np.linalg.norm(v); por(folha((x, 0, z), A(x, 0, z) + v * .26, .07, .4, 0, 6), fo)
        else:
            for l in (-1, 1):
                for i in range(6):
                    z0 = (-1.2, 1.2, 3.6, 6.4, 9.6, 13.2)[i] + rs.uniform(-.4, .4); al = rs.uniform(4.0, 7.0); q = [(l * (4.75 + .75 * math.sin(t * 5.1 + i * 2.3 + l) + .35 * math.sin(t * 11 + i)), rs.uniform(-.5, .5), z0 + al * t) for t in np.linspace(0, 1, 7)]; q[0] = (6.8 * l, .3, z0 - .6); q[-1] = (6.6 * l, .3, z0 + al + .8); r0 = rs.uniform(.26, .46); por(raiz(q, [r0, r0 * .95, r0 * .8, r0 * .9, r0 * .6], i * 5 + (l > 0), 6, .22, 4, .22, 12, 20), br)
                    for t in (2, 4): b = A(*q[t]); d = A(-l * rs.uniform(.5, 1.1), -.3, rs.uniform(-.3, .9)); por(raiz([b, b + d * .5 + (0, 0, .12), b + d], [r0 * .42, r0 * .30, .012], i * 9 + t, 5, .2, 4, .14, 8, 12), br); por(folhas([(b + d, d / np.linalg.norm(d))], .20, i + t, 5), fo)
                g, p = arvore((5.3 * l, .2, 17.0), 1.2, .24, 30 + l, 4, .8); por(junta(g), br); por(folhas(p, .30, 8 + l, 8, .9), fo)
                for i in range(7): x = l * rs.uniform(3.0, 4.5); por(cristal((x, -.6, -.3), (x + l * rs.uniform(-.2, .3), -.6, rs.uniform(.8, 2.3)), rs.uniform(.16, .30), 6, i), m_cristal('#0a3a9c', '#5ac8ff', .8, .5, .2, .25))
            for i in range(9): x = -4.4 + 1.1 * i; por(raiz([(x, .2, -.6), (x + rs.uniform(-.5, .5), -.4, .35 + rs.uniform(0, .5)), (x + rs.uniform(.6, 1.3), -.2, .25), (x + 1.7, .1, -.6)], [.32, .30, .24, .12], 50 + i, 6, .2, 4, .16, 12, 18), br)
    elif w == 21:
        ob = m_pedra('#0b0812', '#221a34', '#7a68aa', ('#7a1cff', '#e4c0ff'), 4.5, rug=(.10, .28)); vi = m_grad(['#4a1ab0', '#b48cff', '#ffffff'], .5, .06); pr = m_liso('#ccd0e6', .2, 1.0, .02)
        if camada == 'longe':
            for i in range(17): x = -4.6 + i * .575; h = 1.2 + 4.6 * math.exp(-(x / 2.1) ** 2) * rs.uniform(.45, 1.0) + rs.uniform(0, .6); r = rs.uniform(.16, .32); por(torno([(r, 0), (r * .92, h * .55), (r * 1.25, h * .60), (r * 1.1, h * .66), (r * .5, h * .80), (.012, h)], (x, rs.uniform(-.3, .3), 9.0), 8), ob)
        elif camada == 'meio':
            for l in (-1, 1):
                for i in range(7): x = l * rs.uniform(2.7, 4.7); z = rs.uniform(5.0, 8.4); h = rs.uniform(2.0, 5.2); por(cristal((x - l * .2, 0, -1.0), (x + l * rs.uniform(.0, .9), 0, z + h), rs.uniform(.24, .46), 6, i + (l > 0) * 9, .74, .8), ob)
            for i in range(24): x, z = rs.uniform(-4.2, 4.2), rs.uniform(9.0, 18.5); s = rs.uniform(.10, .34) * (1.2 if abs(x) > 2.6 else .7); n = 5; a = np.sort(rs.uniform(0, 6.28, n)); d = np.stack([np.cos(a) * s, rs.normal(0, .06, n), np.sin(a) * s * 1.5], 1); v = np.concatenate([d + (x, 0, z), d + (x, .05, z)]).astype(F); f = [(0, j, j + 1) for j in range(1, n - 1)] + [(n, n + j + 1, n + j) for j in range(1, n - 1)]; por((v, np.array(f), {'comp': np.tile(np.clip(d[:, 2] / s * .35 + .5, 0, 1), 2).astype(F)}), vi)
        else:
            for l in (-1, 1):
                for i in range(13): z0 = (i % 9) * 1.25 - 1.5; h = rs.uniform(2.4, 4.6) * (1.15 - (i % 9) * .07); x = l * (5.2 + rs.uniform(-.25, .95)); por(cristal((x, .2, z0), (x - l * rs.uniform(.2, 1.3), -.3, z0 + h), rs.uniform(.38, .66), 6, i * 2 + (l > 0) * 31, .70, .85), ob)
                for i in range(6): z0 = 14.6 + i * .8; x = l * 6.1; por(espinho((x, 0, z0), (x - l * rs.uniform(1.9, 3.3), -.2, z0 + rs.uniform(.3, 1.6)), .36, (0, 0, .5), 14, 12), m_osso('#0a0612', '#5a3a9c'))
                for i in range(6): x = l * rs.uniform(3.3, 4.6); z = rs.uniform(.2, 7.0); por(cristal((x, -.8, z), (x - l * rs.uniform(-.1, .5), -.9, z + rs.uniform(.5, 1.2)), rs.uniform(.09, .17), 6, 70 + i), m_cristal('#2a0a66', '#b478ff', .9, .5, .25, .2))
            for i in range(7): y = -i * .28; por(bloco((0, y, 1.35 - i * .30), (2.5 + i * .34, .30, .13), .04, .045, (.6, .04, .05, .04), i), ob); por(raiz([(-2.5 - i * .34, y - .31, 1.46 - i * .30), (0, y - .32, 1.46 - i * .30), (2.5 + i * .34, y - .31, 1.46 - i * .30)], [.022, .022], 1, 3, 0, 0, 0, 8, 6), pr)
            for i in range(11): x = -4.8 + i * .96; por(cristal((x, -1.6, -1.4), (x + rs.uniform(-.4, .4), -1.7, rs.uniform(-.1, .8)), rs.uniform(.30, .52), 6, 90 + i), ob)
    else:
        ma = m_pedra('#a08e6e', '#ddcfae', '#fffaec', rug=(.35, .6)); ou = m_liso('#f0b02c', .24, 1.0, .10, '#8a5410'); lz = m_liso('#ffc84a', .2, 0, 2.6)
        def torre(x, y, z, r, h, cup=True): por(torno([(r * 1.12, 0), (r * 1.12, .16 * r), (r, .2 * r), (r * .94, h * .82), (r * 1.18, h * .85), (r * 1.18, h * .90), (r * .95, h * .91)], (x, y, z), 28), ma); por(torno([(r * 1.0, h * .905), (r * 1.06, h * .905 + r * .35), (r * .86, h * .905 + r * .95), (r * .42, h * .905 + r * 1.4), (r * .08, h * .905 + r * 1.7), (.012, h * .905 + r * 2.7)] if cup else [(r, h * .905), (.012, h * .905 + r * 2.4)], (x, y, z), 28), ou); [por(bolota((x + math.sin(a) * r * .96, y - math.cos(a) * r * .96, z + h * q), (r * .12, r * .08, r * .26), 8, 10), lz) for q in (.45, .68) for a in (-.5, .15, .8)]
        if camada == 'longe':
            for i in range(19): x = -4.7 + i * .52; h = 1.3 + 3.6 * math.exp(-((x - .1) / 1.9) ** 2) * rs.uniform(.5, 1.0) + rs.uniform(0, .7); torre(x + rs.uniform(-.1, .1), rs.uniform(-.8, .8), 9.0, rs.uniform(.16, .30), h, rs.rand() < .75)
            torre(0, -.9, 9.0, .52, 6.0); por(bloco((0, 0, 9.0), (4.9, .9, .35), .05, .08), ma)
        elif camada == 'meio':
            for l in (-1, 1):
                for i, (x, y, r, h) in enumerate(((3.9, .6, .50, 12.0), (2.75, 1.2, .36, 10.0), (4.9, 1.8, .66, 13.8))): torre(l * x, y, 1.0 - i * .3, r, h)
                por(bloco((l * 4.6, 1.2, 3.2), (1.9, .5, 3.6), .06, .10, (.9, .02, .03, .04), 5), ma)
        else:
            for l in (-1, 1):
                for x, y, r, h in ((4.35, 0, .52, 14.2),):
                    por(torno([(r * 1.5, -1), (r * 1.5, .5), (r * 1.3, .62), (r * 1.3, .9), (r * 1.05, 1.1), (r, 1.25), (r * .86, h * .93), (r * 1.02, h * .945)], (l * x, y, 0), 72, 20, .10), ma); por(torno([(r * 1.04, h * .945), (r * 1.10, h * .955), (r * 1.04, h * .965), (r * 1.25, h * .99), (r * 1.6, h * 1.02), (r * 1.6, h * 1.045)], (l * x, y, 0), 48), ou); por(torno([(r * 1.34, .60), (r * 1.40, .68), (r * 1.34, .76)], (l * x, y, 0), 48), ou)
                    for i in range(8): a = i * math.pi / 4; por(folha(A(l * x, y - .45, h * .975), A(l * x + math.cos(a) * .62, y - .75, h * .975 + math.sin(a) * .62), .10, .3), ou)
                por(bloco((l * 4.6, .2, 15.6), (.95, .7, .75), .05, .06, (1.2, .02, .03, .04), 9), ma); por(bloco((l * 4.6, .1, 16.45), (1.10, .85, .12), .04, .05), ou); a = np.linspace(-.02, 1.04, 13) * math.pi / 2; por(raiz([(l * 4.45 * math.cos(t), .1, 16.5 + 2.75 * math.sin(t)) for t in a], [.44, .44], 3, 4, .04, 0, .01, 5, 18), ma); por(raiz([(l * 4.02 * math.cos(t), -.32, 16.5 + 2.40 * math.sin(t)) for t in a], [.075, .075], 4, 3, 0, 0, 0, 5, 10), ou); por(raiz([(l * 4.86 * math.cos(t), -.20, 16.5 + 3.10 * math.sin(t)) for t in a], [.055, .055], 5, 3, 0, 0, 0, 5, 10), ou); por(bloco((l * 6.1, .3, 8.0), (1.15, .5, 8.2), .05, .14, (1.4, .02, .03, .05), 11), ma)
            for i in range(7): y = -i * .30; por(bloco((0, y, 1.5 - i * .32), (2.9 + i * .34, .32, .14), .03, .05), ma); por(raiz([(-2.9 - i * .34, y - .33, 1.62 - i * .32), (0, y - .34, 1.62 - i * .32), (2.9 + i * .34, y - .33, 1.62 - i * .32)], [.026, .026], 1, 3, 0, 0, 0, 8, 6), ou)
            por(bloco((0, 1.2, 1.2), (6.6, 1.0, .4), .04, .09), ma); por(bolota((0, -.35, 19.25), (.42, .26, .42)), ou); [por(folha(A(0, -.5, 19.25) + A(math.cos(q), 0, math.sin(q)) * .38, A(0, -.6, 19.25) + A(math.cos(q), 0, math.sin(q)) * .92, .11, .3), ou) for q in np.arange(12) * math.pi / 6]
    return L


if __name__ == '__main__':
    w, cam = int(arg('mapa', '20')), arg('camada', 'meio'); S = arg('saida', '/tmp/cenarios'); os.makedirs(S, exist_ok=True); limpa(); g = {}
    for m, mat in cena(w, cam): g.setdefault(mat.name, [mat, []])[1].append(m)
    for i, (mat, l) in enumerate(g.values()): ks = set.intersection(*(set(q[2]) for q in l)); objeto('c%d' % i, junta([(q[0], q[1], {k: np.asarray(q[2][k], F) for k in ks}) for q in l]), mat, liso=not mat.name.startswith('cristal') and not (w == 21 and mat.name.startswith('pedra') and cam != 'perto_'))
    k, fr, co = {20: (('#e4eeff', 5200), ('#9ac8ff', 1500), ('#4ab4ff', 5200)), 21: (('#e8dcff', 4600), ('#9a7ad8', 1300), ('#a050ff', 7600)), 22: (('#fff0d0', 6200), ('#ffd8a0', 2000), ('#ffc24a', 6400))}[w]
    luz('AREA', (-9, -12, 22), (0, 0, 9), k[1], k[0], 7); luz('AREA', (9, -14, 6), (0, 0, 7), fr[1], fr[0], 9); luz('AREA', (0, 11, 19), (0, 0, 9), co[1], co[0], 7)
    m = bpy.data.worlds.new('mundo'); bpy.context.scene.world = m; m.use_nodes = True; fu = m.node_tree.nodes.get('Background') or m.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor({20: '#4a78b8', 21: '#5a3c98', 22: '#c89a5a'}[w]); fu.inputs[1].default_value = .5
    W = int(arg('larg', '960')); fotografa(f'{S}/{w}-{cam}.png', W, round(W * 1640 / 960), (0, 0, 10), 20.0, int(arg('am', '24')), 0.0, 3.0); print('cenario', w, cam, flush=True)
