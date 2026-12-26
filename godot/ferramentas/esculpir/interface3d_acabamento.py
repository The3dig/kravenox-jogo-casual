# Do desenho grande ao ícone da interface: enquadra, aviva, dá nitidez e põe um contorno escuro macio, para ler bem de 20 a 60 pontos em cima de qualquer fundo.
#   python3 interface3d_acabamento.py PASTA [nome ...]        grava assets/ui/ic_NOME.png (192 x 192; os Ecos em assets/ecos/NOME.png)
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
P = sys.argv[1]; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets'); os.makedirs(G + '/ecos', exist_ok=True); T = 192
def le(f): a = np.asarray(Image.open(f)); return a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255)
def menor(a, w, h): p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); r = np.dstack([np.asarray(Image.fromarray(p[..., k].astype(np.float32)).resize((w, h), Image.LANCZOS)) for k in range(4)]); q = np.clip(r[..., 3:], 0, 1); return np.dstack([np.where(q > .004, r[..., :3] / np.maximum(q, 1e-4), 0), q]).clip(0, 1)
SAT = {'mao': 1.0, 'estrelaOuro': 1.25, 'essencia': 1.3, 'fragmento': 1.3}; LUZ = {'colecao': 1.35, 'jogos': 1.35, 'torre': 1.25, 'abismo': 1.15, 'bestiario': 1.15, 'horda': 1.2, 'caveira': .96, 'mao': 1.05, 'peledepedra': 1.15}
def icone(a, n, folga=.045):
    ys, xs = np.nonzero(a[..., 3] > .04); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = a.shape[:2]; k = T * (1 - 2 * folga) / max(h, w); r = menor(a, max(1, round(w * k)), max(1, round(h * k))); c = np.zeros((T, T, 4), np.float32); y, x = (T - r.shape[0]) // 2, (T - r.shape[1]) // 2; c[y:y + r.shape[0], x:x + r.shape[1]] = r
    rgb = c[..., :3]; g = (rgb @ np.array((.3, .59, .11), np.float32))[..., None]; rgb = (g + (rgb - g) * SAT.get(n, 1.16)) * LUZ.get(n, 1.05); rgb = np.clip(rgb, 0, 1); b = np.dstack([ndimage.gaussian_filter(rgb[..., q] * c[..., 3], 1.4) / np.maximum(ndimage.gaussian_filter(c[..., 3], 1.4), 1e-3) for q in range(3)]); rgb = np.clip(rgb + (rgb - b) * .55, 0, 1)
    al = c[..., 3]; fio = np.clip(ndimage.gaussian_filter(al, 1.7) * 2.1, 0, 1) * .88; som = np.clip(np.roll(ndimage.gaussian_filter(al, 5), 3, 0) * 1.25, 0, 1) * .50; h = np.maximum(fio, som); oa = al + h * (1 - al); esc = np.array((.035, .018, .055), np.float32); q = (rgb * al[..., None] + esc * (h * (1 - al))[..., None]) / np.maximum(oa, 1e-4)[..., None]; r = np.dstack([q, oa]).clip(0, 1); r[r[..., 3] < .012] = 0; return Image.fromarray((r * 255 + .5).astype(np.uint8), 'RGBA')
def recorte(arq, caixa, redondo=False):
    """um pedaço de uma figura do jogo (fração da altura dela), para os ícones que são retrato"""
    a = le(G + '/' + arq); ys, xs = np.nonzero(a[..., 3] > .04); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = a.shape[:2]; x0, y0, l = w / 2 + caixa[0] * h, caixa[1] * h, caixa[2] * h; c = np.zeros((round(l), round(l), 4), np.float32); X, Y = round(x0 - l / 2), round(y0); sx, sy = max(0, X), max(0, Y); ex, ey = min(w, X + round(l)), min(h, Y + round(l)); c[sy - Y:ey - Y, sx - X:ex - X] = a[sy:ey, sx:ex]; v, u = np.mgrid[0:c.shape[0], 0:c.shape[1]] / c.shape[0]; c[..., 3] *= np.clip((1.0 - v) / .16, 0, 1) if not redondo else np.clip((.5 - np.hypot(u - .5, v - .5)) / .10, 0, 1); return c
if __name__ == '__main__':
    N = sys.argv[2:] or [f[:-4] for f in sorted(os.listdir(P)) if f.endswith('.png')]; tot = 0
    for n in N:
        f = f'{G}/ecos/{n[4:]}.png' if n.startswith('eco_') else f'{G}/ui/ic_{n}.png'; icone(le(f'{P}/{n}.png'), n).save(f, optimize=True); tot += os.path.getsize(f)
    # retratos: o Gigante, as formas (o Kravenox em chamas) e os olhos de brasa
    if not sys.argv[2:]:
        for n, a in (('colosso', recorte('arte/gigante.png', (0, .0, .52))), ('formas', recorte('arte/kravenox.png', (0, -.02, .62))), ('olhosdebrasa', recorte('arte/kravenox.png', (0, .17, .30), True))): icone(a, n, .03).save(f'{G}/ui/ic_{n}.png', optimize=True); tot += os.path.getsize(f'{G}/ui/ic_{n}.png')
    print(len(N), 'ícones,', tot // 1024, 'KB')
