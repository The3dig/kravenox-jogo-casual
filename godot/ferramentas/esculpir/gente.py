# As pessoas das conversas do livro (25/12/2026): quem fala com o Kravenox antes de cada capítulo e ainda não tinha desenho.
# A aparência vem do livro; o que ele não diz (cor do cabelo, dos olhos, da roupa) sai da tabela de cores do RPG 2D (X.SPEC, em
# rpg/js/gfx.js e l2data.js, e os retratos rpg/img/p_*.png): os personagens têm de bater nos três jogos. O rosto, o cabelo e os
# panos usam as mesmas peças da Mãe, da Lyra e da Erya, para todos parecerem do mesmo mundo.
#   KIT=…/kravenox-jogar/kit-kravenox/herois/fonte python gente.py --quem=aster --saida=/tmp/aster.png [--am=24] [--passo=0.026] [--rosto]
# 1 unidade = 100 pontos, pés em z=0. x = direita de quem olha, y = costas, z = para cima. Só aparece da cintura para cima.
import sys, os; sys.path.insert(0, os.environ.get('KIT', '/home/user/kravenox-jogar/kit-kravenox/herois/fonte'))
from materiais import *
from scipy import ndimage
import mae as M, erya as C, rosto
from lyra import mecha, fora, imagem
from placas import placa, casca, cano, lamina, m_metal

PASSO = float(arg('passo', '0.034'))


# ------------------------------------------------------------ rosto: a pintura do kit mais rugas, cicatrizes, marcas e estrelas
_pinta = rosto.pinta
def pinta(o, px=1400):
    img, lz = _pinta({k: v for k, v in o.items() if k not in ('mais', 'apagada')}, px); lz = lz * (0 if o.get('apagada') else 1)
    if not o.get('mais'): return img, lz
    from PIL import Image as Im, ImageDraw, ImageFilter
    x0, x1, z0, z1 = o['janela']; h, w = lz.shape; P = lambda x, z: ((x - x0) * px, (z1 - z) * px); hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], F) / 255; cor_, alfa = img[..., :3], img[..., 3]
    for d in o['mais']:
        m = Im.new('L', (w, h), 0); D = ImageDraw.Draw(m); tipo, a = d[0], d[1]
        if tipo == 'risco':      # ('risco', [pontos], [larguras], cor, força, borrado, acende)
            c = curva([(*p, 0) for p in a], 12)[:, :2]; g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; n = np.stack([-g[:, 1], g[:, 0]], 1) * np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(d[2])), d[2])[:, None]; D.polygon([P(*p) for p in np.concatenate([c + n, (c - n)[::-1]])], fill=255)
        else:      # ('bola', (x, z), (rx, rz), cor, força, borrado, acende)
            (cx, cz), (rx, rz) = a, d[2]; D.ellipse([*P(cx - rx, cz + rz), *P(cx + rx, cz - rz)], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2 + d[5] * px))).astype(F) / 255 * d[4]; b = m + alfa * (1 - m); cor_ = np.where(b[..., None] > 1e-4, (hx(d[3]) * m[..., None] + cor_ * (alfa * (1 - m))[..., None]) / np.maximum(b, 1e-4)[..., None], cor_); alfa = b
        if len(d) > 6: lz = np.maximum(lz, m * d[6])
    return np.dstack([cor_, alfa]), lz


rosto.pinta = pinta
def dois(*itens): return [i for d in itens for i in (d, espelho(d))]
def espelho(d): return (d[0], [(-x, z) for x, z in d[1]] if d[0] == 'risco' else (-d[1][0], d[1][1]), *d[2:])


ELA = M.FICHA
ELE = dict(janela=(-.92, .92, 3.95, 5.75), olho=(.338, 4.650, .178, .080, .006), reto=2.3, iris=(.086, .112, -.006, ('#5c3408', '#d2951e', '#ffe898')), luz='#ffcf70', cilio=.62, pontas=(), nariz=4.420, dobra='#8c6656',
           sobrancelha=([(.115, 4.800), (.27, 4.842), (.45, 4.835), (.610, 4.752)], [.018, .034, .027, .004], '#2a211d'), boca=dict(linha=[(-.140, 4.232), (-.06, 4.226), (0, 4.224), (.06, 4.226), (.140, 4.236)], cor='#6a3a34', sombra='#b07a68'), faces=('#d08a76', .10))
CRIANCA = C.FICHA
RUGAS = dois(('risco', [(.17, 4.545), (.32, 4.515), (.50, 4.545)], [.002, .009, .002], '#9a7468', .55, .004), ('risco', [(.20, 4.505), (.34, 4.478), (.48, 4.505)], [.002, .007, .002], '#9a7468', .40, .004),
             ('risco', [(.13, 4.420), (.215, 4.330), (.235, 4.215)], [.003, .012, .003], '#96705f', .60, .005), ('risco', [(.555, 4.690), (.640, 4.720)], [.007, .001], '#96705f', .55, .003), ('risco', [(.555, 4.650), (.650, 4.640)], [.007, .001], '#96705f', .55, .003)) + [
             ('risco', [(-.34, 5.02), (0, 5.045), (.34, 5.02)], [.002, .009, .002], '#9a7468', .45, .005), ('risco', [(-.28, 5.10), (0, 5.125), (.28, 5.10)], [.002, .007, .002], '#9a7468', .35, .005)]


def ficha(base, **k): o = dict(base); o.update(k); return o


# ------------------------------------------------------------ corpo
PERFIL = {'ela': (M.ZS.copy(), M.RX.copy(), M.RY.copy()),
          'ele': (np.array([3.86, 3.64, 3.44, 3.06, 2.62, 2.40, 2.06, 1.40, .72, .06]), np.array([.270, .36, .76, .70, .590, .575, .66, .84, 1.00, 1.14]), np.array([.255, .33, .45, .51, .450, .450, .54, .76, .92, 1.06])),
          'forte': (np.array([3.90, 3.66, 3.46, 3.06, 2.62, 2.40, 2.06, 1.40, .72, .06]), np.array([.300, .42, .92, .84, .680, .650, .74, .92, 1.08, 1.22]), np.array([.280, .37, .52, .60, .520, .510, .60, .82, .98, 1.12]))}
def perfil(n): M.ZS, M.RX, M.RY = (x.copy() for x in PERFIL[n])


def mao_fechada(V, d, e, pul, k=1.0):
    """punho em volta de um cabo: d = onde segura, e = para onde o cabo aponta"""
    e = np.array(e, F); e /= np.linalg.norm(e); b = np.cross(e, (0, -1, 0)); b /= np.linalg.norm(b); f = np.cross(e, b); f *= np.sign(-f[1]); s = np.sign(d[0]); V.cone(np.array(pul) + (-.02 * s, .10, -.06), d + f * -.06 * k, .100 * k, .115 * k, .04); V.bola(d - f * .055 * k, (.125 * k, .115 * k, .150 * k), .05)
    for q in (-.105, -.035, .035, .105): q *= k; V.tubo([d + e * q - b * .10 * k * s - f * .04 * k, d + e * q - b * .125 * k * s + f * .055 * k, d + e * q - b * .03 * k * s + f * .125 * k, d + e * q + b * .070 * k * s + f * .095 * k, d + e * q + b * .095 * k * s + f * .015 * k], np.array([.044, .046, .046, .042, .036]) * k, .02, 7)
    V.tubo([d + e * .13 * k + b * .06 * k * s - f * .06 * k, d + e * .165 * k + b * .07 * k * s + f * .04 * k, d + e * .135 * k + f * .115 * k], np.array([.050, .046, .040]) * k, .03, 6)


def mao_aberta(V, p, k=1.0):
    """palma para cima, estendida para a frente"""
    s = np.sign(p[0]); x = lambda a, b_, c: p + np.array((-a * s, b_, c), F) * k; V.cone(x(.01, .16, .02), x(-.01, -.10, .02), .095 * k, .098 * k, .03); V.bola(x(-.01, -.22, .025), (.118 * k, .165 * k, .062 * k), .05)
    for a, a1, y1, z1 in ((-.095, -.135, -.52, -.005), (-.032, -.048, -.58, .000), (.034, .042, -.57, .000), (.096, .125, -.50, -.005)): V.tubo([x(a, -.32, .03), x((a + a1) / 2, (y1 - .32) / 2 - .01, .045), x(a1, y1, z1)], np.array([.044, .040, .024]) * k, .02, 6)
    V.tubo([x(.09, -.14, .04), x(.20, -.24, .075), x(.235, -.33, .10)], np.array([.046, .041, .026]) * k, .03, 6)


def cabeca(quem='ela', orelha=0.0, nariz=1.0):
    """cabeça e pescoço de adulto. quem = ela, ele"""
    V = Volume((-1.95, -1.65, 1.85), (1.95, 1.0, 5.90), PASSO); h = quem == 'ele'; c, r = M.CAB, H.RCAB if h else M.RCAB; V.bola(c, r, 0)
    if h: V.bola((0, -.20, 4.40), (.520, .53, .44), .20); V.bola((0, -.47, 4.035), (.215, .20, .135), .16); V.cone((0, .03, 4.12), (0, .05, 3.52), .250, .300, .08)
    else: V.bola((0, -.22, 4.46), (.460, .52, .43), .25); V.bola((0, -.44, 4.115), (.130, .19, .125), .20); V.cone((0, .03, 4.08), (0, .05, 3.52), .180, .21, .08)
    for l in (-1, 1):
        V.bola((.33 * l, -.40, 4.545), (.225, .27, .175) if not h else (.205, .25, .150), .18); V.bola(((.765 if h else .80) * l, .03, 4.66), (.07, .14, .19), .05)
        if orelha: V.cone((.80 * l, .02, 4.68), ((.92 + orelha * .5) * l, .10, 4.72 + orelha), .11, .012, .06)      # orelha pontuda
    q = nariz * (1.28 if h else 1.0); V.bola((0, -.800 - .012 * q, 4.485), (.040 * q, .058 * q, .056 * q), .06)
    if h: V.tubo([(0, -.765, 4.70), (0, -.800, 4.58), (0, -.835, 4.485)], [.022, .032, .040], .06, 5)
    return V


def pele(V): v, f, _ = V.malha(solta=.002); return v, fora(v, f), {'cabeca': (v[:, 2] > 3.98).astype(F)}


BRACO = {      # ombro, cotovelo, pulso (lado direito de quem olha; o outro é espelhado)
    'ergue': ((.60, .03, 3.32), (1.08, .08, 2.76), (1.26, -.60, 3.00)), 'estende': ((.60, .03, 3.32), (1.02, .04, 2.70), (1.14, -.72, 2.52)),
    'junta': ((.60, .03, 3.32), (1.00, -.02, 2.70), (.20, -.74, 2.56)), 'baixo': ((.60, .03, 3.32), (.86, .08, 2.50), (.92, -.06, 1.20)), 'livro': ((.60, .03, 3.32), (.98, .02, 2.72), (.46, -.80, 2.66))}


def bolota(c, r, k=(1, 1, 1)):
    a, b = np.linspace(0, np.pi, 18), np.linspace(0, 2 * np.pi, 28, endpoint=False); P = np.array([[(math.sin(i) * math.cos(j) * r * k[0], math.sin(i) * math.sin(j) * r * k[1], math.cos(i) * r * k[2]) for j in b] for i in a]) + np.array(c, F); v, f, at = pano(P, fecha=True); at['comp'] = at['comp'] * 0; return v, fora(v, f), at


def braco(nome, lado, largo=1.0):
    e = np.array((lado, 1, 1), F); o, c, p = (np.array(q, F) * e for q in BRACO[nome]); o[0] += lado * .13 * (largo - 1) / .2; c[0] += lado * .13 * (largo - 1) / .2; return o, c, p


def manga(nome, lado, raios=(.235, .200, .190, .240, .36), queda=.5, largo=1.0):
    o, c, p = braco(nome, lado, largo); return junta([M.manga(tuple(o), tuple(c), p, [r * largo for r in raios], queda), bolota(o, raios[0] * largo * 1.01)])


# ------------------------------------------------------------ cabelo
def sai_de(c, z=4.85): return lambda p: np.array((p[0], p[1] - c[1], max(-.12, (p[2] - z) * .9)), F)


def touca(B, frente, y=-.50):
    """a base do cabelo, cortada na linha da testa"""
    a, b = np.linspace(0, np.pi, 40), np.linspace(0, 2 * np.pi, 64, endpoint=False); P = np.array([[B.TC + B.TR * (math.sin(i) * math.cos(j), math.sin(i) * math.sin(j), math.cos(i)) for j in b] for i in a]); fr = P[..., 1] < -.25; P[..., 2] = np.where(fr & (P[..., 2] < frente), frente + (P[..., 2] - frente) * .02, P[..., 2]); P[..., 1] = np.where(P[..., 2] < frente + .02, np.maximum(P[..., 1], y), P[..., 1]); v, f, at = pano(P, fecha=True); return v, fora(v, f), {'comp': np.clip((B.TC[2] + 1 - v[:, 2]) / 5, 0, 1)}


def cascata(B, fim=1.0, camadas=((17, .00, .0, .225), (14, .06, .55, .215), (10, .11, 1.25, .20)), graus=(-14, 194), onda=.05, semente=3, ponta=.01, raio=None, solto=.10):
    """o cabelo de trás, em camadas, da nuca até a altura 'fim'"""
    L = []; rs = np.random.RandomState(semente); sai = sai_de(B.TC, B.TC[2]); z9 = B.TC[2] - .60; r = raio or (lambda z: np.interp(z, [.3, 1.2, 2.4, z9 - .4, z9 + .2], [1.42, 1.22, .98, .86, .92]) * B.TR[0] / .915)
    for cam, (n, fo, sobe, w) in enumerate(camadas):
        for i in range(n):
            q = math.radians(np.interp(i, [0, n - 1], graus)) + rs.uniform(-.04, .04); d = np.array((math.cos(q), math.sin(q), 0)); la = abs(math.cos(q)); z1 = min(z9 - .15, fim + sobe * (z9 - fim) / 2.6 + .30 * la * (z9 - fim) / 3 + rs.uniform(-solto, solto)); on = lambda z: onda * math.sin(z * 3.1 + i * 2.1 + cam); zm = [z9 - (z9 - z1) * k for k in (.0, .35, .70, 1)]
            L.append(mecha([na(B, q + .55, 1.5, fo), na(B, q + .30, 18, fo + .01), na(B, q + .04, 44, fo), na(B, q, 74, fo), na(B, q, 100, fo)] + [B.TC * (1, 1, 0) + d * (r(z) + fo + on(z)) + (0, .05 + .03 * k, z) for k, z in enumerate(zm)], [.045, w * .62, w * .90, w, w * 1.03, w, w * .96, w * .80, ponta], .50, 8, 10, sai))
    return L


def na(B, q, graus, fora_=0.0): t = math.radians(graus); return B.TC + np.array((math.cos(q) * math.sin(t), math.sin(q) * math.sin(t), math.cos(t))) * (B.TR + fora_)


def partido(B, fim=2.4, risca=0.0, larg=1.0, ponta=.01, dentro=0.0):
    """repartido (risca = de que lado) e caindo ao lado do rosto até 'fim'"""
    L = []; sai = sai_de(B.TC, B.TC[2]); x9, z0 = B.TR[0], B.TC[2]
    for l in (-1, 1):
        for gr, dz, w in ((-1.42, .03, .150), (-1.10, .07, .165), (-.76, .10, .165)):
            q = gr if l > 0 else math.pi - gr; w *= larg; pts = [(risca + .03 * l, -.10 + dz, z0 + B.TR[2] + .02), na(B, q - .10 * l, 28, .045), na(B, q + .16 * l, 52, .060), na(B, q + .38 * l, 76, .055), (l * (x9 * .945 + dz * .3 - dentro), -.42 + dz, z0 - .50), (l * (x9 * .90 + dz - dentro), -.38 + dz, z0 - 1.10)]; za = z0 - 1.10
            if fim < za - .15: pts += [(l * (x9 * .83 + dz * 1.4 - dentro), -.50 + dz * .8, (za + fim) / 2 + .1), (l * (x9 * .76 + dz * 2 - dentro), -.54 + dz * .8, fim + dz * 4)]
            L.append(mecha(pts, [.045, w * .8, w, w * 1.04, w, w * .92] + ([w * .72, ponta] if fim < za - .15 else []), .55, 9, 10, sai))
        q = -1.60 if l > 0 else math.pi + 1.60; L.append(mecha([(risca + .02 * l, -.20, z0 + B.TR[2] * .99), na(B, q + .26 * l, 34, .06), (l * .43 * x9, -.72 * B.TR[1] / .895, z0 + .27), (l * .71 * x9, -.62 * B.TR[1] / .895, z0 - .09), (l * .83 * x9, -.46, z0 - .51), (l * .80 * x9, -.38, z0 - .86)], [.040, .110 * larg, .120 * larg, .105 * larg, .085 * larg, .01], .6, 8, 10, sai))
    L.append(mecha([(risca, -.50, z0 + .61 * B.TR[2] / .945), (risca, -.18, z0 + B.TR[2] * .968), (risca, .22, z0 + B.TR[2]), (risca, .62, z0 + .77), (risca, .92, z0 + .33)], [.03, .055, .06, .055, .02], .6, 8, 8, sai)); return L


def franja(B, z=0.0, lado=0.0, larg=.150, n=7, treme=.03, semente=2, ponta=.12):
    """franja caindo na testa; lado = quanto ela vai para um dos lados"""
    L = []; rs = np.random.RandomState(semente); sai = sai_de(B.TC, B.TC[2]); cx, cz, ry, rz, rx = B.CAB[1], B.CAB[2], B.RCAB[1], B.RCAB[2], B.RCAB[0]; e = rx / .95; y = lambda x, w: cx - ry * math.sqrt(max(.04, 1 - (x / (rx * 1.05)) ** 2 - ((w - cz) / (rz * 1.08)) ** 2)) - .055
    for i in range(n):
        x1 = np.interp(i, [0, n - 1], [-.70, .70]) * e; q = -math.pi / 2 + x1 * .95 / e; k = .014 * (i % 2); z1 = cz + (.10 + z) * e + rs.uniform(-treme, treme) - .10 * abs(x1) ** 2; x2 = x1 + lado * (1 - .4 * abs(x1)); L.append(mecha([na(B, q * .4 - .94 - lado * .8, 2, .03), na(B, q - lado * .5, 20, .045 + k), na(B, q - lado * .2, 40, .055 + k), na(B, q, 58, .050 + k), (x1 * 1.02 + lado * .4, y(x1, z1 + .20) - .035 - k, z1 + .20), (x2, y(x2, z1) - .012 - k, z1)], [.045, larg * .70, larg, larg * 1.06, larg * .86, larg * ponta], .45, 9, 10, sai))
    return L


def curto(B, tras=100, topete=.0, semente=5, larg=.155, solto=.05, n=(15, 13, 9)):
    """cabelo curto de homem: mechas que nascem no redemoinho e descem até as orelhas e a nuca"""
    L = []; rs = np.random.RandomState(semente); sai = sai_de(B.TC, B.TC[2])
    for cam, m in enumerate(n):
        for i in range(m):
            q = math.radians(np.interp(i, [0, m - 1], (-28, 208))) + rs.uniform(-.06, .06); g = tras - cam * 20 + rs.uniform(-7, 7); fo = .02 + cam * .045; w = larg * (1 - .06 * cam); L.append(mecha([na(B, q + .5, 3, fo), na(B, q + .28, 22, fo + .02), na(B, q + .05, g * .5, fo + .02), na(B, q, g * .78, fo + .03), na(B, q - .05, g, fo + solto)], [.05, w * .75, w, w * .85, .008], .60, 9, 10, sai))
    return L


def para_tras(B, z=5.14, fim=4.1, larg=.135, semente=6, n=11):
    """penteado para trás: sai da testa, passa por cima da cabeça e cai na nuca"""
    L = []; rs = np.random.RandomState(semente); sai = sai_de(B.TC, B.TC[2]); x9, y9, z9 = B.TR
    for i in range(n):
        x = np.interp(i, [0, n - 1], [-.80, .80]) * x9; s = math.sqrt(max(.05, 1 - (x / x9 / 1.03) ** 2)); zi = z + .03 - .05 * abs(x / x9) ** 2; a0 = math.asin(min(.95, (zi - B.TC[2]) / z9 / max(s, .55))); pts = [B.TC + np.array((x * (1 - .10 * k), -math.cos(a) * y9 * s, math.sin(a) * z9 * s)) * 1.0 + np.array((0, 0, .035 + .02 * (i % 2))) for k, a in zip((0, .4, .8, 1, 1), np.linspace(a0, math.radians(172), 5))]; w = larg * rs.uniform(.92, 1.08); L.append(mecha(pts + [(x * .95, y9 * .92 * s + .05, max(fim, B.TC[2] - .55))], [w * .72, w, w * 1.05, w, w * .9, .02], .55, 9, 10, sai))
    return L


def barba(comp=.9, larg=1.0, bigode=True, semente=8, n=13):
    """da costeleta ao queixo, em mechas, e o bigode por cima"""
    L = []; rs = np.random.RandomState(semente); sai = lambda p: np.array((p[0] * .8, -1, .1), F)
    for cam, (k, fo) in enumerate(((1.0, .0), (.72, .05))):
        for i in range(n - cam * 3):
            t = np.interp(i, [0, n - 1 - cam * 3], [-1, 1]); a = t * 1.30; s, c = math.sin(a), math.cos(a); L.append(mecha([(s * .70, -.12 - .52 * c - fo, 4.56 - .24 * c), (s * .60, -.20 - .56 * c - fo * 1.3, 4.20 - .02 * c), (s * .46 * larg, -.26 - .50 * c - fo * 1.5, 4.06 - comp * k * (.30 + .15 * c)), (s * .24 * larg + rs.uniform(-.03, .03), -.30 - .44 * c - fo, 4.02 - comp * k * (.40 + .60 * c) + rs.uniform(-.05, .05))], [.06, .125 * larg, .115 * larg, .008], .55, 9, 9, sai))
    if bigode:
        for l in (-1, 1): L.append(mecha([(.01 * l, -.865, 4.375), (.11 * l, -.865, 4.345), (.23 * l, -.790, 4.265), (.30 * l, -.700, 4.120)], [.030, .056, .048, .006], .7, 8, 9, sai))
    return L


# ------------------------------------------------------------ panos e objetos
def tubo(pts, raios, m=16, n=10):
    c = curva(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[1], 24); t = np.linspace(0, 1, len(c)); r = np.interp(t, np.linspace(0, 1, len(raios)), raios); tg = np.gradient(np.asarray(c, F), axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); u = np.cross(tg[0], (0, 1, 0) if abs(tg[0][1]) < .9 else (1, 0, 0)); g = np.linspace(0, 2 * np.pi, m, endpoint=False); P = []
    for i in range(len(c)): u = u - tg[i] * (u @ tg[i]); u /= np.linalg.norm(u); w = np.cross(tg[i], u); P.append(c[i] + (np.cos(g)[:, None] * u + np.sin(g)[:, None] * w) * r[i])
    P = np.array([np.repeat(np.asarray(c[:1], F), m, 0)] + P + [np.repeat(np.asarray(c[-1:], F), m, 0)], F); v, f, at = pano(P, fecha=True); return v, fora(v, f), at


def capuz(c=(0, .08, 4.90), r=(1.10, 1.12, 1.14), abre=58, bico=.14, desce=3.56, grossa=.05, largo=1.16):
    """capuz em volta do rosto, com o pano caindo até os ombros"""
    c = np.array(c, F); n, m = 46, 110; g = np.linspace(-54, 234, m); t = np.radians(g); P = np.zeros((n, m, 3), F); baixo = np.clip(-np.sin(t), 0, 1); q = (c[2] - desce) / (r[2] * math.sin(math.radians(54)))
    for i, k in enumerate(np.linspace(0, 1, n)): psi = math.radians(abre + (172 - abre) * k); s = math.sin(psi) if psi < math.pi / 2 else math.sin(psi) ** .72; do = 1 + .016 * np.sin(t * 7 + 1.2) * min(1, k * 3); x = r[0] * s * np.cos(t) * (1 + (largo - 1) * baixo) * do; z = r[2] * s * np.sin(t) * do; z = np.where(z < 0, z * q, z) + bico * np.exp(-((g - 90) / 30) ** 2) * s * (.55 + .45 * math.sin(math.pi * min(1, k * 1.6))); P[i] = np.stack([x, -r[1] * math.cos(psi) - .05 * np.exp(-((g - 90) / 40) ** 2) * (1 - k) + .05 * baixo * (1 - k), z], 1)
    D = P * np.array((1 - grossa / r[0], 1 - grossa / r[1] * .5, 1 - grossa / r[2]), F); v, f, at = pano(np.concatenate([P, D[::-1]]) + c); return v, f, {'comp': np.concatenate([np.repeat(np.linspace(0, .5, n), m), np.repeat(np.linspace(.5, 1, n), m)]).astype(F)}


def livro(c, giro=(0, 0, 0), w=.62, h=.80, e=.16, aberto=False):
    """livro fechado (de pé, a capa para a frente) ou aberto, com a capa e o miolo. Devolve capa, folhas"""
    from mathutils import Euler
    R = np.array(Euler([math.radians(a) for a in giro]).to_matrix(), F); T = lambda m_: ((np.asarray(m_[0], F) @ R.T + np.array(c, F)), m_[1], m_[2])
    if aberto:
        cap, fol = Volume((-w - .1, -.30, -h / 2 - .1), (w + .1, .30, h / 2 + .1), .016), Volume((-w - .1, -.30, -h / 2 - .1), (w + .1, .30, h / 2 + .1), .014)
        for l in (-1, 1): g = np.array(Matrix.Rotation(math.radians(15 * l), 3, 'Z'), F); cap.caixa((w * .5 * l, .02 - .13 * .5 * 1.0 + .02, 0), (w * .5, .020, h / 2), .012, .01, g); fol.caixa((w * .49 * l, -.095, 0), (w * .47, .045, h / 2 - .035), .02, .01, g)
    else:
        cap, fol = Volume((-w / 2 - .1, -e, -h / 2 - .1), (w / 2 + .1, e, h / 2 + .1), .014), Volume((-w / 2 - .1, -e, -h / 2 - .1), (w / 2 + .1, e, h / 2 + .1), .014)
        for y in (-1, 1): cap.caixa((0, y * (e / 2 - .012), 0), (w / 2, .018, h / 2), .010, .01)
        cap.caixa((-w / 2 + .012, 0, 0), (.020, e / 2, h / 2), .012, .01); fol.caixa((.015, 0, 0), (w / 2 - .030, e / 2 - .022, h / 2 - .035), .01, .01)
    s = []
    for V in (cap, fol): v, f, _ = V.malha(solta=0); s.append(T((v, fora(v, f), {'comp': np.zeros(len(v), F)})))
    return s


def coroa(c, r, pontas, alt=.42, larg=.09, inclina=.18, aro=.055, semente=1, torto=.0):
    """aro com pontas: pontas = quantas"""
    rs = np.random.RandomState(semente); a = np.linspace(0, 2 * np.pi, 49); L = [tubo([(c[0] + r[0] * math.cos(t), c[1] + r[1] * math.sin(t), c[2]) for t in a], [aro, aro], 12, 2)]
    for i in range(pontas): t = 2 * math.pi * i / pontas - math.pi / 2; d = np.array((math.cos(t), math.sin(t), 0)); b = np.array(c, F) + d * (r[0], r[1], 0); h = alt * (1.25 if i % 2 == 0 else .8) * rs.uniform(1 - torto, 1 + torto); L.append(espinho(b, b + d * inclina * h / alt + (rs.uniform(-1, 1) * torto * .2, 0, h), larg, tuple(d * -.04)))
    return junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in L])


# ------------------------------------------------------------ materiais
def m_pano(c0, c1, claro=None, barra=None, fundo=None): return M.m_creme(c0, c1, claro or c1, barra or c0, fundo or c0)
def m_cab(c0, c1, c2, fundo=None): return M.m_lilas(0.0, c0, c1, c2, fundo or c0)
def m_simples(c, rug=.6, metal=0.0, acende=None, casaco=0.0):
    m = Material('simples'); n = m.barulho(9, 5, .6); e = {'Base Color': m.mistura(m.faixa(n, .3, .7), cor(c), cor(c) if not isinstance(c, tuple) else cor(c)), 'Roughness': rug, 'Metallic': metal, 'Coat Weight': casaco}
    if acende: e.update({'Emission Color': cor(acende[0]), 'Emission Strength': acende[1]})
    return m.liga(m.no('BsdfPrincipled', e).outputs[0])
def m_madeira(c0='#2c1a10', c1='#6a4426'):
    m = Material('madeira'); p = m.no('NewGeometry').outputs['Position']; v = m.no('VectorMath', {0: p, 1: (9, 9, 1.2)}, operation='MULTIPLY').outputs[0]; n = m.no('TexNoise', {'Scale': 1.6, 'Detail': 5, 'Vector': v}).outputs[0]
    return m.liga(m.no('BsdfPrincipled', {'Base Color': m.mistura(m.faixa(n, .32, .68), cor(c0), cor(c1)), 'Roughness': .62, 'Normal': m.relevo(n, .3, .01)}).outputs[0])


# ------------------------------------------------------------ as bases
class A: CAB, RCAB, TC, TR = M.CAB, M.RCAB, M.TC, M.TR                                                    # adulto
class H: CAB, RCAB, TC, TR = M.CAB, M.RCAB * (.955, .975, .985), M.TC + (0, 0, -.01), M.TR * (.950, .970, .955)      # homem adulto, cabelo rente
class K: CAB, RCAB, TC, TR = C.CAB, C.RCAB, C.TC, C.TR                                                    # criança


def estudio_gente(contra='#b48cff', contra2='#8fa6ff', chave='#fff0e2', mundo='#8f88a4', alvo=(0, .2, 3.6), forca=1.0):
    luz('AREA', (-3.0, -7.4, 9.0), alvo, 980 * forca, chave, 4.0); luz('AREA', (3.4, -8.0, 3.2), alvo, 260 * forca, '#e9e2ff', 5.0); luz('AREA', (-5.6, 6.0, 5.0), alvo, 2100, contra, 1.8); luz('AREA', (5.6, 6.0, 5.6), alvo, 2100, contra2, 1.8)
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor(mundo); fu.inputs[1].default_value = .30


# ============================================================ as pessoas
def raizes():
    """Mulher das Raízes (caps. 2 e 3): "uma mulher idosa, ou aquilo que um dia fora uma mulher. A pele era pálida, quase transparente, e raízes atravessavam seus braços até desaparecer sob o chão" """
    perfil('ela'); V = cabeca('ela'); o, c, p = braco('estende', -1); mao_aberta(V, p, .96); o2, c2, p2 = braco('estende', 1); mao_aberta(V, p2 + (.04, .06, -.10), .96)
    f = ficha(ELA, olho=(.345, 4.645, .190, .080, -.012), iris=(.092, .118, -.004, ('#2a2a38', '#5a5a70', '#a8a8be')), luz='#dff4ee', cilio=.55, pontas=(), sombra=('#7c7086', .45), sobrancelha=([(.140, 4.862), (.30, 4.905), (.47, 4.870), (.620, 4.780)], [.010, .015, .011, .002], '#b9bcc0'), boca=dict(linha=[(-.130, 4.262), (-.06, 4.262), (0, 4.262), (.06, 4.266), (.135, 4.290)], cor='#7d5a60', labio=('#a88a8c', .35)), faces=('#b79aa0', .10), mais=RUGAS)
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .10, ('#cbc6d0', '#e8e4ec'), '#8a8494')); objeto('cabelo', junta([touca(A, 5.14)] + cascata(A, 1.1, onda=.07, semente=11, solto=.25) + partido(A, 1.9, larg=.86)), m_cab('#a8a4ae', '#e0dce4', '#ffffff', '#7e7a84'))
    objeto('pano', junta([M.vestido(), manga('estende', -1, (.235, .21, .20, .27, .40), .7), manga('estende', 1, (.235, .21, .20, .27, .40), .7), M.camada(3.70, 1.9, -30, 210, .10)[0]]), m_pano('#45404a', '#6c6672', '#948e9c', '#38343e', '#201c24')); R = []; rs = np.random.RandomState(4)
    for l in (-1, 1):      # as raízes entram pelos ombros, enrolam no braço e descem para o chão
        o, c, p = braco('estende', l); w = p + np.array((.02 * l, -.16, 0))
        for k in range(4): a = k * 1.6; g = lambda q, r: np.array((math.cos(a + q) * r, math.sin(a + q) * r * .8, math.sin(a + q * 1.3) * r)); R.append(raiz([w + g(0, .15) + (0, .10, -.10), w + g(1.4, .20) + (0, .20, -.04), (w + c) / 2 + g(3, .29), c + g(4.4, .27), c + np.array(((.10 + .13 * k) * l, .05 - .12 * k, -.75)), np.array(((1.05 + .20 * k) * l, -.10 - .16 * k, .9)), np.array(((1.10 + .26 * k) * l, -.12 - .20 * k, .1))], [.026, .045, .055, .062, .072, .085, .10], 20 + k + 9 * l, 4, .18, 3.0, .16))
        R.append(raiz([(.18 * l, -.27, 3.93), (.33 * l, -.30, 3.62), (.55 * l, -.36, 3.36), (.70 * l, -.46, 3.0), (.78 * l, -.56, 2.3), (.86 * l, -.60, 1.0)], [.018, .034, .046, .052, .060, .075], 60 + l, 4, .16, 3.0, .14)); R.append(raiz([(.62 * l, -.45, 4.02), (.68 * l, -.50, 3.7), (.60 * l, -.48, 3.40), (.90 * l, -.20, 3.10)], [.010, .024, .036, .046], 70 + l, 3, .14, 3.0, .14))
    objeto('raizes', junta(R), m_casca('#0c0809', '#2c2020', '#7c645a')); estudio_gente('#c8c0e0', '#ffd890')


def origem(humana=False):
    """A Origem (Livro II, caps. 13 a 41): "Pequena, frágil, quase humana. Mas seus olhos continham estrelas." O cabelo e o vestido são os do RPG. humana = depois do recomeço (cap. 31): "Ela parecia humana. Completamente humana" """
    rs = np.random.RandomState(9); ex, ez = .400, 3.830; est = []
    for l in (-1, 1): est += [('bola', (ex * l + dx, ez + dz), (r, r), '#ffffff', .95, .002, 1.0) for dx, dz, r in [(-.055, .075, .024), (.060, -.055, .014), (.020, .030, .009), (-.080, -.030, .010), (.085, .060, .011), (-.020, -.095, .012), (.035, .110, .008), (-.045, .010, .006), (.010, -.040, .006)]]
    f = ficha(CRIANCA, olho=(.400, 3.830, .226, .190, .020), iris=(.172, .190, .000, ('#04040c', '#0c0d22', '#2a3064')), branco='#dfe2fa', pupila='#000004', luz='#aab6ff', cilio=.95, sombra=('#8d8fc4', .26), dobra='#8d8ab4', sobrancelha=([(.185, 4.100), (.35, 4.150), (.52, 4.140), (.660, 4.080)], [.010, .016, .013, .002], '#7f86bd'), boca=dict(linha=[(-.085, 3.392), (-.04, 3.382), (0, 3.380), (.04, 3.382), (.085, 3.392)], cor='#7a5470', labio=('#c79ab8', .45)), faces=('#c8a0d8', .16), mais=est)
    if humana: f = ficha(CRIANCA, olho=(.400, 3.830, .222, .180, .020), iris=(.156, .180, .000, ('#1c2648', '#5a6aa0', '#b8c8f4')), branco='#fbfaff', pupila='#080c1c', luz='#c8d4ff', cilio=.95, sombra=('#a08090', .18), sobrancelha=([(.185, 4.100), (.35, 4.150), (.52, 4.140), (.660, 4.080)], [.010, .016, .013, .002], '#8a90c0'), boca=dict(linha=[(-.095, 3.402), (-.04, 3.384), (0, 3.382), (.04, 3.384), (.095, 3.402)], cor='#8a4a50', labio=('#cc8a88', .45)), faces=('#e8a498', .26))
    p = C.corpo(PASSO); objeto('pele', p, rosto.m_rosto(f, 1.0, .15 if humana else .45, *((('#e6d0c2', '#f8e8dc'), '#a88474') if humana else (('#dcdae8', '#f4f1fa'), '#8f8cc0')))); L = [touca(K, 4.50, -.52)] + cascata(K, .45, onda=.05, semente=12, camadas=((17, .00, .0, .235), (14, .06, .6, .225), (10, .10, 1.3, .20))) + partido(K, 1.55, larg=1.02) + franja(K, .13, 0, .125, 6, .05)
    objeto('cabelo', junta(L), m_cab('#7078b0', '#b0b8ec', '#f2f4ff', '#4a5088')); objeto('pano', junta([C.vestido()] + [manga_k(l) for l in (-1, 1)]), m_pano('#a8acc8', '#dce0f2', '#ffffff', '#a8acc8', '#70749a') if humana else m_pano('#0a0a18', '#1a1a34', '#3c3e78', '#0a0a18', '#05050c')); P1 = C.camada(3.04, .4, -56, 236, .13); objeto('manto', junta([P1[0], C.camada(1.98, 1.80, -90, 270, .10)[0]]), m_pano('#8a90b8', '#bcc4e6', '#f4f6ff', '#8a90b8', '#5c6290') if humana else m_pano('#07071a', '#12122e', '#34366c', '#07071a', '#03030a')); objeto('prata', junta([tubo([tuple(q) for q in P1[1][:, j][::8]], [.022, .022], 10, 4) for j in (0, -1)]), m_simples('#dfe4ff', .25, .9))
    if humana: return estudio_gente('#c8d4ff', '#ffe0c0', '#fff6ee', forca=.72)
    [bola_de_luz(P1[1][rs.randint(4, len(P1[1]) - 4), k] * np.array((1.03, 1.05, 1)), (rs.uniform(.010, .024),) * 3, m_luz('#dfe6ff', 8)) for k in list(rs.randint(2, 32, 16)) + list(rs.randint(118, 148, 16))]; P_ = C.grade_vestido()[0]; [bola_de_luz(P_[rs.randint(38, 112), 180 + rs.randint(-16, 17)] * np.array((1.012, 1.02, 1)), (rs.uniform(.009, .020),) * 3, m_luz('#dfe6ff', 8)) for _ in range(26)]
    q = [bola_de_luz(np.array((x, y, z)), (r,) * 3, m_luz('#dfe6ff', 9)) for x, y, z, r in [(1.30, -.98, 2.98, .060), (1.12, -1.10, 3.22, .036), (1.50, -.80, 3.30, .030), (1.36, -1.02, 3.52, .022), (1.05, -.92, 3.66, .016), (-1.62, -.4, 3.4, .024), (-1.45, -.5, 2.9, .018), (1.72, -.3, 4.1, .020), (-1.55, .0, 4.4, .016)]]; estudio_gente('#a8b4ff', '#d8c0ff', '#f6f4ff', forca=.62)


def manga_k(l, nome=None, queda=.42, raios=None):
    """manga de criança; sem nome, a pose da Erya (as duas palmas para cima)"""
    o = (C.OMB[0] * l, *C.OMB[1:])
    if not nome: return C.manga(o, C.COT_D if l > 0 else C.COT_E, (C.PUL_D + (-.03, .12, -.03)) if l > 0 else (C.PUL_E + (.02, .10, .10)), queda)
    o, c, p = braco_k(nome, l); return M.manga(tuple(o), tuple(c), p, raios or (.21, .19, .18, .20, .25), queda)


BRACO_K = {'ergue': ((.44, .03, 2.70), (.92, .02, 2.18), (1.18, -.62, 2.40)), 'estende': ((.44, .03, 2.70), (.88, .00, 2.12), (.86, -.66, 2.02)), 'junta': ((.44, .03, 2.70), (.82, -.02, 2.08), (.20, -.76, 2.10)), 'baixo': ((.44, .03, 2.70), (.74, .05, 1.95), (.80, -.06, .95))}
def braco_k(nome, l): return (np.array(q, F) * np.array((l, 1, 1), F) for q in BRACO_K[nome])


def cabeca_k(orelha=0.0):
    """cabeça e pescoço de criança"""
    V = Volume((-1.60, -1.40, 1.25), (1.75, 1.15, 5.15), PASSO); c = C.CAB[2]; V.bola(C.CAB, C.RCAB, 0); V.bola((0, -.20, c - .53), (.60, .63, .44), .30); V.bola((0, -.38, c - .83), (.235, .30, .17), .24)
    for l in (-1, 1):
        V.bola((.44 * l, -.45, c - .46), (.31, .34, .26), .22); V.bola((.97 * l, .02, c - .17), (.09, .16, .21), .05)
        if orelha: V.cone((.95 * l, .02, c - .15), ((1.05 + orelha * .5) * l, .12, c - .10 + orelha), .13, .012, .06)
    V.bola((0, -.960, c - .335), (.046, .052, .040), .05); V.cone((0, .02, 3.28), (0, .03, 2.80), .225, .25, .08); return V


def pele_k(V): v, f, _ = V.malha(solta=.002); return v, fora(v, f), {'cabeca': (v[:, 2] > 3.12).astype(F)}


SAIA_K = (C.ZS.copy(), C.RX.copy(), C.RY.copy())
def menino(): C.RX = np.array([.29, .37, .66, .66, .60, .60, .68, .84, .98, 1.08]); C.RY = np.array([.27, .335, .46, .50, .48, .48, .58, .74, .88, .98])


def aster():
    """Aster (Livro II, cap. 9): "Parecia jovem, talvez trinta anos, de cabelos escuros e olhos dourados, sem armadura e sem armas" """
    perfil('ele'); V = cabeca('ele'); o, c, p = braco('estende', -1, 1.2); mao_aberta(V, p, 1.12); f = ficha(ELE, sobrancelha=([(.115, 4.812), (.27, 4.862), (.45, 4.855), (.610, 4.770)], [.018, .032, .025, .004], '#17120f'), boca=dict(linha=[(-.145, 4.246), (-.06, 4.226), (0, 4.224), (.07, 4.234), (.160, 4.272)], cor='#6a3a34', sombra='#b07a68')); objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .30, ('#c4a080', '#dcba9c'), '#846048'))
    objeto('cabelo', junta([touca(H, 5.16)] + curto(H, 104, semente=5) + franja(H, .12, .26, .165, 7, .06, 4, .05)), m_cab('#09080a', '#1b1615', '#4c3d36', '#040304')); objeto('tunica', junta([M.vestido(), manga('estende', -1, (.25, .22, .21, .25, .34), .4, 1.15), manga('baixo', 1, (.25, .22, .21, .22, .26), .2, 1.15)]), m_pano('#26220f', '#423c2a', '#6c634a', '#26220f', '#100e08'))
    P1, P2 = M.camada(3.74, .4, -62, 242, .13), M.camada(3.80, 3.30, -70, 250, .20); objeto('manto', junta([P1[0], P2[0]]), m_pano('#1a160e', '#322c1f', '#5e543c', '#1a160e', '#0b0906')); fio = [tubo([tuple(q) for q in P1[1][:, j][::9]], [.026, .026], 10, 4) for j in (0, -1)]; objeto('ouro', junta(fio + [tubo([(-.10, -.52, 3.52), (0, -.56, 3.47), (.10, -.52, 3.52)], [.03, .045, .03])]), m_simples('#a8803c', .34, .85))
    e = p + np.array((0, -.34, .42)); bola_de_luz(e, (.20,) * 3, m_cristal('#1c2a7a', '#6aa0ff', 1.3, .5, .3)); bola_de_luz(e + (-.36, .02, .16), (.075,) * 3, m_luz('#ffd27a', 5)); bola_de_luz(e + (.30, -.04, .26), (.055,) * 3, m_luz('#c89aff', 6)); bola_de_luz(e + (.05, .05, .48), (.040,) * 3, m_luz('#9affd6', 6)); estudio_gente('#8fb4ff', '#ffd9a0')


def pai():
    """O Pai (Livro I, caps. 15 e 28): preso, tinha olhos dourados e era "metade carne, metade cristal"; livre, como aqui, "se levantou com calma, os olhos cheios de tristeza" """
    perfil('ele'); V = cabeca('ele'); o, c, p = braco('estende', -1, 1.2); mao_aberta(V, p, 1.12); f = ficha(ELE, olho=(.338, 4.645, .180, .074, -.016), sobrancelha=([(.110, 4.835), (.27, 4.842), (.45, 4.812), (.620, 4.715)], [.020, .036, .028, .004], '#c0bcc6'), boca=dict(linha=[(-.12, 4.218), (0, 4.226), (.12, 4.218)], cor='#6a3a34', sombra='#b07a68'), mais=RUGAS)
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .35, ('#c79c82', '#e0bca2'), '#8a6150')); objeto('cabelo', junta([touca(H, 5.12)] + partido(H, 2.9, .10, .92) + cascata(H, 3.0, camadas=((15, .00, .0, .19), (11, .05, .5, .18)), graus=(-8, 188), semente=8) + barba(.72, 1.0)), m_cab('#8e8a94', '#cdc8d2', '#ffffff', '#6c6872'))
    objeto('tunica', junta([M.vestido(), manga('estende', -1, (.25, .22, .21, .28, .42), .6, 1.15), manga('baixo', 1, (.25, .22, .21, .26, .34), .3, 1.15)]), m_pano('#d0c8b4', '#f2ecdc', '#ffffff', '#c0b498', '#8a7c66')); P1 = M.camada(3.76, .3, -52, 232, .14); objeto('manto', P1[0], m_pano('#a49c88', '#dcd4c0', '#fbf5e6', '#a49c88', '#6c6454')); objeto('ouro', junta([tubo([tuple(q) for q in P1[1][:, j][::9]], [.030, .030], 10, 4) for j in (0, -1)] + [tubo([(-.44, -.50, 3.40), (-.2, -.60, 3.30), (0, -.63, 3.27), (.2, -.60, 3.30), (.44, -.50, 3.40)], [.024, .030, .024])]), m_simples('#e0b04a', .28, .9))
    estudio_gente('#ffe8a0', '#c8d4ff')



def espada(p, e, comp=2.2, larg=.115, grossa=.035, cabo=.34, guarda=.30, frente=(0, -1, 0)):
    """espada segura em p, apontando para e. Devolve lâmina, cabo, metais"""
    p, e = np.array(p, F), np.array(e, F); e /= np.linalg.norm(e); fr = np.array(frente, F); fr = fr - e * (fr @ e); fr /= np.linalg.norm(fr); w = np.cross(e, fr); g = p + e * cabo * .62; t = np.array([0, .03, .80, .93, 1.0]); L = np.array([1, 1, .92, .60, .02]) * larg; P = np.array([[g + e * (.05 + comp * a) + w * b * s + fr * grossa * h * min(1, b / larg + .1) for s, h in ((1, 0), (0, 1), (-1, 0), (0, -1))] for a, b in zip(t, L)], F); v, f, at = pano(np.concatenate([P[:1] * 0 + g, P]), fecha=True)
    return (v, fora(v, f), at), tubo([p - e * cabo * .55, g], [.052, .058, .050]), junta([tubo([g - w * guarda, g + fr * .02, g + w * guarda], [.030, .062, .030]), tubo([p - e * (cabo * .55 + .12), p - e * cabo * .5], [.05, .085, .05])])


def lanca(p, e, abaixo=2.2, acima=2.0, ponta=.95, larg=.17):
    """haste e a folha da lança, com dois ganchos na base"""
    p, e = np.array(p, F), np.array(e, F); e /= np.linalg.norm(e); a, b = p - e * abaixo, p + e * acima; fr = np.array((0, -1, 0), F); fr -= e * (fr @ e); fr /= np.linalg.norm(fr); w = np.cross(e, fr); T = np.linspace(0, 1, 15); L = np.interp(T, [0, .10, .30, .62, 1], [.30, .42, 1, .62, .01]) * larg; P = np.array([[b + e * ponta * q + w * r * s + fr * .055 * h * min(1, r / larg + .15) for s, h in ((1, 0), (0, 1), (-1, 0), (0, -1))] for q, r in zip(T, L)], F); v, f, at = pano(np.concatenate([P[:1] * 0 + b - e * .02, P]), fecha=True)
    gan = [tubo([tuple(b + e * .02), tuple(b + w * .20 * l + e * .06), tuple(b + w * .27 * l + e * .30)], [.040, .034, .004], 8) for l in (-1, 1)]; return tubo([a, b], [.050, .050], 14), junta([(v, fora(v, f), at), tubo([b - e * .16, b - e * .02, b + e * .06], [.066, .080, .050], 12)] + gan)


def pena(p, e, comp=1.3, larg=.17, vira=.25):
    """pena de escrever"""
    p, e = np.array(p, F), np.array(e, F); e /= np.linalg.norm(e); w = np.cross(e, (0, -1, 0)); w /= np.linalg.norm(w); c = curva([p - e * .22, p, p + e * comp * .5 + w * vira * .25, p + e * comp + w * vira], 14); t = np.linspace(0, 1, len(c)); k = np.interp(t, [0, .22, .34, .62, .88, 1], [0, 0, .75, 1, .62, .02]) * larg; s = np.linspace(-1, 1, 9); P = np.array([[c[i] + w * k[i] * q * (1 - .10 * math.sin(i * 1.9 + q)) + np.array((0, -.05 * (1 - q * q), 0)) - e * abs(q) * k[i] * .55 for q in s] for i in range(len(c))], F); D = P + np.array((0, .016, 0), F); v, f, at = pano(np.concatenate([P, D[::-1]])); return (v, f, at), tubo([tuple(c[0]), tuple(c[len(c) // 2] - np.array((0, .055, 0))), tuple(c[-3])], [.012, .022, .010])


def coque(c, r=.30, semente=1):
    sai = lambda p: np.array(p, F) - np.array(c, F); return [mecha([np.array(c, F) + np.array((math.cos(a) * r * .95 * math.cos(b), math.sin(a) * r * .95 * math.cos(b), r * .9 * math.sin(b))) for a, b in zip(np.linspace(k * 2.1, k * 2.1 + 4.2, 7), np.linspace(-.9, 1.1, 7))], [.05, .13, .15, .15, .13, .02], .8, 7, 9, sai) for k in range(3)]


def semente_(c, r=.13):
    """a semente que a Fonte deixou: "negra de um lado e branca do outro, e no centro uma pequena marca" (Livro II, cap. 20)"""
    a, b = np.linspace(0, np.pi, 22), np.linspace(0, 2 * np.pi, 32, endpoint=False); P = np.array([[(math.sin(i) * math.cos(j) * r * (1 - .25 * math.cos(i)), math.sin(i) * math.sin(j) * r * (1 - .25 * math.cos(i)), math.cos(i) * r * 1.35) for j in b] for i in a]) + np.array(c, F); v, f, at = pano(P, fecha=True); at['comp'] = (v[:, 0] > c[0]).astype(F); m = Material('semente'); x = m.mistura(m.faixa(m.atributo('comp'), .48, .52), cor('#0b0a10'), cor('#f6f3ea')); objeto('semente', (v, fora(v, f), at), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .3, 'Coat Weight': .5}).outputs[0])); bola_de_luz(np.array(c) + (0, -r * .98, .01), (.030,) * 3, m_luz('#9fe8ff', 12))


def arkan():
    """Arkan (Livro I, cap. 28): "muito velho, de túnica branca e olhos negros" """
    perfil('ele'); V = cabeca('ele'); d = np.array((1.30, -.80, 3.02)); mao_fechada(V, d, (.05, -.04, 1), braco('ergue', 1, 1.15)[2], 1.10); o, c, p = braco('estende', -1, 1.2); mao_aberta(V, p, 1.10)
    f = ficha(ELE, olho=(.338, 4.645, .180, .076, -.012), branco='#17131c', iris=(.090, .110, -.004, ('#050408', '#0c0a12', '#2c2836')), pupila='#000000', luz='#000000', sobrancelha=([(.100, 4.800), (.27, 4.858), (.45, 4.842), (.640, 4.700)], [.026, .044, .036, .004], '#c8c8d0'), boca=dict(linha=[(-.12, 4.222), (0, 4.226), (.12, 4.222)], cor='#6a3a34', sombra='#b07a68'), mais=RUGAS)
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, 0, ('#b98d74', '#d3ac92'), '#7c5747')); objeto('cabelo', junta([touca(H, 5.12)] + partido(H, 2.6, -.08, .90) + cascata(H, 2.7, camadas=((15, .00, .0, .19), (11, .05, .5, .18)), graus=(-6, 186), semente=18) + barba(1.55, 1.12, True, 9)), m_cab('#84848e', '#bcbcc6', '#f2f2f8', '#62626c'))
    objeto('tunica', junta([M.vestido(), manga('estende', -1, (.25, .23, .22, .30, .46), .8, 1.15), manga('ergue', 1, (.25, .23, .22, .28, .40), .7, 1.15)]), m_pano('#c4bfae', '#ece8da', '#ffffff', '#b0aa96', '#8a8474')); P1 = M.camada(3.74, 3.08, -72, 252, .13); objeto('pala', P1[0], m_pano('#7c786c', '#aca698', '#dcd6c6', '#7c786c', '#565248'))
    objeto('cajado', junta([tubo([(1.15, -.68, .3), (1.27, -.78, 2.4), (1.36, -.85, 4.2), (1.40, -.86, 5.05)], [.060, .066, .058, .050])] + [tubo([(1.40, -.86, 5.0), (1.40 + math.cos(a) * .30, -.86, 5.25 + math.sin(a) * .15), (1.40 + math.cos(a) * .16, -.86, 5.62)], [.045, .034, .008]) for a in (.2, 1.2, 2.0, 2.95)]), m_madeira('#6f675c', '#c8c0b0')); bola_de_luz(np.array((1.40, -.86, 5.30)), (.145,) * 3, m_luz('#eaf6ff', 5)); estudio_gente('#bcd4ff', '#ffe6b8', forca=.80)


def rainha():
    """A Rainha da Memória (Livro II, cap. 4): "uma mulher de túnica branca e cabelos completamente prateados" """
    perfil('ela'); V = cabeca('ela'); [mao_aberta(V, braco('estende', l)[2] + (0, 0, .06), .97) for l in (-1, 1)]; f = ficha(ELA, iris=(.110, .142, -.010, ('#4c5468', '#98a4bc', '#eef3ff')), luz='#dfe8ff', sobrancelha=([(.140, 4.892), (.30, 4.918), (.47, 4.894), (.620, 4.826)], [.012, .019, .014, .002], '#8f96a8'), boca=dict(linha=[(-.118, 4.268), (-.05, 4.262), (0, 4.260), (.05, 4.262), (.118, 4.270)], cor='#6d4656', labio=('#a87890', .70)), faces=('#c8a8c0', .10))
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .55, ('#dcd3d8', '#f4eef0'), '#9a8a98')); objeto('cabelo', junta([touca(A, 5.14)] + cascata(A, .4, onda=.03, semente=31, solto=.06) + partido(A, 1.7, larg=.92)), m_cab('#6f7890', '#b9c2d6', '#ffffff', '#4c5468')); objeto('tunica', junta([M.vestido(), manga('estende', -1, queda=.95), manga('estende', 1, queda=.95)]), m_pano('#a9b0c6', '#dfe4f0', '#ffffff', '#a9b0c6', '#666f8e'))
    P1 = M.camada(3.70, .3, -40, 220, .15); objeto('veu', P1[0], m_pano('#8e98b8', '#c6cee4', '#ffffff', '#e4ecff', '#6a7494')); objeto('prata', junta([coroa((0, .03, 5.18), (.93, .92), 9, .30, .050, .10, .030)] + [(v, f_, {'comp': np.zeros(len(v), F)}) for v, f_, _ in [tubo([tuple(q) for q in P1[1][:, j][::9]], [.022, .022], 10, 4) for j in (0, -1)]]), m_simples('#e6ebf8', .20, .95)); rs = np.random.RandomState(6); L = []
    for x, y, z, r in [(-1.25, -1.10, 3.15, .30), (1.28, -1.12, 3.22, .30), (-1.70, -.6, 4.1, .22), (1.75, -.5, 4.25, .22), (-1.45, -.3, 5.05, .16), (1.42, -.2, 5.25, .16)]: g = rs.uniform(-.5, .5); L.append(cristal((x - .1 * g, y, z - r), (x + .1 * g, y, z + r), r * .52, 4, rs.randint(99), .5, .8))      # as lembranças
    objeto('lembrancas', junta([(v, f_, {'comp': np.zeros(len(v), F)}) for v, f_, _ in L]), m_cristal('#8fa8dc', '#ffffff', 1.9, .9, .7), False); estudio_gente('#cfdcff', '#e6d0ff', forca=.80)


def bibliotecario():
    """O Bibliotecário (Livro II, caps. 21 a 26): o homem entre as estantes. Os óculos e a roupa marrom são do RPG"""
    perfil('ele'); V = cabeca('ele'); d = np.array((1.22, -.86, 2.96)); mao_fechada(V, d, (.24, -.22, 1), braco('ergue', 1, 1.12)[2], 1.05); o, c, p = braco('estende', -1, 1.2); mao_aberta(V, p + (.10, 0, .06), 1.08); f = ficha(ELE, iris=(.086, .112, -.006, ('#6a5430', '#b89860', '#f4e0b4')), luz='#ffe2a0', sobrancelha=([(.115, 4.865), (.27, 4.905), (.45, 4.895), (.610, 4.815)], [.014, .026, .021, .003], '#4a3620'))
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .12, ('#c4a080', '#dcba9c'), '#846048')); objeto('cabelo', junta([touca(H, 5.16)] + curto(H, 100, semente=15) + franja(H, .20, -.24, .150, 7, .05, 14, .06)), m_cab('#3a3020', '#665640', '#9c8a68', '#262014')); objeto('casaco', junta([M.vestido(), manga('estende', -1, (.25, .22, .21, .24, .30), .3, 1.15), manga('ergue', 1, (.25, .22, .21, .24, .30), .3, 1.15)]), m_pano('#2e2416', '#54422a', '#84694a', '#221a0e', '#181208'))
    P1, P2 = M.camada(3.82, .3, -66, 246, .11), M.camada(3.92, 3.34, -58, 238, .20); objeto('toga', junta([P1[0], P2[0]]), m_pano('#241b10', '#443521', '#745c3c', '#241b10', '#130e07')); a = np.linspace(0, 2 * np.pi, 33); oc = [tubo([(.338 * l + .232 * math.cos(q), -.865 - .02 * math.cos(q) * l, 4.655 + .205 * math.sin(q)) for q in a], [.017, .017], 8, 2) for l in (-1, 1)] + [tubo([(-.115, -.875, 4.70), (0, -.900, 4.725), (.115, -.875, 4.70)], [.015, .015], 8)] + [tubo([(.565 * l, -.83, 4.69), (.76 * l, -.40, 4.72), (.80 * l, .0, 4.70)], [.014, .014], 8) for l in (-1, 1)]
    objeto('ouro', junta(oc + [tubo([tuple(q) for q in P1[1][:, j][::9]], [.024, .024], 10, 4) for j in (0, -1)]), m_simples('#d8a84a', .25, .95)); cp, fo = livro(p + np.array((.12, -.30, .22)), (-62, 0, 4), .82, .62, aberto=True); objeto('capa', cp, m_pano('#3a1418', '#6a2226', '#9a4a42', '#c79a3c', '#1c080a')); objeto('folhas', fo, m_simples('#efe4c8', .8)); v, s = pena(d + np.array((-.02, -.10, .02)), (.30, -.16, 1), 1.25); objeto('pena', v, m_simples('#e8edf6', .6)); objeto('haste', s, m_simples('#c8b48a', .5)); estudio_gente('#ffcf8a', '#a8b0ff')


def velha():
    """A Velha do templo dos Herdeiros (Livro II, cap. 16): "Era velha, muito velha, mas tinha olhos extremamente claros" """
    perfil('ela'); V = cabeca('ela', nariz=1.35); f = ficha(ELA, olho=(.345, 4.645, .190, .082, -.020), iris=(.098, .124, -.004, ('#86aee0', '#c8e0ff', '#ffffff')), pupila='#5d7f90', luz='#e6f8ff', cilio=.5, pontas=(), sombra=('#8a6a70', .30), sobrancelha=([(.130, 4.842), (.30, 4.880), (.47, 4.848), (.620, 4.752)], [.013, .020, .015, .002], '#dcdad8'), boca=dict(linha=[(-.125, 4.262), (-.05, 4.250), (0, 4.248), (.05, 4.250), (.125, 4.262)], cor='#7d4a48', labio=('#b07a74', .40)), mais=RUGAS + dois(('risco', [(.28, 4.40), (.36, 4.30), (.36, 4.20)], [.002, .009, .002], '#96705f', .5, .005), ('bola', (.42, 4.33), (.018, .016), '#8a5a48', .5, .004)))
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .55, ('#c4b2a0', '#dccdbd'), '#8a7a6a')); objeto('cabelo', junta([touca(A, 5.14)] + partido(A, 3.2, larg=.86, dentro=.10)), m_cab('#a7a5a3', '#dedcd9', '#ffffff', '#85827f')); objeto('vestido', junta([M.vestido(), manga('junta', -1, (.24, .22, .22, .27, .33), .5), manga('junta', 1, (.24, .22, .22, .27, .33), .5)]), m_pano('#3e3830', '#5e544b', '#867b6e', '#2c2822', '#1c1915'))
    P1 = M.camada(3.78, 2.0, -62, 242, .15); objeto('capuz', junta([capuz(desce=3.50, abre=64), P1[0]]), m_pano('#464038', '#6c6258', '#9c9184', '#464038', '#26221d')); objeto('ouro', junta([tubo([tuple(q) for q in P1[1][-1][::14]], [.026, .026], 8, 3), espinho((0, -.72, 3.18), (0, -.80, 3.62), .055), espinho((0, -.72, 3.18), (-.26, -.76, 3.42), .045), espinho((0, -.72, 3.18), (.26, -.76, 3.42), .045)]), m_simples('#d8a84a', .3, .9)); estudio_gente('#ffb87a', '#b8a0ff', forca=.92)


def senhora():
    """A senhora da casa da estrela azul (Livro II, cap. 36): "Era uma senhora. Ela olhou para os dois e sorriu." É ela quem entrega a chave"""
    perfil('ela'); V = cabeca('ela', nariz=1.2); mao_aberta(V, braco('estende', -1)[2] + (.06, 0, .10), .97); f = ficha(ELA, olho=(.345, 4.645, .192, .080, .000), iris=(.100, .124, -.004, ('#2a2018', '#5a4634', '#a88c70')), luz='#ffe8c8', cilio=.6, pontas=(), sombra=('#9a7078', .22), sobrancelha=([(.130, 4.862), (.30, 4.912), (.47, 4.892), (.620, 4.812)], [.011, .017, .013, .002], '#a8a098'), boca=dict(linha=[(-.150, 4.300), (-.07, 4.262), (0, 4.252), (.07, 4.262), (.150, 4.300)], cor='#7d4640', labio=('#b87870', .55)), faces=('#d89a88', .22), mais=RUGAS[:12])
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .10, ('#d6ae92', '#efd0b8'), '#966a56')); objeto('cabelo', junta([touca(A, 5.14)] + partido(A, 4.3, .16, .88, dentro=.12) + curto(A, 112, semente=26, larg=.17, solto=.0, n=(13, 9)) + coque((0, .34, 5.98), .34)), m_cab('#8a847e', '#bcb4ac', '#ece6de', '#6a655f')); objeto('vestido', junta([M.vestido(), manga('estende', -1, (.24, .21, .20, .24, .30), .3), manga('junta', 1, (.24, .21, .20, .25, .30), .4)]), m_pano('#4a3428', '#74523f', '#a07c64', '#3a281e', '#241812'))
    objeto('xale', junta([M.camada(3.74, 2.45, -66, 246, .15)[0], M.camada(3.86, 3.42, -80, 260, .16)[0]]), m_pano('#a0927e', '#cabda8', '#f4eada', '#80735f', '#665a48')); p = braco('estende', -1)[2] + np.array((.06, -.34, .42)); a = np.linspace(0, 2 * np.pi, 25); objeto('chave', junta([tubo([(p[0] + .13 * math.cos(q), p[1], p[2] + .34 + .13 * math.sin(q)) for q in a], [.030, .030], 8, 2), tubo([p + (0, 0, .22), p + (0, 0, -.24)], [.028, .026], 10), tubo([p + (0, 0, -.20), p + (.14, 0, -.20)], [.024, .022], 8), tubo([p + (0, 0, -.10), p + (.10, 0, -.10)], [.022, .020], 8)]), m_simples('#7ac8ff', .25, .6, ('#3aa0ff', 1.6))); estudio_gente('#8fd0ff', '#ffd9a8', forca=.92)


def aveline():
    """Aveline (Livro II, caps. 33 a 35): "uma figura coberta por uma capa vermelha. (...) Era jovem, muito jovem, mas seus olhos pareciam carregar milhares de anos." A pena é de quem escreveu o primeiro mundo"""
    perfil('ela'); V = cabeca('ela'); d = np.array((1.24, -.86, 2.98)); mao_fechada(V, d, (.20, -.20, 1), braco('ergue', 1)[2], .97); o, c, p = braco('estende', -1); mao_aberta(V, p + (.02, 0, .06), .97); f = ficha(ELA, olho=(.348, 4.650, .206, .104, -.004), iris=(.112, .142, -.010, ('#7a6438', '#ccba8c', '#fff2d4')), luz='#fff0c8', sombra=('#7a4a52', .36), sobrancelha=([(.140, 4.905), (.30, 4.925), (.47, 4.892), (.620, 4.815)], [.015, .023, .017, .002], '#2c1610'), boca=dict(linha=[(-.112, 4.268), (-.05, 4.262), (0, 4.260), (.05, 4.262), (.112, 4.268)], cor='#6e2028', labio=('#b04a50', .85)))
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .40, ('#ecd0c0', '#fbe8dc'), '#b0806e')); objeto('cabelo', junta([touca(A, 5.14)] + cascata(A, 1.0, onda=.08, semente=41, solto=.14) + partido(A, 2.1, .0, .98)), m_cab('#1e100b', '#382018', '#7c4c3a', '#120906')); objeto('vestido', junta([M.vestido(), manga('estende', -1), manga('ergue', 1)]), m_pano('#3a0a0c', '#5c1214', '#8c2e2c', '#260607', '#180304'))
    P1, P2 = M.camada(3.74, .3, -46, 226, .17), M.camada(3.98, 3.30, -58, 238, .30); objeto('capa', junta([P1[0], P2[0]]), m_pano('#5e0e0f', '#961d1e', '#dc5248', '#5e0e0f', '#300506')); objeto('ouro', junta([tubo([tuple(q) for q in P1[1][:, j][::9]], [.022, .022], 10, 4) for j in (0, -1)] + [tubo([(-.34, -.56, 3.50), (0, -.68, 3.40), (.34, -.56, 3.50)], [.020, .034, .020])]), m_simples('#d8a84a', .28, .9)); v, s = pena(d + np.array((0, -.10, .02)), (.26, -.12, 1), 1.5, .20); objeto('pena', v, m_simples('#fbf4ea', .6, acende=('#ffe8c0', .25))); objeto('haste', s, m_simples('#c8b48a', .5))
    for k, (x, y, z, g) in enumerate([(-1.20, -1.05, 3.25, .25), (-1.72, -.55, 4.05, -.35), (-1.30, -.4, 5.0, .5)]): w, h = .30 - .04 * k, .40 - .05 * k; s = np.linspace(-1, 1, 12); P = np.array([[(x + a * w * math.cos(g) - b * h * math.sin(g), y - .07 * a * a + .05 * b, z + b * h * math.cos(g) + a * w * math.sin(g)) for a in s] for b in s], F); vv, ff, at = pano(np.concatenate([P, P[::-1] + np.array((0, .012, 0), F)])); objeto('folha%d' % k, (vv, ff, at), m_simples('#f4e8cc', .8, acende=('#ffe0a0', .35)))
    estudio_gente('#ff8a7a', '#ffd9a0', forca=.92)


def homem():
    """O homem da estrada de Valdora (Livro I, cap. 14), que fugia com a família e ergueu uma espada"""
    perfil('ele'); V = cabeca('ele'); d = np.array((1.28, -.82, 2.90)); mao_fechada(V, d, (.22, -.10, 1), braco('ergue', 1, 1.15)[2], 1.10); f = ficha(ELE, iris=(.086, .112, -.006, ('#1a100a', '#4a3020', '#a8805c')), sobrancelha=([(.115, 4.830), (.27, 4.850), (.45, 4.818), (.610, 4.725)], [.020, .034, .026, .004], '#3a2618'), boca=dict(linha=[(-.13, 4.220), (0, 4.230), (.13, 4.220)], cor='#5e322c', sombra='#a87260'), mais=[('bola', (0, 4.12), (.46, .22), '#4a3426', .34, .07), ('bola', (0, 4.33), (.20, .035), '#4a3426', .26, .03), ('bola', (.42, 4.42), (.14, .06), '#5a4232', .35, .05), ('risco', [(-.46, 4.46), (-.34, 4.38)], [.010, .003], '#7a2c24', .8, .003)])
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .08, ('#bc9c7c', '#d8b898'), '#7c5a44')); objeto('cabelo', junta([touca(H, 5.16)] + curto(H, 102, semente=25, solto=.10) + franja(H, .12, .16, .150, 7, .09, 24, .05)), m_cab('#22180e', '#3e2c1c', '#7a5c3e', '#140d08')); objeto('camisa', junta([M.vestido(), manga('baixo', -1, (.25, .22, .21, .22, .24), .1, 1.15), manga('ergue', 1, (.25, .22, .20, .19, .20), .05, 1.15)]), m_pano('#34402a', '#52643f', '#86986a', '#2a3422', '#1c2416'))
    objeto('couro', junta([M.camada(3.62, 1.5, -78, 258, .07)[0], M.camada(2.62, 2.36, -90, 270, .12)[0]]), m_pano('#33221a', '#5c3f2c', '#86624a', '#1c120c', '#1a110c')); objeto('lenco', M.camada(3.92, 3.44, -90, 270, .14)[0], m_pano('#3c4a2e', '#5c6e46', '#8ea072', '#2c3822', '#1e2616')); l, c, g = espada(d, (.22, -.10, 1), 1.9); objeto('lamina', l, m_metal('#6c7078', '#a8adb6', '#e8edf4', '#8a8f98', .02), False); objeto('cabo', c, m_madeira()); objeto('guarda', g, m_simples('#6a5a40', .45, .8)); estudio_gente('#ff9a5a', '#b48cff')


def guarda_():
    """Um dos guardas do portão de Auren (Livro II, cap. 23)"""
    perfil('ele'); V = cabeca('ele'); d = np.array((1.30, -.80, 2.98)); mao_fechada(V, d, (.04, -.02, 1), braco('ergue', 1, 1.15)[2], 1.12); f = ficha(ELE, iris=(.086, .112, -.006, ('#1c2a3c', '#46688c', '#a8c8e4')), luz='#cfe6ff', sobrancelha=([(.115, 4.812), (.27, 4.862), (.45, 4.850), (.610, 4.770)], [.018, .032, .025, .004], '#6a4422'), boca=dict(linha=[(-.145, 4.236), (-.06, 4.226), (0, 4.224), (.07, 4.232), (.155, 4.262)], cor='#6a3a34', sombra='#b07a68'))
    objeto('pele', pele(V), rosto.m_rosto(f, 1.0, .12, ('#d2a684', '#eec9a8'), '#93644c')); objeto('barba', junta(barba(.34, .92, True, 28, 11)), m_cab('#4a2c14', '#8a5a2c', '#c8925a', '#2c190a')); E = Volume((-1.35, -1.35, 4.70), (1.35, 1.30, 6.25), .026); E.bola((0, .02, 4.98), (.935, .925, .98), 0); E.D = np.maximum(E.D, 5.02 - E.eixos[2][None, None, :] - .0 * E.D).astype(F); E.bola((0, .02, 5.02), (1.16, 1.14, .055), .05); E.bola((0, .03, 4.90), (.86, .85, .93), .01, tira=True); E.cone((0, .02, 5.90), (0, .02, 6.10), .055, .03, .04)
    v, f_, _ = E.malha(); objeto('elmo', (v, fora(v, f_), {'borda': np.clip(np.abs(v[:, 2] - 5.02) * .8, 0, 9).astype(F)}), m_metal('#5c636e', '#98a1ae', '#dfe6f0', '#c79a3c', .05)); objeto('cota', junta([M.vestido(), manga('baixo', -1, (.26, .23, .22, .23, .25), .1, 1.15), manga('ergue', 1, (.26, .23, .21, .20, .21), .05, 1.15)]), m_pano('#3c4048', '#6c727c', '#9ca4ae', '#24272c', '#1e2024')); objeto('tabardo', junta([M.camada(3.66, .5, -128, -52, .09)[0], M.camada(3.70, 3.30, -90, 270, .12)[0]]), m_pano('#1c3a5e', '#2f6296', '#6a9cc8', '#1c3a5e', '#0e1e33')); objeto('cinto', M.camada(2.62, 2.40, -90, 270, .13)[0], m_pano('#33221a', '#5c3f2c', '#86624a', '#1c120c', '#1a110c'))
    a, b = lanca(d, (.04, -.02, 1), 2.4, 2.35, .60, .16); objeto('haste', a, m_madeira('#3a2614', '#7a5630')); objeto('ponta', b, m_metal('#6c7078', '#a8adb6', '#e8edf4', '#8a8f98', .02), False); objeto('sol', junta([tubo([(.17 * math.cos(q), -.70, 3.02 + .17 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 25)], [.026, .026], 8, 2)] + [espinho((.17 * math.cos(q), -.70, 3.02 + .17 * math.sin(q)), (.32 * math.cos(q), -.71, 3.02 + .32 * math.sin(q)), .035) for q in np.linspace(0, 2 * np.pi, 9)[:-1]]), m_simples('#e8b84e', .3, .9)); estudio_gente('#8fc0ff', '#ffcf8a')



# ---- as crianças
def lira():
    """Lira (Livro I, cap. 4): "À primeira vista parecia humana, mas tinha olhos negros e a pele coberta de pequenas marcas luminosas". Sob a pele, no peito, "um cristal negro pulsava" """
    rs = np.random.RandomState(12); L = []
    for l in (-1, 1):      # as marcas: pontos e riscos em volta dos olhos, na testa e nas faces
        L += [('risco', [(.30 * l, 3.55), (.44 * l, 3.48), (.60 * l, 3.52)], [.002, .012, .002], '#6af0e0', 1, .003, 1.0), ('risco', [(.38 * l, 3.44), (.50 * l, 3.39), (.62 * l, 3.42)], [.002, .009, .002], '#6af0e0', 1, .003, 1.0), ('risco', [(.70 * l, 3.98), (.78 * l, 3.86), (.76 * l, 3.72)], [.002, .012, .002], '#6af0e0', 1, .003, 1.0)] + [('bola', (x * l, z), (r, r), '#b0fff4', 1, .003, 1.0) for x, z, r in [(.20, 3.60, .015), (.13, 3.52, .010), (.72, 3.58, .014), (.80, 3.64, .010), (.24, 4.27, .012), (.38, 4.30, .016), (.52, 4.28, .012), (.66, 4.20, .010)]]
    L += [('risco', [(0, 4.42), (0, 4.24)], [.003, .014], '#6af0e0', 1, .003, 1.0), ('bola', (0, 4.16), (.026, .032), '#dcfffa', 1, .003, 1.0), ('bola', (0, 3.26), (.012, .016), '#b0fff4', 1, .003, 1.0)]
    f = ficha(CRIANCA, apagada=True, olho=(.405, 3.835, .220, .172, .040), branco='#0b0b12', iris=(.150, .176, .000, ('#050508', '#0a0c12', '#1c2c30')), pupila='#000000', luz='#6af0e0', cilio=.8, sombra=('#3c4c58', .45), dobra='#5a6a70', sobrancelha=([(.185, 4.090), (.35, 4.140), (.52, 4.145), (.665, 4.100)], [.008, .013, .011, .002], '#1c1f28'), boca=dict(linha=[(-.095, 3.396), (-.04, 3.384), (0, 3.382), (.05, 3.390), (.110, 3.422)], cor='#3c3444', sombra='#8a8f98', labio=('#7c7484', .4)), faces=('#8fb0b0', .08), mais=L)
    objeto('pele', C.corpo(PASSO), rosto.m_rosto(f, 1.0, 1.7, ('#b4acb6', '#d6ced8'), '#746c7a')); L = [touca(K, 4.50, -.52)] + cascata(K, 1.35, onda=.10, semente=52, solto=.30, camadas=((17, .00, .0, .20), (14, .06, .5, .19), (11, .12, 1.0, .17))) + partido(K, 2.0, .10, .92) + franja(K, .10, .16, .120, 7, .10, 51, .05); objeto('cabelo', junta(L), m_cab('#08070c', '#16131d', '#3e4458', '#020204'))
    objeto('pano', junta([C.vestido(), manga_k(-1), manga_k(1)]), m_pano('#16161f', '#2a2a36', '#4c4c62', '#0e0e14', '#08080c')); objeto('cristal', junta([(v, f_, {'comp': np.zeros(len(v), F)}) for v, f_, _ in [cristal((x, y, z), (x + a, y - .18, z + b), r, 6, k) for k, (x, y, z, a, b, r) in enumerate([(0, -.46, 2.40, .0, .30, .10), (-.09, -.45, 2.38, -.10, .18, .065), (.09, -.45, 2.38, .11, .16, .060), (0, -.46, 2.34, .02, -.20, .07)])]]), m_cristal('#050409', '#241c3a', .25, .5, .1), False)
    [bola_de_luz(np.array(c), (r,) * 3, m_luz('#6af0e0', 7)) for c, r in [((1.32, -.95, 3.05), .050), ((1.10, -1.05, 3.36), .030), ((-1.35, -.7, 2.9), .034), ((-1.5, -.2, 3.9), .024), ((1.6, -.1, 4.2), .026)]]; P_ = C.grade_vestido()[0]; [bola_de_luz(P_[i, 180 + j] * (1.01, 1.02, 1), (r,) * 3, m_luz('#6af0e0', 5)) for i, j, r in ((52, -9, .020), (60, 6, .026), (68, -4, .018), (76, 12, .024), (84, -14, .022), (92, 2, .018), (58, 16, .016), (98, -8, .024))]; estudio_gente('#6af0e0', '#7aa0ff', forca=.80)


def garoto():
    """O garoto de Valdora (Livro I, cap. 20): "segurava uma pequena espada de madeira" """
    menino(); V = cabeca_k(); d = np.array((1.20, -.80, 2.46)); mao_fechada(V, d, (.20, -.14, 1), braco_k_('ergue', 1), .96); f = ficha(CRIANCA, iris=(.150, .176, .000, ('#1a100a', '#4a2e1c', '#a8784c')), branco='#f6f4f0', pupila='#0c0705', luz='#ffd0a0', cilio=.72, pontas=(), sombra=('#a07060', .20), sobrancelha=([(.170, 4.130), (.33, 4.125), (.50, 4.090), (.655, 4.020)], [.012, .023, .019, .003], '#3a2616'), boca=dict(linha=[(-.080, 3.378), (0, 3.388), (.080, 3.378)], cor='#7a3a34', labio=('#c88474', .35)), faces=('#dc8a74', .26), mais=[('bola', (-.46, 3.50), (.12, .07), '#5c4636', .42, .05), ('bola', (.30, 4.22), (.14, .05), '#5c4636', .35, .05), ('risco', [(.52, 3.60), (.64, 3.50)], [.010, .003], '#8a3a2c', .8, .003), ('risco', [(.56, 3.55), (.60, 3.62)], [.006, .003], '#8a3a2c', .7, .003)])
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, .10, ('#d8b49a', '#f0d2bc'), '#96705a')); objeto('cabelo', junta([touca(K, 4.52, -.52)] + curto(K, 106, semente=61, larg=.185, solto=.12) + franja(K, .16, .14, .165, 7, .10, 62, .05)), m_cab('#2a190e', '#4e301c', '#8c5e38', '#1a0f08')); objeto('camisa', junta([C.vestido(), manga_k(-1, 'baixo', .1), manga_k(1, 'ergue', .05, (.21, .18, .165, .155, .16))]), m_pano('#cfc6b4', '#eee8da', '#ffffff', '#a89e8a', '#8c8270'))
    objeto('colete', junta([C.camada(2.86, 1.1, -72, 252, .07)[0], C.camada(1.98, 1.80, -90, 270, .10)[0]]), m_pano('#6a4e28', '#8e6e3e', '#bc9a60', '#4e3a1e', '#3a2a14')); objeto('cachecol', C.camada(3.12, 2.76, -90, 270, .13)[0], m_pano('#4a3820', '#6a5230', '#94784c', '#342814', '#261c0e')); l, c, g = espada(d, (.20, -.14, 1), 1.25, .115, .045, .30, .20); objeto('madeira', junta([l]), m_madeira('#8a6238', '#c89c64'), False); objeto('cabo', junta([c, g]), m_madeira('#5c3c20', '#8a6238')); estudio_gente('#ff9a5a', '#c49cff')


def braco_k_(n, l): return list(braco_k(n, l))[2]


def crianca():
    """A criança do Reino da Escolha (Livro II, cap. 15), que pergunta: "Você é o monstro?" """
    V = cabeca_k(); a, b = braco_k_('estende', -1), braco_k_('estende', 1); mao_aberta(V, a, .92); mao_aberta(V, b, .92); f = ficha(CRIANCA, olho=(.405, 3.825, .222, .182, .026), iris=(.158, .186, .000, ('#1a100a', '#4e301c', '#b4805a')), branco='#fbfaf6', pupila='#0a0603', luz='#ffd8b0', cilio=.95, sombra=('#c08a78', .16), sobrancelha=([(.185, 4.135), (.35, 4.185), (.52, 4.180), (.665, 4.120)], [.009, .015, .012, .002], '#3c2414'), boca=dict(linha=[(-.05, 3.392), (0, 3.386), (.05, 3.392)], cor='#8a3c3a', labio=('#d8807a', .45)), faces=('#ec8f7c', .34), mais=[('bola', (x * l, z), (.010, .010), '#b8704c', .7, .003) for l in (-1, 1) for x, z in ((.24, 3.62), (.32, 3.58), (.40, 3.62), (.34, 3.66))])
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, .12, ('#e6c2a8', '#f8dcc8'), '#a87a64')); sai = sai_de(K.TC, K.TC[2]); T = []
    for l in (-1, 1):      # duas marias-chiquinhas
        o = np.array((1.00 * l, .02, 4.42)); T += [mecha([o, o + (.26 * l, -.02 + .10 * math.sin(k), .16), o + (.44 * l, .14 * math.sin(k), -.20), o + (.42 * l, .20 * math.sin(k), -.72), o + (.30 * l, .10 * math.sin(k), -1.05 - .12 * math.cos(k * 2))], [.08, .16, .18, .13, .01], .8, 9, 10, sai) for k in range(5)]
    objeto('cabelo', junta([touca(K, 4.52, -.52)] + curto(K, 108, semente=71, larg=.18, solto=.0) + franja(K, .15, 0, .150, 7, .03, 72, .30) + T), m_cab('#2a190e', '#4e301c', '#96663c', '#1a0f08')); objeto('fitas', junta([tubo([(1.00 * l + .13 * math.cos(q), .02 + .10 * math.sin(q) * .5, 4.44 + .16 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 17)], [.045, .045], 8, 2) for l in (-1, 1)]), m_simples('#c89a4a', .5)); objeto('vestido', junta([C.vestido(), manga_k(-1, 'estende', .3), manga_k(1, 'estende', .3)]), m_pano('#d8d0c0', '#f6f0e4', '#ffffff', '#c8bea8', '#988e7a')); objeto('avental', junta([C.camada(2.66, .5, -142, -38, .08)[0], C.camada(1.98, 1.80, -90, 270, .10)[0]]), m_pano('#6e5128', '#94723e', '#c8a468', '#6e5128', '#3e2e16')); estudio_gente('#ffd89a', '#c8b0ff')


def liora():
    """Liora (Livro II, caps. 32 a 41): "uma criança, a mesma da cidade, segurando o pequeno caderno". É a única que lembra do mundo anterior"""
    V = cabeca_k(); d = np.array((1.16, -.84, 2.44)); mao_fechada(V, d, (.30, -.26, 1), braco_k_('ergue', 1), .90); a = braco_k_('estende', -1); mao_aberta(V, a + (.10, 0, .06), .92); f = ficha(CRIANCA, iris=(.150, .176, .000, ('#1a100a', '#42281a', '#94684a')), branco='#f8f5f0', pupila='#080403', luz='#ffc890', cilio=1.0, sombra=('#8a5c54', .22), sobrancelha=([(.185, 4.095), (.35, 4.150), (.52, 4.150), (.665, 4.095)], [.011, .018, .014, .002], '#3c2214'), boca=dict(linha=[(-.085, 3.390), (-.04, 3.382), (0, 3.380), (.04, 3.382), (.085, 3.390)], cor='#7a3636', labio=('#c87a72', .5)), faces=('#e08c78', .22))
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, .12, ('#e8bc9c', '#f8d9c0'), '#a4705a')); objeto('cabelo', junta([touca(K, 4.50, -.52)] + cascata(K, 1.15, onda=.09, semente=81, solto=.16) + partido(K, 1.75, -.12, .98) + franja(K, .12, -.12, .140, 7, .05, 82, .10)), m_cab('#3a2614', '#684828', '#aa7c4a', '#24160a')); objeto('vestido', junta([C.vestido(), manga_k(-1, 'estende', .3), manga_k(1, 'ergue', .2)]), m_pano('#38486a', '#5c6e92', '#94a8cc', '#2c3a56', '#1c2438')); objeto('capa', junta([C.camada(2.98, 2.06, -74, 254, .15)[0], C.camada(3.12, 2.80, -80, 260, .15)[0]]), m_pano('#2c3a58', '#4a5c80', '#8094b8', '#2c3a58', '#161e30'))
    cp, fo = livro(a + np.array((.12, -.34, .24)), (-58, 0, 6), .66, .50, aberto=True); objeto('caderno', cp, m_pano('#6a4a2a', '#9a7446', '#d0a870', '#3c2814', '#2c1c0e')); objeto('folhas', fo, m_simples('#f6eed8', .8)); objeto('lapis', junta([tubo([d - np.array((.30, -.26, 1)) * .20, d + np.array((.30, -.26, 1)) * .62], [.040, .040], 8), espinho(tuple(d - np.array((.30, -.26, 1)) * .18), tuple(d - np.array((.30, -.26, 1)) * .32), .040)]), m_simples('#d84a3a', .45)); [bola_de_luz(np.array(c), (r,) * 3, m_luz(k, 6)) for c, r, k in [((-.98, -1.12, 2.86), .050, '#ffd27a'), ((-.72, -1.18, 3.02), .036, '#ff6a5a'), ((-1.20, -1.02, 3.10), .036, '#8a8cff')]]; estudio_gente('#8fb0ff', '#ffc88a')


def leitor():
    """O Primeiro Leitor (Livro II, cap. 21): "uma criança, muito pequena, vestida com roupas antigas, carregando um livro vazio. Seus olhos eram completamente brancos" """
    menino(); V = cabeca_k(); a, b = braco_k_('junta', -1) + (-.16, -.02, .02), braco_k_('junta', 1) + (.16, -.02, .02); mao_aberta(V, a, .90); mao_aberta(V, b, .90); f = ficha(CRIANCA, iris=(.150, .176, .000, ('#ffffff', '#ffffff', '#ffffff')), branco='#ffffff', pupila='#ffffff', luz='#ffffff', cilio=.85, pontas=(), sombra=('#6a5a5c', .34), sobrancelha=([(.185, 4.100), (.35, 4.130), (.52, 4.115), (.665, 4.050)], [.010, .018, .015, .002], '#4a3824'), boca=dict(linha=[(-.085, 3.386), (0, 3.384), (.085, 3.386)], cor='#7a4640', labio=('#b88478', .35)), faces=('#d0a090', .10))
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, 1.9, ('#dcd0c4', '#f2eae0'), '#968a7c')); objeto('cabelo', junta([touca(K, 4.52, -.52)] + curto(K, 106, semente=91, larg=.18, solto=.04) + franja(K, .10, -.12, .160, 7, .04, 92, .18)), m_cab('#1e1812', '#3c322a', '#746252', '#120e0a')); objeto('tunica', junta([C.vestido(), manga_k(-1, 'junta', .45, (.22, .21, .21, .27, .33)), manga_k(1, 'junta', .45, (.22, .21, .21, .27, .33))]), m_pano('#a09888', '#ccc4b4', '#f2ece0', '#8c8474', '#6c6456'))
    P1 = C.camada(3.02, .4, -58, 238, .13); objeto('manto', junta([P1[0], C.camada(3.14, 2.78, -90, 270, .13)[0]]), m_pano('#6a6254', '#948c7c', '#c8c0b0', '#6a6254', '#403a30')); objeto('ouro', junta([tubo([tuple(q) for q in P1[1][:, j][::8]], [.022, .022], 10, 4) for j in (0, -1)]), m_simples('#9c8a5c', .4, .8)); cp, fo = livro((0, -1.16, 2.42), (-52, 0, 0), .92, .72, aberto=True); objeto('capa', cp, m_pano('#241a30', '#48365c', '#7c6496', '#c79a3c', '#140e1c')); objeto('folhas', fo, m_simples('#fffaf0', .7, acende=('#fff4dc', .9))); estudio_gente('#fff0d0', '#b8a8ff', forca=.85)


def azul():
    """Azul (Livro II, caps. 39 e 40): "Era uma menina, pequena e assustada." O nome é a cor de que ela mais gosta. "Azul segurou a semente com as duas mãos, como se ela fosse quebrar" """
    V = cabeca_k(); a, b = braco_k_('junta', -1) + (.02, -.04, .06), braco_k_('junta', 1) + (-.02, -.04, .06); mao_aberta(V, a, .90); mao_aberta(V, b, .90); f = ficha(CRIANCA, olho=(.405, 3.830, .226, .192, .010), iris=(.166, .194, .000, ('#060c20', '#1a2c5c', '#5478c0')), branco='#fafcff', pupila='#050c20', luz='#a8e4ff', cilio=1.0, sombra=('#7a8cc0', .22), dobra='#8a90b0', sobrancelha=([(.170, 4.190), (.33, 4.180), (.50, 4.135), (.660, 4.055)], [.009, .015, .012, .002], '#4a7cc4'), boca=dict(linha=[(-.060, 3.376), (0, 3.388), (.060, 3.376)], cor='#6e3c50', labio=('#c08aa0', .45)), faces=('#e89ab0', .26))
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, .60, ('#e8d8dc', '#fbf0f0'), '#a08898')); objeto('cabelo', junta([touca(K, 4.50, -.52)] + cascata(K, 1.5, onda=.07, semente=101, solto=.22) + partido(K, 2.0, .06, .98) + franja(K, .12, .10, .145, 7, .06, 102, .08)), m_cab('#3c74bc', '#76b4fa', '#d6eeff', '#24508c')); objeto('vestido', junta([C.vestido(), manga_k(-1, 'junta', .40), manga_k(1, 'junta', .40)]), m_pano('#1a3060', '#30529a', '#6a94dc', '#1a3060', '#0e1c3a')); objeto('capa', junta([C.camada(2.98, 2.30, -70, 250, .13)[0], C.camada(1.98, 1.80, -90, 270, .10)[0]]), m_pano('#3a62a8', '#6a98dc', '#b8dcff', '#3a62a8', '#1c3868'))
    semente_((0, -1.12, 2.34), .150); [bola_de_luz(np.array(c), (r,) * 3, m_luz('#7ad4ff', 7)) for c, r in [((-.42, -1.1, 2.72), .034), ((.40, -1.12, 2.86), .042), ((.14, -1.15, 3.02), .026), ((1.45, -.4, 3.3), .034), ((-1.5, -.3, 3.7), .030)]]; estudio_gente('#6ac0ff', '#b0c4ff', forca=.85)


def habitante():
    """O habitante da cidade que não existia (Livro II, cap. 9): "Era pequena e parecia humana, mas tinha a pele completamente cinzenta e olhos dourados" """
    V = cabeca_k(.34); a = braco_k_('estende', 1); mao_aberta(V, a, .92); f = ficha(CRIANCA, olho=(.405, 3.835, .222, .164, .044), iris=(.140, .166, .000, ('#6a3c04', '#e8a018', '#fff0a0')), branco='#241f28', pupila='#0c0705', luz='#ffc83a', cilio=.7, pontas=(), sombra=('#3c3844', .45), dobra='#54505c', sobrancelha=([(.185, 4.080), (.35, 4.120), (.52, 4.120), (.665, 4.080)], [.004, .008, .006, .002], '#4c4854'), boca=dict(linha=[(-.120, 3.402), (-.05, 3.378), (0, 3.374), (.05, 3.378), (.120, 3.402)], cor='#2c2830', sombra='#5c5864', labio=('#5c5662', .3)), faces=('#7c7888', .05))
    objeto('pele', pele_k(V), rosto.m_rosto(f, 1.0, 1.1, ('#85838c', '#b0aeb6'), '#4e4c56')); P1 = C.camada(2.98, .4, -62, 242, .13); objeto('capuz', junta([capuz((0, .08, 4.04), (1.10, 1.12, 1.10), 62, .22, 2.84, .05, 1.0), P1[0]]), m_pano('#1c2430', '#364458', '#64788e', '#1c2430', '#0e131a')); objeto('tunica', junta([C.vestido(), manga_k(-1, 'junta', .45), manga_k(1, 'estende', .4)]), m_pano('#3c3a36', '#625e56', '#8c867a', '#242220', '#1c1a18')); objeto('ouro', junta([tubo([tuple(q) for q in P1[1][:, j][::8]], [.020, .020], 10, 4) for j in (0, -1)]), m_simples('#c89a44', .32, .9)); estudio_gente('#8fa8ff', '#ffcf6a', forca=.90)



# ---- armaduras: o Guardião, os reis e o Carcereiro
def peitoral(z0=3.50, z1=2.46, g=80, folga=.13, grossa=.055, peito=.09):
    Q = M.camada(z0, z1, -90 - g, -90 + g, folga)[1][:, ::2].copy(); Q[..., 1] -= peito * np.exp(-((np.abs(Q[..., 0]) - .30) / .26) ** 2 - ((Q[..., 2] - 3.08) / .26) ** 2); return placa(Q, grossa)


def ombreiras(x=.76, z=3.36, k=1.0, bico=(18, 20, 26)):
    L = []
    for l in (-1, 1): c = (x * l, .03, z); L += [casca(c, (.42 * k, .42 * k, .36 * k), 34, 94, -75, 75, bico[0], l, .20), casca(c, (.48 * k, .46 * k, .41 * k), 2, 62, -76, 76, bico[1], l, .24), casca(c, (.54 * k, .50 * k, .47 * k), -42, 28, -74, 74, bico[2], l, .34)]
    return L


def couraca(met, malha_, braco_d='ergue', braco_e='baixo', largo=1.18, x=.76, k=1.0, punho=None, saia=None):
    """tronco e braços de armadura: peito, gola, ombreiras, braçais, cinto e escarcelas"""
    L = [peitoral(), cano((0, .03, 3.44), (0, .05, 3.96), .46, .37, (0, -1, 0), .04, .20, 0, .92, 24, 64, .045)] + ombreiras(x, 3.36, k)
    for l, b in ((1, braco_d), (-1, braco_e)): o, c, p = braco(b, l, largo); e = c - o; e /= np.linalg.norm(e); g = p - c; g /= np.linalg.norm(g); fo = (l * .5, -.8, .1); L += [cano(o + (c - o) * .45, c - e * .04, .235 * largo, .225 * largo, fo, .03, .05, 0, 1, 20, 48, .035), cano(c + g * .10, p - g * .02, .245 * largo, .190 * largo, fo, .14, .06, .012, 1, 30, 56, .036), casca(c + np.array((.02 * l, -.03, .0)), (.27 * largo,) * 3, 10, 95, -70, 70, 22, l, .15)]
    r = lambda z: (M.rvx(z) + .16, M.rvy(z) + .16); L += [lamina(-90 + 26 * i, 2.44, 1.30 - .10 * (i % 2), r, 15.5, .42, .12, .038) for i in range(-3, 4)] + [cano((0, .03, 2.38), (0, .03, 2.60), float(M.rvx(2.4)) + .15, float(M.rvx(2.55)) + .14, (0, -1, 0), 0, 0, 0, .82, 14, 72, .05)]; objeto('metal', junta(L), met)
    objeto('malha', junta([M.vestido(), manga(braco_e, -1, (.22, .20, .19, .18, .18), .02, largo), manga(braco_d, 1, (.22, .20, .19, .17, .16), .02, largo)]), malha_)


def elmo(olhos=(), tipo='cavaleiro', extra=None, rocha=None, acende=('#ffc84a', 6), passo=.022, fundo_=.13, respiro=True, k=1.0, escuro=False):
    """elmo fechado de cavaleiro: testa em V, faces e queixo marcados, respiros. olhos = [(x, z, rx, rz, graus)], fendas com luz dentro"""
    E = Volume((-1.45, -1.85, 3.60), (1.45, 1.35, 6.6), passo)
    if tipo == 'mascara': E.bola((0, -.06, 4.82), (.70, .74, .84), 0); E.bola((0, -.26, 4.36), (.44, .50, .50), .18); E.tubo([(0, -.78, 5.05), (0, -.86, 4.72), (0, -.84, 4.40), (0, -.70, 4.06)], [.02, .055, .070, .05], .10, 12)
    else:
        E.bola((0, .0, 4.98), (.80 * k, .84, .86), 0); E.bola((0, -.16, 4.56), (.68 * k, .74, .56), .10); E.bola((0, -.46, 4.17), (.34 * k, .44, .27), .14); E.cone((0, .03, 4.2), (0, .05, 3.72), .40, .36, .10); E.tubo([(0, -.88, 4.92), (0, -.72, 5.42), (0, -.14, 5.84), (0, .50, 5.62)], [.045, .060, .070, .05], .05, 12)
        for l in (-1, 1): E.tubo([(.0, -.985, 4.80), (.34 * l * k, -.885, 4.93), (.70 * l * k, -.50, 5.10), (.84 * l * k, -.05, 5.16)], [.075, .085, .065, .03], .05, 12); E.tubo([(.78 * l * k, -.16, 4.84), (.70 * l * k, -.52, 4.42), (.34 * l * k, -.84, 4.10)], [.05, .075, .06], .07, 12)
        if respiro: [E.caixa((.105 * i, -1.0, 4.24 + .02 * abs(i)), (.020, .22, .125 - .02 * abs(i)), .012, .006, None, True) for i in (-2, -1, 0, 1, 2)]
    if extra: extra(E)
    fe = E.rocha(**rocha) if rocha else np.zeros(E.n, F)
    for x, z, rx, rz, g in olhos: E.bola((x, -.88, z), (rx, .34, rz), .015, tira=True, giro=np.array(Matrix.Rotation(math.radians(g), 3, 'Y')))
    v, f, at = E.malha({'fenda': fe}); at['borda'] = np.full(len(v), 9, F)
    for x, z, rx, rz, g in olhos: s = .70 if escuro else 1.0; bola_de_luz(np.array((x, -.88 + fundo_ + (.06 if escuro else .20), z)), (rx * 1.04, .12, rz * 1.05), m_simples('#030306', .9), (0, math.radians(g), 0)); bola_de_luz(np.array((x, -.88 + fundo_, z)), (rx * s, .12, rz * .92 * (s if escuro else 1)), m_luz(*acende), (0, math.radians(g), 0))
    return v, fora(v, f), at


def m_elmo(c0, c1, claro, rach='#0a0a0e', luz_=None, polido=.30, metal=.6):
    """metal liso; as fendas da pedra (atributo fenda) ficam escuras ou acesas"""
    m = Material('elmo'); n = m.barulho(5, 7, .62, .4); x = m.mistura(m.faixa(n, .3, .72), cor(c0), cor(c1)); x = m.mistura(m.faixa(m.quina(), .505, .57, 0, .6), x, cor(claro)); f = m.faixa(m.atributo('fenda'), .35, .75); x = m.mistura(f, x, cor(rach)); e = {'Base Color': x, 'Metallic': metal, 'Roughness': m.faixa(m.barulho(22, 6, .6), .3, .7, polido, polido + .16), 'Coat Weight': .3, 'Normal': m.relevo(m.barulho(30, 5, .6), .12, .01)}
    if luz_: e.update({'Emission Color': cor(luz_[0]), 'Emission Strength': m.conta('MULTIPLY', f, luz_[1])})
    return m.liga(m.no('BsdfPrincipled', e).outputs[0])


def luva(d, e, lado, met, nome='ergue', largo=1.18):
    V = Volume((-1.95, -1.65, 1.85), (1.95, 1.0, 4.2), PASSO * .8); mao_fechada(V, np.array(d, F), e, braco(nome, lado, largo)[2], 1.22); v, f, _ = V.malha(solta=.002); objeto('luva', (v, fora(v, f), {'fenda': np.zeros(len(v), F), 'borda': np.full(len(v), 9, F)}), met)


def capa(g=52, folga=.20, z0=3.72, z1=.3): return M.camada(z0, z1, -90 + g, 270 - g, folga)


def guardiao():
    """O Guardião Branco (Livro I, caps. 4 a 11): "uma figura alta, numa armadura branca rachada, com uma lança na mão e o rosto oculto por uma máscara"; "armadura branca, cajado, olhos dourados" """
    perfil('ele'); br = dict(tam=.80, placa=.0, fenda=.030, largura=.022, semente=7, torce=.22); objeto('mascara', elmo([(.29, 4.74, .175, .046, -13), (-.29, 4.74, .175, .046, 13)], 'mascara', rocha=br, acende=('#ffb52e', 4), fundo_=.20), m_elmo('#d8d2c2', '#f6f1e6', '#ffffff', '#1c1712', metal=.1)); met = m_metal('#cdc7b8', '#f4efe2', '#ffffff', '#c89a3a', .040, .26, .22); couraca(met, m_pano('#2a2c34', '#4a4e5a', '#70757f'), 'ergue', 'baixo'); e = (.03, -.05, 1); d = np.array((1.36, -.80, 3.02)); luva(d, e, 1, m_elmo('#cdc7b8', '#f4efe2', '#ffffff', metal=.2))
    au = m_simples('#d8a63e', .25, .95); L = [tubo([(0, -.79, 5.24), (0, -.895, 4.96), (0, -.945, 4.70), (0, -.930, 4.40), (0, -.78, 4.10)], [.014, .030, .032, .030, .014], 10), tubo([(-.56, -.52, 5.02), (-.30, -.775, 4.99), (0, -.900, 4.98), (.30, -.775, 4.99), (.56, -.52, 5.02)], [.012, .028, .034, .028, .012], 10)]; objeto('ouro', junta(L), au); a, b = lanca(d, e, 2.4, 2.60, 1.05, .19); objeto('haste', a, m_madeira('#8c867a', '#d8d2c4')); objeto('ponta', b, m_metal('#b8bcc6', '#eef1f6', '#ffffff', '#b8bcc6', .02, .16, .8), False)
    P1 = capa(); cz = capuz(desce=3.52, abre=60, bico=.26); objeto('capa', junta([P1[0], cz]), m_pano('#a8a294', '#e2dccd', '#ffffff', '#7c766a', '#5c574c')); estudio_gente('#8fc4ff', '#ffd48a', forca=.85)


def ultimorei():
    """O Último Rei (Livro II, caps. 2 e 3): "armadura branca, uma espada, quatro olhos"; "a espada branca parecia feita de luz solidificada, mas não havia luz nela. Havia ausência" """
    perfil('forte'); objeto('elmo', elmo([(.34, 4.775, .200, .066, -20), (-.34, 4.775, .200, .066, 20), (.25, 4.53, .145, .050, -16), (-.25, 4.53, .145, .050, 16)], acende=('#7cc8ff', 4), escuro=True), m_elmo('#d2d7e2', '#f8fafd', '#ffffff', polido=.18, metal=.2)); met = m_metal('#ccd2e0', '#f6f8fc', '#ffffff', '#7f98d4', .034, .16, .25); couraca(met, m_pano('#14161e', '#2c303c', '#565c6c'), 'ergue', 'baixo', 1.28, .90, 1.16, saia=1); L = []
    for g, h, r in ((0, 1.30, .13), (24, 1.05, .115), (-24, 1.05, .115), (48, .82, .10), (-48, .82, .10), (72, .58, .085), (-72, .58, .085)): a = math.radians(g); d = np.array((math.sin(a), 0, math.cos(a))); b = np.array((0, .02, 4.96)) + d * (.76, 0, .82); L.append(espinho(b, b + d * h * (.75, 0, 1) + (0, .10, .10), r, (0, 0, .03)))
    objeto('coroa', junta([(v, f, {'borda': np.full(len(v), 9, F)}) for v, f, _ in L]), met); e = (.10, -.10, 1); d = np.array((1.44, -.80, 3.02)); luva(d, e, 1, m_elmo('#ccd2e0', '#f6f8fc', '#ffffff', metal=.2), largo=1.28); l, c, g = espada(d, e, 2.75, .16, .045, .36, .34); objeto('lamina', l, m_simples('#ffffff', .2, 0, ('#eaf4ff', 1.9)), False); objeto('cabo', c, m_simples('#14161e', .5)); objeto('guarda', g, m_simples('#dfe6f6', .2, .9)); P1 = capa(56, .24); objeto('capa', P1[0], m_pano('#7d86a0', '#b8c0d6', '#ffffff', '#4a5268', '#3c4358')); estudio_gente('#a8c4ff', '#ffffff', forca=.78)


def paibranco():
    """O Pai de Armadura Branca (Livro II, cap. 19): "alto, coberto por uma armadura branca, o rosto oculto, o símbolo da Origem na testa. Na mão, uma lâmina negra" """
    perfil('forte'); vis = lambda E: [E.caixa((0, -.95, 4.70), (.47, .42, .040), .02, .01, None, True), E.caixa((0, -.98, 4.42), (.040, .40, .28), .02, .01, None, True)]; objeto('elmo', elmo((), extra=vis, respiro=False), m_elmo('#d6d0c2', '#f8f4ea', '#ffffff', polido=.22, metal=.15)); bola_de_luz(np.array((0, -.42, 4.62)), (.56, .10, .40), m_simples('#04050a', .9)); [bola_de_luz(np.array((.23 * l, -.66, 4.70)), (.085, .03, .024), m_luz('#ffbe2e', 3)) for l in (-1, 1)]; met = m_metal('#cfc9bb', '#f6f2e8', '#ffffff', '#c89a3a', .036, .22, .22); couraca(met, m_pano('#3a3834', '#5c5952', '#86827a'), 'ergue', 'baixo', 1.26, .90, 1.10)
    gl = m_luz('#5c78ff', 2.6); L = [tubo([(.15 * math.cos(q), -.880 + .16 * math.sin(q) * .5, 5.16 + .15 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 33)], [.020, .020], 8, 2)] + [espinho((.0, -.89, 5.16), (.0 + .27 * math.cos(q), -.86 + .16 * math.sin(q), 5.16 + .27 * math.sin(q)), .022) for q in np.linspace(np.pi / 2, np.pi * 2.5, 5)[:-1]]; objeto('simbolo', junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in L]), gl); bola_de_luz(np.array((0, -.90, 5.16)), (.048,) * 3, gl)
    e = (.16, -.10, 1); d = np.array((1.44, -.80, 3.02)); luva(d, e, 1, m_elmo('#cfc9bb', '#f6f2e8', '#ffffff', metal=.2), largo=1.26); l, c, g = espada(d, e, 2.7, .17, .05, .36, .36); objeto('lamina', l, m_metal('#050508', '#14141c', '#4a4a60', '#2a2a3c', .02, .12), False); objeto('cabo', c, m_simples('#2a2030', .5)); objeto('guarda', g, m_simples('#dcd6c8', .25, .7)); P1 = capa(54, .22); objeto('capa', P1[0], m_pano('#98938a', '#d2cdc2', '#ffffff', '#98938a', '#5c5850')); estudio_gente('#c0c8ff', '#ffdca0', forca=.82)


def primeirorei():
    """O Primeiro Rei (Livro II, caps. 6 e 7): "um cadáver muito antigo, numa armadura dourada, com uma espada atravessada no peito. (...) abriu os olhos, quatro olhos negros, e sorriu" """
    perfil('forte'); E = Volume((-1.3, -1.4, 3.55), (1.3, 1.2, 5.95), .022); E.bola((0, -.02, 4.98), (.74, .78, .74), 0); E.bola((0, -.30, 4.46), (.46, .50, .40), .14); E.bola((0, -.46, 4.10), (.26, .26, .13), .10); E.cone((0, .05, 4.2), (0, .05, 3.55), .24, .27, .10)
    for l in (-1, 1): E.bola((.42 * l, -.50, 4.56), (.17, .20, .10), .08); E.tubo([(.10 * l, -.78, 4.98), (.32 * l, -.74, 5.02), (.56 * l, -.56, 4.94)], [.05, .07, .05], .08); E.bola((.40 * l, -.60, 4.33), (.15, .22, .16), .08, tira=True); E.tubo([(.20 * l, -.20, 4.10), (.17 * l, -.16, 3.60)], [.04, .05], .05)
    ol = [(.29, 4.84, .150, .105), (-.29, 4.84, .150, .105), (.21, 4.585, .098, .066), (-.21, 4.585, .098, .066)]
    for x, z, rx, rz in ol: E.bola((x, -.80, z), (rx, .22, rz), .04, tira=True)
    E.bola((0, -.84, 4.42), (.055, .12, .075), .03, tira=True); E.tubo([(-.27, -.70, 4.24), (-.14, -.80, 4.185), (0, -.83, 4.175), (.14, -.80, 4.185), (.27, -.70, 4.24)], [.018, .036, .040, .036, .018], .015, 8, tira=True); E.D += .010 * E.ruido(.16, 4, 3) + .005 * E.ruido(.05, 9, 1); v, f, _ = E.malha(); objeto('cranio', (v, fora(v, f), {'comp': np.full(len(v), .55, F)}), m_osso('#6a5038', '#ecd6b0')); D = [espinho((x, -.785 + .10 * x * x * 4, 4.225 - abs(x) * -.16), (x, -.80 + .4 * x * x, 4.145 + abs(x) * .16), .024) for x in np.linspace(-.21, .21, 8)]; objeto('dentes', junta(D), m_osso('#a08a62', '#f2e4c4'))
    for x, z, rx, rz in ol: bola_de_luz(np.array((x, -.66, z)), (rx * .86, .10, rz * .86), m_simples('#020204', .04, 0, None, 1.0)); bola_de_luz(np.array((x - rx * .25, -.765, z + rz * .28)), (rx * .13,) * 3, m_luz('#ffd890', 7))
    met = m_metal('#5c3a0c', '#c08a2c', '#ffe29a', '#2c1a08', .034, .30, .92, '#140a02'); couraca(met, m_pano('#241410', '#46281e', '#6e4636'), 'baixo', 'baixo', 1.28, .90, 1.16); objeto('coroa', junta([coroa((0, .0, 5.30), (.80, .82), 9, .78, .085, .16, .075, 5, .12)]), m_simples('#d8a234', .28, .95)); objeto('pedras', junta([bolota((.80 * math.sin(a), -.82 * math.cos(a) - .06, 5.31), .062) for a in (-.70, 0, .70)]), m_cristal('#5a0410', '#ff3040', .7, .6, .3))
    e = np.array((.30, -.86, .62)); e /= np.linalg.norm(e); q = np.array((.18, -.72, 2.95)); l, c, g = espada(q + e * 1.30, -e, 1.05, .15, .05, .44, .42); objeto('lamina', l, m_metal('#6c7078', '#b4bac4', '#f0f4fa', '#8a8f98', .02), False); objeto('cabo', c, m_madeira('#241410', '#5c3426')); objeto('guarda', g, m_simples('#9aa0aa', .35, .9)); P1 = capa(56, .24); objeto('capa', P1[0], m_pano('#3c0c10', '#701c22', '#b04a44', '#3c0c10', '#1a0406')); [objeto('t%d' % k, raiz([(.18 + .05 * k, -.74 - .02 * k, 2.92 - .05 * k), (.10 + .10 * k, -.78, 2.5 - .1 * k), (.16 + .05 * k, -.80, 1.9 - .2 * k)], [.030, .022, .006], k, 3, .1), m_simples('#1c0406', .3)) for k in range(3)]; estudio_gente('#ff9a4a', '#b08cff', forca=.85)


def corrente(pts, r=.085, fio=.022, n=14):
    c = curva(pts, n); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); k = int(s[-1] / (r * 1.62)); L = []
    for i in range(k):
        q = np.array([np.interp((i + .5) / k * s[-1], s, c[:, j]) for j in range(3)]); e = np.array([np.interp(min(s[-1], (i + 1) / k * s[-1]), s, c[:, j]) for j in range(3)]) - q; e /= np.linalg.norm(e) + 1e-9; w = np.cross(e, (.3, 1, .2)); w /= np.linalg.norm(w); u = np.cross(e, w); w = w if i % 2 else u; L.append(tubo([tuple(q + e * r * 1.15 * math.cos(a) + w * r * .72 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)], [fio, fio], 7, 2))
    return L


def carcereiro():
    """O Carcereiro (Livro I, caps. 31 e 32): "uma criatura muito maior que as outras, coberta por uma espécie de armadura, com dois olhos vermelhos no rosto" """
    perfil('forte'); M.RX *= 1.10; M.RY *= 1.10; ex = lambda E: E.caixa((0, -.06, 4.66), (.78, .78, .74), .24, .12); objeto('elmo', elmo([(.31, 4.72, .175, .058, -16), (-.31, 4.72, .175, .058, 16)], 'cavaleiro', ex, dict(tam=.55, placa=.012, fenda=.030, largura=.030, semente=3), acende=('#ff1408', 3.2)), m_elmo('#16131a', '#37313c', '#7a7080', '#050406', polido=.40)); met = m_metal('#1a161e', '#3c3542', '#8c8092', '#6a1a16', .040, .38, .85); couraca(met, m_pano('#0e0a0e', '#241c22', '#463a42'), 'ergue', 'estende', 1.46, 1.06, 1.34); L = []
    for l in (-1, 1):
        for a, h in ((15, .70), (42, .85), (70, .62)): q = math.radians(a); d = np.array((math.sin(q) * l, -.05, math.cos(q))); b = np.array((1.06 * l, .03, 3.36)) + d * (.66, .5, .58); L.append(espinho(b, b + d * h, .115, (0, 0, .05)))
        for x, z, h in ((.30, 5.42, .62), (.62, 5.22, .50)): L.append(espinho((x * l, -.05, z), (x * 1.55 * l, .02, z + h), .125, (.05 * l, 0, 0)))
    objeto('espinhos', junta(L), m_osso('#141016', '#4c4250')); luva((1.62, -.86, 3.04), (.0, -.05, 1), 1, m_elmo('#16131a', '#37313c', '#7a7080'), 'ergue', 1.46); luva((-1.56, -.92, 2.62), (.10, -.9, .35), -1, m_elmo('#16131a', '#37313c', '#7a7080'), 'estende', 1.46); C1 = corrente([(1.62, -.86, 3.40), (1.64, -.90, 2.9), (1.50, -1.00, 2.2), (1.72, -.95, 1.5), (1.6, -.9, .8)], .115, .032) + corrente([(-1.15, -.62, 3.15), (-.5, -.98, 2.72), (.2, -1.02, 2.62), (.9, -.80, 2.92), (1.12, -.62, 3.2)], .105, .030) + corrente([(-1.30, -.66, 2.6), (-1.42, -.9, 2.0), (-1.30, -.9, 1.2), (-1.35, -.9, .7)], .115, .032); objeto('correntes', junta(C1), m_metal('#2c2a30', '#6c6870', '#b8b4bc', '#2c2a30', .0, .35, .95)); objeto('marca', junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in [espinho((0, -.98, 2.95), (s * .34, -.93, 3.34), .040) for s in (-1, 1)] + [espinho((0, -.98, 2.98), (0, -.98, 2.56), .040)]]), m_luz('#ff1c10', 2.4)); estudio_gente('#ff3a2a', '#a04cff', forca=.95)


# ---- as criaturas
def arauto():
    """O Arauto (Livro I, cap. 6): "enorme, com quatro braços e o corpo coberto por placas negras de cristal. No peito trazia uma marca: dois espinhos atravessados por uma linha vertical" """
    V = Volume((-2.75, -1.75, .3), (2.75, 1.4, 6.2), .040); V.bola((0, .08, 3.12), (1.05, .68, .88), 0); V.bola((0, .02, 2.05), (.74, .54, .90), .30); V.cone((0, .0, 3.8), (0, -.10, 4.4), .34, .26, .15); V.bola((0, -.14, 4.78), (.56, .60, .66), .12); V.bola((0, -.36, 4.40), (.36, .38, .26), .14); [V.tubo([(.02 * l, -.76, 4.84), (.24 * l, -.72, 4.96), (.50 * l, -.40, 5.10)], [.09, .11, .06], .06) for l in (-1, 1)]; [V.tubo([(.50 * l, -.30, 4.62), (.40 * l, -.62, 4.30), (.16 * l, -.80, 4.10)], [.06, .10, .02], .06) for l in (-1, 1)]
    for l in (-1, 1):
        V.bola((1.00 * l, .05, 3.62), (.46, .42, .38), .18); V.tubo([(1.05 * l, .05, 3.62), (1.72 * l, .08, 3.42), (2.02 * l, -.40, 3.95), (1.98 * l, -.72, 4.42)], [.28, .24, .20, .16], .10); V.tubo([(.86 * l, .02, 2.72), (1.46 * l, .02, 2.18), (1.52 * l, -.62, 2.06), (1.20 * l, -1.02, 2.30)], [.26, .22, .18, .14], .10)
        for c, k in (((1.98 * l, -.76, 4.48), 1), ((1.16 * l, -1.06, 2.34), -1)):
            V.bola(c, (.17, .15, .18), .06)
            for j in range(4): a = (-.5 + .33 * j); d = np.array((math.sin(a) * l * (1 if k > 0 else -.9), -.35, math.cos(a) * .85 if k > 0 else .35 + .3 * math.cos(a))); d /= np.linalg.norm(d); q = np.array(c, F); V.tubo([q + d * .10, q + d * .34 + (0, -.05, .03), q + d * .56 + (0, .03, -.04)], [.062, .052, .008], .03, 5)
    V.D += .02 * V.ruido(.30, 2, 2); v, f, _ = V.malha(); vf = v; objeto('corpo', (v, fora(v, f), {'comp': np.zeros(len(v), F)}), m_pele('#08060c', '#1a1424', '#3c3050', '#ff2030', 0)); rs = np.random.RandomState(5); from scipy.spatial import cKDTree as KD
    c0 = np.array((0, .3, 3.0)); esc = []; pts = []; cand = v[rs.permutation(len(v))]; ex = lambda z: (.0, .35, z)
    for p in cand:
        if len(esc) > 230: break
        if p[1] > .55 or p[2] < .9 or (abs(p[0]) < .30 and 2.62 < p[2] < 3.66 and p[1] < 0) or (p[2] > 4.35 and abs(p[0]) < .62 and p[1] < -.42) or (np.linalg.norm(p - (1.98, -.8, 4.6)) < .34) or (np.linalg.norm(p - (-1.98, -.8, 4.6)) < .34): continue
        if pts and np.min(np.linalg.norm(np.array(pts) - p, axis=1)) < .155: continue
        pts.append(p); eixo = np.array((np.sign(p[0]) * min(abs(p[0]), 1.0) * .8, .10, p[2])) if abs(p[0]) > .9 else np.array((0, .10, p[2])); n = p - eixo; n /= np.linalg.norm(n) + 1e-6; t_ = np.array((np.sign(p[0]) * .35, 0, .9)) if p[2] > 2.5 else np.array((np.sign(p[0]) * .3, 0, -.8)); d = n * .55 + t_ * .75; d /= np.linalg.norm(d); h = rs.uniform(.26, .46) * (1.25 if abs(p[0]) > .8 and p[2] > 3.5 else 1); esc.append(cristal(p - n * .06 - d * .05, p + d * h + n * .05, rs.uniform(.085, .135), 5, rs.randint(999), .6, .6))
    objeto('placas', junta(esc), m_cristal('#030206', '#2a1c44', .06, .35, .02, .2), False); L = [espinho((x * l, -.02, 5.22), (x * 1.9 * l + .04, .02 + y, z), r) for l in (-1, 1) for x, z, r, y in ((.12, 6.05, .10, 0), (.32, 5.88, .095, .05), (.48, 5.62, .085, .12))]; objeto('chifres', junta(L), m_osso('#1c1028', '#5c3c80')); mk = [tubo([(0, -.665, 2.62), (0, -.72, 3.1), (0, -.62, 3.72)], [.010, .042, .010], 8)] + [espinho((-.34 * s, -.66, 2.86), (.36 * s, -.70, 3.46), .062, (0, -.05, 0)) for s in (-1, 1)]; objeto('marca', junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in mk]), m_luz('#ff1424', 2.8))
    for l in (-1, 1): bola_de_luz(np.array((.22 * l, -.70, 4.80)), (.165, .06, .042), m_luz('#ff1424', 3.4), (0, math.radians(20 * l), 0))
    estudio_gente('#ff4a5a', '#8a5cff', '#e8e0ff', '#5c5474', forca=1.1)


def rodar(g, c=(0, 0)):
    R = Matrix.Translation((c[0], c[1], 0)) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Translation((-c[0], -c[1], 0))
    for o in bpy.data.objects:
        if o.type == 'MESH': o.matrix_world = R @ o.matrix_world


def serpente():
    """A Serpente (Livro I, cap. 27): "um corpo de serpente gigantesco, com a cabeça coberta de cristais" """
    V = Volume((-1.9, -2.1, .2), (2.4, 1.9, 6.0), .036); c = [(1.75, .6, .2), (1.55, .75, 1.3), (.55, .95, 2.35), (-.35, .70, 3.2), (-.25, .15, 3.95), (.0, -.30, 4.32)]; V.tubo(c, [.78, .80, .74, .62, .52, .50], .12, 18); V.bola((0, -.55, 4.50), (.80, .92, .52), .20); V.bola((0, -1.22, 4.34), (.50, .56, .30), .22); V.bola((0, -.95, 4.05), (.56, .78, .20), .10)
    for l in (-1, 1): V.tubo([(.62 * l, -.30, 4.78), (.58 * l, -.80, 4.82), (.34 * l, -1.26, 4.62)], [.10, .15, .08], .12); V.bola((.17 * l, -1.70, 4.46), (.045, .08, .035), .02, tira=True); V.bola((.56 * l, -1.00, 4.62), (.17, .15, .10), .03, tira=True)
    V.tubo([(-.66, -.42, 4.16), (-.52, -1.22, 4.10), (0, -1.74, 4.18), (.52, -1.22, 4.10), (.66, -.42, 4.16)], [.02, .042, .046, .042, .02], .02, 10, tira=True); es = V.rocha(.20, .018, .035, .030, 6, .30, .02); v, f, at = V.malha({'fenda': es}); m = Material('escama'); n = m.barulho(2.4, 5, .6); x = m.mistura(m.faixa(n, .3, .7), cor('#08262c'), cor('#1c6a6c')); x = m.mistura(m.faixa(m.quina(), .505, .57, 0, .7), x, cor('#8ae8d4')); x = m.mistura(m.faixa(m.atributo('fenda'), .3, .8), x, cor('#02080c')); objeto('corpo', (v, fora(v, f), at), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .30, 'Coat Weight': .6, 'Coat Roughness': .12, 'Metallic': .15}).outputs[0]))
    rs = np.random.RandomState(8); L = []
    for i in range(46):
        a, b = rs.uniform(-1.0, 1.0), rs.uniform(0, 1); y = -.95 + 1.25 * b; s = math.sin(a * 1.25); q = np.array((s * .70 * (1 - .20 * b), y, 4.72 + .22 * math.cos(a * 1.4) - .10 * b)); d = np.array((s * .85, .55 * b + .10, 1.0 - .35 * abs(s))); d /= np.linalg.norm(d); h = rs.uniform(.30, .62) * (1.55 - abs(a) * .7) * (.65 + .6 * b); L.append(cristal(q - d * .10, q + d * h, rs.uniform(.055, .115), 6, rs.randint(999)))
    objeto('cristais', junta(L), m_cristal('#1478a8', '#b4fcff', 1.0, .7, .35), False); [(bola_de_luz(np.array((.545 * l, -1.02, 4.62)), (.125, .10, .088), m_luz('#ffd24a', 5)), bola_de_luz(np.array((.575 * l, -1.105, 4.62)), (.022, .030, .074), m_simples('#050302', .1))) for l in (-1, 1)]; pr = [espinho((.30 * l, -1.56, 4.20), (.27 * l, -1.60, 3.88), .045) for l in (-1, 1)]; objeto('presas', junta(pr), m_osso('#a8b4a8', '#f4faf0')); rodar(-34, (0, -.3)); estudio_gente('#5affe0', '#6a9cff', forca=1.0)


def asas():
    """O Rei das Asas (Livro II, cap. 4): "uma terceira com asas negras"; quando ele as abre, "todos os soldados sentiram medo da morte" """
    perfil('ele'); rs = np.random.RandomState(4)
    def penas(l, p0, p1, p2, qt, comp, larg, a0, a1, y): 
        c = curva([p0, p1, p2], 30); L = []
        for i in range(qt): k = i / (qt - 1); b = c[int(k * (len(c) - 1))] * np.array((l, 1, 1)); g = math.radians(np.interp(k, [0, 1], [a0, a1])); d = np.array((l * math.cos(g), .05, math.sin(g))); h = comp * np.interp(k, [0, .35, .75, 1], [.62, .85, 1.0, .92]) * rs.uniform(.94, 1.06); w = np.cross(d, (0, 1, 0)); w /= np.linalg.norm(w); t = np.linspace(0, 1, 16); e = np.interp(t, [0, .15, .55, .86, 1], [.35, .85, 1, .70, .02]) * larg; s = np.linspace(-1, 1, 5); P = np.array([[b + d * h * a + np.array((0, y + .03 * (i % 2), -.16 * a * a * h * .4)) + w * r * q * (1 - .15 * abs(q)) + np.array((0, -.035 * (1 - q * q), 0)) for q in s] for a, r in zip(t, e)], F); v, f, at = pano(np.concatenate([P, P[::-1] + np.array((0, .02, 0), F)])); at['comp'] = np.concatenate([np.repeat(t, 5), np.repeat(t[::-1], 5)]).astype(F); L.append((v, f, at))
        return L
    L = []
    for l in (-1, 1): L += penas(l, (.30, .62, 3.30), (1.10, .75, 4.60), (1.92, .72, 5.55), 19, 1.62, .170, -76, 62, .16) + penas(l, (.30, .58, 3.32), (1.05, .70, 4.56), (1.84, .68, 5.46), 17, 1.02, .155, -68, 66, .06) + penas(l, (.30, .54, 3.36), (1.00, .64, 4.54), (1.78, .62, 5.40), 15, .58, .135, -58, 72, -.04); L.append(tubo([(.25 * l, .55, 3.25), (1.05 * l, .64, 4.54), (1.82 * l, .62, 5.42), (1.98 * l, .60, 5.74)], [.12, .13, .10, .03], 14)); L[-1][2]['comp'][:] = .1
    m = Material('pena'); n = m.barulho(9, 5, .6); x = m.mistura(m.faixa(m.conta('ADD', m.atributo('comp'), m.conta('MULTIPLY', n, .25)), .35, 1.15), cor('#0b0912'), cor('#241c3c')); x = m.mistura(m.faixa(m.quina(), .505, .56, 0, .8), x, cor('#7c6cb4')); objeto('asas', junta(L), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .38, 'Coat Weight': .35, 'Sheen Weight': .3}).outputs[0]))
    objeto('elmo', elmo([(.36, 4.76, .165, .050, -24), (-.36, 4.76, .165, .050, 24)], 'cavaleiro', lambda E: [E.cone((0, -.78, 4.64), (0, -1.30, 4.30), .235, .10, .10), E.cone((0, -1.28, 4.32), (0, -1.56, 3.92), .11, .012, .06)], acende=('#efeaff', 6), respiro=False), m_elmo('#100e18', '#2c2840', '#8c80c0', polido=.24)); met = m_metal('#12101c', '#2e2944', '#9488c8', '#6a5ca8', .034, .24, .8); couraca(met, m_pano('#08070c', '#1a1726', '#3c3654'), 'ergue', 'baixo'); cr = [mecha([(.0 + .62 * math.sin(a), -.10 - .30 * math.cos(a), 5.34), (.0 + .86 * math.sin(a), .0, 5.80), (.0 + (1.05) * math.sin(a), .10, 6.05 + .55 * math.cos(a * 1.1))], [.07, .12, .01], .3, 8, 8) for a in np.linspace(-1.25, 1.25, 9)]; objeto('crista', junta(cr), m_simples('#1c172c', .4, 0, None, .4))
    e = (.12, -.10, 1); d = np.array((1.36, -.80, 3.02)); luva(d, e, 1, m_elmo('#100e18', '#2c2840', '#8c80c0')); l, c, g = espada(d, e, 2.4, .12, .04, .34, .30); objeto('lamina', l, m_metal('#8c90a4', '#ccd0e0', '#ffffff', '#8c90a4', .02, .14), False); objeto('cabo', c, m_simples('#1a1626', .5)); objeto('guarda', g, m_simples('#7c70b0', .3, .9)); estudio_gente('#a48cff', '#8cb0ff', '#f0ecff', '#6c6490', forca=1.15)


def antigo():
    """O Primeiro dos Antigos (Livro II, cap. 14): "Não possuía rosto, apenas uma superfície lisa e negra atravessada por pequenas fissuras de luz" """
    V = Volume((-2.5, -1.6, .3), (2.5, 1.3, 6.5), .028); V.bola((0, -.05, 5.12), (.66, .70, 1.04), 0); V.bola((0, -.20, 4.56), (.40, .46, .46), .24); V.cone((0, .05, 4.4), (0, .08, 3.6), .27, .44, .22); V.bola((0, .10, 3.18), (1.16, .58, .62), .40); V.cone((0, .06, 2.9), (0, .05, .2), .74, .62, .35)
    for l in (-1, 1): V.bola((1.18 * l, .08, 3.42), (.40, .38, .36), .26); V.tubo([(1.24 * l, .08, 3.36), (1.60 * l, .06, 2.60), (1.30 * l, -.60, 2.20), (.62 * l, -.98, 2.52)], [.30, .23, .18, .13], .12); [V.tubo([(.64 * l, -.98, 2.52), (.44 * l, -1.06, 2.62 + .10 * j), (.24 * l, -1.04, 2.70 + .19 * j)], [.075, .060, .012], .04, 6) for j in (-1, 0, 1)]
    fe = V.rocha(1.05, 0, .008, .095, 33, .26, .30); v, f, at = V.malha({'fenda': fe}); m = Material('noite'); q = m.atributo('fenda'); m2 = m.no('BsdfPrincipled', {'Base Color': cor('#07070b'), 'Roughness': .12, 'Coat Weight': .6, 'Coat Roughness': .05, 'Emission Color': m.mistura(m.faixa(q, .66, .92), cor('#5a78ff'), cor('#ffffff')), 'Emission Strength': m.faixa(q, .58, .88, 0, 6)}); objeto('corpo', (v, fora(v, f), at), m.liga(m2.outputs[0])); objeto('aro', junta([tubo([(1.50 * math.cos(q), .55, 5.05 + 1.50 * math.sin(q)) for q in np.linspace(a, b, 40)], [.004, .024, .024, .004], 8, 2) for a, b in ((.35, 2.79), (3.5, 4.5), (4.95, 5.9))]), m_luz('#dfe8ff', 5)); bola_de_luz(np.array((0, -1.12, 3.02)), (.13,) * 3, m_luz('#ffffff', 7)); rs = np.random.RandomState(2); [bola_de_luz(np.array((rs.uniform(-2.2, 2.2), .3, rs.uniform(2.6, 6.3))), (rs.uniform(.012, .030),) * 3, m_luz('#ffffff', 8)) for _ in range(16)]; estudio_gente('#8ca4ff', '#d8c8ff', '#f0f2ff', '#5c6084', forca=1.0)


def inimigo():
    """O Último Inimigo (Livro II, cap. 39): "O que sobra quando uma história perde todos os personagens." Uma criatura sem rosto, que depois ganha olhos, boca e o nome Azul"""
    V = cabeca_k(); V.D = np.minimum(V.D, 9); a, b = braco_k_('estende', -1), braco_k_('estende', 1); mao_aberta(V, a, .92); mao_aberta(V, b, .92); v, f, _ = V.malha(solta=.002); m = Material('vazio'); n = m.barulho(3, 6, .6); x = m.mistura(m.faixa(n, .3, .7), cor('#a8b4d0'), cor('#e6edf9')); x = m.mistura(m.faixa(m.quina(), .40, .49, .7, 0), x, cor('#5c6a90')); ma = m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .34, 'Coat Weight': .4, 'Subsurface Weight': .3, 'Subsurface Radius': (.3, .5, .9), 'Subsurface Scale': .12}).outputs[0]); objeto('corpo', (v, fora(v, f), {'comp': np.zeros(len(v), F)}), ma)
    c = C.CAB; objeto('risco', junta([tubo([(x, c[1] - C.RCAB[1] * math.sqrt(max(.05, 1 - (x / .98) ** 2 - ((z - c[2]) / 1.0) ** 2)) - .055, z) for x, z in ((-.30, 3.56), (-.15, 3.535), (0, 3.53), (.15, 3.535), (.30, 3.56))], [.004, .010, .004], 8)]), m_simples('#6c7aa0', .5)); P1 = C.camada(3.02, .4, -58, 238, .13); objeto('manto', junta([capuz((0, .08, 4.04), (1.10, 1.12, 1.10), 66, .10, 2.84, .05, 1.0), P1[0]]), m_pano('#8c9cc4', '#c8d4ee', '#ffffff', '#5a6a98', '#4a5880')); objeto('tunica', junta([C.vestido(), manga_k(-1, 'estende', .45), manga_k(1, 'estende', .45)]), m_pano('#a4b0ce', '#dbe4f6', '#ffffff', '#7484b0', '#5c6a94')); rs = np.random.RandomState(6)
    objeto('cacos', junta([cristal(q, q + np.array((rs.uniform(-.1, .1), 0, rs.uniform(.12, .26))), rs.uniform(.03, .07), 4, k) for k, q in enumerate(np.stack([rs.choice([-1, 1], 26) * rs.uniform(1.0, 1.9, 26), rs.uniform(-.6, .3, 26), rs.uniform(1.7, 5.3, 26)], 1))]), m_cristal('#6c8ad8', '#eaf4ff', 1.4, .7, .5), False); estudio_gente('#8cb8ff', '#c0d0ff', '#f2f6ff', forca=.70)


def m_lua():
    m = Material('lua'); n = m.barulho(4.5, 6, .62, .5); x = m.mistura(m.faixa(n, .32, .70), cor('#2c2c32'), cor('#7c7c86')); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .9, 'Normal': m.relevo(n, .4, .02)}).outputs[0])


def silencio():
    """O Primeiro Silêncio (Livro II, caps. 24 e 37): "Era impossível definir sua forma: às vezes parecia um homem, às vezes uma criatura". Um manto de noite e, no lugar do rosto, a lua cinzenta do RPG num eclipse"""
    perfil('forte'); rs = np.random.RandomState(13); P1 = M.camada(3.74, .3, -74, 254, .30); cz = capuz((0, .02, 4.94), (1.16, 1.16, 1.26), 60, .42, 3.40, .06, 1.24); L = []
    for k in range(34):      # o manto se desfaz em línguas de fumaça
        l = -1 if k % 2 else 1; h = rs.uniform(1.2, 3.7); r = float(M.rvx(h)) + .34; a = rs.uniform(-.35, 1.0); b = np.array((l * r * math.cos(a) * .96, r * math.sin(a) * .7 + .1, h)); s = rs.uniform(.45, 1.05); w = rs.uniform(-.25, .25); L.append(mecha([b - np.array((.20 * l, 0, .05)), b + np.array((.16 * l * s, w * .3, .22 * s)), b + np.array((.42 * l * s, w * .6, .62 * s)), b + np.array((.34 * l * s, w, 1.15 * s)), b + np.array((.62 * l * s, w, 1.60 * s))], [.13, .20, .16, .09, .004], .7, 9, 9, lambda p: np.array((p[0], p[1] - .6, .1), F)))
    m = Material('noite'); n = m.barulho(3.2, 6, .6); x = m.mistura(m.faixa(n, .3, .75), cor('#040406'), cor('#111116')); x = m.mistura(m.faixa(m.quina(), .505, .56, 0, .7), x, cor('#44444e')); objeto('manto', junta([P1[0], cz, M.vestido(), manga('junta', -1, (.27, .26, .26, .36, .52), .9, 1.25), manga('junta', 1, (.27, .26, .26, .36, .52), .9, 1.25)] + L), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .7, 'Sheen Weight': .5, 'Sheen Tint': cor('#a0a0b0')}).outputs[0]))
    c = np.array((0, -.52, 4.80)); objeto('fundo', bolota((0, .02, 4.80), .98, (1, .7, 1.08)), m_simples('#010103', .9)); objeto('coroa', junta([tubo([(c[0] + .60 * math.cos(q), c[1] - .10, c[2] + .60 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 61)], [.026, .026], 8, 2)]), m_luz('#f0f3ff', 7)); bola_de_luz(c + (0, -.02, 0), (.575, .14, .575), m_lua()); [bola_de_luz(c + (.21 * l, -.165, .03), (.100, .02, .030), m_luz('#ffffff', 8), (0, math.radians(-14 * l), 0)) for l in (-1, 1)]; [bola_de_luz(c + (.60 * math.cos(q), -.12, .60 * math.sin(q)), (r,) * 3, m_luz('#ffffff', 10)) for q, r in ((.75, .070),)]; estudio_gente('#b8bcd0', '#dcdce8', '#f0f0f6', '#54545e', forca=1.0)


# ---- as outras versões dos irmãos
def frente_de(v, x, z, r=.07): k = (np.abs(v[:, 0] - x) < r) & (np.abs(v[:, 2] - z) < r); return float(v[k, 1].min()) if k.any() else -1.0
def cicatriz(v, pts, r=.026): c = curva([(x, 0, z) for x, z in pts], 7); return tubo([(p[0], frente_de(v, p[0], p[2]) - .004, p[2]) for p in c], [r * .2, r, r * .8, r * .2], 7, 2)
def gema_olho(l, g=-27):
    a, b = np.linspace(0, np.pi, 15), np.linspace(0, 2 * np.pi, 28, endpoint=False); return a, b


def bicho_armado(v, met, k=1.0, espinhos=True):
    """a mesma armadura serve ao Kravenox e ao Thornox, que têm o corpo igual: peito, ombreiras e braçais"""
    a = np.radians(np.linspace(-90 - 76, -90 + 76, 90)); L = []
    for z0, z1, f0, bico in ((1.98, 1.36, .00, .16), (2.44, 1.84, .03, .13), (3.00, 2.22, .06, .18)):      # três placas, a de cima por fora
        z = np.linspace(z0, z1, 26); R = np.interp(-z, [-3.0, -2.6, -2.1, -1.36], [.92, 1.14, 1.27, 1.14]) + f0; k_ = np.linspace(0, 1, 26); P = np.stack([np.stack([np.cos(a) * r, np.sin(a) * r * .87 + .02 - .05 * np.exp(-(np.cos(a) / .10) ** 2) - (.07 * np.exp(-((np.abs(np.cos(a)) - .42) / .22) ** 2) * math.sin(math.pi * min(1, q * 1.2)) if z0 > 2.9 else 0), h - bico * q * np.clip(1 - np.abs(np.cos(a)) / .55, 0, 1)], 1) for r, h, q in zip(R, z, k_)]).astype(F); L.append(placa(P, .06))
    for l in (-1, 1): c = (1.36 * l, .02, 2.92); L += [casca(c, (.52, .52, .44), 30, 100, -76, 76, 18, l, .15, grossa=.055), casca(c, (.60, .58, .52), -6, 60, -78, 78, 22, l, .20, grossa=.055), casca(c, (.68, .64, .60), -52, 26, -76, 76, 28, l, .30, grossa=.06), cano((1.80 * l, -.06, 2.12), (1.94 * l, -.20, 1.62), .43, .39, (.3 * l, -1, 0), .16, .05, .02, 1, 24, 56, .05)]
    e = []
    if espinhos:
        for l in (-1, 1): e += [espinho((x * l, y, z), (a * l, y + .05, b), r) for x, y, z, a, b, r in ((1.50, -.02, 3.44, 1.72, 4.05, .13), (1.80, -.02, 3.26, 2.22, 3.72, .125), (1.98, -.02, 2.98, 2.52, 3.20, .115))]
    objeto('armadura', junta(L), met); return e


def capa_de_bicho(folga=0.0, rasga=.18, sem=1):
    rs = np.random.RandomState(sem); a, z = np.radians(np.linspace(-14, 194, 120)), np.linspace(3.35, .2, 60); cor_ = [rs.uniform(0, 1) for _ in range(20)]; P = np.zeros((60, 120, 3), F)
    for i, h in enumerate(z): k = i / 59; r = np.interp(k, [0, .15, 1], [1.10, 1.45, 2.05]) + folga; do = 1 + (.02 + .05 * k) * np.sin(a * 9 + 1) + .02 * k * np.sin(a * 21); P[i] = np.stack([np.cos(a) * r * do, np.sin(a) * r * .72 * do + .22 + .25 * k, h + k * rasga * np.sin(a * 13 + 2) * np.sin(a * 31)], 1)
    v, f, at = pano(np.concatenate([P, P[::-1] * np.array((.97, .97, 1), F)])); at['comp'] = np.concatenate([np.repeat(np.linspace(0, 1, 60), 120), np.repeat(np.linspace(1, 0, 60), 120)]).astype(F); return v, f, at


def corpo_kx():
    import importlib.util as U; s = U.spec_from_file_location('kravenox3d', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kravenox3d.py')); k = U.module_from_spec(s); s.loader.exec_module(k); f = '/tmp/kx3d-corpo-0.035.npz'
    if not os.path.exists(f): ps = k.esculpe(.035); d = {}; [d.update({n + '_v': v, n + '_f': fa, n + '_c': at.get('comp', np.zeros(len(v)))}) for n, (v, fa, at) in ps]; np.savez_compressed(f + '.%d.npz' % os.getpid(), **d); os.replace(f + '.%d.npz' % os.getpid(), f)
    d = np.load(f); return {n: (d[n + '_v'], d[n + '_f'], {'comp': d[n + '_c']}) for n in ('corpo', 'dentes', 'espinhos', 'olhos')}


CORTES = [[(-1.02, 4.62), (-.80, 4.30), (-.72, 3.84), (-.80, 3.52)], [(.30, 4.98), (.44, 4.60), (.40, 4.34)], [(.98, 3.94), (.80, 3.66), (.86, 3.36)], [(-.30, 4.86), (-.10, 4.60), (-.14, 4.40)], [(-1.16, 4.10), (-.98, 3.98)]]
def kx(c, olho, esp, met, capa_c, coroa_=None, corte='#a89a9c', brasa=None, forca=1.0, contra=('#ff5a28', '#7c50ff')):
    """o Kravenox de outro tempo: corpo, cicatrizes, armadura, capa e coroa"""
    ps = corpo_kx(); v = ps['corpo'][0]; m = Material('pele'); n1, n2 = m.barulho(3.2, 7, .62, .4), m.barulho(26, 8, .7); x = m.mistura(m.faixa(n1, .3, .72), cor(c[0]), cor(c[1])); x = m.mistura(m.faixa(m.quina(), .505, .57), x, cor(c[2])); x = m.mistura(m.faixa(m.quina(), .40, .485, .8, 0), x, cor('#050406')); objeto('corpo', ps['corpo'], m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': m.faixa(n2, .3, .7, .46, .68), 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80, 4, .6), .4)), .30, .012)}).outputs[0]))
    objeto('dentes', ps['dentes'], m_osso('#5c5450', '#b8aea0')); objeto('olhos', ps['olhos'], olho); objeto('cortes', junta([cicatriz(v, q) for q in CORTES]), m_simples(corte, .5) if not brasa else m_luz(brasa, 1.5)); L = bicho_armado(v, met); objeto('espinhos', junta([(q[0], q[1], {'comp': np.asarray(q[2]['comp'], F)}) for q in [ps['espinhos']] + L]), esp); objeto('capa', capa_de_bicho(), capa_c)
    if coroa_: objeto('coroa', *coroa_)
    luz('AREA', (-3.0, -7.4, 9.4), (0, .3, 3.2), 2100 * forca, '#fff6f0', 4.5); luz('AREA', (2.8, -8.0, 3.0), (0, .3, 3.2), 520 * forca, '#efe8ff', 5.0); luz('AREA', (-5.6, 6.2, 5.0), (0, .3, 3.2), 2500, contra[0], 1.6); luz('AREA', (5.6, 6.2, 5.4), (0, .3, 3.2), 2700, contra[1], 1.6); w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#3c3844'); fu.inputs[1].default_value = .38


def m_osso_(a, b): return m_osso(a, b)
def kfuturo():
    """O Kravenox do futuro (Livro I, caps. 19 a 22): "muito mais velho, muito mais ferido, vestindo uma armadura que ele nunca tinha visto"; "de armadura negra, com os mesmos espinhos de Kravenox. Mas seus olhos eram brancos" """
    kx(('#17161b', '#35323b', '#6c6772'), m_luz('#ffffff', 3.2), m_osso('#4a484e', '#b8b6be'), m_metal('#1c1a22', '#46414e', '#a89eb0', '#5a1c18', .050, .32, .85), m_pano('#2a0c0e', '#54181a', '#8c3c34', '#1a0708', '#140506'))


def reiespinhos():
    """O Rei dos Espinhos (Livro I, caps. 32 e 33): "alta, de armadura negra, com uma coroa de espinhos na cabeça"; "o rosto de Kravenox, muito mais velho, coberto de cicatrizes, com olhos vermelhos" """
    rs = np.random.RandomState(3); L = []
    for k in range(3): a = np.linspace(0, 2 * np.pi, 41); x_ = tubo([((1.20 + .05 * math.sin(q * 5 + k * 2.1)) * math.cos(q), (1.08 + .05 * math.sin(q * 5 + k * 2.1)) * math.sin(q) - .02, 5.02 + .085 * math.cos(q * 5 + k * 2.1) + .10 * abs(math.cos(q))) for q in a], [.062, .062], 9, 3); x_[2]['comp'] = x_[2]['comp'] * 0; L.append(x_)
    for i in range(26): q = 2 * math.pi * i / 26 + rs.uniform(-.08, .08); d = np.array((math.cos(q), math.sin(q), 0)); b = np.array((d[0] * 1.20, d[1] * 1.08 - .02, 5.04 + .10 * abs(d[0]))); h = (1.02 if i % 2 else .58) * rs.uniform(.85, 1.15); L.append(espinho(b, b + d * .30 * h + np.array((rs.uniform(-.10, .10), 0, h)), .085, tuple(d * .06)))
    kx(('#0f0d11', '#28242c', '#5c5460'), m_luz('#ff0a04', 1.5), m_osso('#38343a', '#aea6b0'), m_metal('#0a080c', '#201c26', '#6c6074', '#b4231a', .055, .26, .9, acende=('#ff1a0a', .9)), m_pano('#3a0608', '#780f14', '#c43a34', '#200304', '#160203'), (junta([(v, f, {'comp': np.asarray(at.get('comp', np.zeros(len(v))), F)}) for v, f, at in L]), m_metal_brasa()), '#8a3a34', '#ff1c0c', 1.05, ('#ff2a18', '#a03cff'))


def m_metal_brasa():
    m = Material('coroa'); n = m.barulho(7, 5, .6); t = m.atributo('comp'); x = m.mistura(m.faixa(n, .3, .7), cor('#0a070a'), cor('#2c2028')); x = m.mistura(m.faixa(m.quina(), .505, .56, 0, .7), x, cor('#8a5c58')); return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Metallic': .7, 'Roughness': .35, 'Emission Color': cor('#ff1e08'), 'Emission Strength': m.faixa(t, .45, 1.0, 0, 2.6)}).outputs[0])


def reimundo():
    """O Rei do Último Mundo (Livro II, caps. 17 e 18): "o próprio rosto, mais velho, mais marcado, mais vazio", de olhos completamente negros, "num trono construído com ossos de mundos mortos" """
    rs = np.random.RandomState(9); L = [espinho((1.16 * math.cos(q), 1.04 * math.sin(q) - .02, 5.05 + .10 * abs(math.cos(q))), (1.40 * math.cos(q) + rs.uniform(-.06, .06), 1.26 * math.sin(q), 5.05 + h), .115, (0, 0, .04)) for q, h in zip(np.linspace(0, 2 * np.pi, 17)[:-1], [.95, .55] * 8)] + [tubo([(1.17 * math.cos(q), 1.05 * math.sin(q) - .02, 5.04 + .10 * abs(math.cos(q))) for q in np.linspace(0, 2 * np.pi, 41)], [.085, .085], 10, 3)]
    ol = m_simples('#010103', .04, 0, None, 1.0); kx(('#2c2a30', '#56525c', '#8c8794'), ol, m_osso('#4c4a50', '#d8d4dc'), m_metal('#4a4642', '#8c867c', '#e0dace', '#2a2624', .050, .42, .25), m_pano('#17161c', '#302e38', '#5c5868', '#0c0b10', '#08070a'), (junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in L]), m_osso('#4a4038', '#e4dcc8')), '#c8c0c4', None, .95, ('#9cb0ff', '#c8c0ff')); [bola_de_luz(np.array((.705 * l - .06, frente_de(corpo_kx()['olhos'][0], .705 * l - .06, 4.15, .05) - .004, 4.15)), (.034, .012, .034), m_luz('#dfe6ff', 3)) for l in (-1, 1)]


def thx(pele_, olho, met=None, capa_c=None, coroa_=None, contra=('#5a9cff', '#ffbe4a'), forca=1.0):
    import thornox as TH; ps = TH.guarda('0.035'); objeto('corpo', ps['corpo'], pele_); objeto('presas', ps['presas'], m_osso('#6c675c', '#cfc8b8')); objeto('olhos', ps['olhos'], olho)
    if met: e = bicho_armado(ps['corpo'][0], met); objeto('pontas', junta(e), m_osso('#141218', '#544c5c'))
    if capa_c: objeto('capa', capa_de_bicho(.02, .18, 4), capa_c)
    if coroa_: objeto('coroa', *coroa_)
    luz('AREA', (-3.0, -7.4, 9.4), (0, .3, 3.2), 2100 * forca, '#fff6ea', 4.5); luz('AREA', (2.8, -8.0, 3.0), (0, .3, 3.2), 520 * forca, '#dfe8ff', 5.0); luz('AREA', (-5.6, 6.2, 5.0), (0, .3, 3.2), 2300, contra[0], 1.6); luz('AREA', (5.6, 6.2, 5.4), (0, .3, 3.2), 2500, contra[1], 1.6); w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#343a4c'); fu.inputs[1].default_value = .40


def coroado():
    """O Thornox Coroado (Livro II, caps. 1 e 2): "Este vestia armadura negra, já não tinha luz nos olhos, e trazia uma coroa de ossos na cabeça" """
    rs = np.random.RandomState(7); L = [tubo([(1.18 * math.cos(q), 1.06 * math.sin(q) - .02, 5.06 + .10 * abs(math.cos(q)) + .03 * math.sin(q * 7)) for q in np.linspace(0, 2 * np.pi, 49)], [.105, .105], 10, 3)]
    for i, q in enumerate(np.linspace(0, 2 * np.pi, 15)[:-1] + np.pi / 2): d = np.array((math.cos(q), math.sin(q), 0)); b = np.array((d[0] * 1.18, d[1] * 1.06 - .02, 5.08 + .10 * abs(d[0]))); h = (1.05 if i % 2 == 0 else .62) * rs.uniform(.9, 1.1); L += [espinho(b, b + d * .22 + np.array((rs.uniform(-.06, .06), 0, h)), .12, tuple(d * .10)), bolota(b + (0, 0, .02), .135)]
    thx(m_pele('#0a0e1a', '#1a2440', '#3c4c78', '#000000', 0, (.45, .7)), m_simples('#5c6068', .25, 0, None, .6), m_metal('#0c0b10', '#24222c', '#74707e', '#8c8474', .050, .30, .85), m_pano('#101018', '#22222e', '#44445a', '#08080c', '#060609'), (junta([(v, f, {'comp': np.zeros(len(v), F)}) for v, f, _ in L]), m_osso('#8c7a60', '#fff4dc')), ('#8a7cff', '#ff9a5a'))


def outrothornox():
    """O outro Thornox (Livro II, cap. 34): "Seus olhos eram brancos, sua roupa era negra, e ao redor dele não havia energia, nem luz. Havia ausência" """
    thx(m_pele('#17181f', '#3a3d48', '#7c808e', '#000000', 0, (.5, .75)), m_luz('#ffffff', 6), None, m_pano('#030304', '#0c0c10', '#24242e', '#020203', '#010102'), None, ('#c8d4ff', '#a8b0d0'), .85); g = np.radians(np.linspace(0, 360, 160, endpoint=False)); L = []
    for z0, z1, r0, r1, on, bico in ((3.16, .3, .98, 1.72, .055, 0), (3.30, 2.16, .94, 1.62, .040, .34)):      # a túnica e a pala, com dobras fundas
        z = np.linspace(z0, z1, 46); k = np.linspace(0, 1, 46); R = r0 + (r1 - r0) * np.interp(k, [0, .12, .4, 1], [0, .42, .66, 1]); P = np.array([[(math.cos(q) * r * (1 + on * (.3 + b) * (math.sin(q * 11) + .5 * math.sin(q * 19 + 1))), math.sin(q) * r * .88 + .04, h - bico * b * max(0, 1 - abs(math.cos(q)) / .5) * (math.sin(q) < 0)) for q in g] for r, h, b in zip(R, z, k)], F); v, f, at = pano(np.concatenate([P, P[::-1] * np.array((.965, .965, 1), F)]), fecha=True); L.append((v, f, at))
    objeto('roupa', junta(L), m_pano('#0b0b12', '#232331', '#6a6a8c', '#050508', '#020203'))


def silenciorosto():
    """O Primeiro Silêncio no cap. 37 do Livro II: "agora tinha um rosto: o rosto de Kravenox" """
    rs = np.random.RandomState(21); kx(('#030304', '#0c0c10', '#2a2a32'), m_luz('#ffffff', 4), m_osso('#050506', '#26262c'), m_metal('#040405', '#101014', '#34343e', '#2a2a32', .040, .5, .3), m_pano('#030304', '#0c0c10', '#26262e', '#020203', '#010102'), None, '#1c1c22', None, .8, ('#c8ccdc', '#9aa0c0')); L = []
    for k in range(40):
        l = -1 if k % 2 else 1; h = rs.uniform(1.0, 4.6); r = np.interp(h, [1, 2.9, 3.3, 4.6], [2.0, 1.9, 1.55, 1.5]); a = rs.uniform(-.2, .9); b = np.array((l * r * math.cos(a) * .92, r * math.sin(a) * .7 + .2, h)); s = rs.uniform(.5, 1.1); w = rs.uniform(-.2, .3); L.append(mecha([b - np.array((.25 * l, 0, .05)), b + np.array((.16 * l * s, w * .3, .22 * s)), b + np.array((.42 * l * s, w * .6, .62 * s)), b + np.array((.34 * l * s, w, 1.10 * s)), b + np.array((.58 * l * s, w, 1.50 * s))], [.14, .22, .17, .09, .004], .7, 9, 9, lambda p: np.array((p[0], p[1] - .6, .1), F)))
    objeto('fumaca', junta(L), m_pano('#050507', '#141419', '#3c3c46', '#030304', '#020203'))


GENTE = dict(raizes=raizes, origem=origem, origemh=lambda: origem(True), aster=aster, pai=pai, arkan=arkan, rainha=rainha, bibliotecario=bibliotecario, velha=velha, senhora=senhora, aveline=aveline, homem=homem, guarda=guarda_,
             lira=lira, garoto=garoto, crianca=crianca, liora=liora, leitor=leitor, azul=azul, habitante=habitante,
             guardiao=guardiao, ultimorei=ultimorei, paibranco=paibranco, primeirorei=primeirorei, carcereiro=carcereiro, arauto=arauto, serpente=serpente, asas=asas, antigo=antigo, inimigo=inimigo, silencio=silencio,
             kfuturo=kfuturo, reiespinhos=reiespinhos, reimundo=reimundo, coroado=coroado, outrothornox=outrothornox, silenciorosto=silenciorosto)
if __name__ == '__main__':
    limpa(); GENTE[arg('quem')](); U = float(arg('u', '60')); r = '--rosto' in sys.argv; hv, lv, cz = (2.9, 2.9, 4.5) if r else (6.8, 6.2, 4.0); fotografa(arg('saida', '/tmp/%s.png' % arg('quem')), int(lv * U), int(hv * U), (0, 0, cz), hv, int(arg('am', '10')), 0.0, 2.0)
