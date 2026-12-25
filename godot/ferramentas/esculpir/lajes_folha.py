# Junta as três variações de cada laje numa faixa e grava em godot/assets/lajes/mundo-NN.png
#   python3 lajes_folha.py PASTA [SAIDA]
# Cada quadro da faixa tem 320 x 320 e cobre 2,60 unidades: o tampo da laje (1,94) ocupa 239 pontos.
import os, sys
import numpy as np
from PIL import Image, ImageFilter
P = sys.argv[1]; S = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/lajes'); os.makedirs(S, exist_ok=True)
for w in list(range(1, 25)) + [31, 32, 33, 34]:      # 31 a 34: os Caminhos da loja (caminhos.py)
    if not os.path.exists(f'{P}/{w:02d}-0.png'): continue      # refaz só as que estão na pasta
    q = Image.new('RGBA', (960, 320))
    for k in range(3):
        f = f'{P}/{w:02d}-{k}.png'
        if not os.path.exists(f): print('falta', f); continue
        a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); al = a[..., 3:] / 255
        # sombra mole por baixo, para a laje pousar no cenário; e um pouco mais de nitidez
        so = Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)); so = np.roll(np.asarray(so).astype(np.float32) / 255 * .55, 7, 0)[..., None]; m = Image.fromarray(np.clip(a[..., :3], 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 60, 2)); c = np.asarray(m).astype(np.float32); at = al + so * (1 - al); cor = (c * al + np.array((4, 3, 8)) * so * (1 - al)) / np.maximum(at, 1e-4); q.paste(Image.fromarray(np.concatenate([cor, at * 255], 2).clip(0, 255).astype(np.uint8), 'RGBA'), (k * 320, 0))
    q.save(f'{S}/mundo-{w:02d}.png', optimize=True)
print(len(os.listdir(S)), 'faixas em', S)
