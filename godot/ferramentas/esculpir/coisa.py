# A Coisa que Dormia (cap. 7): "O corpo era pedra, sombra e raízes. No lugar do
# rosto, apenas uma abertura vertical." Dedos cobertos por cristais.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *

fino = float(arg('passo', '0.014'))
limpa()
V = Volume((-1.5, -1.0, -0.06), (1.5, 0.8, 2.25), fino)

# tronco curvado para a frente, ombros enormes
V.bola((0, 0.05, 1.12), (0.60, 0.44, 0.50), 0.1)
V.bola((0, 0.0, 0.70), (0.44, 0.36, 0.36), 0.18)
V.bola((-0.60, 0.06, 1.44), (0.42, 0.36, 0.36), 0.16)
V.bola((0.60, 0.06, 1.38), (0.36, 0.33, 0.32), 0.16)
V.bola((-0.30, 0.22, 1.66), (0.32, 0.28, 0.24), 0.14)
V.bola((0.30, 0.24, 1.58), (0.28, 0.26, 0.22), 0.14)
# a cabeça: um monte de pedra afundado entre os ombros
V.bola((0.0, -0.30, 1.62), (0.31, 0.30, 0.42), 0.05)
V.cone((0.0, -0.24, 1.82), (0.03, -0.14, 2.10), 0.20, 0.08, 0.10)
for l in (-1, 1):
    V.cone((0.12 * l, -0.52, 1.80), (0.25 * l, -0.40, 1.42), 0.085, 0.10, 0.05)   # maçãs do rosto que não existe
# pernas curtas e grossas
for l in (-1, 1):
    V.cone((0.27 * l, 0.02, 0.55), (0.40 * l, -0.06, 0.12), 0.25, 0.27, 0.12)
    V.bola((0.42 * l, -0.16, 0.06), (0.25, 0.30, 0.13), 0.1)
# braços compridos, antebraço de tronco, mão no chão
bracos = {-1: [(-0.84, 0.0, 1.32), (-1.10, -0.10, 0.92), (-1.05, -0.38, 0.46)], 1: [(0.80, 0.0, 1.28), (1.08, -0.06, 0.92), (1.00, -0.36, 0.50)]}
maos = {}
for l, (o, c, p) in bracos.items():
    V.cone(o, c, 0.23, 0.19, 0.12)
    V.cone(c, p, 0.20, 0.27, 0.10)
    V.bola((p[0], p[1] - 0.06, p[2] - 0.10), (0.25, 0.22, 0.20), 0.08)
    ds = []
    for i, a in enumerate((-0.19, -0.065, 0.065, 0.19)):
        b = np.array((p[0] + a, p[1] - 0.18, p[2] - 0.16))
        m = b + np.array((a * 0.35, -0.15, -0.09))
        f = m + np.array((a * 0.15, -0.03, -0.17))
        V.cone(b, m, 0.088, 0.078, 0.04)
        V.cone(m, f, 0.078, 0.058, 0.03)
        ds.append((b, m, f))
    t = np.array((p[0] - 0.24 * l, p[1] - 0.08, p[2] - 0.10))
    t2 = t + np.array((-0.10 * l, -0.12, -0.16))
    V.cone(t, t2, 0.075, 0.05, 0.04)
    ds.append((t, (t + t2) / 2, t2))
    maos[l] = ds

# a abertura vertical, rasgada
bx, by, bz = V.eixos
# nas mãos a pedra é menos quebrada, para os dedos não se soltarem
na_mao = np.clip((np.abs(bx)[:, None, None] - 0.70) / 0.10, 0, 1) * np.clip((0.52 - bz[None, None, :]) / 0.12, 0, 1)
suave = (1 - 0.86 * na_mao * np.ones((1, V.n[1], 1), F)).astype(F)
V.D += 0.030 * V.ruido(0.30, 3, 3) * suave
fenda = V.rocha(tam=0.27, placa=0.055, fenda=0.050, largura=0.040, semente=11, torce=0.09, forca=suave)
V.D += 0.012 * V.ruido(0.07, 9, 2)
corte = Volume(V.lo, V.lo + (V.n - 1) * V.h, V.h)
corte.D = corte.D[:V.n[0], :V.n[1], :V.n[2]]
corte.bola((0.0, -0.62, 1.60), (0.078, 0.40, 0.44), 0.0)
rasgo = corte.D + 0.030 * V.ruido(0.11, 21, 2)
t = np.clip(0.5 - 0.5 * (V.D + rasgo) / 0.02, 0, 1)
fora = V.D.copy()
V.D = V.D * (1 - t) - rasgo * t + 0.02 * t * (1 - t)
perto = np.clip(-fora / 0.13, 0, 1) * (rasgo < 0.03)          # brasa só por dentro do rasgo
redor = np.exp(-((rasgo.clip(0)) / 0.15) ** 2)
V.D = np.maximum(V.D, 0.0 - bz[None, None, :] + 0.0)
corpo = V.malha({'fenda': fenda, 'brasa': perto.astype(F), 'redor': redor.astype(F)})
print('corpo', len(corpo[0]), 'pontos')

# superfície, para as raízes abraçarem o corpo
def toca(p, centro, folga=0.0):
    p, centro = np.array(p, F), np.array(centro, F)
    ts = np.linspace(0, 1, 160)
    q = p + (centro - p) * ts[:, None]
    d = ndimage.map_coordinates(V.D, ((q - V.lo) / V.h).T, order=1, mode='nearest')
    i = np.argmax(d < folga)
    return q[i] if d[i] < folga else centro

def abraca(voltas, eixo=lambda z: (0, 0.03), r=0.78, folga=0.01):
    """voltas = lista de (ângulo em graus, altura); 0 = de frente, 90 = direita"""
    out = []
    for a, z in voltas:
        cx, cy = eixo(z)
        g = math.radians(a)
        out.append(toca((cx + r * math.sin(g), cy - r * math.cos(g), z), (cx, cy, z), folga))
    return out

raizes = []
R = np.random.RandomState(5)
def poe(pts, r0, r1, s, **k):
    raizes.append(raiz(pts, [r0, r0 * 0.9, r1], s, sulco=0.20, treme=0.25, **k))
# faixas que cruzam o peito e a barriga
poe(abraca([(-120, 1.55), (-85, 1.38), (-50, 1.18), (-22, 1.02), (12, 0.90), (45, 0.76), (80, 0.62), (115, 0.5)]), 0.062, 0.022, 1)
poe(abraca([(125, 1.45), (88, 1.24), (55, 1.06), (28, 0.94), (0, 0.80), (-30, 0.68), (-62, 0.55), (-95, 0.45)]), 0.050, 0.016, 2)
poe(abraca([(-150, 1.1), (-105, 0.98), (-65, 0.86), (-30, 0.80), (-5, 0.62), (16, 0.44)]), 0.036, 0.012, 3)
poe(abraca([(150, 1.05), (110, 0.92), (70, 0.80), (42, 0.60), (20, 0.40)]), 0.034, 0.012, 4)
# raízes penduradas da barriga e das costas até o chão
for i, (x, y, z) in enumerate([(-0.16, -0.30, 0.52), (0.04, -0.33, 0.50), (0.20, -0.28, 0.52), (-0.50, 0.12, 0.70), (0.52, 0.14, 0.72), (0.0, 0.2, 0.5)]):
    dx = R.uniform(-0.12, 0.12)
    poe([(x, y + 0.10, z + 0.08), (x + dx * 0.4, y - 0.04, z - 0.14), (x + dx, y - 0.02, z * 0.38), (x + dx * 1.7, y - 0.10, 0.02)], 0.036, 0.008, 20 + i)
# braços enrolados
for l, (o, c, p) in bracos.items():
    o, c, p = (np.array(q, F) for q in (o, c, p))
    for k, fase in enumerate((0.0, 2.6)):
        pts = []
        for j in range(15):
            u = j / 14
            ce = o + (c - o) * (u * 2) if u < 0.5 else c + (p - c) * (u * 2 - 1)
            a = fase + u * 9.5 * l
            fora = ce + np.array((math.cos(a), math.sin(a) * 0.9, math.sin(a) * 0.45)) * 0.55
            pts.append(toca(fora, ce, 0.008))
        poe(pts, 0.042 if k == 0 else 0.030, 0.012, 40 + k + l * 3, gomos=4)
# coroa de raízes quebradas nas costas e nos ombros
for i, (x, y, z, dx, dz) in enumerate([(-0.78, 0.14, 1.72, -0.28, 0.24), (-0.50, 0.26, 1.84, -0.14, 0.34), (-0.20, 0.30, 1.86, -0.05, 0.30), (0.26, 0.30, 1.78, 0.10, 0.30), (0.56, 0.24, 1.66, 0.20, 0.28), (0.80, 0.12, 1.56, 0.30, 0.18)]):
    poe([(x * 0.86, y, z - 0.18), (x, y + 0.02, z), (x + dx * 0.6, y + 0.04, z + dz * 0.45), (x + dx * 0.8 + R.uniform(-.06, .06), y, z + dz)], 0.060, 0.010, 60 + i)
raizes = junta(raizes)

# cristais: nos dedos, nos nós da mão e brotando dos ombros
cr = []
for l, ds in maos.items():
    for i, (b, m, f) in enumerate(ds):
        ax = (f - m) / np.linalg.norm(f - m)
        cr.append(cristal(f - ax * 0.05, f + ax * 0.13 + np.array((0, -0.03, 0)), 0.045, 6, 100 + i + l * 9))
        for k in range(3):
            q = m + (b - m) * (k * 0.45)
            d = np.array((R.uniform(-.35, .35), -0.75, 0.75 + R.uniform(-.2, .3)))
            d /= np.linalg.norm(d)
            cr.append(cristal(q, q + d * R.uniform(0.12, 0.19), R.uniform(0.024, 0.036), 5, 200 + i * 7 + k + l * 31))
for x, y, z, n, esp in [(-0.74, -0.10, 1.70, 6, 0.30), (0.72, -0.06, 1.60, 5, 0.24), (-0.98, -0.12, 1.10, 3, 0.13), (1.0, -0.10, 1.08, 3, 0.12), (-0.24, 0.10, 1.84, 3, 0.18)]:
    for k in range(n):
        g = np.array((math.copysign(1, x) * R.uniform(0.1, 0.9), R.uniform(-0.7, 0.15), R.uniform(0.7, 1.2)))
        g /= np.linalg.norm(g)
        q = np.array((x, y, z)) + np.array((R.uniform(-.13, .13), R.uniform(-.08, .08), -0.10))
        cr.append(cristal(q, q + g * (esp * R.uniform(0.7, 1.45) + 0.08), R.uniform(0.032, 0.062), 6, 300 + k * 3 + int(z * 50)))
cristais = junta(cr)

# ------------------------------------------------------------ materiais
def m_pedra():
    m = Material('pedra')
    q = m.quina()
    n1, n2 = m.barulho(3.2, 8, 0.65, 0.4), m.barulho(16, 8, 0.7)
    c = m.mistura(m.faixa(n1, 0.35, 0.68), cor('#2c2438'), cor('#5f566b'))
    c = m.mistura(m.faixa(n2, 0.45, 0.75, 0, 0.6), c, cor('#84788c'))
    c = m.mistura(m.faixa(q, 0.50, 0.56), c, cor('#9a8fa6'))             # quinas gastas
    c = m.mistura(m.faixa(q, 0.42, 0.485, 1, 0), c, cor('#08060c'))       # fundo escuro
    musgo = m.conta('MULTIPLY', m.faixa(m.barulho(2.1, 5, 0.6), 0.52, 0.62), 0.55)
    c = m.mistura(musgo, c, cor('#1f2a20'))
    br, rd, fd = m.atributo('brasa'), m.atributo('redor'), m.atributo('fenda')
    brasa = m.mistura(m.faixa(br, 0.15, 0.95), cor('#ff3a0c'), cor('#ffb04a'))
    f_brasa = m.conta('ADD', m.conta('MULTIPLY', m.faixa(br, 0.05, 1.0), 4.2), m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(rd, 0.25, 0.9), m.faixa(fd, 0.35, 0.95)), 2.6))
    veio = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, 0.45, 1.0), m.faixa(m.barulho(2.4, 4, 0.5), 0.50, 0.66)), 1.7)
    alt = m.conta('ADD', m.barulho(28, 8, 0.7), m.conta('MULTIPLY', m.barulho(90, 4, 0.6), 0.35))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, 0.3, 0.7, 0.62, 0.92), 'Normal': m.relevo(alt, 0.55, 0.02)})
    e1 = m.no('Emission', {'Color': brasa, 'Strength': f_brasa}).outputs[0]
    e2 = m.no('Emission', {'Color': cor('#8a3cff'), 'Strength': veio}).outputs[0]
    return m.liga(m.no('AddShader', {0: m.no('AddShader', {0: p.outputs[0], 1: e1}).outputs[0], 1: e2}).outputs[0])

objeto('corpo', corpo, m_pedra())
objeto('raizes', raizes, m_casca('#0d0809', '#33211f', '#7d5c50'))
objeto('cristais', cristais, m_cristal(), liso=False)
# a brasa dentro da cabeça
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, -0.16, 1.58))
o = bpy.context.object
o.scale = (0.10, 0.05, 0.30)
o.data.materials.append(m_luz('#ff9a38', 5))
luz('POINT', (0, -0.42, 1.58), (0, 0, 0), 5, '#ff6a24', 0.04)

estudio(alvo=(0, 0, 1.0), chave=620, enche=110)
fotografa(arg('saida', '/tmp/coisa.png'), int(arg('w', '860')), int(arg('h', '700')), (0, -0.1, 1.02), 2.80, int(arg('am', '40')), lado=float(arg('lado', '-13')), cima=float(arg('cima', '7')))
