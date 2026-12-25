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


# ---- as de conquista, evento e Passe (refeitas em 25/12: quem ganha jogando merece o mesmo capricho)
def xyz(m, k): return m.no('SeparateXYZ', {'Vector': pele_v(m)}).outputs[k]
def ent(m, **e): return m.liga(m.no('BsdfPrincipled', {k.replace('_', ' '): v for k, v in e.items()}).outputs[0])
def pele_base(m, c0, c1, claro, fundo='#030204', esc=3.2, det=7): n = m.barulho(esc, det, .62, .5); q = m.quina(); x = m.mistura(m.faixa(n, .3, .7), cor(c0), cor(c1)); x = m.mistura(m.faixa(q, .503, .56), x, cor(claro)); return m.mistura(m.faixa(q, .41, .492, .9, 0), x, cor(fundo))
def celula(m, escala, solta=1.0): v = m.no('TexVoronoi', {'Vector': pele_v(m), 'Scale': escala, 'Randomness': solta}, feature='F1'); return v.outputs['Color'], v.outputs['Distance']
def beira(m, b=.45): return m.no('LayerWeight', {'Blend': b}).outputs['Facing']
def pontinhos(m, escala, r0, r1, corte=(.42, .58)): _, d = celula(m, escala); return m.conta('MULTIPLY', m.faixa(d, r1, r0), m.faixa(m.barulho(2.7, 2, .5), *corte))
def soma(m, *l): x = l[0]; [x := m.conta('ADD', x, y) for y in l[1:]]; return x


def desenho(m, nome, colorido=False):
    """um desenho de desenhos.py projetado no corpo: a frente vê (x, z); os lados veem a faixa dos braços, para o que está no peito não se repetir"""
    im = bpy.data.images.load('%s/desenhos/%s.png' % (os.path.dirname(os.path.abspath(__file__)), nome), check_existing=True); im.colorspace_settings.name = 'sRGB' if colorido else 'Non-Color'
    s = m.no('SeparateXYZ', {'Vector': pele_v(m)}).outputs; n = m.conta('ABSOLUTE', m.no('SeparateXYZ', {'Vector': m.no('NewGeometry').outputs['Normal']}).outputs[0]); L = []
    for u in (s[0], m.conta('ADD', s[1], 1.7)): L.append(m.no('TexImage', {'Vector': m.no('CombineXYZ', {'X': m.conta('MULTIPLY_ADD', u, 1 / 6, .5), 'Y': m.conta('MULTIPLY', s[2], 1 / 6)}).outputs[0]}, image=im, extension='EXTEND', interpolation='Cubic').outputs[0])
    return m.mistura(m.faixa(n, .72, .86), L[0], L[1])


def lapida(malha, faces):
    """corta a malha em poucas faces retas, como um cristal lapidado"""
    v, f = np.asarray(malha[0]), np.asarray(malha[1]); me = bpy.data.meshes.new('bruto'); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('bruto', me); bpy.context.scene.collection.objects.link(o); k = o.modifiers.new('lapida', 'DECIMATE'); k.ratio = faces / len(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); V, A = np.array([tuple(x.co) for x in q.vertices], F), np.array([tuple(x.vertices) for x in q.polygons if len(x.vertices) == 3]); e.to_mesh_clear(); bpy.data.objects.remove(o); return V, A, {'comp': np.zeros(len(V), F)}


def nu_lapidado(pele, olho, espinhos, faces, dentes): ps = corpo_kx(); objeto('corpo', lapida(ps['corpo'], faces), pele, False); objeto('dentes', ps['dentes'], dentes); objeto('olhos', ps['olhos'], olho); objeto('espinhos', ps['espinhos'], espinhos); return ps['corpo'][0]
def face(m, a, b, c): return m.conta('FRACT', m.conta('ADD', m.no('VectorMath', {0: m.no('NewGeometry').outputs['True Normal'], 1: (a, b, c)}, operation='DOT_PRODUCT').outputs['Value'], 7.0))      # um número por faceta
def aresta(m, w): return m.no('Wireframe', {'Size': w}).outputs[0]


def ceu(faixas):
    """o mundo que os metais refletem: [(altura de -1 a 1, cor)...]; só o reflexo muda, a luz das lâmpadas é a mesma"""
    nt = bpy.context.scene.world.node_tree; fu = nt.nodes.get('Background') or [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; co, se, ra = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(co.outputs['Generated'], se.inputs[0]); mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value, mp.inputs[2].default_value = -1, 1; nt.links.new(se.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], ra.inputs[0]); nt.links.new(ra.outputs[0], fu.inputs[0]); e = ra.color_ramp.elements
    while len(e) < len(faixas): e.new(.5)
    for k, (h, c) in enumerate(faixas): e[k].position = (h + 1) / 2; e[k].color = cor(c)


def cristais_nos_ombros(mat, tam=1.0, sem=11):
    L = []
    for a_, b, h, w, i in ((-1.34, 3.00, 1.00, .19, .30), (-1.66, 2.84, .70, .15, .46), (-1.08, 3.12, .66, .13, .12), (1.38, 3.02, 1.06, .19, .30), (1.70, 2.82, .68, .15, .46), (1.10, 3.14, .70, .13, .12)): L.append(cristal((a_, .08, b - .08), (a_ + i * h * np.sign(a_) * tam, .20, b + h * tam), w * tam, 6, int(abs(a_) * 77) + sem))
    objeto('cristais', junta([(p[0], p[1], {'comp': np.asarray(p[2].get('comp', np.zeros(len(p[0]))), F)}) for p in L]), mat)


def eclipse():
    m = Material('eclipse'); f = beira(m, .30); x = pele_base(m, '#050406', '#15110e', '#4a3418'); c = m.mistura(m.faixa(f, .55, 1.0), cor('#ff7a10'), cor('#fff0b0')); mat = ent(m, Base_Color=x, Roughness=.55, Emission_Color=c, Emission_Strength=m.conta('MULTIPLY', m.faixa(f, .42, .95), 4.2), Normal=m.relevo(m.barulho(26, 7, .7), .35, .015)); nu(mat, m_luz('#ffd060', 7), mat, m_simples('#ffcf70', .3, .6)); luzes(.55, ('#ffb030', '#ff8a20'), '#ffe8c8', '#201a18', .3)


def magma():
    """crosta de basalto boiando na lava: fria na cabeça, cada vez mais aberta para as mãos e os pés"""
    m = Material('magma'); v = m.no('VectorMath', {0: pele_v(m), 1: m.no('VectorMath', {0: m.no('TexNoise', {'Scale': 2.6, 'Detail': 6, 'Roughness': .65, 'Vector': pele_v(m)}).outputs[1], 1: (.75,) * 3}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]; d = m.no('TexVoronoi', {'Vector': v, 'Scale': 1.75, 'Randomness': 1.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']; z = xyz(m, 2)
    larg = m.conta('MULTIPLY', m.faixa(z, 4.6, .3, .05, 1.0), m.faixa(m.barulho(1.1, 3, .5), .34, .66, .07, .155)); fundo = m.conta('SUBTRACT', larg, d); r = m.faixa(fundo, -.012, .030); r2 = m.faixa(fundo, .0, .13); r3 = m.conta('MULTIPLY', rachas(m, 4.6, .035, 1.0, .5), m.faixa(z, 4.4, 1.2, .0, .55))
    n = m.barulho(9, 9, .72); x = pele_base(m, '#0e0a0a', '#2c2020', '#6a5044', '#040202', 4.0); fogo = m.mistura(m.conta('MULTIPLY', r2, m.faixa(m.barulho(6, 5, .6), .3, .7, .5, 1.0)), cor('#d81402'), cor('#ff9a1c'))
    mat = ent(m, Base_Color=x, Roughness=.82, Emission_Color=fogo, Emission_Strength=soma(m, m.conta('MULTIPLY', r, .75), m.conta('MULTIPLY', r2, .85), m.conta('MULTIPLY', r3, .8)), Normal=m.relevo(m.conta('SUBTRACT', m.conta('MULTIPLY', n, .8), m.conta('MULTIPLY', r, 1.6)), .95, .06)); nu(mat, m_luz('#ffc83a', 8), m_espinho_brasa('#140a08', '#ff3a06', '#ffb040', 2.4), m_simples('#e8c090', .5)); luz('POINT', (0, -2.0, .5), (0, 0, 0), 26, '#ff5a14', .6); luzes(.75, ('#ff5a14', '#ffa040'), '#fff0e0', '#34241e', .45)


def essencia():
    """o corpo inteiro lapidado num cristal de Essência, com a luz por dentro"""
    m = Material('essencia'); a, b = face(m, 3.1, 5.7, 2.3), face(m, 4.7, 1.9, 6.1); f = beira(m, .4); x = m.mistura(a, cor('#16045a'), cor('#7a28f0')); x = m.mistura(m.faixa(b, .80, 1.0), x, cor('#d08cff')); w = aresta(m, .007); x = m.mistura(m.conta('MULTIPLY', w, .55), x, cor('#f4e4ff'))
    mat = ent(m, Base_Color=x, Roughness=.05, IOR=1.6, Transmission_Weight=.22, Coat_Weight=1.0, Coat_Roughness=.02, Emission_Color=x, Emission_Strength=soma(m, .06, m.conta('MULTIPLY', m.conta('POWER', b, 2.0), .50), m.conta('MULTIPLY', f, .34), m.conta('MULTIPLY', w, .5))); cr = m_cristal('#3a10a0', '#e0b8ff', .6, .5, .2, .3); nu_lapidado(mat, m_luz('#ffe8ff', 8), cr, 1300, m_simples('#f0e0ff', .15, 0, None, 1)); cristais_nos_ombros(cr, 1.1); luzes(.95, ('#d060ff', '#6a8cff'), '#f8f0ff', '#2c2050', .6)


def galaxia():
    m = Material('galaxia'); n1, n2 = m.barulho(.85, 8, .62, 1.6), m.barulho(1.4, 7, .6, 2.2); x = m.mistura(m.faixa(n1, .34, .68), cor('#04061e'), cor('#2438a8')); x = m.mistura(m.faixa(n2, .52, .72), x, cor('#b03ac8')); x = m.mistura(m.faixa(m.barulho(1.1, 7, .6, 1.2), .60, .76), x, cor('#ffb0d8')); s = soma(m, pontinhos(m, 6.5, .03, .11, (.36, .5)), pontinhos(m, 13.0, .03, .10, (.4, .52))); mat = ent(m, Base_Color=x, Roughness=.09, Coat_Weight=1.0, Coat_Roughness=.03, Emission_Color=m.mistura(s, x, cor('#f4f6ff')), Emission_Strength=soma(m, .42, m.conta('MULTIPLY', s, 7.0), m.conta('MULTIPLY', beira(m, .4), .35))); nu(mat, m_luz('#e8f4ff', 8), mat, m_simples('#dfe6ff', .2)); luzes(.85, ('#7a8cff', '#e070ff'), '#f2f4ff', '#1c2050', .6)


def pergaminho():
    """papel velho com a primeira página do livro escrita no corpo; as pontas chamuscadas"""
    m = Material('perg'); n = m.barulho(2.2, 9, .66, .6); q = m.quina(); x = m.mistura(m.faixa(n, .3, .7), cor('#b48a44'), cor('#efd8a4')); x = m.mistura(m.faixa(m.barulho(1.3, 6, .6), .58, .74, 0, .65), x, cor('#7a5020')); x = m.mistura(m.faixa(q, .505, .56, 0, .8), x, cor('#6a4018')); x = m.mistura(m.faixa(q, .41, .492, .85, 0), x, cor('#2a1606'))
    ro = m.faixa(xyz(m, 2), 3.05, 3.35, 1.0, .58); x = m.mistura(m.conta('MULTIPLY', m.faixa(desenho(m, 'livro-tinta'), .05, .55, 0, .95), ro), x, cor('#1c0e06')); x = m.mistura(m.conta('MULTIPLY', m.conta('MULTIPLY', desenho(m, 'livro-vermelho'), .92), ro), x, cor('#9c1408')); k = m.faixa(m.conta('ADD', xyz(m, 2), m.conta('MULTIPLY', m.barulho(4, 6, .65), .9)), .95, .48); x = m.mistura(m.conta('MULTIPLY', k, .88), x, cor('#1a0c06'))
    mat = ent(m, Base_Color=x, Roughness=.86, Emission_Color=cor('#ff5a14'), Emission_Strength=m.conta('MULTIPLY', m.faixa(m.conta('ABSOLUTE', m.conta('SUBTRACT', k, .5)), .22, .0), .55), Normal=m.relevo(m.barulho(34, 7, .7), .4, .02)); m2 = Material('ponta'); t = m2.atributo('comp'); p2 = ent(m2, Base_Color=m2.mistura(t, cor('#8a5c24'), cor('#1a0c06')), Roughness=.8, Emission_Color=cor('#ff5a14'), Emission_Strength=m2.faixa(t, .80, 1.0, 0, .9)); nu(mat, m_luz('#ff8a2a', 6), p2, m_simples('#f4e4c0', .6)); luzes(.92, ('#ffb060', '#c0a0ff'), '#fff4e0', '#4a4034', .55)


def tinta():
    m = Material('tinta'); z = xyz(m, 2); esc = m.no('CombineXYZ', {'X': m.conta('MULTIPLY', xyz(m, 0), 3.4), 'Y': m.conta('MULTIPLY', xyz(m, 1), 3.4), 'Z': m.conta('MULTIPLY', z, .22)}).outputs[0]; g = m.no('TexNoise', {'Scale': 1.0, 'Detail': 2, 'Vector': esc}).outputs[0]; k = m.faixa(soma(m, m.conta('MULTIPLY', z, .30), m.conta('MULTIPLY', g, 1.9)), 1.72, 1.76); papel = pele_base(m, '#d8cfbc', '#f6f0e2', '#ffffff', '#5a5048', 2.6); az = m.mistura(m.faixa(m.barulho(1.6, 5, .6, 1.0), .35, .7), cor('#060a34'), cor('#1c30b8')); mat = ent(m, Base_Color=m.mistura(k, papel, az), Roughness=m.faixa(k, 0, 1, .7, .05), Coat_Weight=k, Coat_Roughness=.02, Normal=m.relevo(m.conta('MULTIPLY', k, 1.0), .5, .04), Emission_Color=cor('#2a48ff'), Emission_Strength=m.conta('MULTIPLY', k, .10)); nu(mat, m_luz('#8ab0ff', 7), m_simples('#0a1048', .05, 0, None, 1), m_simples('#f8f4ea', .3)); luzes(.95, ('#5a78ff', '#ffd8a0'), '#ffffff', '#44465a', .7)


def runas():
    """pedra escura, gravada fundo com letras antigas que ainda acendem"""
    m = Material('runas'); n = m.barulho(20, 8, .7); g, h = desenho(m, 'runas'), desenho(m, 'runas-halo'); x = pele_base(m, '#161b22', '#39444e', '#8898a2', '#04060a', 2.6, 9); x = m.mistura(pontinhos(m, 22, .02, .10, (.3, .5)), x, cor('#0a0e12')); mat = ent(m, Base_Color=x, Roughness=.74, Emission_Color=m.mistura(g, cor('#10c8b0'), cor('#a0fff0')), Emission_Strength=soma(m, m.conta('MULTIPLY', g, 4.6), m.conta('MULTIPLY', h, .42)), Normal=m.relevo(m.conta('SUBTRACT', m.conta('MULTIPLY', n, .6), m.conta('MULTIPLY', g, 1.6)), .7, .035)); nu(mat, m_luz('#8affea', 8), m_simples('#48565e', .6), m_simples('#b8c8c8', .5)); luzes(.95, ('#30ffd0', '#4a90ff'), '#f0fbff', '#24343a', .55)


def vitral():
    """vitral de igreja aceso por dentro: rosácea no peito, auréola em volta do rosto, chumbo entre os vidros"""
    m = Material('vitral'); c, ch = desenho(m, 'vitral-cor', True), m.faixa(desenho(m, 'vitral-chumbo'), .25, .6); n = m.barulho(5, 5, .6, .8); v = m.mistura(m.faixa(n, .3, .75, 0, .35), c, cor('#ffffff'), 'SOFT_LIGHT'); mat = ent(m, Base_Color=m.mistura(ch, v, cor('#17151a')), Roughness=m.faixa(ch, 0, 1, .07, .42), Metallic=m.conta('MULTIPLY', ch, .85), Coat_Weight=m.conta('SUBTRACT', 1.0, ch), Coat_Roughness=.03, Emission_Color=v, Emission_Strength=m.conta('MULTIPLY', m.conta('SUBTRACT', 1.0, ch), .75), Normal=m.relevo(m.conta('ADD', m.conta('MULTIPLY', ch, 1.0), m.conta('MULTIPLY', n, .25)), .7, .035)); nu(mat, m_luz('#fff0b0', 9), m_cristal('#0b1f78', '#5a8cff', .6, .5, .2, .3), m_simples('#f8ecd0', .2)); luzes(.72, ('#ffb050', '#7aa0ff'), '#ffffff', '#2e2e40', .6)


def lenda():
    m = Material('lenda'); r = rachas(m, 1.05, .024, .95, .45); x = pele_base(m, '#3a0a2c', '#9a2a78', '#ff9ad8', '#14020e'); x = m.mistura(r, x, cor('#ffc84a')); mat = ent(m, Base_Color=x, Metallic=m.conta('ADD', .55, m.conta('MULTIPLY', r, .45)), Roughness=.24, Coat_Weight=.7, Coat_Roughness=.06, Emission_Color=cor('#ffb030'), Emission_Strength=m.conta('MULTIPLY', r, 1.6), Normal=m.relevo(m.conta('MULTIPLY', r, 1.0), .5, .03)); cr = m_cristal('#a01470', '#ffd0f0', .65, .5, .2, .35); v = nu(mat, m_luz('#ffe060', 8), cr, m_simples('#ffe8b0', .15, .9)); cristais_nos_ombros(cr, 1.15, 3); objeto('joia', (lambda q: (q[0], q[1], {'comp': np.full(len(q[0]), .8, F)}))(cristal((0, frente_de(v, 0, 2.62) + .05, 2.62), (0, frente_de(v, 0, 2.62) - .16, 2.62), .20, 8, 1, .5, .85)), m_cristal('#a03c00', '#ffc040', .55, .5, .15, .3)); luzes(1.05, ('#ff70d0', '#ffc050'), '#fff4fa', '#4a2a44', .65)


def pesadelo():
    m = Material('pesadelo'); r = rachas(m, 1.15, .060, 1.0, .8); r2 = rachas(m, 1.15, .022, 1.0, .8); f = m.faixa(m.barulho(1.3, 3, .5), .40, .58); x = pele_base(m, '#050304', '#1a0c0e', '#4a2224'); fo = m.conta('MULTIPLY', soma(m, m.conta('MULTIPLY', r, 1.6), m.conta('MULTIPLY', r2, 7.0)), f); mat = ent(m, Base_Color=x, Roughness=.5, Coat_Weight=.35, Emission_Color=m.mistura(r2, cor('#c00408'), cor('#ff5030')), Emission_Strength=fo, Normal=m.relevo(m.conta('SUBTRACT', m.barulho(28, 8, .72), m.conta('MULTIPLY', r, 1.5)), .8, .04)); nu(mat, m_luz('#ff1408', 9), m_espinho_brasa('#080405', '#ff1408', '#ff5a30', 3.0), m_simples('#c8a8a0', .35)); rs = np.random.RandomState(13); L = []
    for l in (-1, 1): p0 = np.array((.62 * l, -.10, 5.10)); L.append(espinho(p0, p0 + np.array((.95 * l, -.10, 1.25)), .24, (-.30 * l, 0, .10)))      # os chifres do pesadelo
    objeto('coroa_chifres', junta([(p[0], p[1], {'comp': np.asarray(p[2].get('comp', np.linspace(0, 1, len(p[0]))), F)}) for p in L]), m_espinho_brasa('#080405', '#ff1408', '#ff5a30', 2.4)); L = []
    for k in range(26): l = -1 if k % 2 else 1; h = rs.uniform(.8, 4.4); r_ = np.interp(h, [.8, 2.9, 3.3, 4.6], [1.9, 1.9, 1.55, 1.5]); b = np.array((l * r_ * .92, rs.uniform(.2, .9), h)); s = rs.uniform(.6, 1.2); L.append(mecha([b, b + np.array((.20 * l * s, .1, .45 * s)), b + np.array((.12 * l * s, .2, .95 * s)), b + np.array((.36 * l * s, .2, 1.45 * s))], [.13, .15, .08, .004], .7, 9, 9, lambda p: np.array((p[0], p[1] - .6, .1), F)))
    objeto('fumaca', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in L]), m_transp_('#ff2010', .9, .30)); luzes(.75, ('#ff1c10', '#ff4a20'), '#ffe8e4', '#2a1416', .4)


def m_transp_(c, f, a): m = Material('fogo'); fr = beira(m, .4); return m.liga(m.no('MixShader', {0: m.conta('ADD', a, m.conta('MULTIPLY', fr, .25), prende=True), 1: m.no('BsdfTransparent').outputs[0], 2: m.no('Emission', {'Color': cor(c), 'Strength': f}).outputs[0]}).outputs[0])


def abissal():
    """um bicho do fundo do mar: pele escura e molhada, com fileiras de luz própria"""
    m = Material('abissal'); g, h = desenho(m, 'abissais'), desenho(m, 'abissais-halo'); x = pele_base(m, '#010a12', '#05293a', '#1a6478', '#000205', 2.4, 8); p = pontinhos(m, 11.0, .03, .10, (.46, .60)); mat = ent(m, Base_Color=x, Roughness=.18, Coat_Weight=1.0, Coat_Roughness=.04, Emission_Color=m.mistura(g, cor('#0a90c8'), cor('#7affff')), Emission_Strength=soma(m, m.conta('MULTIPLY', g, 6.5), m.conta('MULTIPLY', h, .62), m.conta('MULTIPLY', p, 1.6), m.conta('MULTIPLY', beira(m, .35), .40)), Normal=m.relevo(soma(m, m.barulho(12, 5, .6), m.conta('MULTIPLY', g, 1.5)), .3, .03)); cr = m_cristal('#023a54', '#70fff0', .9, .5, .10, .4); nu(mat, m_luz('#a0fff8', 9), cr, m_simples('#c8f0f0', .2)); cristais_nos_ombros(cr, .9, 7); luzes(.62, ('#20e0ff', '#2a70ff'), '#e8fcff', '#0c2434', .5)


def soberano():
    c, P = coroa_de(14, .95, .58, .125, .18, 12); kx(('#c8b890', '#f4ecd4', '#ffffff'), m_luz('#fff4c0', 7), m_simples('#ffd870', .16, 1.0), m_metal('#b88820', '#f2c04a', '#fff4c8', '#ffffff', .050, .16, 1.0, acende=('#fff0a0', 1.2)), m_pano('#c8c0b0', '#f8f4ea', '#ffffff', '#e8b030', '#8a8070'), (c, m_simples('#ffd460', .14, 1.0)), '#d8a838', None, .84, ('#ffe0a0', '#ffc860')); gemas(P[::2], '#1040c0', '#a0d8ff')


def pioneiro():
    """jade com a insígnia de quem chegou primeiro embutida em ouro"""
    m = Material('jade'); g = desenho(m, 'medalha'); r = m.conta('MAXIMUM', g, m.conta('MULTIPLY', rachas(m, .70, .013, 1.0, .5), m.faixa(m.barulho(1.0, 2, .5), .5, .56))); x = pele_base(m, '#06442c', '#2cae72', '#c0ffdc', '#011a10', 2.0, 9); x = m.mistura(r, x, cor('#f0b840')); mat = ent(m, Base_Color=x, Metallic=m.conta('MULTIPLY', r, .55), Roughness=.15, Subsurface_Weight=.15, Coat_Weight=.9, Coat_Roughness=.04, Emission_Color=m.mistura(r, cor('#30ff98'), cor('#ffb428')), Emission_Strength=soma(m, m.conta('MULTIPLY', beira(m, .4), .25), m.conta('MULTIPLY', r, .35)), Normal=m.relevo(r, .5, .025)); nu(mat, m_luz('#c0ffd8', 8), m_simples('#f0c458', .16, 1.0), m_simples('#fff0c0', .2, .6)); luzes(.92, ('#50ffb0', '#ffd870'), '#f4fff8', '#2a4a3c', .65)


def natal():
    m = Material('bengala'); s = m.conta('SINE', m.conta('MULTIPLY', soma(m, m.conta('MULTIPLY', xyz(m, 0), .78), xyz(m, 2), m.conta('MULTIPLY', xyz(m, 1), .5)), 5.6)); k = m.faixa(s, -.05, .05); x = m.mistura(k, cor('#c80f1c'), cor('#fbf7f4')); x = m.mistura(m.faixa(m.quina(), .41, .492, .7, 0), x, cor('#3a0408')); mat = ent(m, Base_Color=x, Roughness=.10, Coat_Weight=1.0, Coat_Roughness=.03, Subsurface_Weight=.08); v = nu(mat, m_luz('#50ff70', 6), m_simples('#fff6f2', .14, 0, None, 1), m_simples('#ffffff', .2)); ou = m_simples('#f4c040', .15, 1.0); L = [bolota((.62 * math.sin(a), frente_de(v, .62 * math.sin(a), 3.16) - .10, 3.16 - .10 * abs(math.cos(a))), .13) for a in (-1.2, -.4, .4, 1.2)]; objeto('guizos', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in L]), ou); luzes(.95, ('#ff7a6a', '#a0ffb0'), '#ffffff', '#4a4448', .7)


def cisma():
    m = Material('cisma'); d = soma(m, xyz(m, 0), m.conta('MULTIPLY', m.conta('SUBTRACT', m.barulho(1.5, 6, .62, .8), .5), 1.1)); k = m.faixa(d, -.02, .02); a_ = pele_base(m, '#0a080e', '#26202e', '#6a5c78'); b = pele_base(m, '#cfc8dc', '#f6f2fc', '#ffffff', '#5a4c68'); f = m.faixa(m.conta('ABSOLUTE', d), .085, .015); f2 = m.faixa(m.conta('ABSOLUTE', d), .30, .02); ra = m.conta('MULTIPLY', rachas(m, 1.4, .022, .95, .5), m.faixa(m.conta('ABSOLUTE', d), 1.2, .1)); mat = ent(m, Base_Color=m.mistura(k, a_, b), Roughness=.42, Coat_Weight=.4, Emission_Color=m.mistura(f, cor('#ff30b0'), cor('#ffe0f8')), Emission_Strength=soma(m, m.conta('MULTIPLY', f, 9.0), m.conta('MULTIPLY', f2, .5), m.conta('MULTIPLY', ra, 3.0)), Normal=m.relevo(m.conta('SUBTRACT', m.conta('MULTIPLY', m.barulho(24, 7, .7), .4), m.conta('MULTIPLY', f, 1.4)), .6, .04)); m2 = Material('esp'); k2 = m2.faixa(xyz(m2, 0), -.05, .05); nu(mat, m_luz('#ffa0e0', 8), ent(m2, Base_Color=m2.mistura(k2, cor('#181220'), cor('#efe8f8')), Roughness=.35), m_simples('#e8dce8', .3)); luzes(.85, ('#ff50c0', '#a080ff'), '#fff6fc', '#382c40', .6)


def rubro():
    """laca vermelha com escamas em fio de ouro e um olho de dragão no peito"""
    m = Material('rubro'); g = desenho(m, 'escamas'); x = pele_base(m, '#4a0006', '#b00818', '#ff6a5a', '#160002'); x = m.mistura(g, x, cor('#f6bc48')); mat = ent(m, Base_Color=x, Metallic=.25, Emission_Color=cor('#ffb02a'), Emission_Strength=m.conta('MULTIPLY', g, .45), Roughness=.17, Coat_Weight=1.0, Coat_Roughness=.03, Normal=m.relevo(g, .45, .022)); ou = m_simples('#f4c050', .15, 1.0); nu(mat, m_luz('#ffd860', 8), ou, m_simples('#ffe8b0', .15, .9)); luzes(.95, ('#ff6040', '#ffb050'), '#fff4ee', '#4a2a2a', .65)


def obsidiana():
    """vidro de vulcão lascado: preto, com o fio das lascas roxo e azul"""
    m = Material('obsid'); a = face(m, 3.1, 5.7, 2.3); f = beira(m, .36); x = m.mistura(a, cor('#030206'), cor('#1a1030')); w = aresta(m, .006); c = m.mistura(m.faixa(m.barulho(.9, 4, .5, 1), .4, .6), cor('#8a3cff'), cor('#2c8cff'))
    mat = ent(m, Base_Color=x, Roughness=m.conta('MULTIPLY_ADD', a, .14, .05), Coat_Weight=.6, Coat_Roughness=.03, IOR=1.6, Emission_Color=c, Emission_Strength=soma(m, m.conta('MULTIPLY', m.faixa(f, .45, 1.0), .75), m.conta('MULTIPLY', w, .22), m.conta('MULTIPLY', m.faixa(a, .80, 1.0), .12))); cr = m_cristal('#0a0614', '#7a50d0', .20, .5, .03, .1); nu_lapidado(mat, m_luz('#c8a0ff', 9), cr, 1000, m_simples('#cfc4e0', .15, 0, None, 1)); cristais_nos_ombros(cr, 1.0, 21); luzes(1.15, ('#a060ff', '#50a0ff'), '#ffffff', '#3c3458', .75)


def aurora():
    """a noite gelada com as cortinas da aurora correndo pelo corpo"""
    m = Material('aurora'); s = m.no('SeparateXYZ', {'Vector': pele_v(m)}).outputs; x = pele_base(m, '#020a14', '#0a2634', '#3a8a98', '#000306', 2.6); fio = m.no('TexNoise', {'Scale': 1.0, 'Detail': 4, 'Roughness': .6, 'Vector': m.no('CombineXYZ', {'X': m.conta('MULTIPLY', s[0], 6.5), 'Y': m.conta('MULTIPLY', s[1], 6.5), 'Z': m.conta('MULTIPLY', s[2], .35)}).outputs[0]}).outputs[0]; onda = m.no('TexNoise', {'Scale': 1.0, 'Detail': 3, 'Vector': m.no('CombineXYZ', {'X': m.conta('MULTIPLY', s[0], .95), 'Y': m.conta('MULTIPLY', s[1], .95), 'Z': 0.0}).outputs[0]}).outputs[0]; tot, cr_ = None, None
    for base, amp, alt, f in ((.15, 1.7, 1.5, .8), (1.55, 2.0, 1.6, 1.0), (3.30, 2.4, 1.7, 1.15)):
        h = m.conta('SUBTRACT', s[2], m.conta('MULTIPLY_ADD', m.conta('SUBTRACT', onda, .5), amp, base)); k = m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(h, -.05, .07), m.conta('POWER', m.faixa(h, alt, .0), 1.8)), m.faixa(fio, .30, .66, .25, 1.25)); c = m.mistura(m.faixa(h, .1, alt * .45), cor('#30ff9a'), cor('#20c8d8')); c = m.mistura(m.faixa(h, alt * .35, alt * .85), c, cor('#c040ff')); c = m.mistura(m.conta('MULTIPLY', k, f, prende=True), cor('#000000'), c); tot = c if tot is None else m.mistura(1.0, tot, c, 'ADD')
    est = pontinhos(m, 9.0, .025, .085, (.40, .54)); tot = m.mistura(m.conta('MULTIPLY', est, .9), tot, cor('#f0fff8')); mat = ent(m, Base_Color=x, Roughness=.15, Coat_Weight=1.0, Coat_Roughness=.03, Emission_Color=tot, Emission_Strength=2.1); nu(mat, m_luz('#e0fff0', 9), m_cristal('#0a4a50', '#a0ffe0', .55, .5, .12, .35), m_simples('#e8fff4', .2)); luzes(.68, ('#40ffb0', '#b050ff'), '#f0fffa', '#12303a', .55)


def musgo():
    m = Material('musgo'); n = m.barulho(2.0, 8, .66, .6); pe = pele_base(m, '#2a2c26', '#5c6052', '#a0a68c'); up = m.no('SeparateXYZ', {'Vector': m.no('NewGeometry').outputs['Normal']}).outputs[2]; k = m.conta('MULTIPLY', m.faixa(soma(m, n, m.conta('MULTIPLY', up, .16)), .46, .54), 1.0); ve = m.mistura(m.faixa(m.barulho(11, 7, .7), .3, .7), cor('#1c4a10'), cor('#8ac43a')); mat = ent(m, Base_Color=m.mistura(k, pe, ve), Roughness=.9, Normal=m.relevo(soma(m, m.barulho(26, 8, .72), m.conta('MULTIPLY', k, 1.4)), .9, .05)); v = nu(mat, m_luz('#e8ff70', 6), m_simples('#6a5a3a', .7), m_simples('#e0dcc0', .5)); rs = np.random.RandomState(8); L = []; C_ = []
    for l in (-1, 1):
        for k_ in range(3): x_ = (1.12 + .26 * k_) * l; z_ = 3.10 - .16 * k_; h = .30 + .12 * rs.rand(); L.append(tubo([(x_, .0, z_ - .05), (x_ + .04 * l, .0, z_ + h)], [.045, .035], 9, 4)); b_ = bolota((0, 0, 0), .19); C_.append((np.asarray(b_[0]) * np.array((1, 1, .62)) + np.array((x_ + .04 * l, .0, z_ + h)), b_[1], b_[2]))
    objeto('caules', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in L]), m_simples('#e8e0c8', .6)); objeto('chapeus', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in C_]), m_simples('#c84a28', .35, 0, ('#ff6a30', .25), .6)); luzes(1.0, ('#c0ff70', '#80d0ff'), '#fffcf0', '#3c4a34', .65)


def prata():
    """prata polida e lavrada, com o risco escurecido: a marca das garras no peito"""
    m = Material('prata'); g = desenho(m, 'prata'); n = m.barulho(2.4, 5, .55); x = pele_base(m, '#a4adbc', '#e8edf6', '#ffffff', '#20242e'); x = m.mistura(m.conta('MULTIPLY', g, .95), x, cor('#0c0e14')); mat = ent(m, Base_Color=x, Metallic=1.0, Roughness=m.conta('ADD', m.faixa(n, .3, .7, .15, .27), m.conta('MULTIPLY', g, .3)), Coat_Weight=.3, Coat_Roughness=.05, Normal=m.relevo(m.conta('MULTIPLY', g, -1.0), .8, .025)); nu(mat, m_luz('#ff2c30', 7), m_simples('#f0f4ff', .12, 1.0), m_simples('#ffffff', .15, .8)); luzes(1.15, ('#b8d0ff', '#ffd0d0'), '#ffffff', '#747c8c', 1.0); ceu([(-1, '#0a0c12'), (-.30, '#20242e'), (-.06, '#8a96ac'), (.05, '#ffffff'), (.20, '#4c566a'), (.45, '#1c212c'), (.62, '#dfe8f8'), (1, '#8a98b4')])


def estelar():
    """a noite com cinco constelações: a Coroa, a Lança, a Serpente, o Machado e os Dois Irmãos"""
    m = Material('estelar'); e = desenho(m, 'estrelas'); x = pele_base(m, '#03051a', '#0c1644', '#3450a0', '#010208'); x = m.mistura(m.faixa(m.barulho(.9, 7, .6, 1.4), .52, .78, 0, .55), x, cor('#3a2a8c')); mat = ent(m, Base_Color=x, Roughness=.13, Coat_Weight=1.0, Coat_Roughness=.03, Emission_Color=m.mistura(e, cor('#1a38e0'), cor('#dce8ff')), Emission_Strength=soma(m, m.conta('MULTIPLY', m.conta('POWER', e, 1.6), 6.5), m.conta('MULTIPLY', beira(m, .4), .30))); nu(mat, m_luz('#ffffff', 9), m_simples('#d8e4ff', .12, 1.0), m_simples('#e8eeff', .2)); luzes(.66, ('#7aa0ff', '#c0a0ff'), '#f4f8ff', '#101a4a', .28)


def forja():
    m = Material('forja'); mar = m.no('TexVoronoi', {'Vector': pele_v(m), 'Scale': 6.0, 'Randomness': 1.0}, feature='SMOOTH_F1').outputs['Distance']; q = m.quina(); q2 = m.faixa(q, .44, .488, 1, 0); x = pele_base(m, '#1c1e24', '#4a4e5a', '#a8aebc', '#080605'); mat = ent(m, Base_Color=x, Metallic=.92, Roughness=m.faixa(m.barulho(18, 6, .6), .3, .7, .30, .52), Emission_Color=m.mistura(q2, cor('#ff3a06'), cor('#ffc050')), Emission_Strength=m.conta('MULTIPLY', q2, 3.2), Normal=m.relevo(mar, .45, .04)); v = nu(mat, m_luz('#ff9a2a', 8), m_espinho_brasa('#24262e', '#ff5a10', '#ffd070', 2.0), m_simples('#c8ccd8', .25, .9)); L = [bolota((x_, frente_de(v, x_, z_) - .01, z_), .062) for z_ in (2.92, 2.30, 1.70) for x_ in (-.82, -.42, .42, .82)]; objeto('rebites', junta([(p[0], p[1], {'comp': np.zeros(len(p[0]), F)}) for p in L]), m_simples('#c0c6d4', .2, 1.0)); luz('POINT', (0, -1.8, .8), (0, 0, 0), 20, '#ff6a1c', .5); luzes(.95, ('#ff7a28', '#7a90c0'), '#f4f6ff', '#34363e', .6)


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


def original():
    """o Kravenox de sempre, sem skin: pele preta fosca de borracha velha, olhos vermelhos acesos. Só para a luta: a figura de frente continua a aprovada"""
    m = Material('pele'); n1, n2, n3 = m.barulho(3.0, 7, .62, .4), m.barulho(26, 8, .7), m.barulho(90, 4, .6); x = pele_base(m, '#0a090b', '#1c1a1e', '#4c474e', '#020102'); x = m.mistura(m.conta('MULTIPLY', m.conta('POWER', beira(m, .35), 2.0), .22), x, cor('#6a5a62')); p = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n2, .3, .7, .40, .62), 'Coat Weight': .12, 'Coat Roughness': .3, 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', n3, .5)), .26, .012)})
    e = Material('espinho'); y = e.mistura(e.faixa(e.atributo('comp'), .2, 1.0), cor('#0a090b'), cor('#4a4248')); nu(m.liga(p.outputs[0]), m_luz('#ff0a03', 2.3), e.liga(e.no('BsdfPrincipled', {'Base Color': y, 'Roughness': .42, 'Coat Weight': .2}).outputs[0]), m_osso('#4a4446', '#b0a8a4')); luzes(1.12, ('#ff5a28', '#7c50ff'))


SKINS = dict(original=original, gelo=gelo, ouro=ouro, sombrio=sombrio, brasa=brasa, marmore=marmore, espinhos=reiespinhos, futuro=kfuturo, ossos=reimundo, silencio=silenciorosto, reiouro=reiouro, reibranco=reibranco, reiasas=reiasas, rubra=rubra,
             eclipse=eclipse, magma=magma, essencia=essencia, galaxia=galaxia, pergaminho=pergaminho, tinta=tinta, runas=runas, vitral=vitral, lenda=lenda, pesadelo=pesadelo, abissal=abissal, soberano=soberano,
             pioneiro=pioneiro, natal=natal, cisma=cisma, rubro=rubro, obsidiana=obsidiana, aurora=aurora, musgo=musgo, prata=prata, estelar=estelar, forja=forja)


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
