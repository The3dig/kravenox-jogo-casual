# Pedra esculpida a partir do mapa da fase. Tudo é calculado em coordenadas da fase inteira, então os pedaços fotografados separados se encaixam.
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godot', 'ferramentas', 'esculpir'))
from oficina import *
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage import measure
K = .16      # quanto o topo das pedras aparece: em vez de inclinar a câmera, o fundo sobe (assim o chão do mapa bate com o chão da foto)


def _h(*q):
    """sorteio que depende só do lugar (0 a 1)"""
    x = np.zeros(np.broadcast(*q).shape, np.uint64)
    for i, c in enumerate(q): x = (x ^ (np.asarray(c).astype(np.int64).astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15 + i * 977))) * np.uint64(0xBF58476D1CE4E5B9); x ^= x >> np.uint64(29)
    x = x * np.uint64(0x94D049BB133111EB); x ^= x >> np.uint64(32); return (x & np.uint64(0xFFFFFF)).astype(np.float32) / 16777215.0


def ruido(p, esc, sem=0, oit=3, ganho=.55):
    """ruído suave de -1 a 1 em pontos (n,3)"""
    s, a, t = np.zeros(len(p), np.float32), 1.0, 0.0
    for o in range(oit):
        q = p / (esc / 2 ** o); i = np.floor(q).astype(np.int64); f = (q - i).astype(np.float32); f = f * f * (3 - 2 * f); r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2]); r = r + w * _h(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, np.int64(sem * 31 + o))
        s += a * (2 * r - 1); t += a; a *= ganho
    return s / t


def lascas(p, esc, sem=0, acha=(1, 1, 1)):
    """pedra partida em blocos: devolve (distância até a emenda, sorteio do bloco)"""
    q = p / (esc * np.array(acha)); lo, hi = np.floor(q.min(0)).astype(int) - 2, np.floor(q.max(0)).astype(int) + 3; g = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
    c = g + np.stack([_h(g[:, 0], g[:, 1], g[:, 2], np.int64(sem * 7 + k)) for k in range(3)], 1); d, i = cKDTree(c).query(q, k=2, workers=2); return (d[:, 1] - d[:, 0]).astype(np.float32), _h(g[i[:, 0], 0], g[i[:, 0], 1], g[i[:, 0], 2], np.int64(sem * 7 + 5))


def tijolos(p, sem=0, lx=1.0, lz=.5, ly=.72):
    """parede feita à mão, em fiadas: devolve (distância até a massa, sorteio do tijolo)"""
    q = p + .05 * np.stack([ruido(p, 1.3, sem + k, 2) for k in range(3)], 1); k = np.floor(q[:, 2] / lz); u = q[:, 0] / lx + .5 * (k % 2) + .24 * _h(k, np.int64(sem + 61)); i = np.floor(u); w = q[:, 1] / ly + .5 * ((i + k) % 2); j = np.floor(w); f = lambda a, t: (.5 - np.abs(a - np.floor(a) - .5)) * t
    return (np.minimum(np.minimum(f(u, lx), f(q[:, 2] / lz, lz)), f(w, ly)) * 1.05).astype(np.float32), _h(i, j, k, np.int64(sem * 7 + 5))


def partes(p, modo, sem=1):
    if modo == 'tijolo': return tijolos(p, sem)
    t = p + .22 * np.stack([ruido(p, .9, sem + k, 2) for k in range(3)], 1); return lascas(t, .95 if modo == 'rocha' else 1.7, sem, (1.25, 1.0, .80))


class Mapa:
    """linhas de texto, a de cima primeiro. '#' pedra, '~' essência, o resto é vazio ou coisa colocada"""

    def __init__(s, arq):
        L = [l.rstrip('\n') for l in open(arq)]; i = L.index('MAPA'); s.info = L[:i]; L = [l for l in L[i + 1:] if l.strip()]; s.W, s.H = max(map(len, L)), len(L); L = [l.ljust(s.W, '.') for l in L]; s.G = np.array([list(l) for l in L[::-1]])      # G[z, x]
    def solido(s, x, z): x, z = np.clip(x, 0, s.W - 1), np.asarray(z); return np.where(z < 0, True, np.where(z >= s.H, s.G[s.H - 1, x] == '#', s.G[np.clip(z, 0, s.H - 1), x] == '#'))


def massa(mp, x0, x1, z0, z1, passo=.055, frente=-.62, fundo=1.7, brabo=1.0, sem=1, modo='rocha'):
    """a pedra do pedaço [x0,x1] x [z0,z1] (com folga já somada); devolve (v, f, atributos)"""
    ex, ey, ez = np.arange(x0, x1 + passo / 2, passo), np.arange(frente - .55, fundo, passo), np.arange(z0, z1 + passo / 2, passo); m = mp.solido(np.floor(ex).astype(int)[:, None], np.floor(ez).astype(int)[None])
    if not m.any(): return None
    d2 = (ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)) * passo; d2 = np.where(m, d2 + passo / 2, d2 - passo / 2); d2 = ndimage.gaussian_filter(d2, 2.6).astype(np.float32)
    # quanto falta para o topo pisável (0 = no topo): ali a pedra quase não ondula, para o pé encostar
    cima = np.full(m.shape, 9.0, np.float32); ar = np.full(len(ex), 9.0)
    for k in range(len(ez) - 1, -1, -1): ar = np.where(m[:, k], ar + passo, 0.0); cima[:, k] = ar
    cima = np.where(m, cima, -ndimage.distance_transform_edt(~m) * passo * 0); lisa = 1 - np.clip((cima - .02) / .42, 0, 1); lisa = ndimage.maximum_filter(np.where(m & (cima < .5), lisa, 0), size=(3, 9)); lisa = ndimage.gaussian_filter(lisa, 1.5)
    X, Y, Z = np.meshgrid(ex, ey, ez, indexing='ij'); D2 = d2[:, None, :]; Fy = frente - Y; Tr = Y - fundo; D = np.maximum(np.maximum(D2, Fy), Tr).astype(np.float32); D = np.broadcast_to(D, X.shape).copy(); perto = np.abs(D) < .62; p = np.stack([X[perto], Y[perto], Z[perto]], 1).astype(np.float32); L = np.broadcast_to(lisa[:, None, :], X.shape)[perto]
    fe, bl = partes(p, modo, sem); f2, b2 = lascas(p, .34, sem + 3, (1.2, 1, .9)); r = ruido(p, 2.6, sem + 9, 4); fino = ruido(p, .22, sem + 11, 3); a = brabo * (1 - .80 * L)
    A = dict(rocha=(.30, .20, .15, .07, .060, .035), tijolo=(.10, .09, .13, .055, .022, .016), terra=(.12, .30, .06, .06, .085, .020))[modo]; des = a * (A[0] * (bl - .5) + A[1] * r - A[2] * np.exp(-(fe / A[3]) ** 2) + A[4] * (b2 - .5) - A[5] * np.exp(-(f2 / .08) ** 2)) + .020 * fino * (1 - .5 * L); D[perto] -= des.astype(np.float32)
    v, f, _, _ = measure.marching_cubes(D, 0.0, spacing=(passo,) * 3, allow_degenerate=False); v = v.astype(np.float32) + np.array([ex[0], ey[0], ez[0]], np.float32); fe, bl = partes(v, modo, sem)
    viva = np.clip(ruido(v, 5.0, sem + 21, 2) * 2.2 - .35, 0, 1); den = ndimage.map_coordinates(d2, [(v[:, 0] - ex[0]) / passo, (v[:, 2] - ez[0]) / passo], order=1, mode='nearest'); at = {'fenda': fe, 'bloco': bl, 'viva': viva.astype(np.float32), 'dentro': np.clip((-den - .35) / 1.5, 0, 1).astype(np.float32)}; return v, f[:, ::-1], at      # dentro: 0 na beirada, 1 no miolo da pedra (que some no escuro)


def inclina(m): v = np.array(m[0], np.float64); v[:, 2] += K * v[:, 1]; return (v, m[1], m[2] if len(m) > 2 else {})
