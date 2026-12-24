# A porta que aparece nos quatro cantos do mapa As Mil Portas.   python porta_mapa.py --saida=PASTA   (depois: 280 de altura)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cenarios import *
limpa(); g = {}; por = lambda m, mat: g.setdefault(getattr(mat, 'm', mat).name, [getattr(mat, 'm', mat), []])[1].append(m); md = m_pedra('#1d100a', '#5a3620', '#b88650', rug=(.5, .8)); ou = m_liso('#e8bc54', .26, 1.0, .06, '#7a5210'); lz = m_grad(['#c06a14', '#ffce66', '#fff8dc'], 1.7, .6)
porta((0, 0, .16), .50, 1.95, 0, por, md, ou, lz, 128); por(bloco((0, .0, .08), (.74, .34, .08), .04, .03, (.4, .03, .04, .03), 3), m_pedra('#0c211a', '#285a46', '#8ad4b0')); por(octa((0, -.02, 2.26), .075, .13), m_liso('#3df0a0', .15, 0, 2.2))
for i, (mat, l) in enumerate(g.values()): ks = set.intersection(*(set(q[2]) for q in l)); objeto('c%d' % i, junta([(q[0], q[1], {k: np.asarray(q[2][k], F) for k in ks}) for q in l]), mat)
luz('AREA', (-3, -5, 5), (0, 0, 1), 420, '#fff0d8', 2.5); luz('AREA', (3, -4, 2), (0, 0, 1), 120, '#a8ffd8', 3); luz('AREA', (0, 4, 4), (0, 0, 1), 420, '#4dffb0', 2)
fotografa(arg('saida', '/tmp') + '/porta.png', 520, 620, (0, 0, 1.18), 2.62, int(arg('am', '32')), 0.0, 6.0)
