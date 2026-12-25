# Junta os quadros da corrida da família (familia_corre.py) em tiras do jogo, com um contorno de luz fino para aparecer no escuro.
#   python3 familia_corre_acabamento.py PASTA [nome ...]      PASTA/thornox-0/0..8.png e medida.json
# Grava assets/irmaos/corre/<nome>.png (nove quadros lado a lado: oito passos e parado) e a medida em dados/enfeites.json, na chave "corre":
# [x, y, largura, altura, passo], em centésimos da unidade da escultura, com o pé em (0, 0). passo = quanto ele anda por quadro.
import json, os, sys
import numpy as np
from scipy import ndimage
PEDIDO = sys.argv[1:]; AQ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x', '/nada']
fonte = open(AQ + '/skins3d_acabamento.py').read(); exec(fonte[fonte.index('import json'):fonte.index("def quer(n)")].replace('__file__', repr(AQ + '/x')))      # le, realca, imagem, limpo
P, SO = PEDIDO[0], PEDIDO[1:]; G = AQ + '/../../'
COR = {'thornox': 'ffc446', 'lyra': '78d2ff', 'seraphyne': 'ba78ff', 'erya': '60eca6', 'mae': 'ffb298'}
FOLEGO = 1.45      # o Kravenox anda 4 pontos por quadro onde o pé varre 2,76: a corrida tem um pouco de voo. A família usa a mesma conta
arq = G + 'dados/enfeites.json'; d = json.load(open(arq)); d.setdefault('corre', {}); os.makedirs(G + 'assets/irmaos/corre', exist_ok=True); total = 0
for n in sorted(os.listdir(P)):
    if (SO and n not in SO) or not os.path.exists(f'{P}/{n}/medida.json'): continue
    m = json.load(open(f'{P}/{n}/medida.json')); U = m['U']; q = [realca(le(f'{P}/{n}/{k}.png'), 1.08, 1.12) for k in range(9)]; H, W = q[0].shape[:2]; c7, s7 = np.cos(np.radians(7)), np.sin(np.radians(7)); c = np.array([int(COR[n.split('-')[0]][i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32); s = []
    ox, oy = W / 2 + .35 * np.sin(np.radians(46)) * U, H / 2 + (m['cz'] * c7 - .35 * np.cos(np.radians(46)) * s7) * U      # onde cai o ponto (0, 0, 0) na foto
    for a in q: al = a[..., 3]; o = np.clip(ndimage.gaussian_filter(ndimage.grey_dilation(al, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])), .7) * 1.15, 0, 1) * .62; b = np.maximum(o, np.clip(ndimage.gaussian_filter(al, 3.0), 0, 1) * .30); t = al + b * (1 - al); s.append(np.dstack([(a[..., :3] * al[..., None] + c * (b * (1 - al))[..., None]) / np.maximum(t, .004)[..., None], t]))
    t = np.max([x[..., 3] for x in s], 0); ys, xs = np.nonzero(t > .03); x0, x1, y0, y1 = max(0, xs.min() - 1), min(W, xs.max() + 2), max(0, ys.min() - 1), min(H, ys.max() + 2); f = f'{G}assets/irmaos/corre/{n}.png'; imagem(limpo(np.concatenate([x[y0:y1, x0:x1] for x in s], 1))).save(f, optimize=True); total += os.path.getsize(f)
    d['corre'][n] = [round((x0 - ox) / U * 100), round((y0 - oy) / U * 100), round((x1 - x0) / U * 100), round((y1 - y0) / U * 100), round(m['passo'] * FOLEGO * 100, 1)]; print(n, x1 - x0, 'x', y1 - y0, d['corre'][n], os.path.getsize(f) // 1024, 'KB')
json.dump(d, open(arq, 'w'), indent=1); print('total', total // 1024, 'KB')
