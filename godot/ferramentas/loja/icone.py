"""Ícone do app (1024 e 512) a partir da foto da estátua 3D do Kravenox.
Uso: python3 icone.py  (de dentro de godot/ferramentas/loja). A estátua fica no
repositório kravenox (3d/kravenox-3d-sem-base.jpg)."""
import numpy as np, os, sys
from PIL import Image, ImageFilter
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, '../..')
FOTO = sys.argv[1] if len(sys.argv) > 1 else '/home/user/kravenox/3d/kravenox-3d-sem-base.jpg'
f = np.asarray(Image.open(FOTO).convert('RGB')).astype(np.float32) / 255
rec = Image.open(os.path.join(AQUI, 'recorte-original.png')).convert('RGBA')   # o recorte antigo diz onde ficam as bordas
H, W = f.shape[:2]; lum = f.mean(2)
# acha onde o recorte pequeno encaixa na foto grande (pelos olhos vermelhos)
def olhos(img):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]; m = (r > .55) & (r > g * 1.9) & (r > b * 1.9); y, x = np.nonzero(m); return x.mean(), y.mean(), x.max() - x.min()
xr, yr, lr = olhos(np.asarray(rec.convert('RGB')).astype(np.float32) / 255); xf, yf, lf = olhos(f); e = lf / lr
a = rec.split()[3].resize((int(rec.width * e), int(rec.height * e)), Image.LANCZOS); masc = np.zeros((H, W), np.float32)
x0, y0 = int(xf - xr * e), int(yf - yr * e); aa = np.asarray(a).astype(np.float32) / 255
ys, xs = max(0, y0), max(0, x0); ye, xe = min(H, y0 + aa.shape[0]), min(W, x0 + aa.shape[1]); masc[ys:ye, xs:xe] = aa[ys - y0:ye - y0, xs - x0:xe - x0]
masc = np.clip((nd.gaussian_filter(masc, 2.2) - .42) / .2, 0, 1)
print('escala %.2f' % e)
# clareia o corpo e acende os olhos
hsv = f.max(2) - f.min(2); verm = (f[..., 0] > .3) & (f[..., 0] > f[..., 1] * 1.7)
corpo = np.clip(lum[..., None] * 2.9, 0, 1) ** .82 * np.array([.78, .72, .88]); corpo = np.where(verm[..., None], np.clip(f * np.array([1.35, 1.0, .9]), 0, 1), corpo)
dentro = nd.gaussian_filter(masc, 9); beira = np.clip(masc * (1 - dentro) * 2.3, 0, 1)
gy, gx = np.gradient(nd.gaussian_filter(masc, 7)); n = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
esq = np.clip((-gx * .75 - gy * .65) / n * -1, 0, 1); dirr = np.clip((gx * .8 - gy * .5) / n * -1, 0, 1)
corpo = corpo + beira[..., None] * (esq[..., None] * np.array([1.0, .30, .16]) * 1.25 + dirr[..., None] * np.array([.55, .28, 1.0]) * .9)
def monta(T, zoom, cy, saida, moldura=False):
    lado = W / zoom; cx = xf; top = yf - lado * cy; caixa = (cx - lado / 2, top, cx + lado / 2, top + lado)
    def corta(m):
        im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)); return np.asarray(im.transform((T, T), Image.EXTENT, caixa, Image.BICUBIC)).astype(np.float32) / 255
    c, m = corta(corpo), corta(masc)[..., None]
    y, x = np.mgrid[0:T, 0:T] / T; d = np.hypot(x - .5, y - .46); an = np.arctan2(y - .46, x - .5)
    fundo = np.exp(-(d / .40) ** 2)[..., None] * np.array([1.0, .22, .13]) + np.exp(-(d / .72) ** 2)[..., None] * np.array([.42, .03, .12]) + np.array([.07, .02, .08])
    raio = (np.sin(an * 14 + .4) > .25) * np.clip(d * 1.8, 0, 1) * np.exp(-(d / .62) ** 2); fundo += raio[..., None] * np.array([.36, .10, .05])
    r = np.random.default_rng(4)
    for _ in range(46):
        px, py, s = r.random() * T, r.random() * T, r.uniform(1.4, 5.2) * T / 1024; k = np.exp(-(((x * T - px) ** 2 + (y * T - py) ** 2) / (2 * s * s)))[..., None]; fundo = fundo + k * np.array([1.0, .62, .22]) * r.uniform(.4, 1)
    sombra = nd.gaussian_filter(m[..., 0], T * .02)[..., None]; fundo = fundo * (1 - .55 * sombra)
    out = fundo * (1 - m) + c * m
    brilho = nd.gaussian_filter(np.clip(c[..., 0] * m[..., 0] - .75, 0, 1) * (c[..., 0] > c[..., 1] * 1.8), T * .028)[..., None]; out = out + brilho * np.array([1.0, .16, .08]) * 1.7
    vin = np.clip(1 - (np.maximum(d - .42, 0) * 1.5), .35, 1)[..., None]; out = np.clip(out * vin, 0, 1)
    Image.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2)).save(saida)
monta(1024, 1.42, .50, os.path.join(G, 'icone-1024.png'))
Image.open(os.path.join(G, 'icone-1024.png')).resize((512, 512), Image.LANCZOS).convert('RGBA').save(os.path.join(G, 'icone.png'))
# primeiro plano do ícone adaptável do Android: a figura menor, com folga
monta(432, .98, .50, os.path.join(G, 'icone-android-432.png'))

# ---- o Kravenox de frente do jogo, em alta (480 x 600; antes era 240 x 300)
def recorta(m): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).transform((480, 600), Image.EXTENT, (x0, y0, x0 + aa.shape[1], y0 + aa.shape[0]), Image.BICUBIC, )).astype(np.float32) / 255
al = recorta(masc)
lit = corpo * .80 + beira[..., None] * esq[..., None] * np.array([.25, .02, .0])
Image.fromarray((np.dstack([recorta(lit), al]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(G, 'assets/arte/kravenox.png'))
esc = np.where(verm[..., None], f, np.clip(f * 1.12, 0, 1))
Image.fromarray((np.dstack([recorta(esc), al]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(AQUI, 'kravenox-escuro.png'))
print('kravenox em alta pronto')

# ---- a figura em alta, sem fundo, para os cartazes das lojas (não vai para o jogo)
if len(sys.argv) > 2:
    figura = np.dstack([np.clip(corpo * .92 + beira[..., None] * esq[..., None] * np.array([.35, .05, .0]), 0, 1), masc]); ys, xs = np.nonzero(masc > .02)
    Image.fromarray((figura * 255).astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save(sys.argv[2]); print('cartaz', sys.argv[2])
