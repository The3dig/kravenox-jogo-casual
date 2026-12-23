# As marcas da corrupção: a casca do Kravenox racha e a brasa aparece por dentro, em três graus.
# Preto = sulco queimado; branco = brasa (o jogo pinta com a cor da forma). 480 x 600, como a arte.
# python3 marcas.py -> ../../assets/formas/marcas-1.png ... -3.png
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
AQUI = os.path.dirname(os.path.abspath(__file__)); G = AQUI + '/arte/' if os.path.isdir(AQUI + '/arte') else AQUI + '/../../assets/'; os.makedirs(G + 'formas', exist_ok=True)
k = np.asarray(Image.open(G + 'arte/kravenox.png').convert('RGBA')).astype(np.float32) / 255; al = k[..., 3]; H, W = al.shape; E = 3
lum = k[..., :3] @ np.array([.3, .59, .11], np.float32); rs = np.random.RandomState(31)
yy, xx = np.mgrid[0:H * E, 0:W * E].astype(np.float32) / E
def onda(tam, sem): n = nd.gaussian_filter(np.random.RandomState(sem).randn(H // 2, W // 2), tam / 2); n /= n.std(); return nd.zoom(n, 2 * E, order=1)[:H * E, :W * E].astype(np.float32)
qx, qy = xx + 5.5 * onda(16, 1) + 2.2 * onda(5, 2), yy + 5.5 * onda(16, 3) + 2.2 * onda(5, 4)      # a borda de cada placa treme
# placas de tamanhos diferentes: miúdas perto dos focos, grandes longe
P = []
for x, y in rs.uniform((0, 0), (W, H), (5200, 2)):
    d = min(np.hypot(x - a, (y - b) * .9) / r for a, b, r in ((240, 385, 95), (240, 95, 75), (120, 345, 60), (360, 345, 60), (170, 560, 60), (312, 560, 60)))
    if all((x - a) ** 2 + (y - b) ** 2 > (17 + 15 * min(1.6, d)) ** 2 for a, b in P): P.append((x, y))
D, _ = cKDTree(np.array(P)).query(np.stack([qx.ravel(), qy.ravel()], 1), k=2); borda = (D[:, 1] - D[:, 0]).reshape(H * E, W * E) / 2
reduz = lambda m: np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((W, H), Image.BOX))
falha = onda(26, 7)       # trechos em que a rachadura some
def foco(l): return np.clip(sum(np.clip(1.25 - np.hypot((xx - a) / rx, (yy - b) / ry), 0, 1) ** .8 for a, b, rx, ry in l), 0, 1)
# o rosto não racha (olhos, focinho e boca)
rosto = np.clip((np.hypot((xx - 240) / 150, (yy - 224) / 80) - 1) * 5, 0, 1)
GRAUS = {1: ([(240, 385, 80, 68)], 1.5), 2: ([(240, 385, 98, 84), (240, 82, 56, 34), (112, 345, 34, 48), (368, 345, 34, 48)], 1.45),
         3: ([(240, 392, 116, 104), (240, 82, 92, 44), (96, 385, 44, 84), (384, 385, 44, 84), (166, 548, 44, 50), (316, 548, 44, 50)], 1.6)}
corpo = np.clip((nd.distance_transform_edt(al > .5) - 5) / 7, 0, 1)
for n, (l, gr) in GRAUS.items():
    f = foco(l) * rosto; larg = gr * np.clip(f * 1.10 + .36 * falha - .20, 0, 1.05) * np.clip(f * 4, 0, 1)      # mais larga no foco, some na beira
    core, sulco = reduz(np.clip((larg - borda) * 1.1 + .15, 0, 1) * (larg > .12)), reduz(np.clip((larg * 2.4 + .8 - borda) * .8, 0, 1) * (larg > .12) * np.clip(f * 3, 0, 1))
    core = core * corpo; sulco = sulco * corpo * .80; halo = np.clip(nd.gaussian_filter(core, 3.2) * 1.1 + nd.gaussian_filter(core, 9) * 1.3, 0, .60) * np.clip(corpo * 1.5, 0, 1)
    # de baixo para cima: clarão, sulco queimado, brasa (cores já multiplicadas pela transparência)
    c, a = halo.copy(), halo.copy(); c = c * (1 - sulco); a = sulco + a * (1 - sulco); c = core + c * (1 - core); a = core + a * (1 - core)
    v = np.where(a > 1e-3, c / np.maximum(a, 1e-3), 0).clip(0, 1); o = np.dstack([v, v, v, a]); Image.fromarray((o * 255 + .5).astype(np.uint8), 'RGBA').save(G + 'formas/marcas-%d.png' % n, optimize=True)
    print(n, len(P), 'placas', os.path.getsize(G + 'formas/marcas-%d.png' % n) // 1024, 'KB')
