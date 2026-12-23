import sys, numpy as np, confere_musica as c, sombrio, json
P = json.load(open('partituras.json')); N = sys.argv[1:]
A = '../../../versoes-antigas/musicas-2026-12-22/'
for n in N:
    x, y = c.le(A + n + '.ogg'), c.le('ogg/' + n + '.ogg'); (ca, ba, ka), (cb, bb, kb) = c.analisa(x), c.analisa(y)
    # terça do tom de cada faixa: a tônica é a do primeiro acorde (a nova desceu 3 semitons)
    t = sombrio.parte(P[n]['chords'][0])[0]; u = (t - 3) % 12; r = lambda k, z: k[(z + 4) % 12] / (k[(z + 3) % 12] + k[(z + 4) % 12] + 1e-9)
    e = abs(y[-1].mean() - y[0].mean()); q = 20 * np.log10(np.abs(np.diff(y.mean(1))).max() + 1e-9)
    print('%-14s %5.0f -> %4.0f Hz (%3.0f%%) · terça maior no tom %3.0f%% -> %3.0f%% · %5.1f -> %5.1f LUFS · %5.1f s · emenda %.3f' % (n, ca, cb, (cb / ca - 1) * 100, r(ka, t) * 100, r(kb, u) * 100, c.o.lufs(x), c.o.lufs(y), len(y) / 44100, e), flush=True)
