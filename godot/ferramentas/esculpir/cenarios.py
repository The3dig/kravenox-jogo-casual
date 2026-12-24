# Os cenários dos cinco mapas da família, esculpidos em camadas (longe, meio, perto):
#   20 a Árvore Branca (Lyra) · 21 o Eclipse (Seraphyne) · 22 a Primeira Cidade (Thornox)
#   23 as Mil Portas (Erya, Livro II cap. 38) · 24 o Entre (a Mãe, Livro II cap. 12)
#   python cenarios.py --mapa=20 --camada=meio --saida=PASTA      depois: python3 cenarios_monta.py PASTA
# O meio da tela fica calmo e enevoado de propósito: é onde passa o caminho de quadros.
# Medidas: 9,23 de largura por 20 de altura; z = para cima, y = para o fundo.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
from lajes import m_pedra, m_liso, m_grad, folha, bolota, fora, moldura, elo, gema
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


def tabua(c, u, w, a, b, e):
    """tábua ou chapa: u e w são os lados, a, b e e as meias medidas"""
    c, u, w = A(*c), A(*u), A(*w); n = np.cross(u, w); v = np.array([c + u * a * x + w * b * y + n * e * z for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], F); f = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [x for j in range(4) for x in ((j, (j + 1) % 4, 4 + (j + 1) % 4), (j, 4 + (j + 1) % 4, 4 + j))]); return v, fora(v, f), {'comp': np.full(8, .5, F)}


def octa(c, a, b):
    """pedra de oito faces, em pé"""
    c = A(*c); v = np.array([c + A(0, 0, b), c + A(a, 0, 0), c + A(0, -a * .6, 0), c + A(-a, 0, 0), c + A(0, a * .6, 0), c - A(0, 0, b)], F); f = np.array([x for j in range(4) for x in ((0, 1 + j, 1 + (j + 1) % 4), (5, 1 + (j + 1) % 4, 1 + j))]); return v, fora(v, f), {'comp': np.array([1, .5, .8, .5, .5, .2], F)}


def porta(c, larg, alt, g, por, md, ou, lz, aberta=0, fino=1):
    """porta de arco em ponta com a luz do outro lado. g = para onde olha (graus); aberta = graus das folhas"""
    c = A(*c); u, w = A(math.cos(math.radians(g)), math.sin(math.radians(g)), 0), A(0, 0, 1); n = A(-u[1], u[0], 0); h0 = alt * .60; me = lambda z: larg if z <= h0 else larg * math.sqrt(max(0, 1 - ((z - h0) / (alt - h0)) ** 1.7)); zz = np.concatenate([np.linspace(0, h0, 4), h0 + (alt - h0) * np.sin(np.linspace(0, np.pi / 2, 9 if fino else 5))[1:]]); esq = [c - u * me(z) + w * z for z in zz]; P = esq + [c + u * me(z) + w * z for z in zz[::-1][1:]]
    por(raiz(P, [larg * .13, larg * .13], 1, 3, .03, 0, .01, 5 if fino else 2, 12 if fino else 6), md); por(raiz([p - n * larg * .10 for p in P], [larg * .030, larg * .030], 1, 3, 0, 0, 0, 4 if fino else 2, 6), ou)
    G = np.array([[c + n * larg * .06 + w * z + u * me(z) * x * .96 for x in np.linspace(-1, 1, 7)] for z in zz], F); por(pano(G, np.broadcast_to((zz / alt)[:, None], (len(zz), 7))), lz)
    if aberta:
        for s in (-1, 1):
            a = math.radians(aberta); d = -u * s * math.cos(a) - n * math.sin(a); b = c + u * s * larg * .93; q = larg * .90; zz_ = np.linspace(0, 1, 9); G = np.array([[b + d * q * x + w * (h0 * 1.02 + (alt * .96 - h0) * x ** .8) * z for x in zz_] for z in np.linspace(0, 1, 6)], F); H = G + np.cross(d, w) * larg * .055 * s; v, f, at = pano(np.concatenate([G, H[::-1]])); por((v, fora(v, f), {'fenda': np.zeros(len(v), F), 'miolo': np.zeros(len(v), F), 'comp': at['comp']}), md)
            for z in (.12, .48): por(tabua(b + d * q * .5 + w * h0 * z * 1.6 - np.cross(d, w) * larg * .035 * s, d, w, q * .49, alt * .012, larg * .045), ou)
            por(raiz([b + d * q * .97, b + d * q * .97 + w * alt * .48, b + d * q * .97 + w * alt * .95], [larg * .030, larg * .030], 1, 3, 0, 0, 0, 4, 6), ou)


def corrente(a, b, r, fio, por, mat, cai=0.0, solta=(0, 1), sem=0, n=20, m=7):
    """elos de a até b, com a barriga do peso; solta = o trecho que existe"""
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a); k = max(3, int(L / (r * 2.15))); rs = np.random.RandomState(sem); pt = lambda t: a + (b - a) * t - A(0, 0, 1) * cai * 4 * t * (1 - t); g0 = rs.uniform(0, 3.14)
    for i in range(k):
        t = (i + .5) / k
        if solta[0] <= t <= solta[1]: p, q = pt(t), pt(t + .01); e = q - p; e /= np.linalg.norm(e); x = np.cross(e, (.13, 1, .21)); x /= np.linalg.norm(x); y = np.cross(e, x); g = g0 + i * math.pi / 2; por(elo(p, e, x * math.cos(g) + y * math.sin(g), r, fio, n, m), mat)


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
    elif w == 23:
        md = m_pedra('#1d100a', '#4c2d1a', '#a87848', rug=(.5, .8)); ou = m_liso('#e2b44c', .26, 1.0, .05, '#7a5210'); lz = m_grad(['#b8600e', '#ffc85c', '#fff6d6'], 2.0, .6); br = m_casca('#15100d', '#43322a', '#9a7e68'); fo = m_grad(['#015c30', '#0fc474', '#c8ffe2'], 1.0, .25)
        if camada == 'longe':
            for i in range(64):
                x, z = rs.uniform(-4.9, 4.9), 7.4 + 12.0 * rs.rand() ** .85
                if abs(x) < 2.3 and 9.6 < z < 17: continue
                s = rs.uniform(.12, .30) * (1.0 + .5 * (abs(x) > 3)); porta((x, rs.uniform(-.4, .4), z), s, s * 3.6, rs.uniform(-38, 38), por, md, ou, lz, 0 if rs.rand() < .55 else rs.uniform(70, 130), 0)
        elif camada == 'meio':
            por(rochedo((0, .3, 8.7), (2.3, 1.1, .62), 3, .6, .12), m_pedra('#0c211a', '#24503f', '#7cc8a4', ('#ffce5c', '#fff4cc'), 2.6)); g, p = arvore((0, 0, 9.0), 2.35, .50, 19, 6, .60); por(junta(g), br); por(folhas(p, .27, 6, 7), fo)
            for i in range(9): a = -2.2 + i * .55; x1 = a * rs.uniform(1.0, 1.4); por(raiz([(a * .15, -.2, 9.5), (a * .55, -.85, 9.25), (a * .95, -.95, 8.7), (x1, -.8, 7.9 - rs.uniform(0, .8)), (x1 * 1.05, -.7, 7.0 - rs.uniform(0, 1.0))], [.27, .20, .14, .09, .015], i, 5, .2, 4, .14, 12, 14), br)
            for x, z, s in ((-2.65, 12.3, .30), (2.55, 12.0, .32), (-1.55, 13.9, .24), (1.70, 14.2, .26), (-3.25, 14.7, .26), (3.30, 14.6, .24), (-.75, 16.2, .20), (.95, 16.6, .19)): por(raiz([(x, -.6, z + s * 3.6), (x, -.6, z + s * 3.6 + .7)], [.022, .022], 1, 3, 0, 0, 0, 5, 6), ou); porta((x, -.6, z), s, s * 3.6, rs.uniform(-20, 20), por, md, ou, lz, rs.uniform(95, 130))
            c = A(0, -1.15, 11.55)      # as quatro marcas no tronco e, no centro delas, a quinta
            for (dx, dz), h, r in zip(((0, 1), (1, 0), (0, -1), (-1, 0), (0, 0)), ('#ffb52e', '#2ea4ff', '#9a3cff', '#ff3a26', '#f4fff8'), (.21, .21, .21, .21, .30)): p = c + A(dx * .58, 0, dz * .66); por(octa(p, r * .80, r * 1.25), m_liso(h, .15, 0, 2.4 if dx or dz else 3.0))
        else:
            for l in (-1, 1):
                for i, (z0, x, s, gi, ab) in enumerate(((.55, 4.15, 1.10, 20, 58), (7.0, 4.75, .92, 28, 64), (12.5, 4.45, .98, 16, 60))): porta((l * x, -.2 * (i % 2), z0), s, s * 4.7, l * gi, por, md, ou, lz, ab); por(bloco((l * x, .1, z0 - .20), (s * 1.35, .55, .20), .05, .06, (.6, .03, .04, .03), i), m_pedra('#0c211a', '#1f4638', '#74bc9a'))
                for i in range(5): z0 = (-.6, 2.6, 6.2, 9.8, 13.6)[i]; q = [(l * (5.05 - .9 * math.sin(t * 3.1 + i)), -.75, z0 + 5.0 * t) for t in np.linspace(0, 1, 7)]; q[0] = (6.6 * l, .1, z0 - .4); q[-1] = (6.4 * l, .1, z0 + 5.4); r0 = rs.uniform(.12, .20); por(raiz(q, [r0, r0, r0 * .8, r0 * .9, r0 * .5], i * 5 + (l > 0), 6, .22, 4, .2, 12, 16), br); por(folhas([(A(*q[t]), A(-l, -.4, .4)) for t in (1, 2, 3, 4, 5)], .22, i, 5), fo)
            for i in range(6): y = -i * .28; por(bloco((0, y, 1.0 - i * .30), (2.3 + i * .42, .30, .13), .04, .045, (.7, .03, .04, .03), i), m_pedra('#0c211a', '#24503f', '#7cc8a4')); por(raiz([(-2.3 - i * .42, y - .31, 1.11 - i * .30), (0, y - .32, 1.11 - i * .30), (2.3 + i * .42, y - .31, 1.11 - i * .30)], [.020, .020], 1, 3, 0, 0, 0, 8, 6), ou)
            for i in range(10): x = -4.7 + i * 1.04; por(folhas([(A(x, -1.5, -.2), A(rs.uniform(-.3, .3), 0, 1))], .34, i, 9, 0), fo)
    elif w == 24:
        br_ = m_liso('#eae3f3', .30, .80, .02, '#93879f'); ne = m_liso('#3a3246', .34, .85, 0, '#15101c'); me_ = m_liso('#8d829c', .32, .85, 0, '#4a4056'); cr = m_cristal('#7058c0', '#fbf5ff', .75, .5, .22, .2); lz = Material('dentro'); t_ = lz.atributo('comp'); n_ = lz.barulho(.55, 6, .62, 1.6); x_ = lz.mistura(lz.faixa(lz.conta('ADD', lz.conta('MULTIPLY', t_, .72), lz.conta('MULTIPLY', n_, .62)), .30, 1.02), cor('#7a2c4a'), cor('#ffd2bc')); x_ = lz.mistura(lz.faixa(lz.conta('ADD', t_, lz.conta('MULTIPLY', n_, .5)), .85, 1.35), x_, cor('#ffffff')); lz.liga(lz.no('Emission', {'Color': x_, 'Strength': 1.75}).outputs[0])
        if camada == 'longe':
            for i in range(34): l = -1 if i % 2 else 1; z = rs.uniform(-1, 21); corrente((5.6 * l, rs.uniform(0, 1.5), z), (rs.uniform(-.9, .9), rs.uniform(0, 1.5), 13.2 + rs.uniform(-2.6, 2.6)), .085 + .04 * rs.rand(), .026, por, (me_, br_, me_)[i % 3], rs.uniform(-.2, .5), (0, 1) if rs.rand() < .7 else (0, rs.uniform(.4, .8)), i, 14, 5)
            for i in range(14): x = rs.uniform(-4.8, 4.8); corrente((x, 1.8, 21), (x + rs.uniform(-.7, .7), 1.8, rs.uniform(6, 13)), .10, .028, por, me_, 0, (0, 1), 50 + i, 14, 5)
        elif camada == 'meio':
            c, W_, H_ = A(0, 0, 13.35), 1.42, 3.40; am = lambda a: c + A(W_ * math.cos(a) * (1 - .10 * math.sin(a)), 0, H_ * math.sin(a)); G = np.array([[c + (am(a) - c) * k * .93 + A(0, .35, 0) for a in np.linspace(0, 2 * np.pi, 60)] for k in np.linspace(.02, 1, 8)], F); por(pano(G, np.broadcast_to(np.linspace(1, .0, 8)[:, None], (8, 60))), lz)
            for l in (-1, 1):      # o casulo de cristal onde ela ficou presa, aberto ao meio e vazio
                for cam, (qt, a0, a1, h0, r0, dy, ab) in enumerate(((11, -74, 70, 1.75, .30, .0, .26), (10, -66, 74, 1.45, .24, .30, .06), (9, -70, 62, 1.10, .18, -.22, .62))):
                    for i in range(qt): v = i / (qt - 1); g_ = a0 + (a1 - a0) * v; a = math.radians(g_ if l > 0 else 180 - g_); t_ = (am(a + .02) - am(a - .02)) * l; t_ /= np.linalg.norm(t_); o = A(math.cos(a), 0, math.sin(a) * .5); o /= np.linalg.norm(o); d = t_ + o * ab + A(0, .06 * math.sin(i * 2.1), .10); d /= np.linalg.norm(d); h = h0 * (1 - .25 * v) * (1 + .14 * math.sin(i * 2.7 + cam)); p = am(a) + A(0, dy, 0); por(cristal(p - d * h * .3, p + d * h * .7, r0 * (1 - .25 * v), 6, 130 + i + cam * 12, .58, .80), cr)
            for i, (h, r) in enumerate(((1.0, .16), (1.4, .19), (1.9, .23), (1.4, .19), (1.0, .16))): a = math.radians(64 + 13 * i); d = A(math.cos(a), 0, math.sin(a) * .8 + .3); d /= np.linalg.norm(d); p = am(a); por(cristal(p - d * .2, p + d * h, r, 6, 170 + i, .58, .8), cr)
            for i, (a, x, z, cai, so) in enumerate(((200, -5.8, 9.2, .9, 1), (222, -5.8, 5.6, .7, 1), (-20, 5.8, 9.6, .9, 1), (-42, 5.8, 5.2, .7, 1), (160, -5.8, 16.8, .5, 1), (20, 5.8, 17.2, .5, 1), (250, -2.6, 3.0, .1, .62), (-70, 2.4, 2.4, .1, .55), (128, -4.2, 21, .2, 1), (52, 4.0, 21, .2, 1))): p = am(math.radians(a)); corrente(p, (x, -.5, z), .20, .058, por, br_, cai, (0, so), i, 22, 9)
        else:
            for l in (-1, 1):
                corrente((l * 4.55, -.2, -1.6), (l * 4.25, -.2, 21.6), .62, .175, por, ne, 0, (0, .34), 3, 40, 14); corrente((l * 4.55, -.2, -1.6), (l * 4.25, -.2, 21.6), .62, .175, por, me_, 0, (.34, .66), 3, 40, 14); corrente((l * 4.55, -.2, -1.6), (l * 4.25, -.2, 21.6), .62, .175, por, br_, 0, (.66, 1), 3, 40, 14)
                corrente((l * 5.6, .3, 2.0), (l * 2.7, .2, 21), .34, .095, por, ne, .6, (0, .55), 9, 30, 11); corrente((l * 5.6, .3, 2.0), (l * 2.7, .2, 21), .34, .095, por, br_, .6, (.55, 1), 9, 30, 11); corrente((l * 5.4, -.7, 11.5), (l * 3.2, -.9, 4.4), .30, .085, por, me_, .9, (0, .9), 5, 30, 11)
                for i in range(4): x, z, r = l * (2.3, 3.4, 4.6, 3.0)[i], (.1, 1.4, .6, -.4)[i], (.55, .42, .70, .80)[i]; por(rochedo((x, -.9 - .1 * i, z), (r * 1.25, .5, r * .62), 7 * i + (l > 0), .34, .10), m_pedra('#1c1826', '#463e58', '#a89cbc', ('#ff7a5c', '#ffe6da'), 3.0)); por(cristal((x + .2 * l, -1.2, z + r * .3), (x + .35 * l, -1.3, z + r * .3 + .9), .15, 6, i), cr); por(cristal((x - .15 * l, -1.2, z + r * .3), (x - .30 * l, -1.3, z + r * .3 + .6), .11, 6, i + 4), cr)
            for i in range(8): x = -4.2 + 1.2 * i; por(rochedo((x, -1.3, -.55), (.75, .45, .42), 60 + i, .34, .10), m_pedra('#1c1826', '#3e364e', '#9488a8', ('#ff7a5c', '#ffe6da'), 2.2))
            for i in range(9): c0 = A(rs.uniform(-3.4, 3.4), -1.4, rs.uniform(-.1, .5)); e = rs.normal(0, 1, 3) * (1, .3, .5); por(elo(c0, e, rs.normal(0, 1, 3), .20, .060, 26, 10), br_)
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
    k, fr, co = {20: (('#e4eeff', 5200), ('#9ac8ff', 1500), ('#4ab4ff', 5200)), 21: (('#e8dcff', 4600), ('#9a7ad8', 1300), ('#a050ff', 7600)), 22: (('#fff0d0', 6200), ('#ffd8a0', 2000), ('#ffc24a', 6400)), 23: (('#fff0d4', 4200), ('#8affc4', 1500), ('#2fe08c', 6800)), 24: (('#fff0ec', 4600), ('#c8b0ff', 1500), ('#ff9a80', 7000))}[w]
    luz('AREA', (-9, -12, 22), (0, 0, 9), k[1], k[0], 7); luz('AREA', (9, -14, 6), (0, 0, 7), fr[1], fr[0], 9); luz('AREA', (0, 11, 19), (0, 0, 9), co[1], co[0], 7)
    m = bpy.data.worlds.new('mundo'); bpy.context.scene.world = m; m.use_nodes = True; fu = m.node_tree.nodes.get('Background') or m.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor({20: '#4a78b8', 21: '#5a3c98', 22: '#c89a5a', 23: '#2a7a5a', 24: '#6a5a88'}[w]); fu.inputs[1].default_value = .5
    W = int(arg('larg', '960')); fotografa(f'{S}/{w}-{cam}.png', W, round(W * 1640 / 960), (0, 0, 10), 20.0, int(arg('am', '24')), 0.0, 3.0); print('cenario', w, cam, flush=True)
