# Recorta, ajusta e reduz as fotos de gente.py e grava em assets/cenas, com a medida de cada uma em dados/gente.json.
#   python3 gente_acabamento.py PASTA_DAS_FOTOS [nome ...]      (sem nomes, todas)
# medida: [x, y, largura, altura] em centésimos de unidade, com os pés em (0, 0) e y para baixo, como em dados/irmaos.json
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); SAI, J = A + '/../../assets/cenas', A + '/../../dados/gente.json'; os.makedirs(SAI, exist_ok=True)
U = 104                               # pontos da imagem por unidade da escultura
X0, Z1, LV, HV = -3.1, 7.4, 6.2, 6.8  # o enquadramento de gente.py
med = json.load(open(J)) if os.path.exists(J) else {}
for f in sorted(os.listdir(sys.argv[1])):
    n = f[:-4]
    if not f.endswith('.png') or (len(sys.argv) > 2 and n not in sys.argv[2:]): continue
    im = Image.open(os.path.join(sys.argv[1], f)); a = np.asarray(im).astype(np.float32); a = a / (65535 if a.max() > 255 else 255); h, w = a.shape[:2]; e = h / HV; c, al = a[..., :3], a[..., 3]
    # um pouco mais de contraste e de cor; o pé da imagem some aos poucos, porque na fileira de trás ele fica à vista
    c = np.clip((c - .5) * 1.06 + .5, 0, 1); g = c @ (.3, .59, .11); c = np.clip(g[..., None] + (c - g[..., None]) * 1.08, 0, 1); z = Z1 - (np.arange(h) + .5) / e; al = al * np.clip((z - .62) / .75, 0, 1)[:, None] ** .8; al = np.where(al < .02, 0, al)
    ys, xs = np.nonzero(al > .03); y0, y1, x0, x1 = max(0, ys.min() - 2), min(h, ys.max() + 3), max(0, xs.min() - 2), min(w, xs.max() + 3); p = np.dstack([c * al[..., None], al])[y0:y1, x0:x1]; W, H = round((x1 - x0) * U / e), round((y1 - y0) * U / e)
    r = np.dstack([np.asarray(Image.fromarray(p[..., k]).resize((W, H), Image.LANCZOS)) for k in range(4)]); q = np.clip(r[..., 3:], 0, 1); cor = np.where(q > .004, r[..., :3] / np.maximum(q, .004), 0); o = Image.fromarray((np.clip(np.dstack([cor, q]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); o = Image.merge('RGBA', (*o.convert('RGB').filter(ImageFilter.UnsharpMask(.8, 60, 2)).split(), o.getchannel('A'))); o.save(f'{SAI}/{n}.png', optimize=True)
    med[n] = [round((X0 + x0 / e) * 100), round(-(Z1 - y0 / e) * 100), round((x1 - x0) / e * 100), round((y1 - y0) / e * 100)]; print(n, o.size, os.path.getsize(f'{SAI}/{n}.png') // 1024, 'KB', med[n])
json.dump(dict(sorted(med.items())), open(J, 'w'), separators=(',', ':'))
