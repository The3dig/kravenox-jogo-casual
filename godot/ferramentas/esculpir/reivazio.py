# O Rei do Vazio (cap. 34): "a primeira coisa que existiu antes da criação".
# "O céu desapareceu": por dentro do manto dele só há noite e estrelas mortas.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
R = np.random.RandomState(8)
fino = float(arg('passo', '0.012'))
limpa()

# ---------------------------------------------------------------- manto
def manto(raio, alt0, alt1, abre, sem, n=110, m=150, franja=0.20, prega=0.10, ks=13):
    """pano aberto na frente: raio(v) = (rx, ry); abre = graus da abertura de cada lado"""
    v = np.linspace(0, 1, n)
    a = np.radians(np.linspace(abre, 360 - abre, m))
    P = np.zeros((n, m, 3), F)
    f = np.random.RandomState(sem).uniform(0, 6.28, 4)
    fr = 0.5 + 0.5 * np.sin(a * 9 + f[0]) * np.sin(a * 5.3 + f[1])
    for i, t in enumerate(v):
        rx, ry = raio(t)
        amp = prega * (0.15 + t ** 1.3)
        g = 1 + amp * np.sin(ks * a + f[2] + 1.6 * np.sin(t * 3 + f[3])) + amp * 0.45 * np.sin(ks * 2.3 * a + f[1] + t * 4)
        P[i, :, 0] = np.sin(a) * rx * g
        P[i, :, 1] = -np.cos(a) * ry * g + 0.05
        P[i, :, 2] = alt0 + (alt1 - alt0) * t - franja * fr * t ** 3
    return pano(P, np.broadcast_to(v[:, None], (n, m)), np.broadcast_to((np.abs(np.cos(a / 2)) / np.cos(np.radians(abre) / 2))[None], (n, m)))

def rfora(t):
    k = np.interp(t, [0, 0.10, 0.28, 0.55, 0.8, 1], [0.30, 0.50, 0.50, 0.60, 0.80, 1.02])
    return k, k * np.interp(t, [0, 0.3, 1], [0.62, 0.66, 0.62])
fora = manto(rfora, 1.60, 0.10, 27, 1, franja=0.34)
def rcapa(t):
    k = np.interp(t, [0, 0.2, 0.6, 1], [0.34, 0.62, 0.74, 0.86])
    return k, k * 0.66
capa = manto(rcapa, 1.60, 0.86, 40, 5, n=70, franja=0.26, prega=0.08, ks=11)

def m_manto(c0, c1, c2, borda, corta=0.86):
    m = Material('manto')
    t, u = m.atributo('comp'), m.atributo('lado')
    n = m.barulho(5, 7, 0.65, 0.6)
    c = m.mistura(m.faixa(n, 0.3, 0.7), cor(c0), cor(c1))
    c = m.mistura(m.faixa(m.quina(), 0.50, 0.56), c, cor(c2))
    c = m.mistura(m.faixa(u, 0.955, 0.965), c, cor(borda))     # barra dourada na abertura
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(u, 0.955, 0.965, 0.74, 0.35), 'Metallic': m.faixa(u, 0.955, 0.965, 0.0, 0.85), 'Sheen Weight': 0.5, 'Sheen Tint': cor('#8a5cff'), 'Normal': m.relevo(m.barulho(34, 6, 0.65), 0.35, 0.012)})
    e = m.no('Emission', {'Color': cor('#7a30ff'), 'Strength': m.conta('MULTIPLY', m.faixa(t, 0.62, 1.0), m.faixa(n, 0.46, 0.66, 0, 0.55))})
    s = m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]})
    r = m.conta('ADD', m.conta('MULTIPLY', m.barulho(6.5, 5, 0.6, 0.6), 0.60), m.conta('MULTIPLY', t, 0.60))
    s = m.no('MixShader', {0: m.faixa(r, corta, corta + 0.05), 1: s.outputs[0], 2: m.no('BsdfTransparent').outputs[0]})
    return m.liga(s.outputs[0])
def m_manto_liso():
    m = Material('capuz')
    n = m.barulho(8, 7, 0.65, 0.6)
    return m.liga(m.no('BsdfPrincipled', {'Base Color': m.mistura(m.faixa(n, 0.3, 0.7), cor('#120a1e'), cor('#2f1d49')), 'Roughness': 0.8, 'Sheen Weight': 0.5, 'Sheen Tint': cor('#8a5cff'), 'Normal': m.relevo(m.barulho(34, 6, 0.65), 0.4, 0.012)}).outputs[0])
objeto('manto', fora, m_manto('#120a1e', '#2c1a44', '#5c4480', '#c08a3c'))
objeto('capa', capa, m_manto('#1a0f2a', '#3a2358', '#7a5ca4', '#d09a48', 0.84))

# por dentro: a noite sem fim, com estrelas e uma espiral
def m_noite():
    m = Material('noite')
    pos = m.no('NewGeometry').outputs['Position']
    s = m.no('SeparateXYZ', {0: pos})
    est = m.no('TexVoronoi', {'Vector': pos, 'Scale': 26.0}).outputs['Distance']
    est2 = m.no('TexVoronoi', {'Vector': pos, 'Scale': 11.0}).outputs['Distance']
    n = m.barulho(3.2, 8, 0.62, 1.8)
    neb = m.mistura(m.faixa(n, 0.42, 0.72), cor('#030108'), cor('#5a1cc8'))
    neb = m.mistura(m.faixa(m.barulho(2.0, 6, 0.6, 1.2), 0.55, 0.75, 0, 0.7), neb, cor('#c02a90'))
    f = m.conta('ADD', m.faixa(n, 0.45, 0.75, 0.10, 0.85), m.conta('ADD', m.faixa(est, 0.0, 0.085, 9.0, 0.0), m.faixa(est2, 0.0, 0.055, 12.0, 0.0)))
    c = m.mistura(m.faixa(est, 0.05, 0.09, 1, 0), neb, cor('#efe4ff'))
    c = m.mistura(m.faixa(est2, 0.03, 0.06, 1, 0), c, cor('#efe4ff'))
    return m.liga(m.no('Emission', {'Color': c, 'Strength': f}).outputs[0])
def rdentro(t):
    k = np.interp(t, [0, 0.12, 0.4, 0.75, 1], [0.24, 0.37, 0.36, 0.44, 0.52])
    return k, k * 0.62
nt = manto(rdentro, 1.56, 0.26, 0, 9, n=60, m=90, franja=0.22, prega=0.03)
objeto('noite', nt, m_noite())

# ---------------------------------------------------------------- armadura: ombreiras, gola, máscara, braços, mãos
V = Volume((-1.25, -1.05, 0.30), (1.25, 0.55, 2.45), fino)
V.cone((0, -0.02, 1.86), (0, 0.02, 1.50), 0.13, 0.20, 0.06)
# braços: um ergue o vazio, o outro abre a garra
bracos = {-1: [(-0.60, -0.02, 1.46), (-0.96, -0.20, 1.12), (-0.86, -0.60, 1.30)], 1: [(0.60, -0.02, 1.46), (0.98, -0.16, 1.08), (0.92, -0.52, 0.78)]}
garras = []
for l, (o, c, p) in bracos.items():
    V.cone(o, c, 0.115, 0.080, 0.05)
    V.cone(c, p, 0.085, 0.060, 0.04)
    V.cone(np.array(c) * 0.8 + np.array(p) * 0.2, np.array(c) * 0.15 + np.array(p) * 0.85, 0.115, 0.088, 0.02)   # braçadeira
    p = np.array(p, F)
    if l < 0:   # palma para cima, dedos abertos em volta do orbe
        d = np.array((0.02, -0.10, 0.10)); u = np.array((1.0, 0.0, 0.0)); w = np.array((0, -0.45, 0.90))
    else:       # mão aberta, garras para baixo
        d = np.array((0.02, -0.11, -0.09)); u = np.array((1.0, 0.0, 0.1)); w = np.array((0.05, -0.62, -0.78))
    pal = p + d
    V.bola(pal, (0.105, 0.075, 0.085), 0.05)
    for i, a in enumerate((-0.62, -0.22, 0.20, 0.58)):
        b = pal + u * a * 0.16 + w * 0.04
        m1 = b + u * a * 0.16 + w * 0.17 + np.array((0, -0.05, 0.0))
        m2 = m1 + u * a * 0.05 + w * 0.13 + np.array((0, 0.02, 0.0))
        V.cone(b, m1, 0.034, 0.028, 0.02)
        V.cone(m1, m2, 0.029, 0.022, 0.012)
        V.bola(m1, 0.036, 0.01)
        garras.append(espinho(m2 - (m2 - m1) * 0.15, m2 + (w * 0.13 - u * a * 0.05), 0.026, (0, -0.03, 0.0)))
    b = pal - u * 0.09 * l
    m1 = b + u * (-0.13 * l) + w * 0.06
    m2 = m1 + w * 0.11 + u * (-0.02 * l)
    V.cone(b, m1, 0.036, 0.030, 0.02)
    V.cone(m1, m2, 0.030, 0.022, 0.012)
    garras.append(espinho(m2 - (m2 - m1) * 0.15, m2 + w * 0.11, 0.025))
V.D += 0.004 * V.ruido(0.16, 3, 3)
fenda = V.rocha(tam=0.17, placa=0.002, fenda=0.011, largura=0.013, semente=6, torce=0.06, faixa=0.12)
arm = V.malha({'fenda': fenda, 'brasa': np.zeros_like(V.D)})
objeto('armadura', arm, m_pele('#17121f', '#3c3150', '#9c88bc', '#8a3cff', 2.4, rug=(0.22, 0.5)))
print('corpo', len(arm[0]))

# espinhos das ombreiras e garras
ch = list(garras)
for l in (-1, 1):
    for k, (x, z, dx, dz, r) in enumerate([(0.36, 1.76, 0.04, 0.24, 0.048), (0.54, 1.75, 0.15, 0.36, 0.060), (0.70, 1.66, 0.28, 0.30, 0.056), (0.80, 1.53, 0.31, 0.15, 0.047), (0.82, 1.40, 0.24, 0.0, 0.038)]):
        ch.append(espinho((x * l, 0.0, z - 0.02), ((x + dx) * l, 0.05, z + dz), r, (0.03 * l, 0, -0.03), 14, 12))
objeto('espinhos', junta(ch), m_osso('#1a1422', '#8f7fb0'))

def m_ouro(c0='#8a5a1c', c1='#e8b458'):
    m = Material('ouro')
    n = m.barulho(12, 6, 0.65, 0.4)
    c = m.mistura(m.faixa(n, 0.35, 0.7), cor(c0), cor(c1))
    c = m.mistura(m.faixa(m.quina(), 0.42, 0.49, 1, 0), c, cor('#24140a'))
    return m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Metallic': 0.92, 'Roughness': m.faixa(n, 0.3, 0.7, 0.22, 0.48), 'Normal': m.relevo(m.barulho(50, 5, 0.6), 0.25, 0.006)}).outputs[0])
O = Volume((-1.15, -0.45, 1.25), (1.15, 0.45, 2.0), min(fino, 0.010))
for l in (-1, 1):
    for k in range(3):
        c = ((0.47 + k * 0.125) * l, -0.02, 1.68 - k * 0.120)
        g = np.array(Matrix.Rotation(math.radians((18 + k * 15) * l), 3, 'Y'))
        O.bola(c, (0.285 - k * 0.022, 0.315 - k * 0.02, 0.125), 0.004, giro=g)
        O.bola((c[0] + 0.012 * l, c[1], c[2] - 0.075), (0.30, 0.34, 0.125), 0.006, tira=True, giro=g) if k == 2 else None
O.D += 0.003 * O.ruido(0.10, 3, 3)
fo = O.rocha(tam=0.20, placa=0.0, fenda=0.007, largura=0.007, semente=31, torce=0.06, faixa=0.06)
objeto('ombreiras', O.malha({'fenda': fo}), m_ouro('#3c2612', '#b07c34'))

# máscara pálida e rachada, dentro de um capuz de sombra
fm = min(fino, 0.0075)
M = Volume((-0.36, -0.62, 1.50), (0.36, 0.28, 2.50), fm)
M.bola((0, -0.24, 2.02), (0.185, 0.17, 0.225), 0.05)
M.cone((0, -0.32, 1.93), (0, -0.41, 1.60), 0.125, 0.018, 0.06)
for l in (-1, 1):
    M.cone((0.028 * l, -0.425, 2.045), (0.185 * l, -0.31, 2.150), 0.026, 0.040, 0.03)
    M.cone((0.150 * l, -0.33, 1.965), (0.065 * l, -0.40, 1.775), 0.040, 0.024, 0.035)
    M.cone((0.075 * l, -0.375, 1.77), (0.095 * l, -0.40, 1.655), 0.026, 0.006, 0.02)
M.cone((0, -0.415, 2.06), (0, -0.445, 1.895), 0.016, 0.026, 0.02)
for l in (-1, 1):
    M.bola((0.090 * l, -0.425, 2.005), (0.074, 0.095, 0.036), 0.010, tira=True, giro=np.array(Matrix.Rotation(math.radians(-23 * l), 3, 'Y')))
    M.cone((0.014 * l, -0.462, 1.888), (0.026 * l, -0.455, 1.905), 0.008, 0.006, 0.0, tira=True)
M.tubo([(-0.062, -0.425, 1.800), (0, -0.452, 1.815), (0.062, -0.425, 1.800)], [0.004, 0.008, 0.004], 0.0, 8, tira=True)
rach = M.rocha(tam=0.27, placa=0.0, fenda=0.008, largura=0.0065, semente=15, torce=0.09, faixa=0.06)
mx, my, mz = M.eixos[0][:, None, None], M.eixos[1][None, :, None], M.eixos[2][None, None, :]
orb_ = np.full(M.n, 9.0, F)
for l in (-1, 1):
    g = math.radians(-23 * l)
    dx, dz = mx - 0.090 * l, mz - 2.005
    a_, b_ = dx * math.cos(g) - dz * math.sin(g), dx * math.sin(g) + dz * math.cos(g)
    orb_ = np.minimum(orb_, np.sqrt((a_ / 0.084) ** 2 + (b_ / 0.046) ** 2) + np.clip(-(my + 0.33) * -40, 0, 9))
mask = M.malha({'fenda': rach, 'orbita': np.clip((1.25 - orb_) / 0.35, 0, 1).astype(F)})
m = Material('mascara')
n = m.barulho(9, 7, 0.65)
c = m.mistura(m.faixa(n, 0.3, 0.72), cor('#7d7190'), cor('#c9bdd6'))
c = m.mistura(m.faixa(m.quina(), 0.40, 0.49, 1, 0), c, cor('#2a1c3c'))
c = m.mistura(m.faixa(m.atributo('fenda'), 0.15, 0.6), c, cor('#0a0512'))
c = m.mistura(m.atributo('orbita'), c, cor('#020104'))
objeto('mascara', mask, m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.34, 'Coat Weight': 0.25, 'Normal': m.relevo(m.barulho(44, 6, 0.6), 0.22, 0.006)}).outputs[0]))
K = Volume((-0.42, -0.46, 1.55), (0.42, 0.42, 2.50), 0.012)
K.bola((0, -0.06, 2.03), (0.275, 0.265, 0.300), 0.0)
K.cone((0, -0.02, 1.90), (0, 0.04, 1.56), 0.25, 0.31, 0.08)
K.bola((0, -0.42, 1.96), (0.205, 0.30, 0.300), 0.03, tira=True)
K.D += 0.014 * K.ruido(0.13, 5, 3)
objeto('capuz', K.malha(), m_manto_liso())

# coroa partida, de ouro velho, com a pedra do Vazio
co = []
n = 72
arcos = np.linspace(0, 2 * np.pi, n, endpoint=False)
for k in range(9):
    a = math.radians(-120 + 30 * k)
    L = {4: 0.50, 3: 0.34, 5: 0.38, 2: 0.40, 6: 0.30, 1: 0.27, 7: 0.36, 0: 0.27, 8: 0.24}[k]
    q = np.array((0.262 * math.sin(a), -0.09 - 0.262 * math.cos(a), 2.205))
    f = np.array((math.sin(a), -math.cos(a), 0)) * (0.10 + 0.05 * (k % 2)) + np.array((0, 0.03, L))
    co.append(espinho(q, q + f, 0.056, (math.sin(a) * -0.035, math.cos(a) * 0.035, 0), 4, 10))
A = arcos
faixa_ = np.stack([np.stack([(0.252 + d) * np.sin(A), -0.09 - (0.252 + d) * np.cos(A), np.full(n, z)], 1) for z, d in [(2.155, 0.0), (2.155, 0.030), (2.185, 0.040), (2.225, 0.030), (2.245, 0.020), (2.245, -0.005)]])
co.append(pano(faixa_, fecha=True))
objeto('coroa', junta([(v, f, {'comp': t['comp']}) for v, f, t in co]), m_ouro(), liso=False)
gema = cristal((0, -0.385, 2.13), (0, -0.405, 2.29), 0.044, 6, 3)
objeto('gema', gema, m_cristal('#5a18d8', '#d9a0ff', 2.6), liso=False)

# gola alta atrás da cabeça: lâminas em leque
go = []
for k in range(9):
    a = math.radians(-76 + 19 * k)
    q = np.array((0.24 * math.sin(a), 0.14, 1.60 + 0.06 * math.cos(a)))
    L = 0.84 - 0.10 * abs(k - 4) * 0.5
    d = np.array((math.sin(a) * 0.95, 0.16, math.cos(a)))
    go.append(espinho(q, q + d * L, 0.095, (0, 0.04, 0), 4, 12))
objeto('gola', junta(go), m_osso('#0e0a16', '#4a3868'))

# olhos frios, e o orbe que apaga os quadros
for l in (-1, 1):
    bola_de_luz((0.090 * l, -0.365, 2.003), (0.054, 0.022, 0.0165), m_luz('#ece4ff', 4.5), (0, 23 * l, 0))      # brancos e sem pupila, como no livro (I-34)
orb = np.array((-0.86, -0.86, 1.76))
m = Material('orbe')
fr = m.no('LayerWeight', {'Blend': 0.28}).outputs['Facing']
objeto_ = bola_de_luz(orb, 0.140, m.liga(m.no('Emission', {'Color': m.mistura(m.faixa(fr, 0.55, 1.0), cor('#000000'), cor('#a05cff')), 'Strength': m.faixa(fr, 0.5, 1.0, 0.0, 6.0)}).outputs[0]))
# anel de luz do orbe
an = []
N = 90
for r0, r1, z in [(0.170, 0.290, 0.0)]:
    aa = np.linspace(0, 2 * np.pi, N, endpoint=False)
    P = np.stack([np.stack([r * np.cos(aa), r * np.sin(aa) * 0.86, r * np.sin(aa) * 0.50], 1) + orb for r in np.linspace(r0, r1, 8)])
    an.append(pano(P, fecha=True))
m = Material('anel')
t = m.atributo('comp')
f = m.conta('MULTIPLY', m.faixa(t, 0.0, 0.25, 0.0, 1.0), m.faixa(t, 0.35, 1.0, 1.0, 0.0))
em = m.no('Emission', {'Color': m.mistura(t, cor('#f0dcff'), cor('#8a34ff')), 'Strength': 6.0})
objeto('anel', junta(an), m.liga(m.no('MixShader', {0: f, 1: m.no('BsdfTransparent').outputs[0], 2: em.outputs[0]}).outputs[0]))
luz('POINT', tuple(orb), (0, 0, 0), 8, '#9a5cff', 0.08)

estudio(alvo=(0, 0, 1.3), chave=760, borda=1250, enche=170)
fotografa(arg('saida', '/tmp/reivazio.png'), int(arg('w', '860')), int(arg('h', '880')), (0.03, 0, 1.28), 3.16, int(arg('am', '40')), lado=float(arg('lado', '-7')), cima=float(arg('cima', '4')))
