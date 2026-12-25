# As skins esculpidas do Kravenox (25/12/2026): o corpo inteiro de frente, na medida da arte do jogo, e andando em 3D na luta.
#   export KIT=/caminho/kravenox-jogar/kit-kravenox/herois/fonte
#   $PY skins3d.py --skin=ouro --frente=/tmp/s/ouro.png --anda=/tmp/s/ouro-anda [--uf=100 --af=26 --ua=28 --aa=12 --quadros=0,1,2,3,4,5,6,7,8]
# --frente: 100 pontos por unidade, sem perspectiva, com os pés na borda de baixo e x = 0 no meio (igual a assets/arte/kravenox.png)
# --anda:   PASTA/0.png a 7.png, uma volta completa de passos (dois passos), e 8.png parado; a câmera vê o lado esquerdo dele
# Depois: skins3d_acabamento.py recorta, contorna e grava em assets/skins.
from gente import *
import gente as G, mathutils
from esqueleto_kravenox import pesos_corpo, OSSOS, pontos

CENA, BOLAS = [], []      # [objeto, pontos em repouso, nome], [esfera de luz, lugar]
_obj, _bola, _bar = G.objeto, G.bola_de_luz, Material.barulho


def objeto(nome, m, mat, liso=True):
    o = _obj(nome, m, mat, liso); v = pontos(o); a = o.data.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.ravel()); CENA.append([o, v, nome]); return o


def bola_de_luz(pos, escala, mat, giro=(0, 0, 0)): o = _bola(pos, escala, mat, giro); BOLAS.append([o, np.array(pos, F)]); return o


def barulho(self, escala, detalhe=6.0, rug=.6, dist=0.0, vetor=None):
    """a textura fica presa ao corpo: quando ele anda, a mancha anda junto"""
    return _bar(self, escala, detalhe, rug, dist, vetor if vetor is not None else self.no('Attribute', attribute_name='repouso').outputs['Vector'])


G.objeto, G.bola_de_luz, Material.barulho = objeto, bola_de_luz, barulho


# ---------------------------------------------------------------- o passo
OSSOS2 = dict(OSSOS, capa=((0, .30, 3.25), (0, .9, .4), 'tronco'))
def eul(x=0, y=0, z=0): m = np.eye(4); m[:3, :3] = np.array(mathutils.Euler([math.radians(q) for q in (x, y, z)], 'XYZ').to_matrix()); return m
def desl(v): m = np.eye(4); m[:3, 3] = v; return m
def liso_(t): return t * t * (3 - 2 * t)


def perna(p, A=30.0, apoio=.56):
    """o pé manda: preso no chão no apoio, sai pela ponta, passa dobrado e pisa na frente. Devolve o giro da coxa e o do pé"""
    p %= 1.0
    if p < apoio: k = p / apoio; th = -A + 2 * A * k; return th, -th * .92 + 30 * max(0, (k - .72) / .28) ** 1.6
    k = (p - apoio) / (1 - apoio); th = A - 2 * A * liso_(k) - 24 * math.sin(math.pi * k); return th, -(A - 2 * A * liso_(k)) * .92 + 30 * (1 - k) ** 1.5 + 46 * math.sin(math.pi * k) ** 1.3 - 8 * k ** 4


def pose(fase):
    """as matrizes de cada osso; fase de 0 a 1 = dois passos; None = parado"""
    R = {n: np.eye(4) for n in OSSOS2}
    if fase is None: R['mao_e'], R['mao_d'], R['capa'] = eul(-6), eul(-6), eul(3)
    else:
        s = math.sin(2 * math.pi * (fase + .02)); e, d = perna(fase), perna(fase + .5)
        R['perna_e'], R['pe_e'], R['perna_d'], R['pe_d'] = eul(e[0]), eul(e[1]), eul(d[0]), eul(d[1])
        c = math.cos(2 * math.pi * fase); R['quadril'] = eul(0, 0, -6 * c); R['tronco'] = eul(6, 0, 13 * c); R['cabeca'] = eul(-4.5, 0, -7 * c)
        R['braco_e'], R['braco_d'] = eul(22 * c), eul(-22 * c); R['mao_e'], R['mao_d'] = eul(-14 + 8 * c), eul(-14 - 8 * c)
        for n, at in (('cauda1', .9), ('cauda2', 1.8), ('cauda3', 2.7)): R[n] = eul(0, 0, 3.5 * math.sin(2 * math.pi * fase - at) + (6 * c if n == 'cauda1' else 0))      # desfaz o giro do quadril
        R['capa'] = eul(11 + 3 * math.sin(4 * math.pi * fase)); R['asa_e'], R['asa_d'] = eul(0, 5 * s, 4 * c), eul(0, -5 * s, 4 * c)
    W = {}
    def mundo(n):
        if n not in W: a, _, pai = OSSOS2[n]; W[n] = (mundo(pai) if pai else np.eye(4)) @ desl(a) @ R[n] @ desl(-np.array(a, float))
        return W[n]
    return {n: mundo(n) for n in OSSOS2}


def pesos(nome, v):
    if nome.startswith('coroa') or nome in ('cortes', 'olhos', 'dentes'): return {'cabeca': np.ones(len(v))}
    if nome.startswith('capa'): t = np.clip((3.25 - v[:, 2]) / 1.3, 0, 1); t = t * t * (3 - 2 * t); return {'tronco': 1 - t, 'capa': t}
    if nome.startswith('asas'): return {'asa_e': (v[:, 0] < 0).astype(F), 'asa_d': (v[:, 0] >= 0).astype(F)}
    W = pesos_corpo(v); s = np.maximum(sum(W.values()), 1e-9); return {n: w / s for n, w in W.items()}


def move(v, W, M):
    h = np.c_[v, np.ones(len(v))]; o = np.zeros((len(v), 3))
    for n, w in W.items():
        k = w > 1e-4
        if k.any(): o[k] += w[k, None] * (h[k] @ M[n][:3].T)
    return o


def posa(fase, PES={}):
    if not PES:
        for o, v, n in CENA: PES[o.name] = pesos(n, v)
        for o, p in BOLAS: PES[o.name] = {'cabeca': np.ones(1)} if p[2] > 3.3 else pesos('luz', p[None])
    M = pose(fase); novos = [(o, move(v, PES[o.name], M)) for o, v, _ in CENA]; chao = min(q[:, 2].min() for (o, q), c in zip(novos, CENA) if c[2] == 'corpo')
    for o, q in novos: q[:, 2] -= chao; o.data.vertices.foreach_set('co', q.astype(F).ravel()); o.data.update()
    for o, p in BOLAS: q = move(p[None], PES[o.name], M)[0]; q[2] -= chao; o.location = q


# ---------------------------------------------------------------- os corpos
def luzes(forca=1.0, contra=('#ff5a28', '#7c50ff'), chave='#fff6f0', mundo='#3c3844', f_mundo=.55):
    luz('AREA', (-3.0, -7.4, 9.4), (0, .3, 3.2), 2100 * forca, chave, 4.5); luz('AREA', (2.8, -8.0, 3.0), (0, .3, 3.2), 520 * forca, '#efe8ff', 5.0); luz('AREA', (-5.6, 6.2, 5.0), (0, .3, 3.2), 2500, contra[0], 1.6); luz('AREA', (5.6, 6.2, 5.4), (0, .3, 3.2), 2700, contra[1], 1.6)
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor(mundo); fu.inputs[1].default_value = f_mundo


def nu(pele, olho, espinhos, dentes=None):
    """o corpo do Kravenox sem roupa, todo de um material"""
    ps = corpo_kx(); objeto('corpo', ps['corpo'], pele); objeto('dentes', ps['dentes'], dentes or m_osso('#5c5450', '#d8cfc0')); objeto('olhos', ps['olhos'], olho); objeto('espinhos', ps['espinhos'], espinhos); return ps['corpo'][0]


def pele_v(m): return m.no('Attribute', attribute_name='repouso').outputs['Vector']
def rachas(m, escala, larg, solta=.85, torce=.35):
    """linhas de rachadura: 1 no meio da linha, 0 fora"""
    v = m.no('VectorMath', {0: pele_v(m), 1: m.no('VectorMath', {0: m.no('TexNoise', {'Scale': 2.2, 'Detail': 4, 'Vector': pele_v(m)}).outputs[1], 1: (torce,) * 3}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    d = m.no('TexVoronoi', {'Vector': v, 'Scale': escala, 'Randomness': solta}, feature='DISTANCE_TO_EDGE').outputs['Distance']; return m.faixa(d, 0.0, larg, 1.0, 0.0)


def gelo():
    """gelo de verdade: azul fundo no corpo, geada nas quinas, espinhos de cristal e pingentes"""
    m = Material('gelo'); n1, n2, n3 = m.barulho(2.4, 7, .6, .9), m.barulho(13, 8, .7), m.barulho(70, 4, .6); q = m.quina(); fr = m.no('LayerWeight', {'Blend': .38}).outputs['Facing']
    x = m.mistura(m.faixa(n1, .30, .68), cor('#0a3e6c'), cor('#6cc4ee')); r = rachas(m, 1.5, .030); x = m.mistura(m.conta('MULTIPLY', r, .55), x, cor('#e8fbff')); x = m.mistura(m.faixa(n2, .54, .74, 0, .70), x, cor('#d6f2ff')); x = m.mistura(m.faixa(q, .503, .55), x, cor('#ffffff')); x = m.mistura(m.faixa(q, .42, .49, .85, 0), x, cor('#052238'))
    p = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n2, .3, .72, .05, .40), 'IOR': 1.31, 'Transmission Weight': .22, 'Coat Weight': .9, 'Coat Roughness': .03, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', n3, .25)), .30, .02), 'Emission Color': cor('#4cc0ff'), 'Emission Strength': m.conta('ADD', m.conta('MULTIPLY', fr, .30), .05)})
    v = nu(m.liga(p.outputs[0]), m_luz('#a8f4ff', 5), m_cristal('#1c6ea8', '#e4fbff', .30, .45, .10, .45), m_simples('#e8f8ff', .12, 0, None, 1)); rs = np.random.RandomState(5); L = []
    for l in (-1, 1):
        for k in range(9): t = rs.uniform(0, 1); x_, z_ = (1.12 + .62 * t) * l, 2.78 - .62 * t; y_ = rs.uniform(-.25, .20); L.append(espinho((x_, y_, z_ + .02), (x_ + .02 * l, y_, z_ - rs.uniform(.22, .55)), .060, (0, 0, 0), 9, 6))      # pingentes dos braços
    for k in range(9): x_ = -.80 + .20 * k; L.append(espinho((x_, frente_de(v, x_, 3.32) + .04, 3.30), (x_, frente_de(v, x_, 3.32) + .02, 3.30 - (.42 if k % 2 else .24) * rs.uniform(.8, 1.2)), .055, (0, 0, 0), 9, 6))      # e do queixo
    for a, b, h, w in ((-1.30, 3.02, .80, .17), (-1.62, 2.84, .62, .14), (1.34, 3.04, .86, .17), (1.66, 2.82, .58, .13), (-1.02, 3.10, .55, .12), (1.06, 3.12, .52, .12)): L.append(cristal((a, .10, b - .05), (a * 1.18, .16, b + h), w, 6, int(abs(a) * 100)))      # cristais nos ombros
    objeto('gelo', junta([(p_[0], p_[1], {'comp': np.asarray(p_[2].get('comp', np.zeros(len(p_[0]))), F)}) for p_ in L]), m_cristal('#2a86c4', '#f0fdff', .22, .5, .12, .5)); luzes(1.05, ('#58d0ff', '#9c8cff'), '#f4fbff', '#2c4458', .7)


def ouro():
    """ouro maciço, martelado e polido, com rubis"""
    m = Material('ouro'); n1, n2 = m.barulho(3.0, 6, .6, .4), m.barulho(20, 6, .6); q = m.quina(); mar = m.no('TexVoronoi', {'Vector': pele_v(m), 'Scale': 7.5, 'Randomness': 1.0}, feature='SMOOTH_F1').outputs['Distance']
    x = m.mistura(m.faixa(n1, .3, .7), cor('#b06a10'), cor('#f0b23a')); x = m.mistura(m.faixa(q, .503, .56), x, cor('#fff0b0')); x = m.mistura(m.faixa(q, .40, .492, 1, 0), x, cor('#3a1c04'))
    v = nu(m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': 1.0, 'Roughness': m.faixa(n2, .3, .7, .17, .34), 'Coat Weight': .4, 'Coat Roughness': .08, 'Normal': m.relevo(m.conta('ADD', m.conta('MULTIPLY', mar, .9), m.conta('MULTIPLY', n2, .15)), .22, .03)}).outputs[0]), m_luz('#ff1c2c', 2.6), m_simples('#ffd86a', .14, 1.0), m_simples('#fff4d0', .2, .9))
    L = [cristal((x_, frente_de(v, x_, z_) + .05, z_), (x_, frente_de(v, x_, z_) - .10, z_), r, 8, k, .5, .85) for k, (x_, z_, r) in enumerate(((0, 2.62, .15), (-.50, 2.60, .085), (.50, 2.60, .085), (0, 4.98, .12)))]; objeto('rubis', junta([(p[0], p[1], {'comp': np.full(len(p[0]), .8, F)}) for p in L]), m_cristal('#5a0010', '#ff2440', .35, .5, .2, .3)); luzes(1.0, ('#ffb040', '#ff6a50'), '#fff4e0', '#5a4a3a', .8)


def sombrio():
    """o Vazio: pedra negra rachada de luz roxa, com ametistas brotando"""
    m = Material('vazio'); n1, n2 = m.barulho(3.4, 7, .6, .5), m.barulho(30, 7, .7); q = m.quina(); r = rachas(m, 1.25, .034); f = m.faixa(m.barulho(1.6, 3, .5), .42, .62)
    x = m.mistura(m.faixa(n1, .3, .7), cor('#0a0612'), cor('#2a1a40')); x = m.mistura(m.faixa(q, .503, .56), x, cor('#7a58a8')); x = m.mistura(m.faixa(q, .41, .49, .9, 0), x, cor('#030106'))
    p = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n2, .3, .7, .30, .58), 'Coat Weight': .25, 'Normal': m.relevo(m.conta('SUBTRACT', n2, m.conta('MULTIPLY', r, 1.6)), .5, .02), 'Emission Color': cor('#a040ff'), 'Emission Strength': m.conta('MULTIPLY', m.conta('MULTIPLY', r, f), 7.0)})
    v = nu(m.liga(p.outputs[0]), m_luz('#e0b0ff', 5), m_cristal('#1c0644', '#a050ff', .55, .4, .10, .3), m_simples('#c8b4e8', .3)); L = []; rs = np.random.RandomState(11)
    for a, b, h, w, i in ((-1.34, 3.00, 1.05, .20, .30), (-1.66, 2.84, .72, .16, .46), (-1.08, 3.12, .70, .14, .12), (1.38, 3.02, 1.12, .20, .30), (1.70, 2.82, .70, .15, .46), (1.10, 3.14, .74, .14, .12), (-1.86, 2.30, .46, .11, .5), (1.88, 2.28, .50, .11, .5)): L.append(cristal((a, .08, b - .08), (a + i * h * np.sign(a), .20, b + h), w, 6, int(abs(a) * 77)))
    objeto('ametistas', junta([(p_[0], p_[1], {'comp': np.asarray(p_[2].get('comp', np.zeros(len(p_[0]))), F)}) for p_ in L]), m_cristal('#240a58', '#b468ff', .60, .45, .12, .35)); luzes(1.0, ('#b050ff', '#5a5cff'), '#f6f0ff', '#2c2440', .6)


def m_espinho_brasa(c0='#120a08', meio='#ff2a04', ponta='#ff9a20', forca=1.7):
    m = Material('ebrasa'); t = m.atributo('comp'); x = m.mistura(m.faixa(t, .25, .95), cor(meio), cor(ponta)); return m.liga(m.no('BsdfPrincipled', {'Base Color': m.mistura(m.faixa(t, .1, .6), cor(c0), cor('#4a1408')), 'Roughness': .5, 'Emission Color': x, 'Emission Strength': m.faixa(t, .30, 1.0, 0, forca), 'Normal': m.relevo(m.barulho(26, 6, .65), .3, .01)}).outputs[0])


def brasa():
    """carvão em brasa: cinza por fora, fogo no fundo das dobras e nas pontas"""
    m = Material('brasa'); n1, n2 = m.barulho(3.2, 8, .66, .7), m.barulho(24, 8, .72); q = m.quina(); q2 = m.faixa(q, .445, .490, 1, 0); r = rachas(m, 2.6, .022, 1.0, .6); f = m.faixa(n1, .46, .66)
    x = m.mistura(m.faixa(n1, .28, .62), cor('#3c3230'), cor('#0e0908')); x = m.mistura(m.faixa(q, .505, .56), x, cor('#7a6a62')); br = m.conta('ADD', m.conta('MULTIPLY', q2, 1.2), m.conta('MULTIPLY', m.conta('MULTIPLY', r, f), 1.5))
    p = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n2, .3, .7, .66, .92), 'Normal': m.relevo(m.conta('SUBTRACT', n2, m.conta('MULTIPLY', r, .9)), .75, .03), 'Emission Color': m.mistura(m.faixa(br, .2, 1.6), cor('#ff2204'), cor('#ff8a20')), 'Emission Strength': m.conta('MULTIPLY', br, 1.5)})
    nu(m.liga(p.outputs[0]), m_luz('#ffc23a', 7), m_espinho_brasa(), m_simples('#e8c8a0', .5)); luz('POINT', (0, -1.6, 1.0), (0, 0, 0), 18, '#ff5a1c', .4); luzes(.8, ('#ff5a14', '#ff9a3c'), '#fff0e4', '#3a2a28', .55)


def marmore():
    """estátua de mármore branco, com veios de ouro onde rachou"""
    m = Material('marmore'); n1, n2 = m.barulho(1.7, 9, .66, 1.6), m.barulho(40, 5, .6); q = m.quina(); ve = m.faixa(m.conta('ABSOLUTE', m.conta('SUBTRACT', m.barulho(1.15, 6, .55, 1.9), .5)), .004, .050, 1, 0); r = rachas(m, .95, .018, 1.0, .5)
    x = m.mistura(m.faixa(n1, .36, .66), cor('#f4f1ec'), cor('#cfccd2')); x = m.mistura(m.conta('MULTIPLY', ve, .55), x, cor('#77747f')); x = m.mistura(m.faixa(q, .40, .492, .75, 0), x, cor('#6a6470')); o = m.faixa(r, .25, .7); x = m.mistura(o, x, cor('#e8a838'))
    p = m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': o, 'Roughness': m.conta('ADD', .20, m.conta('MULTIPLY', o, .06)), 'Subsurface Weight': .10, 'Coat Weight': .5, 'Coat Roughness': .08, 'Normal': m.relevo(m.conta('SUBTRACT', m.conta('MULTIPLY', n2, .1), m.conta('MULTIPLY', r, .7)), .4, .02)})
    nu(m.liga(p.outputs[0]), m_luz('#ffc64a', 4), m_simples('#f0b848', .18, 1.0), m_simples('#f4e4c0', .25)); luzes(.72, ('#ffcf80', '#a8b8ff'), '#fffaf2', '#4a4852', .7)


# ---------------------------------------------------------------- com armadura e coroa
def coroa_de(n, alto, baixo, r, abre, sem=1, aro=.10, treme=.05):
    rs = np.random.RandomState(sem); L = [tubo([(1.19 * math.cos(q), 1.07 * math.sin(q) - .02, 5.03 + dz + .10 * abs(math.cos(q))) for q in np.linspace(0, 2 * np.pi, 61)], [a_, a_], 12, 3) for dz, a_ in ((0, aro), (.17, aro * .55), (-.13, aro * .55))]; P = []
    for i in range(n): q = 2 * math.pi * i / n - math.pi / 2; d = np.array((math.cos(q), math.sin(q), 0)); b = np.array((d[0] * 1.19, d[1] * 1.07 - .02, 5.05 + .10 * abs(d[0]))); h = (alto if i % 2 == 0 else baixo) * rs.uniform(1 - treme, 1 + treme); L.append(espinho(b, b + d * abre * h + np.array((0, 0, h)), r, tuple(d * .04))); P.append((b, d, h))
    return junta([(v, f, {'comp': np.asarray(at.get('comp', np.zeros(len(v))), F)}) for v, f, at in L]), P


def gemas(P, c0, c1, r=.10, salta=.10):
    L = [cristal(b + d * .02, b + d * (.02 + salta * 1.6), r, 8, i, .5, .85) for i, (b, d, h) in enumerate(P)]; objeto('coroa_gemas', junta([(p[0], p[1], {'comp': np.full(len(p[0]), .8, F)}) for p in L]), m_cristal(c0, c1, .5, .5, .25, .3))


def reiouro():
    """O Primeiro Rei (Livro II, cap. 6), na pele do Kravenox: armadura dourada antiga, capa vermelha e a coroa"""
    c, P = coroa_de(14, 1.05, .60, .13, .16, 4); kx(('#1a1210', '#3a2a24', '#7a6456'), m_luz('#ffc23a', 5), m_osso('#4a3420', '#f0d090'), m_metal('#4a2a08', '#a86e1e', '#ffdc88', '#6a1410', .050, .26, .95), m_pano('#4a0a0c', '#8e181a', '#d8504a', '#c0902e', '#2a0506'), (c, m_simples('#e8b040', .20, 1.0)), '#c89a5a', None, 1.0, ('#ffb040', '#ff4a30')); gemas(P[::2], '#5a0010', '#ff2440')


def reibranco():
    """O Último Rei (Livro II, cap. 3), na pele do Kravenox: armadura branca e pontas altas de luz fria"""
    c, P = coroa_de(12, 1.50, .72, .115, .10, 6, .085); kx(('#1a1e2a', '#3a4256', '#7c88a4'), m_luz('#a8e0ff', 6), m_osso('#6a7488', '#f4f8ff'), m_metal('#8a94a6', '#dce4f0', '#ffffff', '#4a90ff', .050, .20, .55, acende=('#7cc4ff', 1.6)), m_pano('#8c98b4', '#c8d4ea', '#ffffff', '#5a8ce0', '#4a566e'), (c, m_simples('#eef4ff', .16, .6, ('#9cd0ff', .25))), '#9cc8ff', None, .86, ('#7cc4ff', '#b0a0ff')); gemas(P[::2], '#0a4aa0', '#a0e0ff')


def asa_de_corvo(l):
    """uma asa aberta: o osso sobe do ombro, e as penas abrem em leque em três fileiras"""
    rs = np.random.RandomState(31 if l > 0 else 32); L = []; osso = curva([(.50 * l, .60, 3.00), (1.15 * l, .92, 4.05), (1.95 * l, 1.05, 4.95), (2.55 * l, 1.05, 5.25)], 14); L.append(tubo(list(osso), [.17, .17, .13, .07], 12, 2)); n = len(osso)
    for k0, q, c0, c1, w, rec in ((.12, 15, 1.25, 2.20, .34, .12), (.08, 13, .90, 1.40, .30, .02), (.05, 11, .50, .78, .25, -.08)):
        for i in range(q):
            t = k0 + (1 - k0) * i / (q - 1); b = osso[min(n - 1, int(t * (n - 1)))] + np.array((0, rec, 0)); g = math.radians(np.interp(t, [0, .45, .8, 1], [-98, -72, -30, 26]) + rs.uniform(-2, 2)); c_ = np.interp(t, [0, .5, .85, 1], [c0 * .75, c0, c1, c1 * .92]); d = np.array((math.cos(g) * l, .06, math.sin(g))); s = np.array((-math.sin(g) * l, 0, math.cos(g)))
            L.append(mecha([b, b + d * c_ * .35 + s * .02, b + d * c_ * .75, b + d * c_], [w * .45, w, w * .80, .02], .16, 9, 14, lambda p: np.array((0, 1, 0), F)))
    return L


def reiasas():
    """O Rei das Asas (Livro II, cap. 4), na pele do Kravenox: armadura de corvo e asas negras"""
    L = asa_de_corvo(-1) + asa_de_corvo(1); m = Material('pena'); n = m.barulho(9, 6, .62); q = m.quina(); x = m.mistura(m.faixa(n, .3, .7), cor('#04030a'), cor('#121024')); x = m.mistura(m.faixa(q, .503, .55), x, cor('#4a4290')); objeto('asas', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in L]), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .46, 'Specular IOR Level': .35, 'Normal': m.relevo(m.barulho(50, 4, .6), .25, .01)}).outputs[0]))
    c, P = coroa_de(11, .98, .50, .10, .30, 8, .08); kx(('#100e18', '#28243a', '#5a527c'), m_luz('#d8d0ff', 6), m_osso('#1c1830', '#8078b8'), m_metal('#0e0c18', '#2a2646', '#8a80d0', '#8c7cff', .045, .24, .9, acende=('#8c70ff', 1.0)), m_pano('#0c0a16', '#221e38', '#544c80', '#3a3068', '#060510'), (c, m_simples('#2c2648', .25, .9)), '#7a70b8', None, 1.05, ('#8c70ff', '#5a7cff')); gemas(P[::2], '#2a0a6a', '#a070ff')


def rubra():
    """A Coroa Rubra, só do Pacote do Apoiador: coroa de rubis e um coração de fogo no peito"""
    c, P = coroa_de(12, .42, .26, .10, .20, 2, .095); kx(('#121014', '#2a262e', '#645c68'), m_luz('#ff2a1c', 3), m_osso('#2a1c20', '#c8b8b4'), m_metal('#1c1216', '#3a262c', '#b89090', '#d89a34', .055, .26, .9), m_pano('#3a0508', '#7c0e16', '#d03a3c', '#d89a34', '#200305'), (c, m_simples('#e0a43c', .2, 1.0)), '#8a5a58', None, 1.0, ('#ff3a28', '#ff8a4a'))
    L = [cristal(b, b + d * .30 * k + np.array((0, 0, 1.30 * k)), .155 * k, 6, i, .66, .72) for i, (b, d, h) in enumerate(P) for k in [(1.0 if i % 2 == 0 else .62)]]; v = corpo_kx()['corpo'][0]; L.append(cristal((0, -1.10, 2.60), (0, -1.42, 2.60), .26, 8, 3, .45, .85)); objeto('coroa_rubis', junta([(p[0], p[1], {'comp': np.asarray(p[2].get('comp', np.zeros(len(p[0]))), F)}) for p in L[:-1]]), m_cristal('#4a000c', '#ff2034', .65, .55, .22, .35)); objeto('coracao', (L[-1][0], L[-1][1], {'comp': np.full(len(L[-1][0]), .9, F)}), m_cristal('#6a0010', '#ff3040', 1.6, .6, .5, .2))


SKINS = dict(gelo=gelo, ouro=ouro, sombrio=sombrio, brasa=brasa, marmore=marmore, espinhos=reiespinhos, futuro=kfuturo, ossos=reimundo, silencio=silenciorosto, reiouro=reiouro, reibranco=reibranco, reiasas=reiasas, rubra=rubra)


# trajes da família: a mesma escultura das conversas, na câmera das figuras da família (figuras_irmaos.py)
TRAJES = {'thornox-ossos': coroado, 'thornox-ausencia': outrothornox}


def foto(saida, larg, alt, centro, hv, am, lado=0.0, cima=0.0, orto=True, exposicao=0.0):
    s = bpy.context.scene; o = bpy.data.objects.get('cam')
    if not o: o = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(o); s.camera = o
    c = o.data; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 90; c.type = 'ORTHO' if orto else 'PERSP'; c.ortho_scale = hv; c.clip_end = 200; a, b = math.radians(lado), math.radians(cima); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); o.location = Vector(centro) + d * (hv * 3.75); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = am; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 24; s.cycles.use_adaptive_sampling = True; r.film_transparent = True; r.resolution_x, r.resolution_y = larg, alt; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; s.view_settings.exposure = exposicao; r.filepath = saida; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    limpa()
    if arg('skin') in TRAJES: TRAJES[arg('skin')](); fotografa(arg('frente'), 1000, 1000, (0, 0, 4.60), 11.2, int(arg('af', '26')), -17.0, 2.0); sys.exit()
    SKINS[arg('skin')]()
    if arg('frente'): U = float(arg('uf', '100')); foto(arg('frente'), int(9.2 * U), int(7.6 * U), (0, 0, 3.8), 7.6, int(arg('af', '26')))      # x de -4,6 a 4,6 e z de 0 a 7,6
    if arg('anda'):
        os.makedirs(arg('anda'), exist_ok=True); U = float(arg('ua', '28'))
        for k in [int(q) for q in arg('quadros', '0,1,2,3,4,5,6,7,8').split(',')]: posa(None if k == 8 else k / 8); foto('%s/%d.png' % (arg('anda'), k), int(9.4 * U), int(7.8 * U), (0, .35, 3.55), 7.8, int(arg('aa', '12')), -46.0, 7.0, True, .25)
