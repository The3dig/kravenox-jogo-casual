# Junta as fotos de auras3d.py: assets/auras/NOME.png (384 x 256: o círculo em 0,0 com 256; a peça em pé em 256,0 com 128; as que voam em 256,128 e 320,128 com 64)
# e assets/molduras/NOME.png (176 x 176; o quadro fica no miolo de 149).      python3 auras3d_acabamento.py PASTA
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
P = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets'); os.makedirs(R + '/auras', exist_ok=True); os.makedirs(R + '/molduras', exist_ok=True)
def le(f): a = np.asarray(Image.open(f)).astype(np.float32); return a / (65535 if a.max() > 255 else 255)
def menor(a, n):
    p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); r = np.dstack([np.asarray(Image.fromarray(p[..., k]).resize((n, n), Image.LANCZOS)) for k in range(4)]); q = np.clip(r[..., 3:], 0, 1); return np.dstack([np.where(q > .004, r[..., :3] / np.maximum(q, 1e-4), 0), q]).clip(0, 1)
def vivo(a, sat=1.22, luz=1.06): c = a[..., :3]; g = (c @ np.array((.3, .59, .11), np.float32))[..., None]; return np.dstack([np.clip((g + (c - g) * sat) * luz, 0, 1), a[..., 3]])
def clarao(a, raio, forca):
    """a luz da peça vaza em volta dela: um brilho macio da mesma cor, por baixo"""
    al = a[..., 3]; w = ndimage.gaussian_filter(al, raio); c = np.dstack([ndimage.gaussian_filter(a[..., k] * al, raio) for k in range(3)]) / np.maximum(w, 1e-4)[..., None]; h = np.clip(w * forca, 0, .85); o = al + h * (1 - al); q = (a[..., :3] * al[..., None] + c * (h * (1 - al))[..., None]) / np.maximum(o, 1e-4)[..., None]; return np.dstack([q, o]).clip(0, 1)
def grava(a, f): a = a.copy(); a[a[..., 3] < .012] = 0; Image.fromarray((a * 255 + .5).astype(np.uint8), 'RGBA').save(f, optimize=True); print(os.path.basename(f), os.path.getsize(f) // 1024, 'KB')
for f in sorted(os.listdir(P)):
    if f.endswith('-sigilo.png'):
        n = f[:-11]; o = np.zeros((256, 384, 4), np.float32); solido = n in ('tinta', 'magma')
        o[:, :256] = clarao(vivo(menor(le(P + '/' + f), 256)), 7, .55 if solido else 1.15); o[:128, 256:] = clarao(vivo(menor(le(f'{P}/{n}-a.png'), 128)), 5, .45)
        for k, x in (('b', 256), ('c', 320)): o[128:192, x:x + 64] = clarao(vivo(menor(le(f'{P}/{n}-{k}.png'), 64)), 4, .6)
        grava(o, f'{R}/auras/{n}.png')
    elif f.startswith('moldura-') and f.endswith('.png'): grava(clarao(vivo(menor(le(P + '/' + f), 176), 1.15), 5, .40), f'{R}/molduras/{f[8:]}')
