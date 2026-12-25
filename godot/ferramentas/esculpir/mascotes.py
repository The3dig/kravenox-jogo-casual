# Os mascotes (25/12/2026): coisas do livro que acompanham o Kravenox flutuando. Só enfeite.
#   export KIT=...; python mascotes.py --quem=mundinho --saida=/tmp/m/mundinho.png [--tam=400 --am=40]
from gente import *
import gente as G
def pts(L): return junta([(p[0], p[1], {'comp': np.asarray(p[2].get('comp', np.zeros(len(p[0]))), F)}) for p in L])
def esfera(r, c=(0, 0, 0), n=40, m=72): a, b = np.linspace(.001, np.pi - .001, n), np.linspace(0, 2 * np.pi, m, endpoint=False); v, f, at = pano(np.array([[np.array(c) + r * np.array((math.sin(i) * math.cos(j), math.sin(i) * math.sin(j), math.cos(i))) for j in b] for i in a], F), fecha=True); return v, fora(v, f), at
def aro(r, g, incl=(0, 0, 0), n=90, c=(0, 0, 0)): R = np.array(Matrix.Rotation(math.radians(incl[0]), 3, 'X') @ Matrix.Rotation(math.radians(incl[1]), 3, 'Y')); return tubo([tuple(R @ np.array((math.cos(q) * r, math.sin(q) * r, 0)) + np.array(c)) for q in np.linspace(0, 2 * np.pi, n + 1)], [g, g], 10, 2)


def mundinho():
    """"Um mundo na palma da mão": o Aster é quem guarda os mundos (Livro II, cap. 14)"""
    m = Material('mundo'); n = m.barulho(2.3, 8, .60, .5); n2 = m.barulho(9, 7, .66); t = m.faixa(n, .515, .535); x = m.mistura(t, m.mistura(m.faixa(n, .36, .515), cor('#04205a'), cor('#1c7ac0')), m.mistura(m.faixa(m.conta('ADD', n, m.conta('MULTIPLY', n2, .12)), .57, .70), cor('#3c8a34'), cor('#b08a4a'))); z = m.no('SeparateXYZ', {'Vector': m.no('NewGeometry').outputs['Position']}).outputs[2]; x = m.mistura(m.faixa(m.conta('ABSOLUTE', z), .66, .74), x, cor('#f2f8ff')); nu = m.faixa(m.barulho(2.8, 8, .62, 1.8), .55, .66); x = m.mistura(m.conta('MULTIPLY', nu, .85), x, cor('#ffffff')); fr = m.no('LayerWeight', {'Blend': .5}).outputs['Facing']
    objeto('mundo', esfera(.82), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.mistura(t, .15, .75) if False else .45, 'Normal': m.relevo(m.conta('MULTIPLY', t, n2), .5, .03), 'Emission Color': cor('#5ab8ff'), 'Emission Strength': m.conta('MULTIPLY', m.faixa(fr, .45, 1.0), .9)}).outputs[0]))
    objeto('aro', pts([aro(1.22, .026, (68, 18)), aro(1.36, .014, (68, 18))]), m_luz('#ffd890', 2.6)); objeto('lua', esfera(.13, (-1.06, -.50, .62)), m_simples('#d8d4e4', .8)); objeto('lua2', esfera(.075, (1.02, -.62, -.60)), m_simples('#f0b890', .8)); G.estudio_gente('#6ab8ff', '#ffd890', '#fff8f0', '#50587c', forca=.8, alvo=(0, 0, 0)) if False else luz_m('#6ab8ff', '#ffd890')


def luz_m(a, b, chave='#fff6ee', f=1.0):
    luz('AREA', (-2.4, -4.6, 4.4), (0, 0, 0), 330 * f, chave, 2.2); luz('AREA', (2.6, -4.2, .4), (0, 0, 0), 70 * f, '#e4e8ff', 2.6); luz('AREA', (-3.0, 3.0, 1.6), (0, 0, 0), 380, a, 1.2); luz('AREA', (3.0, 3.0, 2.0), (0, 0, 0), 380, b, 1.2)
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#4a4860'); fu.inputs[1].default_value = .6


def chama_():
    """"Em cada janela havia uma pequena chama azul" (Livro II, cap. 39): a chama numa lanterna de ferro com espinhos"""
    fe = m_metal('#3a3448', '#6e6684', '#d4ccec', '#a890d0', .03, .30, .9); L = [aro(.62, .060, c=(0, 0, -.72)), aro(.56, .045, c=(0, 0, -.62)), aro(.60, .055, c=(0, 0, .60)), aro(.40, .045, c=(0, 0, .82)), aro(.20, .040, c=(0, 0, .98)), aro(.14, .032, (90, 0), c=(0, 0, 1.17)), tubo([(0, 0, -.74), (0, 0, -.80)], [.60, .50], 40, 2)]
    for i in range(6): q = math.pi / 3 * i + .26; d = np.array((math.cos(q), math.sin(q), 0)); L += [tubo([tuple(d * r + np.array((0, 0, z))) for r, z in ((.60, -.72), (.68, -.25), (.66, .25), (.60, .60), (.40, .82), (.20, .98))], [.036, .030, .030, .036, .034, .030], 9, 6), espinho(d * .60 + np.array((0, 0, .62)), d * .92 + np.array((0, 0, .80)), .055), espinho(d * .60 + np.array((0, 0, -.72)), d * .86 + np.array((0, 0, -.94)), .055)]
    objeto('ferro', pts(L), fe)
    for k, (w, h, c, f) in enumerate(((.42, 1.16, '#1a5cff', 2.6), (.29, .84, '#58c0ff', 4.6), (.15, .50, '#e8fbff', 9.0))): z = np.linspace(0, 1, 40); r = w * np.sin(np.pi * np.clip(z, .001, 1) ** .62) ** .85 * (1 - z * .18); P = np.array([[(rr * math.cos(a) + .10 * math.sin(zz * 4.5 + .5) * zz, rr * math.sin(a), -.60 + h * zz) for a in np.linspace(0, 2 * np.pi, 36, endpoint=False)] for zz, rr in zip(z, r)], F); v, fa, at = pano(P, fecha=True); objeto('chama%d' % k, (v, fora(v, fa), at), m_transp(c, f, (.35, .55, 1.0)[k]))
    luz('POINT', (0, 0, -.1), (0, 0, 0), 26, '#4aa8ff', .2); luz_m('#58a8ff', '#8a7cff', f=.75)


def m_transp(c, f, a): m = Material('fogo'); fr = m.no('LayerWeight', {'Blend': .4}).outputs['Facing']; return m.liga(m.no('MixShader', {0: m.conta('ADD', a, m.conta('MULTIPLY', fr, .3), prende=True), 1: m.no('BsdfTransparent').outputs[0], 2: m.no('Emission', {'Color': cor(c), 'Strength': f}).outputs[0]}).outputs[0])


def livrovazio():
    """O livro vazio do Primeiro Leitor (Livro II, cap. 21), batendo as capas como asas, com as letras fugindo"""
    cap, fol, ou = [], [], []
    for l in (-1, 1):
        u, w = np.linspace(0, 1, 26), np.linspace(-.62, .62, 20); alto = lambda q: .62 * q + .30 * math.sin(q * math.pi * .9)
        for esp, lst, rec, dz in ((.035, cap, 1.0, 0.0), (.075, fol, .94, .06)): P = np.array([[(l * (.03 + 1.02 * rec * math.cos(.45 * q) * q), y * rec, alto(q) * rec - .30 + dz) for y in w] for q in u], F); N = np.array([[0, 0, 1]], F); a, b = P + np.array((0, 0, esp)), P; v, f, at = pano(np.concatenate([a, b[::-1]]), fecha=False); lst.append((v, fora(v, f), at)); [lst.append((lambda q_: (q_[0], fora(q_[0], q_[1]), q_[2]))(pano(np.stack([a[:, j], b[:, j]], 1)))) for j in (0, -1)]; lst.append((lambda q_: (q_[0], fora(q_[0], q_[1]), q_[2]))(pano(np.stack([a[-1], b[-1]], 1))))
        for y in (-.62, .62): q = 1.0; ou.append(bolota((l * (.03 + 1.02 * math.cos(.45)), y * .97, alto(1) - .28), .075, (1, 1, .8)))
    objeto('capa', junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in cap]), m_pano('#3a1018', '#701c28', '#b84a50', '#3a1018', '#1c060a')); objeto('folhas', junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in fol]), m_simples('#f8eed8', .8)); objeto('ouro', pts(ou + [tubo([(0, -.64, -.27), (0, .64, -.27)], [.05, .05], 12, 6)]), m_simples('#e0a840', .2, 1.0)); rs = np.random.RandomState(4)
    G_ = (((-1, -1, 0, 1), (0, 1, 1, -1), (-.5, -.1, .5, -.1)), ((-.9, 1, .9, 1), (0, 1, 0, -1)), ((-.7, 1, -.7, -1), (-.7, 1, .8, 1), (-.7, 0, .5, 0)), ((-.8, -1, -.8, 1), (.8, -1, .8, 1), (-.8, 0, .8, 0)), ((-.8, 1, .8, -1), (.8, 1, -.8, -1)))      # letras em traços soltos
    for i in range(9): z = .30 + .11 * i; c = np.array((rs.uniform(-.50, .50) * (1.1 - z * .4), rs.uniform(-.40, .10), z)); s = .070 + .025 * rs.rand(); [objeto('letra%d_%d' % (i, k), pts([tubo([tuple(c + np.array((x0, 0, z0)) * s), tuple(c + np.array((x1, 0, z1)) * s)], [.017, .017], 6, 2)]), m_luz('#ffd070', 4)) for k, (x0, z0, x1, z1) in enumerate(G_[i % 5])]
    luz_m('#ffc070', '#9a8cff')


def semente():
    """A semente que Azul segura com as duas mãos (Livro II, cap. 40), já brotando"""
    m = Material('semente'); n = m.barulho(5, 7, .62, .6); fi = m.no('VectorMath', {0: m.no('NewGeometry').outputs['Position'], 1: (7, 7, 1.2)}, operation='MULTIPLY').outputs[0]; k = m.no('TexNoise', {'Scale': 1.0, 'Detail': 5, 'Vector': fi}).outputs[0]; x = m.mistura(m.faixa(k, .3, .7), cor('#4a2a12'), cor('#b8783a')); x = m.mistura(m.faixa(m.quina(), .505, .56), x, cor('#f0c890')); r = m.faixa(m.conta('ABSOLUTE', m.conta('SUBTRACT', n, .5)), .018, .003)
    V = Volume((-1, -1, -1.3), (1, 1, .9), .022); V.bola((0, 0, -.30), (.60, .56, .62), .05); V.cone((0, 0, -.55), (0, 0, -1.10), .42, .03, .18); V.D += .010 * V.ruido(.25, 3, 2); v, f, at = V.malha({}, .01); objeto('semente', (v, f, {}), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .42, 'Coat Weight': .4, 'Normal': m.relevo(k, .4, .02), 'Emission Color': cor('#7cffb0'), 'Emission Strength': m.conta('MULTIPLY', r, 5.0)}).outputs[0]))
    ca = pts([tubo([(0, 0, .20), (.03, -.02, .50), (-.02, 0, .78), (.02, 0, 1.0)], [.055, .045, .040, .03], 10, 8)]); objeto('caule', ca, m_simples('#5aa83c', .5)); L = []
    for l, h, z, g in ((-1, .72, .70, 26), (1, .86, .92, 38), (-1, .40, 1.02, 62)): u, w = np.linspace(0, 1, 24), np.linspace(-1, 1, 11); a = math.radians(g); e = np.array((l * math.cos(a), -.18, math.sin(a))); s = np.array((-l * math.sin(a), 0, math.cos(a))); b = np.array((.01, 0, z)); P = np.array([[b + e * h * q + s * p * .25 * h * 1.2 * math.sin(math.pi * min(.985, max(.02, q ** .8))) + np.array((0, -.10 * abs(p) * .8, -.30 * h * q * q)) for p in w] for q in u], F); v, f, at = pano(np.concatenate([P, (P - np.array((0, -.02, .02)))[::-1]])); at['comp'] = np.concatenate([np.repeat(u, 11), np.repeat(u[::-1], 11)]).astype(F); L.append((v, fora(v, f), at))
    m2 = Material('folha'); t = m2.atributo('comp'); y = m2.mistura(m2.faixa(t, 0, 1), cor('#2c8a3a'), cor('#a8f07a')); objeto('folhas', pts(L), m2.liga(m2.no('BsdfPrincipled', {'Base Color': y, 'Roughness': .4, 'Subsurface Weight': .2, 'Emission Color': y, 'Emission Strength': .25}).outputs[0])); rs = np.random.RandomState(2); [bola_de_luz((rs.uniform(-.95, .95), rs.uniform(-.5, .2), rs.uniform(-.7, 1.1)), rs.uniform(.018, .040), m_luz('#a8ffc8', 6)) for _ in range(12)]; luz_m('#7cffb0', '#ffd880')


def corvo():
    """O corvo do Rei das Asas (Livro II, cap. 4): "asas negras" """
    V = Volume((-.9, -1.3, -1.1), (.9, 1.5, 1.2), .022); V.bola((0, .05, -.10), (.46, .66, .46), .08); V.bola((0, -.52, .38), (.33, .36, .33), .16); V.cone((0, -.78, .36), (0, -1.22, .24), .125, .015, .06); V.cone((0, .55, -.18), (0, 1.25, -.34), .26, .14, .12)
    for l in (-1, 1): V.bola((.20 * l, -.70, .47), (.085, .06, .075), .02, tira=True); V.cone((.17 * l, .02, -.45), (.19 * l, -.12, -.82), .06, .04, .05)
    V.D += .012 * V.ruido(.12, 5, 2); v, f, at = V.malha({}, .01); m = Material('pena'); n = m.barulho(14, 6, .62); x = m.mistura(m.faixa(n, .3, .7), cor('#06050c'), cor('#1c1932')); x = m.mistura(m.faixa(m.quina(), .505, .56), x, cor('#5a50a0')); pe = m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .36, 'Coat Weight': .4, 'Normal': m.relevo(m.barulho(40, 5, .6), .3, .01)}).outputs[0]); objeto('corpo', (v, f, {}), pe); L = []; rs = np.random.RandomState(9)
    for l in (-1, 1):
        o = curva([(.34 * l, -.02, .10), (.78 * l, .05, .62), (1.22 * l, .12, .78)], 12); L.append(tubo(list(o), [.10, .09, .05], 10, 2))
        for q, c0, c1, w, rec in ((11, .62, 1.05, .15, .05), (9, .40, .62, .14, -.03)):
            for i in range(q): t = .08 + .92 * i / (q - 1); b = o[min(len(o) - 1, int(t * (len(o) - 1)))] + np.array((0, rec, 0)); g = math.radians(np.interp(t, [0, .5, 1], [-88, -52, 22]) + rs.uniform(-2, 2)); c = np.interp(t, [0, .7, 1], [c0, c1, c1 * .9]); d = np.array((math.cos(g) * l, .08, math.sin(g))); L.append(mecha([b, b + d * c * .4, b + d * c * .8, b + d * c], [w * .45, w, w * .75, .01], .18, 8, 10, lambda p: np.array((0, 1, 0), F)))
    for i in range(5): a = math.radians(-24 + 12 * i); b = np.array((0, .80, -.24)); d = np.array((math.sin(a), 1, -.22)); L.append(mecha([b, b + d * .45, b + d * .80], [.07, .13, .01], .2, 8, 9, lambda p: np.array((0, 0, 1), F)))
    objeto('asas', pts(L), pe); [bola_de_luz((.205 * l, -.735, .47), (.060, .045, .052), m_luz('#e8dcff', 7)) for l in (-1, 1)]; objeto('bico', pts([espinho((0, -.80, .37), (0, -1.26, .22), .115)]), m_simples('#3a3650', .25, .4)); luz_m('#8c70ff', '#5a8cff', f=1.25)


def estrela():
    """A estrela da Origem: "seus olhos continham estrelas" (Livro II, cap. 13)"""
    L = []
    for i in range(8): a = math.pi / 4 * i; g = 1.12 if i % 2 == 0 else .52; d = np.array((math.sin(a), 0, math.cos(a))); L.append(cristal(-d * .05, d * g, .17 if i % 2 == 0 else .12, 4, i, .22, .9))
    L += [cristal((0, .05, 0), (0, -.38, 0), .22, 8, 3, .4, .8)]; objeto('estrela', pts(L), m_cristal('#6a8cff', '#f4f8ff', 1.1, .6, .6, .25)); bola_de_luz((0, -.12, 0), .20, m_luz('#ffffff', 5)); rs = np.random.RandomState(6)
    objeto('aro', pts([aro(.98, .012, (74, -14)), aro(1.16, .009, (66, 22))]), m_luz('#b8ccff', 3)); [bola_de_luz(tuple(np.array((math.cos(q) * 1.08, -.3 * math.sin(q), math.sin(q) * .95))), rs.uniform(.022, .050), m_luz('#e0e8ff', 7)) for q in np.linspace(.3, 6, 9)]; luz_m('#8ca8ff', '#d8b0ff', f=.8)


MASCOTES = dict(mundinho=mundinho, chama=chama_, livrovazio=livrovazio, semente=semente, corvo=corvo, estrela=estrela)
if __name__ == '__main__':
    limpa(); q = arg('quem'); MASCOTES[q](); T = int(arg('tam', '400')); g = {'corvo': -34, 'livrovazio': -14}.get(q, 0); fotografa(arg('saida', '/tmp/%s.png' % q), T, T, (0, 0, .08), {'corvo': 3.7, 'livrovazio': 2.8}.get(q, 3.1), int(arg('am', '40')), float(g), {'livrovazio': 26.0, 'corvo': 12.0}.get(q, 6.0))
