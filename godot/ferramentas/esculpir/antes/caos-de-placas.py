# Caos (Livro II, caps. 7 e 8): "Aquilo que nasceu quando os mundos deixaram de ter Reis." "Não tinha luz, nem sombra, nem
# vazio. Era o que existia quando nenhuma dessas coisas conseguia decidir o que deveria acontecer." Os seis olhos mostram
# seis mundos: um destruído, um em guerra, um vazio, um coberto de florestas, um sem estrelas e o Reino da Escolha.
# O corpo é uma colcha de mundos que não combinam (pedra, noite, ouro, mata, brasa, gelo e osso), com luz nas emendas.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
from scipy.spatial import cKDTree
fino = float(arg('passo', '0.0115')); limpa(); A = lambda *a: np.array(a, F); R = np.random.RandomState(5); gira_y = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Y'))


def retalhos(V, n, sem, larg=.019, fundo=.036, tipos=7):
    """corta o volume em pedaços de mundos: devolve de quem é cada ponto (0 a 6) e onde ficam as emendas"""
    rs = np.random.RandomState(sem); den = np.argwhere(V.D < -.015); lo = np.array([e[0] for e in V.eixos]); c = den[rs.permutation(len(den))[:n * 14]] * V.h + lo; P = [c[0]]
    for _ in range(n - 1): d = cKDTree(np.array(P)).query(c)[0]; P.append(c[int(np.argmax(d * rs.uniform(.6, 1, len(d))))])
    P = np.array(P); viz = cKDTree(P).query(P, k=min(9, n))[1]; T = np.full(n, -1)
    for i in range(n): us = [T[j] for j in viz[i] if T[j] >= 0]; liv = [t for t in range(tipos) if t not in us[:tipos - 2]] or list(range(tipos)); T[i] = rs.choice(liv)
    pe = np.argwhere(np.abs(V.D) < .11); q = pe * V.h + lo; tor = np.stack([V.ruido(.16, sem + k, 2)[tuple(pe.T)] for k in range(3)], 1) * .040; d, i = cKDTree(P).query(q + tor, k=2, workers=-1); em = np.exp(-((d[:, 1] - d[:, 0]) / larg) ** 2); fe, mu, ti = np.zeros(V.n, F), np.zeros(V.n, F), tuple(pe.T); fe[ti] = em; mu[ti] = T[i[:, 0]] / 10; V.D[ti] += em * fundo - .014 * np.sin(i[:, 0] * 2.4); return {'fenda': fe, 'mundo': mu}


def m_retalhos(forca=4.2):
    m = Material('retalhos'); n1, n2 = m.barulho(6, 7, .62, .6), m.barulho(28, 8, .7); mu = m.atributo('mundo'); q = m.quina(); x, rug, met, em = None, .6, 0.0, 0.0
    for k, (c0, c1, r, me, e) in enumerate((('#241f2b', '#5f566c', .62, 0, 0), ('#050309', '#1c142c', .16, 0, 0), ('#4c2c0a', '#ac7426', .32, .85, 0), ('#081a0d', '#2b4c26', .74, 0, 0), ('#1e0604', '#74220c', .62, 0, .22), ('#0c2238', '#4c8cb4', .18, 0, .10), ('#5a5048', '#b8aa94', .48, 0, 0))):
        c = m.mistura(m.faixa(n1, .32, .70), cor(c0), cor(c1))
        if x is None: x = c; continue
        eh = m.faixa(m.conta('ABSOLUTE', m.conta('SUBTRACT', mu, k / 10)), .045, .055, 1, 0); x = m.mistura(eh, x, c); rug = m.conta('ADD', m.conta('MULTIPLY', m.conta('SUBTRACT', 1.0, eh), rug), m.conta('MULTIPLY', eh, r)); met = m.conta('ADD', m.conta('MULTIPLY', m.conta('SUBTRACT', 1.0, eh), met), m.conta('MULTIPLY', eh, me)); em = m.conta('ADD', em, m.conta('MULTIPLY', eh, e))
    cl = x; x = m.mistura(m.faixa(q, .505, .57, 0, .55), x, cor('#f4ecff')); x = m.mistura(m.faixa(q, .40, .49, .8, 0), x, cor('#050308')); p = m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': met, 'Roughness': rug, 'Emission Color': cl, 'Emission Strength': em, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80, 4, .6), .4)), .45, .013)}); e = m.no('Emission', {'Color': m.mistura(m.faixa(m.atributo('fenda'), .72, 1.0), cor('#7a3cff'), cor('#efe4ff')), 'Strength': m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(m.atributo('fenda'), .60, .98), m.faixa(m.barulho(1.7, 3, .5, .4), .40, .60, .10, 1.0)), forca)}); return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])


# ---------------------------------------------------------------- o corpo curvado para a frente, ombros altos, braços compridos
V = Volume((-1.56, -1.14, .62), (1.56, .56, 2.84), fino); garras = []
V.bola((0, .06, 1.62), (.50, .33, .36), 0); V.bola((0, .10, 1.90), (.62, .27, .19), .16); V.bola((0, .03, 1.24), (.31, .23, .24), .16); V.bola((0, .02, .96), (.235, .185, .19), .12); V.cone((0, .04, 1.92), (0, -.20, 2.10), .20, .15, .10)
for l in (-1, 1):
    V.bola((.25 * l, -.17, 1.74), (.25, .15, .165), .07); V.bola((.70 * l, .06, 1.93), (.27, .245, .235), .10); [V.bola((.115 * l, -.215 + .02 * k, 1.42 - .15 * k), (.105, .06, .070), .035) for k in range(3)]
def braco(o, c, p, w, u, r=1.0, l=1):
    o, c, p, w, u = (A(*q) for q in (o, c, p, w, u)); w /= np.linalg.norm(w); u /= np.linalg.norm(u); n = np.cross(u, w); n *= np.sign(-n[1]) or 1
    V.cone(o, c, .165 * r, .118 * r, .08); V.bola(o * .55 + c * .45 + (0, 0, .03), A(.185, .165, .165) * r, .07); V.cone(c, p, .135 * r, .092 * r, .05); V.bola(c * .70 + p * .30, A(.160, .145, .160) * r, .06); pal = p + w * .13 * r; V.bola(pal, A(.128, .095, .130) * r, .05)
    for i, a in enumerate((-.78, -.28, .24, .74)):
        b = pal + u * a * .17 * r + w * .05; m1 = b + u * a * .15 * r + w * .235 * r + n * .01; m2 = m1 + w * .185 * r + n * .10 * r; V.cone(b, m1, .042 * r, .034 * r, .025); V.cone(m1, m2, .035 * r, .024 * r, .012); V.bola(m1, .044 * r, .012); garras.append(espinho(m2 - (m2 - m1) * .22, m2 + (w * .20 + n * .24 - u * a * .06) * r, .036 * r, tuple(w * .055), 18, 14))
    b = pal - u * .13 * l * r; m1 = b - u * .16 * l * r + w * .08 * r + n * .05; m2 = m1 + w * .155 * r + n * .09; V.cone(b, m1, .046 * r, .036 * r, .03); V.cone(m1, m2, .036 * r, .025 * r, .012); garras.append(espinho(m2 - (m2 - m1) * .22, m2 + (w * .20 + n * .19) * r, .035 * r, tuple(w * .04), 18, 14)); return pal, n
pe, ne = braco((-.74, .05, 1.90), (-1.16, .02, 1.52), (-1.20, -.44, 1.72), (-.06, -.34, .94), (1, 0, .06), 1.0, -1); pd, nd = braco((.74, .05, 1.88), (1.20, .04, 1.46), (1.10, -.42, 1.12), (-.16, -.80, -.42), (1, -.08, .10), 1.04, 1)
V.D += .008 * V.ruido(.20, 3, 3); at = retalhos(V, 58, 7); corpo = V.malha(at, .02); print('corpo', len(corpo[0])); objeto('corpo', corpo, m_retalhos())
objeto('garras', junta(garras), m_osso('#0a070f', '#8f8292'))

# ---------------------------------------------------------------- a máscara partida em três: noite, osso e ouro, com a luz passando no meio
def m_placa(c0, c1, c2, metal=0.0, rug=(.3, .55)):
    m = Material('mascara'); n = m.barulho(8, 7, .65); q = m.quina(); x = m.mistura(m.faixa(n, .3, .72), cor(c0), cor(c1)); x = m.mistura(m.faixa(q, .505, .57, 0, .8), x, cor(c2)); x = m.mistura(m.faixa(q, .40, .49, 1, 0), x, cor('#060308')); x = m.mistura(m.faixa(m.atributo('fenda'), .15, .6), x, cor('#060308')); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': metal, 'Roughness': m.faixa(n, .3, .7, *rug), 'Coat Weight': .25, 'Normal': m.relevo(m.barulho(44, 6, .6), .25, .007)}).outputs[0])


CX = A(0, -.46, 2.22); OLH = [(.118, 2.055, .064, -34), (.196, 2.200, .080, -30), (.262, 2.372, .066, -36)]      # x, z, tamanho, inclinação
sup = lambda x, z: -.62 - .185 * math.sqrt(max(.03, 1 - (x / .40) ** 2 - ((z - 2.20) / .46) ** 2))
for l, mt, dx, dz in ((-1, m_placa('#0a0712', '#2c2140', '#a48ad8', 0, (.12, .30)), -.034, .015), (1, m_placa('#6a3e10', '#d89c3c', '#ffe6a0', .85, (.22, .42)), .040, -.020)):
    fm = min(fino, .0085); M = Volume((-.62, -1.02, 1.62), (.62, .16, 2.92), fm); M.bola((.155 * l, -.50, 2.24), (.255, .305, .330), 0); M.cone((.18 * l, -.58, 2.10), (.065 * l, -.70, 1.78), .150, .040, .08); M.cone((.31 * l, -.42, 2.30), (.40 * l, -.24, 2.60), .115, .060, .08)
    for x, z, r, g in OLH: M.cone(((x - r * 1.35) * l, sup(x, z) - .010, z - r * .35), ((x + r * 1.45) * l, sup(x, z) + .030, z + r * 1.55), .026, .036, .028)      # sobrancelhas duras
    for x, z, r, g in OLH: M.bola((x * l, sup(x, z) - .010, z), (r * 1.34, .095, r * .74), .010, tira=True, giro=gira_y(g * l))
    M.caixa((-.30 * l, -.4, 2.3), (.262, .9, .9), .01, .012, tira=True); M.D += .006 * M.ruido(.14, 4 + l, 3); fe = M.rocha(tam=.26, placa=.0, fenda=.008, largura=.008, semente=15 + l, torce=.09, faixa=.07); v, f, a = M.malha({'fenda': fe}, .02); objeto('mascara', (v + A(dx, 0, dz), f, a), mt)
fm = min(fino, .0085); M = Volume((-.18, -1.05, 1.60), (.18, .10, 2.96), fm); M.cone((0, -.62, 2.62), (0, -.835, 2.16), .042, .052, 0); M.cone((0, -.835, 2.16), (0, -.80, 1.70), .050, .012, .02); M.cone((0, -.60, 2.60), (0, -.30, 2.84), .044, .012, .02); fe = M.rocha(tam=.2, placa=.0, fenda=.007, largura=.007, semente=31, torce=.08, faixa=.06); objeto('nariz', M.malha({'fenda': fe}, .02), m_placa('#7d7068', '#e0d4c0', '#ffffff'))
K = Volume((-.30, -.74, 1.86), (.30, .10, 2.62), .014); K.bola((0, -.42, 2.24), (.23, .22, .31), 0); objeto('luz_dentro', K.malha(), m_luz('#d8c4ff', 1.5))
# a mandíbula: dentes soltos, em leque, sem lábio nenhum
den = []
for i, a in enumerate(np.linspace(-62, 62, 13)): a_ = math.radians(a); b = A(math.sin(a_) * .235, -.56 - math.cos(a_) * .215, 1.905 + .075 * abs(math.sin(a_))); h = .20 - .085 * abs(math.sin(a_)) + .03 * (i % 2); den.append(espinho(b, b + A(-math.sin(a_) * .05, -.035, -h), .027, (0, -.03, 0), 14, 12))
objeto('dentes', junta(den), m_osso('#5a4a40', '#fff2dc'))


def m_olho(tipo, c0, c1, c2, f=2.2):
    """cada olho mostra um mundo"""
    m = Material('olho'); pos = m.no('NewGeometry').outputs['Position']; n = m.barulho(15, 7, .62, 1.2)
    if tipo == 'ruina': v = m.no('TexVoronoi', {'Vector': pos, 'Scale': 24}, feature='DISTANCE_TO_EDGE').outputs['Distance']; x = m.mistura(m.faixa(v, .0, .12, 1, 0), m.mistura(m.faixa(n, .35, .65), cor(c0), cor(c1)), cor(c2))
    else: x = m.mistura(m.faixa(n, .36, .52), cor(c0), cor(c1)); x = m.mistura(m.faixa(n, .56, .66), x, cor(c2))
    fr = m.no('LayerWeight', {'Blend': .35}).outputs['Facing']; x = m.mistura(m.faixa(fr, .50, .95), x, cor(c2)); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .06, 'Coat Weight': 1.0, 'Coat Roughness': .02, 'Emission Color': x, 'Emission Strength': f}).outputs[0])


MUNDOS = {(-1, 0): ('ruina', '#3a1606', '#a83c10', '#ffb04a', 2.6), (-1, 1): ('guerra', '#7a0408', '#ff2a22', '#ffd080', 2.2), (-1, 2): ('vazio', '#2a0a70', '#8a3cff', '#e4c4ff', 2.4), (1, 0): ('floresta', '#0a4a1c', '#2fd05a', '#d8ffb8', 2.0), (1, 1): ('escuro', '#0a2a5c', '#2a8aff', '#c0ecff', 2.0), (1, 2): ('escolha', '#a87408', '#ffd84a', '#fffbe0', 1.7)}
for (l, i), mu in MUNDOS.items(): x, z, r, g = OLH[i]; dx, dz = (-.034, .015) if l < 0 else (.040, -.020); bola_de_luz((x * l + dx, sup(x, z) + .034, z + dz), (r * 1.18, r * .80, r * .66), m_olho(*mu), (0, g * l, 0))

# ---------------------------------------------------------------- chifres que não combinam e o anel de cacos
g = {}; por = lambda k, m: g.setdefault(k, []).append(m)
for (b, p, r, cv), k in (((( -.30, -.34, 2.52), (-.74, .02, 3.12), .098, (-.22, .04, -.04)), 'obs'), (((-.18, -.36, 2.62), (-.32, .06, 3.02), .056, (-.06, .02, -.02)), 'obs'), (((-.38, -.28, 2.36), (-.86, .02, 2.62), .062, (-.05, .02, -.10)), 'obs')): v, f, a = espinho(b, p, r, cv, 24, 26, .3); por(k, (v, f, {'comp': a['comp']}))
for b, p, r in (((.33, -.32, 2.50), (.66, .02, 3.04), .100), ((.22, -.36, 2.58), (.30, .04, 3.12), .070), ((.40, -.26, 2.38), (.88, .02, 2.70), .074), ((.44, -.20, 2.62), (.80, .06, 2.92), .050)): por('cristal', cristal(b, p, r, 6, int(r * 900), .62, .85))
eixo = A(.34, -.12, 1); eixo /= np.linalg.norm(eixo); u = np.cross(eixo, (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(eixo, u)
for i in range(44): a = 2 * math.pi * i / 44 + R.uniform(-.05, .05); r_ = 1.22 + R.uniform(-.10, .16); c = A(0, .02, 1.52) + u * math.cos(a) * r_ + w * math.sin(a) * r_ * .80; t = -u * math.sin(a) + w * math.cos(a) * .8; v = t + R.normal(0, .35, 3); v /= np.linalg.norm(v); h = R.uniform(.030, .105) * (1.25 if i % 5 == 0 else 1); por(('ouro', 'cristal', 'obs', 'barro', 'osso', 'mata')[i % 6], cristal(c - v * h, c + v * h, h * .50, 5 + i % 2, 120 + i, .52, .86))
# ---------------------------------------------------------------- da cintura para baixo ele se desfaz em um redemoinho de pedaços
for i in range(74):
    t = (i / 73) ** .80; a = i * 2.40; z = .98 - 1.16 * t; r_ = .255 * (1 - t) ** .60 + .012; c = A(math.cos(a) * r_ + .10 * math.sin(t * 5) * t, math.sin(a) * r_ * .75, z); v = A(-math.sin(a) * .7 + math.cos(a) * .25, math.cos(a) * .5, -.95 + R.uniform(-.25, .25)); v /= np.linalg.norm(v); h = (.185 - .125 * t) * R.uniform(.80, 1.25); por(('pedra', 'obs', 'ouro', 'mata', 'barro', 'cristal', 'osso')[i % 7], cristal(c - v * h * .8, c + v * h, h * .50, 5 + i % 3, 60 + i, .50, .86))
objeto('alma', pano(np.array([[A(math.cos(a) * .17 * (1 - t) ** .7 + .10 * math.sin(t * 5) * t, math.sin(a) * .13 * (1 - t) ** .7, .98 - 1.10 * t) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)] for t in np.linspace(0, 1, 24)], F), fecha=True), m_luz('#cbb4ff', 1.6))


def m_caco(c0, c1, c2, metal=0.0, rug=.3, brilho=0.0):
    m = Material('caco'); n = m.barulho(8, 6, .62, .5); t = m.atributo('comp'); x = m.mistura(m.faixa(m.conta('ADD', t, m.conta('MULTIPLY', n, .5)), .30, 1.15), cor(c0), cor(c1)); x = m.mistura(m.faixa(m.no('LayerWeight', {'Blend': .3}).outputs['Facing'], .55, 1.0, 0, .6), x, cor(c2)); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': metal, 'Roughness': rug, 'Coat Weight': .3, 'Emission Color': x, 'Emission Strength': brilho, 'Normal': m.relevo(m.barulho(30, 6, .6), .3, .008)}).outputs[0])


MC = {'pedra': m_caco('#3b3444', '#8d8298', '#e0d6e8', 0, .6), 'obs': m_caco('#0c0912', '#33264a', '#a48ad8', 0, .14), 'ouro': m_caco('#54300c', '#b87e2c', '#ffd888', .85, .28), 'barro': m_caco('#2a0c08', '#8a3216', '#ff8a4a', 0, .6, .18), 'osso': m_caco('#5a5048', '#b8aa94', '#efe4d0', 0, .5), 'mata': m_caco('#0a1e0e', '#33602c', '#8fd070', 0, .6), 'cristal': m_cristal('#0a2350', '#4ab0f0', .75, .5, .12, .25)}
for k, l in g.items(): objeto('c_' + k, junta([(v, f, {'comp': t['comp']}) for v, f, t in l]), MC[k], liso=k == 'obs')
# o mundo que ele levanta: uma esfera que não se decide
orb = pe + A(-.02, -.10, .46); bola_de_luz(tuple(orb), .150, m_olho('floresta', '#0a1c50', '#e04a1a', '#9ae0ff', 1.5)); luz('POINT', tuple(orb + A(.1, -.26, .0)), (0, 0, 0), 7, '#ffb080', .06); luz('POINT', (0, -.80, 1.55), (0, 0, 0), 5, '#d8c8ff', .08)
estudio(alvo=(0, 0, 1.45), chave=780, borda=1400, enche=150, c_borda='#a070ff', c_borda2='#ff9a60')
fotografa(arg('saida', '/tmp/caos.png'), int(arg('w', '960')), int(arg('h', '960')), (0, 0, 1.46), 3.42, int(arg('am', '40')), lado=float(arg('lado', '-6')), cima=float(arg('cima', '2')))
