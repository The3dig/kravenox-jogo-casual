# Do molde ao boneco que anda: malha leve, texturas pequenas, esqueleto, três animações e o
# modelo.glb (chamado por evolucoes3d.py --glb=1).
from oficina import *
import mathutils, os

OSSOS = {  # nome: (começo, fim, pai)
    'raiz': ((0, 0, 0), (0, 0, .6), None), 'quadril': ((0, .10, 1.35), (0, .08, 1.95), 'raiz'), 'tronco': ((0, .08, 1.95), (0, .02, 3.05), 'quadril'), 'cabeca': ((0, 0, 3.10), (0, 0, 5.40), 'tronco'),
    'braco_e': ((-1.02, .05, 2.90), (-1.72, -.03, 2.25), 'tronco'), 'mao_e': ((-1.72, -.03, 2.25), (-1.95, -.35, 1.15), 'braco_e'), 'braco_d': ((1.02, .05, 2.90), (1.72, -.03, 2.25), 'tronco'), 'mao_d': ((1.72, -.03, 2.25), (1.95, -.35, 1.15), 'braco_d'),
    'perna_e': ((-.74, .10, 1.42), (-.81, .0, .55), 'quadril'), 'pe_e': ((-.81, .0, .55), (-.95, -.75, .12), 'perna_e'), 'perna_d': ((.74, .10, 1.42), (.81, .0, .55), 'quadril'), 'pe_d': ((.81, .0, .55), (.95, -.75, .12), 'perna_d'),
    'cauda1': ((0, .55, 1.38), (0, 1.35, .90), 'quadril'), 'cauda2': ((0, 1.35, .90), (0, 2.30, .45), 'cauda1'), 'cauda3': ((0, 2.30, .45), (0, 3.45, .34), 'cauda2'),
    'asa_e': ((-.55, .45, 3.10), (-2.40, 1.05, 4.90), 'tronco'), 'asa_d': ((.55, .45, 3.10), (2.40, 1.05, 4.90), 'tronco'), 'saia': ((0, .55, 1.80), (0, 1.0, 1.50), 'quadril')}


def d_elip(p, c, r): q = (p - np.array(c, F)) / np.array(r, F); return (np.linalg.norm(q, axis=1) - 1) * min(r)


def d_tubo(p, pts, raios):
    """distância à superfície do tubo e em que ponto dele (0 a 1)"""
    c = curva(pts, 10); r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(raios)), raios); best = np.full(len(p), 9e9, F); t = np.zeros(len(p), F)
    for i in range(len(c)):
        d = np.linalg.norm(p - c[i], axis=1) - r[i]; m = d < best; best[m] = d[m]; t[m] = i / (len(c) - 1)
    return best, t


def pesos_corpo(p):
    """quanto cada osso manda em cada ponto do corpo: pela parte (cabeça, braço...) mais próxima"""
    g = {}; suave = lambda t, a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
    g['cabeca'] = np.minimum(np.minimum(d_elip(p, (0, -.04, 4.25), (1.41, 1.27, 1.23)), d_elip(p, (0, -.22, 3.62), (1.15, 1.02, .62))), d_elip(p, (0, -1.02, 3.86), (.5, .36, .26)))
    tr = np.minimum(np.minimum(d_elip(p, (0, .04, 2.05), (1.15, .97, 1.14)), d_elip(p, (0, .02, 2.82), (1.0, .76, .5))), d_elip(p, (0, .52, 2.45), (.88, .62, 1.0))); D = {}
    for s, l in (('e', -1), ('d', 1)):
        b, t = d_tubo(p, [(1.00 * l, .05, 2.92), (1.50 * l, .0, 2.52), (1.84 * l, -.08, 2.02), (1.93 * l, -.20, 1.58), (1.92 * l, -.35, 1.15)], [.33, .355, .345, .315, .42]); D['b' + s] = (b, t)
        q, u = d_tubo(p, [(.70 * l, .12, 1.42), (.82 * l, .02, .92), (.80 * l, .0, .42)], [.46, .40, .36]); f = d_elip(p, (1.02 * l, -.45, .2), (.62, .85, .28)); D['p' + s] = (q, u, f)
    c, tc = d_tubo(p, [(0, .50, 1.40), (0, 1.20, .98), (0, 2.00, .55), (0, 2.80, .30), (0, 3.45, .34)], [.56, .43, .29, .165, .03])
    W = {}; todos = [g['cabeca'], tr, D['be'][0], D['bd'][0], np.minimum(D['pe'][0], D['pe'][2]), np.minimum(D['pd'][0], D['pd'][2]), c]; m = np.min(todos, 0); k = .13; e = [np.exp(-np.clip(x - m, 0, 9) / k) for x in todos]; soma = sum(e); e = [x / soma for x in e]
    W['cabeca'] = e[0]; h = suave(p[:, 2], 1.45, 2.15); W['tronco'] = e[1] * h; W['quadril'] = e[1] * (1 - h)
    for s, i in (('e', 2), ('d', 3)): t = suave(D['b' + s][1], .34, .56); W['braco_' + s] = e[i] * (1 - t); W['mao_' + s] = e[i] * t
    for s, i in (('e', 4), ('d', 5)): t = suave(-p[:, 2], -.62, -.36); W['perna_' + s] = e[i] * (1 - t); W['pe_' + s] = e[i] * t
    a, b = suave(tc, .22, .40), suave(tc, .55, .72); W['cauda1'] = e[6] * (1 - a); W['cauda2'] = e[6] * a * (1 - b); W['cauda3'] = e[6] * a * b; return W


def grava_pesos(o, W):
    """no máximo quatro ossos por ponto, somando 1"""
    ns = list(W); M = np.stack([W[n] for n in ns], 1); corte = np.sort(M, 1)[:, -4][:, None] if M.shape[1] >= 4 else 0; M = np.where((M >= corte) & (M > .02), M, 0); M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
    for j, n in enumerate(ns):
        g = o.vertex_groups.new(name=n); q = np.round(M[:, j] * 100).astype(int)
        for v in np.unique(q[q > 0]): g.add(np.nonzero(q == v)[0].tolist(), v / 100, 'REPLACE')


def para_fora(m):
    """garante as faces viradas para fora (volume positivo): senão o jogo ilumina ao contrário"""
    v, f, a = m; v = np.asarray(v, np.float64); f = np.asarray(f); c = v.mean(0); q = (v - c)[f]; vol = np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum(); return (m[0], f[:, ::-1] if vol < 0 else f, a)


def pontos(o): co = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', co); return co.reshape(-1, 3)


def aplica(o, tipo, **k):
    m = o.modifiers.new('m', tipo)
    for a, b in k.items(): setattr(m, a, b)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name); o.select_set(False)


K = .3          # 6 unidades da arte viram 1,8 de altura (o que o MMO pediu)


def carta_do_corpo(ps):
    """sombra dos cantos e relevo, fotografados do molde em alta por trás e pela frente: a malha
    leve perde os sulcos, a textura guarda. Vale para as dez, então faz uma vez só."""
    f = '/tmp/kx3d-carta.npz'
    if os.path.exists(f): return np.load(f)['c']
    limpa(); m = Material('carta'); ao = m.no('AmbientOcclusion', {'Distance': .55}, samples=12).outputs['AO']; q = m.quina(); n = m.barulho(24, 8, .7)
    v = m.conta('MULTIPLY', m.conta('POWER', ao, 1.5), m.conta('ADD', m.faixa(q, .43, .50, .25, 1.0), m.faixa(q, .505, .58, 0.0, .75))); v = m.conta('MULTIPLY', v, m.faixa(n, .25, .75, .88, 1.10))
    objeto('corpo', ps['corpo'], m.liga(m.no('Emission', {'Color': v, 'Strength': 1.0}).outputs[0])); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = 512, 640; s.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; o_ = []
    for lado in (-1, 1):
        c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'VERTICAL'; c.ortho_scale = 6.0; c.clip_end = 60; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = (0, 20 * lado, 3.0); o.rotation_euler = (math.radians(90), 0, 0 if lado < 0 else math.radians(180)); s.camera = o; r.filepath = '/tmp/kx3d-carta%d.png' % lado; bpy.ops.render.render(write_still=True)
        from PIL import Image as Im
        a = np.asarray(Im.open(r.filepath).convert('RGBA')).astype(F) / 255; al = a[..., 3]; v = np.where(al > .5, a[..., 0], 0); w = (al > .5).astype(F)       # estica a cor para fora da silhueta: sem risco claro na emenda
        for sg in (2, 5, 12, 30): b, bw = ndimage.gaussian_filter(v * w, sg), ndimage.gaussian_filter(w, sg); m2 = (w < .5) & (bw > .02); v = np.where(m2, b / np.maximum(bw, 1e-3), v); w = np.where(m2, 1, w)
        o_.append(v)
    c = np.stack(o_); np.savez_compressed(f, c=c); return c


# folha de textura do corpo, 1024 x 1024: frente (0,0)-(512,640), costas (512,0)-(1024,640); embaixo, amostras
def uv_corpo(o):
    """cada face usa a carta da frente ou a das costas, conforme para onde olha"""
    me = o.data; co = pontos(o) / K; nl = len(me.loops); li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li); tri = co[li].reshape(-1, 3, 3); nr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); T = np.repeat(nr[:, 1] > 0, 3)      # só triângulos: três cantos por face
    p = co[li]; x = np.clip(p[:, 0] / 6.0 * 640 / 512 + .5, .004, .996); u = np.where(T, .5 + (1 - x) * .5, x * .5); v = 1 - (1 - np.clip(p[:, 2] / 6.0, .003, .997)) * .625
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.stack([u, v], 1).astype(F).ravel())


def uv_amostra(o, comp, faixa):
    """faixa de cor (0 espinho, 1 dente, 2 olho) ao longo da peça"""
    me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); l = me.uv_layers.new(name='UVMap'); u = .02 + .96 * np.clip(np.asarray(comp, F)[li], 0, 1); l.data.foreach_set('uv', np.stack([u, np.full(len(li), 1 - (.70 + .10 * faixa))], 1).astype(F).ravel())


def pbr(nome, tex, brilho, rug):
    """só o que o glTF tem de fábrica: cor, brilho e aspereza (sem extensão nenhuma)"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = 0.0; p.inputs['Emission Strength'].default_value = 1.0; m.use_backface_culling = True
    for im, e in ((tex, 'Base Color'), (brilho, 'Emission Color')): n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.links.new(n.outputs[0], p.inputs[e])
    return m


def exporta(N, SAI, ps, laminas, sulco, brasa, viva, cores, textura):
    carta = carta_do_corpo(ps); ps = {k_: para_fora(m_) if k_ == 'corpo' else m_ for k_, m_ in ps.items()}; laminas = [para_fora(m_) for m_ in laminas]
    # espinhos, dentes e olhos: são muitos pedaços iguais numa malha só; um pedaço decide por todos
    for k_, u_, g_ in (('espinhos', 141, 266), ('dentes', 81, 150), ('olhos', 420, 784)):
        v_, f_, a_ = ps[k_]; m_ = (v_[:u_], f_[(f_ < u_).all(1)], {}); ps[k_] = (v_, f_[:, ::-1], a_) if not np.array_equal(para_fora(m_)[1], m_[1]) else ps[k_]
    limpa(); s = bpy.context.scene; s.render.fps = 30; rs = np.random.default_rng(5); objs = []
    from PIL import Image as Im
    # ---- texturas do corpo
    red = lambda a: np.asarray(Im.fromarray(a.astype(F), 'F').resize((512, 640), Im.LANCZOS))      # a arte tem 480 x 600: a carta mostra 4,8 x 6 unidades, com folga dos lados
    def arte(a): q = np.zeros((600, 480), F) + a[..., 0]; return red(q)
    base, luz_ = np.zeros((1024, 1024, 3), F), np.zeros((1024, 1024, 3), F); lg = ndimage.gaussian_filter(rs.standard_normal((640, 512)), 24); lg /= lg.std()
    for i in (0, 1):
        su, br = arte(sulco), arte(brasa); su, br = (su[:, ::-1], br[:, ::-1]) if i else (su, br); c = np.clip(.112 * carta[i] ** 1.25 * (1 + .06 * lg) + .012, .008, .30)[..., None] * np.array([.98, .95, 1.07], F) * (1 - .9 * su[..., None]); base[:640, 512 * i:512 * i + 512] = c; luz_[:640, 512 * i:512 * i + 512] = np.clip(br[..., None] * (viva * 1.05 + .30 * br[..., None] ** 3), 0, 1)
    x = np.linspace(0, 1, 1024)[None, :, None]
    for i, (a, b, l) in enumerate((((.075, .07, .085), (.27, .255, .30), (0, 0, 0)), ((.20, .19, .21), (.46, .44, .48), (0, 0, 0)), ((.16, .0, .0), (.16, .0, .0), (1, .02, 0)))): y0 = 666 + 102 * i; base[y0:y0 + 102] = np.array(a) * (1 - x) + np.array(b) * x; luz_[y0:y0 + 102] = np.array(l)
    mc = pbr('corpo', textura('corpo_cor', base), textura('corpo_brilho', luz_), .62)
    # ---- corpo, espinhos, dentes e olhos: uma malha só
    esc = lambda v: np.asarray(v) * K
    c = objeto('corpo', (esc(ps['corpo'][0]), ps['corpo'][1], {}), mc); aplica(c, 'DECIMATE', ratio=min(1, 7900 / len(ps['corpo'][1]))); uv_corpo(c); p = pontos(c) / K; W = pesos_corpo(p); grava_pesos(c, W); arv = cKDTree(p); nomes = list(W); MW = np.stack([W[n] for n in nomes], 1)
    v, f, a = ps['espinhos']; e = objeto('Espinhos', (esc(v), f, {}), mc); u = 14 * 10 + 1; perto = arv.query(np.asarray(v).reshape(-1, u, 3)[:, 0:14].mean(1))[1]; M = np.repeat(MW[perto], u, 0); grava_pesos(e, {k_: M[:, j_] for j_, k_ in enumerate(nomes)}); uv_amostra(e, a['comp'], 0); aplica(e, 'DECIMATE', ratio=.16)
    um = lambda n: {'cabeca': np.ones(n, F)}
    d = objeto('Dentes', (esc(ps['dentes'][0]), ps['dentes'][1], {}), mc); grava_pesos(d, um(len(ps['dentes'][0]))); uv_amostra(d, ps['dentes'][2]['comp'], 1); aplica(d, 'DECIMATE', ratio=.30)
    o = objeto('Olhos', (esc(ps['olhos'][0]), ps['olhos'][1], {}), mc); grava_pesos(o, um(len(ps['olhos'][0]))); uv_amostra(o, np.zeros(len(ps['olhos'][0])), 2); aplica(o, 'DECIMATE', ratio=.42)
    bpy.ops.object.select_all(action='DESELECT'); [x_.select_set(True) for x_ in (c, e, d, o)]; bpy.context.view_layer.objects.active = c; bpy.ops.object.join(); objs.append(c)
    # ---- lâminas e asas: outra malha, para servir em outros corpos
    if laminas:
        b = np.linspace(0, 1, 256)[:, None]; q = np.clip((b - .42) / .58, 0, 1) ** 1.2; mix = np.clip((b - .62) / .38, 0, 1); regua = lambda x_: np.repeat(x_[None], 16, 0).astype(F)
        ma = pbr('asas', textura('asas_cor', regua(np.array([.085, .065, .10]) * (1 - q) + cores[0] * q * .6)), textura('asas_brilho', regua(np.clip((cores[0] * (1 - mix) + cores[1] * mix) * q * 1.25, 0, 1))), .45); dono = []
        for v, f, a in laminas: x_, z = float(v[0][0]), float(v[0][2]); dono.append('saia' if z < 2.6 else 'cabeca' if abs(x_) < 1.0 and z > 3.7 and N >= 8 else 'asa_e' if x_ < 0 else 'asa_d')
        ult = None        # os dentes de cada lâmina seguem a lâmina deles
        for i, (v, f, a) in enumerate(laminas):
            if len(v) >= 14 * 14: ult = dono[i]
            elif ult and np.sign(v[0][0]) == (-1 if ult == 'asa_e' else 1 if ult == 'asa_d' else np.sign(v[0][0])): dono[i] = ult
        tri = sum(len(f) for v, f, a in laminas)
        for nome, ossos in (('asas', ('asa_e', 'asa_d')), ('laminas', ('saia', 'cabeca'))):
            g = [(l, k_) for l, k_ in zip(laminas, dono) if k_ in ossos]
            if not g: continue
            J = junta([l for l, _ in g]); quem = np.concatenate([np.full(len(l[0]), k_, object) for l, k_ in g]); L = objeto(nome, (esc(J[0]), J[1], {}), ma)
            for k_ in ossos:
                i = np.nonzero(quem == k_)[0].tolist()
                if i: L.vertex_groups.new(name=k_).add(i, 1.0, 'REPLACE')
            br = np.asarray(J[2]['brasa'], F); me = L.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); l_ = me.uv_layers.new(name='UVMap'); l_.data.foreach_set('uv', np.stack([np.clip(br[li], .004, .996), np.full(len(li), .5)], 1).astype(F).ravel()); aplica(L, 'DECIMATE', ratio=min(1, 3900 / tri)); objs.append(L)
    # ---- esqueleto
    ar = bpy.data.objects.new('Kravenox', bpy.data.armatures.new('Esqueleto')); s.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; ar.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for k, (i, f, pai) in OSSOS.items():
        x = ar.data.edit_bones.new(k); x.head, x.tail = Vector(i) * K, Vector(f) * K; x.roll = 0
        if pai: x.parent = ar.data.edit_bones[pai]
    bpy.ops.object.mode_set(mode='OBJECT')
    for x in objs: x.parent = ar; x.modifiers.new('esqueleto', 'ARMATURE').object = ar
    # ---- animações. ang(osso) = giro em graus nos eixos do mundo (x: para a frente e para trás, y: de lado, z: torcer)
    for b_ in ar.pose.bones: b_.rotation_mode = 'QUATERNION'
    def quadro(fr, giros, sobe=0.0, inclina=0.0):
        for k in OSSOS:
            pb = ar.pose.bones[k]; R = pb.bone.matrix_local.to_3x3(); g = giros.get(k, (0, 0, 0)); m = mathutils.Euler([math.radians(x) for x in g], 'XYZ').to_matrix(); pb.rotation_quaternion = (R.inverted() @ m @ R).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=fr)
        pb = ar.pose.bones['quadril']; pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector((inclina, 0, sobe)) * K; pb.keyframe_insert('location', frame=fr)
    def acao(nome, fim, passo, f):
        ar.animation_data_create(); ar.animation_data.action = bpy.data.actions.new(nome); ar.animation_data.action.use_fake_user = True
        for fr in range(0, fim + 1, passo): quadro(fr + 1, *f(fr / fim))
    S, C = (lambda t, k=1, fase=0.0: math.sin(2 * math.pi * (t * k + fase))), (lambda t, k=1: math.cos(2 * math.pi * t * k))
    def cauda(t, a, k=1): return {'cauda1': (0, 0, a * S(t, k)), 'cauda2': (0, 0, a * 1.2 * S(t, k, -.12)), 'cauda3': (0, 0, a * 1.5 * S(t, k, -.24))}
    acao('parado', 72, 6, lambda t: ({'tronco': (1.2 * S(t), 0, 0), 'cabeca': (-1.6 * S(t, 1, -.08), 0, 1.5 * S(t, 1, .1)), 'braco_e': (2 * S(t), 3.0 * S(t, 1, -.1), 0), 'braco_d': (2 * S(t), -3.0 * S(t, 1, -.1), 0), 'mao_e': (-3 * S(t, 1, -.15), 0, 0), 'mao_d': (-3 * S(t, 1, -.15), 0, 0),
        'asa_e': (0, 5 * S(t, 1, -.05), 6 * S(t)), 'asa_d': (0, -5 * S(t, 1, -.05), -6 * S(t)), 'saia': (3 * S(t), 0, 0), **cauda(t, 6)}, .022 * S(t)))
    acao('andando', 30, 3, lambda t: ({'perna_e': (-27 * S(t), 0, 0), 'perna_d': (27 * S(t), 0, 0), 'pe_e': (14 * S(t, 1, .18) + 4, 0, 0), 'pe_d': (-14 * S(t, 1, .18) + 4, 0, 0), 'braco_e': (22 * S(t), 4, 0), 'braco_d': (-22 * S(t), -4, 0), 'mao_e': (-10 + 8 * S(t, 1, -.1), 0, 0), 'mao_d': (-10 - 8 * S(t, 1, -.1), 0, 0),
        'quadril': (3, 3.5 * S(t), 5 * S(t)), 'tronco': (2, -4.5 * S(t), -9 * S(t)), 'cabeca': (-3, 2 * S(t), 5 * S(t)), 'asa_e': (0, 4 * S(t, 2), 7 * S(t, 2)), 'asa_d': (0, -4 * S(t, 2), -7 * S(t, 2)), 'saia': (6 * S(t, 2), 0, 0), **cauda(t, 11)}, .07 * abs(S(t)) - .03))
    # garra: recolhe o braço direito, rasga de cima para baixo, volta
    def golpe(t):
        k = [(0, 0), (.30, 1), (.36, 1), (.52, 2), (.62, 2), (1, 0)]
        def v(a, b, c):      # descanso, recolhido, golpe
            q = (a, b, c); i = next(i for i in range(len(k) - 1) if t <= k[i + 1][0] + 1e-6); u = (t - k[i][0]) / (k[i + 1][0] - k[i][0]); u = u * u * (3 - 2 * u); return q[k[i][1]] * (1 - u) + q[k[i + 1][1]] * u
        return ({'braco_d': (v(0, -118, 34), v(0, 18, 30), v(0, -12, 34)), 'mao_d': (v(0, -34, 26), 0, v(0, 0, 20)), 'braco_e': (v(0, 30, -34), v(0, 10, -6), 0), 'mao_e': (v(0, -20, -30), 0, 0), 'quadril': (v(0, -6, 9), 0, v(0, -14, 16)), 'tronco': (v(0, -9, 15), 0, v(0, -20, 26)), 'cabeca': (v(0, 8, -14), 0, v(0, 22, -28)),
            'perna_e': (v(0, 5, -14), 0, 0), 'perna_d': (v(0, 5, 6), 0, 0), 'asa_e': (0, v(0, 16, -8), v(0, 16, -14)), 'asa_d': (0, v(0, -16, 8), v(0, -16, 14)), 'saia': (v(0, 10, -8), 0, 0), 'cauda1': (0, 0, v(0, 14, -20)), 'cauda2': (0, 0, v(0, 16, -24)), 'cauda3': (0, 0, v(0, 18, -28))}, v(0, .03, -.07))
    acao('atacando', 27, 1, golpe)
    ar.animation_data.action = bpy.data.actions['parado']; s.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in objs + [ar]]; f = os.path.join(SAI, 'modelo.glb')
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_image_format='JPEG', export_image_quality=90, export_skins=True, export_def_bones=False, export_optimize_animation_size=True)
    print('glb', N, os.path.getsize(f) // 1024, 'KB', 'triângulos', {x.name: len(x.data.polygons) for x in objs}, 'pontos', sum(len(x.data.vertices) for x in objs))
