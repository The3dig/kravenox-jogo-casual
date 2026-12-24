# Caos (Livro II, fim do cap. 7 e cap. 8): "Não era um Rei, nem uma criatura do Vazio, nem humana. Era algo completamente
# diferente: um corpo de raízes e ossos, seis olhos no rosto e, no peito, uma marca que nenhum deles conhecia." É "aquilo que
# nasceu quando os mundos deixaram de ter Reis". Cada olho mostra um mundo: um destruído, um em guerra, um vazio, um coberto
# de florestas, um sem estrelas e o Reino da Escolha. A primeira versão, de placas coloridas, está em antes/.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
fino = float(arg('passo', '0.0105')); limpa(); A = lambda *a: np.array(a, F); R = np.random.RandomState(5); gira_y = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Y')); un = lambda v: v / (np.linalg.norm(v) + 1e-9)
RZ, OS = [], []      # raízes e ossos que são malha direta


def cipo(C, raio, voltas, fase, esp, sem, n=30, **k):
    """uma raiz que sobe enrolada num osso ou em outras raízes"""
    c = curva(C, max(2, n // (len(C) - 1))); t = np.linspace(0, 1, len(c)); r = np.interp(t, np.linspace(0, 1, len(raio)), raio); tg = np.gradient(c, axis=0); u = un(np.cross(tg[0], A(.21, .83, .37))); P = []
    for i in range(len(c)): d = un(tg[i]); u = un(u - d * (u @ d)); w = np.cross(d, u); a = fase + voltas * 2 * math.pi * t[i] + .35 * math.sin(t[i] * 9 + sem); P.append(c[i] + (math.cos(a) * u + math.sin(a) * w) * r[i])
    RZ.append(raiz(P, esp, sem, k.get('gomos', 4), .20, 3, .16, 2, k.get('m', 12), .25)); return P[-1]


# ---------------------------------------------------------------- os braços: osso de verdade, com duas canas e dedos compridos
V = Volume((-1.62, -1.22, .10), (1.62, .56, 2.56), fino); garras = []
def braco(o, c, p, w, u, r=1.0, l=1):
    o, c, p, w, u = (A(*q) for q in (o, c, p, w, u)); w = un(w); u = un(u); n = np.cross(u, w); n *= np.sign(-n[1]) or 1; e = un(c - o); f = un(p - c); s = un(np.cross(f, A(.1, .2, 1)))
    V.cone(o, c, .066 * r, .054 * r, .02); V.bola(o, A(.120, .115, .120) * r, .05); V.bola(c - e * .02, A(.098, .090, .092) * r, .05); V.bola(c + s * .045, .060 * r, .03)
    for q, a in ((1, .046), (-1, .038)): V.cone(c + s * q * .050 * r, p + s * q * .040 * r, a * r, a * .74 * r, .02); V.bola(p + s * q * .040 * r, .052 * r, .03)
    for i, a in enumerate((-.80, -.28, .24, .76)):
        k = 1 + .10 * (i in (1, 2)) - .10 * (i == 3); b = p + u * a * .155 * r + w * .21 * r; m1 = b + u * a * .145 * r + w * .235 * r * k + n * .02; m2 = m1 + w * .175 * r * k + n * .085 * r; m3 = m2 + w * .100 * r * k + n * .125 * r
        for x, y, a0, a1 in ((p + u * a * .06 * r, b, .030, .026), (b, m1, .030, .022), (m1, m2, .026, .019), (m2, m3, .022, .015)): V.cone(x, y, a0 * r, a1 * r, .010)
        for x, a0 in ((b, .042), (m1, .038), (m2, .032)): V.bola(x, a0 * r, .012)
        garras.append(espinho(m3 - (m3 - m2) * .30, m3 + (w * .10 + n * .26 - u * a * .05) * r, .030 * r, tuple(w * .05), 18, 14))
    b = p - u * .115 * l * r + w * .07 * r; m1 = b - u * .170 * l * r + w * .10 * r + n * .05; m2 = m1 + w * .170 * r + n * .09 - u * .02 * l; V.cone(p, b, .036 * r, .030 * r, .02); V.cone(b, m1, .032 * r, .024 * r, .012); V.cone(m1, m2, .027 * r, .018 * r, .010); V.bola(b, .042 * r, .012); V.bola(m1, .038 * r, .012); garras.append(espinho(m2 - (m2 - m1) * .25, m2 + (w * .16 + n * .20) * r, .029 * r, tuple(w * .04), 18, 14)); return p + w * .24 * r, n


OE, CE, PE, OD, CD, PD = (-.76, .06, 1.93), (-1.20, .04, 1.50), (-1.22, -.46, 1.70), (.76, .06, 1.92), (1.24, .06, 1.44), (1.12, -.46, 1.06)
pe, ne = braco(OE, CE, PE, (-.05, -.36, .93), (1, 0, .06), 1.04, -1); pd, nd = braco(OD, CD, PD, (-.10, -.52, -.85), (1, -.06, .06), 1.14, 1)
for l, c in ((-1, CE), (1, CD)): c = A(*c); V.cone(c, c + A(.05 * l, .10, -.12), .085, .060, .03); garras.append(espinho(c + A(.04 * l, .08, -.09), c + A(.10 * l, .20, -.40), .058, (.03 * l, .04, .0), 18, 14))
for l in (-1, 1):      # clavículas, pontas dos ombros e as pás das costas
    V.cone((.05 * l, -.20, 1.915), (.40 * l, -.215, 1.985), .042, .036, .03); V.cone((.40 * l, -.215, 1.985), (.74 * l, .02, 2.030), .036, .056, .03); V.bola((.44 * l, .235, 1.78), (.205, .045, .270), .04, giro=gira_y(-16 * l)); V.cone((.24 * l, .27, 1.90), (.78 * l, .12, 2.06), .034, .050, .04)
V.D += .0035 * V.ruido(.10, 3, 3); fe = V.rocha(tam=.17, placa=.0, fenda=.006, largura=.007, semente=8, torce=.08, faixa=.08); bracos = V.malha({'fenda': fe}, .02); print('braços', len(bracos[0]))


def m_velho(c0='#54443a', c1='#c3b290', c2='#fff0d0', sujo='#160d0e'):
    """osso velho: marfim manchado, fundo escuro e quina gasta"""
    m = Material('osso_velho'); n, g = m.barulho(9, 8, .66, .5), m.barulho(2.6, 5, .6, .8); q = m.quina(); x = m.mistura(m.faixa(n, .30, .70), cor(c0), cor(c1)); x = m.mistura(m.faixa(g, .52, .74, 0, .62), x, cor('#3b2526')); x = m.mistura(m.faixa(q, .505, .57, 0, .75), x, cor(c2)); x = m.mistura(m.faixa(q, .40, .495, 1, 0), x, cor(sujo)); x = m.mistura(m.faixa(m.atributo('fenda'), .20, .65), x, cor('#0a0506')); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n, .3, .7, .38, .62), 'Subsurface Weight': .05, 'Normal': m.relevo(m.conta('ADD', m.barulho(34, 8, .66, .6), m.conta('MULTIPLY', m.barulho(90, 4, .6), .4)), .42, .010)}).outputs[0])


VELHO = m_velho(); objeto('bracos', bracos, VELHO)

# ---------------------------------------------------------------- a caveira: comprida, sem mandíbula, com seis olhos em duas fileiras
OLH = [(.120, 2.075, .066, -33), (.200, 2.225, .083, -29), (.262, 2.400, .068, -36)]      # x, z, tamanho, inclinação
sup = lambda x, z: -.640 - .180 * math.sqrt(max(.03, 1 - (x / .40) ** 2 - ((z - 2.20) / .48) ** 2))
fm = min(fino, .0085); M = Volume((-.70, -1.10, 1.58), (.70, .22, 2.92), fm); M.bola((0, -.40, 2.40), (.330, .370, .320), 0); M.cone((0, -.56, 2.34), (0, -.74, 1.98), .285, .150, .10); M.cone((0, -.72, 2.00), (0, -.800, 1.78), .135, .088, .06)
for l in (-1, 1):
    M.cone((.30 * l, -.48, 2.20), (.185 * l, -.735, 1.93), .078, .050, .05); M.cone((.185 * l, -.735, 1.93), (.095 * l, -.815, 1.795), .055, .040, .04); M.cone((.31 * l, -.46, 2.20), (.36 * l, -.20, 2.16), .060, .046, .05); M.bola((.250 * l, -.32, 2.56), (.150, .190, .130), .08)
    for x, z, r, g in OLH: M.cone(((x - r * 1.35) * l, sup(x, z) - .016, z - r * .35), ((x + r * 1.50) * l, sup(x, z) + .024, z + r * 1.66), .032, .054, .030)      # sobrancelha dura em cada olho
    for x, z, r, g in OLH: M.bola((x * l, sup(x, z) - .012, z), (r * 1.46, .165, r * .88), .012, tira=True, giro=gira_y(g * l))
    M.bola((.034 * l, -.875, 1.935), (.021, .075, .064), .008, tira=True, giro=gira_y(-14 * l)); M.bola((.335 * l, -.44, 2.045), (.075, .150, .085), .03, tira=True); M.bola((.215 * l, -.860, 1.955), (.060, .070, .060), .03, tira=True)      # nariz, têmporas e faces cavadas
M.cone((0, -.74, 2.60), (0, -.870, 2.08), .044, .026, .04); M.bola((0, -.60, 1.66), (.115, .200, .090), .02, tira=True); M.D += .0045 * M.ruido(.11, 4, 3); fe = M.rocha(tam=.24, placa=.0, fenda=.009, largura=.008, semente=19, torce=.09, faixa=.07); objeto('caveira', M.malha({'fenda': fe}, .02), VELHO)
den = []
for i, a in enumerate(np.linspace(-78, 78, 15)): a_ = math.radians(a); b = A(math.sin(a_) * .150, -.660 - math.cos(a_) * .205, 1.800 + .075 * abs(math.sin(a_)) ** 1.5); h = (.215, .125, .175)[i % 3] * (1 - .35 * abs(math.sin(a_))); den.append(espinho(b, b + A(math.sin(a_) * .022, -.018 + .02 * abs(math.sin(a_)), -h), .0235, (math.sin(a_) * .018, -.026, 0), 14, 12))
objeto('dentes', junta(den), m_osso('#4a3a30', '#fff0d2'))


def m_olho(tipo, c0, c1, c2, f=2.2):
    """cada olho mostra um mundo"""
    m = Material('olho'); pos = m.no('NewGeometry').outputs['Position']; n = m.barulho(15, 7, .62, 1.2)
    if tipo == 'ruina': v = m.no('TexVoronoi', {'Vector': pos, 'Scale': 24}, feature='DISTANCE_TO_EDGE').outputs['Distance']; x = m.mistura(m.faixa(v, .0, .12, 1, 0), m.mistura(m.faixa(n, .35, .65), cor(c0), cor(c1)), cor(c2))
    else: x = m.mistura(m.faixa(n, .36, .52), cor(c0), cor(c1)); x = m.mistura(m.faixa(n, .56, .66), x, cor(c2))
    fr = m.no('LayerWeight', {'Blend': .35}).outputs['Facing']; x = m.mistura(m.faixa(fr, .50, .95), x, cor(c2)); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .30, 'Specular IOR Level': .15, 'Emission Color': x, 'Emission Strength': f}).outputs[0])


MUNDOS = {(-1, 0): ('ruina', '#3a1606', '#a83c10', '#ffae50', 2.6), (-1, 1): ('guerra', '#7a0408', '#ff2a22', '#ff8a60', 2.6), (-1, 2): ('vazio', '#2a0a70', '#8a3cff', '#cfa0ff', 2.6), (1, 0): ('floresta', '#0a4a1c', '#2fd05a', '#a0ffa8', 2.1), (1, 1): ('escuro', '#0a2a5c', '#2a8aff', '#90d4ff', 2.6), (1, 2): ('escolha', '#a87408', '#ffd84a', '#fff0a0', 2.0)}
m = Material('orbita'); preto = m.liga(m.no('BsdfPrincipled', {'Base Color': cor('#040203'), 'Roughness': .55, 'Specular IOR Level': .2}).outputs[0])
for (l, i), mu in MUNDOS.items(): x, z, r, g = OLH[i]; bola_de_luz((x * l, sup(x, z) + .088, z), (r * 1.52, r * .80, r * .94), preto, (0, g * l, 0)); bola_de_luz((x * l, sup(x, z) + .062, z), (r * .66, r * .66, r * .60), m_olho(*mu), (0, g * l, 0))      # órbita preta, e o mundo aceso lá no fundo

# ---------------------------------------------------------------- a espinha, as costelas abertas e o rabo de vértebras
ESP = [A(*q) for q in ((0, -.16, 2.20), (0, .16, 2.02), (0, .27, 1.74), (0, .25, 1.40), (0, .12, 1.08), (.02, .02, .74), (.06, .02, .40), (.02, .06, .06), (-.10, .06, -.22))]; c = curva(ESP, 14); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); tam = d_[-1]; s = 0.0; k = 0
while s < tam - .02:
    e = .118 * (1 - .62 * (s / tam) ** 1.4); i = int(np.searchsorted(d_, s)); i = min(max(i, 1), len(c) - 2); p, t = c[i], un(c[i + 1] - c[i - 1]); a = np.linspace(0, 2 * np.pi, 16, endpoint=False); u = un(np.cross(t, A(1, 0, 0))); w = np.cross(t, u); P = np.array([[p + t * e * h + (math.cos(b) * u + math.sin(b) * w) * e * q for b in a] for h, q in ((-.42, .02), (-.42, .52), (-.30, .64), (0, .50), (.30, .64), (.42, .52), (.42, .02))], F); OS.append(pano(P, fecha=True)); v = u if u[1] > 0 else -u
    OS.append(espinho(p + v * e * .35, p + v * e * 1.85 - t * e * -.55, e * .24, tuple(t * -.02), 10, 9)); [OS.append(espinho(p + A(1, 0, 0) * q * e * .4, p + A(1, 0, 0) * q * e * 1.35 + v * e * .3, e * .17, (0, 0, 0), 10, 8)) for q in (-1, 1)]; s += e * .96; k += 1
for k, (z, x, y, q) in enumerate(((1.86, .27, -.27, .10), (1.76, .355, -.36, .15), (1.65, .405, -.42, .19), (1.53, .415, -.44, .22), (1.41, .390, -.42, .245), (1.29, .330, -.35, .25), (1.18, .260, -.24, .23))):      # sete pares, abertos na frente como garras
    for l in (-1, 1): yb = np.interp(z, [1.08, 1.40, 1.74, 2.02], [.12, .25, .27, .16]); OS.append(raiz([(.03 * l, yb, z), (x * .72 * l, yb + .07, z + .045), (x * 1.06 * l, .02, z + .02), (x * .98 * l, y * .62, z - .055), (q * l * (1 + .06 * (k % 2)), y - .02, z - .135 - .02 * (k % 2))], [.034, .040, .039, .033, .009], 30 + k * 2 + (l > 0), 3, .05, 1.2, .10, 10, 14))
at0 = lambda m: (m[0], m[1], {'comp': m[2]['comp']}); objeto('ossos', junta([at0(m) for m in OS]), m_velho('#4a3b33', '#b7a684', '#ffeccb'))

# ---------------------------------------------------------------- as raízes no lugar dos músculos
sem = 100
for l, o, c1, p in ((-1, OE, CE, PE), (1, OD, CD, PD)):
    o, c1, p = A(*o), A(*c1), A(*p); f = un(p - c1)
    for i in range(6): a = i * 2 * math.pi / 6; sem += 1; cipo([A(.10 * l, .22 + .05 * math.cos(a), 1.98 + .06 * math.sin(a)), A(.42 * l, .10, 2.02), o + A(.02 * l, 0, .02), (o + c1) / 2, c1 + un(o - c1) * .04, c1 + f * .20], [.03, .070, .125, .098, .078, .070], .62 * l, a, [.026, .046, .050, .038, .026, .003], sem, 40)      # do pescoço ao cotovelo
    for i in range(5): a = i * 2 * math.pi / 5 + .4; sem += 1; cipo([c1 + un(o - c1) * .14, c1 + f * .04, (c1 + p) / 2, p - f * .07, p + f * .03], [.075, .108, .092, .066, .050], -.70 * l, a, [.012, .034, .034, .024, .008], sem, 30)      # do cotovelo ao pulso
    for i in range(3): sem += 1; b = o + A(l * (.03 + .05 * i), .02 + .06 * i, .08); RZ.append(raiz([b, b + A(.05 * l, .03, .14), b + A((.16 + .05 * i) * l, .02, .22 + .05 * i), b + A((.25 + .09 * i) * l, -.04, .27 + .09 * (2 - i))], [.036, .028, .018, .004], sem, 4, .2, 4, .14, 12, 12))      # pontas quebradas nos ombros
for i in range(9): a = -2.4 + i * .60; sem += 1; RZ.append(raiz([(math.sin(a) * .10, -.52 + .06 * math.cos(a), 1.98), (math.sin(a) * .115, -.66 - .05 * math.cos(a), 1.74), (math.sin(a) * .235, -.60 - .06 * math.cos(a), 1.52 - .05 * (i % 3)), (math.sin(a) * .33 + .03 * math.sin(i * 1.7), -.57 + .03 * math.sin(i), 1.24 - .11 * ((i * 2) % 3)), (math.sin(a) * .29 + .05 * math.sin(i * 2.9), -.64, 1.05 - .13 * ((i * 2) % 3))], [.036, .034, .026, .017, .003], sem, 4, .2, 4, .16, 12, 12)) if abs(math.sin(a)) > .62 else None      # barba de raízes, aberta no meio para a marca aparecer
for i in range(8): a = i * 2 * math.pi / 8; sem += 1; cipo([A(0, -.24, 2.16), A(0, .06, 2.02), A(0, .17, 1.80)], [.10, .115, .10], .4, a, [.040, .046, .030], sem, 16)      # pescoço
for l in (-1, 1):      # por dentro e por fora das costelas
    for i, (x0, x1, y0) in enumerate(((.18, .30, .10), (.30, .40, .02), (.38, .30, -.12), (.26, .20, .16))): sem += 1; RZ.append(raiz([(x0 * l, .20, 1.96), ((x0 + .10) * l, y0 + .06, 1.76), (x1 * l + .03 * l * (i % 2), y0 - .10, 1.52), (x1 * .82 * l, y0 - .04, 1.30), (.10 * l, .06, 1.04)], [.030, .040, .036, .034, .026], sem, 5, .2, 4, .15, 14, 14, .3))
for i in range(13):      # o tronco torcido, que embaixo se abre como árvore arrancada do chão
    a = i * 2 * math.pi / 13; sem += 1; h = R.uniform(.0, 1.0); f = a + 2.3; r1 = .34 + .34 * h; z1 = .17 - .26 * h; P = [(math.cos(a) * .16, .13 + math.sin(a) * .13, 1.24), (math.cos(a + .5) * .205, .07 + math.sin(a + .5) * .165, 1.02), (math.cos(a + 1.1) * .175, .03 + math.sin(a + 1.1) * .145, .78), (math.cos(a + 1.7) * .185, .02 + math.sin(a + 1.7) * .155, .54), (math.cos(f) * r1 * .62, math.sin(f) * r1 * .52, .30 - .06 * h), (math.cos(f + .18) * r1, math.sin(f + .18) * r1 * .82, z1 + .06), (math.cos(f + .10) * r1 * 1.16, math.sin(f + .10) * r1 * .95, z1 - .22)]; RZ.append(raiz(P, [.034, .056, .056, .050, .040, .024, .004], sem, 5, .2, 5, .16, 12, 16, .35))
    if i % 2 == 0: b = A(*P[4]); q = f + (.7 if i % 4 else -.7); RZ.append(raiz([b, b + A(math.cos(q) * .15, math.sin(q) * .13, -.12), b + A(math.cos(q) * .22, math.sin(q) * .18, -.34), b + A(math.cos(q + .3) * .20, math.sin(q + .3) * .16, -.46)], [.028, .022, .013, .003], sem + 300, 4, .2, 4, .15, 12, 12))
# ---------------------------------------------------------------- dois chifres que não combinam: um de osso, inteiro; o outro é uma galhada de raízes
OSC = []
for p in ([(-.22, -.32, 2.62), (-.50, -.16, 2.80), (-.66, .04, 3.02), (-.52, .06, 3.24), (-.30, -.06, 3.28)], [(-.31, -.26, 2.48), (-.58, -.08, 2.56), (-.82, .04, 2.70), (-.92, .02, 2.90)], [(-.12, -.34, 2.68), (-.20, -.20, 2.88), (-.24, -.04, 3.02)]): sem += 1; r0 = (.098, .062, .044)[len(OSC)]; OSC.append(raiz(p, [r0, r0 * .86, r0 * .60, r0 * .30, .004][:len(p) - 1] + [.004], sem, 9, .035, .6, .05, 14, 22))
for t in np.linspace(.08, .74, 13): v = OSC[0][0]; n_ = (len(v) - 2) // 22; k = int(t * n_); a = v[k * 22:k * 22 + 22]; m_ = a.mean(0); OSC.append(pano(np.array([m_ + (a - m_) * q + (v[(k + 1) * 22:(k + 1) * 22 + 22].mean(0) - m_) * h for q, h in ((1.0, -.6), (1.10, -.2), (1.10, .3), (1.0, .7))], F), fecha=True))      # anéis do chifre
objeto('chifres', junta([at0(m) for m in OSC]), m_osso('#1c1214', '#cbb58e'))
G1 = [(.20, -.32, 2.60), (.40, -.18, 2.76), (.52, -.02, 2.98), (.66, .04, 3.20), (.70, .02, 3.36)]; sem += 1; RZ.append(raiz(G1, [.088, .070, .052, .030, .004], sem, 6, .2, 5, .16, 14, 18, .3)); RZ.append(raiz([(.32, -.26, 2.48), (.56, -.12, 2.56), (.80, .02, 2.62), (1.00, .02, 2.80)], [.062, .050, .032, .004], sem + 1, 5, .2, 5, .16, 14, 16, .3))
for b, p in (((.44, -.13, 2.83), (.24, -.10, 3.20)), ((.54, .0, 3.02), (.90, -.06, 3.16)), ((.60, .02, 3.11), (.50, .02, 3.42)), ((.72, -.02, 2.60), (.86, -.12, 2.46)), ((.84, .02, 2.66), (.80, .02, 2.96)), ((.33, -.22, 2.70), (.14, -.28, 2.94))): sem += 1; b, p = A(*b), A(*p); RZ.append(raiz([b, (b + p) / 2 + R.normal(0, .030, 3), p], [.032, .021, .003], sem + 40, 4, .2, 4, .14, 12, 12))
ts = lambda x, z, f=.012: (x, sup(x, z) - f, z)
for P, e in (([(.30, -.36, 2.66), (.225, -.66, 2.585), ts(.115, 2.50), ts(.055, 2.36, .020), ts(.085, 2.20), ts(.050, 2.06, .010)], .030), ([(.22, -.40, 2.70), (.10, -.64, 2.635), ts(-.02, 2.53, .028), ts(-.085, 2.40), ts(-.060, 2.27, .010)], .026), ([(.33, -.40, 2.58), ts(.27, 2.50, .0), ts(.355, 2.35, .01), (.375, -.60, 2.20), (.330, -.62, 2.05)], .024)): sem += 1; RZ.append(raiz(P, [e, e * .9, e * .75, e * .5, .003], sem, 4, .2, 4, .16, 10, 12))
at1 = lambda m: (m[0], m[1], {k: m[2][k] for k in ('comp', 'sulco')}); objeto('raizes', junta([at1(m) for m in RZ]), m_casca('#0b0709', '#38242a', '#8a665c')); print('raízes', len(RZ)); objeto('garras', junta(garras), m_osso('#0a070f', '#6f6066'))

# ---------------------------------------------------------------- o peito: um nó de raízes e a marca que ninguém conhece
H = Volume((-.34, -.54, 1.02), (.34, .16, 1.78), .0085); H.bola((0, -.16, 1.41), (.225, .205, .260), 0)
for i in range(7): a = i * .9; H.tubo([(math.cos(a) * .24, -.10, 1.41 + math.sin(a) * .28), (math.cos(a + .9) * .13, -.340, 1.41 + math.sin(a + .9) * .15), (math.cos(a + 2.0) * .23, -.12, 1.41 + math.sin(a + 2.0) * .27)], [.030, .040, .028], .02, 9)
H.D += .006 * H.ruido(.07, 7, 3); no_ = H.malha({'sulco': (H.ruido(.05, 9, 3) * 1.2).astype(F)}); objeto('no_do_peito', no_, m_casca('#080507', '#2b1a20', '#6c4c48'))
MC, MY, ME = A(0, 0, 1.405), -.520, 1.34; arco = lambda g0, g1, r, e=.0165: raiz([(math.cos(math.radians(g)) * r * ME, MY + .03 * (r / .2) ** 2, MC[2] + math.sin(math.radians(g)) * r * ME) for g in np.linspace(g0, g1, 9)], [e * .35, e, e, e * .35], 1, 3, 0, 0, 0, 3, 10); traco = lambda *p, e=.0175: raiz([(x * ME, MY - .004, MC[2] + z * ME) for x, z in p], [e * .25] + [e] * max(1, len(p) - 2) + [e * .25], 1, 3, 0, 0, 0, 6, 10)
marca = [arco(24, 128, .150), arco(150, 236, .150), arco(262, 354, .150), traco((-.012, .235), (.020, .085), (-.030, .010), (.026, -.075), (-.004, -.250), e=.0215), traco((-.205, .085), (-.085, .030), (-.052, -.030)), traco((.215, -.060), (.092, -.022), (.058, .046)), arco(-60, 60, .066, .012)]
objeto('marca', junta([at0(m) for m in marca]), m_luz('#e8d2ff', 5.2)); luz('POINT', (0, -.70, 1.40), (0, 0, 0), 5.0, '#c9a4ff', .05); luz('POINT', (0, .0, 1.66), (0, 0, 0), 9, '#a45cff', .10); luz('POINT', (-.26, -.04, 1.36), (0, 0, 0), 4, '#ff6a3a', .06); luz('POINT', (.26, -.04, 1.40), (0, 0, 0), 4, '#38d6c0', .06)
# o mundo que ele levanta: uma esfera que não se decide, com lascas de osso soltas no ar
orb = pe + A(-.01, -.06, .40); bola_de_luz(tuple(orb), .150, m_olho('floresta', '#0a1c50', '#e04a1a', '#9ae0ff', 1.6)); luz('POINT', tuple(orb + A(.12, -.24, .0)), (0, 0, 0), 7, '#ffb080', .06); ls = []
for i in range(14): a = i * 2.4; r_ = R.uniform(.22, .36); ce = orb + A(math.cos(a) * r_, R.uniform(-.1, .1), math.sin(a) * r_ * .85); v = un(R.normal(0, 1, 3)); h = R.uniform(.020, .060); ls.append(cristal(ce - v * h, ce + v * h, h * .42, 5, 120 + i, .52, .80))
objeto('lascas', junta([at0(m) for m in ls]), m_osso('#2b1e1e', '#d8c7a4'), liso=False)
estudio(alvo=(0, 0, 1.45), chave=820, borda=1500, enche=150, c_borda='#a070ff', c_borda2='#ff9a60')
fotografa(arg('saida', '/tmp/caos.png'), int(arg('w', '960')), int(arg('h', '960')), (0, 0, 1.50), 3.82, int(arg('am', '40')), lado=float(arg('lado', '-6')), cima=float(arg('cima', '2')))
