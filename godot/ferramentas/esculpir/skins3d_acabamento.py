# Recorta e grava no jogo as skins esculpidas, os trajes e os mascotes.
#   python3 skins3d_acabamento.py PASTA [nome ...]
# PASTA/<skin>.png (frente), PASTA/<skin>-a/0..8.png (passos), PASTA/trajes/<quem>-<traje>.png, PASTA/mascotes/<nome>.png
# Grava assets/skins/<skin>/kravenox.png (100 pontos por unidade, pés embaixo, x = 0 no meio) e anda.png (nove quadros lado a lado),
# assets/trajes/<nome>.png e <nome>-p.png, assets/mascotes/<nome>.png e as medidas em dados/enfeites.json
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
P, SO = sys.argv[1], sys.argv[2:]; G = os.path.dirname(os.path.abspath(__file__)) + '/../../'; arq = G + 'dados/enfeites.json'; d = json.load(open(arq)) if os.path.exists(arq) else {}; [d.setdefault(k, {}) for k in ('skins', 'trajes')]
LUZ = {'original': 'ff4632', 'gelo': '9cecff', 'ouro': 'ffcf5a', 'sombrio': 'b468ff', 'brasa': 'ff6a24', 'marmore': 'ffd27a', 'espinhos': 'ff3426', 'futuro': 'ff5a48', 'ossos': 'c8c4e0', 'silencio': 'a8a8c8', 'reiouro': 'ffb43c', 'reibranco': '8ccfff', 'reiasas': '8c78ff', 'rubra': 'ff4a3a',
       'magma': 'ff6e28', 'essencia': 'be6eff', 'obsidiana': 'be78ff', 'prata': 'f0f5ff', 'pioneiro': '5affa0', 'rubro': 'f03246', 'runas': '5affe1', 'vitral': 'ffbe5a', 'aurora': '78f0d2', 'abissal': '00ffff', 'musgo': 'b4e664', 'cisma': 'e66ebe', 'forja': 'ff8c28', 'soberano': 'fff8d2', 'lenda': 'ff82d2', 'natal': 'ff5a5a', 'eclipse': 'ffc85a', 'pesadelo': 'ff2828', 'galaxia': '6e96ff', 'tinta': '5a6eff', 'estelar': '96aaff', 'pergaminho': 'ecc88c'}
def le(f): a = np.asarray(Image.open(f)).astype(np.float32); return a / (65535 if a.max() > 255 else 255)
def realca(a, c=1.06, s=1.08): x = np.clip((a[..., :3] - .5) * c + .5, 0, 1); g = (x @ np.array((.3, .59, .11), np.float32))[..., None]; return np.dstack([np.clip(g + (x - g) * s, 0, 1), a[..., 3]])
def imagem(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
def limpo(a): return np.dstack([np.where(a[..., 3:] > .004, a[..., :3], 0), a[..., 3]])
def menor(a, w, h): p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); r = np.dstack([np.asarray(Image.fromarray(p[..., k]).resize((w, h), Image.LANCZOS)) for k in range(4)]); q = np.clip(r[..., 3:], 0, 1); return np.dstack([np.where(q > .004, r[..., :3] / np.maximum(q, .004), 0), q[..., 0]])
def quer(n): return not SO or n in SO


for f in sorted(os.listdir(P)):
    n = f[:-4]
    if not f.endswith('.png') or n not in LUZ or not quer(n) or not os.path.isdir(f'{P}/{n}-a'): continue
    os.makedirs(G + 'assets/skins/' + n, exist_ok=True); a = realca(le(f'{P}/{f}')); h, w = a.shape[:2]; ys, xs = np.nonzero(a[..., 3] > .02); m = min(w // 2, int(max(w / 2 - xs.min(), xs.max() + 1 - w / 2)) + 2); y0 = max(0, ys.min() - 2); r = limpo(a[y0:, w // 2 - m:w // 2 + m]); imagem(r).filter(ImageFilter.UnsharpMask(.8, 40, 2)).save(f'{G}assets/skins/{n}/kravenox.png', optimize=True)
    # os passos: contorno de luz da cor da skin, como o boneco de pontos tem, para aparecer no escuro
    U = 28; q = [realca(le(f'{P}/{n}-a/{k}.png'), 1.08, 1.12) for k in range(9)]; H, W = q[0].shape[:2]; ox, oy = W / 2 + .2517 * U, H / 2 + 3.553 * U; c = np.array([int(LUZ[n][i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32); s = []
    for a in q: al = a[..., 3]; o = np.clip(ndimage.gaussian_filter(ndimage.grey_dilation(al, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])), .7) * 1.15, 0, 1) * .85; o2 = np.clip(ndimage.gaussian_filter(al, 3.2), 0, 1) * .38; b = np.maximum(o, o2); t = al + b * (1 - al); s.append(np.dstack([(a[..., :3] * al[..., None] + c * (b * (1 - al))[..., None]) / np.maximum(t, .004)[..., None], t]))
    t = np.max([x[..., 3] for x in s], 0); ys, xs = np.nonzero(t > .03); x0, x1, y0, y1 = max(0, xs.min() - 1), min(W, xs.max() + 2), max(0, ys.min() - 1), min(H, ys.max() + 2); imagem(limpo(np.concatenate([x[y0:y1, x0:x1] for x in s], 1))).save(f'{G}assets/skins/{n}/anda.png', optimize=True)
    d['skins'][n] = {'anda': [round((x0 - ox) / U * 100), round((y0 - oy) / U * 100), round((x1 - x0) / U * 100), round((y1 - y0) / U * 100)]}
    for k in range(4):      # os passos em pontos da versão antiga não são mais usados
        for e in ('.png', '.png.import'):
            v = f'{G}assets/skins/{n}/kravenox-passo-{k}{e}'
            if os.path.exists(v): os.remove(v)
    print(n, r.shape[1::-1], d['skins'][n], [os.path.getsize(f'{G}assets/skins/{n}/{x}.png') // 1024 for x in ('kravenox', 'anda')], 'KB')
if os.path.isdir(P + '/trajes'):
    os.makedirs(G + 'assets/trajes', exist_ok=True); U = 1000 / 11.2; pe = 500 + 4.60 * np.cos(np.radians(2)) * U
    for f in sorted(os.listdir(P + '/trajes')):
        n = f[:-4]
        if not f.endswith('.png') or not quer(n): continue
        a = realca(le(f'{P}/trajes/{f}')); ys, xs = np.nonzero(a[..., 3] > .03); x0, x1, y0, y1 = xs.min() - 2, xs.max() + 3, ys.min() - 2, ys.max() + 3; r = limpo(a[y0:y1, x0:x1])
        for suf, e in (('', .90), ('-p', .34)): imagem(menor(r, round(r.shape[1] * e), round(r.shape[0] * e))).filter(ImageFilter.UnsharpMask(.8, 45, 2)).save(f'{G}assets/trajes/{n}{suf}.png', optimize=True)
        d['trajes'][n] = [round((x0 - 500) / U * 100), round((y0 - pe) / U * 100), round((x1 - x0) / U * 100), round((y1 - y0) / U * 100)]; print(n, d['trajes'][n])
if os.path.isdir(P + '/mascotes'):
    os.makedirs(G + 'assets/mascotes', exist_ok=True)
    for f in sorted(os.listdir(P + '/mascotes')):
        n = f[:-4]
        if f.endswith('.png') and quer(n): a = realca(le(f'{P}/mascotes/{f}')); ys, xs = np.nonzero(a[..., 3] > .03); m = max(abs(ys - a.shape[0] / 2).max(), abs(xs - a.shape[1] / 2).max()) + 3; c = a.shape[0] // 2; m = int(min(m, c)); imagem(menor(limpo(a[c - m:c + m, c - m:c + m]), 256, 256)).save(f'{G}assets/mascotes/{n}.png', optimize=True); print(n, os.path.getsize(f'{G}assets/mascotes/{n}.png') // 1024, 'KB')
json.dump(d, open(arq, 'w'), indent=1)
