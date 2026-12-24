"""Versão sombria das partituras (23/12/2026, pedido do Rone: "dar ar mais sombrio").

A composição é a mesma do RPG. Muda o clima: os temas em tom maior passam para o tom
menor, os acordes "de esperança" viram acordes escuros que também servem à melodia, tudo
desce três semitons e anda um pouco mais devagar. Rodar sozinho confere a harmonia."""
import copy, json, os, re

NOTA = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
NOME = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
QUAL = {'': [0, 4, 7], 'm': [0, 3, 7], 'dim': [0, 3, 6], 'sus': [0, 5, 7], '7': [0, 4, 7, 10], 'm7': [0, 3, 7, 10], '5': [0, 7]}
DESCE = -3            # semitons
MAIOR = {'alem': 'D', 'cidade': 'C', 'origem': 'C', 'estrelas': 'E', 'semNome': 'F', 'auren': 'G', 'escolha': 'D'}
TROCA = {             # {compasso (a partir de 0): acorde}
    'reino': {2: 'Am', 3: 'Eb', 6: 'Edim', 11: 'Dm'},
    'valdora': {11: 'Gm'},
    'primeiro': {3: 'Ebm', 6: 'Ebm', 7: 'Cdim'},
    'origem': {11: 'G#'},
    'antigo': {10: 'C', 14: 'Db'},
    'entre': {11: 'G'},
    'estrelas': dict(enumerate('Em F Em Am F C Em Am B Em C Am Em B C B'.split())),
    'guerra': {3: 'Gm', 9: 'Fm', 13: 'Am'},
    'reiVazio': {6: 'Am', 9: 'Fm', 11: 'Eb', 17: 'Edim', 21: 'Cm', 25: 'Am', 27: 'Dm', 30: 'Dm'},
    'guerraMundos': {3: 'Am', 9: 'Am'},
    'primeiroMundo': {4: 'Am', 5: 'Am', 6: 'Bb', 11: 'E', 13: 'Bdim'},
    'biblioteca': {5: 'Am', 9: 'G#dim'},
    'fortaleza': {3: 'Bm', 9: 'Bm', 13: 'F#dim'},
    'aster': {2: 'Bm', 3: 'C#m', 9: 'C#m', 13: 'G#dim'},
    'vale': {2: 'Cm', 6: 'Cm', 10: 'Bdim', 14: 'Cm'},      # Cm e E são os dois polos mais distantes da harmonia: som de assombração
    'espinhos': {9: 'Bm'},
    'batalha': {3: 'Em', 13: 'Em'},
    'chefe': {4: 'Am', 5: 'Edim'},
    'vitoria': {0: 'Am', 2: 'Gm', 3: 'A5'},
}
MELODIA = {('vitoria', 0): ('A4:0.5 C5:0.5 E5:0.5 A5:2.5 | F5:1 G5:1 A5:2 | G5:0.5 F5:0.5 G5:0.5 Bb5:2.5 | A5:4', -12)}


def parte(s):
    m = re.match(r'^([A-G][#b]?)(m7|m|dim|sus|7|5)?$', s); return NOTA[m[1]], m[2] or ''


def midi(n):
    m = re.match(r'^([A-G][#b]?)(-?\d)$', n); return 12 * (int(m[2]) + 1) + NOTA[m[1]]


def nome_midi(k): return '%s%d' % (NOME[k % 12], k // 12 - 1)


def acordes_menores(ac, t):
    out = []
    for i, s in enumerate(ac):
        r, q = parte(s); g = (r - t) % 12
        if (g, q) == (7, ''): nv = (7, '' if i % 4 == 3 or (i + 1 < len(ac) and (parte(ac[i + 1])[0] - t) % 12 == 0) or i == len(ac) - 1 else 'm')
        else: nv = {(0, ''): (0, 'm'), (2, 'm'): (2, 'dim'), (4, 'm'): (3, ''), (5, ''): (5, 'm'), (9, 'm'): (8, '')}.get((g, q), (g, q))
        out.append(NOME[(nv[0] + t) % 12] + nv[1])
    return out


def melodia_menor(txt, t, ac, de, bb):
    out, tt = [], de * bb
    for tk in re.split(r'(\s+\|?\s*)', txt.strip()):
        if ':' not in tk: out.append(tk); continue
        n, d = tk.split(':')
        if n != 'r':
            k = midi(n); g = (k - t) % 12; bar = min(int(tt / bb + 1e-6), len(ac) - 1); r, q = parte(ac[bar]); dominante = (r - t) % 12 == 7 and q == ''
            if g in (4, 9) or (g == 11 and not dominante): k -= 1
            n = nome_midi(k)
        out.append(n + ':' + d); tt += float(d)
    return ''.join(out)


def escurece(nome, tr):
    tr = copy.deepcopy(tr); bb = tr.get('beats', 4)
    if nome in MAIOR: tr['chords'] = acordes_menores(tr['chords'], NOTA[MAIOR[nome]])
    for i, a in TROCA.get(nome, {}).items(): tr['chords'][i] = a
    for j, l in enumerate(tr['layers']):
        if l['type'] == 'melody':
            if nome in MAIOR: l['notes'] = melodia_menor(l['notes'], NOTA[MAIOR[nome]], tr['chords'], l.get('from', 0), bb)
            if (nome, j) in MELODIA: l['notes'], l['harm'] = MELODIA[(nome, j)]
    metal = any(l['type'] == 'chug' for l in tr['layers'])
    tr['bpm_original'] = tr['bpm']; tr['bpm'] = round(tr['bpm'] * (0.95 if metal or tr.get('loop') is False else 0.92), 2)
    return tr


def choques(tr):
    """tempos em que a melodia raspa (meio tom) numa nota do acorde do compasso"""
    bb = tr.get('beats', 4); ruim = {}; tot = dentro = 0.0
    for l in tr['layers']:
        if l['type'] != 'melody': continue
        tt = l.get('from', 0) * bb; notas = [x for x in re.split(r'[\s|]+', l['notes'].strip()) if x]; fim = l.get('to', len(tr['chords'])) * bb; j = 0
        while tt < fim - 1e-6:
            n, d = notas[j % len(notas)].split(':'); d = float(d); b = int(tt / bb + 1e-6)
            if n != 'r' and b < len(tr['chords']):
                r, q = parte(tr['chords'][b]); pcs = {(r + i) % 12 for i in QUAL[q]}; p = midi(n) % 12; tot += d
                if p in pcs: dentro += d
                elif d >= 2 and any((p + s) % 12 in pcs for s in (1, -1)): ruim.setdefault(b, []).append('%s:%g sobre %s' % (n, d, tr['chords'][b]))
            tt += d; j += 1
            if not l.get('repeat') and j >= len(notas): break
    return ruim, dentro / max(tot, 1e-6)


if __name__ == '__main__':
    P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'partituras.json')))
    maior = lambda ac: sum(parte(a)[1] == '' for a in ac) / len(ac)
    for n in 'abismo floresta antigo valdora primeiro origem alem guerra reiVazio guerraMundos primeiroMundo entre cidade biblioteca fortaleza estrelas semNome aster vale memoria seraphyne auren escolha despedida caos reino batalha chefe espinhos vitoria gameover'.split():
        a, b = P[n], escurece(n, P[n]); (ra, da), (rb, db) = choques(a), choques(b)
        print('%-14s maiores %3.0f%% -> %3.0f%% · melodia dentro do acorde %3.0f%% -> %3.0f%% · %s' % (n, maior(a['chords']) * 100, maior(b['chords']) * 100, da * 100, db * 100, ' '.join(b['chords'])))
        for k in sorted(set(rb)): print('      compasso %d: %s%s' % (k, ', '.join(rb[k]), '' if k not in ra else '   (já era assim)'))
