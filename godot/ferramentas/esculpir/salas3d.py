# As salas dos modos (26/12/2026): a praça da Horda, as três salas da Caçada, o quarto do Refúgio e o campo do Colosso. Antes o chão, as paredes, a porta e a
# torre eram desenhos lisos, e metade da tela ficava preta. Aqui o chão é um relevo de verdade (lajes soltas, tábuas, raízes), visto de cima e de frente.
#   $PY salas3d.py --qual=horda,cripta --saida=/tmp/s [--k=1.5 --am=20]       k = pontos de imagem por ponto do jogo
#   python3 salas3d_acabamento.py /tmp/s                                      grava assets/salas/
# Medida: 1 unidade = 60 pontos do jogo. A câmera olha de cima com CIMA graus: o chão encolhe sen(CIMA) na altura, e o que está em pé aparece com cos(CIMA).
import os, sys
sys.argv = [a for a in sys.argv]; from interface3d import *
from interface3d import torre_
from scipy import ndimage
U = 60.0; S_ = {}; OC = lambda: m_osso_velho('#6a5a42', '#dccfb0', '#fffaf0', esc=2)
def sala(f): S_[f.__name__.rstrip('_')] = f; return f
def ruido(X, Y, tam, oct_=4, sem=1, dur=.55):
    """ruído macio em duas dimensões, de -1 a 1 (tam = tamanho da mancha maior, nas unidades de X)"""
    rs = np.random.RandomState(sem); r = np.zeros(X.shape); a, s = 1.0, 0.0
    for o in range(oct_):
        t = tam / 2 ** o; T = rs.uniform(-1, 1, (64, 64)); u, v = (X / t + rs.uniform(0, 64)) % 64, (Y / t + rs.uniform(0, 64)) % 64; r += a * ndimage.map_coordinates(T, [v, u], order=1 if o > 2 else 3, mode='grid-wrap'); s += a; a *= dur
    return r / s * 1.6
def sorte(i, j, sem, n=1): h = (np.asarray(i, np.int64) * 73856093 ^ np.asarray(j, np.int64) * 19349663 ^ sem * 83492791) & 0x7fffffff; return ((h * 1103515245 + 12345 * (n + 1) * 7919) & 0x7fffffff) / 0x7fffffff
def lajes(X, Y, lx, ly, sem=1, junta=.030, alt=.11, torto=.05, falta=.05, desl=.5):
    """lajes em fiadas: devolve (altura, tom da laje, distância até a junta)"""
    y = Y / ly + .012 * np.sin(X * 3); L = np.floor(y); x = X / lx + (L % 2) * desl + sorte(L, 0, sem) * .3; C = np.floor(x); u, v = x - C, y - L; d = np.minimum(np.minimum(u, 1 - u) * lx, np.minimum(v, 1 - v) * ly); tom = sorte(L, C, sem, 1); h = alt * np.clip(d / junta, 0, 1) ** .5 + torto * ((sorte(L, C, sem, 2) - .5) * 1.4 + (u - .5) * (sorte(L, C, sem, 3) - .5) * 2 + (v - .5) * (sorte(L, C, sem, 4) - .5) * 2) * np.clip(d / junta, 0, 1); q = sorte(L, C, sem, 5) < falta; return np.where(q, -.02, h), np.where(q, .02, tom), d
def roda(X, Y, r0, larg, n0, sem=1, junta=.030, alt=.12, torto=.05, falta=.04):
    """lajes em anéis em volta do centro"""
    r, a = np.hypot(X, Y), np.arctan2(Y, X); L = np.floor((r - r0) / larg); n = np.maximum(6, np.round(n0 + (L + .5) * larg * 2 * PI / (larg * 1.45))); x = a / (2 * PI) * n + sorte(L, 1, sem); C = np.floor(x) % n; u, v = x - np.floor(x), (r - r0) / larg - L; d = np.minimum(np.minimum(u, 1 - u) * 2 * PI * r / n, np.minimum(v, 1 - v) * larg); h = alt * np.clip(d / junta, 0, 1) ** .5 + torto * ((sorte(L, C, sem, 2) - .5) * 1.4 + (u - .5) * (sorte(L, C, sem, 3) - .5) * 2) * np.clip(d / junta, 0, 1); q = sorte(L, C, sem, 5) < falta; return np.where(q, -.02, h), np.where(q, .02, sorte(L, C, sem, 1)), d
def rachas(X, Y, tam, sem, larg=.030): Q = ruido(X, Y, tam, 5, sem, .52); return np.clip(1 - np.abs(Q) / (larg * .62), 0, 1) * np.clip((ruido(X, Y, tam * .8, 2, sem + 50) + .15) * 4, 0, 1)
def m_chao(c0, c1, claro, sujo='#07060a', brilha=None, forca=2.2, musgo=None, q_musgo=.0, rug=(.55, .85), umido=.0, terra=None):
    """pedra do chão: o tom vem do relevo ('comp'), a fenda acesa vem de 'lado'"""
    m = Material('chao'); t = m.atributo('comp'); n = m.barulho(2.6, 8, .66, .4); x = m.mistura(m.conta('ADD', m.conta('MULTIPLY', t, .62), m.conta('MULTIPLY', n, .42)), cor(c0), cor(c1)); x = m.mistura(m.faixa(m.barulho(16, 6, .7), .52, .70, 0, .45), x, cor(sujo)); x = m.mistura(m.faixa(m.quina(), .505, .56, 0, .75), x, cor(claro)); o = ao(m, .22, 8); x = m.mistura(m.faixa(o, .35, .92, .92, 0), x, cor(sujo))
    if musgo: x = m.mistura(m.conta('MULTIPLY', m.faixa(m.barulho(.9, 7, .7, .5), .56, .66), m.faixa(o, .5, .95, 1.0, .35)), x, cor(musgo)) if q_musgo else x
    if terra: x = m.mistura(m.faixa(t, .0, .05, 1.0, .0), x, cor(terra))
    d = {'Base Color': x, 'Roughness': m.faixa(n, .3, .7, *rug), 'Coat Weight': umido, 'Coat Roughness': .2}
    if brilha: f = m.atributo('lado'); d['Emission Color'] = m.mistura(m.faixa(f, .3, 1.0), cor(brilha), cor('#ffffff')) if 0 else cor(brilha); d['Emission Strength'] = m.conta('MULTIPLY', f, forca)
    return m.liga(m.no('BsdfPrincipled', d).outputs[0])
def grade_(x0, x1, y0, y1, passo): return np.meshgrid(np.arange(x0, x1 + passo, passo), np.arange(y0, y1 + passo, passo))
def relevo(X, Y, Z, tom, brilho=None): return pano(np.stack([X, Y, Z], 2), tom.astype(F), (np.zeros_like(X) if brilho is None else brilho).astype(F))
def pedras(P, tam=(.10, .34), sem=1, passo=.026):
    """pedras soltas: P = [(x, y)]"""
    rs = np.random.RandomState(sem); L = []
    for x, y in P: r = rs.uniform(*tam); v, f, at = gema(r, rs.uniform(.6, 1.0), rs.randint(5, 9), rs.uniform(.35, .7)); v = v * np.array((rs.uniform(.8, 1.3), rs.uniform(.7, 1.1), rs.uniform(.6, 1.0)), F); L.append(poe((v, f, at), (x, y, r * .22), tuple(rs.uniform(-25, 25, 2)) + (rs.uniform(0, 360),)))
    return solta(L)
def ossos(P, sem=1): rs = np.random.RandomState(sem); return solta([poe(aro_osso(rs.uniform(.30, .55), .050), (x, y, .06), (rs.uniform(80, 100), 0, rs.uniform(0, 360))) for x, y in P])
def raizes(L, sem=1, r=.085): return solta([raiz([(x, y, z) for x, y, z in p], [r, r * .8, r * .5, .008], sem + k, 6, .35, 9, .1, 14, 12) for k, p in enumerate(L)])
def camera(nome, larg, alt, centro, cima, am=None, expo=.0, vista='Khronos PBR Neutral'):
    """vista sem perspectiva nenhuma (as fiadas de laje têm todas a mesma altura na tela, e o jogo pode emendar a sala no meio)"""
    k = float(arg('k', '1.5')); velho = bpy.data.cameras.new
    fotografa_ = fotografa; s = bpy.context.scene
    def ajusta(*_): c = s.camera.data; c.type = 'ORTHO'; c.ortho_scale = alt / U; c.clip_end = 400
    bpy.app.handlers.render_pre.append(ajusta); fotografa_(arg('saida', '/tmp/s') + '/' + nome + '.png', round(larg * k), round(alt * k), centro, alt / U, int(am or arg('am', '20')), 0, cima, expo + float(arg('expo', '0')), vista); bpy.app.handlers.render_pre.clear()
def ceu_(c, f): w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = cor(c); b.inputs[1].default_value = f
def lua_(p, alvo, f, c='#b8c8ff', t=3.0): faixa_de_luz(p, alvo, f, c, t, t)


# ================================================================ Horda: a praça da torre. Centro da imagem = CENTRO do jogo (240, 470); 560 x 1240 pontos
@sala
def horda():
    CI = 62; e = 1 / math.sin(math.radians(CI)); X, Y = grade_(-4.9, 4.9, -10.4 * e, 10.4 * e, .021); r, a = np.hypot(X, Y), np.arctan2(Y, X); h, t, d = roda(X, Y, 1.05, .56, 11, 5, falta=.05); g = ruido(X, Y, 3.2, 6, 3); terra = .06 * g + .05 * ruido(X, Y, .5, 5, 8) - .02; borda_ = np.clip((4.15 + .55 * ruido(X, Y, 1.6, 4, 12) - r) / .25, 0, 1); q = rachas(X, Y, 2.6, 21, .030) * np.clip((r - 1.4) / 1.5, 0, 1); q2 = rachas(X, Y, 4.2, 33, .018) * np.clip((r - 3.0) / 2, 0, 1)
    Z = np.where(r < 1.05, .13 - .02 * (np.abs(np.sin(a * 8)) < .06), h) * borda_ + terra * (1 - borda_ * .85); Z -= .10 * q * borda_ + .12 * q2; gl = np.clip(q * .8 * (ruido(X, Y, 1.8, 3, 40) > .1) + q2 * .9, 0, 1) * np.clip((6.5 - r) / 3, 0, 1); t = np.where(borda_ > .5, np.where(r < 1.05, .55, t), .0); objeto('chao', relevo(X, Y, Z, t, gl), m_chao('#1c1a26', '#6c6880', '#b8b4cc', brilha='#8a30ff', forca=3.0, terra='#201a24')); lu = m_luz('#a050ff', 3.2)
    objeto('runas', solta([poe(aro((0, 0, 0), R, g_), (0, 0, .145)) for R, g_ in ((1.72, .022), (2.36, .026), (2.44, .010))] + [poe(runa_(k, .22, .024), (math.cos(b) * 2.04, math.sin(b) * 2.04, .15), (0, 0, math.degrees(b))) for k, b in enumerate(np.linspace(0, 2 * PI, 14, endpoint=False))]), lu)
    rs = np.random.RandomState(7); P = [(math.cos(b) * k, math.sin(b) * k) for b, k in zip(rs.uniform(0, 2 * PI, 90), rs.uniform(4.0, 9.5, 90))]; objeto('pedras', pedras([p for p in P if abs(p[0]) < 4.8], (.09, .30), 5), PE(.35)); objeto('ossos', ossos([(-3.7, 4.4), (-3.4, 4.6), (3.6, -4.9), (3.9, -4.6), (3.2, 5.6), (-3.8, -5.4)], 3), OS()); [caveira((x, y, .16), (-30, 0, g), .34, OS(), .02) for x, y, g in ((-3.55, 4.95, 30), (3.75, -5.2, -40), (3.6, 6.0, 160))]
    for k, (x, y, al) in enumerate(((-4.0, 3.1, 1.5), (4.0, 3.2, 1.0), (-4.05, -3.3, .8), (4.0, -3.4, 1.3))): V = Volume((-.55, -.55, -.10), (.55, .55, 1.9), .024); V.cone((0, 0, 0), (0, 0, al), .30, .27, .03); V.caixa((0, 0, .08), (.42, .42, .10), .03, .02); xx, yy, zz = eixos_(V); V.D += (.018 * np.cos(np.arctan2(yy, xx) * 12) * (zz > .2)).astype(F); corta(V, (.4, .2, 1), al * .92, .10, .22, k + 2); V.D += .012 * V.ruido(.16, k + 3, 3); objeto('col', poe(V.malha(), (x, y, 0), (0, 0, 20 * k)), PE(.3))
    objeto('raiz', raizes([[(-4.8, 6.5, .1), (-3.6, 6.0, .22), (-2.7, 6.6, .10), (-1.9, 6.1, -.02)], [(4.8, -6.6, .1), (3.7, -6.1, .22), (2.8, -6.8, .10), (1.8, -6.3, -.02)], [(4.8, 7.6, .1), (3.3, 7.8, .24), (2.4, 7.1, .08), (1.6, 7.3, -.02)], [(-4.8, -7.4, .1), (-3.2, -7.9, .24), (-2.2, -7.2, .08), (-1.2, -7.6, -.02)]], 4), m_espinho('#0c0608', '#3a2024', '#a88890')); ceu_('#2a2a40', 1.0); lua_((-6, 7, 11), (0, 0, 0), 3400, '#ccd4ff', 4.0); [luz('POINT', (x, y, .9), (0, 0, 0), 26, '#ff9040', .25) for x, y in ((-3.27, 2.13 * e), (3.27, 2.13 * e), (-3.27, -2.5 * e), (3.27, -2.5 * e))]; luz('POINT', (0, 0, 1.3), (0, 0, 0), 30, '#a060ff', .5); camera('horda', 560, 1240, (0, 0, 0), CI)
RUNAS_ = None
def runa_(k, esc=.12, g=.012):
    arco_ = lambda cx, cy, r, a0, a1, n=12: [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    R = [[arco_(0, .1, .5, 0, 180), [(-.5, .1), (-.5, -.7)], [(.5, .1), (.5, -.7)], [(0, .2), (0, -.7)]], [arco_(0, .36, .36, 0, 360, 18), [(0, 0), (0, -.78)], [(0, -.46), (.34, -.46)], [(0, -.74), (.24, -.74)]], [arco_(-.24, 0, .62, 112, 248), arco_(.24, 0, .62, -68, 68), [(0, .22), (0, -.22)]], [[(-.58, -.66), (-.58, -.22), (-.1, -.22), (-.1, .24), (.44, .24), (.44, .7)]], [arco_(0, -.12, .66, 18, 162), [(-.4, -.46), (-.38, -.46)], [(0, -.58), (.02, -.58)], [(.4, -.46), (.42, -.46)]], [arco_(0, 0, .64, -40, 200), arco_(0, 0, .3, 160, 400)]]
    return solta([tubo_([(y * esc, -x * esc, 0) for x, y in P], [g, g], 7, 3) for P in R[k % 6]])
def torre_horda(estado):
    """0 inteira, 1 rachada, 2 em ruína"""
    V = Volume((-.86, -.86, -.10), (.86, .86, 2.62), .0205); X, Y, Z = eixos_(V); r, a = np.sqrt(X * X + Y * Y), np.arctan2(Y, X); fi = np.floor(Z / .235); zz = Z - fi * .235 - .1175; n = 10; aa = ((a / (2 * PI) * n + fi * .5) % 1.0 - .5) * 2 * PI / n; R = np.interp(Z, [0, .22, .30, 1.62, 1.72, 1.80, 2.4], [.76, .74, .56, .50, .64, .68, .68]); jn = np.maximum(np.abs(zz) - .100, (np.abs(aa) - .285) * .5); V.D = np.maximum(r - R + .022 * np.clip(jn / .02, 0, 1), np.maximum(-Z, Z - 2.12)).astype(F); am = (np.abs(((a / (2 * PI) * 8 + .25) % 1.0) - .5) < .24) & (Z > 1.90); V.D = np.where(am, np.maximum(V.D, 1.90 - Z), V.D).astype(F); V.D = np.maximum(V.D, -np.maximum(r - .52, 1.80 - Z)).astype(F)
    V.D = np.maximum(V.D, -np.maximum(np.hypot(np.maximum(np.abs(X) - .0, 0), np.clip(Z - .52, 0, None)) - .20, Y + .20)).astype(F); [V.D.__setitem__(slice(None), np.maximum(V.D, -np.maximum(np.hypot(X, np.clip(np.abs(Z - 1.22) - .10, 0, None)) - .085, Y + .20)).astype(F)) for _ in (0,)]; V.D += .013 * V.ruido(.14, 5, 3); G = [[(-.20, -.60, 1.95), (-.10, -.58, 1.62), (-.30, -.58, 1.36), (-.18, -.60, 1.02), (-.34, -.62, .74)], [(.40, -.44, 1.86), (.30, -.50, 1.52), (.42, -.46, 1.20), (.30, -.56, .84), (.40, -.52, .50)]]
    if estado: [V.tubo(g, [.012, .045 + .02 * estado, .040, .030, .008], .004, 12, True) for g in G]
    if estado == 2: corta(V, (.55, -.12, 1), 1.72, .16, .30, 5)
    objeto('t', V.malha(), PE(.30)); objeto('p', solta([silhueta([(-.19, .0), (.19, .0)] + [(math.cos(g) * .19, .52 + math.sin(g) * .19) for g in np.linspace(0, PI, 9)], .02, .01, -.50)]), MA(2.0), False); objeto('jan', silhueta([(-.10, 1.08), (.10, 1.08), (.10, 1.36), (-.10, 1.36)], .01, .004, -.36), m_luz('#ffb040' if estado < 2 else '#ff3a20', 2.6)); luz('POINT', (0, -.85, 1.22), (0, 0, 0), 1.6, '#ff9a30', .05)
    if estado: objeto('fogo', solta([tubo_([tuple(np.array(p) * (.97, .955, 1)) for p in g], [.004, .024, .022, .018, .004], 7, 6) for g in G]), m_luz('#b050ff', 2.8))
    if estado < 2: objeto('ferro', solta([espinho((math.cos(b) * .60, math.sin(b) * .60, 2.00), (math.cos(b) * .40, math.sin(b) * .40, 2.52), .105, (math.cos(b) * .16, math.sin(b) * .16, .02), 14, 12) for b in np.arange(5) * 2 * PI / 5 + .35]), FE(.2)); objeto('ouro', solta([poe(aro((0, 0, 0), .67, .045, 'z', 80, 10), (0, 0, 1.76)), poe(aro((0, 0, 0), .55, .035, 'z', 80, 10), (0, 0, 2.06))]), OU(0))
    else: rs = np.random.RandomState(3); objeto('entulho', pedras([(math.cos(b) * k, math.sin(b) * k) for b, k in zip(rs.uniform(0, 6.28, 16), rs.uniform(.80, 1.10, 16))], (.09, .20), 4), PE(.2))
    ceu_('#2a2c44', .7); v_(1.0, b='#c0ccff', b2='#a070ff'); foto('%s/torre%d.png' % (arg('saida', '/tmp/s'), estado), lado=0, cima=24, vista='Khronos PBR Neutral', expo=.0, folga=1.02, px=int(arg('px', '384')))
for _k in (0, 1, 2): S_['torre%d' % _k] = (lambda k: lambda: torre_horda(k))(_k)


# ================================================================ Caçada: a sala inteira, com as paredes. Imagem de 480 x 880 pontos: a sala (432 de largura) vai de 60 a 840.
# As fiadas do chão têm 48 pontos: em tela mais curta o jogo tira fiadas inteiras do meio (de 392 a 632), e a emenda cai numa junta. Nada de enfeite nessa faixa.
FIADA = .8 / math.sin(math.radians(60))
def sala_caca(nome, pal, tema):
    CI = 60; se = math.sin(math.radians(CI)); yt, yb = 380 / U / se, -400 / U / se; X, Y = grade_(-3.66, 3.66, yb - .1, yt + .1, .0195); h, t, d = lajes(X, Y, pal['lx'], FIADA, pal['sem'], .028, .10, pal.get('torto', .045), pal.get('falta', .03)); y_ = Y / FIADA; meio = np.clip(1 - np.abs(np.where((Y < .85) & (Y > -4.7), 0, np.minimum(np.abs(Y - .85), np.abs(Y + 4.7)))) / 1.2, 0, 1); q = rachas(X, Y, pal.get('racha', 2.2), pal['sem'] + 9, pal.get('fino', .022)) * (1 - meio); Z = h - .09 * q + .010 * ruido(X, Y, .5, 4, 5); gl = q * (ruido(X, Y, 1.6, 3, pal['sem'] + 3) > pal.get('acende', .2)) if pal.get('luz') else 0 * X
    objeto('chao', relevo(X, Y, Z, t, gl), m_chao(*pal['pedra'], brilha=pal.get('luz'), forca=2.6, musgo=pal.get('musgo'), q_musgo=1.0 if pal.get('musgo') else 0, umido=pal.get('umido', 0)))
    V = Volume((-4.2, -.34, -.05), (4.2, .34, 1.20), .030); rs = np.random.RandomState(pal['sem'])
    for l in range(4):
        x = -4.2 + (.25 if l % 2 else 0)
        while x < 4.2:
            w = rs.uniform(.22, .36)
            if abs(x + w) > .80: V.caixa((x + w, rs.uniform(-.02, .02), .14 + .275 * l), (w - .016, .27 + rs.uniform(-.02, .02), .124), .030, .008)
            x += 2 * w
    V.caixa((-2.5, .02, .5), (1.72, .22, .5), .01); V.caixa((2.5, .02, .5), (1.72, .22, .5), .01); V.D += .012 * V.ruido(.16, 5, 3); pe = PE(pal.get('musgo_p', .15)) if tema != 'templo' else m_rocha('#14101e', '#4c4068', '#a894d8', esc=1.8); objeto('fundo', poe(V.malha(), (0, yt + .30, 0)), pe); comp = (yt - yb) / 2 + .7
    L = Volume((-.36, -comp, -.05), (.36, comp, .86), .040); y = -comp
    while y < comp:
        w = rs.uniform(.24, .38); [L.caixa((rs.uniform(-.015, .015), y + w, .13 + .27 * k), (.25, w - .016, .122), .030, .008) for k in range(3)]; y += 2 * w
    L.D += .012 * L.ruido(.16, 5, 4); lado = L.malha(); objeto('esq', poe(lado, (-3.86, (yt + yb) / 2, 0)), pe); objeto('dir', poe(lado, (3.86, (yt + yb) / 2, 0), (0, 0, 180)), pe); B = Volume((-4.2, -.30, -.05), (4.2, .30, .50), .034); x = -4.2
    while x < 4.2:
        w = rs.uniform(.24, .40); B.caixa((x + w, rs.uniform(-.015, .015), .20), (w - .016, .24, .20), .030, .008); x += 2 * w
    B.D += .012 * B.ruido(.16, 5, 5); objeto('frente', poe(B.malha(), (0, yb - .26, 0)), pe); T, Bz = yt - .06, yb
    if tema == 'masmorra': objeto('corr', solta([corrente([(x, T + .02, .95), (x + .06, T - .02, .60), (x - .02, T - .05, .28)], .17, .12, .026, 4, 3) for x in (-2.9, -2.55, 2.55, 2.9)] + [poe(aro((0, 0, 0), .11, .032, 'y'), (x, T - .06, .16)) for x in (-2.9, -2.55, 2.55, 2.9)]), FE(.5)); objeto('grade', solta([tubo_([(sx + dx, sy - .36, .10), (sx + dx, sy + .36, .10)], [.040, .040], 8, 3) for sx, sy in ((-2.9, T - 1.5), (2.9, Bz + 1.6)) for dx in (-.30, -.10, .10, .30)] + [tubo_([(sx - .40, sy + s * .36, .10), (sx + .40, sy + s * .36, .10)], [.045, .045], 8, 3) for sx, sy in ((-2.9, T - 1.5), (2.9, Bz + 1.6)) for s in (-1, 1)]), FE(.6)); objeto('ossos', ossos([(-3.1, T - 2.8), (-2.8, T - 3.1), (3.0, Bz + .8), (2.6, Bz + .6), (3.0, T - 1.6)], 3), OS()); objeto('pd', pedras([(-3.3, Bz + .5), (-3.0, Bz + .25), (3.3, T - .5), (3.35, T - .9), (-3.35, T - 3.6), (-3.3, Bz + 1.2)], (.10, .22), 4), PE(.3)); caveira((-3.1, T - 2.4, .16), (-28, 0, 30), .30, OC(), .024)
    if tema == 'cripta':
        for x in (-3.0, -1.72, 1.72, 3.0): caveira((x, T - .10, .58), (6, 0, 6 * x), .27, OC(), .020)
        vl = [(-3.25, T - .5, .22), (-3.02, T - .3, .12), (-3.35, T - .9, .08), (3.25, T - .5, .20), (3.02, T - .35, .10), (3.3, Bz + .6, .18), (3.05, Bz + .35, .08), (-3.3, Bz + .6, .16), (-3.05, Bz + .35, .10)]; objeto('velas', solta([torno([(0, 0), (.09, 0), (.085, .10 + h), (.055, .14 + h), (0, .12 + h)], 20, (x, y, .06)) for x, y, h in vl]), m_cera('#a89468', '#ece0bc', '#4a3a1e', '#ffb050', .94, .9)); objeto('fogo', solta([poe(chama(.26, .055, k, (0, 0, 0), 2), (x, y, .17 + h)) for k, (x, y, h) in enumerate(vl) if h > .1]), m_chama('#fff4c8', '#ffa020', '#b83004', 2.0)); [luz('POINT', (x, y, .60), (0, 0, 0), 10, '#ffb060', .1) for x, y in ((-3.1, T - .6), (3.1, T - .6), (3.1, Bz + .6), (-3.1, Bz + .6))]; objeto('ossos', ossos([(-2.9, T - 2.0), (-3.1, T - 2.4), (-2.7, T - 2.5), (3.0, T - 2.2), (2.6, T - 1.2), (-2.4, Bz + .9), (.6, T - .5), (-.8, Bz + .4), (2.2, Bz + .5), (3.1, Bz + 1.7)], 5), OS()); [caveira((x, y, .16), (-28, 0, g), .30, OC(), .024) for x, y, g in ((-3.15, T - 1.6, 40), (3.05, Bz + 1.3, -60), (2.75, T - 1.7, 200), (-2.0, Bz + .4, 100))]
    if tema == 'templo': objeto('cr', solta([cristal((x, y, -.05), (x + dx, y + dy, al), al * .24, 6, k, .56, .6) for k, (x, y, dx, dy, al) in enumerate(((-3.25, T - .3, .2, -.1, 1.1), (-2.95, T - .15, .3, -.1, .7), (-3.4, T - .7, .1, -.2, .6), (3.25, T - .3, -.2, -.1, 1.0), (3.45, T - .7, -.1, -.2, .7), (3.0, T - .1, -.2, -.1, .5), (-3.3, Bz + .5, .2, .1, .9), (-3.0, Bz + .25, .2, .1, .5), (3.3, Bz + .5, -.2, .1, .8), (3.45, Bz + .9, -.1, .2, .6), (-3.45, T - 3.2, .2, .0, .6), (3.45, T - 2.6, -.2, 0, .55)))]), m_cristal('#160440', '#9a5cf0', .62, .6, .20, .16), False); [luz('POINT', (x, y, .7), (0, 0, 0), 9, '#a060ff', .2) for x, y in ((-3.0, T - .5), (3.0, T - .5), (-3.0, Bz + .6), (3.0, Bz + .6))]
    ceu_(pal['ceu'], .80); lua_((-5, 5, 9), (0, 0, 0), pal.get('lua', 1500), pal.get('c_lua', '#d8dcff'), 3.5); [luz('POINT', (x, T - .35, 1.15), (0, 0, 0), 20, pal.get('fogo', '#ff9040'), .2) for x in (-2.36, 2.36)]; camera(nome, 480, 880, (0, 0, 0), CI)
@sala
def masmorra(): sala_caca('masmorra', dict(lx=1.05, sem=3, pedra=('#1e1c26', '#66627a', '#b0acc4'), musgo='#26381e', ceu='#2a2a3a', umido=.12), 'masmorra')
@sala
def cripta(): sala_caca('cripta', dict(lx=1.45, sem=8, pedra=('#241e1a', '#7c7060', '#d4c6aa'), ceu='#2e2826', lua=1300, c_lua='#f0e6d8', falta=.05, torto=.07, racha=1.6), 'cripta')
@sala
def templo(): sala_caca('templo', dict(lx=.92, sem=5, pedra=('#14101e', '#4c4066', '#aa98d8'), luz='#8a30ff', ceu='#221c34', lua=1500, c_lua='#d8ccff', umido=.35, torto=.02, racha=2.8, fino=.016, acende=.0), 'templo')
def sprite(nome, lado=0, cima=28, **q): foto('%s/%s.png' % (arg('saida', '/tmp/s'), nome), lado=lado, cima=cima, vista='Khronos PBR Neutral', expo=.0, folga=1.02, px=int(arg('px', '384')), **q)
def portao(aberto):
    """o portão de ferro e madeira no arco de pedra, no meio da parede do fundo"""
    V = Volume((-1.10, -.40, -.05), (1.10, .40, 1.72), .022); [V.caixa((l * .84, 0, .14 + .27 * k), (.20, .32, .125), .035, .012) for l in (-1, 1) for k in range(4)]
    for k in range(7): g = math.radians(6 + 168 / 6 * k); V.caixa((math.cos(g) * .84, 0, 1.02 + math.sin(g) * .50), (.20, .32 + .05 * (k == 3), .135), .035, .012, np.array(mathutils.Euler((0, -g * .92, 0)).to_matrix(), F))
    V.D += .010 * V.ruido(.12, 5, 3); objeto('arco', V.malha(), PE(.25)); caveira((0, -.36, 1.62), (6, 0, 0), .26, OS(), .02); topo = lambda x: 1.02 + .36 * math.sqrt(max(0, 1 - (x / .66) ** 2)); xs = np.linspace(-.64, .64, 7)
    if aberto: objeto('luz', silhueta([(-.66, 0), (.66, 0)] + [(x, topo(x)) for x in np.linspace(.66, -.66, 14)], .01, .004, .10), m_luz('#ffc860', 2.6)); objeto('folhas', solta([poe(silhueta([(0, 0), (.60, 0), (.60, 1.10), (0, 1.30)], .04, .02), (l * .66, -.06, 0), (0, 0, l * 74 if l < 0 else 180 + 74)) for l in (-1, 1)]), MA(1.4), False); luz('POINT', (0, -.7, .6), (0, 0, 0), 14, '#ffc060', .2)
    else: objeto('tabuas', solta([silhueta([(a + .008, 0), (b - .008, 0)] + [(x, topo(x) - .02) for x in np.linspace(b - .008, a + .008, 5)], .05, .018, .02) for a, b in zip(xs[:-1], xs[1:])]), MA(1.4), False); objeto('fe', solta([silhueta([(-.62, z - .06), (.62, z - .06), (.62, z + .06), (-.62, z + .06)], .02, .012, -.07) for z in (.26, .92)] + [poe(bolota_(.034, 12, 8), (x, -.11, z)) for z in (.26, .92) for x in np.linspace(-.52, .52, 6)] + [poe(aro((0, 0, 0), .10, .026, 'y'), (l * .14, -.13, .58)) for l in (-1, 1)] + [tubo_([(0, -.10, 0), (0, -.10, 1.34)], [.020, .020], 7, 3)]), FE(.35)); objeto('selo', poe(gema(.12, .7, 8, .5), (0, -.12, .92), (90, 0, 0)), m_luz('#ff3a24', 1.8), False)
    ceu_('#2a2c44', .7); v_(1.0, b='#c0ccff', b2='#ffb070'); sprite('portao%d' % aberto)
for _k in (0, 1): S_['portao%d' % _k] = (lambda k: lambda: portao(k))(_k)
def pilar(tema):
    """obstáculo da Caçada: coluna partida, sarcófago em pé ou cristal do Vazio"""
    ceu_('#2a2c44', .7)
    if tema == 'masmorra': V = Volume((-.60, -.60, -.05), (.60, .60, 1.86), .020); V.caixa((0, 0, .11), (.50, .50, .11), .03, .02); V.caixa((0, 0, .27), (.42, .42, .06), .03, .02); V.cone((0, 0, .30), (0, 0, 1.70), .34, .30, .02); X, Y, Z = eixos_(V); V.D += (.022 * np.cos(np.arctan2(Y, X) * 14) * (Z > .36)).astype(F); corta(V, (.35, -.10, 1), 1.52, .12, .26, 3); V.D += .012 * V.ruido(.14, 5, 3); objeto('c', V.malha(), PE(.35)); objeto('corr', solta([tubo_malha_([(math.cos(a) * .37, math.sin(a) * .37, .86 + .10 * math.sin(a * 2)) for a in np.linspace(0, 2 * PI, 40)], [.030, .030], 8)]), FE(.5))
    elif tema == 'cripta': V = Volume((-.60, -.50, -.05), (.60, .50, 1.90), .020); X, Y, Z = eixos_(V); w = np.interp(Z, [0, .10, .16, 1.10, 1.70], [.50, .50, .34, .46, .28]); V.D = np.maximum(np.maximum(np.abs(X) - w, np.abs(Y) - .26 - .10 * (Z < .14)), np.maximum(-Z, Z - 1.72)).astype(F) * .9; V.D = np.maximum(V.D, -np.maximum(np.maximum(np.abs(X) - w + .09, Y + .20), np.maximum(.26 - Z, Z - 1.62))).astype(F); V.D += .010 * V.ruido(.14, 5, 3); objeto('c', V.malha(), m_rocha('#2a221a', '#8a7860', '#dcc8a4', musgo=.2, esc=1.8)); caveira((0, -.22, 1.24), (4, 0, 0), .30, OS(), .016); objeto('br', solta([tubo_([(l * .26, -.24, .96), (l * .20, -.30, .66), (-l * .10, -.32, .60)], [.040, .036, .028], 8, 6) for l in (-1, 1)] + [tubo_([(-.20, -.24, z), (0, -.31, z - .02), (.20, -.24, z)], [.026, .030, .026], 8, 6) for z in (.88, .76)]), OS()); [bola_de_luz((x * .30, -.22 - .40 * .30, 1.26), (.026, .016, .026), m_luz('#ff5a20', 4)) for x in (-.235, .235)]
    else: objeto('c', solta([cristal((dx * .5, dy * .5, -.05), (dx, dy, al), al * .19 + .04, 6, k, .56, .6) for k, (dx, dy, al) in enumerate(((.04, .05, 1.80), (-.34, -.06, 1.10), (.36, .02, 1.20), (-.14, -.30, .74), (.20, -.30, .62), (-.44, .16, .70), (.46, .18, .64)))]), m_cristal('#160440', '#9a5cf0', .62, .6, .20, .16), False); objeto('b', pedras([(math.cos(a) * .50, math.sin(a) * .46) for a in np.linspace(0, 2 * PI, 14, endpoint=False)], (.10, .20), 3), m_rocha('#14101e', '#4c4068', '#a894d8', esc=1.8))
    v_(1.0, b='#c0ccff', b2='#b080ff'); sprite('pilar_' + tema)
for _k in ('masmorra', 'cripta', 'templo'): S_['pilar_' + _k] = (lambda k: lambda: pilar(k))(_k)
def estacas(alto):
    objeto('b', silhueta([(-.92, -.92), (.92, -.92), (.92, .92), (-.92, .92)], .05, .04), m_rocha('#121218', '#3c3c48', '#8c8c9c', esc=2), False); [setattr(o, 'rotation_euler', (-PI / 2, 0, 0)) for o in bpy.data.objects if o.name.startswith('b')]; P = [(x, y) for x in (-.60, -.20, .20, .60) for y in (-.60, -.20, .20, .60)]; objeto('f', solta([torno([(0, .07), (.14, .07), (.15, .10), (.11, .11), (0, .085)], 18, (x, y, 0)) for x, y in P]), m_breu())
    if alto: objeto('e', solta([ponta((x, y, .05), (x + .02, y, .95), .105, .105, (0, 0, 0), (0, -1, 0), 14, 12, 2.0, .9) for x, y in P]), ACO()); objeto('s', solta([ponta((x, y, .62), (x + .02, y, .96), .062, .062, (0, 0, 0), (0, -1, 0), 8, 10, 2.0, .9) for x, y in P[::3]]), m_pedra('#3a0004', '#b01018', .1))
    ceu_('#2a2c44', .7); v_(1.0, b='#c0ccff', b2='#ff9080'); sprite('estacas%d' % alto, 0, 60)
for _k in (0, 1): S_['estacas%d' % _k] = (lambda k: lambda: estacas(k))(_k)


# ================================================================ Refúgio: a clareira lá fora (480 x 1080) e o quarto por dentro (480 x 460, com a sala de 372 x 318 começando em 54, 74)
@sala
def clareira():
    CI = 62; se = math.sin(math.radians(CI)); al = 1080 / U / se / 2 + .3; X, Y = grade_(-4.3, 4.3, -al, al, .022); yy = Y * se * U; g = ruido(X, Y, 3.6, 6, 3); cam = np.exp(-((X - .5 * np.sin(Y * .5) * np.clip((Y - 3) / 4, 0, 1)) / .85) ** 2) * (Y > 1.0); Z = .10 * g + .05 * ruido(X, Y, .45, 5, 8) - .10 * cam; q = rachas(X, Y, 3.4, 21, .016); Z -= .08 * q; h, t, d = lajes(X + .2 * ruido(X, Y, 1.5, 3, 5), Y, .62, .52, 4, .03, .10, .06, .35); Z = np.where((cam > .5) & (t > .03), Z + h, Z); tom = np.where((cam > .5) & (t > .03), t, .0); objeto('chao', relevo(X, Y, Z, tom, q * (ruido(X, Y, 2, 3, 9) > .15)), m_chao('#1a1a24', '#5c5a70', '#a09cb8', brilha='#7a30ff', forca=1.6, terra='#131018', musgo='#16241a', q_musgo=1))
    rs = np.random.RandomState(7); P = [(rs.uniform(-4.1, 4.1), rs.uniform(-al, al)) for _ in range(90)]; objeto('pedras', pedras([p for p in P if abs(p[0]) > 1.3 or p[1] < 0], (.08, .28), 5), PE(.4)); V = Volume((-.7, -.7, -.05), (.7, .7, 3.4), .030); V.tubo([(0, 0, -.1), (.05, 0, .8), (-.08, .05, 1.7), (.10, 0, 2.6)], [.24, .17, .13, .07], .05, 14); [V.tubo([(a, 0, z), (a + dx * .5, dy * .5, z + .30), (a + dx, dy, z + .62)], [.075, .05, .02], .04, 10) for a, z, dx, dy in ((.0, 1.1, -.55, .1), (-.05, 1.5, .55, -.1), (.0, 1.9, -.45, -.2), (.05, 2.2, .40, .2))]; [V.tubo([(0, 0, .12), (math.cos(b) * .35, math.sin(b) * .35, .05), (math.cos(b) * .62, math.sin(b) * .62, -.02)], [.11, .07, .03], .06, 8) for b in np.arange(5) * 1.26]; V.D += (.02 * V.ruido(.10, 4, 2)).astype(F); ar = V.malha(); objeto('arv', solta([poe(ar, (x, y, 0), (0, 0, g_), k) for x, y, g_, k in ((-3.5, 7.4, 0, 1.0), (3.5, 7.8, 120, 1.1), (-2.4, 8.9, 200, .8), (2.6, 9.2, 70, .85), (-3.9, 4.9, 250, .9), (3.9, 5.2, 30, .8), (-3.7, -8.0, 90, .9), (3.8, -8.4, 160, 1.0))]), m_espinho('#0c0809', '#2c1e22', '#8a7480'))
    objeto('cerca', solta([tubo_([(x, y, -.05), (x + rs.uniform(-.08, .08), y, .75)], [.06, .045], 8, 4) for x, y in ((-3.6, 3.2), (-3.0, 3.5), (-2.4, 3.6), (3.6, 3.3), (3.0, 3.5), (2.5, 3.7))] + [tubo_([(-3.7, 3.2, .5), (-2.3, 3.6, .46)], [.035, .035], 7, 3), tubo_([(3.7, 3.3, .5), (2.9, 3.55, .28)], [.035, .035], 7, 3)]), MA()); objeto('ossos', ossos([(-1.6, 5.6), (1.7, 6.6), (-2.6, 6.4), (2.4, 4.6)], 3), OS()); caveira((1.55, 5.2, .16), (-28, 0, -30), .32, OS(), .022); ceu_('#1e2438', 1.0); lua_((-5, 9, 10), (0, 2, 0), 3000, '#c0d0ff', 3.0); camera('clareira', 480, 1080, (0, 0, 0), CI)
@sala
def quarto():
    """imagem de 480 x 460: a sala vai de x 54 a 426 e de y 74 a 392; parede do fundo com vão da porta no meio (92 de largura)"""
    CI = 62; se, co_ = math.sin(math.radians(CI)), math.cos(math.radians(CI)); yt, yb = (230 - 74) / U / se, (230 - 392) / U / se; w = 372 / U / 2; X, Y = grade_(-w - .1, w + .1, yb - .1, yt + .1, .016); T = np.floor(Y / .30); u = Y / .30 - T; xx = X / 1.9 + sorte(T, 0, 3) * 3; C = np.floor(xx); d = np.minimum(np.minimum(u, 1 - u) * .30, np.minimum(xx - C, 1 - xx + C) * 1.9); veio = np.sin((Y * 60 + 3 * ruido(X * .3, Y * 3, .5, 4, 6) * 6)) * .003; tom = sorte(T, C, 5, 1); Z = .05 * np.clip(d / .014, 0, 1) ** .5 + .018 * (sorte(T, C, 5, 2) - .5) + veio; m = Material('tabua'); at = m.atributo('comp'); n = m.no('NoiseTexture', {'Scale': 3.0, 'Detail': 8.0, 'Roughness': .7}).outputs[0] if 0 else m.barulho(3, 8, .7, .5); x = m.mistura(m.conta('ADD', m.conta('MULTIPLY', at, .7), m.conta('MULTIPLY', n, .35)), cor('#2c170b'), cor('#9a6236')); x = m.mistura(m.faixa(m.quina(), .505, .56, 0, .6), x, cor('#d09a60')); x = m.mistura(m.faixa(ao(m, .10, 8), .3, .9, .95, 0), x, cor('#0c0603')); objeto('chao', relevo(X, Y, Z, tom), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n, .3, .7, .40, .70), 'Coat Weight': .12}).outputs[0]))
    objeto('pregos', solta([poe(bolota_(.018, 8, 6), (rs_x, .30 * k + .15, .055)) for k in range(int(yb / .30) - 1, int(yt / .30) + 1) for rs_x in (-2.6, -.9, .9, 2.6)]), FE(.4)); rs = np.random.RandomState(5); V = Volume((-3.7, -.34, -.05), (3.7, .34, 1.32), .026)
    for l in range(4):
        x_ = -3.7 + (.22 if l % 2 else 0)
        while x_ < 3.7:
            q = rs.uniform(.18, .32)
            if abs(x_ + q) > .92: V.caixa((x_ + q, rs.uniform(-.02, .02), .16 + .30 * l), (q - .014, .28 + rs.uniform(-.02, .02), .136), .030, .008)
            x_ += 2 * q
    V.caixa((-2.3, .02, .6), (1.36, .22, .6), .01); V.caixa((2.3, .02, .6), (1.36, .22, .6), .01); V.D += .012 * V.ruido(.16, 5, 3); pe = PE(.2); objeto('fundo', poe(V.malha(), (0, yt + .30, 0)), pe); comp = (yt - yb) / 2 + .5; L = Volume((-.34, -comp, -.05), (.34, comp, .95), .030); y_ = -comp
    while y_ < comp:
        q = rs.uniform(.20, .32); [L.caixa((rs.uniform(-.015, .015), y_ + q, .14 + .29 * k), (.24, q - .014, .130), .030, .008) for k in range(3)]; y_ += 2 * q
    L.D += .012 * L.ruido(.16, 5, 4); la = L.malha(); objeto('esq', poe(la, (-w - .25, (yt + yb) / 2, 0)), pe); objeto('dir', poe(la, (w + .25, (yt + yb) / 2, 0), (0, 0, 180)), pe); B = Volume((-3.7, -.30, -.05), (3.7, .30, .52), .030); x_ = -3.7
    while x_ < 3.7:
        q = rs.uniform(.20, .34); B.caixa((x_ + q, rs.uniform(-.015, .015), .22), (q - .014, .24, .21), .030, .008); x_ += 2 * q
    B.D += .012 * B.ruido(.16, 5, 5); objeto('frente', poe(B.malha(), (0, yb - .28, 0)), pe); Tt, Bb = yt, yb
    U_, V_ = np.meshgrid(np.linspace(-1, 1, 80), np.linspace(-1, 1, 40)); rr = np.sqrt(U_ ** 2 + V_ ** 2); objeto('tapete', pano(np.stack([U_ * 1.10, V_ * .62 + Bb + .74, .075 + .012 * np.sin(U_ * 9) * np.cos(V_ * 7)], 2)), m_tecido('#3a0408', '#a0161e', '#f07060')); objeto('franja', solta([tubo_malha_([(sx * (1.10 + .10 * q), Bb + .74 + y, .07 - .02 * q) for q in (0, .5, 1)], [.014, .010], 5) for sx in (-1, 1) for y in np.linspace(-.58, .58, 13)] + [tubo_malha_([(sx * .92, y * .50 + Bb + .74, .10) for y in np.linspace(-1, 1, 8)], [.022, .022], 6) for sx in (-1, 1)] + [tubo_malha_([(x * .92, sy * .50 + Bb + .74, .10) for x in np.linspace(-1, 1, 14)], [.022, .022], 6) for sy in (-1, 1)]), m_tecido('#7a5a1a', '#e0b050', '#fff0b0'))
    ma = MA(1.6); objeto('barril', solta([poe(torno([(0, 0), (.22, 0), (.28, .20), (.29, .36), (.28, .52), (.22, .72), (.20, .70), (0, .69)], 24), (x, y, .04)) for x, y in ((-w + .34, Tt - .36), (-w + .86, Tt - .30))]), ma); objeto('aros', solta([poe(aro((0, 0, 0), r, .020), (x, y, .04 + z)) for x, y in ((-w + .34, Tt - .36), (-w + .86, Tt - .30)) for r, z in ((.265, .12), (.265, .60))]), FE(.5)); objeto('mesa', solta([silhueta([(w - 1.12, .46), (w - .16, .46), (w - .16, .54), (w - 1.12, .54)], .26, .02, Tt - .42)] + [tubo_([(x, y, 0), (x, y, .48)], [.045, .040], 8, 3) for x in (w - 1.04, w - .24) for y in (Tt - .62, Tt - .22)]), ma, False); objeto('vela', solta([torno([(0, 0), (.07, 0), (.065, .18), (.04, .22), (0, .20)], 18, (w - .40, Tt - .44, .55)), torno([(0, 0), (.055, 0), (.05, .10), (.03, .13), (0, .12)], 18, (w - .58, Tt - .36, .55))]), m_cera('#a89468', '#ece0bc', '#4a3a1e', '#ffb050', .94, .9)); objeto('fogo', solta([poe(chama(.24, .05, 3, (0, 0, 0), 2), (w - .40, Tt - .44, .74)), poe(chama(.18, .04, 5, (0, 0, 0), 2), (w - .58, Tt - .36, .65))]), m_chama('#fff4c8', '#ffa020', '#b83004', 2.0)); c, f = livro(.40, .52, .12, .012); objeto('liv', poe(solta([c]), (w - .90, Tt - .42, .62), (90, 0, 20)), m_couro('#14062a', '#4a1c86', '#b088f0')); objeto('livf', poe(solta([f]), (w - .90, Tt - .42, .62), (90, 0, 20)), PAG())
    objeto('caixas', solta([poe(silhueta([(-.24, 0), (.24, 0), (.24, .44), (-.24, .44)], .20, .02), p, (0, 0, g)) for p, g in (((-w + .34, Bb + .38, .04), 8), ((w - .36, Bb + .40, .04), -10), ((w - .40, Bb + .94, .04), 4))]), ma, False); ceu_('#2a1c18', .55); lua_((-3, 3, 8), (0, 0, 0), 420, '#ffd8b0', 3.0); [luz('POINT', p, (0, 0, 0), e_, '#ff9a48', .15) for p, e_ in (((-w + .55, Tt - .25, 1.2), 22), ((w - .55, Tt - .30, 1.2), 26), ((0, Bb + 1.4, 1.8), 26))]; camera('quarto', 480, 460, (0, 0, 0), CI)
def porta_ref(estado):
    """a porta do Refúgio vista de dentro e de cima: 0 inteira, 1 rachada, 2 no chão"""
    ma = MA(1.3); xs = np.linspace(-.92, .92, 8); rs = np.random.RandomState(4); L = []
    for k, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        if estado == 0: L.append(silhueta([(a + .008, 0), (b - .008, 0), (b - .008, 1.32), (a + .008, 1.32)], .06, .018))
        elif estado == 1: q = 1.32 - (.0, .30, .0, .52, .12, .0, .24)[k]; L.append(poe(silhueta([(a + .008, 0), (b - .008, 0), (b - .008, q), ((a + b) / 2, q - .10 - .06 * (k % 2)), (a + .008, q - .02)], .06, .014), (0, 0, 0), (0, rs.uniform(-1.5, 1.5), 0)))
        else: L.append(poe(silhueta([(-.12, 0), (.12, 0), (.12, rs.uniform(.7, 1.2)), (0, rs.uniform(.6, .9)), (-.12, rs.uniform(.7, 1.1))], .05, .014), (rs.uniform(-.85, .85), rs.uniform(-.9, .1), .06 + .05 * k), (90 + rs.uniform(-14, 14), 0, rs.uniform(-160, 160))))
    objeto('t', solta(L), ma, False); fe = FE(.4)
    if estado < 2: objeto('fe', solta([silhueta([(-.92, z - .07), (.92, z - .07), (.92, z + .07), (-.92, z + .07)], .025, .012, -.075) for z in (.28, 1.02)] + [poe(bolota_(.036, 12, 8), (x, -.12, z)) for z in (.28, 1.02) for x in np.linspace(-.80, .80, 7)]), fe); objeto('tranca', silhueta([(-1.04, .56), (1.04, .56), (1.04, .76), (-1.04, .76)], .07, .03, -.20), MA(2.0), False); objeto('gan', solta([silhueta([(l * .66 - .07, .48), (l * .66 + .07, .48), (l * .66 + .07, .84), (l * .66 - .07, .84)], .03, .02, -.28) for l in (-1, 1)]), fe, False)
    else: objeto('fe', solta([poe(silhueta([(-.5, -.06), (.4, -.06), (.4, .06), (-.5, .06)], .02, .01), (.2, -.5, .30), (80, 10, 30)), poe(silhueta([(-.4, -.06), (.4, -.06), (.4, .06), (-.4, .06)], .02, .01), (-.4, -.2, .26), (100, 0, -40))]), fe)
    if estado == 1: objeto('gar', solta([tubo_([(x, -.085, 1.10), (x + .10, -.09, .72), (x + .22, -.085, .30)], [.004, .030, .004], 7, 6) for x in (-.34, -.16, .02)]), m_luz('#ff5a2a', 1.2))
    ceu_('#2a1c18', .7); v_(1.0, b='#c0ccff', b2='#ffb070'); sprite('porta%d' % estado, 0, 34)
for _k in (0, 1, 2): S_['porta%d' % _k] = (lambda k: lambda: porta_ref(k))(_k)
@sala
def pedestal():
    """a base de pedra de cada obra do Refúgio"""
    objeto('p', torno([(0, 0), (.92, 0), (.96, .06), (.90, .12), (.84, .14), (.80, .26), (.86, .32), (.86, .38), (.78, .40), (.70, .37), (0, .36)], 12, n=3), PE(.15), False); objeto('o', solta([poe(aro((0, 0, 0), .74, .030, 'z', 80, 8), (0, 0, .385)), poe(aro((0, 0, 0), .93, .028, 'z', 80, 8), (0, 0, .07))]), OU(0)); objeto('r', poe(aro((0, 0, 0), .56, .020, 'z', 80, 8), (0, 0, .375)), m_luz('#ff9a4a', 1.6)); ceu_('#2a1c18', .7); v_(1.0, b='#c0ccff', b2='#ffb070'); sprite('pedestal', 0, 40)


# ================================================================ Colosso: o campo em perspectiva baixa (600 x 440 pontos, o alto da imagem é a linha do horizonte), o céu com a lua e as ruínas (600 x 780) e as peças dos ataques
@sala
def campo():
    CI = 19; se = math.sin(math.radians(CI)); prof = 440 / U / se; X, Y = grade_(-5.6, 5.6, -prof / 2 - 1, prof / 2 + 3.5, .030); h, t, d = lajes(X, Y, 1.9, 1.7, 6, .04, .16, .16, .10); q = rachas(X, Y, 5.0, 31, .040); fim = np.clip((ruido(X, Y, 4, 4, 9) + .55) * 3, 0, 1); Z = h * fim + .10 * ruido(X, Y, 1.4, 5, 5) - .22 * q; gl = q * np.clip((Y + prof / 2) / prof * 1.4 - .1, 0, 1); objeto('chao', relevo(X, Y, Z, np.where(fim > .4, t, .0), gl), m_chao('#1c1624', '#5e5270', '#b8a4d0', brilha='#a030ff', forca=3.0, terra='#1a1420', umido=.0, rug=(.85, 1.0)))
    rs = np.random.RandomState(4); objeto('pd', pedras([(rs.uniform(-5.4, 5.4), rs.uniform(-prof / 2, prof / 2 + 2)) for _ in range(34)], (.08, .34), 5), PE(.1)); objeto('os', ossos([(-4.2, -4.5), (-3.8, -4.9), (4.3, -3.0), (3.6, 4.0), (-3.0, 6.0)], 3), OS()); caveira((-4.4, -3.6, .2), (-20, 0, 30), .42, OS(), .022); objeto('espadas', solta([poe(poe(lamina_(1.5, .12), (0, 0, 0), (180, 0, 0)), (x, y, 1.1), (g, 0, g2)) for x, y, g, g2 in ((4.2, 5.0, 12, 40), (-4.6, 8.0, -14, 10), (2.9, 11.0, 8, 80))]), ACO()); ceu_('#2a2240', 1.0); lua_((3, 8, 12), (0, 0, 0), 1900, '#dccaff', 5.0); lua_((-6, -9, 9), (0, 0, 0), 700, '#ffc0b8', 5.0); camera('campo', 600, 440, (0, 0, 0), CI)
@sala
def ceu():
    """céu de tempestade: nuvens, lua com crateras e as torres quebradas em silhueta, com a bruma no pé"""
    X, Z = np.meshgrid(np.linspace(-19, 19, 400), np.linspace(-6.8, 6.8, 300)); m = Material('nuvem'); g = m.no('SeparateXYZ', {'Vector': pos(m)}).outputs; n1 = m.barulho(.42, 9, .60, .9); n2 = m.barulho(.95, 9, .62, .6); alt_ = m.faixa(g['Z'], -5.0, 5.5); x = m.mistura(alt_, cor('#6a1c4a'), cor('#120a26')); x = m.mistura(m.faixa(n1, .42, .70), x, cor('#3c2460')); x = m.mistura(m.faixa(m.conta('MULTIPLY', n1, n2), .27, .44, 0, .8), x, cor('#8a5cb4')); dx = m.conta('SUBTRACT', g['X'], 1.87); dz = m.conta('SUBTRACT', g['Z'], 2.8); r = m.conta('SQRT', m.conta('ADD', m.conta('MULTIPLY', dx, dx), m.conta('MULTIPLY', dz, dz))); x = m.mistura(m.faixa(r, .9, 4.2, .62, 0), x, cor('#c8a0ff')); mt = m.liga(m.no('Emission', {'Color': x, 'Strength': .62}).outputs[0]); objeto('ceu', pano(np.stack([X, 0 * X + 6, Z], 2)), mt)
    V = Volume((-1.25, -1.25, -1.25), (1.25, 1.25, 1.25), .032); V.bola((0, 0, 0), (1.0, 1.0, 1.0), 0); rs = np.random.RandomState(6)
    for _ in range(16): a, b = rs.uniform(-1.1, 1.1), rs.uniform(-1.0, 1.0); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); k = rs.uniform(.10, .30); V.bola(tuple(d * (1.0 + k * .72)), (k, k, k), .04, True)
    V.D += .012 * V.ruido(.3, 4, 4); mm = Material('lua'); n = mm.barulho(2.2, 7, .62); objeto('lua', poe(V.malha(), (1.87, 3.2, 2.8)), mm.liga(mm.no('BsdfPrincipled', {'Base Color': mm.mistura(mm.faixa(n, .35, .65), cor('#8a7ab0'), cor('#f0e6ff')), 'Roughness': .95, 'Emission Color': cor('#c8b0f0'), 'Emission Strength': .28}).outputs[0]))
    pe = m_rocha('#0a0612', '#241a34', '#5a4680', esc=1.4)
    for k, (x_, z, e, g_) in enumerate(((-4.1, -4.6, 2.3, 3), (-2.7, -5.2, 1.6, -5), (4.3, -4.6, 2.2, -4), (3.0, -5.4, 1.5, 6), (-5.0, -5.4, 1.6, 0), (.6, -6.2, 1.2, 2))): m_ = torre_((0, 0, 0), 1.0, .030, True); W = m_; objeto('tr', poe(W, (x_, 2.0 + .2 * k, z), (0, g_, 40 * k), (e)), pe)
    objeto('muro', solta([silhueta([(-5.4, -7.0)] + [(x_, -5.6 + .35 * math.sin(x_ * 2.3) + .25 * math.sin(x_ * 5.1)) for x_ in np.linspace(-5.4, 5.4, 40)] + [(5.4, -7.0)], .2, .02, 1.2)]), pe, False); ceu_('#241838', .8); lua_((6, -2, 7), (0, 3, 1), 900, '#e8d8ff', 2.0); luz('POINT', (1.8, 1.2, 2.8), (0, 0, 0), 60, '#d8c0ff', .4); camera('ceu', 600, 780, (0, 0, 0), 0)
@sala
def meteoro():
    """uma pedra do céu em chamas, caindo da esquerda para a direita"""
    d = np.array((-.50, 0, .866)); V = Volume((-.62, -.62, -.62), (.62, .62, .62), .017); V.bola((0, 0, 0), (.44, .44, .44), .03); V.rocha(.24, .040, .045, .036, 5, .25, .06); objeto('p', V.malha(), m_brasa('#120806', '#4a2c22', ('#ff4a08', '#ffd060'), .10, 2.6, 2.2, None, .1, 0, (.5, .8), quina='#d08a60')); u = np.cross(d, (0, 1, 0)); L = []
    for k, (x, h, r) in enumerate(((0, 2.5, .40), (.26, 1.9, .24), (-.26, 2.0, .24), (.40, 1.2, .13), (-.40, 1.3, .13), (.12, 2.2, .20), (-.12, 2.3, .20))): L.append(tubo_([tuple(u * x * .8 + d * .05 + (0, .12, 0)), tuple(u * (x * 1.2 + .06 * (-1) ** k) + d * h * .35 + (0, .12, 0)), tuple(u * (x * .9 - .05 * (-1) ** k) + d * h * .68 + (0, .12, 0)), tuple(u * x * .6 + d * h + (0, .12, 0))], [r, r * .86, r * .46, .004], 18, 12))
    objeto('c', solta(L), m_chama('#fff0a0', '#ff8a10', '#c02a04', 1.6, .85)); rs = np.random.RandomState(3); objeto('f', solta([poe(gema(rs.uniform(.02, .06), 1, 5), tuple(d * rs.uniform(.2, 2.4) + u * rs.normal(0, .34))) for _ in range(26)]), m_luz('#ffb040', 2.2)); luz('POINT', (0, -.8, .3), (0, 0, 0), 2, '#ff9a40', .2); ceu_('#2a1c18', .7); v_(.9, b='#ffc090', b2='#ff8050'); sprite('meteoro', 0, 0)
def impacto(q):
    """o aviso no chão, de cima: a = anel rachado em brasa (golpe); b = círculo de runas claras (lugar seguro)"""
    if q == 'a':
        X, Y = grade_(-1.15, 1.15, -1.15, 1.15, .010); r, a = np.hypot(X, Y), np.arctan2(Y, X); R = 1.0 + .045 * np.sin(a * 7 + 1) + .03 * np.sin(a * 13); k = np.abs(((a / (2 * PI) * 11 + .10 * np.sin(r * 9)) % 1) - .5) * 2 * PI * r / 11; raio_ = np.clip(1 - k / (.030 * (1.2 - r * .8)), 0, 1) * (r > .16); anel_ = np.clip(1 - np.abs(r - R + .06) / .045, 0, 1) + .8 * np.clip(1 - np.abs(r - .52 + .03 * np.sin(a * 9)) / .030, 0, 1); f = np.clip(raio_ + anel_, 0, 1) * (r < R); m = Material('imp'); l = m.atributo('lado'); c = m.atributo('comp'); objeto('i', pano(np.stack([X, Y, 0 * X], 2), np.where(r < R, 1, 0).astype(F), f.astype(F)), m.liga(m.no('MixShader', {0: m.conta('MAXIMUM', l, m.conta('MULTIPLY', c, m.faixa(m.barulho(5, 5, .6), .3, .7, .30, .62))), 1: m.no('BsdfTransparent').outputs[0], 2: m.no('Emission', {'Color': m.mistura(l, cor('#5a0408'), cor('#ff7a30')), 'Strength': m.conta('ADD', .35, m.conta('MULTIPLY', l, 1.5))}).outputs[0]}).outputs[0]))
    else: lu = m_luz('#6affc0', 1.7); objeto('l', solta([poe(aro((0, 0, 0), R, g), (0, 0, 0)) for R, g in ((1.0, .030), (.90, .012), (.56, .020))] + [poe(runa_(k, .13, .018), (math.cos(b) * .74, math.sin(b) * .74, 0), (0, 0, math.degrees(b))) for k, b in enumerate(np.linspace(0, 2 * PI, 10, endpoint=False))] + [ponta((math.cos(b) * .56, math.sin(b) * .56, 0), (math.cos(b) * .20, math.sin(b) * .20, 0), .09, .02, (0, 0, 0), (0, 0, 1), 12, 10) for b in np.arange(4) * PI / 2]), lu)
    ceu_('#201a28', .4); foto('%s/impacto_%s.png' % (arg('saida', '/tmp/s'), q), lado=0, cima=90, vista='Khronos PBR Neutral', expo=.0, folga=1.03, px=int(arg('px', '384')))
for _k in ('a', 'b'): S_['impacto_' + _k] = (lambda k: lambda: impacto(k))(_k)
@sala
def cristais():
    """a onda: cristais rubros que rebentam do chão"""
    rs = np.random.RandomState(5); objeto('c', solta([cristal((x, y, -.10), (x + rs.uniform(-.22, .22), y, h), .10 + .07 * h, 6, k, .56, .62) for k, (x, y, h) in enumerate(((0, 0, 2.0), (-.42, .1, 1.35), (.44, .1, 1.45), (-.22, -.16, 1.0), (.24, -.16, .86), (-.70, .0, .80), (.72, .0, .74), (.0, -.24, .60)))]), m_cristal('#1c0010', '#d0186a', .60, .6, .20, .16), False); objeto('b', pedras([(x, rs.uniform(-.30, .05)) for x in np.linspace(-.95, .95, 13)], (.10, .22), 3), PE(0)); ceu_('#2a1828', .7); v_(1.0, b='#ffb0d8', b2='#ff7060'); sprite('cristais', 0, 14)
@sala
def feixe():
    """a coluna do Vazio, em pé: um facho com fios que se torcem (a imagem repete na altura)"""
    H = 3.0; Zs = np.linspace(-H / 2, H / 2, 60); m = m_raio('#f0d8ff', '#8a30ff', 1.2, .75, .0); objeto('f', solta([tubo_malha_([(.0, .3, z) for z in np.linspace(-H, H, 8)], [.52, .52], 20)]), m); L = [tubo_malha_([(math.cos(z / H * 2 * PI * v + f) * R, math.sin(z / H * 2 * PI * v + f) * .2, z) for z in np.linspace(-H, H, 120)], [g, g], 8) for R, v, f, g in ((.46, 1, 0, .050), (.46, 1, PI, .050), (.34, -2, 1, .030), (.34, -2, 1 + PI, .030), (.56, 2, 2, .020), (.56, 2, 2 + PI, .020))]; objeto('l', solta(L), m_luz('#e0b8ff', 2.0)); ceu_('#201a28', .4); camera('feixe', 80, 180, (0, 0, 0), 0)
SO2 = set((arg('qual') or '').split(',')) - {''}
if __name__ == '__main__':
    if not SO2: print(' '.join(S_))
    os.makedirs(arg('saida', '/tmp/s'), exist_ok=True)
    for n in [q for q in S_ if q in SO2]: limpa(); S_[n]()
