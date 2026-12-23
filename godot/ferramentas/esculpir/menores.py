# Os monstros menores: python menores.py NOME
#   esfera    Sentinela Esférica: autômato redondo de um olho roxo e patas em garra
#   verme     Verme de Dentes: esverdeado, de boca aberta e dentes afiados
#   raiz      "as casas estavam cobertas por raízes negras"
#   eco       Eco Faminto: sussurra o seu nome
#   fragmento Fragmento Errante: cristal partido em volta de um núcleo aceso
#   soldado   Soldado de Pedra: quatro braços, quatro armas
#   servo     Servo do Primeiro: "corpos alongados, asas de cristal, olhos vazios"
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *


def raiz_rastejante():
    R = np.random.RandomState(4)
    V = Volume((-0.75, -0.75, 0.0), (0.75, 0.75, 1.55), fino)
    V.bola((0, 0.05, 0.80), (0.34, 0.30, 0.33), 0.05)
    V.bola((0, 0.05, 0.50), (0.24, 0.22, 0.24), 0.10)
    V.bola((0.0, -0.33, 0.86), (0.175, 0.24, 0.125), 0.04, tira=True)
    V.D += 0.020 * V.ruido(0.14, 3, 3)
    f = V.rocha(tam=0.13, placa=0.004, fenda=0.018, largura=0.020, semente=3, torce=0.12, faixa=0.12)
    by, bz, bx = V.eixos[1][None, :, None], V.eixos[2][None, None, :], V.eixos[0][:, None, None]
    d = np.sqrt((bx / 0.20) ** 2 + ((by + 0.26) / 0.22) ** 2 + ((bz - 0.86) / 0.16) ** 2)
    objeto('no', V.malha({'fenda': f, 'brasa': np.clip((1.10 - d) * 0.35, 0, 1).astype(F)}), m_pele('#0f090a', '#33211f', '#7d5c50', '#ff2414', 1.6, rug=(0.55, 0.8)))
    rs = []
    k_ = dict(sulco=0.26, treme=0.55, nos=0.20)
    # raízes trançadas por cima do nó, deixando o olho livre
    for k in range(13):
        a0, s_ = k * 2.399, 1 if k % 2 else -1
        pts = []
        for j in range(7):
            u = j / 6
            a = a0 + s_ * u * 2.7
            z = 0.42 + 0.76 * u
            r = 0.355 * math.sin(0.62 + 2.0 * u) + 0.02
            x, y = r * math.sin(a), 0.04 - r * math.cos(a)
            if y < -0.10 and abs(x) < 0.23 and abs(z - 0.86) < 0.18:      # contorna o olho
                z += 0.17 if z > 0.86 else -0.17
            pts.append((x, y, z))
        rs.append(raiz(pts, [0.060, 0.072, 0.055, 0.030], 10 + k, 5, n=10, m=20, **k_))
    # pernas, como uma mão que se arrasta
    for k, (a, L, h) in enumerate([(-84, 1.02, 0.42), (-60, 1.00, 0.30), (-34, 0.86, 0.18), (-9, 0.62, 0.05), (16, 0.66, 0.06), (40, 0.90, 0.20), (64, 1.02, 0.32), (88, 1.04, 0.44), (128, 0.8, 0.3), (-126, 0.8, 0.3)]):
        g = math.radians(a)
        dx, dy = math.sin(g), -math.cos(g)
        rs.append(raiz([(dx * 0.14, dy * 0.12, 0.50), (dx * 0.36, dy * 0.32, 0.46 + h * 0.8), (dx * L * 0.64, dy * L * 0.56, 0.36 + h * 0.5), (dx * L * 0.88, dy * L * 0.78, 0.13), (dx * L * 1.12, dy * L * 0.98, 0.0)], [0.092, 0.088, 0.066, 0.040, 0.004], k, 5, torce=6, n=18, **k_))
        for j in range(4):
            u = 0.34 + j * 0.17
            b = np.array((dx * L * u, dy * L * u * 0.92, max(0.10, 0.46 + h * 0.75 - j * 0.13)))
            q = np.array((R.uniform(-.13, .13), -0.05 + R.uniform(-.06, .02), -0.10))
            rs.append(raiz([b, b + q, b + q * 1.5 + (R.uniform(-.10, .10), -0.04, -0.12)], [0.026, 0.016, 0.002], 140 + k * 5 + j, 3, n=9, m=10, **k_))
    # galhos secos
    for k, (x, y, z, dx, dz) in enumerate([(-0.17, 0.04, 1.06, -0.32, 0.36), (0.12, 0.06, 1.10, 0.20, 0.44), (-0.03, 0.10, 1.12, -0.08, 0.36), (0.27, 0.04, 0.98, 0.42, 0.20), (-0.29, 0.04, 0.94, -0.44, 0.14)]):
        p = np.array((x, y, z))
        rs.append(raiz([p - (x * 0.4, 0, 0.18), p, p + (dx * 0.45, 0.02, dz * 0.55), p + (dx * 0.80 + R.uniform(-.06, .06), 0, dz)], [0.060, 0.046, 0.026, 0.002], 70 + k, 4, n=12, **k_))
        for j in range(2):
            q = p + (dx * (0.25 + j * 0.3), 0.02, dz * (0.32 + j * 0.3))
            w = R.uniform(-1, 1)
            rs.append(raiz([q, q + (w * 0.09, -0.04, 0.07), q + (w * 0.15, -0.05, 0.19)], [0.022, 0.013, 0.002], 190 + k * 3 + j, 3, n=9, m=10, **k_))
    objeto('raizes', junta(rs), m_casca('#120a0b', '#3b2723', '#9a7566'))
    bola_de_luz((0, -0.170, 0.86), (0.105, 0.075, 0.082), m_luz('#ff2c10', 3.2))
    bola_de_luz((0, -0.238, 0.86), (0.052, 0.02, 0.060), m_luz('#ffb040', 7))
    bola_de_luz((0, -0.256, 0.86), (0.014, 0.012, 0.056), m_luz('#0a0101', 1))
    luz('POINT', (0, -0.36, 0.86), (0, 0, 0), 3.5, '#ff3a1a', 0.05)
    estudio(alvo=(0, 0, 0.6), chave=620, borda=950, enche=130)
    return dict(centro=(0, 0, 0.74), altura_vista=2.10, lado=-10, cima=10, prop=1.12)


def esfera():
    # "pequeno autômato redondo de um olho roxo e patas em garra", da pintura da Cratera do Cisma
    V = Volume((-0.95, -0.85, 0.0), (0.95, 0.75, 1.70), fino)
    c = np.array((0, 0, 1.02))
    V.bola(c, 0.47, 0.0)
    # calotas e emendas da casca
    for z, r in ((0.30, 0.012), (-0.27, 0.012)):
        rr = math.sqrt(0.47 ** 2 - z * z)
        aa = np.linspace(0, 2 * np.pi, 33)
        for i in range(32):
            V.cone(c + (rr * math.cos(aa[i]), rr * math.sin(aa[i]), z), c + (rr * math.cos(aa[i + 1]), rr * math.sin(aa[i + 1]), z), r, r, 0.004, tira=True)
    for a in (55, 125, 235, 305, 0, 180):
        g = math.radians(a)
        p = [c + np.array((math.cos(g) * math.cos(b), math.sin(g) * math.cos(b), math.sin(b))) * 0.47 for b in np.linspace(-0.58, 0.66, 9)]
        for i in range(8):
            V.cone(p[i], p[i + 1], 0.010, 0.010, 0.004, tira=True)
    # aro do olho
    d = np.array((0.0, -1.0, 0.06)); d /= np.linalg.norm(d)
    u = np.array((1.0, 0, 0)); w = np.cross(u, d)
    o = c + d * 0.445
    aa = np.linspace(0, 2 * np.pi, 29)
    for i in range(28):
        q = lambda a: o + (u * math.cos(a) + w * math.sin(a)) * 0.215
        V.cone(q(aa[i]), q(aa[i + 1]), 0.050, 0.050, 0.015)
    V.bola(c + d * 0.50, 0.190, 0.01, tira=True)
    # tampa de cima, com antena quebrada, e juntas
    V.cone(c + (0, 0, 0.44), c + (0, 0, 0.53), 0.17, 0.13, 0.01)
    V.cone(c + (0.05, 0, 0.52), c + (0.10, 0.02, 0.68), 0.030, 0.018, 0.01)
    pernas = []
    for a, k in ((-32, 1.0), (32, 1.0), (-112, 0.92), (112, 0.92)):
        g = math.radians(a)
        dx, dy = math.sin(g), -math.cos(g)
        a0 = c + (dx * 0.36, dy * 0.36, -0.24)
        a1 = c + (dx * 0.74 * k, dy * 0.66 * k, -0.18)
        a2 = c + (dx * 0.86 * k, dy * 0.76 * k, -0.66)
        V.bola(a0, 0.105, 0.02); V.cone(a0, a1, 0.062, 0.056, 0.01); V.bola(a1, 0.088, 0.01)
        V.cone(a1, a2, 0.056, 0.048, 0.01); V.bola(a2, 0.068, 0.01)
        for j in (-1, 0, 1):
            f = np.array((dx * 0.10 - dy * 0.10 * j, dy * 0.10 + dx * 0.10 * j, -0.32))
            pernas.append(espinho(a2 + f * 0.05, a2 + f, 0.042, tuple(np.array((dx, dy, 0)) * 0.085), 10, 10))
    V.D += 0.004 * V.ruido(0.10, 3, 3)
    f = V.rocha(tam=0.24, placa=0.0, fenda=0.010, largura=0.009, semente=5, torce=0.10, faixa=0.08)
    m = Material('ferro')
    n1, n2, q = m.barulho(5, 7, 0.62, 0.5), m.barulho(26, 8, 0.7), m.quina()
    cc = m.mistura(m.faixa(n1, 0.32, 0.70), cor('#2f2c44'), cor('#656088'))
    cc = m.mistura(m.faixa(q, 0.505, 0.555), cc, cor('#bdb6dc'))
    cc = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), cc, cor('#060409'))
    p = m.no('BsdfPrincipled', {'Base Color': cc, 'Metallic': 0.45, 'Roughness': m.faixa(n2, 0.3, 0.7, 0.30, 0.55), 'Normal': m.relevo(n2, 0.30, 0.010)})
    e = m.no('Emission', {'Color': cor('#8f3cff'), 'Strength': m.conta('MULTIPLY', m.faixa(m.atributo('fenda'), 0.3, 0.95), m.faixa(m.barulho(2.6, 3, 0.5), 0.46, 0.60, 0, 2.6))})
    ferro = m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])
    objeto('casca', V.malha({'fenda': f}), ferro)
    objeto('garras', junta(pernas), m_osso('#1d1a2a', '#a49cc4'))
    # olho: globo escuro com íris em anéis
    m = Material('iris')
    pos = m.no('NewGeometry').outputs['Position']
    dv = m.no('VectorMath', {0: pos, 1: tuple(o + d * 0.02)}, operation='DISTANCE').outputs['Value']
    c1 = m.mistura(m.faixa(dv, 0.030, 0.105), cor('#f4e2ff'), cor('#a03cff'))
    c1 = m.mistura(m.faixa(dv, 0.10, 0.175), c1, cor('#220648'))
    anel = m.conta('SINE', m.conta('MULTIPLY', dv, 190.0))
    fz = m.conta('MULTIPLY', m.faixa(dv, 0.02, 0.17, 5.0, 0.35), m.faixa(anel, -1, 1, 0.55, 1.1))
    p = m.no('BsdfPrincipled', {'Base Color': cor('#0c0418'), 'Roughness': 0.06, 'Coat Weight': 1.0, 'Emission Color': c1})
    m.t.links.new(fz, p.inputs['Emission Strength'])
    bola_de_luz(c + d * 0.275, 0.205, m.liga(p.outputs[0]))
    luz('POINT', tuple(c + d * 0.72), (0, 0, 0), 2.0, '#a050ff', 0.05)
    estudio(alvo=(0, 0, 0.9), chave=640, borda=1050, enche=200, mundo='#4a3f70', f_mundo=0.6)
    return dict(centro=(0, 0, 0.82), altura_vista=2.14, lado=-17, cima=9, prop=1.02)


def verme():
    # "vermes esverdeados de boca aberta e dentes afiados", cercando o Kravenox na pintura
    R = np.random.RandomState(8)
    V = Volume((-1.15, -0.75, 0.0), (0.95, 0.75, 1.62), fino)
    V.tubo([(-1.02, 0.18, 0.10), (-0.80, 0.14, 0.16), (-0.52, 0.06, 0.34), (-0.26, 0.0, 0.62), (-0.02, 0.0, 0.84)], [0.05, 0.16, 0.27, 0.36, 0.44], 0.05, 10)
    # cabeça: duas mandíbulas enormes abertas para a direita
    V.bola((0.10, 0, 0.98), (0.48, 0.44, 0.46), 0.08)
    V.bola((0.34, 0, 1.20), (0.44, 0.40, 0.24), 0.06, giro=np.array(Matrix.Rotation(math.radians(-22), 3, 'Y')))
    V.bola((0.36, 0, 0.62), (0.42, 0.37, 0.17), 0.06, giro=np.array(Matrix.Rotation(math.radians(24), 3, 'Y')))
    V.bola((0.62, 0, 0.92), (0.52, 0.335, 0.235), 0.03, tira=True, giro=np.array(Matrix.Rotation(math.radians(2), 3, 'Y')))
    V.bola((0.16, 0, 0.92), (0.30, 0.22, 0.17), 0.03, tira=True)
    for l in (-1, 1):
        V.bola((0.36, 0.335 * l, 1.255), (0.125, 0.105, 0.105), 0.04)
        V.cone((0.22, 0.36 * l, 1.385), (0.52, 0.33 * l, 1.330), 0.050, 0.040, 0.03)
        V.bola((0.385, 0.425 * l, 1.255), 0.082, 0.012, tira=True)
    esp = curva([(-1.02, 0.18, 0.10), (-0.80, 0.14, 0.16), (-0.52, 0.06, 0.34), (-0.26, 0.0, 0.62)], 8)
    for i in range(2, len(esp) - 1, 3):      # gomos
        t = esp[i + 1] - esp[i - 1]; t /= np.linalg.norm(t)
        v_ = np.array((-t[2], 0, t[0])); r = np.interp(i / (len(esp) - 1), [0, 0.33, 0.66, 1], [0.05, 0.16, 0.27, 0.36])
        aa = np.linspace(0, 2 * np.pi, 17)
        for k in range(16):
            p_ = lambda a: esp[i] + (v_ * math.cos(a) + np.array((0, 1, 0)) * math.sin(a)) * r
            V.cone(p_(aa[k]), p_(aa[k + 1]), 0.035, 0.035, 0.03)
    V.D += 0.014 * V.ruido(0.16, 3, 3)
    f = V.rocha(tam=0.15, placa=0.004, fenda=0.012, largura=0.014, semente=3, torce=0.06, faixa=0.10)
    bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
    dd = np.sqrt(((bx - 0.52) / 0.56) ** 2 + (by / 0.33) ** 2 + ((bz - 0.92) / 0.235) ** 2)
    m = Material('verme')
    n1, n2, q = m.barulho(4.2, 7, 0.62, 0.6), m.barulho(24, 8, 0.7), m.quina()
    cc = m.mistura(m.faixa(n1, 0.32, 0.70), cor('#2f3a22'), cor('#6d7a3e'))
    cc = m.mistura(m.faixa(n2, 0.52, 0.80, 0, 0.5), cc, cor('#a3a862'))
    cc = m.mistura(m.faixa(q, 0.505, 0.57), cc, cor('#b9b878'))
    cc = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), cc, cor('#0c0f08'))
    br = m.atributo('brasa')
    cc = m.mistura(m.faixa(br, 0.05, 0.55), cc, cor('#4a0f16'))
    pos = m.no('NewGeometry').outputs['Position']
    vd = m.no('TexVoronoi', {'Vector': pos, 'Scale': 19.0, 'Randomness': 0.8}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    p = m.no('BsdfPrincipled', {'Base Color': cc, 'Roughness': m.faixa(n2, 0.3, 0.7, 0.26, 0.50), 'Coat Weight': 0.3, 'Subsurface Weight': 0.08, 'Normal': m.no('Bump', {'Height': m.faixa(vd, 0, 0.15), 'Strength': 0.45, 'Distance': 0.014, 'Normal': m.relevo(n2, 0.35, 0.012)}).outputs[0]})
    e = m.no('Emission', {'Color': cor('#c01820'), 'Strength': m.faixa(br, 0.45, 1.0, 0.0, 0.7)})
    objeto('corpo', V.malha({'fenda': f, 'brasa': np.clip((1.10 - dd) * 1.6, 0, 1).astype(F)}), m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0]))
    dt = []
    for fila, (rx, ry, L, gr) in enumerate(((0.44, 0.325, 0.215, 0.034), (0.34, 0.245, 0.120, 0.022))):
        N = 15 - fila * 3
        for i in range(N):
            a = math.radians(-104 + 208 * i / (N - 1))
            x, y = 0.34 + rx * math.cos(a), ry * math.sin(a)
            s_ = R.uniform(0.72, 1.18) * (1.35 if i in (4, N - 5) and fila == 0 else 1.0)
            zt = 1.105 + 0.10 * math.cos(a) * 0.9
            dt.append(espinho((x, y, zt), (x - 0.03, y * 0.93, zt - L * s_), gr, (0.05 * math.cos(a), 0.03 * math.sin(a), 0), 10, 8))
            zb = 0.715 - 0.13 * math.cos(a) * 0.9
            s_ = R.uniform(0.72, 1.12) * (1.25 if i in (3, N - 4) and fila == 0 else 1.0)
            dt.append(espinho((x, y * 0.96, zb), (x - 0.03, y * 0.90, zb + L * 0.9 * s_), gr * 0.95, (0.05 * math.cos(a), 0.03 * math.sin(a), 0), 10, 8))
    objeto('dentes', junta(dt), m_osso('#4a3a1c', '#f0e6c4'))
    for l in (-1, 1):
        m = Material('olho')
        pos = m.no('NewGeometry').outputs['Position']
        dv = m.no('VectorMath', {0: pos, 1: (0.395, 0.465 * l, 1.258)}, operation='DISTANCE').outputs['Value']
        c1 = m.mistura(m.faixa(dv, 0.012, 0.050), cor('#ffd060'), cor('#ff3a10'))
        c1 = m.mistura(m.faixa(dv, 0.045, 0.078), c1, cor('#3a0404'))
        p = m.no('BsdfPrincipled', {'Base Color': cor('#1a0303'), 'Roughness': 0.05, 'Coat Weight': 1.0, 'Emission Color': c1})
        m.t.links.new(m.faixa(dv, 0.02, 0.080, 2.4, 0.25), p.inputs['Emission Strength'])
        bola_de_luz((0.388, 0.385 * l, 1.250), 0.066, m.liga(p.outputs[0]))
        bola_de_luz((0.400, 0.444 * l, 1.252), (0.0085, 0.010, 0.036), m_luz('#0a0000', 1))
    es = []
    for i, (x, z) in enumerate(((0.08, 1.42), (-0.10, 1.33), (-0.26, 1.18), (-0.40, 1.00), (-0.55, 0.80), (-0.70, 0.60))):
        es.append(espinho((x, 0, z - 0.03), (x - 0.13, 0, z + 0.17 - i * 0.012), 0.050 - i * 0.004, (0.03, 0, 0.03), 8, 8))
    objeto('espinhos', junta(es), m_osso('#2a2c18', '#c9c48e'))
    luz('POINT', (0.72, -0.15, 0.92), (0, 0, 0), 2.6, '#ff4a30', 0.05)
    estudio(alvo=(0, 0, 0.8), chave=620, borda=900, enche=160)
    return dict(centro=(-0.08, 0, 0.80), altura_vista=1.86, lado=34, cima=6, prop=1.16)


def eco():
    R = np.random.RandomState(2)
    V = Volume((-0.42, -0.62, 0.95), (0.42, 0.36, 1.95), min(fino, 0.009))
    # caveira de quem grita, comprida
    V.bola((0, -0.16, 1.58), (0.20, 0.21, 0.23), 0.05)
    V.cone((0, -0.24, 1.46), (0, -0.30, 1.14), 0.145, 0.085, 0.06)
    for l in (-1, 1):
        V.cone((0.03 * l, -0.355, 1.640), (0.150 * l, -0.275, 1.685), 0.030, 0.034, 0.04)
        V.cone((0.165 * l, -0.24, 1.50), (0.095 * l, -0.33, 1.24), 0.042, 0.028, 0.03)
        V.bola((0.088 * l, -0.355, 1.57), (0.068, 0.12, 0.060), 0.015, tira=True, giro=np.array(Matrix.Rotation(math.radians(-14 * l), 3, 'Y')))
    V.bola((0, -0.375, 1.475), (0.020, 0.06, 0.034), 0.01, tira=True)
    V.bola((0, -0.36, 1.265), (0.084, 0.19, 0.150), 0.015, tira=True)
    V.D += 0.007 * V.ruido(0.10, 3, 3)
    f = V.rocha(tam=0.16, placa=0.0, fenda=0.006, largura=0.007, semente=5, torce=0.06, faixa=0.06)
    bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
    b = np.full(V.n, 0.0, F)
    for c, r in (((0.088, -0.30, 1.57), (0.072, 0.16, 0.066)), ((-0.088, -0.30, 1.57), (0.072, 0.16, 0.066)), ((0, -0.30, 1.265), (0.092, 0.22, 0.158))):
        d = np.sqrt(((bx - c[0]) / r[0]) ** 2 + ((by - c[1]) / r[1]) ** 2 + ((bz - c[2]) / r[2]) ** 2)
        b = np.maximum(b, np.clip(1.30 - d, 0, 1) / 0.6)
    m = Material('caveira')
    n = m.barulho(9, 7, 0.65)
    c = m.mistura(m.faixa(n, 0.3, 0.72), cor('#6f6684'), cor('#b9aecb'))
    c = m.mistura(m.faixa(m.quina(), 0.40, 0.49, 1, 0), c, cor('#2a1c3c'))
    c = m.mistura(m.faixa(m.atributo('fenda'), 0.2, 0.7), c, cor('#120a1e'))
    c = m.mistura(m.faixa(m.atributo('brasa'), 0.10, 0.55), c, cor('#050206'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.5, 'Normal': m.relevo(m.barulho(40, 6, 0.6), 0.3, 0.008)})
    br = m.atributo('brasa')
    e = m.no('Emission', {'Color': m.mistura(m.faixa(br, 0.0, 0.7), cor('#ff3a0c'), cor('#ff7a2a')), 'Strength': m.faixa(br, 1.2, 2.1, 0.0, 0.30)})
    objeto('caveira', V.malha({'fenda': f, 'brasa': b.astype(F)}), m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0]))
    for l in (-1, 1):
        bola_de_luz((0.087 * l, -0.290, 1.566), (0.030, 0.018, 0.022), m_luz('#ff7a1c', 7))
        bola_de_luz((0.087 * l, -0.302, 1.566), (0.012, 0.010, 0.010), m_luz('#fff0c0', 12))
    dt = []
    for i in range(9):
        a = math.radians(-78 + 156 * i / 8)
        x = 0.080 * math.sin(a)
        dt.append(espinho((x, -0.355 + 0.02 * abs(math.sin(a)), 1.265 + 0.140 * math.cos(a * 0.9)), (x * 0.92, -0.365, 1.265 + 0.140 * math.cos(a * 0.9) - R.uniform(0.045, 0.080)), 0.0125, m=8, n=6))
        if 0 < i < 8:
            dt.append(espinho((x * 0.9, -0.350, 1.265 - 0.135 * math.cos(a * 0.9)), (x * 0.85, -0.360, 1.265 - 0.135 * math.cos(a * 0.9) + R.uniform(0.040, 0.070)), 0.0115, m=8, n=6))
    objeto('dentes', junta(dt), m_osso('#5a4a58', '#efe4d8'))
    # mortalha: capuz e panos que se desfazem
    def pano_eco(raio, z0, z1, abre, sem, ks, prega, franja, n=170, mm=190):
        v, a = np.linspace(0, 1, n), np.radians(np.linspace(abre, 360 - abre, mm))
        P = np.zeros((n, mm, 3), F)
        ph = np.random.RandomState(sem).uniform(0, 6.28, 4)
        fr = 0.5 + 0.5 * np.sin(a * 7 + ph[0]) * np.sin(a * 4.3 + ph[1])
        for i, t in enumerate(v):
            rx, ry, cx, cy = raio(t)
            am = prega * (0.10 + t ** 1.2)
            g = 1 + am * np.sin(ks * a + ph[2] + 2 * np.sin(t * 3)) + am * 0.5 * np.sin(ks * 2.1 * a + ph[1] + t * 5)
            P[i, :, 0] = np.sin(a) * rx * g + cx
            P[i, :, 1] = -np.cos(a) * ry * g + cy
            P[i, :, 2] = z0 + (z1 - z0) * t - franja * fr * t ** 2.5
        return pano(P, np.broadcast_to(v[:, None], (n, mm)), np.broadcast_to(np.abs(np.cos(a / 2))[None], (n, mm)))
    def rc(t):
        k = np.interp(t, [0, 0.012, 0.03, 0.06, 0.10, 0.16, 0.25, 0.45, 0.75, 1], [0.0, 0.10, 0.165, 0.225, 0.258, 0.272, 0.27, 0.36, 0.45, 0.56])
        return k, k * np.interp(t, [0, 0.25, 0.5, 1], [1.05, 1.0, 0.75, 0.7]), 0.10 * t * t, -0.10 + 0.12 * t
    def m_mortalha(c0, c1, corta):
        m = Material('mortalha')
        t = m.atributo('comp')
        n = m.barulho(5, 7, 0.65, 0.8)
        c = m.mistura(m.faixa(n, 0.3, 0.7), cor(c0), cor(c1))
        p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.8, 'Sheen Weight': 0.7, 'Sheen Tint': cor('#b9a0ff'), 'Normal': m.relevo(m.barulho(30, 6, 0.65), 0.35, 0.012)})
        tr_ = m.no('BsdfTranslucent', {'Color': cor('#6a5a98')})
        s = m.no('MixShader', {0: 0.18, 1: p.outputs[0], 2: tr_.outputs[0]})
        e = m.no('Emission', {'Color': cor('#7a4cff'), 'Strength': m.faixa(t, 0.45, 1.0, 0.0, 0.45)})
        s = m.no('AddShader', {0: s.outputs[0], 1: e.outputs[0]})
        r = m.conta('ADD', m.conta('MULTIPLY', m.barulho(6.0, 5, 0.6, 0.8), 0.62), m.conta('MULTIPLY', t, 0.62))
        return m.liga(m.no('MixShader', {0: m.faixa(r, corta, corta + 0.12, 0, 1), 1: s.outputs[0], 2: m.no('BsdfTransparent').outputs[0]}).outputs[0])
    objeto('mortalha', pano_eco(rc, 1.92, 0.18, 38, 3, 9, 0.12, 0.34), m_mortalha('#2c2638', '#6e6484', 0.78))
    def rb(t):
        k = np.interp(t, [0, 0.1, 0.5, 1], [0.10, 0.24, 0.30, 0.40])
        return k, k * 0.7, 0.12 * t * t, -0.02 + 0.08 * t
    objeto('dentro', pano_eco(rb, 1.30, 0.10, 0, 8, 7, 0.14, 0.40), m_mortalha('#0d0a14', '#241c36', 0.74))
    # braços finos, esticados na direção de quem ele quer
    A = Volume((-0.85, -0.95, 0.55), (0.85, 0.2, 1.35), min(fino, 0.009))
    g = []
    for l, (o, c, p) in {-1: ((-0.28, -0.05, 1.20), (-0.55, -0.20, 0.98), (-0.52, -0.58, 1.12)), 1: ((0.28, -0.05, 1.20), (0.60, -0.18, 1.02), (0.62, -0.58, 0.96))}.items():
        A.cone(o, c, 0.060, 0.040, 0.03); A.cone(c, p, 0.043, 0.032, 0.03)
        p = np.array(p); A.bola(p + (0, -0.05, 0.01), (0.060, 0.062, 0.036), 0.03)
        for i, a in enumerate((-0.9, -0.35, 0.25, 0.8)):
            b = p + (a * 0.055, -0.09, 0.01); m1 = b + (a * 0.06, -0.09, 0.055 * (1 if l < 0 else 0.5)); m2 = m1 + (a * 0.02, -0.08, -0.055)
            A.cone(b, m1, 0.019, 0.016, 0.012); A.cone(m1, m2, 0.016, 0.012, 0.008)
            g.append(espinho(m2, m2 + (a * 0.01, -0.05, -0.075), 0.015))
    A.D += 0.004 * A.ruido(0.07, 3, 2)
    z = np.zeros_like(A.D)
    objeto('bracos', A.malha({'fenda': z, 'brasa': z}), m_pele('#4a3f66', '#8d80aa', '#c9bce0', rug=(0.5, 0.75)))
    objeto('garras', junta(g), m_osso('#4a3a5c', '#efe6f8'))
    estudio(alvo=(0, 0, 1.0), chave=560, borda=700, enche=150)
    return dict(centro=(0.05, 0, 0.98), altura_vista=2.12, lado=-14, cima=4, prop=0.92)


def fragmento():
    R = np.random.RandomState(16)
    grandes, pequenos = [], []
    ouro = math.pi * (3 - math.sqrt(5))
    N = 17
    for i in range(N):
        y = 1 - 2 * (i + 0.5) / N
        r = math.sqrt(1 - y * y)
        d = np.array((math.cos(ouro * i) * r, math.sin(ouro * i) * r * 0.75, y)) + R.uniform(-.16, .16, 3)
        d /= np.linalg.norm(d)
        frente = d[1] < -0.50
        L = (R.uniform(0.66, 0.86) if i % 4 == 0 else R.uniform(0.30, 0.56)) * (0.45 if frente else 1.0)
        a = 0.20 if frente else R.uniform(0.10, 0.17)
        g = R.uniform(0.070, 0.115) * (1.25 if i % 4 == 0 else 1.0)
        grandes.append(cristal(d * a, d * (a + L), g, 6, i, 0.72, 0.55))
        for k in range(2):      # lascas coladas na base
            e = d + R.uniform(-.45, .45, 3); e /= np.linalg.norm(e)
            grandes.append(cristal(e * 0.12, e * (0.12 + L * R.uniform(0.35, 0.55)), g * 0.55, 5, 90 + i * 2 + k, 0.7, 0.6))
    for i in range(18):
        d = R.normal(0, 1, 3); d /= np.linalg.norm(d)
        p = d * R.uniform(0.66, 0.98) * np.array((1, 0.5, 1))
        k = R.normal(0, 1, 3); k /= np.linalg.norm(k)
        L = R.uniform(0.05, 0.13)
        pequenos.append(cristal(p - k * L / 2, p + k * L / 2, L * 0.27, 5, 50 + i, 0.6, 0.35))
    m = Material('gelo')
    t = m.atributo('comp')
    pos = m.no('NewGeometry').outputs['Position']
    dist = m.no('VectorMath', {0: pos}, operation='LENGTH').outputs['Value']
    fr = m.no('LayerWeight', {'Blend': 0.30}).outputs['Facing']
    c = m.mistura(m.faixa(dist, 0.18, 0.85), cor('#5ff4e4'), cor('#0b4a5c'))
    p = m.no('BsdfPrincipled', {'Base Color': m.mistura(m.faixa(m.barulho(5, 5, 0.6), 0.35, 0.7), cor('#0a3c4a'), cor('#1f8c94')), 'Roughness': 0.09, 'IOR': 1.7, 'Coat Weight': 1.0, 'Coat Roughness': 0.03, 'Transmission Weight': 0.15, 'Emission Color': c})
    m.t.links.new(m.conta('ADD', m.faixa(dist, 0.16, 0.60, 0.85, 0.03), m.conta('MULTIPLY', fr, 0.35)), p.inputs['Emission Strength'])
    mat = m.liga(p.outputs[0])
    objeto('cristais', junta(grandes), mat, liso=False)
    objeto('lascas', junta(pequenos), m_cristal('#0a4a54', '#5fe0d6', 0.5, 0.4, 0.2, 0.2), liso=False)
    gm = junta([cristal((0, 0, 0), np.array(d) * 0.235, 0.15, 6, 7 + k, 0.45, 0.8) for k, d in enumerate([(0, 0, 1), (0, 0, -1), (1, -.2, 0), (-1, -.2, 0), (.5, -.9, .3), (-.5, -.9, -.2)])])
    m = Material('nucleo')
    fr = m.no('LayerWeight', {'Blend': 0.5}).outputs['Facing']
    objeto('nucleo', gm, m.liga(m.no('Emission', {'Color': m.mistura(fr, cor('#eafffb'), cor('#2fd8cc')), 'Strength': 1.5}).outputs[0]), liso=False)
    luz('POINT', (0, -0.50, 0), (0, 0, 0), 7, '#5af0e0', 0.12)
    estudio(alvo=(0, 0, 0), chave=700, borda=900, enche=120, c_borda='#7ad8ff', c_borda2='#8a5cff')
    return dict(centro=(0, 0, 0), altura_vista=2.10, lado=0, cima=0, prop=1.0)


def soldado():
    R = np.random.RandomState(9)
    V = Volume((-1.15, -0.75, 0.0), (1.15, 0.5, 2.2), fino)
    gy = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Y'))
    gx = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'X'))
    for l in (-1, 1):
        V.viga((0.19 * l, 0.0, 0.80), (0.235 * l, -0.02, 0.48), 0.135, 0.150, 0.04, 0.015)
        V.viga((0.235 * l, -0.01, 0.46), (0.25 * l, 0.02, 0.10), 0.140, 0.150, 0.04, 0.008)
        V.caixa((0.235 * l, -0.150, 0.47), (0.095, 0.060, 0.105), 0.03, 0.006, gy(45))
        V.caixa((0.26 * l, -0.085, 0.075), (0.155, 0.240, 0.080), 0.035, 0.008)
        V.caixa((0.215 * l, -0.135, 0.775), (0.125, 0.045, 0.165), 0.02, 0.006, gy(-9 * l))
    V.caixa((0, 0, 0.90), (0.27, 0.19, 0.075), 0.03, 0.01)
    V.caixa((0, -0.185, 0.74), (0.085, 0.040, 0.215), 0.02, 0.005)
    V.caixa((0, 0, 1.06), (0.225, 0.155, 0.13), 0.04, 0.02)
    V.caixa((0, 0.01, 1.36), (0.42, 0.225, 0.22), 0.08, 0.02)
    for l in (-1, 1):
        V.caixa((0.185 * l, -0.195, 1.41), (0.180, 0.070, 0.140), 0.035, 0.006, gx(-8) @ gy(7 * l))
        V.caixa((0.105 * l, -0.160, 1.17), (0.085, 0.050, 0.065), 0.02, 0.005)
        V.caixa((0.105 * l, -0.150, 1.03), (0.080, 0.045, 0.055), 0.02, 0.005)
    # elmo quadrado com crista
    V.caixa((0, 0.02, 1.60), (0.13, 0.13, 0.08), 0.03, 0.02)
    V.caixa((0, -0.05, 1.79), (0.158, 0.175, 0.170), 0.055, 0.01)
    V.caixa((0, -0.195, 1.70), (0.085, 0.060, 0.120), 0.025, 0.008, gx(8))
    V.caixa((0, -0.02, 1.99), (0.030, 0.200, 0.085), 0.015, 0.006, gx(-6))
    V.caixa((0, -0.235, 1.815), (0.128, 0.075, 0.021), 0.006, 0.004, tira=True)
    V.caixa((0, -0.250, 1.735), (0.017, 0.080, 0.090), 0.006, 0.004, tira=True)
    maos = []
    for l in (-1, 1):
        V.caixa((0.57 * l, 0.0, 1.59), (0.205, 0.225, 0.095), 0.04, 0.006, gy(20 * l))
        V.caixa((0.62 * l, 0.0, 1.48), (0.170, 0.200, 0.080), 0.035, 0.006, gy(30 * l))
        for (o, c, p) in (((0.56 * l, 0.0, 1.50), (0.85 * l, -0.06, 1.60), (0.90 * l, -0.26, 1.92)), ((0.38 * l, -0.02, 1.22), (0.72 * l, -0.12, 1.02), (0.76 * l, -0.44, 0.98))):
            V.viga(o, c, 0.095, 0.100, 0.035, 0.012, 0.03)
            V.viga(c, p, 0.108, 0.112, 0.035, 0.008, 0.02)
            p = np.array(p, F)
            V.caixa((p[0], p[1] - 0.03, p[2] + 0.05), (0.082, 0.090, 0.080), 0.03, 0.01)
            maos.append((l, p + (0, -0.04, 0.05)))
    V.D += 0.007 * V.ruido(0.09, 3, 3)
    f = V.rocha(tam=0.26, placa=0.006, fenda=0.020, largura=0.014, semente=8, torce=0.09, faixa=0.2)
    bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
    vis = np.minimum(np.sqrt((bx / 0.14) ** 2 + ((by + 0.20) / 0.075) ** 2 + ((bz - 1.815) / 0.034) ** 2), np.sqrt((bx / 0.028) ** 2 + ((by + 0.21) / 0.085) ** 2 + ((bz - 1.735) / 0.105) ** 2))
    nuc = np.sqrt((bx / 0.24) ** 2 + ((by + 0.22) / 0.2) ** 2 + ((bz - 1.36) / 0.24) ** 2)
    m = Material('pedra')
    n1, n2, q = m.barulho(4, 8, 0.65, 0.4), m.barulho(20, 8, 0.7), m.quina()
    c = m.mistura(m.faixa(n1, 0.35, 0.68), cor('#4b4a50'), cor('#8b8790'))
    c = m.mistura(m.faixa(n2, 0.5, 0.78, 0, 0.5), c, cor('#aea8ae'))
    c = m.mistura(m.faixa(q, 0.505, 0.57), c, cor('#d2ccd4'))
    c = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), c, cor('#120d0a'))
    c = m.mistura(m.conta('MULTIPLY', m.faixa(m.barulho(2.6, 5, 0.6), 0.54, 0.64), 0.6), c, cor('#2f3a26'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.82, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80, 4, 0.6), 0.4)), 0.5, 0.015)})
    br, fd, nu = m.atributo('brasa'), m.atributo('fenda'), m.atributo('nucleo')
    e = m.no('Emission', {'Color': cor('#ff9a2c'), 'Strength': m.conta('ADD', m.conta('MULTIPLY', br, 4.5), m.conta('MULTIPLY', m.conta('MULTIPLY', nu, m.faixa(fd, 0.35, 0.9)), 4.5))})
    objeto('corpo', V.malha({'fenda': f, 'brasa': np.clip((1.12 - vis) * 3, 0, 1).astype(F), 'nucleo': np.clip(1.2 - nuc, 0, 1).astype(F)}), m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0]))
    # quatro armas diferentes: espada, machado, maça e lança
    aco, cabo = [], []
    def lamina(a, b, larg, esp, ponta=0.18, aberta=1.0):
        a, b = np.array(a, F), np.array(b, F)
        ax = (b - a) / np.linalg.norm(b - a)
        la = np.cross(ax, (0, 1, 0)); la /= np.linalg.norm(la)
        fr = np.cross(ax, la)
        L = np.linalg.norm(b - a)
        P = []
        for t, w in ((0, 0.85), (0.5, aberta), (1 - ponta, 0.86), (1.0, 0.02)):
            o = a + ax * L * t
            P.append([o + la * larg * w, o + fr * esp * w, o - la * larg * w, o - fr * esp * w])
        return pano(np.array(P, F), fecha=True)
    for l, p in maos:
        cima_ = p[2] > 1.5
        if l < 0 and cima_:     # espada larga
            d = np.array((-0.20, -0.10, 0.92)); d /= np.linalg.norm(d)
            cabo.append(raiz([p - d * 0.14, p + d * 0.14], [0.028, 0.028], 1, 3, 0.03, 0, 0)); cabo.append(raiz([p + d * 0.13 + (-0.16, 0, -0.03), p + d * 0.13 + (0.16, 0, 0.03)], [0.030, 0.030], 2, 3, 0.03, 0, 0))
            aco.append(lamina(p + d * 0.14, p + d * 0.86, 0.095, 0.022))
        elif cima_:              # machado
            d = np.array((0.22, -0.08, 0.95)); d /= np.linalg.norm(d)
            cabo.append(raiz([p - d * 0.24, p + d * 0.52], [0.028, 0.026], 3, 3, 0.03, 0, 0))
            o = p + d * 0.42; s_ = np.array((d[2], 0, -d[0]))
            for sg, k in ((1, 1.0), (-1, 0.72)):
                a_ = np.linspace(-0.95, 0.95, 14)
                P = np.stack([np.stack([o + s_ * sg * (r * math.cos(x)) * k + d * (r * math.sin(x)) * (0.55 + 0.45 * (r > 0.1)) * k + np.array((0, e_, 0)) for x in a_]) for r, e_ in ((0.03, -0.034), (0.20, -0.024), (0.33, 0.0), (0.20, 0.024), (0.03, 0.034))])
                aco.append(pano(P.astype(F)))
        elif l < 0:              # maça de espinhos
            d = np.array((-0.55, -0.30, -0.55)); d /= np.linalg.norm(d)
            cabo.append(raiz([p - d * 0.16, p + d * 0.34], [0.028, 0.026], 4, 3, 0.03, 0, 0))
            o = p + d * 0.42
            for i in range(16):
                y = 1 - 2 * (i + 0.5) / 16; r = math.sqrt(1 - y * y); g = np.array((math.cos(2.4 * i) * r, math.sin(2.4 * i) * r, y))
                aco.append(espinho(o + g * 0.07, o + g * 0.19, 0.034, m=5, n=4))
            esf = [np.array((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b in np.linspace(0.01, math.pi - 0.01, 14) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
            aco.append(pano((np.array(esf) * 0.105 + o).reshape(14, 20, 3).astype(F), fecha=True))
        else:                    # lança
            d = np.array((0.42, -0.25, 0.42)); d /= np.linalg.norm(d)
            cabo.append(raiz([p - d * 0.62, p + d * 0.45], [0.024, 0.024], 5, 3, 0.03, 0, 0))
            aco.append(lamina(p + d * 0.44, p + d * 0.80, 0.066, 0.020, 0.55, 1.15))
    m = Material('aco')
    n = m.barulho(14, 6, 0.65, 0.4)
    c = m.mistura(m.faixa(n, 0.35, 0.7), cor('#5c5f6c'), cor('#b8bccb'))
    objeto('armas', junta([(v, f, {'comp': np.zeros(len(v))}) for v, f, _ in aco]), m.liga(m.no('BsdfPrincipled', {'Base Color': c, 'Metallic': 0.85, 'Roughness': m.faixa(n, 0.3, 0.7, 0.28, 0.55), 'Normal': m.relevo(m.barulho(46, 6, 0.6), 0.25, 0.006)}).outputs[0]), liso=False)
    objeto('cabos', junta(cabo), m_casca('#1a0f0a', '#4a3020', '#8a6242'))
    estudio(alvo=(0, 0, 1.1), chave=560, borda=900, enche=130)
    return dict(centro=(0, 0, 1.33), altura_vista=3.02, lado=-14, cima=5, prop=0.98)


def servo():
    R = np.random.RandomState(7)
    # corpo comprido de lado, cabeça à direita
    esp = [(-1.32, 0.10, 0.34), (-1.02, 0.02, 0.20), (-0.68, 0.0, 0.34), (-0.34, 0.0, 0.62), (0.02, 0.0, 0.78), (0.38, 0.0, 0.80), (0.66, 0.0, 0.92), (0.86, 0.0, 1.10)]
    V = Volume((-1.45, -0.42, 0.0), (1.55, 0.42, 1.55), fino)
    V.tubo(esp, [0.012, 0.050, 0.088, 0.128, 0.158, 0.140, 0.108, 0.098], 0.04, 10)
    # cabeça afilada, de osso
    V.bola((0.96, 0, 1.17), (0.155, 0.112, 0.105), 0.05, giro=np.array(Matrix.Rotation(math.radians(14), 3, 'Y')))
    V.cone((1.00, 0, 1.15), (1.34, 0, 1.00), 0.080, 0.026, 0.05)
    V.cone((0.96, 0, 1.06), (1.22, 0, 0.90), 0.052, 0.016, 0.03)
    for l in (-1, 1):
        V.cone((0.86, 0.075 * l, 1.24), (1.10, 0.055 * l, 1.20), 0.026, 0.020, 0.02)
        V.bola((1.00, 0.105 * l, 1.155), (0.052, 0.045, 0.034), 0.01, tira=True, giro=np.array(Matrix.Rotation(math.radians(18), 3, 'Y')))
    c = curva(esp, 10)
    # anéis do corpo
    for i in range(12, len(c) - 8, 3):
        t = c[i + 1] - c[i - 1]; t /= np.linalg.norm(t)
        r = np.interp(i / (len(c) - 1), np.linspace(0, 1, 8), [0.012, 0.050, 0.088, 0.128, 0.158, 0.140, 0.108, 0.098])
        aa = np.linspace(0, 2 * np.pi, 12)
        u = np.array((-t[2], 0, t[0]))
        for j in range(11):
            f_ = lambda a: c[i] + (u * math.cos(a) + np.array((0, 1, 0)) * math.sin(a)) * r * 0.97
            V.cone(f_(aa[j]), f_(aa[j + 1]), 0.020, 0.020, 0.018)
    V.D += 0.006 * V.ruido(0.10, 3, 3)
    fd = V.rocha(tam=0.12, placa=0.002, fenda=0.008, largura=0.010, semente=8, torce=0.05, faixa=0.08)
    objeto('corpo', V.malha({'fenda': fd, 'brasa': np.zeros_like(V.D)}), m_pele('#232a44', '#5d6a90', '#c3cfec', '#6fc8ff', 0.5, rug=(0.35, 0.6), escama=22.0))
    # asas de cristal: lâminas facetadas, quatro
    lam = []
    for l, base, pontas, larg in ((-1, (0.16, -0.10, 0.90), [(-0.86, -0.42, 1.98), (-0.50, -0.46, 2.12), (-0.08, -0.46, 2.12)], 0.15), (1, (0.16, 0.10, 0.90), [(-0.34, 0.52, 2.10), (0.10, 0.52, 2.20), (0.48, 0.50, 2.06)], 0.14), (-1, (-0.14, -0.10, 0.78), [(-1.12, -0.36, 1.40), (-1.10, -0.40, 1.68)], 0.10)):
        base = np.array(base, F)
        for k, p in enumerate(pontas):
            p = np.array(p, F)
            ax = p - base; L = np.linalg.norm(ax); ax /= L
            la = np.cross(ax, (0.0, 1.0, 0.15)); la /= np.linalg.norm(la)
            fr = np.cross(ax, la)
            P, T = [], []
            for t, w in ((0.0, 0.10), (0.22, 0.52), (0.50, 1.0), (0.76, 0.80), (0.92, 0.36), (1.0, 0.01)):
                o = base + ax * L * t + fr * 0.05 * math.sin(t * 3.1)
                w_ = larg * w * R.uniform(0.86, 1.12)
                P.append([o + la * w_, o + fr * 0.022 * w + la * w_ * 0.2, o - la * w_ * R.uniform(0.75, 1.0), o - fr * 0.022 * w])
                T.append([t] * 4)
            lam.append(pano(np.array(P, F), np.array(T, F), fecha=True))
    m = Material('asa')
    t = m.atributo('comp')
    fr = m.no('LayerWeight', {'Blend': 0.4}).outputs['Facing']
    cr = m.mistura(t, cor('#2a6ab8'), cor('#c8f0ff'))
    p = m.no('BsdfPrincipled', {'Base Color': cr, 'Roughness': 0.08, 'IOR': 1.45, 'Transmission Weight': 0.70, 'Coat Weight': 1.0, 'Emission Color': cr, 'Normal': m.relevo(m.barulho(9, 3, 0.5, 2.0), 0.35, 0.03)})
    m.t.links.new(m.conta('ADD', m.faixa(t, 0.0, 1.0, 0.06, 0.32), m.conta('MULTIPLY', fr, 0.55)), p.inputs['Emission Strength'])
    objeto('asas', junta(lam), m.liga(m.no('MixShader', {0: 0.26, 1: p.outputs[0], 2: m.no('BsdfTransparent').outputs[0]}).outputs[0]), liso=False)
    # espinhos do dorso, barbilhões, garras e ponta da cauda
    es = []
    for i in range(6, len(c) - 6, 4):
        t = c[i + 1] - c[i - 1]; t /= np.linalg.norm(t)
        u = np.array((-t[2], 0, t[0])); r = np.interp(i / (len(c) - 1), np.linspace(0, 1, 8), [0.012, 0.050, 0.088, 0.128, 0.158, 0.140, 0.108, 0.098])
        es.append(espinho(c[i] + u * r * 0.8, c[i] + u * (r + 0.13) - t * 0.09, 0.030, m=6, n=6))
    for l in (-1, 1):
        es.append(espinho((0.84, 0.06 * l, 1.24), (0.52, 0.14 * l, 1.52), 0.034, (0.02, 0.02 * l, 0.06), 8, 10))
        es.append(espinho((0.86, 0.08 * l, 1.16), (0.60, 0.20 * l, 1.26), 0.024, (0, 0.02 * l, 0.03), 8, 8))
        for k, x in enumerate((0.42, 0.10, -0.20)):
            es.append(espinho((x, 0.08 * l, 0.70 - k * 0.07), (x + 0.10, 0.14 * l, 0.44 - k * 0.06), 0.030, (-0.05, 0.02 * l, 0.0), 8, 9))
    objeto('espinhos', junta(es), m_osso('#3a4668', '#e6f2ff'), liso=True)
    for l in (-1, 1):
        bola_de_luz((1.00, 0.088 * l, 1.155), (0.042, 0.018, 0.026), m_luz('#e6f6ff', 9), (0, 18, 0))
    luz('POINT', (1.02, -0.22, 1.16), (0, 0, 0), 1.2, '#bfe6ff', 0.04)
    estudio(alvo=(0, 0, 0.9), chave=560, borda=900, enche=150, c_borda='#8ad0ff', c_borda2='#8a5cff')
    return dict(centro=(0.02, 0, 1.12), altura_vista=2.42, lado=16, cima=4, prop=1.26)


if __name__ == '__main__':
    fino = float(arg('passo', '0.012'))
    limpa()
    nome = sys.argv[1]
    q = {'raiz': raiz_rastejante, 'esfera': esfera, 'verme': verme, 'eco': eco, 'fragmento': fragmento, 'soldado': soldado, 'servo': servo}[nome]()
    prop = q.pop('prop')
    h = int(arg('h', '640'))
    fotografa(arg('saida', '/tmp/%s.png' % nome), int(h * prop), h, amostras=int(arg('am', '40')), **q)
