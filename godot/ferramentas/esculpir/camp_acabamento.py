# As fotos do acampamento (salas3d.py: camp, obra_*) viram assets/camp/*.webp.     python3 camp_acabamento.py PASTA
# camp: a clareira com o céu da noite por trás (o mesmo do Colosso) e beiradas que somem dos lados, para as telas largas. Construções: 320 x 320 com contorno escuro macio.
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
P = sys.argv[1]; sys.argv = sys.argv[:2]; from salas3d_acabamento import le, menor, vivo, nitido
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets'); G = A + '/camp'; os.makedirs(G, exist_ok=True); tot = 0
def grava(a, n, q): 
    a = a.copy(); a[a[..., 3] < .01] = 0; f = f'{G}/{n}.webp'; Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f, quality=q, method=6); return os.path.getsize(f)
for f in sorted(os.listdir(P)):
    if not f.endswith('.png'): continue
    n = f[:-4]; a = le(P + '/' + f)
    if n == 'camp':
        w, h = 1080, 990; a = nitido(vivo(menor(a, w, h), 1.10, 1.30), 1.2, .45); c = Image.open(A + '/salas/ceu.webp').convert('RGB'); k = w / c.width; c = np.asarray(c.transpose(Image.FLIP_LEFT_RIGHT).resize((w, round(c.height * k)), Image.LANCZOS)).astype(np.float32) / 255; y0 = int(c.shape[0] * float(os.environ.get('CEU_Y', '.17'))); ceu = np.zeros((h, w, 3), np.float32); t = min(h, c.shape[0] - y0); ceu[:t] = c[y0:y0 + t]; y = np.linspace(0, 1, h)[:, None, None]; ceu = ceu * (.78 - .35 * np.clip((y - .25) / .3, 0, 1)); al = a[..., 3:]
        nevoa = np.exp(-((y - .375) / .07) ** 2) * np.array((.30, .17, .46), np.float32) * .55; b = a[..., :3] * al + ceu * (1 - al); b = 1 - (1 - b) * (1 - nevoa * (.45 + .55 * (1 - al))); x = np.linspace(0, 1, w)[None, :]; alfa = np.clip(np.minimum(x, 1 - x) / .045, 0, 1) * np.ones((h, 1)); tot += grava(np.dstack([b, alfa]).astype(np.float32), n, 86)
    elif n.startswith('obra_'):
        a = nitido(vivo(menor(a, 320, 320), 1.10, 1.04), 1.0, .5); al = a[..., 3]; g = np.clip(ndimage.gaussian_filter(al, 1.5) * 2.0, 0, 1) * .75; oa = al + g * (1 - al); e = np.array((.03, .015, .05), np.float32); a = np.dstack([(a[..., :3] * al[..., None] + e * (g * (1 - al))[..., None]) / np.maximum(oa, 1e-4)[..., None], oa]); tot += grava(a, n[5:], 88)
print(tot // 1024, 'KB')
# a caixa de cada figura dentro do quadro (0 a 1), para o jogo enquadrar a miniatura: cole em CAIXA_OBRA (scripts/jogo.gd)
L = []
for f in sorted(os.listdir(G)):
    if f.endswith('.webp') and f != 'camp.webp': b = Image.open(G + '/' + f).getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); L.append('"%s": Rect2(%.3f, %.3f, %.3f, %.3f)' % (f[:-5], b[0] / 320, b[1] / 320, (b[2] - b[0]) / 320, (b[3] - b[1]) / 320))
print('const CAIXA_OBRA := {' + ', '.join(L) + '}')
