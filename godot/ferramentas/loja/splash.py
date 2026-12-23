"""Tela de carregamento (splash.png): a cratera, o logo novo e o Kravenox em alta."""
import os, numpy as np
from PIL import Image, ImageFilter
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); W, H = 720, 1560   # comprida como os celulares; nas telas mais curtas, some um pouco de cima e de baixo
f = Image.open(f'{G}/assets/arte/cratera.png').convert('RGB'); e = max(W / f.width, H / f.height); f = f.resize((int(f.width * e) + 1, int(f.height * e) + 1), Image.LANCZOS)
f = f.crop(((f.width - W) // 2, (f.height - H) // 2, (f.width - W) // 2 + W, (f.height - H) // 2 + H)); a = np.asarray(f).astype(np.float32) / 255
y, x = np.mgrid[0:H, 0:W]; d = np.hypot((x - W / 2) / W, (y - H * .585) / H * 1.2)
a = a * .62 * np.clip(1.25 - d * .9, .25, 1)[..., None] + np.exp(-(d / .26) ** 2)[..., None] * np.array([.62, .07, .07])
o = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def cola(nome, larg, cx, cy):
    im = Image.open(nome).convert('RGBA'); im = im.resize((larg, int(im.height * larg / im.width)), Image.LANCZOS); o.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
cola(f'{G}/assets/ui/pedestal.png', 420, W / 2, 1186); cola(f'{G}/assets/arte/kravenox.png', 392, W / 2, 916); cola(f'{G}/assets/ui/logo.png', 610, W / 2, 400)
o.convert('RGB').quantize(230, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(f'{G}/splash.png', optimize=True); print(os.path.getsize(f'{G}/splash.png') // 1024, 'KB')
