# A família correndo (25/12/2026). O Rone, vendo a corrida do Kravenox: "está estupendo, menos o Thornox que fica deslizando".
# Cada um corre com o esqueleto da própria escultura e o mesmo passo do Kravenox (skins3d.py): o pé prende no chão e nada escorrega.
#   export KIT=/caminho/kravenox-jogar/kit-kravenox/herois/fonte
#   $PY familia_corre.py --quem=thornox --forma=0 --saida=/tmp/f/thornox-0 [--traje=ossos --ua=28 --aa=12 --quadros=0,1,...,8]
# Grava 0.png a 7.png (uma volta de dois passos), 8.png (parado) e medida.json. Depois, familia_corre_acabamento.py junta as tiras.
import sys, os, json, importlib; sys.path.insert(0, os.environ.get('KIT', '/home/user/kravenox-jogar/kit-kravenox/herois/fonte')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skins3d as S3      # já prende as texturas ao corpo ("repouso")
import oficina
from oficina import *
from skins3d import eul, desl, perna
ESTUDIO = {'thornox': 'estudio_thx', 'lyra': 'estudio_lyra', 'seraphyne': 'estudio_sera', 'erya': 'estudio_erya', 'mae': 'estudio_mae'}
# A = abertura da perna em graus; tronco = quanto se inclina e quanto torce; bd = balanço do braço direito, que leva o cajado, o cristal, a esfera...
JEITO = {'thornox': dict(A=30, incl=6, torce=13, quadril=6, be=22, bd=9, chao=('corpo',)),
         'lyra': dict(A=27, incl=7, torce=8, quadril=4, be=20, bd=4, chao=('sapatos',)), 'erya': dict(A=28, incl=7, torce=9, quadril=4, be=20, bd=5, chao=('sapatos',)),
         'seraphyne': dict(A=34, incl=8, torce=9, quadril=5, be=24, bd=5, chao=('malha', 'armadura')), 'mae': dict(A=25, incl=7, torce=8, quadril=4, be=16, bd=7, chao=('sapatos',))}


def giros(q, fase):
    """o giro de cada osso; fase de 0 a 1 = dois passos; None = parado"""
    j = JEITO[q]; R = {}; menina = q != 'thornox'
    if fase is None:
        R['mao_e'] = eul(-5)
        if menina: R['cauda1'], R['cauda2'], R['cauda3'] = eul(3), eul(2), eul(2)
        return R
    s, c, S = math.sin(2 * math.pi * (fase + .02)), math.cos(2 * math.pi * fase), lambda k, a=0.0: math.sin(2 * math.pi * (fase * k + a)); e, d = perna(fase, j['A']), perna(fase + .5, j['A'])
    R['perna_e'], R['pe_e'], R['perna_d'], R['pe_d'] = eul(e[0]), eul(e[1]), eul(d[0]), eul(d[1]); R['quadril'] = eul(0, 0, -j['quadril'] * c); R['tronco'] = eul(j['incl'], 0, j['torce'] * c); R['cabeca'] = eul(-j['incl'] * .75, 0, -(j['torce'] - j['quadril']) * c)
    R['braco_e'], R['mao_e'] = eul(j['be'] * c, 0, 0), eul(-14 + 8 * c); R['braco_d'], R['mao_d'] = eul(-j['bd'] * c - (4 if not menina else 0)), eul((5 if not menina else -2) - j['bd'] * .6 * c)
    if menina:      # o cabelo comprido vai para trás com a corrida e ondula de cima para baixo
        for n, b, a, at in (('cauda1', 11, 3.0, 0), ('cauda2', 9, 4.5, -.14), ('cauda3', 8, 6.0, -.28)): R[n] = eul(b + a * S(2, at), 0, a * .7 * S(1, at + .1))
    else:
        for n, at in (('cauda1', .9), ('cauda2', 1.8), ('cauda3', 2.7)): R[n] = eul(0, 0, 3.5 * math.sin(2 * math.pi * fase - at) + (6 * c if n == 'cauda1' else 0))
    R['asa_e'], R['asa_d'] = eul(3 * S(2), 5 * s, 4 * c + 5 * S(2, .1)), eul(3 * S(2), -5 * s, 4 * c - 5 * S(2, .1)); R['saia'] = eul(3 * S(2), 0, 5 * S(1)); R['capa'] = eul(11 + 3 * S(2)); return R


def matrizes(ossos, R):
    W = {}
    def mundo(n):
        if n not in W: a, _, pai = ossos[n]; W[n] = (mundo(pai) if pai else np.eye(4)) @ desl(a) @ R.get(n, np.eye(4)) @ desl(-np.array(a, float))
        return W[n]
    return {n: mundo(n) for n in ossos}


def oficina_meia(): m = Material('meia'); return m.liga(m.no('BsdfPrincipled', {'Base Color': cor('#1b1822'), 'Roughness': .85}).outputs[0])
def prende(o, v):
    if 'repouso' not in o.data.attributes: a = o.data.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v, F).ravel())
def solta_posicao():
    """toda textura que olhava o lugar no mundo passa a olhar o lugar no corpo em repouso (o rosto é pintado por posição)"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        t = m.node_tree
        for n in list(t.nodes):
            sai = n.outputs['Position'] if n.type == 'NEW_GEOMETRY' else n.outputs['Object'] if n.type == 'TEX_COORD' else None
            if sai is not None and sai.links: a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'repouso'; [t.links.new(a.outputs['Vector'], s) for s in [l.to_socket for l in sai.links]]


if __name__ == '__main__':
    q, N, tj, SAI = arg('quem'), int(arg('forma', '0')), arg('traje', ''), arg('saida'); os.makedirs(SAI, exist_ok=True); U = float(arg('ua', '28')); quadros = [int(k) for k in arg('quadros', '0,1,2,3,4,5,6,7,8').split(',')]; j = JEITO[q]
    if q == 'thornox' and tj:      # os dois outros Thornox do livro, feitos em gente.py: o corpo é o do Kravenox
        limpa(); S3.TRAJES['thornox-' + tj](); PES = {o.name: S3.pesos(n, v) for o, v, n in S3.CENA}; e = 1.0; ossos = S3.OSSOS2; PECAS = [(o, v, PES[o.name], 1.0, n) for o, v, n in S3.CENA]; BOL = [(o, p, {'cabeca': np.ones(1)} if p[2] > 3.3 else S3.pesos('luz', p[None])) for o, p in S3.BOLAS]
    else:
        H = importlib.import_module(q + '_formas'); velha = oficina.cor
        if tj:
            import trajes_familia as T; n_ = T.nova(T.TROCAS[q + '-' + tj], T.POUPA.get(q + '-' + tj, .06), velha); [setattr(x, 'cor', n_) for x in list(sys.modules.values()) if getattr(x, 'cor', None) is velha]; ve = T.VESTIDO.get(q + '-' + tj)
            if ve: antigo = H.m_creme; novo_ = lambda *a, **k: antigo(*ve, **k); [setattr(x, 'm_creme', novo_) for x in list(sys.modules.values()) if getattr(x, 'm_creme', None) is antigo]
        ps = H.guarda(arg('passo', '0.03' if q == 'thornox' else '0.024')); limpa(); H.monta(N, ps); e = H.TAM[N]; PC = H.pecas(N) + (H.cajado(N) if q == 'thornox' else []); BOL = []
        if q == 'thornox':
            import heroi_glb; ossos = heroi_glb.OSSOS; pes_ = lambda n, p: heroi_glb.pesos(p) if n == 'corpo' else {'cabeca': np.ones(len(p))}
        else: ossos = H.OSSOS; pes_ = H.pesos
        PECAS = []
        for o in [x for x in bpy.data.objects if x.type == 'MESH']:
            n = o.name.split('.')[0]; v = oficina.np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).copy(); k = o.scale[0]; prende(o, v * k); p = v if abs(k - 1) > 1e-4 or e == 1 else v / e; L = [(m, os_) for m, mat, os_, _ in PC if mat == n]
            if n in ps: W = pes_(n, p)
            else:
                dono = np.concatenate([np.full(len(m[0]), os_, object) for m, os_ in L]); assert len(dono) == len(p), (n, len(dono), len(p)); W = {b: (dono == b).astype(F) for b in dict.fromkeys(dono) if b != 'pano'}; f = np.nonzero(dono == 'pano')[0]
                if len(f):
                    for b, w in pes_('tecido', p[f]).items(): W.setdefault(b, np.zeros(len(p), F))[f] = w
            so = np.maximum(sum(W.values()), 1e-9); PECAS.append((o, p, {b: w / so for b, w in W.items()}, 1.0 if abs(k - 1) > 1e-4 or e == 1 else e, n))
        if 'sapatos' in ps:      # as esculturas de vestido só têm o sapato: na corrida ele aparecia solto. Uma meia grossa e escura liga os dois por dentro
            for s in ('e', 'd'):
                a, b = np.array(ossos['perna_' + s][0], float), np.array(ossos['pe_' + s][0], float); sv = np.asarray(ps['sapatos'][0]); l = sv[sv[:, 0] < 0] if s == 'e' else sv[sv[:, 0] >= 0]; pe = np.array((l[:, 0].mean(), np.quantile(l[:, 1], .80), l[:, 2].min() + .20)); m = raiz([tuple(a), tuple((a + b) / 2), tuple(b), tuple((b + pe) / 2), tuple(pe)], [.20, .17, .145, .125, .115], 0, 5, 0, 0, 0, 10, 20); o = oficina.objeto('meia_' + s, (np.asarray(m[0], F) * e, m[1], {}), oficina_meia()); v = np.asarray(m[0], F); w = np.clip((b[2] + .12 - v[:, 2]) / .24, 0, 1); PECAS.append((o, v, {'perna_' + s: 1 - w, 'pe_' + s: w}, e, 'meia'))
        solta_posicao(); getattr(H, ESTUDIO[q])(-46, (0, .4, 3.4))
    def posa(fase):
        M = matrizes(ossos, giros(q, fase)); novos = [(o, S3.move(p, W, M), k, n) for o, p, W, k, n in PECAS]; chao = min(v[:, 2].min() for _, v, _, n in novos if n in j['chao'])
        for o, v, k, _ in novos: v[:, 2] -= chao; o.data.vertices.foreach_set('co', (v * k).astype(F).ravel()); o.data.update()
        for o, p, W in BOL: v = S3.move(p[None], W, M)[0]; v[2] -= chao; o.location = v
    larg, alt, cz = float(arg('larg', '13')), float(arg('alt', '10')), float(arg('cz', '4.6'))
    for k in quadros: posa(None if k == 8 else k / 8); fotografa('%s/%d.png' % (SAI, k), int(larg * U), int(alt * U), (0, .35, cz), alt, int(arg('aa', '12')), -46.0, 7.0)
    # quanto o corpo anda por quadro: no apoio, o pé vai de -A a A; medido no próprio osso, em unidades já com o tamanho da forma
    pe = np.array(ossos['pe_e'][0], float); rot = lambda t: (matrizes(ossos, {'perna_e': eul(perna(t, j['A'])[0]), 'pe_e': eul(perna(t, j['A'])[1])})['pe_e'] @ np.append(np.array((pe[0], pe[1], .1)), 1))[1]; json.dump({'passo': abs(rot(.0) - rot(.50)) / .50 / 8 * e, 'e': e, 'larg': larg, 'alt': alt, 'cz': cz, 'U': U}, open(SAI + '/medida.json', 'w')); print('pronto', q, N, tj, flush=True)
