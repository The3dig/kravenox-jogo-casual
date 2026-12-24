# O Primeiro Irmão (Livro II, cap. 11): "humanoide, mas gigantesco, com quatro braços, seis asas e um rosto sem boca.
# No centro do peito havia um coração negro." Nasceu da primeira morte e é "a vontade de nunca morrer". No cap. 12
# ele guarda o Entre, no meio das correntes. É irmão do Kravenox: por isso a coroa de espinhos virada para trás.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
fino = float(arg('passo', '0.0115')); limpa(); A = lambda *a: np.array(a, F); R = np.random.RandomState(12)

# ---------------------------------------------------------------- o corpo: magro, cinza de morto, sem pés no chão
V = Volume((-1.42, -1.06, -.32), (1.42, .52, 2.98), fino)
V.bola((0, .02, 1.60), (.400, .255, .330), .0); V.bola((0, .0, 1.80), (.46, .21, .15), .14); V.bola((0, .02, 1.16), (.205, .165, .26), .16); V.bola((0, .02, .90), (.255, .185, .160), .12); V.cone((0, .0, 1.86), (0, -.05, 2.10), .115, .095, .08)
for l in (-1, 1):
    V.bola((.20 * l, -.135, 1.70), (.20, .125, .135), .07)                                                              # peito
    V.cone((.145 * l, .0, .88), (.215 * l, -.12, .46), .135, .095, .06); V.cone((.215 * l, -.12, .46), (.165 * l, .10, .06), .088, .058, .04); V.bola((.215 * l, -.17, .46), (.066, .055, .078), .04); V.cone((.165 * l, .10, .06), (.155 * l, -.05, -.24), .055, .022, .04)      # pernas penduradas
    for z in (1.41, 1.33, 1.25, 1.17): V.tubo([(.05 * l, -.165 + (1.4 - z) * .16, z - .02), (.16 * l, -.135 + (1.4 - z) * .10, z + .015), (.27 * l, .02, z + .085)], [.008, .015, .006], .038, 7)      # costelas
garras, bracos = [], {}
for l in (-1, 1):      # o par de cima se ergue; o de baixo avança para agarrar
    for q, (o, c, p, r, w, u, ab) in enumerate(((A(.44 * l, .02, 1.84), A(.86 * l, .06, 2.02), A(1.02 * l, -.26, 2.34), 1.0, A(.16 * l, -.42, .90), A(.92, 0, -.16 * l), 1.0), (A(.37 * l, .0, 1.50), A(.76 * l, -.08, 1.20), A(.70 * l, -.54, 1.10), .88, A(-.05 * l, -.86, .12), A(1, 0, .10 * l), .92))):
        w = w / np.linalg.norm(w); V.bola(o, A(.135, .125, .135) * r, .08); V.cone(o, c, .105 * r, .070 * r, .05); V.bola((o + c) / 2 + (0, 0, .03), A(.115, .10, .10) * r, .07); V.cone(c, p, .078 * r, .046 * r, .04); V.bola(c * .72 + p * .28, A(.088, .080, .088) * r, .05); pal = p + w * .085; V.bola(pal, A(.088, .070, .088) * r, .05); bracos[(l, q)] = (c, p, w)
        for i, a in enumerate((-.72, -.25, .22, .66)):
            b = pal + u * a * .105 * r + w * .035; m1 = b + u * a * .085 * ab + w * .165 * r + (0, -.030, .012); m2 = m1 + w * .135 * r - u * a * .02 + (0, -.030 if q else .0, -.030 if q else -.01); V.cone(b, m1, .031 * r, .025 * r, .018); V.cone(m1, m2, .026 * r, .019 * r, .010); V.bola(m1, .032 * r, .010); garras.append(espinho(m2 - (m2 - m1) * .18, m2 + w * .175 * r - u * a * .055 + (0, -.05, -.03), .026 * r, (0, -.02, .02)))
        b = pal - u * .085 * l * (1 if q == 0 else -1); s = -l * (1 if q == 0 else -1); m1 = b + u * .11 * s + w * .07; m2 = m1 + w * .115 + u * .015 * s; V.cone(b, m1, .032, .026, .02); V.cone(m1, m2, .026, .019, .01); garras.append(espinho(m2 - (m2 - m1) * .18, m2 + w * .14, .024))
# a cabeça: lisa, comprida, sem boca
V.bola((0, -.10, 2.280), (.172, .185, .205), .05); V.cone((0, -.145, 2.18), (0, -.205, 1.995), .122, .044, .05)
for l in (-1, 1): V.cone((.024 * l, -.278, 2.318), (.146 * l, -.195, 2.372), .024, .030, .025); V.cone((.128 * l, -.200, 2.232), (.068 * l, -.238, 2.085), .030, .020, .03)
for l in (-1, 1): V.bola((.076 * l, -.282, 2.272), (.054, .075, .035), .012, tira=True, giro=np.array(Matrix.Rotation(math.radians(-19 * l), 3, 'Y')))
# o peito aberto, com o coração dentro
V.bola((0, -.255, 1.625), (.142, .165, .172), .035, tira=True)
V.D += .008 * V.ruido(.20, 3, 3); fenda = V.rocha(tam=.20, placa=.002, fenda=.010, largura=.012, semente=8, torce=.07, faixa=.14); bx, by, bz = (V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]); d = np.sqrt((bx / .20) ** 2 + ((by + .20) / .22) ** 2 + ((bz - 1.625) / .23) ** 2); brasa = np.clip(1.12 - d, 0, 1) * np.clip((by + .30) / .16, 0, 1)
corpo = V.malha({'fenda': fenda, 'brasa': (brasa * 1.5).clip(0, 1).astype(F), 'perto': (np.clip(1.9 - d * .62, 0, 1) * np.clip((1.98 - bz) / .10, 0, 1)).astype(F)}); print('corpo', len(corpo[0]))


def m_cinza():
    """pele de morto: cinza clara, manchada, com rachaduras que acendem só perto do coração"""
    m = Material('pele'); n1, n2 = m.barulho(4.2, 7, .62, .6), m.barulho(26, 8, .7); q = m.quina(); c = m.mistura(m.faixa(n1, .32, .70), cor('#6b6272'), cor('#c4bac4')); c = m.mistura(m.faixa(m.barulho(2.2, 5, .6, .9), .50, .74, 0, .55), c, cor('#3d3448')); c = m.mistura(m.faixa(q, .505, .57), c, cor('#f3ecef')); c = m.mistura(m.faixa(q, .40, .49, 1, 0), c, cor('#1a121f')); c = m.mistura(m.faixa(m.atributo('fenda'), .25, .75, 0, .9), c, cor('#120a14')); p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, .3, .7, .40, .66), 'Subsurface Weight': .06, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80, 4, .6), .4)), .45, .013)})
    br = m.atributo('brasa'); f = m.conta('ADD', m.conta('MULTIPLY', m.faixa(br, .05, 1.0), 2.2), m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(m.atributo('fenda'), .4, 1.0), m.atributo('perto')), 3.4)); return m.liga(m.no('AddShader', {0: p.outputs[0], 1: m.no('Emission', {'Color': m.mistura(m.faixa(br, .1, 1.0), cor('#ff1f4a'), cor('#ff6a5a')), 'Strength': f}).outputs[0]}).outputs[0])


objeto('corpo', corpo, m_cinza())

# ---------------------------------------------------------------- o coração negro e os espinhos que o seguram
H = Volume((-.17, -.46, 1.44), (.17, -.10, 1.84), .0058); H.bola((-.034, -.275, 1.665), (.066, .070, .078), 0); H.bola((.036, -.270, 1.660), (.062, .068, .072), .03); H.cone((0, -.275, 1.640), (.012, -.285, 1.535), .068, .014, .04)
for a, b, r in (((-.030, -.265, 1.72), (-.055, -.235, 1.800), .020), ((.018, -.262, 1.72), (.020, -.225, 1.812), .025), ((.052, -.262, 1.70), (.090, -.225, 1.775), .016)): H.cone(a, b, r, r * .8, .02)
H.D += .0045 * H.ruido(.05, 5, 3); fh = H.rocha(tam=.075, placa=.0, fenda=.005, largura=.006, semente=3, torce=.05, faixa=.05); m = Material('coracao'); p = m.no('BsdfPrincipled', {'Base Color': cor('#050206'), 'Roughness': .16, 'Coat Weight': .8, 'Coat Roughness': .05}); fr = m.no('LayerWeight', {'Blend': .30}).outputs['Facing']; e = m.no('Emission', {'Color': cor('#ff1838'), 'Strength': m.conta('ADD', m.conta('MULTIPLY', m.faixa(m.atributo('fenda'), .40, 1.0), 4.2), m.conta('MULTIPLY', m.conta('POWER', fr, 3.0), 1.1))}); objeto('coracao', H.malha({'fenda': fh}), m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0]))
ch = list(garras)
for i in range(12): a = 2 * math.pi * i / 12 + .26; b = A(math.cos(a) * .150, -.205, 1.625 + math.sin(a) * .185); ch.append(espinho(b, A(math.cos(a) * (.080 + .02 * (i % 2)), -.375 - .03 * (i % 3), 1.625 + math.sin(a) * .105), .026, (math.cos(a) * .045, -.050, math.sin(a) * .045), 14, 12))
# a mortalha: tiras de pano preto, gastas, presas na cintura
def tira(g0, g1, z0, z1, sem, abre=.18, n=60, m=26):
    a = np.radians(np.linspace(g0, g1, m)); v = np.linspace(0, 1, n)[:, None]; f = np.random.RandomState(sem).uniform(0, 6.28, 3); fr = .5 + .5 * np.sin(np.linspace(0, 1, m) * 17 + f[0]) * np.sin(np.linspace(0, 1, m) * 7 + f[1]); r = .262 + abre * v ** 1.3 + .022 * np.sin(np.linspace(0, 1, m) * 20 + f[2] + 2 * v) * (.3 + v); return pano(np.stack([np.cos(a) * r * 1.06, np.sin(a) * r * .86 + .02 + .05 * v * np.sin(a), z0 + (z1 - z0) * v - .30 * fr * v ** 3], 2), np.broadcast_to(v, (n, m)))


m = Material('mortalha'); t = m.atributo('comp'); n = m.barulho(6, 7, .65, .5); c = m.mistura(m.faixa(n, .3, .7), cor('#0c0810'), cor('#2c2236')); c = m.mistura(m.faixa(m.quina(), .505, .56, 0, .7), c, cor('#6a587c')); p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': .82, 'Sheen Weight': .5, 'Sheen Tint': cor('#a890d0'), 'Normal': m.relevo(m.barulho(40, 6, .65), .4, .010)}); r = m.conta('ADD', m.conta('MULTIPLY', m.barulho(7, 5, .6, .6), .60), m.conta('MULTIPLY', t, .58)); objeto('mortalha', junta([tira(-150, -32, 1.04, .20, 1), tira(-60, 62, 1.02, .34, 2, .22), tira(118, 242, 1.02, .30, 3, .22), tira(28, 152, 1.04, .06, 4, .26)]), m.liga(m.no('MixShader', {0: m.faixa(r, .84, .88), 1: p.outputs[0], 2: m.no('BsdfTransparent').outputs[0]}).outputs[0]))
# a coroa do Kravenox, virada para trás, e os espinhos dos ombros e braços
for f_, qt, ab, comp, z0, r in ((0, 9, 78, .44, .0, .036), (1, 8, 66, .58, .06, .040), (2, 6, 48, .50, .10, .036)):
    for i in range(qt): a = math.radians(-ab + 2 * ab * i / (qt - 1)); b = A(math.sin(a) * .128, -.13 + f_ * .085 + .03 * abs(math.sin(a)), 2.30 + math.cos(a) * .125 + z0 * .3); d = A(math.sin(a) * .92, .55 + .20 * f_, math.cos(a) * .95); d /= np.linalg.norm(d); ch.append(espinho(b, b + d * comp * (1 - .28 * abs(math.sin(a)) + .10 * (i % 2)), r, (math.sin(a) * .03, -.02, .06), 14, 12))
for l in (-1, 1):
    for k, (x, y, z, dx, dz, r) in enumerate(((.42, .05, 1.95, .10, .30, .042), (.55, .06, 1.96, .20, .24, .038), (.33, .07, 1.93, .02, .24, .036))): ch.append(espinho((x * l, y, z - .02), ((x + dx) * l, y + .10, z + dz), r, (.02 * l, 0, -.03), 14, 12))
    for q in (0, 1):
        c, p, w = bracos[(l, q)]; fo = A(l * .9, .35, .25 if q else -.35); fo /= np.linalg.norm(fo)
        for t in (.30, .52, .74): b = c + (p - c) * t; ch.append(espinho(b + fo * .03, b + fo * (.21 - .05 * t) - (p - c) * .16, .024, (0, 0, 0), 12, 10))
        ch.append(espinho(c + fo * .03, c + fo * .22, .034, (0, 0, .02), 12, 10))
objeto('espinhos', junta(ch), m_osso('#0b070e', '#57495f'))

# ---------------------------------------------------------------- seis asas de penas negras e gastas
def pena(b, d, w, comp, larg, curva_=.12, sem=0):
    """pena-lâmina: nervura no meio e a ponta gasta"""
    d = d / np.linalg.norm(d); w = w - d * (w @ d); w /= np.linalg.norm(w); n = np.cross(d, w); n *= np.sign(-n[1]) or 1; t, x = np.linspace(0, 1, 16), np.linspace(-1, 1, 7); perfil = np.interp(t, [0, .12, .45, .80, .95, 1], [.30, .62, 1.0, .82, .42, .03]); de = .06 * np.sin(t * 34 + sem) * np.clip((t - .35) / .5, 0, 1); P = np.array([[b + d * comp * (ti - .05 * abs(xi) * ti) + w * larg * (pi + di * np.sign(xi)) * xi - n * (curva_ * comp * ti ** 2 + larg * .16 * (abs(xi) - 1)) for xi in x] for ti, pi, di in zip(t, perfil, de)], F); D = P[:, ::-1] - n * larg * .05; G = np.concatenate([P, D], 1); return pano(G, np.broadcast_to(t[:, None], G.shape[:2]), np.broadcast_to(np.concatenate([np.abs(x), np.abs(x)])[None], G.shape[:2]), fecha=True)


ossos, penas = [], []
def asa(l, b0, pts, k, a0, a1, qt, comp):
    f = lambda x, y, z: A(x * l, y, z); C = [A(*b0) * (l, 1, 1)] + [A(*b0) * (l, 1, 1) + f(*q) * k for q in pts]; ossos.append(raiz(C, [.060, .052, .040, .012], 7 + qt, 4, .10, 2, .08)); c = curva(C, 20); at = lambda t: c[int(np.clip(t, 0, 1) * (len(c) - 1))]
    for fil, (q, la, co, t0, dy) in enumerate(((qt, .070, 1.0, .22, .035), (qt, .055, .60, .12, .0), (qt - 2, .042, .34, .06, -.030))):
        for i in range(q): v = i / (q - 1); a = math.radians(a0 + (a1 - a0) * v ** 1.1); d = f(math.cos(a), .10, math.sin(a)); w = f(-math.sin(a), 0, math.cos(a)); co_ = comp * k * co * (.72 + .50 * math.sin(math.pi * min(1, .25 + v * .72))) * R.uniform(.88, 1.10); penas.append(pena(at(t0 + (1 - t0) * v) + (0, dy + .008 * (i % 2), 0), d + R.normal(0, .035, 3), w, co_, la * k * (1.1 if i % 2 else 1), .10, i * 1.7 + fil))


for l in (-1, 1):
    asa(l, (.16, .20, 1.86), ((.34, .10, .44), (.80, .14, .72), (1.16, .12, .62)), 1.0, -82, 56, 15, .80)
    asa(l, (.18, .22, 1.64), ((.46, .12, .08), (.98, .18, -.02), (1.34, .16, -.20)), .92, -104, 8, 14, .74)
    asa(l, (.15, .20, 1.38), ((.32, .12, -.26), (.66, .18, -.70), (.84, .16, -1.12)), .88, -128, -58, 13, .72)
m = Material('pena'); t, u = m.atributo('comp'), m.atributo('lado'); n = m.barulho(30, 6, .65, .4); c = m.mistura(m.faixa(n, .3, .7), cor('#08060c'), cor('#251d30')); c = m.mistura(m.faixa(u, .0, .16, .75, 0), c, cor('#7a6a8c')); c = m.mistura(m.faixa(t, .72, 1.0, 0, .75), c, cor('#6a5c78')); objeto('penas', junta(penas), m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': .42, 'Sheen Weight': .4, 'Sheen Tint': cor('#b09ad0'), 'Emission Color': cor('#ff2048'), 'Emission Strength': m.conta('MULTIPLY', m.faixa(u, .0, .10, 1, 0), m.faixa(t, .0, .45, .9, 0)), 'Normal': m.relevo(n, .4, .008)}).outputs[0])); objeto('ossos', junta([(v, f, {'comp': t_['comp']}) for v, f, t_ in ossos]), m_osso('#0d0911', '#4a3d58'))

# ---------------------------------------------------------------- o que sobrou das correntes
def elo(c, e, x, r=.052, fio=.0135):
    e = e / np.linalg.norm(e); x = x - e * (x @ e); x /= np.linalg.norm(x); g, h = np.linspace(0, 2 * np.pi, 26, endpoint=False), np.linspace(0, 2 * np.pi, 9, endpoint=False); C = np.cos(g)[:, None] * e * r * 1.45 + np.sin(g)[:, None] * x * r * .80; ou = C / np.linalg.norm(C, axis=1, keepdims=True); z = np.cross(e, x); P = c + C[:, None] + (np.cos(h)[None, :, None] * ou[:, None] + np.sin(h)[None, :, None] * z) * fio; return pano(np.concatenate([P, P[:1]]), fecha=True)


co = []
for l in (-1, 1):
    for q, n_ in ((0, 9), (1, 8)):
        c, p, w = bracos[(l, q)]; e = (p - c) / np.linalg.norm(p - c); x = np.cross(e, (0, 0, 1)); x /= np.linalg.norm(x); z = np.cross(e, x); g, h = np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(0, 2 * np.pi, 10, endpoint=False); b = p - e * .035; r_ = .070 if q == 0 else .063; P = b + (np.cos(g)[:, None] * x + np.sin(g)[:, None] * z)[:, None] * (r_ + np.cos(h) * .020)[None, :, None] + e * (np.sin(h) * .034)[None, :, None]; co.append(pano(np.concatenate([P, P[:1]]), fecha=True)); s = A(.10 * l, -.02, 0)
        for i in range(n_): t = i / 8; k = b + A(.0, -.01, -.085) + A(l * (.10 * t ** 1.3), -.05 * t, -.088 * i * (1 - .10 * t)); co.append(elo(k, A(.12 * l, .0, -1), A(math.cos(i * 1.57 + .5), math.sin(i * 1.57 + .5), 0)))
for vol, (z0, inc, r_) in enumerate(((1.035, .05, .285), (.955, -.09, .315))):      # duas voltas na cintura, segurando a mortalha
    for i in range(20): a = 2 * math.pi * i / 20 + vol * .16; b = A(math.cos(a) * r_ * 1.04, math.sin(a) * r_ * .84 + .02, z0 + inc * math.cos(a) - .03 * max(0, -math.sin(a))); co.append(elo(b, A(-math.sin(a) * 1.04, math.cos(a) * .84, -inc * math.sin(a) * 2), A(0, 0, 1) if i % 2 else A(math.cos(a), math.sin(a), 0), .040, .0125))
for i in range(6): co.append(elo(A(.105 + .004 * i, -.268 - .010 * i, .935 - .074 * i), A(.05, -.12, -1), A(math.cos(i * 1.57 + .4), math.sin(i * 1.57 + .4), 0), .044, .0125))
m = Material('corrente'); n = m.barulho(26, 7, .65, .5); c = m.mistura(m.faixa(n, .3, .7), cor('#8a8296'), cor('#efe9f2')); objeto('correntes', junta(co), m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Metallic': .75, 'Roughness': m.faixa(n, .3, .7, .25, .5), 'Normal': m.relevo(n, .3, .006)}).outputs[0]))

# no modelo 3D as penas, os espinhos e os elos dividem a mesma textura (ver gemeas, em criatura_glb.py)
for nome, q, fx, ra in (('penas', 6, .24, .010), ('espinhos', 6, .10, .012), ('correntes', 6, .06, .008)): bpy.data.objects[nome].update({'iguais': q, 'faixa': fx, 'raio': ra}) if hasattr(bpy.data.objects[nome], 'update') else [bpy.data.objects[nome].__setitem__(k, v) for k, v in (('iguais', q), ('faixa', fx), ('raio', ra))]

for l in (-1, 1): bola_de_luz((.077 * l, -.238, 2.271), (.040, .020, .0155), m_luz('#ff3a52', 6.0), (0, 19 * l, 0))
luz('POINT', (0, -.16, 1.62), (0, 0, 0), 3.2, '#ff2a48', .05)
estudio(alvo=(0, 0, 1.35), chave=720, borda=1500, enche=150, c_borda='#c08aff', c_borda2='#8a7aff')
fotografa(arg('saida', '/tmp/primeiro.png'), int(arg('w', '1000')), int(arg('h', '900')), (0, 0, 1.36), 3.42, int(arg('am', '40')), lado=float(arg('lado', '-6')), cima=float(arg('cima', '3')))
