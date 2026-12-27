# A camada do meio das fases 2 a 16: morros e construções ao longe, com o vazio transparente. Emenda dos lados.   $PY fundo_b.py --fase=2 --saida=/tmp/fundos/2/b.png [--px=52 --am=8]
import time; T0 = time.time()
from rocha import *
from pecas import *
import rocha as R_
from temas import tema
N, PX, AM = int(arg('fase')), int(arg('px', '52')), int(arg('am', '8')); limpa(); TM = tema(N); LG, AL = 36, 18; rs = np.random.RandomState(N * 7 + 3)
# (peça, x, argumentos): o que se vê ao longe em cada lugar
CENA = {
  2: [('casa', 3, dict(w=4.2, h=3.0, sem=3)), ('arvore', 7.5, dict(h=6.5, sem=5)), ('campanario', 11.5, dict(h=8, sem=2)), ('casa', 16, dict(w=5, h=3.6, sem=9)), ('casa', 21.5, dict(w=3.6, h=2.6, sem=12, luz=0, rota=.4)), ('arvore', 25.5, dict(h=7.5, sem=8)), ('torre', 29, dict(w=2.6, h=7, sem=4)), ('casa', 33.4, dict(w=4, h=2.8, sem=15))],
  3: [('arvore', 1.8 + i * 3.9 + (i % 3) * .5, dict(h=9 + (i * 37 % 5), sem=20 + i, grossa=1.5)) for i in range(9)] + [('raizona', 10, dict(l=5, h=2.6, sem=2)), ('raizona', 27, dict(l=5, h=2.4, sem=6))],
  4: [('arco', 4, dict(w=4, h=6.5, sem=1)), ('coluna', 9, dict(h=7, sem=2)), ('coluna', 11.5, dict(h=4, quebrada=1, sem=3)), ('raizona', 15, dict(l=6, h=3.5, sem=4)), ('arco', 20, dict(w=4.4, h=7.5, sem=5, vitral=1)), ('coluna', 25, dict(h=6, sem=6)), ('arvore', 29, dict(h=9, sem=7, grossa=1.6)), ('coluna', 33.5, dict(h=7.5, sem=8))],
  5: [('cristalzao', 2 + i * 4.3 + (i % 2) * .7, dict(h=4 + (i * 53 % 4), sem=30 + i, gente=i % 2)) for i in range(8)],
  6: [('tumulo', 2 + i * 2.9, dict(sem=i)) for i in range(5)] + [('arvore', 9, dict(h=6.5, sem=3)), ('costelas', 18, dict(l=7, h=4.6, sem=2, n=7)), ('cranio', 24.5, dict(r_=1.3, sem=4)), ('arvore', 29, dict(h=7.5, sem=6)), ('tumulo', 32.5, dict(sem=8))],
  7: [('torre', 3.5, dict(w=3, h=9, sem=1)), ('arco', 9, dict(w=4, h=6.5, sem=2)), ('campanario', 15, dict(h=9, sem=3)), ('coluna', 19.5, dict(h=6, sem=4)), ('torre', 24, dict(w=2.6, h=7, sem=5, falha=.3)), ('arco', 29.5, dict(w=4.4, h=7.5, sem=6, vitral=1)), ('coluna', 34, dict(h=5, quebrada=1, sem=7))],
  8: [('arvorec', 8, dict(h=10, sem=1)), ('cristalzao', 15, dict(h=5, sem=2)), ('arvorec', 23, dict(h=8.5, sem=4)), ('cristalzao', 29, dict(h=6.5, sem=5)), ('cristalzao', 33.5, dict(h=4, sem=6))],
  9: [('torre', 3, dict(w=3.2, h=9.5, sem=1)), ('casa', 8, dict(w=4.6, h=4, sem=2)), ('torre', 12.5, dict(w=2.4, h=7, sem=3)), ('casa', 17, dict(w=5, h=3.4, sem=4)), ('campanario', 22, dict(h=9, sem=5)), ('casa', 27, dict(w=4.4, h=3.8, sem=6)), ('torre', 32.5, dict(w=3, h=8.5, sem=7))],
  10: [('raizona', 4, dict(l=8, h=5, sem=1, n=7)), ('costelas', 13, dict(l=8, h=6, sem=2, n=8)), ('raizona', 21, dict(l=7, h=6, sem=3, n=7)), ('costelas', 30, dict(l=7, h=5, sem=4, n=7))],
  11: [('torre', 4, dict(w=3, h=8, sem=1)), ('arco', 10, dict(w=4.6, h=6, sem=2)), ('arco', 15, dict(w=4.6, h=6.4, sem=3)), ('torre', 21, dict(w=2.6, h=9.5, sem=4)), ('arco', 27, dict(w=4.6, h=6, sem=5)), ('torre', 33, dict(w=2.6, h=6, sem=6, falha=.4))],
  12: [('torre', 3, dict(w=3.4, h=10, sem=1)), ('coluna', 7.5, dict(h=7, sem=2)), ('torre', 12, dict(w=2.6, h=8, sem=3)), ('arco', 17.5, dict(w=4.4, h=8, sem=4, vitral=1)), ('torre', 23, dict(w=3, h=11, sem=5)), ('coluna', 27.5, dict(h=6, sem=6)), ('torre', 32, dict(w=3, h=8.5, sem=7))],
  13: [('arvorec', 6, dict(h=9, sem=2)), ('coluna', 13, dict(h=6, quebrada=1, sem=3)), ('arco', 18, dict(w=4.4, h=7, sem=4)), ('arvorec', 26, dict(h=10, sem=6)), ('coluna', 32.5, dict(h=7, sem=7))],
  14: [('torre', 3, dict(w=3, h=9, sem=1)), ('arco', 8.5, dict(w=4.6, h=7, sem=2)), ('coluna', 13, dict(h=8, sem=3)), ('estatua', 17, dict(h=4.6)), ('coluna', 21, dict(h=8, sem=4)), ('torre', 26, dict(w=3.4, h=10.5, sem=5)), ('casa', 32, dict(w=5, h=4, sem=6))],
  15: [('torre', 2.5, dict(w=2.6, h=11, sem=1)), ('torre', 7.5, dict(w=2.2, h=8, sem=2)), ('cranio', 12, dict(r_=1.4, sem=3)), ('torre', 17, dict(w=3.4, h=12, sem=4)), ('costelas', 22.5, dict(l=6, h=4, sem=5)), ('torre', 27.5, dict(w=2.4, h=9, sem=6)), ('torre', 33, dict(w=2.8, h=10, sem=7))],
  16: [('casa', 3, dict(w=4.4, h=3.4, sem=1, rota=.5)), ('torre', 8, dict(w=3, h=8, sem=2, falha=.5)), ('arvore', 12, dict(h=7, sem=3)), ('casa', 16.5, dict(w=4.8, h=3, sem=4, rota=.4)), ('campanario', 21.5, dict(h=8, sem=5)), ('torre', 26.5, dict(w=2.8, h=9, sem=6, falha=.4)), ('casa', 31.5, dict(w=5, h=3.4, sem=7, rota=.3))],
  17: [('arvoref', 4, dict(h=8, sem=1)), ('coluna', 9, dict(h=5, quebrada=1, sem=3)), ('arvoref', 14.5, dict(h=9.5, sem=4)), ('torre', 20.5, dict(w=3, h=10, sem=2)), ('campanario', 25, dict(h=8, sem=5)), ('torre', 28.6, dict(w=2.6, h=8, sem=6)), ('arvoref', 33, dict(h=7.5, sem=7))]}[N]
x_ = np.arange(LG * 4) / 4; f_ = rs.uniform(0, 1, 5); ALTO = 3.1 + 1.0 * sum(np.sin(2 * np.pi * (k * x_ / LG + f_[k - 1])) / k for k in range(1, 6)) * .7
for n, x, k in CENA: d = np.abs((x_ - x + LG / 2) % LG - LG / 2); l = 2.3 if n in ('casa', 'torre', 'campanario', 'arco', 'costelas') else .9; ALTO = np.where(d < l, ALTO[int(x * 4) % (LG * 4)], ALTO)      # chão plano onde há construção
ex, ez = np.arange(-5, LG + 5 + .05, .11), np.arange(-1, 9, .11)
class M_:
    def solido(s, a, b): i = np.floor(ex * 4).astype(int) % (LG * 4); return ez[None] < ALTO[i][:, None]
v, f, a = R_.massa(M_(), -5, ex[-1], -1, ez[-1], .11, -.9, 2.4, 1.3 if TM['modo'] != 'tijolo' else 1.0, 40 + N, TM['modo']); m = Material('chao'); at = m.no('Attribute', attribute_name='bloco').outputs['Fac']; n = m.barulho(6, 8, .7); o = m.no('AmbientOcclusion', {'Distance': .8}, samples=4).outputs['AO']; c0, c1, cl = TM['pedra']
x = m.mistura(m.faixa(n, .3, .7), cor(c0), cor(c1)); x = m.mistura(m.conta('MULTIPLY', m.faixa(m.quina(), .505, .57), .7), x, cor(cl)); x = m.mistura(m.faixa(o, .25, .95, .9, 0), x, (.002, .002, .004, 1)); objeto('chao', inclina((v, f, a)), m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .9, 'Normal': m.relevo(n, .5, .08)}).outputs[0]))
P = {}
for n, x, k in CENA:
    for ox in (-LG, 0, LG):
        if -7 < x + ox < LG + 7: FAZ[n](P, x + ox, float(ALTO[int(x * 4) % (LG * 4)]) - .1, **{'y': 1.0, **k})
poe(P, TM); s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value, b.inputs[1].default_value = cor(TM['mundo'][0]), TM['mundo'][1]
for d, e, c, ang in TM['sois']: l = bpy.data.lights.new('sol', 'SUN'); l.energy, l.color, l.angle = e, cor(c)[:3], math.radians(ang); o = bpy.data.objects.new('sol', l); s.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = LG; o = bpy.data.objects.new('cam', cam); s.collection.objects.link(o); o.location = (LG / 2, -30, AL / 2); o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o; r = s.render; r.engine = 'CYCLES'; s.cycles.samples = AM; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; r.film_transparent = True; r.resolution_x, r.resolution_y = LG * PX, AL * PX; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1; r.filepath = arg('saida'); os.makedirs(os.path.dirname(arg('saida')), exist_ok=True); bpy.ops.render.render(write_still=True); print('FUNDO', N, round(time.time() - T0, 1), 's')
