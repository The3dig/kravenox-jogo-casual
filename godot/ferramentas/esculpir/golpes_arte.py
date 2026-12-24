# golpes_arte.py PASTA SAIDA : as imagens dos golpes (assets/ui/fx_*.png). PASTA tem fx_espinho e fx_pedra0..2 de icones.py
#   (o símbolo do esmagamento usa a rachadura daqui: icones.py --qual=esmagamento --racha=../../assets/ui/fx_rachadura.png)
#   fx_espinho (o espinho que voa), fx_rasgo (a meia-lua), fx_rachadura (o chão rachado visto de cima), fx_onda (a onda de poeira), fx_pedras
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
E, S = sys.argv[1:3]


def corta(f, alt):
    im = Image.open(f).convert('RGBA'); im = im.crop(im.getbbox()); a = np.asarray(im).astype(np.float32); c = a[..., :3].mean(2, keepdims=True); a[..., :3] = np.clip(c + (a[..., :3] - c) * 1.2, 0, 255); im = Image.fromarray(a.astype(np.uint8)); return im.resize((max(1, round(im.width * alt / im.height)), alt), Image.LANCZOS)


# o espinho, com uma borda escura fina para aparecer em qualquer chão
e = corta(E + '/fx_espinho.png', 44); q = Image.new('RGBA', (e.width + 12, 56), (0, 0, 0, 0)); q.paste(e, (6, 6)); al = np.asarray(q)[..., 3] / 255.0; d = ndimage.distance_transform_edt(al < .5); b = np.clip(3.2 - d, 0, 1); s = np.asarray(q).astype(np.float32) / 255; o = al + b * (1 - al); Image.fromarray((np.dstack([(s[..., :3] * al[..., None] + np.array((20, 6, 20)) / 255 * (b * (1 - al))[..., None]) / np.maximum(o, 1e-4)[..., None], o]).clip(0, 1) * 255).astype(np.uint8)).save(S + '/fx_espinho.png', optimize=True)
# três pedras lado a lado
L = [corta(E + '/fx_pedra%d.png' % k, 44) for k in range(3)]; q = Image.new('RGBA', (3 * 56, 56), (0, 0, 0, 0)); [q.paste(x.resize((min(52, x.width), 44)), (k * 56 + (56 - min(52, x.width)) // 2, 6)) for k, x in enumerate(L)]; q.save(S + '/fx_pedras.png', optimize=True)
# o chão rachado: raízes de luz que saem do centro e se dividem
N = 384; K = 3; R = np.random.RandomState(12); im = Image.new('L', (N * K, N * K), 0); dr = ImageDraw.Draw(im); C = N * K / 2


def racha(x, y, a0, comp, larg, nivel, guarda=None):
    """uma fenda que anda para fora, tremendo em volta da direção dela, e solta ramos"""
    a = a0
    while comp > 0 and larg > .6:
        p = R.uniform(9, 20) * K / 1.5; a = a0 + (a - a0) * .45 + R.normal(0, .30); x1, y1 = x + math.cos(a) * p, y + math.sin(a) * p; dr.line((x, y, x1, y1), fill=255, width=max(1, int(larg))); dr.ellipse((x1 - larg / 2, y1 - larg / 2, x1 + larg / 2, y1 + larg / 2), fill=255); x, y = x1, y1; comp -= p; larg *= .90 if nivel else .925
        if guarda is not None: guarda.append((math.hypot(x - C, y - C), x, y))
        if R.uniform() < .24 and nivel < 2: racha(x, y, a0 + R.choice((-1, 1)) * R.uniform(.45, .85), comp * .42, larg * .60, nivel + 1)


NR = 13; GU = []
for i in range(NR): a = i * 2 * math.pi / NR + R.uniform(-.11, .11); g = []; racha(C + math.cos(a) * 8 * K, C + math.sin(a) * 8 * K, a, C * (R.uniform(.84, .92) if i % 2 == 0 else R.uniform(.58, .74)), R.uniform(9, 12) * K / 1.5, 0, g); GU.append(g)
for raio, esp in ((.24, 5.0), (.46, 3.2)):      # as placas: fendas que ligam uma à outra, em anéis quebrados
    P = [min(g, key=lambda q: abs(q[0] - C * raio * R.uniform(.85, 1.15))) for g in GU]
    for i in range(NR):
        if R.uniform() < .80: (_, x0, y0), (_, x1, y1) = P[i], P[(i + 1) % NR]; mx, my = (x0 + x1) / 2 + R.normal(0, 4 * K), (y0 + y1) / 2 + R.normal(0, 4 * K); dr.line((x0, y0, mx, my, x1, y1), fill=255, width=int(esp * K / 1.5), joint='curve')
f = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(np.float32) / 255; y, x = np.mgrid[0:N, 0:N]; r = np.hypot(x - N / 2, y - N / 2) / (N / 2); f *= np.clip((1.0 - r) / .16, 0, 1); lar = ndimage.gaussian_filter(f, 7) * 1.7; med = ndimage.gaussian_filter(f, 2.2) * 1.2; esc = np.clip(ndimage.gaussian_filter(f, 3.2) * 1.8, 0, 1); q = np.clip(1.15 - r, 0, 1)[..., None]
quente = np.array((255, 236, 170)) * q + np.array((255, 120, 30)) * (1 - q); c = np.array((36, 10, 8)) * (1 - np.clip(f + med * .7, 0, 1))[..., None] + quente * np.clip(f + med * .7, 0, 1)[..., None]; halo = np.clip(lar, 0, 1)[..., None]; c = c * np.clip(esc + f, 0, 1)[..., None] + np.array((255, 96, 20)) * (1 - np.clip(esc + f, 0, 1))[..., None]; a = np.clip(np.maximum(np.maximum(f, esc * .95), lar * .55), 0, 1); Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8)).save(S + '/fx_rachadura.png', optimize=True)
# a onda: um aro de poeira com frente viva e cauda que some para dentro
N = 256; y, x = np.mgrid[0:N, 0:N].astype(np.float32); dx, dy = x - N / 2 + .5, y - N / 2 + .5; r = np.hypot(dx, dy) / (N / 2); an = np.arctan2(dy, dx); g = R.normal(0, 1, (64, 512)); g = ndimage.gaussian_filter(g, (2.0, 5.0), mode='wrap'); g /= np.abs(g).max(); tu = ndimage.map_coordinates(g, [np.clip(r * 60, 0, 63), (an / (2 * math.pi) + .5) * 511], order=1, mode='wrap'); fr = .88 + tu * .05; frente = np.exp(-((r - fr) / .030) ** 2); cauda = np.where(r < fr, np.exp(-((fr - r) / .20)), 0) * (.40 + .75 * np.clip(tu + .3, 0, 1)); a = np.clip(frente + cauda * .72, 0, 1) * np.clip((1.0 - r) / .04, 0, 1); c = np.array((255, 244, 220)) * frente[..., None] + np.array((236, 160, 90)) * (1 - frente[..., None]); Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8)).save(S + '/fx_onda.png', optimize=True)
# o rasgo: meia-lua que corta para a direita, com rastro
W, H = 132, 176; k = 4; y, x = np.mgrid[0:H * k, 0:W * k].astype(np.float32); cx, cy = 34 * k, H * k / 2; r = np.hypot(x - cx, (y - cy) * .98) / k; an = np.degrees(np.arctan2(y - cy, x - cx)); ap = np.clip(1 - (np.abs(an) / 84) ** 2.4, 0, 1); fora = 88.0; esp = 26 * ap ** .8; dentro = fora - esp; m = np.clip((fora - r) * .9, 0, 1) * np.clip((r - dentro) * .9, 0, 1) * (np.abs(an) < 84); t = np.clip((r - dentro) / np.maximum(esp, .1), 0, 1); c = np.zeros((H * k, W * k, 3), np.float32); pal = [(0, (70, 0, 34)), (.35, (190, 6, 66)), (.72, (255, 60, 110)), (.90, (255, 206, 214)), (1, (255, 250, 246))]
for i in range(3): c[..., i] = np.interp(t, [q[0] for q in pal], [q[1][i] for q in pal])
ra = np.where(r < dentro + 2, np.exp(-np.clip(dentro - r, 0, 99) / 17.0), 0) * ap * .62 * (.6 + .4 * np.sin(an * .42 + 1.3) ** 2); a = np.maximum(m, ra); c = c * (m / np.maximum(a, 1e-3))[..., None].clip(0, 1) + np.array((255, 30, 84)) * (1 - (m / np.maximum(a, 1e-3))[..., None].clip(0, 1)); im = Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8)).resize((W, H), Image.LANCZOS); im.save(S + '/fx_rasgo.png', optimize=True); print('golpes prontos')
