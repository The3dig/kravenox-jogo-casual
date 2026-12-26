# Os bichos se mexendo: usa a escultura pronta (larvamae.py, menores.py) e dobra a malha em cada quadro.
#   $PY bicho_mov.py --bicho=larva|longa|larvamae|eco --saida=/tmp/b [--so=anda,bote --u=90 --am=12]
import sys, os, math, runpy; AQ = os.path.dirname(os.path.abspath(__file__)); ESC = os.path.join(AQ, '..', '..', 'godot', 'ferramentas', 'esculpir'); sys.path.insert(0, ESC)
import numpy as np, bpy, materiais, oficina
from oficina import arg, curva
Q = arg('bicho'); SAI = arg('saida'); os.makedirs(SAI, exist_ok=True); CAP = {}
def captura(saida, larg, alt, centro, altura_vista, amostras=40, lado=0.0, cima=6.0, exposicao=0.0, vista='Khronos PBR Neutral'): CAP.update(centro=centro, hv=altura_vista, lado=lado, cima=cima, vista=vista)
materiais.fotografa = oficina.fotografa = captura; velho = sys.argv[:]
if Q in ('larva', 'longa', 'larvamae'): sys.argv = ['larvamae.py', '--passo=%s' % arg('passo', '0.020')] + (['--filhote'] if Q != 'larvamae' else []); G = runpy.run_path(ESC + '/larvamae.py', run_name='__main__')
else: sys.argv = ['menores.py', Q, '--passo=%s' % arg('passo', '0.018')]; G = runpy.run_path(ESC + '/menores.py', run_name='__main__')
sys.argv = velho; OB = []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    n = len(o.data.vertices); c = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', c); M = np.array(o.matrix_world); solto = np.linalg.norm(M[:3, 3]) > 1e-5 or abs(M[0, 0] - 1) > 1e-4; OB.append((o, c.reshape(-1, 3).astype(float), np.array(o.location) if solto else None))
S = lambda t, k=1.0, f=0.0: math.sin(2 * math.pi * (t * k + f))
if Q in ('larva', 'longa', 'larvamae'):
    EIXO = curva([(-1.28, 0.42, 0.12), (-0.86, 0.32, 0.33), (-0.36, 0.14, 0.48), (0.12, -0.04, 0.58), (0.44, -0.26, 0.76), (0.62, -0.46, 0.90)], 24); sn = np.linspace(0, 1, len(EIXO)); from scipy.spatial import cKDTree; ARV = cKDTree(EIXO)
    def dobra(f, extra=None):
        """f(s) = (dx, dz) do eixo; cada ponto acompanha o eixo e gira com ele"""
        D = np.array([f(s) for s in sn]); N = EIXO + np.stack([D[:, 0], 0 * sn, D[:, 1]], 1); t0, t1 = np.gradient(EIXO, axis=0), np.gradient(N, axis=0); g = np.arctan2(t1[:, 2], t1[:, 0]) - np.arctan2(t0[:, 2], t0[:, 0]); g = np.convolve(np.pad(g, 6, 'edge'), np.ones(13) / 13, 'valid')
        def move(p):
            d, i = ARV.query(p, k=4); w = 1 / (d + .05); w /= w.sum(1, keepdims=True); a = (g[i] * w).sum(1); b = (EIXO[i] * w[..., None]).sum(1); n = (N[i] * w[..., None]).sum(1); q = p - b; c, s = np.cos(a), np.sin(a); r = np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], 1) + n; r[:, 2] = np.where(r[:, 2] < .012, .012 + (r[:, 2] - .012) * .12, r[:, 2]); return extra(r) if extra else r
        return move
    L = 1.0 if Q != 'longa' else 1.35; onda = lambda t, A=.085, B=.05: (lambda s: (B * math.sin(2 * math.pi * (s * 1.35 - t) + 1.4) * (1 - .5 * s), A * max(0, math.sin(2 * math.pi * (s * 1.35 - t))) * (1.1 - .55 * s) + .02 * S(t, 1, .2) * s)); est = lambda fx, fz, cx=-.3: (lambda r: np.stack([cx + (r[:, 0] - cx) * fx, r[:, 1], r[:, 2] * fz], 1))
    MOV = {'anda': [dobra(onda(i / 8), est(L, 1 / L ** .4) if Q == 'longa' else None) for i in range(8)],
           'arma': [dobra(lambda s, k=k: (-.34 * k * s, .30 * k * math.sin(math.pi * s) + .10 * k * s), est(L ** (1 - k), 1.0)) for k in (.4, .8, 1.0)], 'bote': [dobra(lambda s, k=k: (.22 * k * s, (.34 - .3 * k) * s + .16 * math.sin(math.pi * s)), est(1.16, .92)) for k in (.3, 1.0)], 'dano': [dobra(lambda s: (-.20 * s, .16 * s), est(.94, 1.06)), dobra(lambda s: (-.08 * s, .06 * s))]}
    if Q == 'larvamae':
        MOV = {'parada': [dobra(lambda s, t=i / 10: (.030 * S(t, 1, s * .2) * s, .035 * S(t, 1, -s * .35) * (.3 + s))) for i in range(10)], 'anda': [dobra(onda(i / 8, .11, .07)) for i in range(8)], 'arma': [dobra(lambda s, k=k: (-.30 * k * s, .26 * k * math.sin(math.pi * s) + .02 * k * s)) for k in (.35, .75, 1.0)],
               'corre': [dobra(lambda s, t=i / 6: (.16 * s + .05 * S(t, 1, -s), .15 * max(0, S(t, 1, -s * 1.5)) * (1.1 - .6 * s) - .10 * s), est(1.10, .95)) for i in range(6)], 'ruge': [dobra(lambda s, k=k, j=j: (-.18 * k * s ** 2, .42 * k * s ** 2 + .02 * j * s)) for k, j in ((.4, 0), (1.0, 0), (1.0, 1), (1.0, -1), (1.0, 1), (.7, 0))], 'cospe': [dobra(lambda s, k=k: (.20 * k * s ** 2, -.02 * k * s)) for k in (-1.0, -.5, 1.0, .5)],
               'salta': [dobra(lambda s: (-.12 * s, -.10 * math.sin(math.pi * s)), est(1.05, .84)), dobra(lambda s: (.06 * s, .30 * math.sin(math.pi * s) + .16 * s), est(1.0, 1.10)), dobra(lambda s: (.02 * s, .10 * math.sin(math.pi * s)), est(1.0, 1.06)), dobra(lambda s: (0, -.06 * s), est(1.16, .72))], 'tonta': [dobra(lambda s, t=i / 6: (.06 * S(t) * s, -.20 * s + .03 * S(t, 2) * s), est(1.06, .90)) for i in range(6)],
               'morre': [dobra(lambda s, k=k: (-.10 * k * s, .30 * max(0, k * (1 - k) * 3) * s - .34 * k * s), est(1 + .14 * k, 1 - .45 * k)) for k in (0, .2, .45, .7, .9, 1.0)]}
else:
    zs = np.concatenate([p[:, 2] if l is None else l[None, 2] for _, p, l in OB]); z0, z1 = np.percentile(zs, .5), np.percentile(zs, 99.5); H = z1 - z0
    def flutua(t, incl=0.0, A=.10, puxa=0.0):
        def move(p): u = np.clip((p[:, 2] - z0) / H, 0, 1); b = (1 - u) ** 1.4; r = p.copy(); r[:, 0] += H * (A * b * np.sin(2 * np.pi * (t - u * .8)) - incl * b + puxa * u ** 2); r[:, 1] += H * .5 * A * b * np.cos(2 * np.pi * (t - u * .6)); r[:, 2] += H * .02 * math.sin(2 * math.pi * t) * u; return r
        return move
    MOV = {'anda': [flutua(i / 8, .12) for i in range(8)], 'arma': [flutua(i / 6, -.16, .05, -.14) for i in range(2)], 'bote': [flutua(i / 4, .52, .08, .16) for i in range(3)], 'dano': [flutua(.2, -.24, .12, -.18), flutua(.5, -.1, .1, -.06)]}
U, AM = float(arg('u', '90')), int(arg('am', '12')); s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o; c.type = 'ORTHO'; a, b = math.radians(float(arg('lado', '-12' if Q != 'eco' else '-34'))), math.radians(8.0); d = np.array((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); LU, AU = float(arg('lu', '3.7')), float(arg('au', '2.6')); cen = np.array((float(arg('cx', '-.1')), 0, AU / 2 - .28)); from mathutils import Vector; o.location = Vector(cen + d * 12); o.rotation_euler = Vector(-d).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = LU
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = AM; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 16; s.cycles.use_adaptive_sampling = True; r.film_transparent = True; r.resolution_x, r.resolution_y = int(LU * U), int(AU * U); r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = CAP.get('vista', 'Khronos PBR Neutral'); s.view_settings.exposure = .15
for n in (arg('so').split(',') if arg('so') else MOV):
    for i, f in enumerate(MOV[n]):
        for ob, p, l in OB:
            if l is None: ob.data.vertices.foreach_set('co', f(p).astype(np.float32).ravel()); ob.data.update()
            else: ob.location = f(l[None])[0]
        r.filepath = '%s/%s-%02d.png' % (SAI, n, i); bpy.ops.render.render(write_still=True)
print('BICHO', Q, sum(len(MOV[n]) for n in MOV), 'quadros', r.resolution_x, r.resolution_y, 'pontos', sum(len(p) for _, p, _ in OB))
