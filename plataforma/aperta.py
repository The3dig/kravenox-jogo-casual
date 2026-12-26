# Deixa mais leve o que o jogador baixa antes de entrar na primeira fase (sem diferença à vista), e troca as letras pela versão curta.   python3 aperta.py
import os, json, hashlib; from PIL import Image; import shutil
AQ = os.path.dirname(os.path.abspath(__file__)); B = AQ + '/build/arte/'; M = AQ + '/esculpir/apertado.json'; feito = json.load(open(M)) if os.path.exists(M) else {}; h = lambda f: hashlib.sha1(open(f, 'rb').read()).hexdigest()[:12]
for n, q, aq in [('kx0', 78, 84), ('obj', 78, 84), ('soberano', 78, 86), ('titulo', 80, 90), ('larva', 78, 84), ('longa', 78, 84), ('eco', 78, 84), ('larvamae', 78, 84)]:
    f = B + n + '.webp'
    if feito.get(n) == h(f): continue
    a = os.path.getsize(f); im = Image.open(f); im.load(); im.save(f + '~', 'WEBP', quality=q, method=6, alpha_quality=aq); os.replace(f + '~', f); feito[n] = h(f); print(n, a // 1024, '->', os.path.getsize(f) // 1024, 'KB')
json.dump(feito, open(M, 'w'), indent=0)
for n in ('cinzel', 'alegreya'):
    shutil.copy(f'{AQ}/letras/{n}.woff2', B + n + '.woff2')
# kx1 e as letras .ttf ficam na pasta só para quem ainda está com a página velha aberta; o jogo novo não baixa nenhuma das duas
