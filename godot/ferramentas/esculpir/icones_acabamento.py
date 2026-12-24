# icones_acabamento.py PASTA SAIDA [nomes...] : cor mais cheia, contorno escuro, sombra e 192 pontos (assets/ui/ic_*.png)
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
E, S = sys.argv[1:3]; N = sys.argv[3:] or ['garras', 'espinhos', 'raio', 'esmagamento', 'rasgo', 'cristal', 'passo', 'corrida', 'escudo', 'fonte']; LADO = 192
for n in N:
    im = Image.open(f'{E}/ic_{n}.png').convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; rgb = a[..., :3] / np.maximum(al[..., None], 1e-3) * np.minimum(1, al[..., None] * 1e3) if False else a[..., :3]
    c = rgb.mean(2, keepdims=True); rgb = np.clip(c + (rgb - c) * 1.22, 0, 1); rgb = np.clip((rgb - .5) * 1.10 + .5, 0, 1); y, x = np.where(al > .05); m = max(x.max() - x.min(), y.max() - y.min()); k = im.width / 576; f = np.dstack([rgb, al]); f = f[y.min():y.max() + 1, x.min():x.max() + 1]
    g = Image.fromarray((f * 255).astype(np.uint8)); u = LADO * .845 / max(g.size); g = g.resize((max(1, round(g.width * u)), max(1, round(g.height * u))), Image.LANCZOS); q = Image.new('RGBA', (LADO, LADO), (0, 0, 0, 0)); q.paste(g, ((LADO - g.width) // 2, (LADO - g.height) // 2 - 2)); al = np.asarray(q)[..., 3] / 255.0
    d = ndimage.distance_transform_edt(al < .5); borda = np.clip(4.6 - d, 0, 1); som = ndimage.gaussian_filter(np.roll(borda, 5, 0), 4.0) * .55; base = np.zeros((LADO, LADO, 4), np.float32); ab = np.maximum(borda, som); base[..., :3] = np.array((18, 8, 22)) / 255; base[..., 3] = ab; s = np.asarray(q).astype(np.float32) / 255; sa = s[..., 3:]; o = sa + base[..., 3:] * (1 - sa); cor = (s[..., :3] * sa + base[..., :3] * base[..., 3:] * (1 - sa)) / np.maximum(o, 1e-4)
    if n == 'espinhos':      # halo vermelho por fora do contorno: num piso escuro os espinhos pretos sumiam
        h = np.clip(ndimage.gaussian_filter((o[..., 0] > .5).astype(np.float32), 5.0) * 1.5, 0, 1)[..., None] * .85; o2 = o + h * (1 - o); cor = (cor * o + np.array((255, 38, 44)) / 255 * h * (1 - o)) / np.maximum(o2, 1e-4); o = o2
    Image.fromarray((np.dstack([cor, o]).clip(0, 1) * 255).astype(np.uint8)).save(f'{S}/ic_{n}.png', optimize=True)
print('ícones prontos:', ' '.join(N))
