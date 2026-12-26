# As fotos de salas3d.py viram assets/salas/*.webp.     python3 salas3d_acabamento.py PASTA [nome ...]
# Chãos: cor um pouco mais viva, beirada que some (horda e clareira, para emendar no fundo das telas largas). Peças: recortadas no quadrado e com contorno escuro macio.
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
P = sys.argv[1]; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'salas'); os.makedirs(G, exist_ok=True)
CHAO = {'horda': (896, 1.12, 1.18), 'clareira': (768, 1.10, 1.22), 'masmorra': (768, 1.14, 1.16), 'cripta': (768, 1.05, 1.14), 'templo': (768, 1.10, 1.22), 'quarto': (768, 1.10, 1.10), 'campo': (900, 1.05, 1.05), 'ceu': (720, 1.05, 1.10)}
PECA = {'torre0': 320, 'torre1': 320, 'torre2': 320, 'portao0': 272, 'portao1': 272, 'pilar_masmorra': 224, 'pilar_cripta': 224, 'pilar_templo': 224, 'estacas0': 144, 'estacas1': 144, 'porta0': 256, 'porta1': 256, 'porta2': 256, 'pedestal': 192, 'meteoro': 288, 'cristais': 224, 'impacto_a': 288, 'impacto_b': 288}
def le(f): a = np.asarray(Image.open(f)); return a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255)
def menor(a, w, h): p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); r = np.dstack([np.asarray(Image.fromarray(p[..., k].astype(np.float32)).resize((w, h), Image.LANCZOS)) for k in range(4)]); q = np.clip(r[..., 3:], 0, 1); return np.dstack([np.where(q > .004, r[..., :3] / np.maximum(q, 1e-4), 0), q]).clip(0, 1)
def vivo(a, sat, luz): c = a[..., :3]; g = (c @ np.array((.3, .59, .11), np.float32))[..., None]; return np.dstack([np.clip((g + (c - g) * sat) * luz, 0, 1), a[..., 3]])
def nitido(a, r=1.2, f=.5): b = np.dstack([ndimage.gaussian_filter(a[..., q], r) for q in range(3)]); return np.dstack([np.clip(a[..., :3] + (a[..., :3] - b) * f, 0, 1), a[..., 3]])
def grava(a, n, q=90): a = a.copy(); a[a[..., 3] < .01] = 0; im = Image.fromarray((a * 255 + .5).astype(np.uint8), 'RGBA'); im = im if a[..., 3].min() < .99 else im.convert('RGB'); f = f'{G}/{n}.webp'; im.save(f, quality=q, method=6); return os.path.getsize(f)
if __name__ == '__main__':
    tot = 0
    for f in sorted(os.listdir(P)):
        n = f[:-4]
        if not f.endswith('.png') or (sys.argv[2:] and n not in sys.argv[2:]): continue
        a = le(P + '/' + f)
        if n in CHAO:
            w, sat, luz = CHAO[n]; a = nitido(vivo(menor(a, w, round(a.shape[0] * w / a.shape[1])), sat, luz)); h = a.shape[0]
            if n in ('horda', 'clareira'): x = np.linspace(0, 1, w); a[..., 3] *= np.clip(np.minimum(x, 1 - x) / .05, 0, 1)[None]
            if n == 'campo': y = np.linspace(0, 1, h); a[..., 3] *= np.clip(y / .05, 0, 1)[:, None]
            tot += grava(a, n, 88)
        elif n == 'feixe': tot += grava(vivo(menor(a, 96, 216), 1.2, 1.1), n)
        elif n in PECA:
            t = PECA[n]; a = nitido(vivo(menor(a, t, t), 1.12, 1.06), 1.0, .5)
            if not n.startswith('impacto'): al = a[..., 3]; h = np.clip(ndimage.gaussian_filter(al, 1.6) * 2.0, 0, 1) * .75; oa = al + h * (1 - al); e = np.array((.03, .015, .05), np.float32); a = np.dstack([(a[..., :3] * al[..., None] + e * (h * (1 - al))[..., None]) / np.maximum(oa, 1e-4)[..., None], oa]).clip(0, 1)
            tot += grava(a, n)
    print(tot // 1024, 'KB')
