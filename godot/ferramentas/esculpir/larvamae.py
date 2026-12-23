# Larva-Mãe (primeiro chefe de todo jogador): "larvas grandes, cinza-arroxeadas,
# olhos roxos brilhando, boca cheia de dentes". A mãe carrega a ninhada nas costas.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *
R = np.random.RandomState(12)
fino = float(arg('passo', '0.013'))
FILHOTE = '--filhote' in sys.argv      # a Larva da Essência comum: menor, lisa, sem ovos
limpa()
V = Volume((-1.55, -1.15, -0.02), (1.35, 0.95, 1.75), fino)
esp = curva([(-1.28, 0.42, 0.12), (-0.86, 0.32, 0.33), (-0.36, 0.14, 0.48), (0.12, -0.04, 0.58), (0.44, -0.26, 0.76), (0.62, -0.46, 0.90)], 30)
raio = lambda t: float(np.interp(t, [0, 0.12, 0.35, 0.6, 0.8, 1.0], [0.10, 0.27, 0.47, 0.50, 0.44, 0.37]))
# gomos
G = 13
for i in range(G):
    t = i / (G - 1)
    j = int(t * (len(esp) - 1))
    ta = esp[min(j + 2, len(esp) - 1)] - esp[max(j - 2, 0)]
    ta /= np.linalg.norm(ta)
    x = np.cross(ta, (0, 0, 1)); x /= np.linalg.norm(x)
    g = np.stack([ta, x, np.cross(x, ta)], 1)
    r = raio(t)
    V.bola(esp[j], (0.135 + 0.05 * r, r, r * 0.95), 0.035, giro=g)
# cabeça virada para quem joga
d = np.array((0.52, -0.84, -0.10)); d /= np.linalg.norm(d)
lado_ = np.cross(d, (0, 0, 1)); lado_ /= np.linalg.norm(lado_)
alto = np.cross(lado_, d)
c = np.array((0.62, -0.50, 0.88), F)
base = np.stack([lado_, d, alto], 1)
V.bola(c, (0.385, 0.30, 0.385), 0.05, giro=base)
P = lambda a, b, e: c + lado_ * a + d * b + alto * e       # coordenadas da cabeça
aa = np.linspace(0, 2 * np.pi, 25)
beico = [P(0.275 * math.cos(a), 0.235, -0.055 + 0.265 * math.sin(a)) for a in aa]
for i in range(24):
    V.cone(beico[i], beico[i + 1], 0.066, 0.066, 0.045)
V.bola(P(0, 0.30, -0.055), (0.245, 0.34, 0.235), 0.03, tira=True, giro=base)
V.bola(P(0, 0.02, -0.055), (0.165, 0.34, 0.160), 0.03, tira=True, giro=base)
olhos = [(0.115, 0.215, 0.300, 0.058), (0.245, 0.155, 0.235, 0.044), (0.060, 0.165, 0.375, 0.034), (0.330, 0.080, 0.130, 0.032)]
if FILHOTE:
    olhos = [(0.170, 0.195, 0.262, 0.066), (0.285, 0.110, 0.200, 0.036)]
for ox, oy, oz, r in olhos:
    for l in (-1, 1):
        V.bola(P(ox * l, oy, oz), r * 1.45, 0.03)
        V.bola(P(ox * l, oy + r * 1.1, oz + r * 0.3), r * 1.12, 0.012, tira=True)
V.D += 0.020 * V.ruido(0.20, 3, 3)
fenda = V.rocha(tam=0.20, placa=0.003, fenda=0.010, largura=0.013, semente=4, torce=0.10, faixa=0.12)
bx, by, bz = V.eixos[0][:, None, None], V.eixos[1][None, :, None], V.eixos[2][None, None, :]
q = P(0, 0.10, -0.055)
dd = np.sqrt((bx - q[0]) ** 2 + (by - q[1]) ** 2 + (bz - q[2]) ** 2)
brasa = np.clip(1 - dd / 0.27, 0, 1)
corpo = V.malha({'fenda': fenda, 'brasa': brasa.astype(F)})

def m_larva():
    m = Material('larva')
    n1, n2, q = m.barulho(3.4, 7, 0.62, 0.6), m.barulho(20, 8, 0.7), m.quina()
    c = m.mistura(m.faixa(n1, 0.32, 0.70), cor('#352c48' if FILHOTE else '#3b3246'), cor('#75649a' if FILHOTE else '#7a6c86'))
    c = m.mistura(m.faixa(n2, 0.52, 0.80, 0, 0.5), c, cor('#a896b0'))
    c = m.mistura(m.faixa(q, 0.505, 0.57), c, cor('#c2b0c8'))
    c = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), c, cor('#120a18'))
    br, fd = m.atributo('brasa'), m.atributo('fenda')
    c = m.mistura(m.faixa(br, 0.05, 0.45), c, cor('#5a1238'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, 0.3, 0.7, 0.26, 0.52), 'Coat Weight': 0.35, 'Coat Roughness': 0.18, 'Subsurface Weight': 0.10, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(70, 4, 0.6), 0.4)), 0.40, 0.014)})
    f = m.conta('ADD', m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, 0.35, 1.0), m.faixa(m.barulho(2.6, 3, 0.5), 0.46, 0.62)), 2.2), m.faixa(br, 0.25, 0.9, 0.0, 1.6))
    e = m.no('Emission', {'Color': m.mistura(m.faixa(br, 0.1, 0.5), cor('#9a48ff'), cor('#d8309a')), 'Strength': f})
    return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])
objeto('corpo', corpo, m_larva())

# três fileiras de dentes em volta da boca
den = []
for n, r0, y0, L, gr in ((18, 0.238, 0.265, 0.150, 0.026), (15, 0.200, 0.170, 0.115, 0.021), (12, 0.160, 0.070, 0.085, 0.017)):
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * (n % 2)) / n
        s = R.uniform(0.75, 1.2)
        o = P(r0 * math.cos(a), y0, -0.055 + r0 * 0.96 * math.sin(a))
        f = P((r0 - L * s) * math.cos(a), y0 + 0.045, -0.055 + (r0 - L * s) * 0.96 * math.sin(a))
        den.append(espinho(o, f, gr * (0.9 + 0.2 * s), tuple(d * 0.03), 10, 7))
objeto('dentes', junta(den), m_osso('#5a2a3c', '#f2e6cf'))

# olhos roxos, úmidos, acesos por dentro
mv = Material('olho')
fv = mv.no('LayerWeight', {'Blend': 0.5}).outputs['Facing']
pv = mv.no('BsdfPrincipled', {'Base Color': cor('#1a0430'), 'Roughness': 0.06, 'Coat Weight': 1.0, 'Emission Color': mv.mistura(mv.faixa(fv, 0.25, 0.80), mv.mistura(mv.faixa(fv, 0.02, 0.24), cor('#e8ccff'), cor('#9a38ff')), cor('#2c0670'))})
mv.t.links.new(mv.faixa(fv, 0.0, 0.75, 2.2, 0.35), pv.inputs['Emission Strength'])
mv = mv.liga(pv.outputs[0])
if arg('glb'): mv = m_luz('#d28fff', 1.6)      # a borda roxa depende de onde se olha e não vai para a textura: no modelo, o olho inteiro é roxo
for ox, oy, oz, r in olhos:
    for l in (-1, 1):
        bola_de_luz(P(ox * l, oy + r * 0.20, oz + r * 0.06), r * 0.96, mv)

# a ninhada: ovos translúcidos nas costas
def m_ovo():
    m = Material('ovo')
    fr = m.no('LayerWeight', {'Blend': 0.45}).outputs['Facing']
    pos = m.no('NewGeometry').outputs['Position']
    n = m.barulho(13, 5, 0.6, 1.5)
    vv = m.no('TexVoronoi', {'Vector': pos, 'Scale': 17.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    veia = m.faixa(vv, 0.0, 0.05, 0.8, 0.0)
    c = m.mistura(m.faixa(n, 0.3, 0.7), cor('#2e1648'), cor('#5c3480'))
    c = m.mistura(veia, c, cor('#1a0826'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.14, 'Coat Weight': 1.0, 'Coat Roughness': 0.04, 'Subsurface Weight': 0.3, 'Emission Color': m.mistura(m.faixa(fr, 0.0, 0.7), cor('#c060ff'), cor('#4a18b8'))})
    m.t.links.new(m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fr, 0.0, 0.85, 0.85, 0.05), m.faixa(n, 0.38, 0.60, 0.15, 1.0)), m.faixa(veia, 0, 0.8, 1.0, 0.2)), p.inputs['Emission Strength'])
    return m.liga(p.outputs[0])
mo = m_ovo()
postos = []
for k in range(0 if FILHOTE else 120):
    t = R.uniform(0.14, 0.74)
    j = int(t * (len(esp) - 1))
    a = R.uniform(-1.15, 0.75)
    r = raio(t)
    p = esp[j] + np.array((0.0, math.sin(a) * r * 0.96, math.cos(a) * r * 0.92))
    g = R.uniform(0.085, 0.175) * (1 - 0.4 * abs(a))
    if all(np.linalg.norm(p - q) > (g + h) * 0.80 for q, h in postos) and len(postos) < 24:
        postos.append((p, g))
for p, g in postos:
    bola_de_luz(p, (g, g, g * 1.18), mo, (R.uniform(-14, 14), R.uniform(-14, 14), 0))

# patas pontudas e baba
pt = []
for t in (0.20, 0.34, 0.48, 0.62, 0.76):
    j = int(t * (len(esp) - 1)); r = raio(t); o = esp[j]
    for l, k in ((-1, 1.0), (1, 0.9)):
        b = o + np.array((0.02, 0.80 * r * l, -0.62 * r))
        m1 = b + np.array((0.08, 0.15 * l, -0.02))
        pt.append(espinho(b, (m1[0] + 0.02, m1[1] + 0.03 * l, 0.02), 0.052, (0.04, 0.12 * l, 0.08), 10, 12))
objeto('patas', junta(pt), m_osso('#2a2034', '#a898b4'))
bb = []
for k, (a, L) in enumerate(((-2.2, 0.30), (-1.75, 0.42), (-1.35, 0.26), (-0.95, 0.20))):
    o = P(0.262 * math.cos(a), 0.275, -0.055 + 0.250 * math.sin(a))
    bb.append(raiz([o, o + (0.01, -0.01, -L * 0.5), o + (0.0, -0.015, -L)], [0.020, 0.008, 0.016], k, 3, 0.0, 0, 0.3))
m = Material('baba')
objeto('baba', junta(bb), m.liga(m.no('BsdfPrincipled', {'Base Color': cor('#b070ff'), 'Roughness': 0.05, 'Transmission Weight': 0.6, 'Coat Weight': 1.0, 'Emission Color': cor('#8a3cff'), 'Emission Strength': 0.5}).outputs[0]))
luz('POINT', tuple(P(0, 0.42, -0.05)), (0, 0, 0), 2.2, '#d050ff', 0.06)
estudio(alvo=(0, 0, 0.7), chave=640, borda=1050, enche=150)
fotografa(arg('saida', '/tmp/larvamae.png'), int(arg('w', '860')), int(arg('h', '640')), (-0.10, -0.1, 0.72), 1.92, int(arg('am', '40')), lado=float(arg('lado', '-4')), cima=float(arg('cima', '11')))
