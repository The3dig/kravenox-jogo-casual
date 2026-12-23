# Monta o kit das evoluções para outro projeto (kravenox-jogar/kit-kravenox/evolucoes).
# python3 kit_mmo.py FOTOS_3D MODELOS LAMINAS_EM_ALTA SAIDA [0,1,2]
#   FOTOS_3D/N/lado.png, costas.png · MODELOS/N/modelo.glb · LAMINAS_EM_ALTA/fN.png (formas.py --w=1190)
import os, sys, shutil
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
FOT, MOD, LAM, SAI = sys.argv[1:5]; AQUI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(AQUI, '../../assets/'); G = os.path.join(AQUI, '../../')
NOMES = ['despertar-fragil', 'essencia-retornando', 'espinhos-aflorados', 'sede-de-poder', 'corrupcao-crescente', 'vontade-do-abismo', 'forma-corrompida', 'asas-do-cisma', 'poder-terrivel', 'soberano-do-reino-quebrado']
TAM = [.88, .90, .92, .94, .95, .96, .98, 1.00, 1.02, 1.04]; MARCA = [0, 1, 1, 1, 2, 2, 3, 3, 3, 3]
COR = [(180, 40, 40), (255, 60, 30), (255, 84, 28), (255, 60, 34), (255, 44, 74), (250, 50, 150), (190, 70, 255), (120, 110, 255), (255, 112, 34), (255, 176, 60)]
Q = 1280; FOLGA = 1.10; U = Q / (10.8 * FOLGA); PE = (Q / 2, Q / 2 + 4.95 * U)      # o quadro das fotos 3D (10,8 unidades) com 10% de folga; os pés na mesma altura
def pre(im): a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return a
def reduz(a, t): return np.stack([np.asarray(Image.fromarray(a[..., i], 'F').resize(t, Image.LANCZOS)) for i in range(4)], 2)
def cola(q, a, x, y):
    """põe a (já multiplicada pela transparência) por cima de q"""
    x, y = int(round(x)), int(round(y)); h, w = a.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(q.shape[1], x + w), min(q.shape[0], y + h); r = a[y0 - y:y1 - y, x0 - x:x1 - x]; q[y0:y1, x0:x1] = r + q[y0:y1, x0:x1] * (1 - r[..., 3:])
def salva(q, f):
    al = q[..., 3:].clip(0, 1); rgb = np.where(al > 1e-3, q[..., :3] / np.maximum(al, 1e-3), 0).clip(0, 1); o = (np.dstack([rgb, al]) * 255 + .5).astype(np.uint8); o[o[..., 3] < 3] = 0; im = Image.fromarray(o, 'RGBA'); b = im.getbbox(); assert b[0] > 4 and b[1] > 4 and b[2] < Q - 4 and b[3] < Q - 4, (f, 'encostou na borda', b); im.save(f, optimize=True); return b
figura = pre(Image.open(G + 'ferramentas/loja/figura.png'))      # a arte oficial em alta (880 x 1102)
def frente(n):
    q = np.zeros((Q, Q, 4), np.float32); e = TAM[n] * U / 100      # 100 pontos da arte = 1 unidade
    if n >= 2:
        a = pre(Image.open(f'{LAM}/f{n}.png')); mg = a.shape[1] // 10; k0 = 1000 / a.shape[1]; a = np.pad(a, ((mg, mg), (mg, mg), (0, 0))); viva = a[..., :3].max(2) - a[..., :3].min(2); lum = a[..., :3] @ np.array([.3, .59, .11], np.float32); ac = a[..., :3] * (np.clip((lum - .16) / .22, 0, 1) * np.clip((viva - .22) / .2, 0, 1))[..., None]; k = 1 / k0
        halo = sum(nd.gaussian_filter(ac, (s * k, s * k, 0)) * g for s, g in ((5, .55), (14, .60), (30, .55))); al = a[..., 3:]; A0 = al + np.clip(halo.max(2, keepdims=True), 0, .75) * (1 - al); C = np.minimum(a[..., :3] + halo * (.35 + .65 * (1 - al)), A0)
        t = (int(round(a.shape[1] * k0 * e)), int(round(a.shape[0] * k0 * e))); b = reduz(np.dstack([C, A0]).astype(np.float32), t); cola(q, b, PE[0] - (500 + mg * k0) * e, PE[1] - (870 + mg * k0) * e)
    t = (int(round(480 * e)), int(round(600 * e))); c = reduz(figura, t); X, Y = PE[0] - 240 * e, PE[1] - 600 * e; cola(q, c, X, Y)
    if MARCA[n]:
        m = np.asarray(Image.open(A + f'formas/marcas-{MARCA[n]}.png')).astype(np.float32) / 255; v = m[..., :1] * np.array(COR[n], np.float32) / 255 + (m[..., :1] ** 6) * .30; m2 = np.dstack([v.clip(0, 1) * m[..., 3:], m[..., 3:]]).astype(np.float32); cola(q, reduz(m2, t), X, Y)
    if n:
        yy, xx = np.mgrid[0:Q, 0:Q]; g = sum(np.exp(-(((xx - X - ex * e) / (46 * e)) ** 2 + ((yy - Y - ey * e) / (34 * e)) ** 2)) for ex, ey in ((169, 183), (310, 186))) * (.10 + .055 * n); q[..., :3] = np.minimum(q[..., :3] + g[..., None] * np.array((1.0, .27, .16)) * q[..., 3:], q[..., 3:])
    return q
def foto(f):
    """acabamento das fotos do modelo: um pouco de contraste local e o clarão da brasa"""
    a = pre(Image.open(f)); mg = int(round(a.shape[1] * (FOLGA - 1) / 2)); a = np.pad(a, ((mg, mg), (mg, mg), (0, 0))); z = a.shape[1] / FOLGA / 1536; al = a[..., 3:]; c = a[..., :3]; viva = c.max(2) - c.min(2); lum = c @ np.array([.3, .59, .11], np.float32); ac = c * (np.clip((lum - .20) / .22, 0, 1) * np.clip((viva - .30) / .2, 0, 1))[..., None]
    halo = sum(nd.gaussian_filter(ac, (s * z, s * z, 0)) * g for s, g in ((7, .40), (20, .40), (42, .35))); A0 = al + np.clip(halo.max(2, keepdims=True), 0, .7) * (1 - al); med = nd.gaussian_filter(c, (22 * z, 22 * z, 0)) / np.maximum(nd.gaussian_filter(al, (22 * z, 22 * z, 0)), .05) * al; C = c + (c - med) * .18 + halo * (.30 + .70 * (1 - al)); return reduz(np.dstack([np.minimum(C, A0).clip(0, 1), A0]).astype(np.float32), (Q, Q))
def andando(n):
    """os quadros de passo do Quadros do Cisma (de lado, 4 quadros), com as lâminas da forma atrás"""
    w, h = 352, 336; o = Image.new('RGBA', (w * 4, h)); lam = None
    if n >= 2:
        r = {2: (-280, -467), 3: (-311, -510), 4: (-337, -551), 5: (-356, -598), 6: (-377, -649), 7: (-406, -741), 8: (-416, -777), 9: (-468, -823)}[n]; lam = Image.open(A + f'formas/forma-{n}.png').convert('RGBA'); e = .112 / .85 * 3; lam = lam.resize((int(lam.width * e), int(lam.height * e)), Image.LANCZOS)
    for k in range(4):
        p = Image.open(G + f'assets/kravenox-passo-{k}.png').convert('RGBA'); s = 68 * 3 / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS); c = Image.new('RGBA', (w, h)); bx, by = w // 2, h - 16
        if lam: c.alpha_composite(lam, (int(bx + r[0] * .336), int(by + r[1] * .336)))
        c.alpha_composite(p, (bx - p.width // 2, by - p.height)); b = c.getbbox(); assert b[0] > 2 and b[1] > 2 and b[2] < w - 2 and b[3] < h - 2, (n, 'passo encostou na borda', b); o.alpha_composite(c, (k * w, 0))
    return o
if __name__ == '__main__':
    for n, nome in enumerate(NOMES):
        if len(sys.argv) > 5 and str(n) not in sys.argv[5].split(','): continue      # só algumas formas: 0,1,2
        d = f'{SAI}/{n + 1:02d}-{nome}'; os.makedirs(d, exist_ok=True); b = [salva(frente(n), d + '/frente.png')]
        for v in ('lado', 'costas'):
            if os.path.exists(f'{FOT}/{n}/{v}.png'): b.append(salva(foto(f'{FOT}/{n}/{v}.png'), f'{d}/{v}.png'))
        for g in ('modelo.glb',):
            if os.path.exists(f'{MOD}/{n}/{g}'): shutil.copy(f'{MOD}/{n}/{g}', f'{d}/{g}')
        andando(n).save(d + '/andando-2d.png', optimize=True); print(n + 1, nome, b, {f: os.path.getsize(f'{d}/{f}') // 1024 for f in sorted(os.listdir(d)) if os.path.isfile(f'{d}/{f}')}, flush=True)
