# O Primeiro Devorador (cap. 30, chefe do 45): a asa que cobre o céu. Desce por
# uma ferida aberta no céu, com fome de mundos.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *

fino = float(arg('passo', '0.013'))
limpa()
V = Volume((-0.95, -1.15, -0.75), (0.95, 0.65, 1.85), fino)
# peito, barriga e cauda enrolada
V.bola((0, 0.12, 0.74), (0.47, 0.34, 0.42), 0.1)
V.bola((0, 0.10, 0.38), (0.32, 0.27, 0.32), 0.14)
V.tubo([(0, 0.08, 0.32), (0.03, 0.10, 0.02), (0.20, 0.06, -0.26), (0.46, -0.04, -0.42), (0.62, -0.14, -0.30), (0.56, -0.18, -0.16)], [0.25, 0.19, 0.13, 0.085, 0.050, 0.012], 0.07)
for l in (-1, 1):
    V.bola((0.46 * l, 0.12, 1.00), (0.27, 0.25, 0.23), 0.12)
    V.cone((0.46 * l, 0.12, 1.04), (0.86 * l, 0.15, 1.42), 0.19, 0.115, 0.08)
# pescoço e cabeça
V.cone((0, 0.05, 0.95), (0, -0.25, 1.18), 0.28, 0.25, 0.1)
V.bola((0, -0.36, 1.30), (0.35, 0.38, 0.23), 0.08)
V.bola((0, -0.66, 1.21), (0.29, 0.26, 0.13), 0.09)
for l in (-1, 1):
    V.cone((0.10 * l, -0.80, 1.36), (0.33 * l, -0.42, 1.47), 0.055, 0.085, 0.05)     # sobrancelha dura
    V.cone((0.33 * l, -0.26, 1.20), (0.30 * l, -0.42, 0.66), 0.085, 0.075, 0.05)      # músculo da mandíbula
    V.bola((0.075 * l, -0.92, 1.24), (0.035, 0.05, 0.03), 0.0, tira=True)               # narina
V.tubo([(-0.30, -0.36, 0.66), (-0.25, -0.70, 0.50), (0.0, -0.90, 0.44), (0.25, -0.70, 0.50), (0.30, -0.36, 0.66)], [0.080, 0.066, 0.070, 0.066, 0.080], 0.05)
V.bola((0, -0.48, 0.49), (0.26, 0.36, 0.075), 0.06)
V.cone((0, -0.90, 0.45), (0, -0.97, 0.30), 0.07, 0.02, 0.05)
# a boca, funda
V.bola((0, -0.62, 0.85), (0.250, 0.52, 0.325), 0.05, tira=True)
V.bola((0, -0.20, 0.88), (0.18, 0.34, 0.20), 0.05, tira=True)
for l in (-1, 1):
    V.bola((0.165 * l, -0.735, 1.355), (0.085, 0.07, 0.045), 0.03, tira=True, giro=np.array(Matrix.Rotation(math.radians(-24 * l), 3, 'Y')))
# costelas
for i in range(5):
    z = 0.62 - i * 0.095
    for l in (-1, 1):
        V.tubo([(0.0, -0.235 + i * 0.022, z - 0.03), (0.18 * l, -0.20 + i * 0.02, z), (0.34 * l, 0.02, z + 0.07)], [0.022, 0.026, 0.012], 0.025, 7)
V.D += 0.016 * V.ruido(0.24, 3, 3)
fenda = V.rocha(tam=0.17, placa=0.004, fenda=0.012, largura=0.016, semente=4, torce=0.06, faixa=0.15)
bx, by, bz = (V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :])
gar = np.sqrt((bx / 0.25) ** 2 + ((by + 0.40) / 0.52) ** 2 + ((bz - 0.86) / 0.31) ** 2)
brasa = np.clip(1.10 - gar, 0, 1) * np.clip((by + 0.62) / 0.55, 0, 1)
corpo = V.malha({'fenda': fenda, 'brasa': (brasa * 1.6).clip(0, 1).astype(F)})
objeto('corpo', corpo, m_pele('#1c1324', '#4a3356', '#9a7ea6', '#ff2a1a', 1.5, escama=17.0))
print('corpo', len(corpo[0]))

# dentes: duas fileiras em cada mandíbula
R = np.random.RandomState(3)
den = []
for fila, (rx, ry, zc, zb, comp, r) in enumerate([(0.245, 0.29, 1.12, 1.08, 0.215, 0.033), (0.185, 0.18, 1.12, 1.09, 0.13, 0.021)]):
    N = 13 - fila * 2
    for i in range(N):
        a = math.radians(-96 + 192 * i / (N - 1))
        x, y = rx * math.sin(a), -0.56 - ry * math.cos(a)
        presa = 1.55 if i in (4, N - 5) and fila == 0 else (0.7 if i % 3 == 1 else 1.0)
        L = comp * R.uniform(0.75, 1.15) * presa
        den.append(espinho((x, y, zc + 0.03), (x * 0.90 + R.uniform(-.012, .012), y + 0.035, zc - L), r * (1.25 if presa > 1 else 1), (0, -0.03, 0)))
        x2, y2 = rx * 1.04 * math.sin(a), -0.50 - ry * 1.22 * math.cos(a)
        zb2 = 0.52 + 0.10 * (1 - math.cos(a))
        if abs(a) < 1.55:
            L = comp * R.uniform(0.65, 1.05) * (1.35 if i in (3, N - 4) and fila == 0 else 1.0)
            den.append(espinho((x2, y2, zb2), (x2 * 0.92 + R.uniform(-.012, .012), y2 + 0.03, zb2 + L), r * 0.95, (0, -0.03, 0)))
objeto('dentes', junta(den), m_osso('#4a2a1c', '#f0e4c8', 0.5, '#ff5020'))

# chifres, espinhos do queixo, dos ombros, das costas e garras
ch = []
for l in (-1, 1):
    ch.append(espinho((0.20 * l, -0.34, 1.46), (0.50 * l, 0.10, 2.02), 0.085, (0.20 * l, 0.02, 0.02), 18, 22))
    ch.append(espinho((0.29 * l, -0.30, 1.38), (0.66 * l, 0.00, 1.60), 0.055, (0.06 * l, 0.02, -0.05), 14, 14))
    ch.append(espinho((0.33 * l, -0.32, 1.22), (0.60 * l, -0.16, 1.24), 0.042, (0.02 * l, 0.0, -0.05)))
    for k in range(3):
        ch.append(espinho((0.28 * l - k * 0.02 * l, -0.42 - k * 0.14, 0.60 - k * 0.05), (0.40 * l - k * 0.04 * l, -0.44 - k * 0.17, 0.44 - k * 0.06), 0.032))
        ch.append(espinho((0.07 * l + k * 0.075 * l, -0.76 + k * 0.10, 1.42 + k * 0.03), (0.09 * l + k * 0.10 * l, -0.74 + k * 0.12, 1.55 + k * 0.05), 0.026))
        ch.append(espinho(((0.42 + k * 0.10) * l, 0.10, 1.12 + k * 0.10), ((0.42 + k * 0.12) * l, 0.10, 1.36 + k * 0.09), 0.036))
# crista de espinhos descendo pela cauda
cauda = curva([(0, -0.10, 0.36), (0.03, -0.06, 0.02), (0.22, -0.06, -0.28), (0.50, -0.14, -0.46), (0.68, -0.20, -0.32)], 6)
for i, q in enumerate(cauda[2:-3:2]):
    for l in (-1, 1):
        ch.append(espinho(q + np.array((0.10 * l * (1 - i / 14), 0.02, 0)), q + np.array(((0.25 - i * 0.012) * l, -0.02, -0.05)), 0.026 * (1 - i / 16)))
objeto('chifres', junta(ch), m_osso('#1a1018', '#a58c86'))

# asas: ossos e membrana rasgada
def asa(l):
    pulso = np.array((1.06 * l, 0.12, 1.98))
    omb = np.array((0.42 * l, 0.12, 1.04))
    cot = np.array((0.84 * l, 0.16, 1.40))
    pontas = [np.array(p) * np.array((l, 1, 1)) for p in [(1.74, 0.22, 2.44), (2.02, 0.34, 1.62), (1.80, 0.36, 0.82), (1.22, 0.32, 0.34)]]
    ossos = [raiz([omb, cot], [0.105, 0.075], 1, 3, 0.05, 1, 0.05), raiz([cot, (cot + pulso) / 2 + np.array((0.05 * l, 0, 0)), pulso], [0.078, 0.055, 0.062], 2, 3, 0.05, 1, 0.05)]
    dedos = []
    for i, p in enumerate(pontas):
        m1 = pulso + (p - pulso) * 0.45 + np.array((0.10 * l, -0.10, 0.10 - i * 0.03))
        cv = [pulso, m1, p]
        ossos.append(raiz(cv, [0.045, 0.030, 0.008], 5 + i, 3, 0.05, 1, 0.10))
        dedos.append(curva(cv, 20))
    corpo_ = curva([cot, np.array((0.52 * l, 0.16, 0.92)), np.array((0.24 * l, 0.14, 0.26))], 20)
    dedos.append(corpo_)
    ossos.append(espinho(pulso, pulso + np.array((-0.10 * l, -0.22, 0.26)), 0.045, (-0.06 * l, -0.03, 0.05)))
    pn = []
    for i in range(4):
        a, b = dedos[i], dedos[i + 1]
        n = min(len(a), len(b))
        ta = np.linspace(0, 1, 46)
        A = np.stack([np.interp(ta, np.linspace(0, 1, len(a)), a[:, k]) for k in range(3)], 1)
        B = np.stack([np.interp(ta, np.linspace(0, 1, len(b)), b[:, k]) for k in range(3)], 1)
        u = np.linspace(0, 1, 30)
        P = A[:, None] * (1 - u)[None, :, None] + B[:, None] * u[None, :, None]
        arco = 4 * u * (1 - u)
        centro = (pulso + cot) / 2
        puxa = (arco[None, :] * (ta[:, None] ** 2.2) * 0.26)[..., None]
        P = P + (centro - P) * puxa
        P[..., 1] += (arco[None, :] * np.sin(ta * np.pi * 0.62)[:, None]) * 0.16
        pn.append(pano(P, np.broadcast_to(ta[:, None], (46, 30)), np.broadcast_to(arco[None], (46, 30))))
    return ossos, pn
oss, mem = [], []
for l in (-1, 1):
    a, b = asa(l)
    oss += a
    mem += b
objeto('ossos', junta([(v, f, {'comp': t['comp']}) for v, f, t in oss]), m_pele('#150c1a', '#3a2744', '#8a6c96', '#ff2a1a', 0.0))

def m_membrana():
    m = Material('membrana')
    pos = m.no('NewGeometry').outputs['Position']
    t, u = m.atributo('comp'), m.atributo('lado')
    n = m.barulho(3.4, 6, 0.65, 0.8)
    torto = m.no('VectorMath', {0: pos, 1: m.no('TexNoise', {'Vector': pos, 'Scale': 3.0, 'Detail': 4.0}).outputs[1]}, operation='ADD').outputs[0]
    vv = m.no('TexVoronoi', {'Vector': torto, 'Scale': 4.6}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    veia = m.conta('MULTIPLY', m.faixa(vv, 0.0, 0.05, 1.0, 0.0), m.faixa(n, 0.36, 0.62, 0.15, 1.0))
    c = m.mistura(m.faixa(n, 0.3, 0.7), cor('#150c19'), cor('#34182f'))
    c = m.mistura(m.conta('MULTIPLY', veia, 0.8), c, cor('#0c0610'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.55, 'Normal': m.relevo(m.conta('ADD', m.barulho(26, 6, 0.6), m.conta('MULTIPLY', veia, 0.8)), 0.4, 0.02)})
    tr = m.no('BsdfTranslucent', {'Color': m.mistura(m.faixa(n, 0.3, 0.7), cor('#4a0a1a'), cor('#8a2018'))})
    s1 = m.no('MixShader', {0: 0.20, 1: p.outputs[0], 2: tr.outputs[0]})
    e = m.no('Emission', {'Color': cor('#ff2a30'), 'Strength': m.conta('MULTIPLY', veia, m.faixa(t, 0.05, 0.9, 0.95, 0.10))})
    s2 = m.no('AddShader', {0: s1.outputs[0], 1: e.outputs[0]})
    # rasgos na beira e furos
    rasgo = m.conta('ADD', m.conta('MULTIPLY', m.barulho(5.5, 4, 0.55, 0.4), 0.55), m.conta('MULTIPLY', t, 0.62))
    furo = m.conta('GREATER_THAN', rasgo, 0.905)
    s3 = m.no('MixShader', {0: furo, 1: s2.outputs[0], 2: m.no('BsdfTransparent').outputs[0]})
    return m.liga(s3.outputs[0])
objeto('membrana', junta(mem), m_membrana())

# olhos: dois grandes rasgados e dois pares menores
for l in (-1, 1):
    bola_de_luz((0.165 * l, -0.715, 1.352), (0.066, 0.040, 0.024), m_luz('#ffc23a', 7), (0, 24 * l, 0))
    bola_de_luz((0.275 * l, -0.60, 1.425), (0.026, 0.020, 0.012), m_luz('#ff7a2a', 5), (0, 30 * l, 0))
    bola_de_luz((0.325 * l, -0.46, 1.375), (0.022, 0.020, 0.011), m_luz('#ff7a2a', 5), (0, 30 * l, 0))
luz('POINT', (0, -0.42, 0.86), (0, 0, 0), 12, '#ff4a1c', 0.06)

estudio(alvo=(0, 0, 0.9), chave=760, borda=900, enche=170, c_borda='#b06aff', c_borda2='#ff5a48')
fotografa(arg('saida', '/tmp/devorador.png'), int(arg('w', '980')), int(arg('h', '760')), (0, 0, 0.92), 3.35, int(arg('am', '40')), lado=float(arg('lado', '-9')), cima=float(arg('cima', '3')))
