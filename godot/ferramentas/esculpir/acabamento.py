# acabamento.py PASTA_DAS_FOTOS PASTA_DE_SAIDA [nomes...]: recorta, dá contraste e brilho e reduz para o jogo.
import sys, os
import numpy as np
from PIL import Image, ImageFilter
CHEFES = {'coisa': 600, 'devorador': 600, 'reivazio': 640, 'caos': 660, 'primeiro': 640, 'larvamae': 520, 'semrosto': 660, 'gigante': 900, 'punho': 440}
MENORES = {'larva': 300, 'sentinela': 440, 'esfera': 360, 'verme': 360, 'raiz': 380, 'eco': 380, 'fragmento': 360, 'soldado': 420, 'servo': 360}
ent, sai = sys.argv[1:3]
for n, alt in {**CHEFES, **MENORES}.items():
    if len(sys.argv) > 3 and n not in sys.argv[3:]:
        continue
    f = os.path.join(ent, n + '.png')
    if not os.path.exists(f):
        continue
    a = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255
    ys, xs = np.nonzero(a[..., 3] > 0.05)
    a = a[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    rgb, al = a[..., :3], a[..., 3:]
    borra = lambda x, r: np.asarray(Image.fromarray((x.clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    pre = rgb * al
    k = a.shape[0] / 900
    # contraste local, para as formas aparecerem no tamanho pequeno
    base = borra(pre, 16 * k) / np.maximum(borra(np.repeat(al, 3, 2), 16 * k), 0.05)
    rgb = rgb + (rgb - base) * 0.20
    # brilho das partes acesas, só por dentro da silhueta
    luma = (rgb * [0.3, 0.55, 0.15]).sum(2, keepdims=True)
    vivo = rgb.max(2, keepdims=True) - rgb.min(2, keepdims=True)      # só cor viva brilha: osso e máscara não
    aceso = pre * np.clip((luma - 0.55) / 0.25, 0, 1) * np.clip((vivo - 0.30) / 0.25, 0, 1)
    rgb = rgb + borra(aceso, 9 * k) * 0.30 + borra(aceso, 24 * k) * 0.22
    # meios-tons um pouco mais claros e cor mais viva
    rgb = np.clip(rgb, 0, None) ** 0.94
    rgb = np.where(rgb > 0.78, 0.78 + 0.22 * np.tanh((rgb - 0.78) / 0.30), rgb)      # segura o branco estourado
    luma = (rgb * [0.3, 0.55, 0.15]).sum(2, keepdims=True)
    rgb = np.clip(luma + (rgb - luma) * 1.10, 0, 1)
    e = alt / a.shape[0]
    tam = (round(a.shape[1] * e), alt)
    canal = lambda x: np.asarray(Image.fromarray(x.astype(np.float32), 'F').resize(tam, Image.LANCZOS))
    A = canal(al[..., 0]).clip(0, 1)
    if n == 'punho':      # o braço some no alto, para não aparecer cortado
        A = A * np.clip(np.arange(alt)[:, None] / (alt * 0.30), 0, 1) ** 1.3
    C = np.stack([canal(rgb[..., i] * al[..., 0]) for i in range(3)], 2) / np.maximum(A, 1e-3)[..., None]
    im = Image.fromarray((np.dstack([C.clip(0, 1), A]) * 255 + 0.5).astype(np.uint8), 'RGBA')
    nit = im.convert('RGB').filter(ImageFilter.UnsharpMask(1.1, 60, 2))
    nit.putalpha(im.getchannel('A'))
    nit.save(os.path.join(sai, n + '.png'), optimize=True)
    print(n, nit.size, os.path.getsize(os.path.join(sai, n + '.png')) // 1024, 'KB')
