# Os desenhos que vão gravados na pele das skins esculpidas (vitral, letras antigas, constelações, a página do livro...).
#   python3 desenhos.py [nome ...]      grava em esculpir/desenhos/NOME.png
# A folha tem 6 x 6 unidades da escultura: x de -3 a 3 (0 = o meio do corpo), z de 0 (o chão) a 6. Quem usa: desenho() em skins3d.py.
# As letras são inventadas: não são de nenhum alfabeto que existe. O texto do pergaminho é o começo do livro do Rone.
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
AQ = os.path.dirname(os.path.abspath(__file__)); FONTES = AQ + '/../../fontes/'; T, S = 2400, 2; U = T * S / 6.0


class Folha:
    """um papel em unidades da escultura; desenha com o dobro do tamanho e reduz no fim"""
    def __init__(s, modo='L', fundo=0): s.im = Image.new(modo, (T * S, T * S), fundo); s.d = ImageDraw.Draw(s.im)
    def p(s, x, z): return ((x + 3) * U, T * S - z * U)
    def linha(s, pts, w, c=255):
        q = [s.p(*a) for a in pts]; r = w * U / 2; s.d.line(q, fill=c, width=max(1, int(w * U)), joint='curve')
        for a in (q[0], q[-1]): s.d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=c)
    def arco(s, x, z, r, w, a0=0, a1=360, c=255): n = max(8, int(abs(a1 - a0) / 4)); s.linha([(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)], w, c)
    def ponto(s, x, z, r, c=255): a, b = s.p(x, z); s.d.ellipse((a - r * U, b - r * U, a + r * U, b + r * U), fill=c)
    def poli(s, pts, c=255, borda=None, w=0.0):
        s.d.polygon([s.p(*a) for a in pts], fill=c)
        if borda is not None: s.linha(list(pts) + [pts[0], pts[1]], w, borda)
    def sai(s, nome, espelha=False):
        im = s.im.resize((T, T), Image.LANCZOS)
        if espelha: im = ImageChops.lighter(im, im.transpose(Image.FLIP_LEFT_RIGHT))
        os.makedirs(AQ + '/desenhos', exist_ok=True); im.save('%s/desenhos/%s.png' % (AQ, nome), optimize=True); print(nome, im.size, os.path.getsize('%s/desenhos/%s.png' % (AQ, nome)) // 1024, 'KB')


def halo(nome):
    """a luz que a gravura espalha na pele em volta"""
    a = Image.open('%s/desenhos/%s.png' % (AQ, nome)).resize((600, 600), Image.LANCZOS); b = ImageChops.add(a.filter(ImageFilter.GaussianBlur(4)), a.filter(ImageFilter.GaussianBlur(13))); b.save('%s/desenhos/%s-halo.png' % (AQ, nome), optimize=True)


BRACO = [(1.22, 3.02), (1.48, 2.84), (1.70, 2.58), (1.86, 2.26), (1.95, 1.92), (1.96, 1.58)]      # o meio do braço, do ombro ao pulso
def no_braco(t):
    k = min(len(BRACO) - 2, int(t * (len(BRACO) - 1))); f = t * (len(BRACO) - 1) - k; a, b = BRACO[k], BRACO[k + 1]; g = math.atan2(b[1] - a[1], b[0] - a[0]); return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, g


# ---------------------------------------------------------------- letras inventadas: riscos, arcos e pontos numa caixa de -1 a 1
LETRAS = ((('l', 0, -1, 0, 1), ('a', 0, .35, .5, 200, 340), ('p', 0, -.55)), (('a', 0, 0, .8, 30, 330), ('l', .1, 0, .95, 0), ('p', -.1, 0)), (('l', -.6, -1, 0, 1), ('l', 0, 1, .6, -1), ('l', -.95, .1, .95, .1), ('p', 0, -.6)),
          (('a', 0, .45, .5, -60, 240), ('l', 0, .45, 0, -1), ('l', 0, -1, .55, -.45)), (('l', -.7, .9, .7, .9), ('l', 0, .9, 0, -.2), ('a', 0, -.55, .42, 0, 360)), (('a', -.35, 0, .85, -70, 70), ('a', .75, 0, .85, 110, 250), ('p', .2, 0)),
          (('l', 0, 1, -.75, 0), ('l', -.75, 0, 0, -1), ('l', 0, -1, .75, 0), ('l', .75, 0, 0, 1), ('p', 0, 0)), (('l', -.6, 1, -.6, -.3), ('a', 0, -.3, .6, 180, 360), ('l', .6, -.3, .6, .4), ('p', .6, .85)), (('l', -.8, .7, 0, .1), ('l', 0, .1, .8, .7), ('l', 0, .1, 0, -1), ('a', 0, .85, .22, 0, 360)),
          (('a', 0, -.1, .75, 180, 360), ('a', 0, -.1, .36, 180, 360), ('l', 0, -.1, 0, 1)), (('l', -.55, 1, .55, .35), ('l', .55, .35, -.55, -.35), ('l', -.55, -.35, .55, -1), ('p', -.5, .3)), (('l', 0, 1, 0, -1), ('l', 0, .6, .65, .15), ('l', 0, .1, .65, -.35), ('p', -.5, -.3)))
def letra(f, k, x, z, t, w, giro=0.0, c=255):
    ca, sa = math.cos(giro), math.sin(giro); q = lambda a, b: (x + (a * ca - b * sa) * t, z + (a * sa + b * ca) * t)
    for e in LETRAS[k % len(LETRAS)]:
        if e[0] == 'l': f.linha([q(e[1], e[2]), q(e[3], e[4])], w, c)
        elif e[0] == 'p': f.ponto(*q(e[1], e[2]), w * .95, c)
        else: _, cx, cz, r, a0, a1 = e; n = 20; f.linha([q(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w, c)


def runas():
    f = Folha(); cx, cz = 0, 2.12      # o selo do peito: um quadro partido ao meio, dentro de um anel de letras
    f.arco(cx, cz, .84, .030); f.arco(cx, cz, .56, .030)
    for k in range(12): a = math.radians(90 - 30 * k); letra(f, k, cx + .70 * math.cos(a), cz + .70 * math.sin(a), .085, .024, a - math.pi / 2)
    q = [(0, .47), (.47, 0), (0, -.47), (-.47, 0)]; f.linha([(cx + a, cz + b) for a, b in q + q[:1]], .036); q = [(0, .30), (.30, 0), (0, -.30), (-.30, 0)]; f.linha([(cx + a, cz + b) for a, b in q + q[:1]], .020); f.linha([(cx + .05, cz + .47), (cx - .07, cz + .17), (cx + .06, cz + .03), (cx - .05, cz - .16), (cx + .03, cz - .47)], .034)
    for i, a in enumerate((62, 76, 90, 104, 118)): b = math.radians(a); letra(f, 6 if a == 90 else 3 + 2 * abs(i - 2), 1.10 * math.cos(b), 4.10 + 1.00 * math.sin(b), .150 if a == 90 else .115, .030, b - math.pi / 2)      # a testa
    f.arco(0, 4.10, 1.24, .022, 52, 128); f.arco(0, 4.10, .80, .020, 66, 114)
    for l in (-1, 1):
        for k in range(6): x, z, g = no_braco(.06 + .165 * k); letra(f, k * 5 + 2, x * l, z, .125, .032, (g + math.pi / 2) * l)
        for s_ in (-1, 1): f.linha([((lambda x, z, g: ((x + math.cos(g + math.pi / 2) * .22 * s_) * l, z + math.sin(g + math.pi / 2) * .22 * s_))(*no_braco(t / 20))) for t in range(1, 20)], .020)
        for k in range(3): letra(f, k * 3 + 1, .80 * l, 1.32 - .34 * k, .125, .032)
        f.linha([(.56 * l, 1.52), (.56 * l, .48)], .020); f.linha([(1.04 * l, 1.52), (1.04 * l, .48)], .020)
        for k in range(3): f.ponto((1.12 - .02 * k) * l, 3.86 - .13 * k, .034 - .005 * k)
    f.sai('runas'); halo('runas')


def estrelas():
    f = Folha(); rs = random.Random(12)
    for k in range(620): x, z = rs.uniform(-2.6, 2.6), rs.uniform(0, 5.8); r = .005 + .013 * rs.random() ** 5; f.ponto(x, z, r, int(110 + 145 * rs.random()))
    def const(pts, liga, t=1.0):
        for a, b in liga: (x0, z0), (x1, z1) = pts[a], pts[b]; d = math.hypot(x1 - x0, z1 - z0); e = min(.4, .085 / d); f.linha([(x0 + (x1 - x0) * e, z0 + (z1 - z0) * e), (x1 - (x1 - x0) * e, z1 - (z1 - z0) * e)], .013 * t, 150)
        for i, (x, z) in enumerate(pts):
            r = (.022 + .009 * ((i * 7) % 3)) * t; f.ponto(x, z, r)
            for g in (0, 90): c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g)); q = r * 2.7; f.poli([(x - c * q, z - s_ * q), (x - s_ * r * .34, z + c * r * .34), (x + c * q, z + s_ * q), (x + s_ * r * .34, z - c * r * .34)])
    const([(-.72, 4.66), (-.62, 5.06), (-.30, 4.82), (0, 5.24), (.30, 4.82), (.62, 5.06), (.72, 4.66), (0, 4.58)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0)])      # a Coroa, na testa
    const([(0, 2.86), (.02, 2.52), (-.46, 2.30), (.48, 2.36), (.05, 2.12), (-.02, 1.72), (.04, 1.36)], [(0, 1), (1, 2), (1, 3), (1, 4), (4, 5), (5, 6), (2, 4), (3, 4)], 1.15)      # a Lança, no peito
    const([(-1.16, 3.00), (-1.52, 2.86), (-1.50, 2.52), (-1.92, 2.36), (-1.74, 2.02), (-2.06, 1.72)], [(i, i + 1) for i in range(5)])      # a Serpente
    const([(1.20, 3.00), (1.60, 2.78), (1.90, 2.42), (1.62, 2.24), (1.94, 1.92), (1.90, 1.52)], [(0, 1), (1, 2), (2, 3), (3, 1), (2, 4), (4, 5)])      # o Machado
    const([(-.92, 1.36), (-.62, 1.10), (-.98, .82), (-.70, .48)], [(0, 1), (1, 2), (2, 3), (0, 2)]); const([(.66, 1.40), (1.00, 1.14), (.64, .92), (.92, .56)], [(0, 1), (1, 2), (2, 3)]); f.sai('estrelas')


def abissais():
    """as luzes dos bichos do fundo do mar: fileiras de pontos que seguem o corpo"""
    f = Folha()
    def fila(pts, r0, r1, n):
        L = [0.0]; [L.append(L[-1] + math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
        for k in range(n): t = L[-1] * k / (n - 1); i = max(j for j in range(len(L) - 1) if L[j] <= t + 1e-9); g = (t - L[i]) / (L[i + 1] - L[i]); r = r0 + (r1 - r0) * k / (n - 1); x, z = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * g, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * g; [f.ponto(x * l, z, r) for l in (-1, 1)]
    ar = lambda x, z, r, a0, a1, n=14, e=1.0: [(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), z + e * r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    for s_, r in ((-.13, .050), (.13, .036)): fila([((lambda x, z, g: (x + math.cos(g + math.pi / 2) * s_, z + math.sin(g + math.pi / 2) * s_))(*no_braco(t / 14))) for t in range(1, 14)], r * .7, r, 10)
    fila([(.10, 2.86), (.42, 2.74), (.78, 2.60)], .036, .058, 5); fila([(.10, 2.28), (.44, 2.20), (.80, 2.14)], .034, .054, 5); fila([(.10, 1.72), (.40, 1.64), (.66, 1.58)], .030, .046, 4)
    fila(ar(0, 4.10, 1.12, 84, 18, 14, .98), .062, .030, 9); fila(ar(0, 4.10, .80, 82, 44, 10, 1.0), .044, .030, 4); fila([(1.02, 3.98), (1.06, 3.82), (.98, 3.66)], .034, .022, 3)
    fila([(.52, 1.42), (.80, 1.36), (1.10, 1.42)], .036, .044, 4); fila([(.50, .98), (.80, .92), (1.10, .98)], .034, .042, 4); fila([(.54, .60), (.80, .56), (1.06, .60)], .028, .034, 4); f.sai('abissais'); halo('abissais')


def prata():
    """riscos fundos na prata lavrada: a marca das garras no peito e faixas nos braços"""
    f = Folha(); cx, cz = 0, 2.12; f.arco(cx, cz, .82, .036); f.arco(cx, cz, .74, .014); f.arco(cx, cz, .54, .018)
    for k in range(24): a = math.radians(15 * k); r0, r1 = (.57, .71) if k % 2 else (.62, .66); f.linha([(cx + r0 * math.cos(a), cz + r0 * math.sin(a)), (cx + r1 * math.cos(a), cz + r1 * math.sin(a))], .018)
    for d in (-.22, 0, .22): f.poli([(cx + d + .13, cz + .42 - abs(d) * .4), (cx + d + .055, cz + .02), (cx + d - .11, cz - .40 + abs(d) * .4), (cx + d - .045, cz + .06)])      # as garras
    esp = lambda x, z, r, a0, voltas, l, w: f.linha([(x + l * (r * (1 - t / 40)) * math.cos(a0 + voltas * 2 * math.pi * t / 40), z + (r * (1 - t / 40)) * math.sin(a0 + voltas * 2 * math.pi * t / 40)) for t in range(37)], w)
    for l in (-1, 1):
        for t0 in (.10, .30, .74, .94):
            x, z, g = no_braco(t0); n = (math.cos(g + math.pi / 2), math.sin(g + math.pi / 2)); u = (math.cos(g), math.sin(g))
            for o, w in ((-.07, .026), (.07, .026)): f.linha([((x + n[0] * s_ * .1 + u[0] * (o + .010 * s_ * s_ * .1)) * l, z + n[1] * s_ * .1 + u[1] * (o + .010 * s_ * s_ * .1)) for s_ in range(-4, 5)], w)
            for s_ in range(-3, 4): p = (x + n[0] * s_ * .105, z + n[1] * s_ * .105); f.poli([((p[0] + a) * l, p[1] + b) for a, b in ((0, .034), (.034, 0), (0, -.034), (-.034, 0))])
        x, z, g = no_braco(.52); esp(x * l, z, .20, 0, 1.6, l, .022); x, z, g = no_braco(.42); esp((x + .04) * l, z + .04, .11, 2, 1.3, -l, .018); x, z, g = no_braco(.63); esp((x - .04) * l, z - .03, .11, 5, 1.3, -l, .018)
        esp(.62 * l, 4.86, .26, -.6, 1.7, l, .024); esp(.98 * l, 4.62, .15, 1.6, 1.4, -l, .020); esp(.28 * l, 5.06, .15, 2.4, 1.4, -l, .020); esp(.80 * l, 1.14, .22, .4, 1.6, l, .024); esp(.80 * l, .74, .14, 2.8, 1.4, -l, .020); f.linha([(.46 * l, 1.50), (.80 * l, 1.42), (1.16 * l, 1.50)], .024)
    f.poli([(0, 5.02), (.08, 4.82), (0, 4.58), (-.08, 4.82)]); f.sai('prata')


def medalha():
    """a insígnia de quem chegou primeiro, em ouro embutido no jade"""
    f = Folha(); cx, cz = 0, 2.14; f.arco(cx, cz, .60, .040); f.arco(cx, cz, .50, .016)
    f.poli([(cx + (.42 if k % 2 == 0 else .17) * math.sin(math.pi * k / 5), cz + (.42 if k % 2 == 0 else .17) * math.cos(math.pi * k / 5)) for k in range(10)])
    for l in (-1, 1):      # o louro, dos dois lados
        for k in range(9): a = math.radians(-78 + 17 * k); x, z = cx + .74 * math.cos(a), cz + .74 * math.sin(a); [f.poli([(l * (x + math.cos(g) * t * .17 - math.sin(g) * w), z + math.sin(g) * t * .17 + math.cos(g) * w) for t, w in ((0, 0), (.45, .040), (1, 0), (.45, -.040))]) for g in (a + math.radians(90 - 38), a + math.radians(90 + 38))]
        f.linha([(l * (cx + .74 * math.cos(math.radians(a))), cz + .74 * math.sin(math.radians(a))) for a in range(-84, 70, 6)], .016)
        for t0 in (.16, .24, .78, .86): x, z, g = no_braco(t0); n = (math.cos(g + math.pi / 2), math.sin(g + math.pi / 2)); f.linha([((x + n[0] * s_ * .1) * l, z + n[1] * s_ * .1) for s_ in range(-5, 6)], .034)
        f.linha([(.44 * l, 1.34), (.80 * l, 1.24), (1.20 * l, 1.34)], .034); f.linha([(.44 * l, 1.22), (.80 * l, 1.12), (1.20 * l, 1.22)], .020)
    f.arco(0, 4.10, 1.02, .034, 38, 142); f.arco(0, 4.10, 1.12, .016, 36, 144); f.poli([(.10 * (1 if k % 2 == 0 else .4) * math.sin(math.pi * k / 4) * 1.4, 4.92 + .14 * (1 if k % 2 == 0 else .4) * math.cos(math.pi * k / 4) * 1.4) for k in range(8)]); f.sai('medalha')


def escamas():
    """escamas de dragão com fio de ouro nos braços, nas pernas e no alto da cabeça"""
    f = Folha(); r = .150; peito = lambda x, z: abs(x) < 1.0 and 1.24 < z < 3.12; rosto = lambda x, z: 3.1 < z < 4.62 - .10 * abs(x)
    for i in range(48):
        z = 5.9 - i * r * .80
        for k in range(-22, 23):
            x = (k + (.5 if i % 2 else 0)) * r * 2
            if peito(x, z) or rosto(x, z): continue
            f.poli([(x + r * math.cos(math.radians(a)), z + r * 1.15 * math.sin(math.radians(a))) for a in range(180, 361, 10)], 0); f.arco(x, z, r * .98, .022, 180, 360); f.ponto(x, z - r * .56, .016, 200)
    for l in (-1, 1): f.linha([(0, 4.62), (.16 * l, 4.92), (.52 * l, 4.70), (.98 * l, 4.86)], .036)
    cx, cz = 0, 2.14
    lente = lambda a, b: [(cx + a * math.cos(math.radians(g)), cz + b * math.copysign(abs(math.sin(math.radians(g))) ** 1.5, math.sin(math.radians(g)))) for g in range(0, 361, 8)]      # o olho do dragão, no peito
    f.linha(lente(.74, .40), .040); f.linha(lente(.62, .30), .014); f.arco(cx, cz, .27, .028); f.poli([(cx, cz + .25), (cx + .060, cz), (cx, cz - .25), (cx - .060, cz)])
    for k in range(7): x = -.54 + .18 * k; f.linha([(cx + x, cz + .46 + .10 * math.cos(x * 2)), (cx + x * 1.12, cz + .60 + .14 * math.cos(x * 2))], .028); f.linha([(cx + x, cz - .46 - .08 * math.cos(x * 2)), (cx + x * 1.12, cz - .56 - .12 * math.cos(x * 2))], .022)
    f.sai('escamas')


def vitral():
    """vitral de igreja: a rosácea no peito, uma auréola em volta do rosto, losangos no resto. A cor numa folha, o chumbo em outra"""
    rs = random.Random(33); SAF, RUB, AMB, ESM, AME = ('#0b1f78', '#1434a4', '#1d4cc8', '#081558', '#0f2a90'), ('#8a0a1c', '#b01228', '#cc2036', '#5c0614'), ('#d4860f', '#eca928', '#b4680a'), ('#085a3c', '#0d8456', '#064430'), ('#43177c', '#6426ac', '#320f60')
    c, m = Folha('RGB', '#0b1f78'), Folha(); w = .034
    def vidro(pts, cor_, l=w): c.poli(pts, cor_); m.linha(list(pts) + [pts[0]], l)
    a, b = .155, .235      # os losangos
    for i in range(-22, 23):
        for k in range(0, 28):
            x, z = i * a, k * b * .5 * 2 + (b if i % 2 else 0)
            u_ = rs.random(); t = RUB if u_ < .11 else AMB if u_ < .15 else SAF
            if z < 1.55 and abs(x) < 1.3: t = AME if t is SAF else t
            vidro([(x, z + b), (x + a, z), (x, z - b), (x - a, z)], rs.choice(t), .022)
    def setor(x, z, r0, r1, g0, g1, cor_, e=1.0, l=w): n = max(3, int(abs(g1 - g0) / 5)); q = lambda r, g: (x + r * math.cos(math.radians(g)), z + e * r * math.sin(math.radians(g))); vidro([q(r0, g0 + (g1 - g0) * k / n) for k in range(n + 1)] + [q(r1, g1 + (g0 - g1) * k / n) for k in range(n + 1)], cor_, l)
    hx, hz = 0, 3.98; m.ponto(hx, hz, 1.75, 0)      # a cabeça: auréola de raios
    for k in range(24): g = 15 * k; setor(hx, hz, .42, .94, g, g + 15, rs.choice(AMB if k % 2 else ('#e8d9a0', '#d9c27a')) if 15 < g < 165 else rs.choice(RUB)); setor(hx, hz, .94, 1.22, g + 7.5, g + 22.5, rs.choice(RUB if k % 2 else AME)); setor(hx, hz, 1.22, 1.75, g, g + 15, rs.choice(SAF if k % 3 else ESM))
    for k in range(8): setor(hx, hz, 0, .42, 45 * k, 45 * k + 45, rs.choice(AMB))
    cx, cz = 0, 2.14      # a rosácea
    c.ponto(cx, cz, .92, '#081558'); m.ponto(cx, cz, .92, 0); setor(cx, cz, .80, .93, 0, 180, '#b4680a'); setor(cx, cz, .80, .93, 180, 360, '#b4680a')
    for k in range(16): setor(cx, cz, .62, .80, 22.5 * k, 22.5 * k + 22.5, rs.choice(SAF if k % 2 else ESM))
    for k in range(8):
        g = math.radians(45 * k + 90); q = lambda r, d: (cx + r * math.cos(g + d), cz + r * math.sin(g + d)); vidro([q(.17, -.36), q(.36, -.36), q(.50, -.26), q(.62, 0), q(.50, .26), q(.36, .36), q(.17, .36)], rs.choice(RUB) if k % 2 else '#cc2036'); vidro([q(.24, -.13), q(.38, -.15), q(.49, 0), q(.38, .15), q(.24, .13)], rs.choice(AMB), .020)
    setor(cx, cz, 0, .17, 0, 180, '#f2c65a'); setor(cx, cz, 0, .17, 180, 360, '#eca928'); m.ponto(cx, cz, .05); m.arco(cx, cz, .93, .046); m.arco(cx, cz, .62, .036)
    c.sai('vitral-cor'); m.sai('vitral-chumbo')


def livro():
    """a primeira página do livro, escrita à mão no corpo inteiro; a letra grande e as linhas de abertura em vermelho"""
    TXT = ('Thornox e Kravenox nasceram ligados por uma força que nenhum dos dois compreendia. Foram irmãos, companheiros e, segundo as lendas, os maiores guardiões que aquele mundo já conheceu, até o dia em que tudo mudou. '
           'O Grande Cisma dividiu o Reino, rompeu a Essência e deixou para trás um mundo que jamais voltou a ser inteiro. Séculos depois, quando quase todos os nomes já haviam virado poeira, um cristal negro rachou no fundo do Abismo Carmesim. '
           'Os dois cresceram juntos. Thornox aprendeu a proteger. Kravenox aprendeu a questionar. Foi a primeira rachadura. Depois vieram outras. Uma acusação. Uma batalha. Uma escolha. E, finalmente, o Grande Cisma. O céu se abriu naquela noite. '
           'O que se sabe é que, quando o Cisma terminou, Thornox desapareceu. Kravenox desapareceu. E o Reino nunca mais foi o mesmo. ')
    f, v = Folha(), Folha(); rs = random.Random(4); ft = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf', int(.200 * U)); pal = (TXT * 9).split(); i = 0; esp = .215
    for n in range(27):
        z = 5.72 - n * esp; x = -2.62
        while x < 2.6:
            p = pal[i % len(pal)]; l = ft.getlength(p + ' ') / U; i += 1
            if x < .62 and x + l > -.60 and 1.62 < z - .05 < 2.74: x = .62
            f_ = v if n in (1, 2, 12) else f; f_.d.text(f.p(x, z + rs.uniform(-.008, .008)), p, font=ft, fill=rs.randint(170, 255)); x += l
    q = [(-.52, 1.62), (.52, 1.62), (.52, 2.66), (-.52, 2.66)]; f.linha(q + q[:2], .030); f.linha([(x * .90, 2.14 + (z - 2.14) * .90) for x, z in q + q[:2]], .012); fk = ImageFont.truetype(FONTES + 'cinzel.ttf', int(.98 * U))
    try: fk.set_variation_by_axes([900])
    except Exception: pass
    bb = v.d.textbbox((0, 0), 'K', font=fk); a = v.p(0, 2.14); v.d.text((a[0] - (bb[0] + bb[2]) / 2, a[1] - (bb[1] + bb[3]) / 2), 'K', font=fk, fill=255)
    for sx in (-1, 1):
        for sz in (-1, 1): [f.linha([(sx * (.40 - r * math.cos(t / 6) * .5), 2.14 + sz * (.40 - r * math.sin(t / 6) * .5)) for t in range(0, 24) for r in [.16 * (1 - t / 30)]], .012)]
    f.sai('livro-tinta'); v.sai('livro-vermelho')


if __name__ == '__main__':
    TODOS = dict(runas=runas, estrelas=estrelas, abissais=abissais, prata=prata, medalha=medalha, escamas=escamas, vitral=vitral, livro=livro); [TODOS[n]() for n in (sys.argv[1:] or TODOS)]
