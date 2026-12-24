# Qualquer escultura desta pasta vira um modelo leve para outro jogo:
#   python coisa.py --glb=/tmp/coisa.glb [--altura=3.9 --tri=10000 --textura=512 --relevo=0]
# A malha em alta (centenas de milhares de pontos) é copiada para uma de uns 10 mil triângulos, e a
# cor, o brilho, as sombras dos cantos e o relevo são assados em texturas de 1024. Sem extensões.
from oficina import *
import os
TEX = int(arg('textura', '1024')); RELEVO = arg('relevo', '1') != '0'      # versão leve: --tri=2500 --textura=512 --relevo=0


def imagem(nome, cor_=True, larga=False):
    im = bpy.data.images.new(nome, TEX, TEX, alpha=False, float_buffer=larga); im.colorspace_settings.name = 'sRGB' if cor_ else 'Non-Color'; return im


def gemeas(c, n, y0, y1):
    """Peças soltas e parecidas (penas, espinhos, elos): todas dividem as mesmas n ilhas da textura, com frente e verso, e
    só n delas são assadas. Sem isso cada pena vira dezenas de ilhas miúdas e copia a cor da pena vizinha."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    me = c.data; pega = lambda q, k, w, t=F: (lambda x: (q.foreach_get(k, x), x.reshape(-1, w) if w > 1 else x)[1])(np.empty(len(q) * w, t)); v, e, lv, ls, fn = pega(me.vertices, 'co', 3), pega(me.edges, 'vertices', 2, np.int32), pega(me.loops, 'vertex_index', 1, np.int32), pega(me.polygons, 'loop_start', 1, np.int32), pega(me.polygons, 'normal', 3); lt = pega(me.polygons, 'loop_total', 1, np.int32)
    nc, rot = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False); cp = pega(me.attributes['comp'].data, 'value', 1) if 'comp' in me.attributes else None; fc = rot[lv[ls]]; lf = np.repeat(np.arange(len(ls)), lt); mg = 5 / TEX
    usadas = [int((k + .5) * nc / n) for k in range(n)]; U, W, assa = np.zeros(len(lv), F), np.zeros(len(lv), F), np.zeros(len(ls), np.int32)
    for k in range(nc):
        i = rot == k; m = v[i].mean(0); d, w, z = np.linalg.svd(v[i] - m, full_matrices=False)[2]
        if cp is not None and np.sum(((v[i] - m) @ d) * (cp[i] - cp[i].mean())) < 0: d = -d      # a base de todas fica do mesmo lado
        z = -z if z[1] > 0 else z; w = np.cross(z, d); a, b = (v - m) @ d, (v - m) @ w; a, b = ((x - x[i].min()) / max(np.ptp(x[i]), 1e-6) for x in (a, b)); fs = fc == k; verso = (fn @ z < 0).astype(int); q = usadas.index(k) if k in usadas else k % n; l = np.where(fs[lf])[0]
        x0 = (q * 2 + verso[lf[l]]) / (2 * n) + mg; U[l] = x0 + b[lv[l]] * (1 / (2 * n) - 2 * mg); W[l] = y0 + mg + a[lv[l]] * (y1 - y0 - 2 * mg); assa[fs] = k in usadas
    for nome, x in (('up', U), ('vp', W)): me.attributes.new(nome, 'FLOAT', 'CORNER').data.foreach_set('value', x)
    return assa


def exporta(saida, altura, tri):
    s = bpy.context.scene; bpy.context.view_layer.update(); altas = [o for o in s.objects if o.type == 'MESH']
    for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    for o in altas: o.name = o.data.name = 'alta'
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in altas: m = o.evaluated_get(dg).to_mesh(); c = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', c); P.append(c.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation))
    P = np.concatenate(P); lo, hi = P.min(0), P.max(0); tam = float((hi - lo).max())
    # ---- a cópia leve: cada peça perde triângulos na mesma proporção, sem sumir com as pequenas
    n = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in altas]; peso = np.array(n, float) ** .62; cota = peso / peso.sum() * tri; leves = []; ext = []; faixa = 0.0      # peça miúda (olho, unha) nunca cai abaixo de 120 triângulos
    for o, k, q in zip(altas, n, cota):
        c = o.copy(); c.data = o.data.copy(); s.collection.objects.link(c); c.data.transform(c.matrix_world); c.matrix_world = Matrix.Identity(4); c.data.materials.clear()
        for u in list(c.data.uv_layers): c.data.uv_layers.remove(u)
        bpy.context.view_layer.objects.active = c; m = c.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, max(.004, max(q, 120 * min(1, tri / 10000)) / max(k, 1))); bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); leves.append(c)
        a = c.data.attributes.new('peca', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(c.data.polygons), len(leves) - 1, np.int32)); v = np.empty(len(c.data.vertices) * 3, F); c.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); ext.append(float(np.linalg.norm(v.max(0) - v.min(0))))
        ass = np.ones(len(c.data.polygons), np.int32); fixa = np.zeros(len(ass), np.int32)
        if o.get('iguais'): ass = gemeas(c, o['iguais'], faixa, faixa + o['faixa']); faixa += o['faixa']; fixa[:] = 1
        for nome, x in (('assa', ass), ('fixa', fixa)): c.data.attributes.new(nome, 'INT', 'FACE').data.foreach_set('value', x)
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in leves]; bpy.context.view_layer.objects.active = leves[0]
    if len(leves) > 1: bpy.ops.object.join()
    b = bpy.context.view_layer.objects.active; b.name = b.data.name = 'corpo'
    for at in [a.name for a in b.data.attributes if a.name in ('comp', 'brasa', 'fenda', 'sulco', 'redor', 'lado')]: b.data.attributes.remove(b.data.attributes[at])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.dissolve_degenerate(threshold=tam * 1e-4); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    fixa = np.empty(len(b.data.polygons), np.int32); b.data.attributes['fixa'].data.foreach_get('value', fixa); b.data.polygons.foreach_set('select', fixa == 0); bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
    if faixa:      # as peças repetidas ficam numa faixa embaixo; o resto da textura é do corpo
        uv = np.empty(len(b.data.loops) * 2, F); b.data.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lt = np.empty(len(fixa), np.int32); b.data.polygons.foreach_get('loop_total', lt); lf = np.repeat(fixa, lt) == 1; uv[~lf, 1] = faixa + uv[~lf, 1] * (1 - faixa)
        for k, nome in enumerate(('up', 'vp')): x = np.empty(len(lf), F); b.data.attributes[nome].data.foreach_get('value', x); uv[lf, k] = x[lf]; b.data.attributes.remove(b.data.attributes[nome])
        b.data.uv_layers.active.data.foreach_set('uv', uv.ravel())
    grupos = {}      # olhos, ovos, unhas: os de tamanho parecido são assados juntos; peça grande vai sozinha
    for k, g in enumerate(ext): grupos.setdefault(('miudo', int(np.log2(tam / max(g, 1e-6)))) if g < tam * .12 else k, []).append(k)
    grupos = list(grupos.values()); ext = [altas[g[0]].get('raio', min(tam * .03, max(ext[k] for k in g) * .035)) for g in grupos]
    # ---- assa da alta para a leve
    mat = bpy.data.materials.new('corpo'); mat.use_nodes = True; t = mat.node_tree; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); b.data.materials.append(mat); r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
    w = bpy.data.worlds.new('m'); s.world = w; r.bake.use_selected_to_active = True; r.bake.max_ray_distance = 0.0; r.bake.margin = 8 if TEX >= 1024 else 0;      # na textura pequena as ilhas ficam coladas: a margem de uma riscava a outra; a borda é preenchida depois
    r.bake.use_clear = False; im = {}
    # cada peça é assada só com a sua escultura: senão a cor de uma vaza na outra (a sobrancelha no olho)
    pc = np.empty(len(b.data.polygons), np.int32); b.data.attributes['peca'].data.foreach_get('value', pc); ass = np.empty(len(pc), np.int32); b.data.attributes['assa'].data.foreach_get('value', ass); partes = []; b.hide_render = True
    for g in grupos:
        d = b.copy(); d.data = b.data.copy(); s.collection.objects.link(d); fora = ~np.isin(pc, g) | (ass == 0); d.data.polygons.foreach_set('select', fora); bpy.ops.object.select_all(action='DESELECT'); d.select_set(True); bpy.context.view_layer.objects.active = d; bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(d.data); bmesh.ops.delete(bm, geom=[f for f, x in zip(bm.faces, fora) if x], context='FACES'); bm.to_mesh(d.data); bm.free(); d.hide_render = True; partes.append(d)
    for nome in ('peca', 'assa', 'fixa'): b.data.attributes.remove(b.data.attributes[nome])
    # o que é transparente ou aceso atrapalha a cor: a cor sai de um material de emissão com a cor base
    def assa(nome, tipo, am, cor_=True, **k):
        im[nome] = imagem(nome, cor_, nome == 'corpo_brilho'); no = t.nodes.new('ShaderNodeTexImage'); no.image = im[nome]; t.nodes.active = no; s.cycles.samples = am
        if TEX < 1024 and nome == 'corpo_brilho': im[nome].pixels.foreach_set(np.full(TEX * TEX * 4, -9, F)); im[nome].update()
        for g, d, e in zip(grupos, partes, ext):
            if not len(d.data.polygons): continue
            r.bake.cage_extrusion = e; bpy.ops.object.select_all(action='DESELECT'); [altas[k].select_set(True) for k in g]; d.hide_render = False; d.select_set(True); bpy.context.view_layer.objects.active = d; bpy.ops.object.bake(type=tipo, **k); d.hide_render = True
        return no
    # as malhas que saem de um volume têm as faces para dentro: nelas a sombra dos cantos se mede do outro lado. Sem isso osso fino,
    # dedo e braço saíam pretos (a peça inteira parecia um canto fechado). A conta é por peça solta: num mesmo objeto há dos dois tipos
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    for o in altas:
        me = o.data; me.calc_loop_triangles(); nv = len(me.vertices); v = np.empty(nv * 3, F); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); q = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', q); q = q.reshape(-1, 3)
        nc, rot = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (nv, nv)), directed=False); ct = np.maximum(np.bincount(rot, minlength=nc), 1); m = np.stack([np.bincount(rot, v[:, k], nc) / ct for k in range(3)], 1); a, b_, c_ = (v[q[:, k]] - m[rot[q[:, 0]]] for k in range(3)); vol = np.bincount(rot[q[:, 0]], (a * np.cross(b_, c_)).sum(1), nc)
        if 'avesso' in me.attributes: me.attributes.remove(me.attributes['avesso'])
        me.attributes.new('avesso', 'FLOAT', 'POINT').data.foreach_set('value', (vol[rot] < 0).astype(F))
    n_brilho = assa('corpo_brilho', 'EMIT', 5)
    for o in altas:                       # troca cada material por "só a cor", vezes a sombra dos cantos
        for m in o.data.materials:
            if not m or m.get('cor'): continue
            q = m.node_tree; pr = [x for x in q.nodes if x.type == 'BSDF_PRINCIPLED']; sai = next(x for x in q.nodes if x.type == 'OUTPUT_MATERIAL'); e = q.nodes.new('ShaderNodeEmission'); aos = [q.nodes.new('ShaderNodeAmbientOcclusion') for _ in range(2)]; m['cor'] = 1
            for k, ao in enumerate(aos): ao.inputs['Distance'].default_value = tam * .09; ao.samples = 8; ao.inside = k == 1
            av = q.nodes.new('ShaderNodeAttribute'); av.attribute_name = 'avesso'; dois = q.nodes.new('ShaderNodeMix'); dois.data_type = 'RGBA'; q.links.new(av.outputs['Fac'], dois.inputs[0]); [q.links.new(ao.outputs['Color'], e_) for ao, e_ in zip(aos, [i for i in dois.inputs if i.type == 'RGBA'][:2])]
            mx = q.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .35 if o.get('iguais') else float(arg('sombra', '1.0')); ea, eb = [i for i in mx.inputs if i.type == 'RGBA'][:2]      # quanto da sombra dos cantos entra na cor
            if pr and pr[0].inputs['Base Color'].is_linked: so = pr[0].inputs['Base Color'].links[0].from_socket; [q.links.new(so, ao.inputs['Color']) for ao in aos]; q.links.new(so, ea)
            else: cb = tuple(pr[0].inputs['Base Color'].default_value) if pr else (.02, .01, .02, 1); ea.default_value = cb
            if not (pr and pr[0].inputs['Base Color'].is_linked):
                for ao in aos: ao.inputs['Color'].default_value = cb
            q.links.new(next(x for x in dois.outputs if x.type == 'RGBA'), eb); q.links.new(next(x for x in mx.outputs if x.type == 'RGBA'), e.inputs['Color']); q.links.new(e.outputs[0], sai.inputs['Surface'])
    n_cor = assa('corpo_cor', 'EMIT', 18)
    for o in altas:      # as malhas saem do volume com as faces para dentro: o relevo sairia ao contrário (a cor sai antes: o desgaste das quinas depende do lado)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    n_relevo = assa('corpo_relevo', 'NORMAL', 5, False)
    # ---- brilho muito forte vira cor cheia, sem estourar para branco. A luz linear vai direto para a imagem, sem a curva sRGB, de propósito:
    # no jogo o brilho soma com a luz da cena, e com a curva a brasa ficava creme e os veios, brancos
    a = np.empty(TEX * TEX * 4, F); im['corpo_brilho'].pixels.foreach_get(a); borda = None
    if TEX < 1024: a = a.reshape(TEX, TEX, 4); borda = ndimage.distance_transform_edt(a[..., :3].min(2) < -5, return_distances=False, return_indices=True); a = a[borda[0], borda[1]]
    a = a.reshape(-1, 4); forte = a[:, :3].max(1, keepdims=True); a[:, :3] = np.where(forte > 1, a[:, :3] / np.maximum(forte, 1e-3), a[:, :3]); a[:, 3] = 1; x = imagem('corpo_brilho_f'); x.pixels.foreach_set(a.ravel()); x.update(); n_brilho.image = x; bpy.data.images.remove(im['corpo_brilho']); x.name = 'corpo_brilho'; im['corpo_brilho'] = x
    # ---- pontos em que o raio não achou a escultura saem pretos: pega a cor dos vizinhos; e escurece um tico (lá a luz é do jogo)
    for k in ('corpo_cor', 'corpo_relevo'):
        a = np.empty(TEX * TEX * 4, F); im[k].pixels.foreach_get(a); a = a.reshape(TEX, TEX, 4); a = a if borda is None else a[borda[0], borda[1]]; furo = a[..., :3].max(2) < .004
        if k == 'corpo_cor': viz = ndimage.uniform_filter((~furo).astype(F), 25) > .35; furo &= viz
        idx = ndimage.distance_transform_edt(furo, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]
        if k == 'corpo_cor': a[..., :3] = np.clip(a[..., :3], 0, 1) ** 1.12 * .86
        im[k].pixels.foreach_set(a.ravel()); im[k].update()
    t.links.new(n_cor.outputs[0], p.inputs['Base Color']); t.links.new(n_brilho.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.0; p.inputs['Roughness'].default_value = .68; mat.use_backface_culling = False
    if RELEVO: nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n_relevo.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], p.inputs['Normal'])
    for x in im.values(): x.pack()
    # ---- pés no chão, centro no meio e a altura pedida
    c = np.empty(len(b.data.vertices) * 3, F); b.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); c = (c - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * altura / (hi[2] - lo[2]); b.data.vertices.foreach_set('co', c.astype(F).ravel()); b.data.update()
    bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_image_format='JPEG', export_image_quality=88)
    b.data.name = 'corpo'; print('glb', os.path.basename(saida), os.path.getsize(saida) // 1024, 'KB', len(b.data.polygons), 'triângulos, de', sum(n))
