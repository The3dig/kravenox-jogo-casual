# Qualquer escultura desta pasta vira um modelo leve para outro jogo:
#   python coisa.py --glb=/tmp/coisa.glb [--altura=3.9 --tri=10000]
# A malha em alta (centenas de milhares de pontos) é copiada para uma de uns 10 mil triângulos, e a
# cor, o brilho, as sombras dos cantos e o relevo são assados em texturas de 1024. Sem extensões.
from oficina import *
import os


def imagem(nome, cor_=True):
    im = bpy.data.images.new(nome, 1024, 1024, alpha=False); im.colorspace_settings.name = 'sRGB' if cor_ else 'Non-Color'; return im


def exporta(saida, altura, tri):
    s = bpy.context.scene; bpy.context.view_layer.update(); altas = [o for o in s.objects if o.type == 'MESH']
    for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in altas: m = o.evaluated_get(dg).to_mesh(); c = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', c); P.append(c.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation))
    P = np.concatenate(P); lo, hi = P.min(0), P.max(0); tam = float((hi - lo).max())
    # ---- a cópia leve: cada peça perde triângulos na mesma proporção, sem sumir com as pequenas
    n = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in altas]; peso = np.array(n, float) ** .62; cota = peso / peso.sum() * tri; leves = []
    for o, k, q in zip(altas, n, cota):
        c = o.copy(); c.data = o.data.copy(); s.collection.objects.link(c); c.data.transform(c.matrix_world); c.matrix_world = Matrix.Identity(4); c.data.materials.clear()
        for u in list(c.data.uv_layers): c.data.uv_layers.remove(u)
        bpy.context.view_layer.objects.active = c; m = c.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, max(.004, q / max(k, 1))); bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); leves.append(c)
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in leves]; bpy.context.view_layer.objects.active = leves[0]
    if len(leves) > 1: bpy.ops.object.join()
    b = bpy.context.view_layer.objects.active; b.name = b.data.name = 'corpo'
    for at in [a.name for a in b.data.attributes if a.name in ('comp', 'brasa', 'fenda', 'sulco', 'redor', 'lado')]: b.data.attributes.remove(b.data.attributes[at])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.dissolve_degenerate(threshold=tam * 1e-4); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
    # ---- assa da alta para a leve
    mat = bpy.data.materials.new('corpo'); mat.use_nodes = True; t = mat.node_tree; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); b.data.materials.append(mat); r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
    w = bpy.data.worlds.new('m'); s.world = w; r.bake.use_selected_to_active = True; r.bake.cage_extrusion = tam * .030; r.bake.max_ray_distance = 0.0; r.bake.margin = 8; im = {}
    # o que é transparente ou aceso atrapalha a cor: a cor sai de um material de emissão com a cor base
    def assa(nome, tipo, am, cor_=True, **k):
        im[nome] = imagem(nome, cor_); no = t.nodes.new('ShaderNodeTexImage'); no.image = im[nome]; t.nodes.active = no; s.cycles.samples = am; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in altas]; b.select_set(True); bpy.context.view_layer.objects.active = b; bpy.ops.object.bake(type=tipo, **k); return no
    n_brilho = assa('corpo_brilho', 'EMIT', 6)
    for o in altas:                       # troca cada material por "só a cor", vezes a sombra dos cantos
        for m in o.data.materials:
            if not m or m.get('cor'): continue
            q = m.node_tree; pr = [x for x in q.nodes if x.type == 'BSDF_PRINCIPLED']; sai = next(x for x in q.nodes if x.type == 'OUTPUT_MATERIAL'); e = q.nodes.new('ShaderNodeEmission'); ao = q.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = tam * .09; ao.samples = 8; m['cor'] = 1
            if pr:
                bc = pr[0].inputs['Base Color']
                if bc.is_linked: q.links.new(bc.links[0].from_socket, ao.inputs['Color'])
                else: ao.inputs['Color'].default_value = bc.default_value
            else: ao.inputs['Color'].default_value = (.02, .01, .02, 1)
            q.links.new(ao.outputs['Color'], e.inputs['Color']); q.links.new(e.outputs[0], sai.inputs['Surface'])
    n_cor = assa('corpo_cor', 'EMIT', 24)
    for o in altas:      # as malhas saem do volume com as faces para dentro: o relevo sairia ao contrário (a cor sai antes: o desgaste das quinas depende do lado)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    n_relevo = assa('corpo_relevo', 'NORMAL', 6, False)
    # ---- brilho muito forte vira cor cheia, sem estourar para branco
    a = np.empty(1024 * 1024 * 4, F); im['corpo_brilho'].pixels.foreach_get(a); a = a.reshape(-1, 4); forte = a[:, :3].max(1, keepdims=True); a[:, :3] = np.where(forte > 1, a[:, :3] / np.maximum(forte, 1e-3), a[:, :3]); im['corpo_brilho'].pixels.foreach_set(a.ravel()); im['corpo_brilho'].update()
    # ---- pontos em que o raio não achou a escultura saem pretos: pega a cor dos vizinhos; e escurece um tico (lá a luz é do jogo)
    for k in ('corpo_cor', 'corpo_relevo'):
        a = np.empty(1024 * 1024 * 4, F); im[k].pixels.foreach_get(a); a = a.reshape(1024, 1024, 4); furo = a[..., :3].max(2) < .004
        if k == 'corpo_cor': viz = ndimage.uniform_filter((~furo).astype(F), 25) > .35; furo &= viz
        idx = ndimage.distance_transform_edt(furo, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]
        if k == 'corpo_cor': a[..., :3] = np.clip(a[..., :3], 0, 1) ** 1.12 * .86
        im[k].pixels.foreach_set(a.ravel()); im[k].update()
    t.links.new(n_cor.outputs[0], p.inputs['Base Color']); t.links.new(n_brilho.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.0; p.inputs['Roughness'].default_value = .68; mat.use_backface_culling = False
    nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n_relevo.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], p.inputs['Normal'])
    for x in im.values(): x.pack()
    # ---- pés no chão, centro no meio e a altura pedida
    c = np.empty(len(b.data.vertices) * 3, F); b.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); c = (c - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * altura / (hi[2] - lo[2]); b.data.vertices.foreach_set('co', c.astype(F).ravel()); b.data.update()
    bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_image_format='JPEG', export_image_quality=88)
    b.data.name = 'corpo'; print('glb', os.path.basename(saida), os.path.getsize(saida) // 1024, 'KB', len(b.data.polygons), 'triângulos, de', sum(n))
