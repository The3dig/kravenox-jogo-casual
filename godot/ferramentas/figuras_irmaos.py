# As figuras da família (Thornox, Lyra, Seraphyne, Erya e a Mãe) para o Quadros do Cisma, a partir das fotos do modelo 3D.
# As fotos saem dos programas do kit (kravenox-jogar/kit-kravenox/herois/fonte):
#   python lyra_formas.py --forma=N --saida=FOTOS/lyra/N --vistas=tres --cima=2 --w=1000
#   python3 figuras_irmaos.py thornox=PASTA lyra=PASTA seraphyne=PASTA erya=PASTA mae=PASTA      (cada PASTA tem 0..9/tres.png)
# Grava godot/assets/irmaos/<quem>-<n>.png (grande), <quem>-<n>-p.png (para a luta) e dados/irmaos.json com o
# retângulo de cada uma: x, y, largura e altura em centésimos de unidade da escultura, com os pés em (0, 0).
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); S = P + '/assets/irmaos'; os.makedirs(S, exist_ok=True)
U = 1000 / 11.2; CX, PE = 500, 500 + 4.60 * np.cos(np.radians(2)) * U; COR = {'thornox': (0, 2), 'lyra': (2, 0), 'seraphyne': (2, 1), 'erya': (1, 0), 'mae': (0, 1)}; T = {}
for a in sys.argv[1:]:
    quem, pasta = a.split('='); T[quem] = []
    for n in range(10):
        c = np.asarray(Image.open(f'{pasta}/{n}/tres.png').convert('RGBA')).astype(np.float32) / 255; al, rgb = c[..., 3:], c[..., :3] * c[..., 3:]; i, j = COR[quem]; lum = rgb @ np.array([.3, .59, .11], np.float32); ac = rgb * (np.clip((rgb[..., i] - rgb[..., j] - .26) / .22, 0, 1) * np.clip((lum - .22) / .2, 0, 1))[..., None]
        def borra(x, r): return ndimage.gaussian_filter(x, (r, r, 0), mode='constant')
        luz = borra(ac, 5) * .50 + borra(ac, 16) * .62; cor = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - np.clip(luz, 0, 1)); alfa = np.clip(np.maximum(al[..., 0], 1 - (1 - al[..., 0]) * (1 - luz.max(2))), 0, 1); reto = np.where(alfa[..., None] > 1e-3, cor / np.maximum(alfa[..., None], 1e-3), 0); m = Image.fromarray((np.dstack([reto, alfa]).clip(0, 1) * 255).astype(np.uint8), 'RGBA'); b = m.point(lambda v: v).getchannel('A').point(lambda v: 255 if v > 9 else 0).getbbox(); b = (max(0, b[0] - 3), max(0, b[1] - 3), min(1000, b[2] + 3), min(1000, b[3] + 3)); r = m.crop(b)
        for suf, e in (('', .90), ('-p', .34)): q = r.resize((max(1, round(r.width * e)), max(1, round(r.height * e))), Image.LANCZOS); q = q.filter(ImageFilter.UnsharpMask(.8, 45, 2)); q.save(f'{S}/{quem}-{n}{suf}.png', optimize=True)
        T[quem].append([round((b[0] - CX) / U * 100), round((b[1] - PE) / U * 100), round((b[2] - b[0]) / U * 100), round((b[3] - b[1]) / U * 100)])
arq = P + '/dados/irmaos.json'; d = json.load(open(arq)) if os.path.exists(arq) else {}; d.update(T); json.dump(d, open(arq, 'w'), indent=1); print({k: v[9] for k, v in d.items()}); print(sum(os.path.getsize(S + '/' + f) for f in os.listdir(S) if f.endswith('.png')) // 1024, 'KB em png')
