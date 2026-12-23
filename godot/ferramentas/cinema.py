# Imagens leves da abertura animada (assets/cine): o Kravenox em contraluz (corpo inteiro e
# olhos separados), o Thornox recortado da estátua original e os cenários dos chefes, pequenos
# e desfocados (ficam atrás deles, então ninguém nota).
# python3 cinema.py ESTATUA_DO_THORNOX.jpg   (kravenox/3d/thornox-estatua-base.jpg)
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as nd, signal
A = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(A, '..'); S = os.path.join(G, 'assets', 'cine'); os.makedirs(S, exist_ok=True)
f32 = lambda im: np.asarray(im, np.float32) / 255
def grava(x, nome): Image.fromarray((x.clip(0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(S, nome), optimize=True); print(nome, x.shape[1], 'x', x.shape[0])
def afia(rgb, *v):
    im = Image.fromarray((rgb.clip(0, 1) * 255).astype(np.uint8))
    for r, p in v: im = im.filter(ImageFilter.UnsharpMask(r, p, 1))
    x = f32(im); return x + np.random.default_rng(4).normal(0, 1, x.shape[:2])[..., None] * .010 * (1 - x)   # grão fino

for nome, mundo, brilho, cor in (('coisa', 2, .95, 1.15), ('devorador', 12, .85, 1.1), ('reivazio', 9, .95, 1.1), ('gigante', 13, .90, 1.05)):
    m = Image.open(os.path.join(G, 'assets', 'fundos', 'mundo-%02d.jpg' % mundo)).convert('RGB').resize((324, 554), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.6))
    ImageEnhance.Color(ImageEnhance.Brightness(m).enhance(brilho)).enhance(cor).save(os.path.join(S, 'fundo-%s.jpg' % nome), quality=82, optimize=True)

# ---- Kravenox: a figura do cartaz, um pouco mais nítida; os olhos também sozinhos, para acenderem no escuro
k = f32(Image.open(os.path.join(A, 'loja', 'figura.png')).convert('RGBA')); h, w = k.shape[:2]; x = afia(k[..., :3], (2.4, 70), (1.0, 45)); grava(np.dstack([x, k[..., 3]]), 'figura.png')
verm = (k[..., 0] > .55) & (k[..., 1] < .30) & (k[..., 2] < .30) & (k[..., 3] > .9) & (np.arange(h)[:, None] < h * .45) & (np.abs(np.arange(w)[None] / w - .5) < .26)
lb, q = nd.label(nd.binary_opening(verm, iterations=2)); t = nd.sum(verm, lb, range(1, q + 1)); bons = np.isin(lb, 1 + np.argsort(t)[-2:]); m = nd.gaussian_filter(nd.binary_dilation(bons, iterations=2).astype(np.float32), 2.2)
ys, xs = np.nonzero(bons); y0, y1, x0, x1 = ys.min() - 14, ys.max() + 15, xs.min() - 14, xs.max() + 15; o = x[y0:y1, x0:x1].copy(); o[..., 0] = np.maximum(o[..., 0], .85 * m[y0:y1, x0:x1]); grava(np.dstack([o, m[y0:y1, x0:x1]]), 'olhos.png')
print('   olhos na figura (x, y, largura, altura):', [round(float(v), 4) for v in (x0 / w, y0 / h, (x1 - x0) / w, (y1 - y0) / h)], 'centros', [(round(float(xs[c].mean()) / w, 3), round(float(ys[c].mean()) / h, 3)) for c in (xs < xs.mean(), xs >= xs.mean())])

# ---- Thornox: o recorte pequeno do jogo acha a pose na foto da estátua; a cor acerta a borda em alta
if len(sys.argv) > 1:
    foto = f32(Image.open(sys.argv[1]).convert('RGB')); peq = f32(Image.open(os.path.join(G, 'assets', 'arte', 'thornox.png')).convert('RGBA')); H, W = foto.shape[:2]
    # onde e em que tamanho o recorte encaixa: correlação da máscara com o azul da foto, em baixa
    azul = ((foto[..., 2] - foto[..., 0]) > .10).astype(np.float32); face = np.zeros_like(azul); melhor = (-9,)
    e0 = 256 / W; az = f32(Image.fromarray((azul * 255).astype(np.uint8)).resize((256, int(H * e0)), Image.BOX))
    corpo = ((peq[..., 2] - peq[..., 0]) > .06) * peq[..., 3]
    for larg in np.arange(120, 246, 2):
        a = f32(Image.fromarray((corpo * 255).astype(np.uint8)).resize((int(larg), int(round(larg * peq.shape[0] / peq.shape[1]))), Image.BOX))
        if a.shape[0] >= az.shape[0]: continue
        z = a - a.mean(); c = signal.fftconvolve(az, z[::-1, ::-1], mode='valid') / np.sqrt((z ** 2).sum())
        if c.size and c.max() > melhor[0]: i = np.unravel_index(c.argmax(), c.shape); melhor = (c.max(), larg, i[1], i[0], a.shape)
    _, larg, px, py, (ah, aw) = melhor; e = larg / e0 / peq.shape[1]; X, Y = int(px / e0), int(py / e0); T = (int(peq.shape[1] * e), int(peq.shape[0] * e)); print('   encaixe:', larg, 'escala %.2f' % e, 'em', X, Y, 'de', T)
    al = np.zeros((H, W), np.float32); z = f32(Image.fromarray((peq[..., 3] * 255).astype(np.uint8)).resize(T, Image.BICUBIC)); hh, ww = min(T[1], H - Y), min(T[0], W - X); al[Y:Y + hh, X:X + ww] = z[:hh, :ww]
    fora, dentro = nd.binary_dilation(al > .5, iterations=9), nd.binary_erosion(al > .5, iterations=12)
    sat = foto[..., 2] - foto[..., 0]; cor = np.clip((nd.gaussian_filter(sat, .8) - .05) / .09, 0, 1)      # o papel não tem azul
    m = np.where(dentro, 1, np.where(fora, cor, 0)); m = nd.binary_fill_holes(m > .5) & fora; disco = np.hypot(*np.mgrid[-7:8, -7:8]) < 7; m = nd.binary_opening(m, disco); lb, q = nd.label(m); m = lb == 1 + np.argmax(nd.sum(m, lb, range(1, q + 1))); a = np.clip(nd.gaussian_filter(m.astype(np.float32), 1.3) * 1.5 - .35, 0, 1)
    ys, xs = np.nonzero(a > .02); y0, y1, x0, x1 = ys.min() - 3, ys.max() + 4, xs.min() - 3, xs.max() + 4; c, a = foto[y0:y1, x0:x1], a[y0:y1, x0:x1]
    # contraluz: o corpo cai na sombra azul e só a borda (e os olhos) pegam a luz
    d = nd.gaussian_filter(nd.distance_transform_edt(a > .5), 1.6); s = nd.gaussian_filter(a, 13); gy, gx = np.gradient(s); g = np.sqrt(gx ** 2 + gy ** 2) + 1e-6; lum = c @ np.array([.3, .59, .11], np.float32)
    def luz(ang, larg): return np.clip(-(gx * np.cos(ang) + gy * np.sin(ang)) / g, 0, 1) ** 1.5 * np.exp(-d / larg) * (a > .3)
    det = np.clip(lum / (nd.gaussian_filter(lum, 14) + .05), .6, 1.5); sombra = np.dstack([lum * .16, lum * .25, lum * .42]) * det[..., None] * 1.05
    base = np.clip((ys.max() - 60 - np.arange(y0, y1)) / 160, 0, 1)[:, None]      # a luz some perto do chão
    L1, L2 = (luz(np.deg2rad(-60), 9) + .30 * luz(np.deg2rad(-20), 22)) * base, (luz(np.deg2rad(200), 8) + .30 * luz(np.deg2rad(215), 20)) * base
    L1, L2 = nd.gaussian_filter(L1, 1.0), nd.gaussian_filter(L2, 1.0)
    x = sombra + L1[..., None] * det[..., None] * np.array([.62, .92, 1.0]) * 1.55 + L2[..., None] * det[..., None] * np.array([.22, .50, 1.0]) * 1.35
    e = 760 / x.shape[0]; t = (int(x.shape[1] * e), 760); up = np.dstack([x * a[..., None], a]); up = np.stack([np.asarray(Image.fromarray(up[..., i].astype(np.float32), 'F').resize(t, Image.LANCZOS)) for i in range(4)], 2); al = up[..., 3:].clip(0, 1)
    grava(np.dstack([afia((up[..., :3] / np.maximum(al, 1e-3)), (1.2, 50)), al[..., 0]]), 'thornox.png')
