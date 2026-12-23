# Sentinela sem Rosto (chefe): "guerreiros de armadura negra rachada por veios
# roxos". Dentro do elmo desta não há olhos nem rosto: só o Vazio.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
R = np.random.RandomState(3)
fino = float(arg('passo', '0.013'))
COMUM = '--comum' in sys.argv      # a Sentinela do Vazio: elmo fechado com olhos roxos, menos chifres, capa curta
limpa()
gy = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Y'))
gx = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'X'))
gz = lambda g: np.array(Matrix.Rotation(math.radians(g), 3, 'Z'))
V = Volume((-1.05, -0.85, 0.0), (1.10, 0.50, 2.45), fino)
K = 0.010
for l in (-1, 1):
    V.cone((0.17 * l, 0, 1.00), (0.27 * l, -0.05, 0.60), 0.155, 0.130, 0.03)
    V.viga((0.250 * l, -0.085, 0.90), (0.275 * l, -0.125, 0.66), 0.118, 0.078, 0.035, K)             # coxote
    V.bola((0.278 * l, -0.130, 0.585), (0.128, 0.100, 0.118), K)                                      # joelheira
    V.caixa((0.278 * l, -0.195, 0.590), (0.058, 0.058, 0.125), 0.015, K, gz(45))
    V.cone((0.285 * l, -0.03, 0.54), (0.31 * l, 0.03, 0.12), 0.132, 0.102, 0.02)
    V.viga((0.285 * l, -0.105, 0.50), (0.31 * l, -0.050, 0.14), 0.104, 0.074, 0.03, K)                # greva
    V.caixa((0.32 * l, -0.06, 0.065), (0.120, 0.200, 0.065), 0.03, K)
    V.cone((0.32 * l, -0.24, 0.055), (0.335 * l, -0.42, 0.03), 0.080, 0.012, 0.02)
    for k in range(3):                                                                                # escarcelas
        V.caixa(((0.225 + k * 0.034) * l, -0.055, 1.005 - k * 0.088), (0.155, 0.190 - k * 0.008, 0.062), 0.022, 0.004, gy(-(10 + 6 * k) * l))
V.bola((0, 0, 1.13), (0.205, 0.155, 0.17), 0.04)
for k in range(3):
    V.caixa((0, -0.02, 1.07 + k * 0.072), (0.200 + k * 0.012, 0.150, 0.030), 0.018, 0.004)
# couraça com quilha
V.bola((0, 0.0, 1.46), (0.345, 0.225, 0.265), 0.03)
V.caixa((0, -0.135, 1.44), (0.125, 0.125, 0.205), 0.03, 0.05, gz(45))
for l in (-1, 1):
    V.bola((0.155 * l, -0.125, 1.515), (0.165, 0.120, 0.125), 0.02)
V.cone((0, 0.0, 1.66), (0, -0.01, 1.80), 0.130, 0.105, 0.03)
V.tubo([(-0.20, 0.02, 1.70), (-0.13, -0.15, 1.72), (0, -0.20, 1.71), (0.13, -0.15, 1.72), (0.20, 0.02, 1.70)], [0.040, 0.046, 0.046, 0.046, 0.040], 0.015, 8)
# ombreiras enormes, em camadas
for l in (-1, 1):
    for k in range(4):
        V.bola(((0.44 + k * 0.060) * l, 0.0, 1.690 - k * 0.088), (0.245 - k * 0.018, 0.255 - k * 0.016, 0.120), 0.004, giro=gy((16 + k * 13) * l))
# braços: a direita dele (à direita de quem vê) ergue a espada, a outra mão abre a garra
bracos = {1: ((0.53, 0, 1.56), (0.80, -0.12, 1.28), (0.74, -0.44, 1.42)), -1: ((-0.53, 0, 1.56), (-0.78, -0.06, 1.22), (-0.72, -0.36, 0.98))}
gar = []
for l, (o, c, p) in bracos.items():
    o, c, p = (np.array(q, F) for q in (o, c, p))
    V.cone(o, c, 0.095, 0.080, 0.02)
    V.bola(c, 0.098, K)
    V.cone(c, p, 0.085, 0.070, 0.02)
    e = p - c
    V.viga(c + e * 0.18, c + e * 0.88, 0.098, 0.098, 0.045, 0.006)
    gar.append(espinho(c + (0.04 * l, 0.03, 0.0), c + (0.17 * l, 0.12, -0.02), 0.045))
    if l > 0:
        V.caixa(p + (0, -0.03, 0.03), (0.078, 0.082, 0.078), 0.03, K)
        mao = p + (0, -0.05, 0.03)
    else:
        pal = p + np.array((0.0, -0.06, -0.05))
        V.bola(pal, (0.085, 0.075, 0.085), 0.03)
        for i, a in enumerate((-0.9, -0.3, 0.3, 0.9)):
            b = pal + (a * 0.060, -0.03, -0.055); m1 = b + (a * 0.055, -0.055, -0.075); m2 = m1 + (a * 0.0, 0.0, -0.075)
            V.cone(b, m1, 0.030, 0.027, 0.012); V.cone(m1, m2, 0.027, 0.020, 0.008)
            gar.append(espinho(m2 + (0, 0, 0.01), m2 + (a * -0.01, 0.015, -0.115), 0.023))
        b = pal + (0.075, -0.02, 0.0); m1 = b + (0.055, -0.055, -0.05)
        V.cone(b, m1, 0.030, 0.024, 0.012); gar.append(espinho(m1, m1 + (0.02, -0.03, -0.10), 0.023))
# elmo: casca com a frente aberta e o Vazio por dentro (H aumenta tudo a partir do pescoço)
hk = 1.24
H = lambda x, y, z: (x * hk, y * hk, 1.76 + (z - 1.76) * hk)
hr = lambda *r: tuple(q * hk for q in r)
V.bola(H(0, -0.02, 2.000), hr(0.190, 0.205, 0.235), 0.02)
V.cone(H(0, -0.13, 1.90), H(0, -0.185, 1.745), 0.130 * hk, 0.060 * hk, 0.03)
if COMUM:
    V.caixa(H(0, -0.175, 1.90), hr(0.105, 0.080, 0.150), 0.05, 0.02, gx(6))
    V.caixa(H(0, -0.215, 1.90), hr(0.016, 0.060, 0.165), 0.010, 0.008, gx(6))
    for l in (-1, 1):
        V.bola(H(0.066 * l, -0.265, 1.985), hr(0.058, 0.085, 0.021), 0.004, tira=True, giro=gy(-16 * l))
        for k in range(3):
            V.caixa(H((0.036 + k * 0.026) * l, -0.262, 1.835), hr(0.006, 0.040, 0.040), 0.002, 0.002, tira=True)
else:
    V.bola(H(0, -0.235, 1.955), hr(0.112, 0.215, 0.185), 0.004, tira=True)
V.caixa(H(0, 0.0, 2.215), hr(0.020, 0.200, 0.045), 0.012, 0.012, gx(-10))
V.D += 0.004 * V.ruido(0.10, 3, 3)
fenda = V.rocha(tam=0.25, placa=0.0, fenda=0.016, largura=0.012, semente=21, torce=0.11, faixa=0.10)
bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
hc, hh = H(0, -0.235, 1.955), hr(0.112, 0.215, 0.185)
dv = np.sqrt((bx / hh[0]) ** 2 + ((by - hc[1]) / hh[1]) ** 2 + ((bz - hc[2]) / hh[2]) ** 2)
vazio = np.clip((1.16 - dv) / 0.14, 0, 1) * (by > -0.30)
if COMUM:
    vazio = np.zeros_like(V.D)
    for l in (-1, 1):
        c_, r_ = H(0.066 * l, -0.265, 1.985), hr(0.066, 0.085, 0.030)
        vazio = np.maximum(vazio, np.clip((1.10 - np.sqrt(((bx - c_[0]) / r_[0]) ** 2 + ((by - c_[1]) / r_[1]) ** 2 + ((bz - c_[2]) / r_[2]) ** 2)) / 0.14, 0, 1))
        bola_de_luz(H(0.066 * l, -0.222, 1.985), hr(0.056, 0.022, 0.0185), m_luz('#a83cff', 7), (0, 16 * l, 0))

def m_aco_negro():
    m = Material('aco negro')
    n1, n2, q = m.barulho(5, 7, 0.62, 0.5), m.barulho(26, 8, 0.7), m.quina()
    c = m.mistura(m.faixa(n1, 0.32, 0.70), cor('#2e2b40' if COMUM else '#38344a'), cor('#676284' if COMUM else '#7b7596'))
    c = m.mistura(m.faixa(q, 0.505, 0.555), c, cor('#d6d0ee'))
    c = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), c, cor('#050308'))
    vz, fd = m.atributo('vazio'), m.atributo('fenda')
    c = m.mistura(vz, c, cor('#000000'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Metallic': m.conta('MULTIPLY', m.faixa(vz, 0, 1, 1, 0), 0.45), 'Roughness': m.conta('ADD', m.faixa(n2, 0.3, 0.7, 0.28, 0.50), m.conta('MULTIPLY', vz, 0.5)), 'Specular IOR Level': m.faixa(vz, 0, 1, 0.5, 0.0), 'Normal': m.relevo(n2, 0.28, 0.010)})
    f = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, 0.30, 0.95), m.faixa(m.barulho(2.2, 3, 0.5), 0.34, 0.48)), m.faixa(vz, 0, 0.5, 3.2, 0.0))
    e = m.no('Emission', {'Color': cor('#8f3cff'), 'Strength': f})
    return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])
aco = m_aco_negro()
objeto('armadura', V.malha({'fenda': fenda, 'vazio': vazio.astype(F)}), aco)
# uma névoa fraca no fundo do elmo, para o vazio ter profundidade
m = Material('nevoa')
n = m.barulho(11, 6, 0.65, 2.2)
bola_de_luz(H(0, 0.02 if COMUM else -0.065, 1.945), hr(0.085, 0.02, 0.135), m.liga(m.no('Emission', {'Color': cor('#6a22e0'), 'Strength': m.faixa(n, 0.50, 0.78, 0.0, 1.1)}).outputs[0]))

# chifres do elmo, pontas das ombreiras e garras
ch = list(gar)
for l in (-1, 1):
    if not COMUM:
        ch.append(espinho(H(0.150 * l, -0.02, 2.080), H(0.410 * l, 0.06, 2.420), 0.074, (0.200 * l, 0.03, -0.06), 14, 20))
    ch.append(espinho(H(0.175 * l, 0.00, 1.990), H(0.360 * l, 0.06, 2.060), 0.048, (0.05 * l, 0.02, -0.06), 12, 12))
    for x, z, dx, dz, r in ((0.36, 1.78, 0.04, 0.22, 0.045), (0.52, 1.77, 0.15, 0.27, 0.052), (0.66, 1.66, 0.25, 0.16, 0.046), (0.71, 1.53, 0.23, 0.03, 0.036)):
        ch.append(espinho((x * l, 0.0, z - 0.02), ((x + dx) * l, 0.04, z + dz), r, (0.03 * l, 0, -0.03), 12, 10))
objeto('chifres', junta(ch), m_osso('#16121e', '#9d92b8'))

# a espada: larga, lascada, com o Vazio nas rachaduras
E = Volume((-0.22, -0.07, -0.10), (0.22, 0.07, 1.62), 0.0085)
ez = E.eixos[2][None, None, :]; ex = E.eixos[0][:, None, None]; ey = E.eixos[1][None, :, None]
larg = np.interp(ez, [0, 0.10, 0.9, 1.22, 1.52], [0.125, 0.145, 0.125, 0.108, 0.0])
E.D = np.maximum(np.abs(ex) * 0.985 + np.abs(ey) * 3.2 - larg * (1 + 0.06 * np.sin(ez * 40) * (np.sin(ez * 9) > 0.55)), np.maximum(-ez, np.abs(ey) - 0.030)).astype(F)
sul = np.maximum(np.abs(ex) - 0.018, ez - 1.0)
E.D = np.maximum(E.D, -np.maximum(sul, 0.016 - np.abs(ey)))
fe = E.rocha(tam=0.19, placa=0.0, fenda=0.012, largura=0.012, semente=9, torce=0.08, faixa=0.06)
lam = E.malha({'fenda': fe, 'vazio': np.zeros_like(E.D)})
def poe(ma):
    # empunhadura na mão, lâmina para cima e um pouco para fora
    ma = gira(ma, 'Y', 13); ma = gira(ma, 'X', 9)
    return ma[0] + mao, ma[1], ma[2]
objeto('lamina', poe((lam[0] + (0, 0, 0.14), lam[1], lam[2])), aco)
C = Volume((-0.30, -0.09, -0.34), (0.30, 0.09, 0.24), 0.008)
C.cone((0, 0, -0.24), (0, 0, 0.12), 0.030, 0.033, 0.01)
C.bola((0, 0, -0.27), 0.052, 0.01)
C.tubo([(-0.25, 0, 0.21), (-0.13, 0, 0.135), (0, 0, 0.125), (0.13, 0, 0.135), (0.25, 0, 0.21)], [0.012, 0.036, 0.048, 0.036, 0.012], 0.012, 9)
z = np.zeros_like(C.D)
objeto('cabo', poe(C.malha({'fenda': z, 'vazio': z})), aco)

# capa rasgada
n, mm = 90, 120
v, u = np.linspace(0, 1, n), np.linspace(-1, 1, mm)
Pn = np.zeros((n, mm, 3), F)
fr = 0.5 + 0.5 * np.sin(u * 9 + 1) * np.sin(u * 5.1)
for i, t in enumerate(v):
    w = np.interp(t, [0, 0.2, 1], [0.40, 0.56, 0.86])
    Pn[i, :, 0] = u * w + 0.05 * t * np.sin(t * 5)
    Pn[i, :, 1] = 0.17 + 0.16 * t - 0.10 * u * u + (0.02 + 0.065 * t) * np.sin(u * 15 + 2 * np.sin(t * 3)) + 0.03 * t * np.sin(u * 31 + 1)
    Pn[i, :, 2] = 1.76 - 1.62 * t - 0.16 * fr * t ** 3
    if arg('glb'): Pn[i, :, 1] += 0.085 * np.exp(-((t - 0.14) / 0.20) ** 2)      # no modelo que gira, as costas da armadura não podem furar a capa
m = Material('capa')
t, nn = m.atributo('comp'), m.barulho(5, 7, 0.65, 0.6)
c = m.mistura(m.faixa(nn, 0.3, 0.7), cor('#2a1744'), cor('#5e3692'))
p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.8, 'Sheen Weight': 0.6, 'Sheen Tint': cor('#9a6cff'), 'Normal': m.relevo(m.barulho(34, 6, 0.65), 0.35, 0.012)})
r = m.conta('ADD', m.conta('MULTIPLY', m.barulho(5.5, 5, 0.6, 0.6), 0.60), m.conta('MULTIPLY', t, 0.60))
objeto('capa', pano(Pn), m.liga(m.no('MixShader', {0: m.faixa(r, 0.80, 0.83), 1: p.outputs[0], 2: m.no('BsdfTransparent').outputs[0]}).outputs[0]))

estudio(alvo=(0, 0, 1.2), chave=900, borda=1300, enche=330, mundo='#4a3f70', f_mundo=0.7)
fotografa(arg('saida', '/tmp/semrosto.png'), int(arg('w', '720')), int(arg('h', '900')), (0.09, 0, 1.47), 3.34, int(arg('am', '40')), lado=float(arg('lado', '-13')), cima=float(arg('cima', '4')))
