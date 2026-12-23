# Recorta e comprime as peças fotografadas por pecas.gd para a tela de carregamento do site.
# python3 pecas.py PASTA   -> tela/*.webp, tela/fundo.jpg e as medidas (em pontos do jogo) em tela/medidas.json
import sys, os, json
import numpy as np
from PIL import Image
P = sys.argv[1]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tela'); os.makedirs(S, exist_ok=True)
E = 2.0; ALT = 1040.0      # 960 x 2080: dois pixels por ponto
ANCORA = {'logo': (240, 150 + (ALT - 820) * .25), 'figura': (240, ALT - 250), 'barra': (80, ALT - 172)}; M = {}
for nome, lingua, q in (('logo', 'pt', 88), ('logo', 'en', 88), ('figura', 'pt', 86), ('barra', 'pt', 90)):
    a = np.asarray(Image.open(f'{P}/{nome}-{lingua}.png').convert('RGBA')).astype(np.float32) / 255
    al = a[..., 3]; ys, xs = np.nonzero(al > .012); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; a = a[y0:y1, x0:x1]; al = a[..., 3:]
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-3), 0).clip(0, 1)      # a foto vem com a cor já multiplicada pela transparência
    f = f'{nome}-{lingua}.webp' if nome == 'logo' else f'{nome}.webp'
    Image.fromarray((np.dstack([rgb, al]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{S}/{f}', quality=q, method=6, alpha_quality=95)
    ax, ay = ANCORA[nome]; M[f] = [round(x0 / E - ax, 2), round(y0 / E - ay, 2), round((x1 - x0) / E, 2), round((y1 - y0) / E, 2)]
Image.open(f'{P}/fundo-pt.png').convert('RGB').resize((720, 1560), Image.LANCZOS).save(f'{S}/fundo.jpg', quality=80, optimize=True, progressive=True)
json.dump(M, open(f'{S}/medidas.json', 'w'), indent=1)
for f in sorted(os.listdir(S)): print('%6d %s' % (os.path.getsize(f'{S}/{f}'), f), M.get(f, ''))
