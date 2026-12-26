# O fundo da fase, em camadas que andam mais devagar que o chão. Emenda dos lados: o que sai pela direita entra pela esquerda.
#   $PY fundo3d.py --fase=1 --camada=a|b --px=64 --am=24 --saida=/tmp/f.png      a = longe, sem buraco; b = no meio, com o vazio transparente
import time; T0 = time.time()
from rocha import *
CAM, PX, AM = arg('camada', 'a'), int(arg('px', '64')), int(arg('am', '24')); limpa(); LG, AL = (32, 18) if CAM == 'a' else (36, 18); rs = np.random.RandomState({'a': 7, 'b': 21, 'c': 5}[CAM]); esc = 2.4 if CAM == 'a' else 1.5
class Falso:      # um "mapa" sorteado de colunas, estalagmites e estalactites, que se repete a cada LG casas
    def __init__(s):
        x = np.arange(LG * 4) / 4; onda = lambda n, a, f: a * sum(np.sin(2 * np.pi * (k * x / LG + f0)) / k for k, f0 in zip(range(1, n + 1), rs.uniform(0, 1, n))); s.c = (2.6 if CAM != 'c' else 1.5) + onda(7, 1.0 if CAM != 'c' else .55, 0); s.t = AL - (2.6 if CAM != 'c' else 1.5) + onda(7, .9 if CAM != 'c' else .5, 0)
        for _ in range({'a': 9, 'b': 7, 'c': 8}[CAM]): c, l, h = rs.uniform(0, LG), rs.uniform(.35, 1.3), rs.uniform(2, 9) if CAM != 'c' else rs.uniform(.6, 1.9); d = np.abs((x - c + LG / 2) % LG - LG / 2); s.c = np.maximum(s.c, s.c + h * np.clip(1 - d / l, 0, 1) ** 1.3)
        for _ in range({'a': 12, 'b': 9, 'c': 12}[CAM]): c, l, h = rs.uniform(0, LG), rs.uniform(.3, 1.2), rs.uniform(2, 8) if CAM != 'c' else rs.uniform(.6, 2.2); d = np.abs((x - c + LG / 2) % LG - LG / 2); s.t = np.minimum(s.t, s.t - h * np.clip(1 - d / l, 0, 1) ** 1.2)
        for _ in range(2 if CAM != 'c' else 0): c, l = rs.uniform(0, LG), rs.uniform(.7, 1.3); d = np.abs((x - c + LG / 2) % LG - LG / 2); s.c = np.where(d < l, 30, s.c)
    def fino(s, ex, ez): i = (np.floor(ex * 4).astype(int)) % (LG * 4); return (ez[None] < s.c[i][:, None]) | (ez[None] > s.t[i][:, None])
fa = Falso()
class Liso:
    def solido(s, x, z): return None
import rocha as R
def massa_fina(x0, x1, passo):
    ex, ez = np.arange(x0, x1 + passo / 2, passo), np.arange(-1, AL + 1 + passo / 2, passo)
    class M_:
        def solido(s, a, b): return fa.fino(ex, ez)
    return R.massa(M_(), x0, x1, -1, AL + 1, passo, -.9, 2.2, 1.5, 40)
M = massa_fina(-3, LG + 3, .10); print('fundo', len(M[0]), round(time.time() - T0, 1), 's'); m = Material('r'); g = m.no('NewGeometry').outputs; ao = m.no('AmbientOcclusion', {'Distance': .8}, samples=6).outputs['AO']; n = m.no('TexNoise', {'Vector': g['Position'], 'Scale': 6.0, 'Detail': 8, 'Roughness': .7}).outputs[0]
mr = lambda x, a, b, c, d: m.no('MapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}).outputs[0]; mu = lambda a, b: m.no('Math', {0: a, 1: b}, operation='MULTIPLY').outputs[0]; at = lambda k: m.no('Attribute', attribute_name=k).outputs['Fac']
mx = m.no('Mix', data_type='RGBA'); m.t.links.new(mu(mr(n, .3, .7, .2, 1), mr(ao, .3, .95, 0, 1)), mx.inputs[0]); mx.inputs[6].default_value, mx.inputs[7].default_value = cor('#0c0709'), cor('#4a3230'); br = mu(mu(mr(at('fenda'), .0, .05, 1, 0), mr(at('viva'), .3, .8, 0, 1)), 5.0); bp = m.no('Bump', {'Height': n, 'Strength': .5, 'Distance': .08}).outputs[0]; s = m.no('BsdfPrincipled', {'Base Color': mx.outputs[2], 'Roughness': .85, 'Normal': bp, 'Emission Color': cor('#ff2a10'), 'Emission Strength': br}); m.t.links.new(s.outputs[0], m.sai.inputs[0]); objeto('fundo', inclina(M), m.m)
# cristais negros enormes, o que restou de onde ele caiu
C = []
for _ in range({'a': 9, 'b': 6, 'c': 5}[CAM]):
    x, h = rs.uniform(0, LG), rs.uniform(2.5, 7.5) if CAM == 'a' else rs.uniform(1.5, 4.0) if CAM == 'b' else rs.uniform(.8, 1.8); z = fa.c[int(x * 4) % (LG * 4)]; z = 2.5 if z > 20 else z; d = np.array((rs.uniform(-.35, .35), 0, 1.0))
    for ox in (-LG, 0, LG): C.append(cristal((x + ox, 1.0, z - .8), tuple(np.array((x + ox, 1.0, z)) + d * h), .22 + .10 * h, 6, int(x * 100)))
mc = Material('c'); f = mc.no('LayerWeight', {'Blend': .3}).outputs['Facing']; q = mc.no('BsdfPrincipled', {'Base Color': cor('#060309'), 'Roughness': .14, 'Coat Weight': .7, 'Emission Color': cor('#ff2814'), 'Emission Strength': mc.no('Math', {0: mc.no('Math', {0: f, 1: 3.0}, operation='POWER').outputs[0], 1: 1.6}, operation='MULTIPLY').outputs[0]}); mc.t.links.new(q.outputs[0], mc.sai.inputs[0]); objeto('cristais', inclina(junta(C)), mc.m, False)
s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value, b.inputs[1].default_value = cor('#3a2030'), .35
def sol(d, f, c, ang=12): l = bpy.data.lights.new('sol', 'SUN'); l.energy, l.color, l.angle = f, cor(c)[:3], math.radians(ang); o = bpy.data.objects.new('sol', l); s.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
sol((.3, .7, -.7), 1.6, '#c8a0a8'); sol((.2, -.7, .55), 7.0, '#ff3a18', 10); sol((-.7, -.6, -.6), 4.0, '#7a5cff', 8)
if CAM == 'a':      # a claridade vermelha que sobe do abismo, atrás de tudo
    v = np.array([[-3, 6, -2], [LG + 3, 6, -2], [LG + 3, 6, AL + 3], [-3, 6, AL + 3]], F); mb = Material('luz'); p = mb.no('SeparateXYZ', {'Vector': mb.no('NewGeometry').outputs['Position']}).outputs[2]; r = mb.no('MapRange', {'Value': p, 'From Min': 0.0, 'From Max': 15.0, 'To Min': 1.0, 'To Max': 0.0}).outputs[0]; e = mb.no('Emission', {'Color': cor('#a81408'), 'Strength': mb.no('Math', {0: mb.no('Math', {0: r, 1: 2.0}, operation='POWER').outputs[0], 1: 1.5}, operation='MULTIPLY').outputs[0]}); mb.t.links.new(e.outputs[0], mb.sai.inputs[0]); objeto('luz', (v, np.array([[0, 1, 2], [0, 2, 3]]), {}), mb.m)
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = LG; o = bpy.data.objects.new('cam', cam); s.collection.objects.link(o); o.location = (LG / 2, -30, AL / 2); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o; r = s.render; r.engine = 'CYCLES'; s.cycles.samples = AM; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; r.film_transparent = CAM != 'a'; r.resolution_x, r.resolution_y = LG * PX, AL * PX; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1; r.filepath = arg('saida'); bpy.ops.render.render(write_still=True); print('FUNDO', CAM, round(time.time() - T0, 1), 's')
