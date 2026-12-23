# O Kravenox em 3D, de corpo inteiro. A frente copia a arte do jogo (medida em cima dela: 100
# pontos = 1 unidade, pés em z=0); o lado, as costas, a cauda e os espinhos seguem a folha
# original do Rone (kravenox/arte/sprites/2026-09-23-lote-1/folha-criatura-espinhos-pacote-completo.jpg).
# x = direita de quem olha, y = para dentro da tela (costas), z = para cima
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materiais import *


def rot_y(g): return np.array(Matrix.Rotation(math.radians(g), 3, 'Y'))


def pele_em(V, x, z, atras=False):
    """profundidade da superfície em (x, z), vindo da frente (ou de trás)"""
    i, k = int(round((x - V.lo[0]) / V.h)), int(round((z - V.lo[2]) / V.h)); d = V.D[i, :, k]; j = np.nonzero(d < 0)[0]
    return V.eixos[1][(j[-1] if atras else j[0])] if len(j) else 0.0


def esculpe(passo=.03):
    V = Volume((-2.65, -1.95, -.12), (2.65, 3.75, 5.75), passo); ps = []
    # cabeça, queixo e o focinho curto
    V.bola((0, -.04, 4.25), (1.41, 1.27, 1.23), 0); V.bola((0, -.22, 3.62), (1.15, 1.02, .62), .22); V.bola((0, -1.02, 3.86), (.50, .36, .26), .22)
    # tronco, ombros, costas curvas e cauda
    V.bola((0, .04, 2.05), (1.15, .97, 1.14), .15); V.bola((0, .02, 2.82), (1.00, .76, .50), .25); V.bola((0, .52, 2.45), (.88, .62, 1.00), .30)
    V.tubo([(0, .50, 1.40), (0, 1.20, .98), (0, 2.00, .55), (0, 2.80, .30), (0, 3.45, .34)], [.56, .43, .29, .165, .03], .22)
    for l in (-1, 1):
        # braço, mão e as garras de pinça
        V.tubo([(1.00 * l, .05, 2.92), (1.50 * l, .0, 2.52), (1.84 * l, -.08, 2.02), (1.93 * l, -.20, 1.58)], [.33, .355, .345, .315], .13); V.bola((1.90 * l, -.27, 1.45), (.33, .31, .31), .10)
        V.tubo([(2.06 * l, -.36, 1.38), (2.11 * l, -.48, 1.12), (1.95 * l, -.56, .98), (1.66 * l, -.58, .94)], [.20, .17, .11, .015], .06)
        V.tubo([(2.06 * l, -.10, 1.34), (2.13 * l, -.14, 1.08), (2.02 * l, -.18, .95), (1.84 * l, -.22, .91)], [.18, .15, .10, .015], .06)
        V.tubo([(1.70 * l, -.42, 1.52), (1.48 * l, -.52, 1.45), (1.43 * l, -.54, 1.27), (1.52 * l, -.54, 1.11)], [.17, .13, .09, .015], .06)
        # perna, pé e dedos
        V.tubo([(.70 * l, .12, 1.42), (.82 * l, .02, .92), (.80 * l, .0, .42)], [.46, .40, .36], .14); V.bola((.90 * l, -.24, .24), (.46, .60, .25), .10)
        for a, b in (((1.12, -.28, .23), (1.60, -.60, .09)), ((1.02, -.58, .22), (1.36, -1.02, .08)), ((.80, -.66, .22), (.96, -1.20, .08))): V.cone((a[0] * l, *a[1:]), (b[0] * l, *b[1:]), .17, .03, .06)
        # sobrancelha dura, que fecha para o meio
        V.tubo([(1.24 * l, -.46, 4.50), (.94 * l, -.84, 4.50), (.56 * l, -1.09, 4.36), (.27 * l, -1.20, 4.16)], [.06, .15, .19, .13], .17)
    V.cone((0, -.40, 1.12), (0, -.46, .73), .17, .01, .06)
    V.D = np.maximum(V.D, -(V.eixos[2][None, None, :] - .0) * np.ones_like(V.D)).astype(F)      # sola reta
    # barriga em placas: um degrau e os sulcos
    V.bola((0, -.13, 2.08), (.97, .93, .95), .035)
    s = lambda x, z: (x, pele_em(V, x, z) + .004, z)
    sulcos = [[(-.93, 2.42), (-.5, 2.36), (0, 2.34), (.5, 2.36), (.93, 2.42)], [(-.92, 1.93), (-.5, 1.84), (0, 1.81), (.5, 1.84), (.92, 1.93)], [(0, 2.96), (0, 2.5), (0, 2.0), (0, 1.5), (0, 1.22)]]
    borda = [(-.70, 2.96), (-.93, 2.80), (-.96, 2.40), (-.95, 1.95), (-.82, 1.55), (-.50, 1.28), (0, 1.20), (.50, 1.28), (.82, 1.55), (.95, 1.95), (.96, 2.40), (.93, 2.80), (.70, 2.96)]
    linhas = [[s(*p) for p in curva([(a, 0, b) for a, b in c], 5)[:, [0, 2]]] for c in sulcos + [borda]]
    for l, r in zip(linhas, (.034, .034, .036, .024)): V.tubo(l, [r, r], .015, 1, tira=True)
    # olhos fundos, boca rasgada de ponta a ponta, narinas
    for l in (-1, 1):
        V.bola((.70 * l, -1.14, 4.09), (.325, .25, .235), .04, tira=True, giro=rot_y(-27 * l)); V.bola((.125 * l, pele_em(V, .125 * l, 3.77) + .01, 3.77), (.035, .05, .06), .02, tira=True, giro=rot_y(32 * l))
    boca = [(-1.13, 3.80), (-.95, 3.62), (-.55, 3.47), (0, 3.42), (.55, 3.47), (.95, 3.62), (1.13, 3.80)]; bp = [(x, pele_em(V, x, z) + .03, z) for x, z in boca]
    V.tubo(bp, [.03, .13, .175, .185, .175, .13, .03], .03, 10, tira=True); V.bola((0, -.86, 3.45), (.86, .42, .13), .04, tira=True)
    for l in (-1, 1): V.tubo([(1.11 * l, pele_em(V, 1.11 * l, 3.80), 3.80), (1.23 * l, pele_em(V, 1.23 * l, 4.0), 4.02)], [.03, .015], .02, 6, tira=True)
    lab = [(-1.0, 3.50), (-.55, 3.27), (0, 3.20), (.55, 3.27), (1.0, 3.50)]; V.tubo([(x, pele_em(V, x, z) + .02, z) for x, z in lab], [.03, .060, .065, .060, .03], .05, 8)
    V.D += .0028 * V.ruido(.09, 3, 2) + .006 * V.ruido(.6, 9, 1)
    corpo = V.malha({'fenda': np.zeros_like(V.D), 'brasa': np.zeros_like(V.D)}); ps.append(('corpo', corpo))
    # dentes de cima
    d = []
    for x, z, c in ((-.93, 3.75, .19), (-.70, 3.68, .22), (-.43, 3.62, .23), (-.145, 3.59, .23), (.145, 3.59, .23), (.43, 3.62, .23), (.70, 3.68, .22), (.93, 3.75, .19)): y = pele_em(V, x, z + .05) + .10; d.append(espinho((x, y, z + .03), (x * .985, y - .02, z - c), .085, (0, -.01, 0), 10, 8))
    ps.append(('dentes', junta(d)))
    # espinhos: a coroa da arte, depois fileiras para trás, a espinha das costas, a cauda e os braços
    e = [((0, -.02, 5.36), (0, 0, 6.0), .21), ((-.76, 0, 5.24), (-1.02, 0, 5.76), .20), ((-.42, .12, 5.36), (-.50, .15, 5.71), .11), ((-1.10, 0, 4.98), (-1.60, 0, 5.29), .20), ((-1.28, .02, 4.62), (-1.83, .02, 4.67), .16), ((-1.34, .02, 4.12), (-1.86, .02, 3.99), .15), ((-1.16, .05, 3.66), (-1.64, .05, 3.37), .15),
         ((.64, 0, 5.28), (.79, 0, 5.80), .20), ((.98, 0, 5.10), (1.31, 0, 5.51), .19), ((1.22, .02, 4.80), (1.68, .02, 4.98), .17), ((1.34, .02, 4.38), (1.83, .02, 4.37), .15), ((1.32, .02, 3.98), (1.77, .02, 3.76), .15), ((1.12, .05, 3.58), (1.43, .05, 3.24), .14)]
    cab, R = np.array((0, -.04, 4.25)), np.array((1.41, 1.27, 1.23))
    for fi, n, a0, a1, c, r in ((34, 8, -16, 196, .46, .165), (62, 6, -14, 194, .42, .155), (88, 1, 90, 90, .40, .15)):
        for i in range(n):
            t = math.radians(a0 + (a1 - a0) * (i + .5) / n if n > 1 else a0); f = math.radians(fi); v = np.array((math.cos(t) * math.cos(f), math.sin(f), math.sin(t) * math.cos(f))) if n > 1 else np.array((0, .95, .30))
            b = cab + v * R * .93; e.append((b, b + v * (c + .09) + np.array((0, .06, .06)), r))
    for i, z in enumerate((3.02, 2.62, 2.20, 1.78)):
        y = pele_em(V, 0, z, True); e.append(((0, y - .08, z), (0, y + .46 - .03 * i, z + .26), .17))
        for l in (-1, 1):
            x = (.44 + .06 * i) * l; y = pele_em(V, x, z - .18, True); e.append(((x, y - .07, z - .18), (x * 1.28, y + .34, z + .02), .125))
    cau = curva([(0, .50, 1.40), (0, 1.20, .98), (0, 2.00, .55), (0, 2.80, .30), (0, 3.45, .34)], 10); rc = np.interp(np.linspace(0, 1, len(cau)), np.linspace(0, 1, 5), [.56, .43, .29, .165, .03])
    for i in range(12, 37, 5): q, r = cau[i], rc[i]; k = 1 - (i - 12) / 40; e.append(((q[0], q[1], q[2] + r * .85), (q[0], q[1] + .22 * k, q[2] + r + .34 * k), .13 * k + .02))
    for i in range(14, 32, 6):
        for l in (-1, 1): q, r = cau[i], rc[i]; k = 1 - (i - 12) / 40; e.append(((r * .72 * l, q[1], q[2] + r * .55), (r * .95 * l + .16 * k * l, q[1] + .18 * k, q[2] + r * .75 + .16 * k), .085 * k + .02))
    for l, xs in ((-1, ((1.42, 3.0, 1.78, 3.19), (1.78, 2.60, 2.18, 2.70), (2.05, 2.02, 2.40, 2.02), (1.06, 2.14, 1.37, 2.10), (1.02, 1.64, 1.30, 1.56))), (1, ((1.46, 3.0, 1.86, 3.19), (1.82, 2.54, 2.23, 2.58), (2.05, 1.96, 2.40, 2.0), (1.06, 2.14, 1.35, 2.11), (1.02, 1.60, 1.32, 1.57)))):
        for a, b, c, g in xs: y = .06 if a > 1.2 else .12; e.append(((a * l, y, b), (c * l, y + .04, g), .13 if a > 1.2 else .10))
    ps.append(('espinhos', junta([espinho(a, b, r, (0, 0, .02), 14, 10) for a, b, r in e])))
    # olhos: brasa amendoada, a ponta de fora mais alta
    ol = []
    for l in (-1, 1):
        a = np.linspace(0, np.pi, 15); b = np.linspace(0, 2 * np.pi, 28, endpoint=False); P = np.array([[(.275 * math.sin(i) * math.cos(j), -.10 * math.cos(i), .185 * math.sin(i) * math.sin(j)) for j in b] for i in a]) @ rot_y(-27 * l).T + np.array((.705 * l, -1.035, 4.115)); P[..., 2] = np.minimum(P[..., 2], 4.055 + (np.abs(P[..., 0]) - .44) * .66); ol.append(pano(P, fecha=True))
    ps.append(('olhos', junta(ol))); return ps


def estudio_kx(gx=lambda *a: a, alvo=(0, .3, 3)):
    """a luz do cartaz: branca suave no alto à esquerda, borda laranja de um lado e roxa do outro"""
    luz('AREA', gx(-3.0, -7.4, 9.4), alvo, 2100, '#fff6f0', 4.5); luz('AREA', gx(2.8, -8.0, 3.0), alvo, 480, '#efe8ff', 5.0)
    luz('AREA', gx(-5.6, 6.2, 5.0), alvo, 2300, '#ff5a28', 1.6); luz('AREA', gx(5.6, 6.2, 5.4), alvo, 2600, '#7c50ff', 1.6)
