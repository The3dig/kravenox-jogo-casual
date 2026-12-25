# Deixa o jogo mais leve para baixar: guarda a transparência das artes em menos degraus (o WebP guarda a transparência sem perdas, e
# um brilho suave pesa mais do que o próprio desenho). Com passo 4 não se vê diferença; nas figuras pequenas da luta, 8 ou 16.
#   python3 ferramentas/enxugar_alfa.py          pode rodar de novo quando quiser: o que já foi enxugado não muda
import glob, os
from multiprocessing import Pool
import numpy as np
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)) + '/../assets/'
REGRAS = (('skins/*/anda.png', 16), ('irmaos/corre/*.png', 16), ('irmaos/*-p.png', 8), ('trajes/*-p.png', 8), ('irmaos/*.png', 4), ('trajes/*.png', 4), ('mascotes/*.png', 4), ('cenas/*.png', 4), ('arte/*.png', 4), ('formas/*.png', 4))


def enxuga(fp):
    f, p = fp; im = Image.open(f)
    if im.mode != 'RGBA': return 0
    a = np.asarray(im); al = a[..., 3].astype(float); q = np.round(al / p) * p; q[q >= 252] = 255; q[al < p / 2] = 0; q = q.astype(np.uint8)
    if (q == a[..., 3]).all(): return 0
    b = a.copy(); b[..., 3] = q; b[q == 0] = 0; Image.fromarray(b).save(f, optimize=True); return 1


if __name__ == '__main__':
    T = {}
    for g, p in REGRAS:
        for f in glob.glob(A + g): T.setdefault(f, p)
    with Pool(4) as pool: print(sum(pool.map(enxuga, T.items())), 'artes enxugadas de', len(T))
