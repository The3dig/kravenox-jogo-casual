# O caminho de cada mundo, esculpido em 3D: uma laje própria para cada um dos 19 mundos e para os cinco
# mapas da família (20 = a Árvore Branca da Lyra, 21 = o Eclipse da Seraphyne, 22 = a Primeira Cidade do
# Thornox, 23 = as Mil Portas da Erya, 24 = o Entre, da Mãe). Até 24/12/2026 era a mesma laje cinza em todos, só com outro tom.
#   python lajes.py --mundo=3 --variacao=0 --saida=PASTA      (depois, lajes_folha.py junta e recorta)
# A laje tem 2 x 2 unidades vistas de cima; a câmera olha com 64 graus, então o fundo é esticado para o
# tampo sair quadrado na tela e a frente aparece como uma bordinha embaixo. O miolo é rebaixado e calmo:
# é onde fica o desenho do poder.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
from scipy import ndimage
CIMA = 64.0; SY = 1 / math.sin(math.radians(CIMA)); PASSO = .0165
A = lambda *a: np.array(a, F); Y = lambda y: y * SY


def fora(v, f):
    c = np.asarray(v, np.float64); c = c - c.mean(0); q = c[np.asarray(f)]; return np.asarray(f)[:, ::-1] if np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() < 0 else np.asarray(f)


def base(lado=.97, alto=.30, canto=.09, funda=.085, miolo=.70, rocha=None, quebra=0, sem=0, extra=None, passo=PASSO):
    """bloco com o miolo rebaixado. rocha = (tamanho, relevo, fenda, largura) das placas de pedra; quebra = quantos cantos lascados"""
    V = Volume((-1.22, Y(-1.22), -.72), (1.22, Y(1.22), .50), passo); V.caixa((0, 0, -alto), (lado, Y(lado), alto), canto, 0); rs = np.random.RandomState(sem)
    if funda: V.caixa((0, 0, .06), (miolo, Y(miolo), .06 + funda), .07, .035, tira=True)
    for i in range(quebra): q = [(-1, -1), (1, 1), (1, -1), (-1, 1)][(i + sem) % 4]; V.bola((q[0] * (lado + .06), Y(q[1] * (lado + .06)), .02), (.27 + .08 * rs.rand(), .27 + .08 * rs.rand(), .22), .05, tira=True)
    if extra: extra(V)
    at = {}
    if rocha:
        x, y = np.meshgrid(V.eixos[0], V.eixos[1], indexing='ij'); q = np.clip((miolo - .01 - np.maximum(np.abs(x), np.abs(y) / SY)) / .06, 0, 1); fo = np.repeat((1 - .84 * q)[:, :, None], V.n[2], 2).astype(F); at['fenda'] = V.rocha(rocha[0], rocha[1], rocha[2], max(.042, rocha[3] * 1.35), sem + 1, .30, .06, fo)
    v, f, a = V.malha(at, .01); a.setdefault('fenda', np.zeros(len(v), F)); a['miolo'] = np.clip((miolo + .02 - np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1]) / SY)) / .06, 0, 1).astype(F); return v, f, a


def m_pedra(c0, c1, c2, veio=None, f_veio=0.0, miolo=None, rug=(.55, .85), metal=0.0, musgo=None, neve=None, esc=1.0, brilho_miolo=0.0):
    """pedra, gelo, madeira velha: cor funda, cor clara, quina gasta; veio = luz nas fendas; miolo = cor do rebaixo; musgo e neve = o que cobre por cima"""
    m = Material('pedra'); n1, n2 = m.barulho(2.6 * esc, 7, .62, .4), m.barulho(16 * esc, 7, .68); c = m.mistura(m.faixa(n1, .30, .70), cor(c0), cor(c1)); c = m.mistura(m.faixa(n2, .45, .75, 0, .35), c, cor(c2)); mi, fd = m.atributo('miolo'), m.atributo('fenda')
    if miolo: c = m.mistura(m.conta('MULTIPLY', mi, .82), c, m.mistura(m.faixa(n1, .3, .7), cor(miolo[0]), cor(miolo[1])))
    c = m.mistura(m.faixa(m.quina(), .505, .57, 0, .85), c, cor(c2)); c = m.mistura(m.faixa(m.quina(), .40, .49, .85, 0), c, cor('#040307')); cima = m.no('SeparateXYZ', {'Vector': m.no('NewGeometry').outputs['Normal']}).outputs[2]; alt = m.no('SeparateXYZ', {'Vector': m.no('NewGeometry').outputs['Position']}).outputs[2]
    if musgo: k = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(cima, .35, .8), m.faixa(m.barulho(2.2, 6, .65, .5), .47, .60)), m.conta('SUBTRACT', 1.0, m.conta('MULTIPLY', mi, .75))); c = m.mistura(k, c, m.mistura(m.faixa(m.barulho(34, 6, .7), .35, .65), cor(musgo[0]), cor(musgo[1])))
    if neve: k = m.conta('MULTIPLY', m.faixa(cima, .40, .75), m.conta('SUBTRACT', 1.0, m.conta('MULTIPLY', mi, .9))); c = m.mistura(k, c, cor(neve))
    ent = {'Base Color': c, 'Roughness': m.faixa(n2, .3, .7, *rug), 'Metallic': metal, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(60 * esc, 4, .6), .4)), .5, .016)}
    if veio: f = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, .35, 1.0), m.faixa(m.barulho(2.4, 3, .5), .38, .60)), m.conta('MULTIPLY', m.conta('SUBTRACT', 1.0, m.conta('MULTIPLY', mi, .93)), f_veio)); ent.update({'Emission Color': m.mistura(m.faixa(fd, .5, 1.0), cor(veio[0]), cor(veio[1])), 'Emission Strength': f})
    elif brilho_miolo: ent.update({'Emission Color': cor(miolo[1]), 'Emission Strength': m.conta('MULTIPLY', mi, brilho_miolo)})
    return m.liga(m.no('BsdfPrincipled', ent).outputs[0])


def m_liso(c, rug=.35, metal=0.0, brilho=0.0, sujo=None, verniz=.3):
    m = Material('liso'); n = m.barulho(9, 7, .65); x = m.mistura(m.faixa(n, .35, .75, 0, .5), cor(c), cor(sujo)) if sujo else cor(c); x = m.mistura(m.faixa(m.quina(), .505, .57, 0, .55), x, cor('#ffffff')) if metal else x; return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n, .3, .7, rug, rug + .18), 'Metallic': metal, 'Coat Weight': verniz, 'Coat Roughness': .1, 'Emission Color': cor(c), 'Emission Strength': brilho, 'Normal': m.relevo(m.barulho(40, 6, .6), .15, .01)}).outputs[0])


def m_grad(cs, brilho=0.0, rug=.4, atr='comp'):
    """cor pela régua "comp": folha, pena, pétala, grama"""
    m = Material('grad'); t = m.atributo(atr); x = cor(cs[0])
    for i in range(1, len(cs)): x = m.mistura(m.faixa(t, (i - 1) / (len(cs) - 1), i / (len(cs) - 1)), x, cor(cs[i]))
    return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': rug, 'Emission Color': x, 'Emission Strength': brilho}).outputs[0])


# ------------------------------------------------------------ peças que enfeitam
def moldura(l, r, z=.02, n=40, canto=.12, m=8):
    """aro quadrado de cantos redondos em volta da laje"""
    P = []; k = l - canto
    for cx, cy, a0 in ((k, k, 0), (-k, k, 90), (-k, -k, 180), (k, -k, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 7)): P.append((cx + math.cos(a) * canto, Y(cy + math.sin(a) * canto), z))
    P = np.array(P, F); c = np.concatenate([P, P[:1]]); c = np.stack([np.interp(np.linspace(0, len(c) - 1, n * 4), np.arange(len(c)), c[:, i]) for i in range(3)], 1)[:-1]; tg = np.roll(c, -1, 0) - np.roll(c, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); w = np.cross(tg, (0, 0, 1)); g = np.linspace(0, 2 * np.pi, m, endpoint=False); v = (c[:, None] + (np.cos(g)[None, :, None] * w[:, None] + np.sin(g)[None, :, None] * A(0, 0, 1)) * r).reshape(-1, 3); q = len(c); f = [x for i in range(q) for j in range(m) for x in ((i * m + j, i * m + (j + 1) % m, (i + 1) % q * m + (j + 1) % m), (i * m + j, (i + 1) % q * m + (j + 1) % m, (i + 1) % q * m + j))]; return v, fora(v, np.array(f)), {'comp': np.full(len(v), .5, F)}


def bolota(c, r, n=12, m=18):
    r = A(*r) if hasattr(r, '__len__') else A(r, r, r); a, b = np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, m, endpoint=False); P = np.array([[A(*c) + r * (math.sin(i) * math.cos(j), math.sin(i) * math.sin(j), math.cos(i)) for j in b] for i in a]); v, f, at = pano(P, fecha=True); return v, fora(v, f), at


def folha(b, p, larg, dobra=.25, cai=.0, n=8):
    """folha, pétala ou lâmina de grama: fina nas pontas, com a nervura funda"""
    b, p = A(*b), A(*p); e = p - b; L = np.linalg.norm(e); e /= L; w = np.cross(e, (0, 0, 1)); w /= np.linalg.norm(w) + 1e-9; h = np.cross(w, e); t = np.linspace(0, 1, n); k = larg * np.sin(np.pi * np.clip(t, .03, .985)) ** .8; c = b + e * (L * t)[:, None] + A(0, 0, -1) * (cai * t ** 2)[:, None]; P = np.stack([c - w * k[:, None] + h * (k * dobra)[:, None], c, c + w * k[:, None] + h * (k * dobra)[:, None]], 1); v, f, at = pano(P); return np.concatenate([v, v - h * .008]), np.concatenate([f, f[:, ::-1] + len(v)]), {'comp': np.concatenate([at['comp']] * 2)}


def beira(q, l=.86):
    """ponto na beirada da laje: q de 0 a 4 dá a volta, começando no canto de baixo à esquerda"""
    q = q % 4; k, t = int(q), (q % 1) * 2 - 1; return [(t * l, Y(-l)), (l, Y(t * l)), (-t * l, Y(l)), (-l, Y(-t * l))][k]


def tufo(c, n, h, larg, sem, abre=.5):
    rs = np.random.RandomState(sem); L = []
    for i in range(n): a = rs.uniform(0, 6.28); d = A(math.cos(a), math.sin(a), 0) * abre * rs.uniform(.3, 1); L.append(folha(c, A(*c) + d * h + (0, 0, h * rs.uniform(.7, 1.1)), larg * rs.uniform(.7, 1.1), .3, h * .25))
    return junta(L)


def flor(c, r, sem, n=5, bico=.22, sobe=.35):
    rs = np.random.RandomState(sem); a0 = rs.uniform(0, 6.28); return junta([folha(c, A(*c) + (math.cos(a0 + 6.283 * i / n) * r, math.sin(a0 + 6.283 * i / n) * r, r * sobe), r * bico, .35) for i in range(n)])


def crist(c, h, r, sem, inclina=.35):
    rs = np.random.RandomState(sem); a = rs.uniform(0, 6.28); d = A(math.cos(a) * inclina, math.sin(a) * inclina, 1); d /= np.linalg.norm(d); return cristal(A(*c) - d * .06, A(*c) + d * h, r, 6, sem)


# ------------------------------------------------------------ os mundos: cada um devolve [(malha, material), ...]
def mundo(w, k):
    """w = mundo, k = variação (0, 1, 2)"""
    s = w * 10 + k; rs = np.random.RandomState(s); L = []; por = lambda m, mat: L.append((m, getattr(mat, 'm', mat))); casca = lambda *c: m_casca(*c)
    if w == 1:      # A Cratera do Cisma: basalto rachado com a Essência por dentro
        por(base(rocha=(.50, .05, .055, .026), quebra=1, sem=s), m_pedra('#2a2438', '#50466a', '#9486b4', ('#6a18f0', '#c890ff'), 2.8, ('#100c18', '#1c162c'))); cr = m_cristal('#2a0a66', '#a050ff', .9, .5, .25, .2)
        for i in range(4): p = beira(rs.uniform(0, 4), .88); por(crist((*p, .0), rs.uniform(.16, .34), rs.uniform(.045, .075), s + i), cr)
    elif w == 2:      # A Floresta das Raízes: pedra com musgo abraçada por raízes de seiva vermelha
        por(base(rocha=(.55, .04, .05, .030), quebra=1, sem=s), m_pedra('#22241e', '#474a38', '#7c8060', miolo=('#12150f', '#23281c'), musgo=('#1f3a14', '#5c8a2c'))); mr = Material('raizv'); n = mr.barulho(9, 8, .7, .6); q = mr.atributo('sulco'); x = mr.mistura(mr.faixa(n, .3, .7), cor('#24160f'), cor('#5a3a26')); x = mr.mistura(mr.faixa(q, .6, 1.7), x, cor('#94694a')); mr.liga(mr.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .7, 'Emission Color': cor('#ff2a18'), 'Emission Strength': mr.conta('MULTIPLY', mr.faixa(q, -1.2, -.5, 1, 0), 2.2)}).outputs[0]); q0 = rs.uniform(0, 4)
        for i in range(3): a = q0 + i * 1.35; por(raiz([(*beira(a - .1, 1.02), -.45), (*beira(a, .93), .02), (*beira(a + .45, .87), .10), (*beira(a + .95, .90), .06), (*beira(a + 1.25, 1.02), -.30)], [.10, .115, .095, .075, .02], s + i, 5, .2, 4, .15, 12, 16), mr)
        c = beira(q0 + 3.1, .80); por(tufo((*c, .0), 7, .30, .035, s, .8), m_grad(['#16300e', '#5f9a2e', '#a8d860']))
    elif w == 3:      # O Abismo dos Sinos: ponte de madeira velha presa por cintas de bronze
        md = Material('madeira'); p = md.no('NewGeometry').outputs['Position']; fio = md.no('VectorMath', {0: p, 1: (1.2, 14, 14)}, operation='MULTIPLY').outputs[0]; n = md.no('TexNoise', {'Scale': 1.0, 'Detail': 7, 'Roughness': .62, 'Vector': fio}).outputs[0]; x = md.mistura(md.faixa(n, .3, .7), cor('#262230'), cor('#6a5a58')); x = md.mistura(md.faixa(md.quina(), .505, .57, 0, .8), x, cor('#a08c80')); x = md.mistura(md.faixa(md.quina(), .40, .49, .9, 0), x, cor('#060408')); x = md.mistura(md.conta('MULTIPLY', md.atributo('miolo'), .55), x, cor('#141019')); md.liga(md.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .78, 'Normal': md.relevo(n, .6, .03)}).outputs[0])
        def tab(V):
            V.D[:] = 9.0
            for i in range(5): y = -.785 + .3925 * i; V.caixa((rs.uniform(-.02, .02), Y(y), -.20 + rs.uniform(-.015, .015)), (.97 - rs.uniform(0, .05), Y(.180), .20), .035, 0)
            V.caixa((0, 0, .06), (.70, Y(.70), .13), .07, .03, tira=True)
        por(base(extra=tab, sem=s), md); br = m_liso('#9a5f2a', .30, 1.0, 0, '#3a4a3c')
        for x_ in (-.82, .82):
            V = Volume((x_ - .2, Y(-1.15), -.55), (x_ + .2, Y(1.15), .2), .018); V.caixa((x_, 0, -.16), (.085, Y(1.0), .20), .03, 0); V.caixa((x_, 0, -.26), (.2, Y(.965), .235), .02, .0, tira=True); por(V.malha({}, .01)[:3], br)
            for y in (-.78, -.39, 0, .39, .78): por(bolota((x_, Y(y), .045), (.040, .040, .030)), br)
        por(moldura(.74, .018, .0, canto=.08), br)
    elif w == 4:      # Valdora em Cinzas: calçada de rua com brasa entre as pedras
        def cal(V):
            V.D[:] = 9.0; V.caixa((0, 0, -.36), (.95, Y(.95), .24), .08, 0)
            for i in range(4):
                for j in range(4): V.caixa((-.72 + .48 * i + rs.uniform(-.03, .03), Y(-.72 + .48 * j + rs.uniform(-.03, .03)), -.13 + rs.uniform(-.03, .03)), (.212, Y(.212), .15), .06, .012)
            V.caixa((0, 0, .06), (.70, Y(.70), .12), .07, .04, tira=True)
        v, f, a = base(extra=cal, sem=s); a['fenda'] = (np.clip((-.050 - v[:, 2]) / .080, 0, 1) * (v[:, 2] > -.17) * (np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1]) / SY) < .935)).astype(F); por((v, f, a), m_pedra('#2a201d', '#594640', '#9a8374', ('#e02a02', '#ff7a18'), 2.6, ('#1a1210', '#33241e'))); q0 = rs.uniform(0, 4); a_, b_ = beira(q0, .90), beira(q0 + .9, .90); V = Volume((-1.25, Y(-1.2), -.2), (1.25, Y(1.2), .3), .02); V.viga((*a_, .05), (*b_, .06), .065, .055, .02, 0); V.rocha(.16, .02, .03, .02, s, .2); por(V.malha({}, .01)[:3], m_liso('#1a1413', .8, 0, 0, '#4a3a34', 0))
    elif w == 5:      # O Olho do Primeiro: pedra talhada com o olho e fios de ouro
        por(base(rocha=(.9, .015, .03, .016), sem=s), m_pedra('#2c2540', '#5a4d78', '#a498c8', miolo=('#171128', '#2a2046'))); ou = m_liso('#e0a83c', .28, 1.0, .05); por(moldura(.80, .022, .012, canto=.10), ou); gl = m_liso('#c98cff', .2, 0, 2.2)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = A(.86 * sx, Y(.86 * sy), .0); t = np.linspace(0, 1, 18); d = A(sx, sy * SY, 0) / math.hypot(1, 1); w_ = A(-d[1], d[0], 0); al = .105
            for z in (1, -1): P = [c + d * (t_ * 2 - 1) * .0 + w_ * (t_ * 2 - 1) * .17 + d * z * al * math.sin(math.pi * t_) * .62 + A(0, 0, .018) for t_ in t]; V_ = raiz(P[::4] + [P[-1]], [.006, .016, .018, .016, .006], s, 3, 0, 0, 0, 6, 8); por(V_, ou)
            por(bolota(c + (0, 0, .015), (.040, .040, .022)), gl)
    elif w == 6:      # A Sala da Fonte: mármore azul, runas acesas e uma lâmina de água
        por(base(canto=.06, sem=s), m_pedra('#15304c', '#2f6288', '#9adcf4', miolo=('#0a2036', '#15405e'), rug=(.25, .45))); lz = m_liso('#38d6ff', .2, 0, 2.6); por(moldura(.775, .014, .006, canto=.05), lz); pr = m_liso('#b8d4e4', .22, 1.0, 0)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): por(bolota((.85 * sx, Y(.85 * sy), .02), (.075, .075, .055)), pr); por(bolota((.85 * sx, Y(.85 * sy), .062), (.034, .034, .026)), lz)
        for i in range(4):
            for j in range(3): t = -.42 + .42 * j; x_, y_ = [(t, -.87), (.87, t), (t, .87), (-.87, t)][i]; g = rs.randint(3); c = A(x_, Y(y_), .010); por(raiz([c + (-.05, -.045, 0), c + (0, .05 if g else -.02, 0), c + (.05, -.045 if g < 2 else .05, 0)], [.010, .012, .010], s, 3, 0, 0, 0, 5, 6), lz)
    elif w == 7:      # Além das Montanhas: bloco de gelo com neve e pingentes
        def gelo(V):
            for i in range(9): x_ = -.86 + .215 * i + rs.uniform(-.05, .05); h = rs.uniform(.12, .34); V.cone((x_, Y(-.95), -.42), (x_, Y(-.97), -.50 - h), .060, .004, .05)
        por(base(rocha=(.5, .05, .03, .022), sem=s, extra=gelo), m_pedra('#2a5478', '#6fb0d4', '#e4f8ff', miolo=('#16354e', '#2c5f82'), rug=(.12, .30))); V = Volume((-1.2, Y(-1.2), -.15), (1.2, Y(1.2), .30), .022)
        for i in range(34): p = beira(i * 4 / 34 + rs.uniform(-.04, .04), .87); V.bola((*p, .0), (rs.uniform(.10, .17), rs.uniform(.10, .16), rs.uniform(.05, .11)), .06)
        V.caixa((0, 0, .05), (.70, Y(.70), .3), .08, .05, tira=True); por(V.malha({}, .02)[:3], m_liso('#f2faff', .6, 0, .06, '#c4def0', 0))
    elif w == 8:      # O Exército das Sombras: chapa de ferro com rebites, ganchos e pano rasgado
        por(base(rocha=None, canto=.04, sem=s), m_pedra('#1c1d24', '#3e404c', '#8d91a4', miolo=('#101117', '#22242d'), metal=.55, rug=(.35, .6))); fe = m_liso('#6a6d7c', .35, 1.0, 0, '#2a1a16')
        for i in range(16): p = beira(i / 4 + .125, .85); por(bolota((*p, .012), (.034, .034, .026)), fe)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = A(.93 * sx, Y(.93 * sy), .0); por(espinho(c - (0, 0, .05), c + (.13 * sx, .12 * sy, .34), .075, (.02 * sx, .02 * sy, 0), 12, 10), fe)
        q0 = rs.randint(4); a_ = beira(q0 + .22, .98); g = np.linspace(0, 1, 26); t = np.linspace(0, 1, 16)[:, None]; e = A(*beira(q0 + .62, .98), 0) - A(*a_, 0); n_ = A(*[(0, -1), (1, 0), (0, 1), (-1, 0)][q0], 0); P = A(*a_, .035) + e * g[None, :, None] + n_ * (-.13 + .30 * t)[..., None] + A(0, 0, -1) * (np.clip(t - .42, 0, 1) * .62 + .10 * t * np.abs(np.sin(g * 14 + s)))[..., None] + A(0, 0, .02) * np.sin(g * 21)[None, :, None]; v, f, at = pano(P); por((np.concatenate([v, v - (0, 0, .012)]), np.concatenate([f, f[:, ::-1] + len(v)]), {'comp': np.concatenate([at['comp']] * 2)}), m_grad(['#a81a22', '#6a0f16', '#2a070a'], .04, .8))
    elif w == 9:      # O Trono do Vazio: mármore branco quebrado, com o céu vazio por baixo
        por(base(rocha=(.62, .03, .055, .026), quebra=2, sem=s), m_pedra('#5c5a72', '#a6a4be', '#efeefa', ('#5a2ad0', '#c4a8ff'), 3.2, ('#120e20', '#251d3c'), rug=(.3, .5))); pr = m_liso('#d8d8ea', .22, 1.0, 0)
        por(moldura(.80, .020, .008, canto=.03), pr)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = A(.80 * sx, Y(.80 * sy), .02); [por(folha(c, c + A(math.cos(a), math.sin(a) * SY, .25) * .17, .035, .3), pr) for a in np.radians(np.array((0, 50, 90)) + {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(sx, sy)])]
    elif w == 10:      # A Guerra dos Mundos: metade brasa, metade gelo, com o raio no meio
        for lado_, (c0, c1, c2, ve, mi) in ((-1, ('#2a1612', '#5e3022', '#b06a44', ('#ff3a08', '#ffc050'), ('#1a0c0a', '#34160e'))), (1, ('#16284a', '#34609a', '#b0dcff', ('#1f8cff', '#d0f0ff'), ('#0c1730', '#1a3260')))):
            v, f, a = base(rocha=(.40, .05, .055, .028), quebra=1, sem=s, extra=lambda V: V.caixa((-lado_ * 1.02, 0, 0), (1.0 + .0, 3, 3), .01, .01, tira=True)); por((v, f, a), m_pedra(c0, c1, c2, ve, 4.5, mi))
        P = [(0.0 + rs.uniform(-.07, .07), Y(y), -.02) for y in np.linspace(-.95, .95, 9)]; por(raiz(P, [.02, .022, .02, .024, .02, .022, .018, .02, .015], s, 3, 0, 0, 0, 3, 7), m_liso('#d8b0ff', .2, 0, 4.0))
    elif w == 11:      # O Primeiro Mundo: pedra bruta com cristais de todas as cores
        por(base(rocha=(.40, .07, .05, .030), quebra=1, sem=s), m_pedra('#241f2c', '#4c4356', '#8a7f96', miolo=('#141019', '#282032'))); cs = [m_cristal(a, b, .7, .5, .2, .25) for a, b in (('#3a1a6a', '#b47aff'), ('#0f4a48', '#54e8c8'), ('#5a4410', '#ffdc6a'))]
        for i in range(18): p = beira(i * 4 / 18 + rs.uniform(-.08, .08), rs.uniform(.82, .95)); por(crist((*p, -.02), rs.uniform(.18, .46), rs.uniform(.05, .095), s + i, .5), cs[i % 3])
    elif w == 12:      # A Porta entre Mundos: pedra roxa, moldura de ouro e a fechadura
        por(base(canto=.05, sem=s), m_pedra('#2a1840', '#52307a', '#a078d0', miolo=('#150a24', '#2c1748'))); ou = m_liso('#e8ae3a', .24, 1.0, .06, '#7a4a10'); por(moldura(.86, .055, .010, canto=.05), ou); por(moldura(.755, .016, .004, canto=.04), ou)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = A(.86 * sx, Y(.86 * sy), .02); por(bolota(c, (.105, .105, .060)), ou); por(bolota(c + (0, .018, .055), (.030, .030, .012)), m_liso('#1a0c06', .5)); por(raiz([c + (0, .01, .060), c + (0, -.055, .050)], [.012, .022], s, 3, 0, 0, 0, 3, 6), m_liso('#1a0c06', .5))
    elif w == 13:      # A Cidade dos Espinhos: pedra negra em brasa, cercada de espinhos
        por(base(rocha=(.42, .045, .06, .028), sem=s), m_pedra('#160b0d', '#3a1a1c', '#7a4040', ('#f01404', '#ff6a30'), 3.6, ('#0e0607', '#200c0e'))); es = m_osso('#0c0608', '#6a2a2a')
        for i in range(15): q = i * 4 / 15 + rs.uniform(-.06, .06); p = A(*beira(q, .90), 0); d = p / np.linalg.norm(p); w_ = A(-d[1], d[0], 0) * rs.choice((-1, 1)); h = rs.uniform(.22, .44); por(espinho(p + (0, 0, -.06), p + d * .10 + w_ * .16 + (0, 0, h), rs.uniform(.045, .075), tuple(w_ * .10), 12, 10), es)
    elif w == 14:      # A Biblioteca do Fim: um livro fechado, de couro, com cantos de ouro
        def livro(V):
            V.D[:] = 9.0; V.caixa((0, 0, -.045), (.97, Y(.97), .055), .035, 0); V.caixa((0, 0, -.555), (.97, Y(.97), .045), .035, 0); V.caixa((0, 0, .06), (.68, Y(.68), .09), .05, .03, tira=True)
        co = Material('couro'); n = co.barulho(22, 7, .65); vz = co.no('TexVoronoi', {'Vector': co.no('NewGeometry').outputs['Position'], 'Scale': 26}, feature='DISTANCE_TO_EDGE').outputs['Distance']; x = co.mistura(co.faixa(co.barulho(3, 6, .6), .3, .7), cor(('#4a1c14', '#1c2c4a', '#2c3a1e')[k]), cor(('#8a3a26', '#38588a', '#56703a')[k])); x = co.mistura(co.faixa(co.quina(), .505, .57, 0, .7), x, cor('#d8a878')); x = co.mistura(co.conta('MULTIPLY', co.atributo('miolo'), .7), x, cor(('#241009', '#0e1626', '#161e0f')[k])); co.liga(co.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .55, 'Coat Weight': .25, 'Normal': co.relevo(co.faixa(vz, 0, .1), .35, .012)}).outputs[0]); por(base(extra=livro, sem=s), co)
        pg = Material('pag'); z = pg.no('SeparateXYZ', {'Vector': pg.no('NewGeometry').outputs['Position']}).outputs[2]; l_ = pg.no('TexWave', {'Vector': pg.no('NewGeometry').outputs['Position'], 'Scale': 14, 'Distortion': 1.5, 'Detail': 3}, bands_direction='Z').outputs[1]; pg.liga(pg.no('BsdfPrincipled', {'Base Color': pg.mistura(l_, cor('#8a7450'), cor('#f4e6c4')), 'Roughness': .8}).outputs[0]); V = Volume((-1.1, Y(-1.1), -.6), (1.1, Y(1.1), 0), .03); V.caixa((.02, .02, -.30), (.915, Y(.915), .215), .02, 0); por(V.malha({}, .01)[:3], pg); ou = m_liso('#e0a840', .26, 1.0, .04, '#7a4a10'); por(moldura(.76, .014, .010, canto=.05), ou)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V = Volume((-1.1, Y(-1.1), -.2), (1.1, Y(1.1), .2), .024); V.caixa((.80 * sx, Y(.80 * sy), -.045), (.19, Y(.19), .072), .035, 0); g = np.eye(3); a = math.radians(45); g = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); V.caixa((.58 * sx, Y(.58 * sy), 0), (.20, .40, .4), .01, .01, g if sx * sy > 0 else g.T, tira=True); por(V.malha({}, .01)[:3], ou); por(bolota((.86 * sx, Y(.86 * sy), .03), (.032, .032, .02)), ou)
    elif w == 15:      # O Livro de Thornox: folhas de pergaminho e tinta azul acesa
        por(base(alto=.24, canto=.05, funda=0, sem=s, rocha=(.8, .02, .03, .018)), m_pedra('#101a28', '#263a52', '#5c80a4')); pp = Material('perg'); n = pp.barulho(3, 7, .65, .4); x = pp.mistura(pp.faixa(n, .3, .7), cor('#a08a60'), cor('#d8c698')); x = pp.mistura(pp.faixa(pp.atributo('comp'), .80, 1.0, 0, .75), x, cor('#6a4a28')); x = pp.mistura(pp.faixa(pp.atributo('comp'), .74, .66, 0, .84), x, pp.mistura(pp.faixa(n, .3, .7), cor('#2c2216'), cor('#4a3a24'))); pp.liga(pp.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .85, 'Normal': pp.relevo(pp.barulho(30, 6, .7), .3, .01)}).outputs[0]); tz = m_liso('#36b8ff', .3, 0, 2.6)
        for i in range(3):
            g = math.radians((-7, 5, 0)[i] + rs.uniform(-2, 2)); u = np.linspace(-1, 1, 60); X, Y_ = np.meshgrid(u, u); b = np.maximum(np.abs(X), np.abs(Y_)); on = 1 + .018 * np.sin(X * 19 + i) * np.sin(Y_ * 17 + i); l_ = (.93, .92, .90)[i]; Z = .012 + .030 * i + .03 * (np.clip(X * (1 if i % 2 else -1) + Y_ - 1.35, 0, 1) ** 1.2) * 5 + .006 * np.sin(X * 5 + i) + (-.05 * np.clip(.72 - b, 0, 1) if i == 2 else 0); xx, yy = X * l_ * on, Y_ * l_ * on; P = np.stack([xx * math.cos(g) - yy * math.sin(g), (xx * math.sin(g) + yy * math.cos(g)) * SY, Z], 2); v, f, at = pano(P); por((v, fora(v, f) if False else f, {'comp': b.ravel().astype(F)}), pp)
        for i in range(4):
            for j in range(5): t = -.60 + .30 * j; x_, y_ = [(t, -.79), (.79, t), (t, .79), (-.79, t)][i]; c = A(x_, Y(y_), .088); q = rs.uniform(-.05, .05, (3, 2)); por(raiz([c + (*q[0], 0), c + (*q[1], .002), c + (*q[2], 0)], [.007, .012, .005], s, 3, 0, 0, 0, 5, 6), tz)
    elif w == 16:      # A Estrada entre as Estrelas: pedra do céu com constelações
        por(base(rocha=(.60, .05, .05, .026), quebra=2, sem=s), m_pedra('#121a3e', '#28386e', '#7488c8', miolo=('#0a0e26', '#161f48'))); es = m_liso('#e8f4ff', .2, 0, 3.2); ou = m_liso('#d8b45c', .3, 1.0, .1); P = [A(*beira(q, .84), .012) for q in np.sort((np.arange(13) + rs.uniform(-.3, .3, 13)) * 4 / 13)]
        for i, p in enumerate(P): por(bolota(p, (.030 + .016 * (i % 2),) * 2 + (.018,)), es)
        for i in range(12):
            if i % 5 != 4: por(raiz([P[i], P[i + 1]], [.006, .006], s, 3, 0, 0, 0, 3, 5), ou)
    elif w == 17:      # O Começo Depois do Fim: pedra cinza onde a vida volta a nascer
        por(base(rocha=(.55, .045, .05, .030), quebra=2, sem=s), m_pedra('#3c3b34', '#75736a', '#bdbab0', miolo=('#25241f', '#3c3a33'), musgo=('#2c5a1a', '#8cc04a'))); g = m_grad(['#1c4410', '#5ca032', '#c4ee7a'])
        for i in range(5): por(tufo((*beira(rs.uniform(0, 4), .88), -.02), 6, rs.uniform(.18, .34), .040, s + i, .9), g)
        c = A(*beira(rs.uniform(0, 4), .84), 0); por(flor(c + (0, 0, .16), .10, s, 6, .30), m_grad(['#ffd24a', '#fff6e0', '#ffffff'], .15)); por(raiz([c, c + (0, 0, .16)], [.012, .010], s, 3, 0, 0, 0, 4, 6), g)
    elif w == 18:      # A Estrela Azul: pedra clara cercada de flores brancas que brilham
        por(base(rocha=(.9, .02, .035, .018), sem=s), m_pedra('#2a4474', '#5c86c0', '#d4ecff', ('#38a0ff', '#e0f6ff'), 3.0, ('#122444', '#20406e'))); pt = m_grad(['#5ab4ff', '#dff2ff', '#ffffff'], .55, .5); mi = m_liso('#ffe89a', .4, 0, 1.2); g = m_grad(['#0f3040', '#2c7a86', '#7ad0c8'])
        for i in range(11): c = A(*beira(i * 4 / 11 + rs.uniform(-.1, .1), rs.uniform(.82, .93)), .05 + rs.uniform(0, .08)); r = rs.uniform(.10, .165); por(flor(c, r, s + i, 5, .30, .45), pt); por(bolota(c + (0, 0, .02), .026), mi); por(tufo(c - (0, 0, .08), 3, .16, .03, s + i, 1.1), g)
    elif w == 19:      # O Mundo Verde: torrão de terra com grama, flores e uma laje clara no meio
        por(base(rocha=(.35, .05, .02, .03), funda=0, sem=s), m_pedra('#3a2616', '#6a4828', '#8a6a42')); V = Volume((-1.2, Y(-1.2), -.2), (1.2, Y(1.2), .25), .022)
        for i in range(44): p = beira(i * 4 / 44, .88 + rs.uniform(-.02, .05)); V.bola((*p, -.01), (.13, .13, rs.uniform(.07, .11)), .05); V.bola((p[0] * 1.06, p[1] * 1.06, -.08 - rs.uniform(0, .08)), (.07, .06, .09), .05)
        V.caixa((0, 0, .05), (.72, Y(.72), .3), .08, .05, tira=True); por(V.malha({}, .02)[:3], m_pedra('#2c5a18', '#5a962c', '#a4d858', musgo=('#3a7a1c', '#8cc83c'))); por((lambda b_: (b_[0] * (.77, .77, .5) + (0, 0, .055), b_[1], b_[2]))(base(rocha=(.62, .03, .05, .03), miolo=.80, funda=.06, sem=s)), m_pedra('#6a5c46', '#a8987a', '#e4d8b8', miolo=('#262116', '#40382a'))); g = m_grad(['#24560f', '#6ab42e', '#d0f47a'])
        for i in range(12): por(tufo((*beira(rs.uniform(0, 4), .90), .03), 6, rs.uniform(.14, .26), .028, s + i, .9), g)
        for i in range(5): c = A(*beira(rs.uniform(0, 4), .88), .15); por(flor(c, .075, s + i, 6, .34), m_grad(*((['#ffb020', '#fff0a0', '#ffffff'],) if i % 2 else (['#ff5a7a', '#ffc4d0', '#ffffff'],)))); por(bolota(c + (0, 0, .015), .022), m_liso('#ffca28', .5, 0, .3))
    elif w == 20:      # A Árvore Branca (Lyra): raízes brancas trançadas e folhas de cristal
        por(base(rocha=(.7, .03, .04, .022), sem=s), m_pedra('#22365c', '#4a6ea4', '#c0dcff', ('#1f9cff', '#c8f0ff'), 3.2, ('#0e1a34', '#1c3158'))); br = casca('#8c98b8', '#dce4f4', '#ffffff'); q0 = rs.uniform(0, 4)
        for i in range(4): a = q0 + i; por(raiz([(*beira(a - .12, 1.0), -.40), (*beira(a, .90), .0), (*beira(a + .4, .85), .09), (*beira(a + .85, .89), .05), (*beira(a + 1.12, .98), -.25)], [.085, .10, .085, .065, .015], s + i, 5, .18, 4, .14, 12, 16), br)
        lz = m_grad(['#0a3a9c', '#1f9cff', '#d4f4ff'], .8, .15)
        for i in range(9): c = A(*beira(rs.uniform(0, 4), .88), .06); a = rs.uniform(0, 6.28); por(folha(c, c + (math.cos(a) * .15, math.sin(a) * .15, .14), .045, .4), lz)
    elif w == 21:      # O Eclipse (Seraphyne): obsidiana com fio de prata, a luz violeta e cacos de espelho
        por(base(rocha=(.50, .045, .05, .024), quebra=1, sem=s), m_pedra('#0e0a16', '#281f3c', '#7c6ca8', ('#7a1cff', '#d8a8ff'), 3.6, ('#08050d', '#150e24'), rug=(.12, .30))); pr = m_liso('#d4d6ea', .20, 1.0, .03); por(moldura(.795, .020, .010, canto=.04), pr)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = A(.86 * sx, Y(.86 * sy), -.02); por(espinho(c, c + (.09 * sx, .10 * sy, .32), .055, (.03 * sx, .03 * sy, 0), 12, 10), m_osso('#0a0612', '#5a3a9c'))
        es = m_grad(['#4a1ab0', '#b48cff', '#ffffff'], .5, .08)
        for i in range(5): por(crist((*beira(rs.uniform(0, 4), .90), .0), rs.uniform(.14, .28), rs.uniform(.05, .08), s + i, .7), es)
    elif w == 23:      # As Mil Portas (Erya): cada quadro é uma porta deitada, com a luz do outro lado vazando pela fresta
        por(base(canto=.05, rocha=(.9, .02, .03, .018), sem=s), m_pedra('#0b241b', '#1d4a3a', '#7ac8a2', miolo=('#071711', '#10302a'))); ou = m_liso('#e4b64c', .26, 1.0, .06, '#7a5210'); lz = m_liso('#ffd87a', .3, 0, 3.0); vd = m_liso('#18e08a', .15, 0, 1.6)
        for l in (-1, 1):
            for dei in (0, 1): V = Volume((-1.05, Y(-1.05), -.14), (1.05, Y(1.05), .16), .022); V.caixa((0, Y(.865 * l), .015) if dei else (.865 * l, 0, .015), (.965, Y(.098), .060) if dei else (.098, Y(.745), .060), .022, 0); fe = V.rocha(.9, .006, .02, .014, s + dei + l, .2, .05); v, f, a = V.malha({'fenda': fe}, .01); a['miolo'] = np.zeros(len(v), F); por((v, f, a), madeira_(dei))
        por(moldura(.742, .013, .016, canto=.03), lz); por(moldura(.952, .012, .040, canto=.05), ou)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):      # a quinta marca nos cantos: quatro pedras e a do meio
            c = A(.865 * sx, Y(.865 * sy), .080); por(bolota(c - (0, 0, .012), (.100, .100, .020)), ou); por(gema(c + (0, 0, .012), .038), vd); [por(gema(c + (math.cos(a) * .066, math.sin(a) * .066 * SY, .008), .018), lz) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
        for t in (-.42, .42): c = [(-.865, Y(t), .075), (.865, Y(t), .075), (t, Y(.865), .075)][k]; por(bolota(c, (.095, .042, .016) if k < 2 else (.042, .095, .016)), ou); por(bolota((c[0] + (.07 if k == 0 else -.07 if k == 1 else 0), c[1] - (.07 if k == 2 else 0), .082), (.022, .022, .016)), ou)
        c = [(.865, 0, .085), (-.865, 0, .085), (0, Y(-.865), .085)][k]; por(raiz([A(*c) + (math.cos(a) * .058, math.sin(a) * .058, .018) for a in np.linspace(0, 2 * math.pi, 13)], [.013, .013], s, 3, 0, 0, 0, 3, 7), ou)
    elif w == 24:      # O Entre (a Mãe): pedra sem chão, amarrada por correntes brancas
        por(base(rocha=(.62, .045, .05, .024), quebra=1, sem=s), m_pedra('#231e2e', '#4f4762', '#b4a8c8', ('#ff7a5c', '#ffe6da'), 2.2, ('#0f0b16', '#201a2c'))); fe = m_liso('#e6dff0', .28, .85, .02, '#8c8099'); q0 = rs.uniform(0, 1); n = 24; falta = {int(rs.uniform(3, n - 3)) + j for j in range(2)} if k else set()
        for i in range(n):
            if i in falta: continue
            q = q0 + i * 4 / n; p, z = A(*beira(q, .872), .02), A(*beira(q + .03, .872), .02); e = z - p; e /= np.linalg.norm(e); t = abs((q % 1) * 2 - 1); por(elo(p + (0, 0, .030 + .010 * (i % 2)), e, A(-e[1], e[0], 0) if i % 2 else A(-e[1] * .8, e[0] * .8, 1), .090, .030), fe)
        for i in range(3): p = A(*beira(rs.uniform(0, 4), .93), -.05); por(crist(p, rs.uniform(.16, .30), rs.uniform(.045, .07), s + i, .6), m_cristal('#6a52b8', '#f6eeff', .7, .5, .25, .2))
    else:      # A Primeira Cidade (Thornox): marfim e ouro com o sol gravado
        por(base(canto=.06, sem=s), m_pedra('#a08c66', '#e0d0a8', '#fffaea', miolo=('#2e2414', '#4e3e22'), rug=(.3, .5))); ou = m_liso('#f0b02c', .22, 1.0, .10, '#8a5410'); por(moldura(.785, .026, .010, canto=.10), ou); lz = m_liso('#ffc43a', .2, 0, 2.4)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = A(.87 * sx, Y(.87 * sy), .012); por(bolota(c, (.050, .050, .030)), lz)
            for i in range(8): a = i * math.pi / 4; d = A(math.cos(a), math.sin(a) * SY, .0); por(folha(c + d * .055 + (0, 0, .008), c + d * .125 + (0, 0, .010), .018, .3), ou)
    return L


def madeira_(dei):
    """tábua escura com os veios no comprimento"""
    m = Material('madeira'); p = m.no('NewGeometry').outputs['Position']; g = m.no('VectorMath', {0: p, 1: (1.6, 19, 19) if dei else (19, 1.6, 19)}, operation='MULTIPLY').outputs[0]; n = m.no('TexNoise', {'Scale': 1.0, 'Detail': 6, 'Roughness': .62, 'Vector': g}).outputs[0]; c = m.mistura(m.faixa(n, .32, .70), cor('#24120a'), cor('#6b4024')); c = m.mistura(m.faixa(m.quina(), .505, .57, 0, .75), c, cor('#c08a56')); c = m.mistura(m.faixa(m.quina(), .40, .49, .85, 0), c, cor('#070302')); return m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': .58, 'Coat Weight': .15, 'Normal': m.relevo(n, .4, .012)}).outputs[0])


def gema(c, r):
    """pedra lapidada vista de cima"""
    c = A(*c); g = np.radians(np.arange(8) * 45 + 22.5); v = np.concatenate([c + np.stack([np.cos(g) * r, np.sin(g) * r * SY, g * 0], 1), c + np.stack([np.cos(g) * r * .55, np.sin(g) * r * .55 * SY, g * 0 + r * .55], 1), [c + (0, 0, r * .62)]]).astype(F); f = [x for j in range(8) for x in ((j, (j + 1) % 8, 8 + (j + 1) % 8), (j, 8 + (j + 1) % 8, 8 + j), (16, 8 + j, 8 + (j + 1) % 8))]; return v, np.array(f), {'comp': np.full(17, .7, F)}


def elo(c, e, x, r=.052, fio=.0135, n=26, m=9):
    """um elo de corrente: e = comprimento, x = largura"""
    c, e, x = A(*c), A(*e), A(*x); e /= np.linalg.norm(e); x = x - e * (x @ e); x /= np.linalg.norm(x); g, h = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, 2 * np.pi, m, endpoint=False); C = np.cos(g)[:, None] * e * r * 1.45 + np.sin(g)[:, None] * x * r * .80; ou = C / np.linalg.norm(C, axis=1, keepdims=True); z = np.cross(e, x); P = c + C[:, None] + (np.cos(h)[None, :, None] * ou[:, None] + np.sin(h)[None, :, None] * z) * fio; v, f, at = pano(np.concatenate([P, P[:1]]), fecha=True); return v, fora(v, f), at


def luzes(w):
    """a mesma luz em todos, para o caminho combinar com o resto; só o contraluz muda de cor"""
    c = {1: '#a070ff', 2: '#58e0b0', 3: '#7a90ff', 4: '#ff8a3a', 5: '#d0a0ff', 6: '#4ad8ff', 7: '#c4ecff', 8: '#93a0c4', 9: '#b8a8ff', 10: '#c070ff', 11: '#ffd070', 12: '#ffcc5a', 13: '#ff3a28', 14: '#ffb45a', 15: '#4ac0ff', 16: '#8a9cff', 17: '#e0ffa0', 18: '#6ac4ff', 19: '#fff0a0', 20: '#7ad0ff', 21: '#a050ff', 22: '#ffd060', 23: '#5affb0', 24: '#ffb49a'}[w]
    luz('AREA', (-3.4, -1.6, 6.0), (0, 0, 0), 330, '#fff2e4', 2.2); luz('AREA', (3.6, -3.4, 3.4), (0, 0, 0), 70, '#dfe6ff', 3.0); luz('AREA', (1.2, 4.6, 2.6), (0, 0, 0), 190, c, 1.8)
    m = bpy.data.worlds.new('mundo'); bpy.context.scene.world = m; m.use_nodes = True; fu = m.node_tree.nodes.get('Background') or m.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#8a90b4'); fu.inputs[1].default_value = .42


if __name__ == '__main__':
    S = arg('saida', '/tmp/lajes'); os.makedirs(S, exist_ok=True); T = int(arg('tam', '320'))
    for w in arg('mundo', '1').split(','):
        for k in arg('variacao', '0').split(','):
            limpa()
            for i, (m, mat) in enumerate(mundo(int(w), int(k))): objeto('p%d' % i, m, mat, liso=mat.name.split('.')[0] != 'cristal')
            luzes(int(w)); fotografa(f'{S}/{int(w):02d}-{k}.png', T, T, (0, 0, -.06), 2.60, int(arg('am', '24')), 0.0, CIMA); print('laje', w, k, flush=True)
