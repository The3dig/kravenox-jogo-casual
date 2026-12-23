# O Gigante do Vazio (cap. 17, modo Colosso): "uma montanha inteira começou a se
# mover", "seu corpo era tão imenso que parecia parte do próprio céu", armadura e
# olhos dourados. python gigante.py corpo|punho
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
R = np.random.RandomState(5)
fino = float(arg('passo', '0.016'))
qual = sys.argv[1]
limpa()
gy = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Y'))
gx = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'X'))


def m_montanha():
    """rocha escura de armadura, cinza clara no alto (como neve numa serra) e o Vazio nas fendas"""
    m = Material('montanha')
    n1, n2, q = m.barulho(3.0, 8, 0.66, 0.5), m.barulho(15, 8, 0.72), m.quina()
    c = m.mistura(m.faixa(n1, 0.34, 0.68), cor('#2b2538'), cor('#5a5070'))
    c = m.mistura(m.faixa(n2, 0.50, 0.78, 0, 0.55), c, cor('#7d7294'))
    c = m.mistura(m.faixa(q, 0.505, 0.56), c, cor('#b3a8cc'))
    c = m.mistura(m.faixa(q, 0.42, 0.485, 1, 0), c, cor('#07050c'))
    nz = m.no('SeparateXYZ', {0: m.no('NewGeometry').outputs['Normal']}).outputs[2]
    topo = m.conta('MULTIPLY', m.faixa(m.conta('ADD', nz, m.conta('MULTIPLY', n2, 0.5)), 0.95, 1.25), 0.75)
    c = m.mistura(topo, c, cor('#c9c0dc'))
    pr = m.atributo('preto')
    c = m.mistura(pr, c, cor('#000000'))
    alt = m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(60, 5, 0.65), 0.45))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, 0.3, 0.7, 0.55, 0.85), 'Metallic': 0.12, 'Normal': m.relevo(alt, 0.60, 0.025)})
    fd = m.atributo('fenda')
    f = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, 0.40, 0.98), m.faixa(m.barulho(1.5, 3, 0.5), 0.44, 0.60)), m.faixa(pr, 0, 0.4, 1.5, 0.0))
    e = m.no('Emission', {'Color': cor('#8a34ff'), 'Strength': f})
    return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])


if qual == 'corpo':
    V = Volume((-1.75, -1.05, -0.35), (1.75, 0.75, 2.95), fino)
    # tronco e couraça
    V.bola((0, 0.05, 0.25), (0.62, 0.42, 0.75), 0.1)
    V.bola((0, 0.02, 1.18), (0.86, 0.52, 0.62), 0.08)
    for l in (-1, 1):
        V.bola((0.40 * l, -0.30, 1.32), (0.44, 0.27, 0.36), 0.03)
        for k in range(3):       # placas da barriga
            V.caixa((0.20 * l, -0.30, 0.62 - k * 0.24), (0.21, 0.14, 0.105), 0.05, 0.015, gx(-6) @ gy(5 * l))
    V.cone((0, 0.0, 1.62), (0, -0.08, 2.02), 0.36, 0.25, 0.06)
    # o buraco do núcleo, com um aro de pedra
    aa = np.linspace(0, 2 * np.pi, 21)
    nz = 1.16
    for i in range(20):
        a, b = aa[i], aa[i + 1]
        V.cone((0.265 * math.cos(a), -0.545, nz + 0.265 * math.sin(a)), (0.265 * math.cos(b), -0.545, nz + 0.265 * math.sin(b)), 0.066, 0.066, 0.02)
    V.bola((0, -0.60, nz), (0.215, 0.30, 0.215), 0.02, tira=True)
    # ombros: duas serras, com picos
    for l in (-1, 1):
        V.bola((1.06 * l, 0.04, 1.62), (0.56, 0.50, 0.38), 0.06)
        V.bola((0.72 * l, 0.12, 1.84), (0.36, 0.34, 0.24), 0.10)
        for x, y, z, dx, dz, r in ((0.62, 0.16, 1.92, 0.02, 0.52, 0.21), (0.92, 0.10, 1.86, 0.10, 0.74, 0.26), (1.24, 0.06, 1.76, 0.18, 0.50, 0.23), (1.48, 0.02, 1.62, 0.20, 0.24, 0.17), (0.78, -0.18, 1.84, 0.05, 0.30, 0.15), (1.10, -0.22, 1.78, 0.10, 0.34, 0.16)):
            V.cone((x * l, y, z), ((x + dx) * l, y + 0.03, z + dz), r, 0.012, 0.05)
        # lâminas da ombreira e braço
        V.bola((1.24 * l, -0.02, 1.36), (0.40, 0.42, 0.17), 0.012, giro=gy(26 * l))
        V.bola((1.30 * l, -0.04, 1.16), (0.35, 0.38, 0.15), 0.012, giro=gy(32 * l))
        V.cone((1.24 * l, 0.0, 1.30), (1.40 * l, -0.10, 0.55), 0.30, 0.25, 0.05)
        V.bola((1.40 * l, -0.12, 0.52), (0.27, 0.27, 0.22), 0.03)
        V.cone((1.40 * l, -0.12, 0.42), (1.30 * l, -0.42, -0.30), 0.27, 0.33, 0.04)
        V.cone((1.44 * l, 0.02, 0.52), (1.66 * l, 0.10, 0.74), 0.11, 0.010, 0.03)
    # cabeça: rosto enorme de pedra, elmo com picos (H aumenta a cabeça a partir do pescoço)
    hk = 1.20
    H = lambda x, y, z: (x * hk, -0.10 + (y + 0.10) * hk, 1.88 + (z - 1.88) * hk)
    hr = lambda *r: tuple(q * hk for q in r)
    V.bola(H(0, -0.14, 2.20), hr(0.315, 0.33, 0.37), 0.05)
    V.caixa(H(0, -0.33, 1.985), hr(0.200, 0.130, 0.175), 0.05, 0.03, gx(8))
    V.cone(H(0, -0.42, 1.85), H(0, -0.44, 1.70), 0.13, 0.03, 0.05)
    for l in (-1, 1):
        V.cone(H(0.020 * l, -0.500, 2.225), H(0.300 * l, -0.350, 2.375), 0.080, 0.095, 0.02)     # sobrancelha fechada, de raiva
        V.cone(H(0.270 * l, -0.33, 2.14), H(0.175 * l, -0.42, 1.88), 0.085, 0.060, 0.03)          # placa do rosto
        V.bola(H(0.140 * l, -0.470, 2.150), hr(0.112, 0.150, 0.045), 0.010, tira=True, giro=gy(-21 * l))
        for x, z, dx, dz, r in ((0.13, 2.48, 0.05, 0.34, 0.095), (0.25, 2.38, 0.16, 0.30, 0.085), (0.31, 2.22, 0.24, 0.14, 0.070)):
            V.cone(H(x * l, -0.10, z), H((x + dx) * l, -0.02, z + dz), r * hk, 0.008, 0.03)
        for k in range(3):       # grade da boca, como a de um elmo
            V.caixa(H((0.040 + k * 0.056) * l, -0.48 + k * 0.014, 1.955), hr(0.0125, 0.090, 0.098 - k * 0.014), 0.004, 0.003, tira=True)
    V.caixa(H(0, -0.470, 2.100), hr(0.030, 0.052, 0.135), 0.014, 0.010, gx(6))                     # guarda do nariz
    V.cone(H(0, -0.20, 2.50), H(0, -0.10, 2.92), 0.115, 0.008, 0.04)
    V.D += 0.030 * V.ruido(0.34, 3, 4)
    cab = np.clip((V.eixos[2][None, None, :] - 1.80) / 0.12, 0, 1) * np.clip((0.54 - np.abs(V.eixos[0][:, None, None])) / 0.08, 0, 1)
    pico = 0.72 * np.clip((V.eixos[2][None, None, :] - 1.88) / 0.22, 0, 1) * np.clip((np.abs(V.eixos[0][:, None, None]) - 0.50) / 0.08, 0, 1)
    bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
    aro = np.clip(1.6 - np.sqrt(bx ** 2 + (bz - nz) ** 2) / 0.24, 0, 1) * (by < -0.2)
    forca = (1 - np.maximum(0.84 * np.maximum(cab, aro), pico) * np.ones((1, V.n[1], 1), F)).astype(F)
    fenda = V.rocha(tam=0.30, placa=0.050, fenda=0.046, largura=0.034, semente=14, torce=0.10, forca=forca)
    olho = np.full(V.n, 9.0, F)
    for l in (-1, 1):
        c_, r_ = H(0.140 * l, -0.42, 2.150), hr(0.125, 0.16, 0.060)
        olho = np.minimum(olho, np.sqrt(((bx - c_[0]) / r_[0]) ** 2 + ((by - c_[1]) / r_[1]) ** 2 + ((bz - c_[2]) / r_[2]) ** 2))
    buraco = np.sqrt((bx / 0.225) ** 2 + ((by + 0.45) / 0.20) ** 2 + ((bz - nz) / 0.225) ** 2)
    cb = H(0, -0.455, 1.955)
    boca = (np.abs(bx) < 0.20) & (np.abs(bz - cb[2]) < 0.110) & (by > cb[1]) & (by < cb[1] + 0.09)
    preto = np.maximum(np.clip((1.15 - olho) / 0.2, 0, 1), np.clip((1.10 - buraco) / 0.2, 0, 1))
    preto = np.maximum(preto, boca * 1.0)
    objeto('corpo', V.malha({'fenda': fenda, 'preto': preto.astype(F)}), m_montanha())
    for l in (-1, 1):
        bola_de_luz(H(0.142 * l, -0.418, 2.146), hr(0.082, 0.030, 0.0215), m_luz('#ffa818', 6), (0, 21 * l, 0))
    if arg('glb'): bola_de_luz((0, -0.46, nz), (0.150, 0.110, 0.150), m_luz('#d06aff', 3), (0, 0, 0))      # no Quadros do Cisma o núcleo é desenhado pelo jogo; no modelo ele vem junto
    luz('POINT', (0, -0.62, nz), (0, 0, 0), 7, '#a050ff', 0.10)
    luz('POINT', H(0, -0.62, 2.12), (0, 0, 0), 2.0, '#ffb040', 0.05)
    estudio(alvo=(0, 0, 1.4), chave=820, borda=1700, enche=170, mundo='#3a2f58', f_mundo=0.5)
    fotografa(arg('saida', '/tmp/gigante.png'), int(arg('w', '1060')), int(arg('h', '960')), (0, 0, 1.40), 3.50, int(arg('am', '40')), lado=0, cima=-5)
else:
    V = Volume((-0.75, -0.75, -0.10), (0.75, 0.60, 2.10), fino)
    V.cone((0, 0.05, 2.30), (0, 0.0, 1.00), 0.36, 0.30, 0.05)
    for k in range(3):
        V.caixa((0, 0.0, 1.72 - k * 0.26), (0.43 - k * 0.02, 0.38 - k * 0.02, 0.105), 0.06, 0.012)
    V.caixa((0, 0.0, 0.98), (0.50, 0.42, 0.115), 0.06, 0.02)
    V.caixa((0, 0.02, 0.60), (0.46, 0.34, 0.30), 0.14, 0.05)
    for i, x in enumerate((-0.375, -0.125, 0.125, 0.375)):
        dz = 0.035 * abs(i - 1.5)
        V.caixa((x, -0.22, 0.34 + dz), (0.105, 0.26, 0.165), 0.075, 0.004)       # dedo dobrado
        V.caixa((x, -0.44, 0.52 + dz), (0.100, 0.120, 0.190), 0.070, 0.004)
        V.caixa((x, -0.30, 0.74 + dz), (0.092, 0.110, 0.075), 0.050, 0.004)
        V.bola((x, -0.18, 0.17 + dz), (0.108, 0.130, 0.095), 0.02)               # nós
        V.cone((x, -0.20, 0.16 + dz), (x, -0.22, -0.06 + dz), 0.066, 0.006, 0.02)
    V.viga((0.50, -0.26, 0.90), (-0.06, -0.60, 0.76), 0.110, 0.105, 0.06, 0.008)
    V.D += 0.014 * V.ruido(0.20, 3, 4)
    fenda = V.rocha(tam=0.36, placa=0.010, fenda=0.030, largura=0.022, semente=22, torce=0.12)
    objeto('punho', V.malha({'fenda': fenda, 'preto': np.zeros_like(V.D)}), m_montanha())
    estudio(alvo=(0, 0, 0.8), chave=760, borda=1300, enche=170, mundo='#3a2f58', f_mundo=0.5)
    fotografa(arg('saida', '/tmp/punho.png'), int(arg('w', '520')), int(arg('h', '760')), (0, 0, 0.98), 2.20, int(arg('am', '40')), lado=-20, cima=-14)
