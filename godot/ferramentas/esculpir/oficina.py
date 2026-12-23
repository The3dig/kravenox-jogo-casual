# Oficina de escultura: volumes por distância (SDF) viram malha, e o Blender
# (módulo bpy) põe material, luz e tira a foto com fundo transparente.
# Precisa de: pip install bpy numpy scipy scikit-image pillow  (Python 3.13)
import math, random, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage import measure
import bpy
from mathutils import Vector, Matrix

F = np.float32


def v3(*a):
    return np.array(a, dtype=F)


# ------------------------------------------------------------ volumes
class Volume:
    """Grade de distâncias. x = direita, y = para dentro da tela, z = para cima."""

    def __init__(self, lo, hi, passo):
        self.lo, self.h = np.array(lo, F), float(passo)
        self.n = np.ceil((np.array(hi, F) - self.lo) / passo).astype(int) + 1
        self.eixos = [self.lo[i] + np.arange(self.n[i], dtype=F) * passo for i in range(3)]
        self.D = np.full(self.n, 9.0, F)

    def _bloco(self, lo, hi):
        s = []
        for i in range(3):
            a = int(np.clip(math.floor((lo[i] - self.lo[i]) / self.h), 0, self.n[i] - 1))
            b = int(np.clip(math.ceil((hi[i] - self.lo[i]) / self.h) + 1, a + 1, self.n[i]))
            s.append(slice(a, b))
        x, y, z = (self.eixos[i][s[i]] for i in range(3))
        return tuple(s), x[:, None, None], y[None, :, None], z[None, None, :]

    def une(self, d, s, k):
        a = self.D[s]
        if k <= 0:
            self.D[s] = np.minimum(a, d)
        else:
            t = np.clip(0.5 + 0.5 * (a - d) / k, 0, 1)
            self.D[s] = a * (1 - t) + d * t - k * t * (1 - t)

    def tira(self, d, s, k):
        a = self.D[s]
        if k <= 0:
            self.D[s] = np.maximum(a, -d)
        else:
            t = np.clip(0.5 - 0.5 * (a + d) / k, 0, 1)
            self.D[s] = a * (1 - t) - d * t + k * t * (1 - t)

    def bola(self, c, r, k=0.1, tira=False, giro=None):
        """elipsoide: r é número ou (rx, ry, rz); giro = matriz 3x3"""
        r = np.array([r] * 3 if np.isscalar(r) else r, F)
        m = float(r.max()) + k + 0.05
        s, x, y, z = self._bloco(np.array(c) - m, np.array(c) + m)
        x, y, z = x - c[0], y - c[1], z - c[2]
        if giro is not None:
            g = np.array(giro, F)
            x, y, z = (g[0, i] * x + g[1, i] * y + g[2, i] * z for i in range(3))
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6
        d = (k0 * (k0 - 1.0) / k1).astype(F)
        (self.tira if tira else self.une)(d, s, k)

    def caixa(self, c, meia, r=0.03, k=0.02, giro=None, tira=False):
        """bloco de cantos arredondados: meia = metade de cada lado"""
        meia = np.array(meia, F)
        m = float(np.linalg.norm(meia)) + k + 0.05
        s, x, y, z = self._bloco(np.array(c) - m, np.array(c) + m)
        x, y, z = x - c[0], y - c[1], z - c[2]
        if giro is not None:
            g = np.array(giro, F)
            x, y, z = (g[0, i] * x + g[1, i] * y + g[2, i] * z for i in range(3))
        qx, qy, qz = (np.abs(e) - (h - r) for e, h in ((x, meia[0]), (y, meia[1]), (z, meia[2])))
        d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r
        (self.tira if tira else self.une)(d.astype(F), s, k)

    def viga(self, a, b, la, lb, r=0.03, k=0.02, sobra=0.0):
        """bloco comprido de a até b; la e lb = meia largura e meia fundura"""
        a, b = np.array(a, F), np.array(b, F)
        z = (b - a) / np.linalg.norm(b - a)
        x = np.cross((0, 1, 0), z)
        x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array((1, 0, 0), F)
        self.caixa((a + b) / 2, (la, lb, np.linalg.norm(b - a) / 2 + sobra), r, k, np.stack([x, np.cross(z, x), z], 1))

    def cone(self, a, b, ra, rb, k=0.1, tira=False):
        """cápsula de a até b, com raio ra numa ponta e rb na outra"""
        a, b = np.array(a, F), np.array(b, F)
        m = max(ra, rb) + k + 0.05
        s, x, y, z = self._bloco(np.minimum(a, b) - m, np.maximum(a, b) + m)
        ab = b - a
        L = float(ab @ ab) + 1e-9
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / L, 0, 1)
        d = np.sqrt((x - a[0] - ab[0] * t) ** 2 + (y - a[1] - ab[1] * t) ** 2 + (z - a[2] - ab[2] * t) ** 2) - (ra + (rb - ra) * t)
        (self.tira if tira else self.une)(d.astype(F), s, k)

    def tubo(self, pts, raios, k=0.05, n=14, tira=False):
        c = curva(pts, n)
        r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(raios)), raios)
        for i in range(len(c) - 1):
            self.cone(c[i], c[i + 1], r[i], r[i + 1], k, tira)

    def ruido(self, tam, semente=0, oitavas=1):
        """ruído suave, de -1 a 1, com manchas do tamanho 'tam'"""
        rs = np.random.RandomState(semente)
        out = np.zeros(self.n, F)
        peso = 1.0
        soma = 0.0
        for o in range(oitavas):
            t = tam / 2 ** o
            m = np.maximum(4, np.ceil(self.n * self.h / t).astype(int) + 3)
            g = rs.uniform(-1, 1, m).astype(F)
            cs = [np.arange(self.n[i], dtype=F) * self.h / t + 1.0 for i in range(3)]
            # interpola eixo por eixo (rápido)
            a = g
            for e in range(3):
                a = _cubica(a, cs[e], e)
            out += a * peso
            soma += peso
            peso *= 0.5
        return out / soma * 1.6

    def rocha(self, tam=0.3, placa=0.05, fenda=0.04, largura=0.035, semente=1, faixa=0.35, torce=0.08, forca=None):
        """quebra a superfície em placas de pedra, com fendas entre elas.
        Devolve a função que dá a fundura da fenda (0 a 1) em cada ponto."""
        rs = np.random.RandomState(semente)
        perto = np.abs(self.D) < faixa
        idx = np.nonzero(perto)
        P = np.stack([self.eixos[i][idx[i]] for i in range(3)], 1)
        if torce > 0:
            for i in range(3):
                P[:, i] += torce * self.ruido(tam * 1.1, semente * 7 + i)[idx]
        ext = np.array(self.n) * self.h
        nc = int(np.prod(ext) / tam ** 3)
        C = self.lo + rs.uniform(0, 1, (nc, 3)).astype(F) * ext
        d, q = cKDTree(C).query(P, k=2, workers=-1)
        borda = (d[:, 1] - d[:, 0]).astype(F)
        alt = rs.uniform(-1, 1, nc).astype(F)
        inc = rs.normal(0, 1, (nc, 3)).astype(F)
        inc /= np.linalg.norm(inc, axis=1, keepdims=True)
        lad = np.einsum('ij,ij->i', P - C[q[:, 0]], inc[q[:, 0]]) / tam
        f = np.clip(1 - borda / largura, 0, 1)
        muda = placa * alt[q[:, 0]] * np.clip(borda / (largura * 2), 0, 1) + placa * 1.6 * lad * np.clip(borda / (largura * 2), 0, 1) + fenda * f
        self.D[idx] += muda if forca is None else muda * forca[idx]
        campo = np.zeros(self.n, F)
        campo[idx] = f
        return campo

    def malha(self, extras=None, solta=0.03):
        """marching cubes; extras = {nome: campo} vira atributo por vértice"""
        vs, fs, _, _ = measure.marching_cubes(self.D, 0.0, spacing=(self.h,) * 3, allow_degenerate=False)
        # tira lascas soltas no ar
        g = coo_matrix((np.ones(len(fs) * 2, bool), (np.concatenate([fs[:, 0], fs[:, 1]]), np.concatenate([fs[:, 1], fs[:, 2]]))), shape=(len(vs),) * 2)
        _, comp = connected_components(g, directed=False)
        fica = (np.bincount(comp) > len(vs) * solta)[comp]
        novo = np.cumsum(fica) - 1
        fs = novo[fs[fica[fs[:, 0]]]]
        vs = vs[fica]
        at = {}
        for nome, campo in (extras or {}).items():
            at[nome] = ndimage.map_coordinates(campo, (vs / self.h).T, order=1, mode='nearest')
        return vs + self.lo, fs[:, ::-1], at


def _cubica(a, c, eixo):
    i = np.floor(c).astype(int)
    f = (c - i).astype(F)
    n = a.shape[eixo]
    pesos = [(-0.5 * f ** 3 + f ** 2 - 0.5 * f), (1.5 * f ** 3 - 2.5 * f ** 2 + 1), (-1.5 * f ** 3 + 2 * f ** 2 + 0.5 * f), (0.5 * f ** 3 - 0.5 * f ** 2)]
    forma = [1, 1, 1]
    forma[eixo] = -1
    return sum(np.take(a, np.clip(i + j - 1, 0, n - 1), axis=eixo) * p.reshape(forma) for j, p in enumerate(pesos))


def curva(pts, n=14):
    """Catmull-Rom passando por todos os pontos"""
    p = [np.array(q, F) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2])
    return np.array(out, F)


# ------------------------------------------------------------ malhas diretas
def raiz(pts, raios, semente=0, gomos=5, sulco=0.16, torce=5.0, nos=0.12, n=16, m=26, treme=0.0):
    """raiz torcida: tubo com sulcos de casca, nós e ponta fina"""
    rs = np.random.RandomState(semente)
    c = curva(pts, n)
    N = len(c)
    t = np.linspace(0, 1, N)
    r = np.interp(t, np.linspace(0, 1, len(raios)), raios)
    if treme:
        f = rs.uniform(0, 6.28, (3, 3))
        for k in range(3):
            c[:, k] += treme * r * np.sin(np.pi * t) ** 0.5 * (np.sin(t * 11 + f[k, 0]) + 0.6 * np.sin(t * 23 + f[k, 1]))
    tan = np.gradient(c, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    u = np.cross(tan[0], [0.13, 0.9, 0.31])
    u /= np.linalg.norm(u)
    f1, f2, f3 = rs.uniform(0, 6.28, 3)
    vs, su = [], []
    for i in range(N):
        u = u - tan[i] * (u @ tan[i])
        u /= np.linalg.norm(u) + 1e-9
        w = np.cross(tan[i], u)
        a = np.linspace(0, 2 * np.pi, m, endpoint=False)
        fio = np.sin(gomos * a + torce * t[i] * 3 + f1) + 0.5 * np.sin((gomos * 2 + 1) * a - torce * t[i] * 2 + f2)
        g = 1 + sulco * fio + nos * math.sin(t[i] * 17 + f3) * math.sin(t[i] * 7.3 + f2)
        su.append(fio)
        vs.append(c[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (r[i] * g)[:, None])
    vs = np.concatenate(vs + [c[:1], c[-1:]])
    fs = []
    for i in range(N - 1):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            fs += [(a, b, b + m), (a, b + m, a + m)]
    A, B = N * m, N * m + 1
    for j in range(m):
        fs += [(A, (j + 1) % m, j), (B, (N - 1) * m + j, (N - 1) * m + (j + 1) % m)]
    comp = np.concatenate([np.repeat(t, m), [0, 1]])
    return vs, np.array(fs), {'comp': comp, 'sulco': np.concatenate(su + [[0, 0]])}


def espinho(base, ponta, r, curva_=(0, 0, 0), m=14, n=9, lados=0.0):
    """dente, chifre ou garra: cone curvo de ponta fina"""
    base, ponta = np.array(base, F), np.array(ponta, F)
    meio = (base + ponta) / 2 + np.array(curva_, F)
    t = np.linspace(0, 1, n)
    c = (1 - t)[:, None] ** 2 * base + (2 * t * (1 - t))[:, None] * meio + (t ** 2)[:, None] * ponta
    r_ = r * (1 - t) ** 0.8
    r_[-1] = r * 0.02
    tan = np.gradient(c, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    u = np.cross(tan[0], [0.31, 0.77, 0.21])
    u /= np.linalg.norm(u)
    vs = []
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    for i in range(n):
        u = u - tan[i] * (u @ tan[i])
        u /= np.linalg.norm(u)
        w = np.cross(tan[i], u)
        g = 1 + lados * np.cos(3 * a)
        vs.append(c[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (r_[i] * g)[:, None])
    fs = []
    for i in range(n - 1):
        for j in range(m):
            p, q = i * m + j, i * m + (j + 1) % m
            fs += [(p, q, q + m), (p, q + m, p + m)]
    vs = np.concatenate(vs + [c[:1]])
    for j in range(m):
        fs.append((n * m, (j + 1) % m, j))
    return vs, np.array(fs), {'comp': np.concatenate([np.repeat(t, m), [0]])}


def cristal(base, ponta, r, lados=6, semente=0, ombro=0.68, fino=0.72):
    """prisma de cristal lapidado, com a ponta torta"""
    rs = np.random.RandomState(semente)
    base, ponta = np.array(base, F), np.array(ponta, F)
    ax = ponta - base
    L = np.linalg.norm(ax)
    ax /= L
    u = np.cross(ax, [0.2, 0.9, 0.3])
    u /= np.linalg.norm(u)
    w = np.cross(ax, u)
    a = np.linspace(0, 2 * np.pi, lados, endpoint=False) + rs.uniform(0, 1)
    g = rs.uniform(0.78, 1.15, lados)
    an = lambda z, k: base + ax * (L * z) + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (r * k * g)[:, None]
    o = ombro + rs.uniform(-0.1, 0.1, lados)
    ombros = base + ax * (L * o)[:, None] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * (r * g)[:, None]
    vs = np.concatenate([an(0, fino), ombros, (base + ax * L + (u * rs.uniform(-.25, .25) + w * rs.uniform(-.25, .25)) * r)[None], base[None]])
    fs = []
    T, B = 2 * lados, 2 * lados + 1
    for j in range(lados):
        k = (j + 1) % lados
        fs += [(j, k, lados + k), (j, lados + k, lados + j), (lados + j, lados + k, T), (B, k, j)]
    comp = np.concatenate([np.zeros(lados), o, [1.0, 0.0]])
    return vs, np.array(fs), {'comp': comp}


def pano(P, comp=None, lado=None, fecha=False):
    """superfície a partir de uma grade de pontos (linhas, colunas, 3)"""
    a, b = P.shape[:2]
    fs = []
    for i in range(a - 1):
        for j in range(b if fecha else b - 1):
            k = (j + 1) % b
            p, q, r, t = i * b + j, i * b + k, (i + 1) * b + k, (i + 1) * b + j
            fs += [(p, q, r), (p, r, t)]
    at = {'comp': (np.linspace(0, 1, a)[:, None] * np.ones(b)).ravel() if comp is None else np.asarray(comp).ravel()}
    if lado is not None:
        at['lado'] = np.asarray(lado).ravel()
    return P.reshape(-1, 3), np.array(fs), at


def junta(lista):
    vs, fs, at, base = [], [], {}, 0
    for v, f, a in lista:
        vs.append(v)
        fs.append(np.asarray(f) + base)
        base += len(v)
        for k in a:
            at.setdefault(k, []).append(a[k])
    return np.concatenate(vs), np.concatenate(fs), {k: np.concatenate(x) for k, x in at.items() if len(x) == len(lista)}


def espelha(m):
    v, f, a = m
    v = np.array(v)
    v[:, 0] *= -1
    return v, np.asarray(f)[:, ::-1], a


def gira(m, eixo, graus, centro=(0, 0, 0)):
    v, f, a = m
    R = np.array(Matrix.Rotation(math.radians(graus), 3, eixo), F)
    c = np.array(centro, F)
    return (np.asarray(v) - c) @ R.T + c, f, a


# ------------------------------------------------------------ Blender
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def objeto(nome, m, mat, liso=True):
    v, f, at = m
    me = bpy.data.meshes.new(nome)
    f = np.asarray(f, np.int32)
    me.vertices.add(len(v))
    me.vertices.foreach_set('co', np.asarray(v, F).ravel())
    me.loops.add(f.size)
    me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(f), liso))
    for k, x in at.items():
        a = me.attributes.new(k, 'FLOAT', 'POINT')
        a.data.foreach_set('value', np.asarray(x, F))
    me.update(calc_edges=True)
    me.validate()
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def cor(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


class Material:
    """atalho para montar nós sem repetir código"""

    def __init__(self, nome):
        self.m = bpy.data.materials.new(nome)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.sai = self.t.nodes.new('ShaderNodeOutputMaterial')

    def no(self, tipo, entradas=None, **props):
        n = self.t.nodes.new('ShaderNode' + tipo)
        for k, x in props.items():
            setattr(n, k, x)
        for k, x in (entradas or {}).items():
            e = n.inputs[k]
            if hasattr(x, 'node') or hasattr(x, 'is_output'):
                self.t.links.new(x, e)
            else:
                e.default_value = x
        return n

    def conta(self, op, a, b=None, c=None, prende=False):
        n = self.t.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = prende
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if hasattr(x, 'is_output'):
                self.t.links.new(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[0]

    def faixa(self, x, a, b, c=0.0, d=1.0):
        n = self.no('MapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, clamp=True)
        return n.outputs[0]

    def mistura(self, f, a, b, modo='MIX'):
        n = self.t.nodes.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = modo
        for i, x in ((0, f), (6, a), (7, b)):
            if hasattr(x, 'is_output'):
                self.t.links.new(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[2]

    def atributo(self, nome):
        return self.no('Attribute', attribute_name=nome).outputs['Fac']

    def barulho(self, escala, detalhe=6.0, rug=0.6, dist=0.0, vetor=None):
        e = {'Scale': escala, 'Detail': detalhe, 'Roughness': rug, 'Distortion': dist}
        if vetor is None:
            vetor = self.no('NewGeometry').outputs['Position']
        e['Vector'] = vetor
        return self.no('TexNoise', e).outputs[0]

    def quina(self):
        """0 no fundo das dobras, 1 nas quinas"""
        return self.no('NewGeometry').outputs['Pointiness']

    def relevo(self, altura, forca=0.4, dist=0.02):
        return self.no('Bump', {'Height': altura, 'Strength': forca, 'Distance': dist}).outputs[0]

    def liga(self, sh):
        self.t.links.new(sh, self.sai.inputs['Surface'])
        return self.m


def luz(tipo, pos, alvo, forca, c='#ffffff', tam=1.5):
    d = bpy.data.lights.new('luz', tipo)
    d.energy = forca
    d.color = cor(c)[:3]
    if tipo == 'AREA':
        d.size = tam
    elif tipo in ('POINT', 'SPOT'):
        d.shadow_soft_size = tam
    o = bpy.data.objects.new('luz', d)
    o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def estudio(alvo=(0, 0, 0.9), chave=420, borda=900, enche=60, c_chave='#ffe9d2', c_borda='#a070ff', c_borda2='#7a5cff', mundo='#2a2140', f_mundo=0.35):
    """luz de estúdio: uma principal quente no alto à esquerda e duas roxas por trás"""
    luz('AREA', (-3.2, -4.2, 4.6), alvo, chave, c_chave, 1.6)
    luz('AREA', (3.6, 3.2, 3.4), alvo, borda, c_borda, 1.2)
    luz('AREA', (-3.8, 3.0, 2.2), alvo, borda * 0.75, c_borda2, 1.2)
    luz('AREA', (3.0, -4.5, 0.4), alvo, enche, '#b9a6ff', 3.0)
    w = bpy.data.worlds.new('mundo')
    bpy.context.scene.world = w
    w.use_nodes = True
    fundo = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    fundo.inputs[0].default_value = cor(mundo)
    fundo.inputs[1].default_value = f_mundo


def fotografa(saida, larg, alt, centro, altura_vista, amostras=64, lado=0.0, cima=6.0, exposicao=0.0, vista='Khronos PBR Neutral'):
    """câmera sem perspectiva forte: lado = quanto gira (graus), cima = quanto olha de cima"""
    if str(arg('glb', '')).endswith('.glb'):      # em vez da foto, o modelo leve para outro jogo (ver criatura_glb.py)
        import criatura_glb
        return criatura_glb.exporta(arg('glb'), float(arg('altura', '1.8')), int(arg('tri', '10000')))
    s = bpy.context.scene
    cam = bpy.data.cameras.new('cam')
    cam.lens = 90
    o = bpy.data.objects.new('cam', cam)
    s.collection.objects.link(o)
    cam.sensor_fit = 'VERTICAL'
    cam.sensor_height = 24
    dist = altura_vista / 2 / math.tan(math.atan(12 / 90))
    a, b = math.radians(lado), math.radians(cima)
    d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    o.location = Vector(centro) + d * dist
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.camera = o
    r = s.render
    r.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = amostras
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 24
    s.cycles.use_adaptive_sampling = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y = larg, alt
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    r.image_settings.color_depth = '16'
    s.view_settings.view_transform = vista
    s.view_settings.look = 'AgX - Medium High Contrast' if vista == 'AgX' else 'None'
    s.view_settings.exposure = exposicao
    r.filepath = saida
    bpy.ops.render.render(write_still=True)


def arg(nome, padrao=None):
    for a in sys.argv[1:]:
        if a.startswith('--' + nome + '='):
            return a.split('=', 1)[1]
    return padrao
