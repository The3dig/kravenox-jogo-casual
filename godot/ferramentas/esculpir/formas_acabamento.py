# Acabamento das formas: brilho em volta das pontas em brasa, recorte e as versões pequenas.
# python3 formas_acabamento.py PASTA_DAS_FOTOS   (f2.png ... f9.png, 1000 x 900; pés em x=500, z=0 em y=870)
#  -> assets/formas/forma-N.png (só o que fica atrás do boneco), assets/formas/mini.png (as dez
#     formas montadas, 5 x 2, para a tela Formas) e a tabela de medidas para o jogo.gd
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
E = sys.argv[1]; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/'); S = G + 'formas/'
TAM = [.88, .90, .92, .94, .95, .96, .98, 1.00, 1.02, 1.04]; MARCA = [0, 1, 1, 1, 2, 2, 3, 3, 3, 3]
COR = [(180, 40, 40), (255, 60, 30), (255, 84, 28), (255, 60, 34), (255, 44, 74), (250, 50, 150), (190, 70, 255), (120, 110, 255), (255, 112, 34), (255, 176, 60)]
cam = {}; med = {}
def leve(im, e):
    """menor e com menos tons na transparência do clarão: o arquivo cai pela metade e não se nota"""
    a = np.asarray(im).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; t = (round(im.width * e), round(im.height * e))
    c = np.stack([np.asarray(Image.fromarray(a[..., i], 'F').resize(t, Image.LANCZOS)) for i in range(4)], 2); al = c[..., 3].clip(0, 255); rgb = c[..., :3] / np.maximum(al, 1)[..., None] * 255
    q = np.where(al > 225, 255, np.round(al / 5) * 5); q[q < 6] = 0; return Image.fromarray(np.dstack([rgb.clip(0, 255), q]).astype(np.uint8), 'RGBA')
for f in range(2, 10):
    a = np.asarray(Image.open(f'{E}/f{f}.png').convert('RGBA')).astype(np.float32) / 255; al = a[..., 3:]; rgb = a[..., :3]; pre = rgb * al
    viva = pre.max(2, keepdims=True) - pre.min(2, keepdims=True); lum = pre @ np.array([.3, .59, .11], np.float32)[:, None]
    aceso = pre * np.clip((lum - .16) / .22, 0, 1) * np.clip((viva - .22) / .2, 0, 1)
    halo = sum(nd.gaussian_filter(aceso, (s, s, 0)) * g for s, g in ((5, .55), (14, .60), (30, .55)))
    A0 = al + np.clip(halo.max(2, keepdims=True), 0, .75) * (1 - al); C = pre + halo * (.35 + .65 * (1 - al)); C = np.minimum(C, A0)
    rgb = np.where(A0 > 1e-3, C / np.maximum(A0, 1e-3), 0).clip(0, 1); im = Image.fromarray((np.dstack([rgb, A0]) * 255 + .5).astype(np.uint8), 'RGBA')
    nit = im.convert('RGB').filter(ImageFilter.UnsharpMask(1.2, 55, 2)); nit.putalpha(im.getchannel('A')); cam[f] = nit
    ys, xs = np.nonzero(A0[..., 0] > .02); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; leve(nit.crop((x0, y0, x1, y1)), .85).save(f'{S}forma-{f}.png', optimize=True); med[f] = (int(x0 - 500), int(y0 - 870), int(x1 - x0), int(y1 - y0))
# as dez montadas, para a tela Formas e para o pacote
k = Image.open(G + 'arte/kravenox.png').convert('RGBA')
def monta(f, fundo=(0, 0, 0, 0)):
    q = Image.new('RGBA', (1000, 900), fundo)
    if f in cam: q.alpha_composite(cam[f])
    q.alpha_composite(k, (260, 270))
    if MARCA[f]:
        m = np.asarray(Image.open(f'{S}marcas-{MARCA[f]}.png')).astype(np.float32) / 255; c = np.array(COR[f], np.float32) / 255; v = m[..., :1] * c + (m[..., :1] ** 6) * .30
        q.alpha_composite(Image.fromarray((np.dstack([v.clip(0, 1), m[..., 3]]) * 255).astype(np.uint8), 'RGBA'), (260, 270))
    if f:                                   # olhos acesos
        y, x = np.mgrid[0:900, 0:1000]; g = sum(np.exp(-(((x - ex) / 46) ** 2 + ((y - ey) / 34) ** 2)) for ex, ey in ((429, 453), (570, 456))) * (.10 + .055 * f); b = np.asarray(q).astype(np.float32); b[..., :3] = np.clip(b[..., :3] + g[..., None] * np.array((255, 70, 40)) * (b[..., 3:] / 255), 0, 255); q = Image.fromarray(b.astype(np.uint8), 'RGBA')
    t = TAM[f]; r = q.resize((int(1000 * t), int(900 * t)), Image.LANCZOS); o = Image.new('RGBA', (1000, 900), fundo); ox, oy = 500 - int(500 * t), 870 - int(870 * t)
    if ox >= 0: o.alpha_composite(r, (ox, oy))
    else: o.alpha_composite(r.crop((-ox, max(0, -oy), -ox + 1000, max(0, -oy) + 900)))
    return o
if __name__ == '__main__':
    W, H = 260, 234; at = Image.new('RGBA', (W * 5, H * 2))
    for f in range(10): at.alpha_composite(monta(f).resize((W, H), Image.LANCZOS), ((f % 5) * W, (f // 5) * H))
    leve(at, 1.0).save(S + 'mini.png', optimize=True); print('const FORMA_RET := {' + ', '.join('%d: [%d, %d, %d, %d]' % ((f,) + med[f]) for f in med) + '}')
    if len(sys.argv) > 2:
        for f in range(10): monta(f).save(f'{sys.argv[2]}/forma-{f + 1}.png', optimize=True)
