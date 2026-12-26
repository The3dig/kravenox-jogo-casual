# Fotografa um pedaço da fase, esculpido em 3D a partir do mapa.  $PY fase3d.py --fase=1 --x=0 --z=0 --larg=16 --alt=11 --px=96 --am=32 --saida=/tmp/p.png
import time; T0 = time.time()
from rocha import *
from pecas import *
from rocha import K
from temas import tema
import json
AQ = os.path.dirname(os.path.abspath(__file__)); mp = Mapa(f"{AQ}/../fases/{arg('fase', '1')}.txt"); X0, Z0, LG, AL, PX, AM = int(arg('x', '0')), int(arg('z', '0')), int(arg('larg', '16')), int(arg('alt', '11')), int(arg('px', '96')), int(arg('am', '32')); limpa(); TM = tema(arg('tema', arg('fase', '1'))); C0, C1, CL = TM['pedra']; DJ = json.load(open(f"{AQ}/../fases/{arg('fase', '1')}.json")); rs = np.random.RandomState(X0 * 131 + Z0 * 17 + 5)
def mat_rocha(c0, c1, claro, brasa, forca):
    m = Material('rocha'); g = m.no('NewGeometry').outputs; at = lambda n: m.no('Attribute', attribute_name=n).outputs['Fac']; rn = lambda e, d=6, r=.6: m.no('TexNoise', {'Vector': g['Position'], 'Scale': e, 'Detail': d, 'Roughness': r}).outputs[0]
    faixa = lambda x, a, b, c=0.0, d=1.0: m.no('MapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}).outputs[0]
    def mix(f, a, b): n = m.no('Mix', data_type='RGBA'); m.t.links.new(f, n.inputs[0]) if hasattr(f, 'node') else setattr(n.inputs[0], 'default_value', f); [m.t.links.new(q, n.inputs[k]) if hasattr(q, 'node') else setattr(n.inputs[k], 'default_value', q) for q, k in ((a, 6), (b, 7))]; return n.outputs[2]
    conta = lambda op, a, b: m.no('Math', {0: a, 1: b}, operation=op).outputs[0]; ao = m.no('AmbientOcclusion', {'Distance': .45}, samples=6).outputs['AO']; q = g['Pointiness']; n1, n2 = rn(1.3), rn(16, 8, .72)
    x = mix(faixa(n1, .3, .7), cor(c0), cor(c1)); x = mix(conta('MULTIPLY', at('bloco'), .55), x, cor(c0)); x = mix(faixa(rn(.23, 3), .42, .62, 0, .45), x, cor(TM['mancha'])); x = mix(conta('MULTIPLY', faixa(q, .505, .58), faixa(n2, .3, .65, .25, 1)), x, cor(claro)); x = mix(faixa(ao, .25, .95, .95, 0), x, (.002, .0015, .003, 1))
    v = m.no('SeparateXYZ', {'Vector': g['Normal']}).outputs[2]; x = mix(conta('MULTIPLY', faixa(v, .55, .95), faixa(n2, .35, .6, .15, .75)), x, cor(claro)); f = m.no('AttributeX', {}) if False else at('fenda'); br = conta('MULTIPLY', faixa(f, .004, .034, 1, 0), faixa(at('viva'), .10, .7)); lum = conta('MULTIPLY', br, faixa(rn(3.0), .35, .7, .3, 1))
    dn = faixa(at('dentro'), .0, 1.0, 1.0, .0); x = mix(conta('SUBTRACT', 1.0, dn), x, (.0016, .0010, .0022, 1)); lum = conta('MULTIPLY', lum, faixa(at('dentro'), .15, .8, 1, .0)); alt = conta('ADD', conta('MULTIPLY', n2, .7), rn(60, 4, .8)); rel = m.no('Bump', {'Height': alt, 'Strength': .55, 'Distance': .03}).outputs[0]; s = m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': faixa(n2, .3, .7, .55, .92), 'Normal': rel, 'Emission Color': cor(brasa), 'Emission Strength': conta('MULTIPLY', lum, forca)}); m.t.links.new(s.outputs[0], m.sai.inputs[0]); return m.m
def mat_essencia(c, forca):
    m = Material('essencia'); g = m.no('NewGeometry').outputs['Position']; n = m.no('TexNoise', {'Vector': g, 'Scale': 1.6, 'Detail': 6, 'Distortion': 1.6}).outputs[0]; r = m.no('MapRange', {'Value': n, 'From Min': .42, 'From Max': .62, 'To Min': .12, 'To Max': 1.0}).outputs[0]; e = m.no('Emission', {'Color': cor(c), 'Strength': m.no('Math', {0: r, 1: forca}, operation='MULTIPLY').outputs[0]}); m.t.links.new(e.outputs[0], m.sai.inputs[0]); return m.m
def mat_cristal(c0, c1, brilho):
    m = Material('cristal'); c = m.no('Attribute', attribute_name='comp').outputs['Fac']; g = m.no('LayerWeight', {'Blend': .35}).outputs['Facing']; mx = m.no('Mix', data_type='RGBA'); m.t.links.new(c, mx.inputs[0]); mx.inputs[6].default_value, mx.inputs[7].default_value = cor(c0), cor(c1); s = m.no('BsdfPrincipled', {'Base Color': mx.outputs[2], 'Roughness': .16, 'Coat Weight': .6, 'Emission Color': cor(c1), 'Emission Strength': m.no('Math', {0: m.no('Math', {0: c, 1: g}, operation='MULTIPLY').outputs[0], 1: brilho}, operation='MULTIPLY').outputs[0]}); m.t.links.new(s.outputs[0], m.sai.inputs[0]); return m.m
F_ = 2; M = massa(mp, X0 - F_, X0 + LG + F_, Z0 - F_, Z0 + AL + F_, float(arg('passo', '.055')), brabo=TM['brabo'], modo=TM['modo'])
if M:
    print('pedra', len(M[0]), 'pontos', round(time.time() - T0, 1), 's'); objeto('pedra', inclina(M), mat_rocha(C0, C1, CL, TM['brasa'], TM['forca']))
# a essência no fundo dos fossos
P = []
for x in range(X0 - F_, X0 + LG + F_):
    if not 0 <= x < mp.W: continue
    c = [z for z in range(mp.H) if mp.G[z, x] == '~']
    if c: z = max(c) + .62; P.append((x, z))
ess, frt = mat_essencia(TM['ess'], TM['ess_f']), None
if P:
    m = Material('fossa'); g = m.no('Attribute', attribute_name='fundura').outputs['Fac']; n = m.no('TexNoise', {'Vector': m.no('NewGeometry').outputs['Position'], 'Scale': 1.1, 'Detail': 5}).outputs[0]; q = m.no('Math', {0: m.no('Math', {0: g, 1: 2.2}, operation='POWER').outputs[0], 1: m.no('MapRange', {'Value': n, 'From Min': .3, 'From Max': .7, 'To Min': .4, 'To Max': 2.6}).outputs[0]}, operation='MULTIPLY').outputs[0]; e = m.no('Emission', {'Color': cor(TM['fossa']), 'Strength': q}); m.t.links.new(e.outputs[0], m.sai.inputs[0]); frt = m.m
    for x, z in P: objeto(f'ess{x}', inclina((np.array([[x, -.50, z], [x + 1, -.50, z], [x + 1, 1.7, z], [x, 1.7, z]], F), np.array([[0, 1, 2], [0, 2, 3]]), {})), ess); b0 = min(k for k in range(mp.H) if mp.G[k, x] == '~') - .3; q = inclina((np.array([[x, -.50, b0], [x + 1, -.50, b0], [x + 1, -.50, z], [x, -.50, z]], F), np.array([[0, 1, 2], [0, 2, 3]]), {'fundura': np.array([0, 0, 1, 1], F)})); objeto(f'fre{x}', q, frt)
# pedras soltas e cristais nos topos e nos tetos
topo = [(x, z + 1) for x in range(X0 - F_, X0 + LG + F_) for z in range(mp.H - 1) if 0 <= x < mp.W and mp.G[z, x] == '#' and mp.G[z + 1, x] not in '#~']; teto = [(x, z) for x in range(X0 - F_, X0 + LG + F_) for z in range(1, mp.H) if 0 <= x < mp.W and mp.G[z, x] == '#' and mp.G[z - 1, x] not in '#~']
S, C, N_, CP, CG, PT = [], [], [], [], [], []
PC = monta(DJ.get('decor', []), X0 - F_, X0 + LG + F_, Z0 - F_, Z0 + AL + F_)
for x, z in topo:
    q = np.random.RandomState(x * 97 + z * 13)
    for _ in range(q.poisson(TM['topo']['pedra'])): r = q.uniform(.03, .10); v, f, a = cristal((x + q.uniform(), q.uniform(-.55, 1.2), z - r * .5), (x + q.uniform(), q.uniform(-.55, 1.2), z + r), r * 1.4, 6, int(q.randint(999)), .6, .9); c = v.mean(0); v = (v - c) * (1, 1, .7) + (x + q.uniform(), q.uniform(-.5, 1.2), z + r * .1); S.append((v, f, a))
    if q.uniform() < TM['topo']['cristal']:
        cx, cy = x + q.uniform(.1, .9), q.uniform(.55, 1.2)
        for _ in range(q.randint(3, 7)): h = q.uniform(.35, 1.15); d = np.array((q.uniform(-.5, .5), q.uniform(-.2, .2), 1.0)); (C if q.uniform() < .55 else N_).append(cristal((cx + q.uniform(-.25, .25), cy, z - .1), tuple(np.array((cx, cy, z)) + d * h), .075 + .07 * h, 6, int(q.randint(999))))
for x, z in topo:      # capim seco, ossos e cogumelos, conforme o lugar
    q = np.random.RandomState(x * 31 + z * 57 + 11); T_ = TM['topo']; livre = mp.G[z, x] != '^'
    for _ in range(q.poisson(T_['capim'] * 2.2)): a, y, h = x + q.uniform(), q.uniform(-.5, 1.4), q.uniform(.14, .50); CP.append(espinho((a, y, z - .05), (a + q.uniform(-.24, .24), y + q.uniform(-.1, .1), z + h), .020 + .03 * h, (q.uniform(-.12, .12), 0, 0), 5, 5, .5))
    if livre and q.uniform() < T_['osso']: a, y = x + q.uniform(.2, .8), q.uniform(.3, 1.2); cranio(PC, a, z, .17 + .08 * q.uniform(), y, int(q.randint(99))) if q.uniform() < .5 else costelas(PC, a, z, 1.2, .75, y, int(q.randint(99)), 4)
    if livre and q.uniform() < T_['cogumelo']:
        for _ in range(q.randint(2, 6)): a, y, h, r = x + q.uniform(), q.uniform(-.3, 1.3), q.uniform(.12, .42), q.uniform(.06, .14); CG.append(torno([(0, r * .28), (h * .8, r * .22), (h * .8, r), (h * .92, r * .8), (h + r * .3, r * .1)], (a, y, z - .02), 10, .5))
for x, z in [(x, z) for x in range(X0 - F_, X0 + LG + F_) for z in range(mp.H) if 0 <= x < mp.W and mp.G[z, x] == '^']:      # espinhos que ferem
    q = np.random.RandomState(x * 7 + z * 5); teto_ = z + 1 < mp.H and mp.G[z + 1, x] == '#' and mp.G[max(z - 1, 0), x] != '#'; s_, b_ = (-1, z + 1) if teto_ else (1, z)
    for k in range(6): a, y, h = x + (k + q.uniform(.1, .9)) / 6, q.uniform(-.5, .6), q.uniform(.55, .95); PT.append(espinho((a, y, b_ - s_ * .1), (a + q.uniform(-.14, .14), y, b_ + s_ * h), .10, (q.uniform(-.08, .08), 0, 0), 9, 7, .3))
for x, z in teto if TM['teto'] == 'raiz' else []:
    q = np.random.RandomState(x * 57 + z * 71 + 3)
    for _ in range(q.poisson(.55)): a, y, h = x + q.uniform(), q.uniform(-.2, 1.3), q.uniform(.4, 1.7); PC.setdefault('raiz', []).append(tubo_([(a, y, z + .15), (a + q.uniform(-.15, .15), y, z - h * .5), (a + q.uniform(-.3, .3), y, z - h)], .05 + .02 * h, .012, int(q.randint(99)), 5, 7))
for x, z in teto if TM['teto'] == 'cristal' else []:
    q = np.random.RandomState(x * 57 + z * 71 + 3)
    for _ in range(q.poisson(.7)): a, y, h = x + q.uniform(), q.uniform(-.1, 1.2), q.uniform(.25, 1.1); (C if q.uniform() < .5 else N_).append(cristal((a, y, z + .12), (a + q.uniform(-.25, .25), y, z - h), .06 + .08 * h, 6, int(q.randint(999))))
for x, z in teto if TM['teto'] == 'espinho' else []:
    q = np.random.RandomState(x * 57 + z * 71 + 3)
    for _ in range(q.poisson(1.1)): h = q.uniform(.25, 1.0); S.append(espinho((x + q.uniform(), q.uniform(-.2, 1.2), z + .12), (x + q.uniform(), q.uniform(-.2, 1.2), z - h), .10 + .12 * h, (0, 0, 0), 9, 7, .2))
if S: objeto('soltas', inclina(junta(S)), mat_rocha(C0, C1, CL, TM['brasa'], 0.0), False)
if CP: objeto('capim', inclina(junta(CP)), pinta('capim', TM))
if CG: objeto('cogu', inclina(junta(CG)), pinta('cogumelo', TM))
if PT: objeto('pontas', inclina(junta(PT)), pinta('ponta', TM))
if PC: poe(PC, TM)
if C: objeto('vivos', inclina(junta(C)), mat_cristal(*TM['vivo']), False)
if N_: objeto('negros', inclina(junta(N_)), mat_cristal(*TM['negro']), False)
# luz: um fio frio por trás e por cima, um pouco de frente, e o vermelho que sobe dos fossos
s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value, b.inputs[1].default_value = cor(TM['mundo'][0]), TM['mundo'][1]; cx, cz = X0 + LG / 2, Z0 + AL / 2
def sol(d, f, c, ang=12): l = bpy.data.lights.new('sol', 'SUN'); l.energy, l.color, l.angle = f, cor(c)[:3], math.radians(ang); o = bpy.data.objects.new('sol', l); s.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
[sol(*q) for q in TM['sois']]
for x, z in P[::2]: l = bpy.data.lights.new('b', 'AREA'); l.energy, l.color, l.size = 55, cor(TM['luz_fossa'])[:3], 1.6; o = bpy.data.objects.new('b', l); s.collection.objects.link(o); o.location = (x + .5, -.2, z + .15); o.rotation_euler = (math.pi, 0, 0)
# luzes próprias da fase: [x, z, y, cor, força, tamanho]
for x, z, y, c, f, tam in DJ.get('luzes', []):
    if X0 - 9 < x < X0 + LG + 9 and Z0 - 9 < z < Z0 + AL + 9: l = bpy.data.lights.new('p', 'POINT'); l.energy, l.color, l.shadow_soft_size = f, cor(c)[:3], tam * .4; o = bpy.data.objects.new('p', l); s.collection.objects.link(o); o.location = (x, -y, z + K * y if 'K' in globals() else z)
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = max(LG, AL); o = bpy.data.objects.new('cam', cam); s.collection.objects.link(o); o.location = (cx, -30, cz); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o; r = s.render; r.engine = 'CYCLES'; s.cycles.samples = AM; s.cycles.use_denoising = True; s.cycles.max_bounces = int(arg('ricochete', '4')); s.cycles.diffuse_bounces = s.cycles.glossy_bounces = min(4, int(arg('ricochete', '4'))); s.cycles.transmission_bounces = s.cycles.volume_bounces = 0; s.cycles.use_adaptive_sampling = True; r.film_transparent = True; r.resolution_x, r.resolution_y = LG * PX, AL * PX; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = TM['expo']; r.filepath = arg('saida', '/tmp/p.png'); bpy.ops.render.render(write_still=True); print('PEDACO pronto em', round(time.time() - T0, 1), 's')
