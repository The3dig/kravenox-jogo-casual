# Os trajes da família (25/12/2026): a mesma escultura aprovada pelo Rone, na forma dada, com outras cores de pano, cristal e luz.
# Só muda a cor dos tons que têm a matiz da pessoa (o roxo da Seraphyne, o azul da Lyra...): rosto e feitio ficam iguais.
#   export KIT=...; python trajes_familia.py --quem=seraphyne --traje=carmesim --forma=6 --saida=/tmp/s.png [--w=1000 --am=26 --passo=0.024]
# Depois, skins3d_acabamento.py (PASTA/trajes/<quem>-<traje>.png).
import sys, os, colorsys; sys.path.insert(0, os.environ.get('KIT', '/home/user/kravenox-jogar/kit-kravenox/herois/fonte'))
import importlib, oficina
ESTUDIO = {'lyra': 'estudio_lyra', 'seraphyne': 'estudio_sera', 'erya': 'estudio_erya', 'mae': 'estudio_mae'}
# (matiz de, até, sai do meio, vai para o meio, saturação x, brilho x); em graus. O que não cai em nenhuma faixa fica como é
TROCAS = {
    'seraphyne-carmesim': [(225, 330, 266, 352, 1.12, .96)],
    'lyra-ouro': [(170, 262, 214, 38, .98, 1.02)],
    'erya-outono': [(70, 185, 148, 28, 1.10, 1.04)],
    'mae-noite': [(330, 360, 350, 222, .95, .82), (0, 34, 16, 218, .90, .80), (225, 330, 268, 232, 1.10, .72)],
}
POUPA = {'mae-noite': .30, 'erya-outono': .12, 'lyra-ouro': .34}      # tons quase cinza, de cabelo ou de pele (pouca saturação) não mudam
VESTIDO = {'mae-noite': ('#0c1536', '#1f3068', '#6f8fd8', '#0a1030', '#050818')}      # o vestido branco vira noite; rosto e cabelo ficam


def nova(trocas, minimo, velha):
    def cor(h, a=1.0):
        t = h.lstrip('#'); r, g, b = (int(t[i:i + 2], 16) / 255 for i in (0, 2, 4)); H, S, V = colorsys.rgb_to_hsv(r, g, b); g_ = H * 360
        for a0, a1, m0, m1, ks, kv in trocas:
            if a0 <= g_ <= a1 and S >= minimo: H2 = ((m1 + (g_ - m0) * .55) % 360) / 360; r, g, b = colorsys.hsv_to_rgb(H2, min(1, S * ks), min(1, V * kv)); h = '#%02x%02x%02x' % tuple(int(round(q * 255)) for q in (r, g, b)); break
        return velha(h, a)
    return cor


if __name__ == '__main__':
    arg = oficina.arg; q, tj = arg('quem'), arg('traje'); m = importlib.import_module(q + '_formas'); velha = oficina.cor; n = nova(TROCAS[q + '-' + tj], POUPA.get(q + '-' + tj, .06), velha)
    for x in list(sys.modules.values()):
        if getattr(x, 'cor', None) is velha: x.cor = n
    ve = VESTIDO.get(q + '-' + tj)
    if ve:
        antigo = m.m_creme
        for x in list(sys.modules.values()):
            if getattr(x, 'm_creme', None) is antigo: x.m_creme = lambda *a, **k: antigo(*ve, **k)
    ps = m.guarda(arg('passo', '0.024')); N = int(arg('forma', '6')); W = int(arg('w', '1000')); oficina.limpa(); m.monta(N, ps); getattr(m, ESTUDIO[q])(-17, (0, .4, 3.4)); oficina.fotografa(arg('saida', '/tmp/%s-%s.png' % (q, tj)), W, W, (0, 0, 4.60), 11.2, int(arg('am', '26')), -17.0, 2.0)
