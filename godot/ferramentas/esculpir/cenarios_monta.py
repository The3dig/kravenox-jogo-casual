# Monta os cenários dos irmãos: céu pintado por conta, as três camadas esculpidas com neblina entre elas e o
# brilho por cima.   python3 cenarios_monta.py PASTA [SAIDA] [LARGURA]   ->  assets/fundos/mundo-20.jpg a 24
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
P = sys.argv[1]; S = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/fundos'); os.makedirs(S, exist_ok=True); W = int(sys.argv[3]) if len(sys.argv) > 3 else 960
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; F = np.float32


def ruido(h, w, tam, sem, oit=5):
    rs = np.random.RandomState(sem); o = np.zeros((h, w), F); p = 1.0; s = 0
    for k in range(oit): t = max(2, tam / 2 ** k); g = rs.rand(int(h / t) + 4, int(w / t) + 4).astype(F); o += p * ndimage.zoom(g, (h / (g.shape[0] - 3), w / (g.shape[1] - 3)), order=3)[:h, :w]; s += p; p *= .5
    o /= s; return np.clip((o - o.min()) / (np.ptp(o) + 1e-6), 0, 1)


math_pi = lambda k: .2 + k * 2 * np.pi / 9
for w in (20, 21, 22, 23, 24):
    if not os.path.exists(f'{P}/{w}-meio.png'): continue
    a0 = Image.open(f'{P}/{w}-meio.png'); H = round(W * a0.height / a0.width); e = H / 20; y, x = np.mgrid[0:H, 0:W].astype(F); z = 20 - y / e; X = (x - W / 2) / e; rs = np.random.RandomState(w)
    faixa = lambda pts: np.stack([np.interp(z, [q for q, _ in pts], [hx(c)[i] for _, c in pts]) for i in range(3)], 2).astype(F); n1, n2 = ruido(H, W, W * .55, w), ruido(H, W, W * .22, w + 1)
    if w == 20:
        c = faixa([(0, '#040a1e'), (4, '#0a1c44'), (8.5, '#184a86'), (11.5, '#2a78b8'), (14.5, '#123a78'), (20, '#050d2c')]); c += (np.clip(n1 - .45, 0, 1) * np.clip((z - 10) / 5, 0, 1))[..., None] * hx('#2fb8e0') * 1.1; au = np.exp(-((z - 16.4 - .9 * np.sin(X * .9 + n1 * 3)) / 1.1) ** 2) * (.35 + .65 * n2); c += au[..., None] * hx('#4ad8d8') * .40; c += (np.exp(-(X ** 2 / 9 + (z - 14.6) ** 2 / 12)))[..., None] * hx('#7ad0ff') * .42; nev, luz_ = hx('#2f78b4'), hx('#8fdcff')
    elif w == 23:
        c = faixa([(0, '#020c09'), (4, '#062019'), (8.5, '#0f5240'), (11.5, '#1b8a62'), (14.5, '#0b4034'), (20, '#020e0d')]); c += (np.clip(n1 - .42, 0, 1) * np.clip((z - 9) / 5, 0, 1))[..., None] * hx('#1fd08a') * .85; au = np.exp(-((z - 17.2 - .8 * np.sin(X * 1.1 + n1 * 3)) / 1.0) ** 2) * (.3 + .7 * n2); c += au[..., None] * hx('#6affc0') * .30; c += (np.exp(-(X ** 2 / 10 + (z - 13.4) ** 2 / 14)))[..., None] * hx('#ffe7a0') * .34; nev, luz_ = hx('#1f7a5c'), hx('#ffe9a8')
        for k in range(9):      # "uma rachadura atravessou o céu, depois outra, e outra"
            a = math_pi(k); p = np.array([X.flat[0] * 0 + 1.0 * np.cos(a), 13.4 + 1.2 * np.sin(a)]); q_, d0 = [p], np.full(z.shape, 9.0, F)
            for j in range(9): a2 = a + rs.uniform(-.55, .55); p = p + np.array([np.cos(a2), np.sin(a2)]) * rs.uniform(.6, 1.1); q_.append(p)
            for (x0, z0), (x1, z1) in zip(q_[:-1], q_[1:]): t = np.clip(((X - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); d0 = np.minimum(d0, np.hypot(X - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)))
            c += ((np.exp(-(d0 / .035) ** 2) * .95 + np.exp(-d0 / .28) * .22) * np.clip((z - 8) / 4, 0, 1))[..., None] * hx('#fff0bc')
    elif w == 24:
        c = faixa([(0, '#07060c'), (4.5, '#171226'), (9, '#3a2c54'), (12.5, '#7a5674'), (15, '#5a4270'), (18, '#241c3c'), (20, '#0c0916')]); c += (np.clip(n1 - .42, 0, 1) * np.clip((z - 5) / 6, 0, 1))[..., None] * hx('#c07a94') * .75; r = np.hypot(X * 1.25, (z - 13.35) * .78); c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip((np.exp(-r / 2.4) * .95 + np.exp(-r / 5.5) * .35)[..., None] * hx('#ffc4b0'), 0, 1)); an = np.arctan2(z - 13.35, X); c += (np.clip(np.sin(an * 9 + 1.1) * .5 + np.sin(an * 17 + .4) * .35, 0, 1) * np.exp(-r / 4.2) * .30)[..., None] * hx('#ffe0d0'); nev, luz_ = hx('#6a5078'), hx('#ffd0c0')
    elif w == 21:
        c = faixa([(0, '#050309'), (5, '#140a2a'), (9.5, '#3a1c70'), (12.5, '#4a2690'), (16, '#1c0e40'), (20, '#07040f')]); c += (np.clip(n1 - .4, 0, 1) * np.clip((z - 7) / 5, 0, 1))[..., None] * hx('#7a3ce0') * .8; r, an = np.hypot(X, z - 15.4), np.arctan2(z - 15.4, X); raio = .55 + .45 * np.abs(np.sin(an * 7 + .5)) ** 3 * .8 + .25 * np.sin(an * 19 + 2) ** 2 + .2 * n2; co = np.exp(-np.clip(r - 1.62, 0, 99) / (.62 * raio)) * (r > 1.62) + .55 * np.exp(-np.clip(r - 1.62, 0, 99) / 2.6) * (r > 1.62); c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(co[..., None] * (hx('#ffffff') * np.exp(-np.clip(r - 1.62, 0, 9) / .22)[..., None] + hx('#b07aff') * 1.0), 0, 1)); d = np.clip((1.64 - r) * e / 1.5, 0, 1)[..., None]; c = c * (1 - d) + hx('#040208') * d; nev, luz_ = hx('#3c1f78'), hx('#b48aff')
    else:
        c = faixa([(0, '#2a1a0c'), (4, '#6a4018'), (8.6, '#c98a3a'), (11.4, '#ffd998'), (13.6, '#f0b872'), (16, '#7c8cb8'), (18, '#4a66a8'), (20, '#26407c')]); nu = np.clip(n1 * .6 + n2 * .5 - .45, 0, 1) * np.clip((z - 9.5) / 4, 0, 1); c = c * (1 - nu[..., None] * .55) + nu[..., None] * hx('#fff0cc') * .62; r, an = np.hypot(X, z - 14.9), np.arctan2(z - 14.9, X); rai = np.clip(np.sin(an * 12 + .3) * .5 + np.sin(an * 23 + 1) * .35, 0, 1) * np.exp(-r / 6.5) * .55; sol = np.exp(-np.clip(r - .95, 0, 99) / .30) + .75 * np.exp(-r / 3.0) + rai; c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(sol[..., None] * hx('#ffe6a8'), 0, 1)); nev, luz_ = hx('#e0a24e'), hx('#ffd98a')
    if w in (20, 21, 23):
        for _ in range(420): i, j = rs.randint(0, H), rs.randint(0, W); k = rs.rand() ** 3; q = np.clip((z[i, j] - 8) / 5, 0, 1) * (w != 21 or np.hypot(X[i, j], z[i, j] - 15.4) > 1.8); c[i:i + 1 + int(k * 2.4), j:j + 1 + int(k * 2.4)] += q * (.25 + .75 * k)
    c = np.clip(c, 0, 1)
    for cam, nb, forca in (('longe', .50, 0), ('meio', {20: .06, 21: .22, 22: .26, 23: .05, 24: .05}[w], 0), ('perto', .0, 0)):
        m = np.asarray(Image.open(f'{P}/{w}-{cam}.png').convert('RGBA').resize((W, H), Image.LANCZOS)).astype(F) / 255; al = m[..., 3:]; rgb = m[..., :3]; nb_ = np.clip(nb + .55 * np.clip((9.5 - z) / 3.5, 0, 1) * (cam != 'perto'), 0, .96)[..., None]; rgb = rgb * (1 - nb_) + nev * nb_; c = c * (1 - al) + rgb * al
        if cam != 'perto': k = np.exp(-((z - (8.6 if cam == 'longe' else 6.4)) / 2.5) ** 2) * (.42 + .5 * n1); c = c * (1 - k[..., None] * .80) + nev * k[..., None] * .80      # neblina na altura do caminho
    # o meio da tela fica mais fundo, para o caminho e os monstros aparecerem
    k = np.exp(-(X / 4.6) ** 4) * np.exp(-((z - 8.2) / 4.6) ** 4) * {20: .34, 21: .30, 22: .42, 23: .40, 24: .42}[w]; c *= (1 - k)[..., None]
    lum = c.max(2); br = c * np.clip((lum - .62) / .3, 0, 1)[..., None]; c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(ndimage.gaussian_filter(br, (e * .16, e * .16, 0)) * .40 + ndimage.gaussian_filter(br, (e * .6, e * .6, 0)) * .42, 0, 1)); v = 1 - .42 * np.clip((np.hypot(X / 6.4, (z - 10) / 11.5) - .62) / .5, 0, 1); c *= v[..., None]; c += rs.normal(0, .010, c.shape).astype(F)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{S}/mundo-{w}.jpg', quality=90, optimize=True); print(w, (W, H), os.path.getsize(f'{S}/mundo-{w}.jpg') // 1024, 'KB')
