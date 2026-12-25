# Os Caminhos da loja (25/12/2026): quatro pisos que valem em qualquer mundo. Usa as peças de lajes.py; a folha é a mesma.
#   python caminhos.py --qual=ouro,essencia,ossos,estrelas --variacao=0,1,2 --saida=PASTA [--tam=320 --am=24]
#   python3 lajes_folha.py PASTA        (grava assets/lajes/mundo-31.png a mundo-34.png)
from lajes import *
QUAIS = {'ouro': 31, 'essencia': 32, 'ossos': 33, 'estrelas': 34}
CANTOS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def ouro(k, rs, por):
    """barra de ouro lavrada, com friso de esmalte vermelho e rubis nos cantos"""
    por(base(canto=.07, sem=310 + k), m_pedra('#7a480a', '#d6962a', '#ffe8a4', miolo=('#1e1008', '#3e2410'), rug=(.16, .34), metal=1.0)); por(moldura(.775, .016, .010, canto=.07), m_liso('#c01424', .18, 0, .35, None, .8)); por(moldura(.90, .012, .004, canto=.10), m_liso('#ffdc84', .16, 1.0)); og = m_liso('#ffe09a', .16, 1.0)
    for i in range(20): p = beira(i / 5 + .1, .838); por(bolota((*p, .012), (.020, .020, .014)), og)
    for i, (sx, sy) in enumerate(CANTOS): c = (.838 * sx, Y(.838 * sy)); por(bolota((*c, .010), (.078, .078, .034)), og); por(bolota((*c, .034), (.046, .046, .036)), m_cristal('#5a0010', '#ff2a44', .7, .5, .35, .3))


def essencia(k, rs, por):
    """laje negra com a Essência correndo nas fendas e cristais brotando na volta"""
    por(base(rocha=(.42, .05, .06, .030), sem=320 + k), m_pedra('#120c20', '#2c2146', '#6a56a0', ('#7a18ff', '#e0a8ff'), 4.2, ('#0a0614', '#170f28'))); c1, c2 = m_cristal('#2a0a6a', '#a85cff', .95, .55, .28, .2), m_cristal('#0a3a7a', '#7cd8ff', .9, .55, .28, .2)
    for i in range(15): p = beira(i * 4 / 15 + rs.uniform(-.07, .07), rs.uniform(.84, .92)); por(crist((*p, .0), rs.uniform(.13, .32), rs.uniform(.035, .062), 3200 + 40 * k + i, .45), c2 if i % 5 == 2 else c1)


def osso_(a, b, r, s): a, b = A(*a), A(*b); d = (b - a) / np.linalg.norm(b - a); w = np.cross(d, (0, 0, 1)); L = [raiz([a, a + (b - a) * .3, a + (b - a) * .7, b], [r, r * .72, r * .72, r], s, 3, .02, 0, .02, 10, 14)]; L += [bolota(q + w * r * .75 * t, r * 1.12) for q in (a, b) for t in (-1, 1)]; return junta([(v, f, {}) for v, f, *_ in L])


def ossos(k, rs, por):
    """chão de ossos de mundos mortos, com uma caveira em dois cantos"""
    mo = m_pedra('#6e604c', '#b8a686', '#f6ecd6', rug=(.45, .7)); por(base(rocha=(.6, .03, .05, .022), quebra=1, sem=330 + k), m_pedra('#2a241e', '#4c4238', '#847460', miolo=('#14100c', '#292018'))); cv = (k % 4, (k + 2) % 4)
    for i, (x0, y0, x1, y1) in enumerate(((-.62, -.86, .62, -.86), (.86, -.62, .86, .62), (.62, .86, -.62, .86), (-.86, .62, -.86, -.62))): m_ = rs.uniform(-.08, .08); por(osso_((x0, Y(y0), .035), (x1, Y(y1), .035), .058, 33 + i), mo)
    for i, (sx, sy) in enumerate(CANTOS):
        c = A(.86 * sx, Y(.86 * sy), .06)
        if i in cv: V = Volume(c - .26, c + .26, .011); V.bola(c + (0, .02, .03), (.135, .150, .115), .03); V.caixa(c + (0, -.12, -.035), (.075, .05, .05), .03, .05); [V.bola(c + (.055 * l, -.105, .055), (.036, .05, .036), .015, tira=True) for l in (-1, 1)]; V.bola(c + (0, -.155, .005), (.015, .04, .022), .01, tira=True); por(V.malha({}, .01)[:3], mo)
        else: por(bolota(c - (0, 0, .03), (.085, .085, .06)), mo)


def m_noite():
    m = Material('noite'); p = m.no('NewGeometry').outputs['Position']; n = m.barulho(1.9, 6, .62, .9); x = m.mistura(m.faixa(n, .32, .70), cor('#04061a'), cor('#1c2a6a')); x = m.mistura(m.faixa(m.barulho(1.3, 5, .6, 1.4), .52, .74), x, cor('#4a2a86')); d = m.no('TexVoronoi', {'Vector': p, 'Scale': 7.0, 'Randomness': 1.0}, feature='F1').outputs['Distance']; e = m.conta('MULTIPLY', m.faixa(d, .115, .045), m.faixa(m.barulho(3.1, 2, .5), .34, .50))
    return m.liga(m.no('BsdfPrincipled', {'Base Color': x, 'Roughness': .10, 'Coat Weight': 1.0, 'Coat Roughness': .04, 'Emission Color': m.mistura(e, x, cor('#e8f0ff')), 'Emission Strength': m.conta('ADD', .22, m.conta('MULTIPLY', e, 5.0))}).outputs[0])


def estrelas(k, rs, por):
    """um pedaço de céu polido como vidro, com aro de prata e quatro estrelas"""
    por(base(canto=.10, sem=340 + k), m_noite()); pr = m_liso('#cfd8ee', .16, 1.0); por(moldura(.79, .014, .010, canto=.10), pr); por(moldura(.925, .014, .000, canto=.12), pr); lz = m_liso('#dfeaff', .2, 0, 2.6)
    for i, (sx, sy) in enumerate(CANTOS):
        c = A(.858 * sx, Y(.858 * sy), .03)
        for g in range(4): a = math.radians(90 * g); d = A(math.cos(a), math.sin(a) * SY, 0); por(espinho(c - d * .01, c + d * .115, .024, (0, 0, 0), 8, 6), lz)
        por(bolota(c, (.030, .030, .024)), lz)


if __name__ == '__main__':
    S = arg('saida', '/tmp/caminhos'); os.makedirs(S, exist_ok=True); T = int(arg('tam', '320'))
    for q in arg('qual', 'ouro').split(','):
        for k in arg('variacao', '0').split(','):
            limpa(); L = []; globals()[q](int(k), np.random.RandomState(QUAIS[q] * 10 + int(k)), lambda m, mat: L.append((m, getattr(mat, 'm', mat))))
            for i, (m, mat) in enumerate(L): objeto('p%d' % i, m, mat, liso=mat.name.split('.')[0] != 'cristal')
            luzes({'ouro': 12, 'essencia': 1, 'ossos': 16, 'estrelas': 18}[q]); fotografa(f'{S}/{QUAIS[q]:02d}-{k}.png', T, T, (0, 0, -.06), 2.60, int(arg('am', '24')), 0.0, CIMA); print('caminho', q, k, flush=True)
