# Leva o jogo montado (build/) para a pasta que vai ao ar: marca a versão, faz a lista do que cada aparelho guarda e tira o que não existe mais.
#   python3 publica.py BUILD DESTINO [versao]
import sys, os, re, hashlib, json, shutil      # o ?v= nos códigos evita misturar arquivo velho guardado com novo na hora da troca
B, D = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/'); assert D.endswith('/plataforma'), D
L = sorted(os.path.relpath(os.path.join(r, f), B) for r, _, fs in os.walk(B) for f in fs); FORA = {'sw.js', 'version.json'}; COD = [f for f in L if '/' not in f and f.endswith(('.js', '.html', '.webmanifest')) and f not in FORA]; ART = [f for f in L if f not in COD and f not in FORA]
h = {f: hashlib.sha1(open(f'{B}/{f}', 'rb').read()).hexdigest()[:8] for f in L if f not in FORA}; base = open(B + '/sw.js').read(); V = hashlib.sha1((json.dumps(h, sort_keys=True) + base).encode()).hexdigest()[:8]
os.makedirs(D, exist_ok=True)
for r, ds, fs in os.walk(D):
    if '.git' in r: continue
    for f in fs:
        q = os.path.relpath(os.path.join(r, f), D)
        if q not in h and q not in FORA: os.remove(os.path.join(r, f)); print('saiu', q)
for f in h:
    if f in COD: t = open(f'{B}/{f}', encoding='utf8').read().replace('VERSAO_AQUI', V); t = re.sub(r'<script src="(\w+\.js)"', rf'<script src="\1?v={V}"', t) if f == 'index.html' else t; os.makedirs(os.path.dirname(f'{D}/{f}'), exist_ok=True); open(f'{D}/{f}', 'w', encoding='utf8').write(t)
    else: os.makedirs(os.path.dirname(f'{D}/{f}'), exist_ok=True); shutil.copy(f'{B}/{f}', f'{D}/{f}')
open(D + '/sw.js', 'w').write(base.replace('VERSAO_AQUI', V).replace('/*CODIGO_AQUI*/', ', '.join(f"'{f}'" for f in COD)).replace('/*ARTE_AQUI*/', ', '.join(f"'{f}': '{h[f]}'" for f in ART))); json.dump({'v': V}, open(D + '/version.json', 'w'))
print('versão', V, len(COD), 'de código', len(ART), 'de arte', round(sum(os.path.getsize(f'{D}/{f}') for f in h) / 1048576, 1), 'MB')
