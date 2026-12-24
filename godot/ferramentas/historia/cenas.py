# Confere cenas.txt com o livro e grava cenas.json e cenas-en.json nesta pasta. O jogo NÃO usa estas cenas: em 24/12/2026 o Rone
# decidiu que o RPG 2D continua um jogo à parte. Ficam guardadas como material (falas do livro escolhidas, com quem fala, e em inglês).
#   python3 cenas.py [--livro=PASTA]      PASTA tem l1.md e l2.md (livro-1-reino-quebrado.md e livro-2-o-reino-da-escolha.md, do
#   repositório kravenox, ramo livros-originais). O livro não fica neste repositório, que é público: sem ele, só monta o json.
import difflib, json, os, re, sys, unicodedata
D = os.path.dirname(os.path.abspath(__file__)); LIVRO = next((a[8:] for a in sys.argv if a.startswith('--livro=')), '')
NOMES = {'K': ('Kravenox', 'Kravenox'), 'T': ('Thornox', 'Thornox'), 'L': ('Lyra', 'Lyra'), 'S': ('Seraphyne', 'Seraphyne'), 'E': ('Erya', 'Erya'), 'M': ('A Mãe', 'Mother'), 'P': ('O Pai', 'Father'), 'A': ('Aster', 'Aster'), 'O': ('A Origem', 'The Origin')}


def limpa(s): return re.sub(r'\s+', ' ', re.sub(r'[*\\“”"]', '', unicodedata.normalize('NFC', s))).strip().lower()


def capitulos(f):
    t = open(f).read().split('\n'); ini = [k for k, l in enumerate(t) if re.match(r'^#+ .*', l)]; return [limpa(' '.join(t[a + 1:b])) for a, b in zip(ini, ini[1:] + [len(t)])]


cenas, erros, cap = {}, [], None
for i, l in enumerate(open(D + '/cenas.txt'), 1):
    l = l.strip()
    if not l or l.startswith('#') and not re.match(r'^# \d+$', l): continue
    if l.startswith('# '): cap = l[2:]; assert cap not in cenas, f'capítulo {cap} repetido'; cenas[cap] = []; continue
    m = re.match(r'^(n|[KTLSEMPAO]|@.+?\)) \| (.+?) \|\| (.+)$', l)
    if not m: erros.append(f'linha {i}: formato: {l[:80]}'); continue
    q, pt, en = m.groups(); no = ('', '') if q == 'n' else NOMES[q] if q in NOMES else re.match(r'@(.+?) \((.+)\)', q).groups(); cenas[cap].append([q if q in NOMES or q == 'n' else no[0], pt.replace(' [..] ', ' ').replace(' [,] ', ', '), en, no[0], no[1], pt, i])
if LIVRO:
    A, B = capitulos(LIVRO + '/l1.md'), capitulos(LIVRO + '/l2.md'); texto = lambda c: B[c - 36] if c > 35 else A[{1: 2, 2: 3}.get(c, c + 2)]
    for c, fs in cenas.items():
        tx, onde = texto(int(c)), 0
        for f in fs:
            for p in re.split(r' \[(?:\.\.|,)\] ', f[5]):
                k = limpa(p).rstrip('.!?…')
                if k not in tx: erros.append(f'linha {f[6]}, cap. {c}: não está no livro: {p}\n      parecido: ' + ' / '.join(difflib.get_close_matches(k, re.split(r'(?<=[.!?…—]) ', tx), 3, .4)))
                elif tx.find(k, onde) < 0: erros.append(f'linha {f[6]}, cap. {c}: fora da ordem do livro: {p}')
                else: onde = tx.find(k, onde)
lim = [f'linha {f[6]}, cap. {c}: comprida ({len(f[1])})' for c, fs in cenas.items() for f in fs if len(f[1]) > 150]; falta = [c for c in range(1, 77) if str(c) not in cenas]
print(f'{len(cenas)} cenas · {sum(map(len, cenas.values()))} falas · faltam {falta if len(falta) < 30 else len(falta)}'); print('\n'.join(erros + lim) or 'tudo confere')
json.dump({c: [[f[0], f[1]] for f in fs] for c, fs in cenas.items()}, open(D + '/cenas.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump({'falas': {c: [f[2] for f in fs] for c, fs in cenas.items()}, 'nomes': {f[3]: f[4] for fs in cenas.values() for f in fs if f[3]}}, open(D + '/cenas-en.json', 'w'), ensure_ascii=False, separators=(',', ':'))
