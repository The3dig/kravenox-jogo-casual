# Cada evolução do Kravenox inteira em 3D: corpo (kravenox3d.py), rachaduras (marcas.py) e as
# lâminas e asas (formas.py). Fotografa os três lados e exporta o modelo.glb com esqueleto e
# três animações: Parado, Andando e Atacando.
# python evolucoes3d.py --forma=0..9 --saida=PASTA [--vistas=frente,lado,costas --w=1536 --am=28] [--glb=1]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formas
from formas import *
from kravenox3d import esculpe, estudio_kx
N, SAI = FORMA, arg('saida', '/tmp'); os.makedirs(SAI, exist_ok=True); AQUI = os.path.dirname(os.path.abspath(__file__)); A = AQUI + '/arte/' if os.path.isdir(AQUI + '/arte') else AQUI + '/../../assets/'      # no kit, a arte vem junto
TAM = [.88, .90, .92, .94, .95, .96, .98, 1.00, 1.02, 1.04][N]; MARCA = [0, 1, 1, 1, 2, 2, 3, 3, 3, 3][N]
VIVA = ['#b42828', '#ff3c1e', '#ff541c', '#ff3c22', '#ff2c4a', '#fa3296', '#be46ff', '#786eff', '#ff7022', '#ffb03c'][N]
limpa()


def guarda(passo):
    """o corpo é o mesmo nas dez: esculpe uma vez e guarda"""
    f = '/tmp/kx3d-corpo-%s.npz' % passo
    if not os.path.exists(f):
        ps = esculpe(float(passo)); d = {}
        for nome, (v, fa, at) in ps: d[nome + '_v'], d[nome + '_f'] = v, fa; d[nome + '_c'] = at.get('comp', np.zeros(len(v)))
        np.savez_compressed(f + '.tmp.npz', **d); os.replace(f + '.tmp.npz', f)
    d = np.load(f); return {n: (d[n + '_v'], d[n + '_f'], {'comp': d[n + '_c']}) for n in ('corpo', 'dentes', 'espinhos', 'olhos')}


def para_tras(v):
    """as lâminas foram desenhadas de frente: em 3D elas varrem para trás, saindo das costas"""
    v = np.array(v, F); v[:, 1] += .15 + .30 * np.maximum(0, np.abs(v[:, 0]) - .7); return v


def uv(o, f):
    """coordenada de textura a partir do ponto (na frente, projeção direta da arte)"""
    me = o.data; co = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', co); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    q = f(co.reshape(-1, 3))[li]; l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', q.astype(F).ravel())


uv_arte = lambda p: np.stack([np.clip((p[:, 0] + 2.4) / 4.8, 0, 1), np.clip(p[:, 2] / 6.0, 0, 1)], 1)


def textura(nome, a):
    """imagem do Blender a partir de uma matriz (altura, largura, 3) de 0 a 1, em sRGB"""
    im = bpy.data.images.new(nome, a.shape[1], a.shape[0], alpha=False); x = np.ones((*a.shape[:2], 4), F); x[..., :3] = a; im.colorspace_settings.name = 'sRGB'; im.pixels.foreach_set(x[::-1].ravel()); im.update(); im.pack(); return im


from PIL import Image as Im
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
marca = np.asarray(Im.open(A + 'formas/marcas-%d.png' % MARCA)).astype(F) / 255 if MARCA else np.zeros((600, 480, 4), F)
sulco, brasa = marca[..., 3:] * (1 - marca[..., :1]), (marca[..., 3:] * marca[..., :1]) ** 1.7
ps = guarda('0.025')
laminas_ = [(para_tras(v), f, a) for v, f, a in laminas_da_forma()] if N >= 2 else []
esc = lambda m: (np.asarray(m[0]) * TAM, m[1], m[2])

if arg('vistas', 'frente,lado,costas') != 'nenhuma':
    m = Material('pele'); n1, n2 = m.barulho(3.2, 7, .62, .4), m.barulho(26, 8, .7); c = m.mistura(m.faixa(n1, .3, .72), cor('#131215'), cor('#28262c')); c = m.mistura(m.faixa(m.quina(), .505, .57), c, cor('#4c4950')); c = m.mistura(m.faixa(m.quina(), .42, .49, 1, 0), c, cor('#050406'))
    if MARCA:
        cx = m.no('UVMap').outputs[0]; ts = m.no('TexImage', {'Vector': cx}); ts.image = textura('sulco', np.repeat(sulco, 3, 2)); tb = m.no('TexImage', {'Vector': cx}); tb.image = textura('brasa', np.repeat(brasa, 3, 2)); ts.image.colorspace_settings.name = tb.image.colorspace_settings.name = 'Non-Color'
        c = m.mistura(m.conta('MULTIPLY', ts.outputs[0], .9), c, cor('#020102'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, .3, .7, .46, .68), 'Normal': m.relevo(m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80, 4, .6), .4)), .30, .012)}); s = p.outputs[0]
    if MARCA: s = m.no('AddShader', {0: s, 1: m.no('Emission', {'Color': cor(VIVA), 'Strength': m.conta('MULTIPLY', tb.outputs[0], 1.9)}).outputs[0]}).outputs[0]
    ob = objeto('corpo', esc(ps['corpo']), m.liga(s)); uv(ob, lambda q: uv_arte(q / TAM)); objeto('espinhos', esc(ps['espinhos']), m_osso('#17161a', '#3f3c43')); objeto('dentes', esc(ps['dentes']), m_osso('#3c393f', '#77727a')); objeto('olhos', esc(ps['olhos']), m_luz('#ff0400', .95))
    if laminas_: objeto('laminas', esc(junta(laminas_)), m_brasa(*COR, 1.45, 0.0, .08, ('#030204', '#0b080d', '#1d161c')))
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; fu = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); fu.inputs[0].default_value = cor('#2c2830'); fu.inputs[1].default_value = .35
    for v in arg('vistas', 'frente,lado,costas').split(','):
        for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
        g = {'frente': 0, 'lado': 90, 'costas': 180, 'tres': 35}[v]; r = math.radians(g); estudio_kx(lambda x, y, z: (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r), z), (0, .4, 3.4))
        # quadro de 10,8 x 10,8: cabem as asas do Soberano e a cauda; os pés ficam sempre na mesma altura
        W = int(arg('w', '1536')); fotografa(f'{SAI}/{v}.png', W, W, (0, 1.05 if v == 'lado' else 0, 4.95), 10.8, int(arg('am', '28')), float(g), 0.0)
    print('fotos', N)

if arg('glb'):
    import esqueleto
    esqueleto.exporta(N, SAI, ps, laminas_, sulco, brasa, hexa(VIVA), [hexa(x) for x in COR], textura)
