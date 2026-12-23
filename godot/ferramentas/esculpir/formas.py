# As formas do Kravenox: galhos de espinhos em brasa e asas que brotam das costas dele.
# Segue a "evolução visual por níveis" da folha original do Rone
# (kravenox/arte/sprites/2026-09-23-lote-1/folha-humanoide-completa-evolucao-hud.jpg) e a
# regra do universo: a silhueta é fixa; a evolução acrescenta espinhos, marcas, aura e corrupção.
# As peças ficam ATRÁS do boneco, então servem para qualquer skin.
# Medidas: as da arte do jogo (480 x 600 pontos), 100 pontos = 1 unidade; x=0 no meio, z=0 nos pés.
# python formas.py --forma=9 --saida=f9.png [--w=1060 --am=48]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *

FORMA = int(arg('forma', '9'))
COR = {0: ('#ff1a08', '#ff5a18'), 1: ('#ff1a08', '#ff5a18'), 2: ('#ff1a08', '#ff5a18'), 3: ('#ff1808', '#ff6a1c'), 4: ('#ff0c24', '#ff3c58'), 5: ('#e80c50', '#ff38a8'), 6: ('#c80c90', '#b048ff'),
       7: ('#9a18e8', '#6a7cff'), 8: ('#ff2006', '#ff8a20'), 9: ('#ff1a04', '#ffb030')}[FORMA]
RS = np.random.RandomState(40 + FORMA)


def m_brasa(meio, ponta, forca=2.1, verniz=.25, reflexo=.5, pedra=('#0b080e', '#2a1f30', '#7a5c74')):
    """obsidiana rachada: preta na raiz, em brasa na ponta; veios acesos no caminho"""
    m = Material('brasa')
    q, n = m.quina(), m.barulho(5, 7, .62, .6)
    c = m.mistura(m.faixa(n, .32, .7), cor(pedra[0]), cor(pedra[1])); c = m.mistura(m.faixa(q, .505, .58), c, cor(pedra[2]))
    normal = m.relevo(m.barulho(22, 7, .66), .55, .02)
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n, .3, .7, .28, .55), 'Normal': normal, 'Coat Weight': verniz, 'Coat Roughness': .25, 'Specular IOR Level': reflexo})
    b = m.atributo('brasa')
    pos = m.no('NewGeometry').outputs['Position']
    vd = m.no('TexVoronoi', {'Vector': pos, 'Scale': 3.4, 'Randomness': 1.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']
    veio = m.conta('MULTIPLY', m.faixa(vd, 0.0, .030, 1.0, 0.0), m.faixa(b, .05, .40, .10, 1.0))
    quente = m.conta('ADD', m.conta('POWER', m.faixa(b, .42, 1.0), 1.5), m.conta('MULTIPLY', veio, .80))
    e = m.no('Emission', {'Color': m.mistura(m.faixa(b, .62, 1.0), cor(meio), cor(ponta)), 'Strength': m.conta('MULTIPLY', quente, forca)})
    return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])


def com_brasa(m, a, b):
    """a: calor na raiz da peça; b: calor na ponta"""
    v, f, at = m; return v, f, {'comp': at['comp'], 'brasa': np.clip(a + (b - a) * np.asarray(at['comp']), 0, 1)}


def galho(pts, r, semente, espinhos=9, tam=.42, quente=(0.0, .95), filhos=0, lado=0):
    """ramo torto com espinhos virados para a ponta. pts: (x, y, z)"""
    rs = np.random.RandomState(semente); L = [com_brasa(raiz(pts, [r, r * .86, r * .62, r * .34, .012], semente, 5, .13, 3.0, .10, 16, 16, .5), *quente)]
    c = curva(pts, 18); n = len(c); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    for k in range(espinhos):
        t = .14 + .80 * (k + rs.uniform(.1, .9)) / espinhos; i = int(t * (n - 1)); s = 1 if (k + lado) % 2 == 0 else -1
        nrm = np.array((-tg[i][2], rs.uniform(-.35, .35), tg[i][0])) * s; d = nrm * .80 + tg[i] * rs.uniform(.55, .95); d /= np.linalg.norm(d)
        comp = tam * (1.05 - .55 * t) * rs.uniform(.65, 1.25); rr = r * (1.0 - .62 * t); h = quente[0] + (quente[1] - quente[0]) * t
        L.append(com_brasa(espinho(c[i] - d * rr * .3, c[i] + d * comp, max(.022, rr * .62), tg[i] * comp * .14, 10, 9), h * .7, min(1, h + .35)))
    for k in range(filhos):
        t = .30 + .45 * (k + .5) / filhos; i = int(t * (n - 1)); s = 1 if (k + lado) % 2 else -1; nrm = np.array((-tg[i][2], .1, tg[i][0])) * s
        d = nrm * .62 + tg[i] * .78; comp = tam * rs.uniform(1.7, 2.5) * (1.1 - .5 * t); p0 = c[i]; p1 = p0 + d * comp * .55 + nrm * comp * .05; p2 = p0 + d * comp + tg[i] * comp * .22
        L += galho([p0, p1, p2], r * (1 - .6 * t) * .62, semente * 7 + k, 4, tam * .55, (h_ := quente[1] * t * .6, 1.0))
    return L


def pena(p0, p1, r, semente, arco=.35, quente=(.18, 1.0), dentes=5):
    """uma lâmina comprida da asa, curva, com dentes de espinho no fio de baixo"""
    rs = np.random.RandomState(semente); p0, p1 = np.array(p0, F), np.array(p1, F); d = p1 - p0; comp = np.linalg.norm(d); d /= comp; nrm = np.array((-d[2], 0, d[0]))
    if nrm[2] < 0: nrm = -nrm
    corpo = espinho(p0, p1, r, nrm * arco, 14, 22, .28); L = [com_brasa(corpo, *quente)]
    for k in range(dentes):
        t = .22 + .62 * (k + rs.uniform(.2, .8)) / dentes; q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * ((p0 + p1) / 2 + nrm * arco) + t * t * p1; h = quente[0] + (quente[1] - quente[0]) * t
        dd = -nrm * .72 + d * .80; dd /= np.linalg.norm(dd); cc = comp * rs.uniform(.12, .22) * (1.15 - .6 * t); L.append(com_brasa(espinho(q, q + dd * cc, r * (1 - t) * .55 + .018, d * cc * .10, 9, 8), h * .8, min(1, h + .3)))
    return L


def asa(esc, penas, semente, abre=0.0):
    """braço que sobe das costas e as lâminas em leque, a de cima mais longa"""
    L = []; e = lambda x, z, y=.45: ((.45 + (x - .45) * esc), y, 3.0 + (z - 3.0) * esc)
    ombro, cot, punho = e(.35, 3.0, .35), e(1.55, 4.55, .55), e(2.10, 6.05, .50)
    L += galho([ombro, e(1.05, 3.55, .5), cot, e(1.95, 5.35, .55), punho], .215 * esc ** .6, semente, 7, .34 * esc, (.02, .45))
    L += [com_brasa(espinho(punho, e(2.05, 7.35, .42), .13 * esc, (-.10 * esc, 0, .1), 14, 14), .35, 1.0)]
    pontas = [(3.25, 7.75), (3.75, 7.30), (4.20, 6.60), (4.38, 5.70), (4.25, 4.75), (3.80, 3.80), (3.10, 2.98)]; idx = np.linspace(0, len(pontas) - 1, penas).round().astype(int)
    for k, i in enumerate(idx):
        t = k / max(1, penas - 1); base = np.array(punho) * (1 - t) + np.array(e(1.30, 3.95, .55)) * t if t > 0 else np.array(punho); px, pz = pontas[i]
        L += pena(base, e(px + abre * (1 - t), pz + RS.uniform(-.12, .12), .30 + .25 * t), (.150 - .035 * t) * esc ** .7, semente * 11 + k, (.42 - .12 * t) * esc, (.12, 1.0), 6 - k // 2)
    return L


def cacos(n, caixa, tam, semente):
    """lascas soltas perto das pontas"""
    rs = np.random.RandomState(semente); L = []
    for k in range(n):
        x, z = rs.uniform(*caixa[0]), rs.uniform(*caixa[1]); a = rs.uniform(0, 6.28); c = tam * rs.uniform(.4, 1.2); d = np.array((math.cos(a), rs.uniform(-.3, .3), math.sin(a))) * c
        L.append(com_brasa(cristal(np.array((x, .3, z)) - d / 2, np.array((x, .3, z)) + d / 2, c * .20, 5, semente * 5 + k), .55, 1.0))
    return L


def par(f, *a, **k):
    """os dois lados: espelha, mas com outra semente (nada na natureza é igual dos dois lados)"""
    d = f(*a, **k); a2 = list(a)
    for i, x in enumerate(a2):
        if isinstance(x, int) and x > 100: a2[i] = x + 1000
    return d + [espelha(m) for m in f(*a2, **k)]


def laminas(raiz_, pontas, r, semente, arco=.30, dentes=4):
    """lâminas brotando de um ponto das costas: as mesmas das asas, que crescem a cada forma"""
    d = []
    for k, (px, pz) in enumerate(pontas):
        p0 = (raiz_[0] + .10 * (k % 2), .32 + .07 * k, raiz_[1] - .16 * k); d += pena(p0, (px + RS.uniform(-.06, .06), .26 + .05 * k, pz + RS.uniform(-.06, .06)), r * (1 - .05 * k), semente + k, arco * (1 - .12 * k), (.05, 1.0), dentes)
    return d


# para onde vão as pontas (x, z) das lâminas dos ombros e do quadril em cada forma
OMBRO = {2: [(2.45, 4.35), (2.75, 3.35)], 3: [(2.50, 4.85), (3.00, 3.85)], 4: [(2.45, 5.35), (3.10, 4.45), (3.25, 3.35)], 5: [(2.35, 5.85), (3.10, 5.05), (3.45, 4.05), (3.20, 3.10)],
         6: [(2.15, 6.40), (3.00, 5.75), (3.60, 4.80), (3.65, 3.75), (3.20, 2.90)]}
QUADRIL = {3: [(2.35, .45)], 4: [(2.95, 1.15), (2.45, .40)], 5: [(3.15, 1.20), (2.60, .35)], 6: [(3.45, 1.75), (3.20, .95), (2.60, .30)], 7: [(3.40, 1.70), (3.10, .90), (2.60, .30)], 8: [(3.45, 1.70), (3.20, .90), (2.60, .28)], 9: [(3.60, 1.90), (3.40, 1.00), (2.70, .25)]}


def laminas_da_forma():
    """as peças da forma FORMA: lista de malhas com os atributos comp e brasa"""
    L = []
    if FORMA in OMBRO: L += par(laminas, (.95, 3.10), OMBRO[FORMA], .150 + .008 * FORMA, 200 + FORMA * 10, .34, 3 + FORMA // 2)
    if FORMA in QUADRIL: L += par(laminas, (.85, 1.85), QUADRIL[FORMA], .135 + .004 * FORMA, 300 + FORMA * 10, -.16, 3 + FORMA // 3)
    if FORMA == 6: L += par(cacos, 6, ((2.2, 3.8), (3.4, 6.4)), .20, 701)
    if FORMA == 7: L += par(asa, .88, 5, 801); L += par(cacos, 6, ((2.6, 3.9), (3.4, 7.0)), .19, 706)
    if FORMA == 8: L += par(asa, .97, 6, 811); L += par(laminas, (.75, 3.9), [(1.35, 7.05)], .14, 861, -.18, 3); L += par(cacos, 8, ((2.6, 3.9), (3.0, 7.2)), .20, 711)
    if FORMA == 9: L += par(asa, 1.07, 7, 821, abre=.05); L += par(laminas, (.75, 3.9), [(1.45, 7.60), (.80, 6.90)], .15, 871, -.20, 3); L += par(cacos, 12, ((2.4, 4.4), (2.4, 7.9)), .24, 721)
    return [(v, f, {'comp': a['comp'], 'brasa': a['brasa']}) for v, f, a in L]


if __name__ == '__main__':
    L = laminas_da_forma()
    limpa(); objeto('formas', junta(L), m_brasa(*COR))
    luz('AREA', (-4.6, -5.5, 8.6), (0, 0, 3.6), 520, '#ffd9c0', 3.0); luz('AREA', (-6.5, 4.2, 5.0), (0, 0, 3.6), 1500, '#ff6a34', 2.2); luz('AREA', (6.5, 4.2, 5.4), (0, 0, 3.6), 1700, '#7c5cff', 2.2); luz('AREA', (2.5, -7, 1.0), (0, 0, 3.0), 120, '#b9a6ff', 4.0)
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#2a2030'); fu.inputs[1].default_value = .30
    # quadro: x de -5 a 5, z de -0.3 a 8.7 (1000 x 900 pontos da arte)
    W = int(arg('w', '1000')); fotografa(arg('saida', '/tmp/f.png'), W, int(W * .9), (0, 0, 4.2), 9.0, int(arg('am', '32')), 0.0, 0.0)
    print('forma', FORMA, 'pontos', sum(len(m[0]) for m in L))
