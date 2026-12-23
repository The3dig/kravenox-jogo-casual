"""Compõe os cenários dos mundos 10 e 13 a partir das pinturas que o Rone fez no
Gemini (pedidos-de-arte/originais), até chegarem as imagens próprias deles.
Uso: python3 compor_fundos.py [pasta de saída = ../assets/fundos] [10|13]
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); ORIG = os.path.join(AQUI, '../../pedidos-de-arte/originais')
W, H = 960, 1640
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def pintura(n, espelha=False):
    im = Image.open(os.path.join(ORIG, 'mundo-%02d-gemini.jpg' % n)).convert('RGB'); e = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * e) + 1, int(im.height * e) + 1), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    a = np.asarray(im).astype(np.float32) / 255; return a[:, ::-1] if espelha else a
def lum(a): return a @ np.array([.3, .59, .11], np.float32)
def rampa(l, cores):
    xs = [c[0] for c in cores]; return np.stack([np.interp(l, xs, [c[1][k] / 255 for c in cores]) for k in range(3)], -1).astype(np.float32)
def ruido(semente, escala, oitavas=5, estica=(1, 1)):
    r = np.random.default_rng(semente); s = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(oitavas):
        c = escala / 2 ** o; g = r.random((int(H / c / estica[1]) + 4, int(W / c / estica[0]) + 4)).astype(np.float32); z = nd.zoom(g, (H / (g.shape[0] - 3), W / (g.shape[1] - 3)), order=3)[:H, :W]; s += amp * z; tot += amp; amp *= .5
    return s / tot
def linha_quebrada(r, a, b, amp, n=7):
    p = [np.array(a, float), np.array(b, float)]
    for _ in range(n):
        q = [p[0]]
        for u, v in zip(p, p[1:]): d = v - u; m = (u + v) / 2 + np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * r.normal(0, amp); q += [m, v]
        p = q; amp *= .55
    return [tuple(x) for x in p]
def brilho(linhas, cor, centro=(1, 1, 1), larg=3, raio=(3, 12, 40), forca=(1.3, 1.1, .8)):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for l, w in linhas: d.line(l, fill=255, width=w, joint='curve')
    a = np.asarray(m).astype(np.float32) / 255; out = a[..., None] * np.array(centro, np.float32) * 1.2
    for s, f in zip(raio, forca): out += nd.gaussian_filter(a, s)[..., None] * np.array(cor, np.float32) * f * s ** .55
    return out
def pedras_pintadas():
    """Recorta as pedras soltas da pintura do Trono do Vazio (mundo 9), para espalhar no céu do mundo 10."""
    a = pintura(9); l = nd.gaussian_filter(lum(a), 1.2); m = l > .235; m[: int(H * .38)] = False; m = nd.binary_opening(m, iterations=2); rot, n = nd.label(m); out = []
    for i, cx in enumerate(nd.find_objects(rot), 1):
        sy, sx = cx; h, w = sy.stop - sy.start, sx.stop - sx.start; area = int((rot[cx] == i).sum())
        if not (260 < area < 26000) or w > 330 or h > 230 or w < 16 or h < 12 or sx.start < 2 or sx.stop > W - 2 or sy.stop > H - 2 or area / (w * h) < .42: continue
        q = 5; y0, y1, x0, x1 = max(0, sy.start - q), min(H, sy.stop + q), max(0, sx.start - q), min(W, sx.stop + q); al = nd.binary_fill_holes(rot[y0:y1, x0:x1] == i); al = nd.gaussian_filter(nd.binary_dilation(al, iterations=1).astype(np.float32), .9)
        out.append((np.clip(lum(a[y0:y1, x0:x1]) * 1.9, 0, 1), al))
    return out
def solta_pedra(a, p, cx, cy, tam, giro, cores, espelha):
    """Cola uma pedra pintada, girada, no tamanho pedido e tingida pela luz do lado em que está."""
    l, al = p; e = tam / max(l.shape); im = Image.merge('LA', [Image.fromarray((x * 255).astype(np.uint8)) for x in (l, al)]); im = im.resize((max(6, int(im.width * e)), max(5, int(im.height * e))), Image.LANCZOS)
    if espelha: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.rotate(giro, Image.BICUBIC, expand=True); v = np.asarray(im).astype(np.float32) / 255; h, w = v.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2); xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return a
    v = v[ya - y0:yb - y0, xa - x0:xb - x0]; c = rampa(v[..., 0], cores); a[ya:yb, xa:xb] = a[ya:yb, xa:xb] * (1 - v[..., 1:]) + c * v[..., 1:]; return a
def cola(a, im, borra=.8, tex=None):
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(borra))).astype(np.float32) / 255; c = b[..., :3] if tex is None else b[..., :3] * tex[..., None]; return a * (1 - b[..., 3:]) + c * b[..., 3:]
def tinta(a, r=3):
    """Filtro de Kuwahara: junta tudo num aspecto de pincelada."""
    l = lum(a); melhor = None; saida = a.copy(); t = r + 1
    for dy, dx in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        o = (-dy * (r // 2), -dx * (r // 2)); m = nd.uniform_filter(l, t, origin=o); v = nd.uniform_filter(l * l, t, origin=o) - m * m; c = np.stack([nd.uniform_filter(a[..., k], t, origin=o) for k in range(3)], -1)
        if melhor is None: melhor, saida = v, c
        else: q = v < melhor; melhor = np.where(q, v, melhor); saida = np.where(q[..., None], c, saida)
    return saida
def acaba(a, nome, centro=.62):
    d = np.hypot((xx - W / 2) / (W * .62), (yy - H * .50) / (H * .36)); a = a * (1 - (1 - centro) * np.exp(-d ** 4))[..., None]      # centro mais calmo e escuro, para os quadros
    v = np.clip(1.12 - .42 * np.hypot((xx - W / 2) / W, (yy - H / 2) / H) ** 2 * 2, 0, 1); a = np.clip(a * v[..., None], 0, 1); a = a + np.random.default_rng(1).normal(0, .008, a.shape)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(nome, quality=90, optimize=True); print(nome, os.path.getsize(nome) // 1024, 'KB')

def mundo10(saida):
    r = np.random.default_rng(12); f, g = pintura(4), pintura(7, True)
    lf, lg = lum(f), lum(g); fogo = f * .55 + rampa(lf, [(0, (8, 2, 6)), (.25, (70, 12, 14)), (.5, (176, 38, 22)), (.8, (255, 130, 60)), (1, (255, 226, 170))]) * .55
    lg = np.clip((lg - .18) * 1.12, 0, 1) ** 1.35; gelo = rampa(lg, [(0, (3, 5, 18)), (.25, (12, 30, 78)), (.5, (28, 82, 164)), (.8, (104, 178, 244)), (1, (222, 242, 255))]) * .92
    linha = linha_quebrada(r, (W * .53, -20), (W * .47, H + 20), 95, 6); ys = [p[1] for p in linha]; ordem = np.argsort(ys); cx = np.interp(np.arange(H), np.array(ys)[ordem], np.array([p[0] for p in linha])[ordem]); lado = 1 / (1 + np.exp(-(xx - cx[:, None]) / 2.0)); a = fogo * (1 - lado[..., None]) + gelo * lado[..., None]
    # chão partido (do Trono do Vazio), com a luz de cada mundo
    t = pintura(9); lt = np.clip(lum(t) * 1.5, 0, 1); chao = rampa(lt, [(0, (4, 2, 8)), (.4, (70, 24, 26)), (.8, (214, 96, 62)), (1, (255, 196, 150))]) * (1 - lado[..., None]) + rampa(lt, [(0, (2, 3, 12)), (.4, (20, 40, 92)), (.8, (92, 150, 226)), (1, (206, 230, 255))]) * lado[..., None]
    borda = H * .755 + 26 * np.sin(xx / 71) + 60 * (ruido(3, 120) - .5); m = np.clip((yy - borda) / 60, 0, 1); a = a * (1 - m[..., None]) + chao * m[..., None]; a *= (1 - .5 * np.exp(-((yy - borda) / 26) ** 2))[..., None]
    # escuro em volta da fenda, para a luz aparecer
    dist = np.abs(xx - cx[:, None]); a *= (1 - .5 * np.exp(-(dist / 120) ** 2))[..., None]
    # a fenda e as rachaduras de vidro que saem dela
    ls = [(linha, 7)]
    for i in range(20):
        k = r.integers(4, len(linha) - 4); p = linha[k]; s = 1 if i % 2 else -1; an = r.uniform(-.9, .9); c = r.uniform(70, 330) * (.55 if H * .3 < p[1] < H * .7 else 1); l = linha_quebrada(r, p, (p[0] + s * math.cos(an) * c, p[1] + math.sin(an) * c), 16, 4); ls.append((l, int(r.integers(2, 4))))
        if r.random() < .6: q = l[len(l) // 2]; an += r.uniform(-1.1, 1.1); ls.append((linha_quebrada(r, q, (q[0] + s * math.cos(an) * c * .5, q[1] + math.sin(an) * c * .5), 9, 3), 2))
    # pedras flutuando
    ps = pedras_pintadas(); print(len(ps), 'pedras recortadas'); quente = [(0, (10, 4, 8)), (.4, (84, 32, 28)), (.8, (214, 104, 66)), (1, (255, 206, 158))]; fria = [(0, (3, 5, 16)), (.4, (26, 48, 100)), (.8, (96, 152, 224)), (1, (208, 232, 255))]
    for i in range(40):
        alto = r.random() < .66; y = r.uniform(H * .02, H * .31) if alto else r.uniform(H * .66, H * .90); x = W / 2 + r.normal(0, W * .27); meio = np.interp(y, range(H), cx); perto = abs(x - meio) < 130; tam = r.uniform(16, 54) if perto else r.uniform(26, 150) ** 1.0
        a = solta_pedra(a, ps[int(r.integers(len(ps)))], x, y, tam, r.uniform(-40, 40), quente if x < meio else fria, r.random() < .5)
    a = a + brilho(ls, (.62, .30, 1.0)) * .85
    # raios
    ra = [(linha_quebrada(r, (W * .16, -10), (W * .30, H * .33), 60, 6), 3), (linha_quebrada(r, (W * .33, H * .10), (W * .10, H * .30), 40, 6), 2)]; az = [(linha_quebrada(r, (W * .86, -10), (W * .70, H * .31), 60, 6), 3), (linha_quebrada(r, (W * .74, H * .12), (W * .95, H * .28), 40, 6), 2)]
    a = a + brilho(ra, (1.0, .28, .12), (1, .92, .8), raio=(3, 14), forca=(1.0, .8)) * .8 + brilho(az, (.25, .55, 1.0), (.9, .96, 1), raio=(3, 14), forca=(1.0, .8)) * .8
    acaba(tinta(np.clip(a, 0, 1), 3), saida, .60)

def torre(r, d, x, yb, alt, larg, curva, cor, luz, espinhos=9, janelas=0):
    """Torre em forma de espinho: larga embaixo, curva e pontuda, com espinhos menores dos lados."""
    n = 44; eixo = []; 
    for i in range(n + 1): t = i / n; eixo.append((x + curva * t ** 1.9 + math.sin(t * 5 + x) * larg * .05, yb - alt * t, larg * (1 - t) ** .82 * (1 + .10 * math.sin(t * 19 + x)) / 2))
    esq = [(a - w, b) for a, b, w in eixo]; dr = [(a + w, b) for a, b, w in eixo]
    for k in range(espinhos):
        t = r.uniform(.10, .88); i = int(t * n); a, b, w = eixo[i]; s = 1 if r.random() < .5 else -1; c = larg * r.uniform(.45, 1.0) * (1.1 - t * .7); g = max(5, w * .75); bx = a + s * w * .72; d.polygon([(bx, b - g * .4), (bx + s * c * .55, b - c * .34), (bx + s * c, b - c * r.uniform(.75, 1.15)), (bx + s * c * .42, b + g * .1), (bx, b + g)], fill=cor)
    d.polygon(esq + dr[::-1], fill=cor)
    # luz na beira voltada para o sol e nervuras
    lado = esq if x > W / 2 else dr; d.line(lado, fill=luz, width=max(2, min(4, int(larg / 34)))); 
    for q in (.32, .62): d.line([(a + (2 * q - 1) * w, b) for a, b, w in eixo[: int(n * .8)]], fill=tuple(int(c0 * .72 + c1 * .28) for c0, c1 in zip(cor, luz)), width=max(1, int(larg / 60)))
    for k in range(janelas):
        t = r.uniform(.06, .62); a, b, w = eixo[int(t * n)]; h = max(5, larg * .10); px = a + r.uniform(-.5, .5) * w; d.polygon([(px - h * .22, b), (px, b - h), (px + h * .22, b), (px, b + h * .5)], fill=(255, 176, 84))
    return eixo
def mundo13(saida):
    r = np.random.default_rng(21); nu = ruido(5, 330, 6, (1.7, 1)); nu2 = ruido(9, 150, 5, (2.6, 1)); alto = np.clip(1 - yy / (H * .78), 0, 1); l = np.clip((nu * .7 + nu2 * .5 - .36) * 1.65, 0, 1) * (.30 + .75 * alto)
    sol = np.hypot(xx - W * .5, yy - H * .185); l = np.clip(l * .86 + .34 * np.exp(-((sol - 96) / 74) ** 2) + .20 * np.exp(-(sol / 420) ** 2), 0, .97)
    a = rampa(l, [(0, (14, 3, 8)), (.22, (58, 8, 14)), (.45, (132, 20, 22)), (.68, (206, 52, 34)), (.88, (255, 128, 70)), (1, (255, 214, 160))]); disco = np.clip((96 - sol) / 2.2, 0, 1); a = a * (1 - disco[..., None]) + np.array([.055, .010, .020]) * disco[..., None]   # eclipse
    ang = np.arctan2(yy - H * .185, xx - W * .5); raios = .5 + .5 * np.sin(ang * 9 + 1.3) * np.sin(ang * 23 + .4); coroa = np.exp(-(np.abs(sol - 98) / 5) ** 1.4) * 1.05 + np.clip((sol - 96) / 3, 0, 1) * np.exp(-(sol - 96) / (26 + 46 * raios)) * .62; coroa = np.where(sol > 93, coroa, 0); a = a + coroa[..., None] * np.array([1.0, .50, .24]); a[..., 1] = np.minimum(a[..., 1], .16 + a[..., 0] * .72); a[..., 2] = np.minimum(a[..., 2], .10 + a[..., 0] * .58)
    rocha = lum(pintura(7)); rocha = np.clip((rocha - nd.gaussian_filter(rocha, 26)) * 2.3 + .92, .45, 1.6)
    camadas = [(9, .56, (.20, .34), (46, 76), (126, 26, 28), (176, 52, 40)), (8, .62, (.26, .42), (62, 100), (88, 16, 22), (150, 40, 34)), (7, .70, (.30, .50), (84, 136), (54, 11, 18), (140, 36, 32)), (6, .80, (.34, .62), (110, 190), (30, 8, 14), (150, 42, 36))]
    for i, (n, base, alts, largs, cor, luz) in enumerate(camadas):
        im = Image.new('RGBA', (W, H), cor + (0,)); d = ImageDraw.Draw(im); pos = np.linspace(-.04, 1.04, n) + r.normal(0, .025, n); eixos = []
        for x in pos:
            meio = abs(x - .5) * 2; al = r.uniform(*alts) * H * (.42 + .72 * meio ** 1.1) ; lg = r.uniform(*largs) * (.75 + .45 * meio); eixos.append(torre(r, d, x * W, H * base + 330, al + 240, lg * 1.18, r.normal(0, 60) * (1 if x < .5 else -1) + (.5 - x) * 90, cor + (255,), luz + (255,), 10, 0 if i < 1 else 7))
        for p, q in zip(eixos, eixos[1:]):   # pontes estreitas
            if i == 0 or r.random() < .35: continue
            u, v = p[int(len(p) * r.uniform(.30, .5))], q[int(len(q) * r.uniform(.30, .5))]; arco = [(u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t + math.sin(t * math.pi) * (16 + 6 * i)) for t in np.linspace(0, 1, 18)]; d.line(arco, fill=cor + (255,), width=6 + 3 * i, joint='curve'); d.line([(x0, y0 - 3 - i) for x0, y0 in arco], fill=luz + (255,), width=2)
            for x0, y0 in arco[2:-2:3]: d.polygon([(x0 - 4 - i, y0), (x0 + 4 + i, y0), (x0, y0 + 20 + 7 * i)], fill=cor + (255,))
        b = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6 - .35 * i))).astype(np.float32) / 255; tex = 1 + (rocha - 1) * (.25 + .22 * i); c = b[..., :3] * tex[..., None]; ver = np.clip((yy - H * .2) / (H * .6), 0, 1); c = c * (1.25 - .55 * ver)[..., None]; a = a * (1 - b[..., 3:]) + c * b[..., 3:]
        # névoa vermelha entre as camadas
        nv = np.clip((yy - H * (base - .16)) / (H * .22), 0, 1) * np.clip(.45 + .9 * (ruido(40 + i, 260, 5, (2.4, 1)) - .38), 0, 1) * (.78 - .10 * i); cn = np.array([[.50, .10, .10], [.38, .07, .09], [.27, .05, .07], [.16, .035, .055]][i]); a = a * (1 - nv[..., None]) + cn * nv[..., None]
    # chão de galhos espinhosos (do Exército das Sombras) e dois espinhos enormes na frente
    s = pintura(8); ls = np.clip(lum(s) * 2.6, 0, 1); g = rampa(ls, [(0, (6, 2, 6)), (.4, (44, 12, 18)), (.8, (128, 34, 34)), (1, (214, 92, 70))]); m = np.clip((yy - H * .74) / (H * .10), 0, 1) ** 1.2; a = a * (1 - m[..., None]) + g * m[..., None]
    im = Image.new('RGBA', (W, H), (12, 4, 9, 0)); d = ImageDraw.Draw(im)
    for x, al, lg, cv in ((-.045, .93, 270, 120), (1.045, .86, 270, -110), (.13, .30, 96, -46), (.88, .34, 104, 52)): torre(r, d, x * W, H * 1.03, al * H, lg, cv, (13, 5, 10, 255), (92, 26, 26, 255), 15, 0)
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32) / 255; a = a * (1 - b[..., 3:]) + b[..., :3] * (1 + (rocha - 1) * .8)[..., None] * b[..., 3:]
    # brasas no ar
    p = Image.new('L', (W, H), 0); d = ImageDraw.Draw(p)
    for _ in range(130): x, y, q = r.random() * W, r.random() * H, r.uniform(.6, 2.6); d.ellipse((x - q, y - q, x + q, y + q), fill=int(r.uniform(110, 255)))
    e = np.asarray(p).astype(np.float32) / 255; a = a + (e + nd.gaussian_filter(e, 4) * 5)[..., None] * np.array([1.0, .42, .16]) * .7
    acaba(tinta(np.clip(a, 0, 1), 3), saida, .66)
if __name__ == '__main__':
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '../assets/fundos'); so = sys.argv[2] if len(sys.argv) > 2 else ''
    if so in ('', '10'): mundo10(os.path.join(pasta, 'mundo-10.jpg'))
    if so in ('', '13'): mundo13(os.path.join(pasta, 'mundo-13.jpg'))
