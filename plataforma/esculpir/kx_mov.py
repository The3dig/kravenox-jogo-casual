# Os movimentos do Kravenox na Plataforma, com a escultura e o esqueleto do Quadros do Cisma. A câmera vê o lado esquerdo dele: braço e perna "_e" são os da frente.
#   export KIT=.../kravenox-jogar/kit-kravenox/herois/fonte ; $PY kx_mov.py --forma=0 --saida=/tmp/kx/f0 [--u=30 --am=14 --so=corre,golpe1]
import sys, os, math, json; AQ = os.path.dirname(os.path.abspath(__file__)); ESC = os.path.join(AQ, '..', '..', 'godot', 'ferramentas', 'esculpir'); sys.path.insert(0, os.environ['KIT']); sys.path.insert(0, ESC)
import skins3d as S; from skins3d import *
N = int(arg('forma', '0')); I = lambda: {n: np.eye(4) for n in S.OSSOS2}; E = eul
def mist(a, b, t): return a + (b - a) * t
def quadros(chaves, n, laco=False):
    """chaves = [(tempo 0..1, {osso: (x,y,z)}, sobe)]; devolve n poses interpoladas com suavidade"""
    L = []
    for i in range(n):
        t = i / (n if laco else max(1, n - 1)); k = 0
        while k < len(chaves) - 2 and t > chaves[k + 1][0]: k += 1
        a, b = chaves[k], chaves[k + 1]; u = min(1, max(0, (t - a[0]) / max(1e-6, b[0] - a[0]))); u = u * u * (3 - 2 * u); g = {o: tuple(mist(a[1].get(o, (0, 0, 0))[j], b[1].get(o, (0, 0, 0))[j], u) for j in range(3)) for o in set(a[1]) | set(b[1])}; L.append((g, mist(a[2], b[2], u)))
    return L
def cauda(x, z=0): return {'cauda1': (x, 0, z), 'cauda2': (x * .7, 0, z), 'cauda3': (x * .5, 0, z)}
def P(**k): c = k.pop('cauda', None); d = {o: (v if isinstance(v, tuple) else (v, 0, 0)) for o, v in k.items()}; d.update(cauda(*c) if c else {}); return d
def corre(n=12):
    L = []
    for i in range(n):
        f = i / n; e, d, c, s = perna(f, 36), perna(f + .5, 36), math.cos(2 * math.pi * f), math.sin(2 * math.pi * (f + .02)); g = P(perna_e=e[0], pe_e=e[1], perna_d=d[0], pe_d=d[1], quadril=(3, 0, -7 * c), tronco=(13, 0, 15 * c), cabeca=(-11, 0, -8 * c), braco_e=(34 * c, 6, 0), braco_d=(-34 * c, -6, 0), mao_e=-30 + 12 * c, mao_d=-30 - 12 * c, asa_e=(-6, 6 * s, 4 * c), asa_d=(-6, -6 * s, 4 * c), saia=(12 + 5 * s, 0, 0)); g.update({k: (-10 + 3 * math.sin(4 * math.pi * f - a), 0, 6 * math.sin(2 * math.pi * f - a)) for k, a in (('cauda1', .9), ('cauda2', 1.8), ('cauda3', 2.7))}); L.append((g, 0))
    return L
def parado(n=8): return [(P(tronco=1.6 * math.sin(2 * math.pi * i / n) + 3, cabeca=(-3 - 1.5 * math.sin(2 * math.pi * i / n - .6), 0, 1.5 * math.sin(2 * math.pi * i / n)), braco_e=(2 + 2 * math.sin(2 * math.pi * i / n - .4), 5, 0), braco_d=(-4 + 2 * math.sin(2 * math.pi * i / n - .4), -5, 0), mao_e=-14, mao_d=-14, perna_e=(5, 0, 0), perna_d=(-7, 0, 0), pe_e=(-4, 0, 0), pe_d=(6, 0, 0), asa_e=(0, 3 * math.sin(2 * math.pi * i / n), 0), asa_d=(0, -3 * math.sin(2 * math.pi * i / n), 0), cauda=(0, 6 * math.sin(2 * math.pi * i / n))), 0) for i in range(n)]
REP = P(tronco=3, cabeca=-3, braco_e=(2, 5, 0), braco_d=(-4, -5, 0), mao_e=-14, mao_d=-14, perna_e=5, perna_d=-7, pe_e=-4, pe_d=6)
SOBE = P(tronco=10, cabeca=-14, braco_e=(-150, 8, 0), braco_d=(38, -14, 0), mao_e=-20, mao_d=-30, perna_e=-58, pe_e=52, perna_d=16, pe_d=30, cauda=(16, 0), asa_e=(0, -14, 0), asa_d=(0, 14, 0)); TOPO = P(tronco=6, cabeca=-6, braco_e=(-70, 34, 0), braco_d=(-50, -34, 0), mao_e=-30, mao_d=-30, perna_e=-46, pe_e=58, perna_d=-24, pe_d=54, cauda=(4, 0))
CAI = P(tronco=-3, cabeca=8, braco_e=(-128, 30, 0), braco_d=(-118, -30, 0), mao_e=-16, mao_d=-16, perna_e=-26, pe_e=16, perna_d=20, pe_d=34, cauda=(-20, 0), asa_e=(0, 20, 0), asa_d=(0, -20, 0)); AGACHA = P(tronco=30, cabeca=-20, braco_e=(26, 14, 0), braco_d=(-30, -14, 0), mao_e=-34, mao_d=-34, perna_e=-46, pe_e=46, perna_d=-30, pe_d=36, cauda=(-6, 0))
A1a = P(tronco=(-8, 0, 34), cabeca=(0, 0, -22), braco_e=(-150, 10, 20), mao_e=(-34, 0, 0), braco_d=(-26, -8, 0), mao_d=-40, perna_e=16, pe_e=2, perna_d=-20, pe_d=14, cauda=(4, -12)); A1b = P(tronco=(24, 0, -34), cabeca=(-14, 0, 20), braco_e=(-46, 0, -34), mao_e=(-6, 0, -10), braco_d=(36, -10, 0), mao_d=-20, perna_e=-38, pe_e=20, perna_d=34, pe_d=6, cauda=(-6, 16)); A1c = P(tronco=(28, 0, -40), cabeca=(-16, 0, 24), braco_e=(6, 0, -40), mao_e=(4, 0, -16), braco_d=(40, -10, 0), mao_d=-20, perna_e=-38, pe_e=20, perna_d=34, pe_d=6, cauda=(-8, 18))
A2a = P(tronco=(16, 0, -34), cabeca=(-8, 0, 22), braco_d=(30, -12, 0), mao_d=(-50, 0, 0), braco_e=(10, 10, -10), mao_e=-40, perna_e=-34, pe_e=18, perna_d=30, pe_d=6, cauda=(-4, 14)); A2b = P(tronco=(10, 0, 30), cabeca=(-6, 0, -20), braco_d=(-96, -4, 26), mao_d=(-10, 0, 10), braco_e=(40, 12, 0), mao_e=-26, perna_e=-40, pe_e=22, perna_d=36, pe_d=8, cauda=(0, -14)); A2c = P(tronco=(-4, 0, 36), cabeca=(4, 0, -24), braco_d=(-156, -4, 24), mao_d=(-6, 0, 10), braco_e=(46, 12, 0), mao_e=-26, perna_e=-40, pe_e=22, perna_d=36, pe_d=8, cauda=(2, -18))
A3a = P(tronco=-20, cabeca=8, braco_e=(-168, 18, 0), braco_d=(-168, -18, 0), mao_e=-30, mao_d=-30, perna_e=-14, pe_e=10, perna_d=22, pe_d=14, cauda=(10, 0)); A3b = P(tronco=40, cabeca=-28, braco_e=(-66, -4, 0), braco_d=(-66, 4, 0), mao_e=-4, mao_d=-4, perna_e=-54, pe_e=34, perna_d=42, pe_d=4, cauda=(-12, 0)); A3c = P(tronco=52, cabeca=-38, braco_e=(-12, -6, 0), braco_d=(-12, 6, 0), mao_e=6, mao_d=6, perna_e=-58, pe_e=36, perna_d=46, pe_d=4, cauda=(-16, 0))
GIRO = lambda a: P(raiz=(0, 0, a), tronco=12, cabeca=-8, braco_e=(-20, 78, 0), braco_d=(-20, -78, 0), perna_e=-40, pe_e=50, perna_d=-28, pe_d=48, cauda=(-14, -26)); JOELHO = P(tronco=44, cabeca=26, braco_e=(-18, 6, 0), braco_d=(-26, -6, 0), mao_e=-14, mao_d=-14, perna_e=-78, pe_e=84, perna_d=-34, pe_d=92, cauda=(-6, 0)); MEIO = P(tronco=34, cabeca=-10, braco_e=(-8, 8, 0), braco_d=(-16, -8, 0), mao_e=-18, mao_d=-18, perna_e=-60, pe_e=58, perna_d=-22, pe_d=52, cauda=(-4, 0))
MOV = {      # nome: (poses, no ar?)
    'parado': (parado(8), 0), 'corre': (corre(12), 0), 'sobe': (quadros([(0, AGACHA, 0), (.4, SOBE, 0), (1, SOBE, 0)], 3), 1), 'topo': (quadros([(0, TOPO, 0), (1, TOPO, 0)], 1), 1), 'cai': (quadros([(0, CAI, 0), (1, {**CAI, 'braco_e': (-138, 36, 0), 'braco_d': (-128, -36, 0), 'perna_e': (-20, 0, 0)}, 0)], 2), 1), 'pousa': (quadros([(0, AGACHA, 0), (1, REP, 0)], 3), 0),
    'golpe1': (quadros([(0, REP, 0), (.22, A1a, 0), (.45, A1b, 0), (.66, A1c, 0), (1, REP, 0)], 7), 0), 'golpe2': (quadros([(0, A1c, 0), (.2, A2a, 0), (.45, A2b, 0), (.66, A2c, 0), (1, REP, 0)], 7), 0), 'golpe3': (quadros([(0, A2c, 0), (.3, A3a, 0), (.5, A3b, 0), (.72, A3c, 0), (1, REP, 0)], 9), 0),
    'giro': ([(GIRO(a), 0) for a in (0, -60, -120, -180, -240, -300)], 1), 'parede': (quadros([(0, P(tronco=-4, cabeca=-14, braco_e=(-150, 6, 0), braco_d=(-120, -6, 0), mao_e=-10, mao_d=-20, perna_e=-62, pe_e=40, perna_d=-24, pe_d=30, cauda=(-14, 0)), 0), (1, P(tronco=-2, cabeca=-10, braco_e=(-140, 6, 0), braco_d=(-126, -6, 0), mao_e=-10, mao_d=-20, perna_e=-56, pe_e=36, perna_d=-30, pe_d=34, cauda=(-18, 6)), 0)], 2), 1),
    'avanca': (quadros([(0, P(tronco=52, cabeca=-40, braco_e=(62, 10, 0), braco_d=(56, -10, 0), mao_e=-10, mao_d=-10, perna_e=44, pe_e=24, perna_d=-34, pe_d=30, cauda=(-26, 0)), 0), (1, P(tronco=58, cabeca=-46, braco_e=(70, 12, 0), braco_d=(64, -12, 0), mao_e=-6, mao_d=-6, perna_e=52, pe_e=26, perna_d=20, pe_d=34, cauda=(-32, 0)), 0)], 2), 1),
    'esmaga': (quadros([(0, P(tronco=36, cabeca=-10, braco_e=(-160, 10, 0), braco_d=(-160, -10, 0), mao_e=-40, mao_d=-40, perna_e=-84, pe_e=70, perna_d=-78, pe_d=70, cauda=(20, 0)), 0), (.5, P(tronco=48, cabeca=-30, braco_e=(-40, 4, 0), braco_d=(-40, -4, 0), mao_e=0, mao_d=0, perna_e=-30, pe_e=40, perna_d=-12, pe_d=40, cauda=(-34, 0)), 0), (1, P(tronco=50, cabeca=-34, braco_e=(-24, 4, 0), braco_d=(-24, -4, 0), mao_e=0, mao_d=0, perna_e=-34, pe_e=44, perna_d=-16, pe_d=44, cauda=(-38, 0)), 0)], 3), 1),
    'dano': (quadros([(0, P(tronco=-24, cabeca=-12, braco_e=(-58, 24, 0), braco_d=(-44, -24, 0), mao_e=-20, mao_d=-20, perna_e=-34, pe_e=26, perna_d=6, pe_d=16, cauda=(14, 10)), 0), (1, P(tronco=-14, cabeca=4, braco_e=(-36, 18, 0), braco_d=(-26, -18, 0), mao_e=-20, mao_d=-20, perna_e=-22, pe_e=20, perna_d=4, pe_d=12, cauda=(8, 6)), 0)], 2), 1), 'morre': (quadros([(0, P(tronco=-20, cabeca=-16, braco_e=(-50, 24, 0), braco_d=(-40, -24, 0), perna_e=-26, pe_e=20), 0), (.35, MEIO, 0), (.65, JOELHO, 0), (1, P(raiz=(38, 0, 0), tronco=44, cabeca=30, braco_e=(-60, 10, 0), braco_d=(-50, -10, 0), perna_e=-40, pe_e=60, perna_d=-20, pe_d=70, cauda=(-20, 0)), 0)], 7), 0),
    'desperta': (quadros([(0, JOELHO, 0), (.45, JOELHO, 0), (.7, MEIO, 0), (.86, P(tronco=-14, cabeca=-22, braco_e=(20, 30, 0), braco_d=(16, -30, 0), mao_e=-10, mao_d=-10, perna_e=6, perna_d=-8, cauda=(8, 0)), 0), (1, REP, 0)], 9), 0)}
def mundo(R):
    W = {}
    def m(n):
        if n not in W: a, _, pai = S.OSSOS2[n]; W[n] = (m(pai) if pai else np.eye(4)) @ desl(a) @ R[n] @ desl(-np.array(a, float))
        return W[n]
    return {n: m(n) for n in S.OSSOS2}
PES = {}
def aplica(g, ar, base=[None]):
    if not PES:
        for o, v, n in S.CENA: PES[o.name] = S.pesos(n, v)
        for o, p in S.BOLAS: PES[o.name] = {'cabeca': np.ones(1)} if p[2] > 3.3 else S.pesos('luz', p[None])
    R = I()
    for o, a in g.items():
        if o == 'saia': o = 'capa'
        if o in R: R[o] = E(*a)
    M = mundo(R); novos = [(o, S.move(v, PES[o.name], M)) for o, v, _ in S.CENA]; chao = min(q[:, 2].min() for (o, q), c in zip(novos, S.CENA) if c[2] == 'corpo')
    if base[0] is None: base[0] = chao
    c = base[0] if ar else chao
    for o, q in novos: q[:, 2] -= c; o.data.vertices.foreach_set('co', q.astype(F).ravel()); o.data.update()
    for o, p in S.BOLAS: q = S.move(p[None], PES[o.name], M)[0]; q[2] -= c; o.location = q
if __name__ == '__main__':
    limpa(); S.original()
    if N >= 2:
        sys.argv.append('--n=0'); import formas; L = formas.laminas_da_forma(); S.objeto('asas', junta(L), formas.m_brasa(*formas.COR, 1.45, 0.0, .08, ('#030204', '#0b080d', '#1d161c')) if hasattr(formas, 'm_brasa') else None)
    U, AM, SAI = float(arg('u', '30')), int(arg('am', '14')), arg('saida'); os.makedirs(SAI, exist_ok=True); so = arg('so', '').split(',') if arg('so') else list(MOV); LG, AL = int(10.6 * U), int(9.4 * U); aplica(REP, 0)
    for nome in so:
        for i, (g, sobe) in enumerate(MOV[nome][0]): aplica(g, MOV[nome][1]); S.foto('%s/%s-%02d.png' % (SAI, nome, i), LG, AL, (0, .25, 3.55), AL / U, AM, float(arg('lado', '-56')), 7.0, True, float(arg('expo', '.85')))
    print('KX', N, sum(len(MOV[n][0]) for n in so), 'quadros', LG, AL)
