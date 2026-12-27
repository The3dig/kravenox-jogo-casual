# Põe uma fase de 2 a 16 dentro do build: os pedaços esculpidos, os fundos, os objetos da cor dela, os bonecos que aparecem e as músicas.   python3 monta_fase.py N [PEDACOS FUNDOS OBJETOS FIGURAS]
import sys, os, json, glob, re, subprocess, shutil, numpy as np; from PIL import Image, ImageOps, ImageFilter
N = int(sys.argv[1]); PED, FUN, OBJ, FIG = (sys.argv[2:] + [None] * 4)[:4]; PED, FUN, OBJ, FIG = PED or f'/tmp/f{N}', FUN or f'/tmp/fundos/{N}', OBJ or f'/tmp/obj{N}', FIG or '/tmp/fig'
AQ = os.path.dirname(os.path.abspath(__file__)); B = AQ + '/build'; ARTE = AQ + '/../godot/assets/'; MUS = os.environ.get('MUS', '/home/claude/the3dig/kravenox-jogar/rpg/music'); PY = sys.executable; D = f'{B}/fases/{N}'; os.makedirs(D, exist_ok=True); novo = lambda de, para: not os.path.exists(para) or os.path.getmtime(para) < max(os.path.getmtime(f) for f in ([de] if isinstance(de, str) else de))
# ---- pedaços
ped = []
for f in sorted(glob.glob(PED + '/*_*.png')):
    x, z = map(int, os.path.basename(f)[:-4].split('_')); s = f'{D}/{x}_{z}.webp'
    if novo(f, s):
        im = Image.open(f).convert('RGBA')
        if im.getchannel('A').getextrema()[1] < 8: continue
        im.save(s, quality=82, method=5, alpha_quality=86)
    ped.append([x, z])
d = json.load(open(f'{AQ}/fases/{N}.json')); d['pedacos'] = ped; d.pop('decor', None); json.dump(d, open(f'{B}/fases/{N}.json', 'w'), ensure_ascii=False, separators=(',', ':')); shutil.copy(f'{AQ}/fases/{N}.txt', f'{B}/fases/{N}.txt')
def luas(w):      # as duas luas do novo Reino, com o clarão em volta
    from PIL import ImageDraw
    g = Image.new('RGB', w.size); d = ImageDraw.Draw(g)
    for x, y, r, c in ((600, 210, 74, (226, 222, 255)), (820, 330, 40, (255, 206, 236))): d.ellipse((x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5), fill=tuple(v // 2 for v in c))
    g = g.filter(ImageFilter.GaussianBlur(46)); a = np.clip(np.asarray(w).astype(np.float32) + np.asarray(g).astype(np.float32) * .9, 0, 255); f = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(f, 'RGBA')
    m = Image.new('L', (w.width * 2, w.height * 2)); o = Image.new('RGB', m.size); dm, do = ImageDraw.Draw(m), ImageDraw.Draw(o); rs = np.random.RandomState(5)
    for x, y, r, c in ((600, 210, 74, (226, 222, 255)), (820, 330, 40, (255, 206, 236))):
        X, Y, R = x * 2, y * 2, r * 2; dm.ellipse((X - R, Y - R, X + R, Y + R), fill=255); do.ellipse((X - R, Y - R, X + R, Y + R), fill=c)
        for _ in range(16): t, q, k = rs.uniform(0, 6.28), rs.uniform(0, .8) * R, rs.uniform(.06, .2) * R; do.ellipse((X + np.cos(t) * q - k, Y + np.sin(t) * q - k, X + np.cos(t) * q + k, Y + np.sin(t) * q + k), fill=tuple(int(v * .86) for v in c))
        do.ellipse((X - R * 2.5, Y - R * 1.25, X - R * .25, Y + R * 1.25), fill=None, outline=None)
    o = o.filter(ImageFilter.GaussianBlur(3)).resize(w.size, 1); m = m.resize(w.size, 1); f.paste(o, (0, 0), m); w.paste(f, (0, 0))
# ---- o fundo de longe: pintura do Quadros (qual, de onde a onde, cor do ar, quanto da cor dela fica, clareza), espelhada para emendar
LONGE = {17: (19, 0, 1100, (104, 104, 214), .46, 1.0), 2: (4, 0, 900, (70, 84, 150), .10, .62), 3: (2, 120, 1080, (70, 130, 110), .55, .80), 4: (9, 60, 1100, (130, 100, 150), .55, .85), 5: (11, 60, 1100, (70, 100, 190), .75, .85), 6: (8, 0, 900, (150, 165, 185), .35, 1.0), 7: (3, 0, 1000, (50, 130, 150), .45, .90), 8: (20, 0, 900, (255, 220, 170), .55, .95), 9: (4, 0, 900, (200, 120, 90), .80, .85), 10: (24, 60, 1100, (190, 60, 70), .35, .75), 11: (5, 0, 900, (130, 160, 220), .45, 1.05), 12: (21, 0, 900, (80, 110, 210), .60, .85), 13: (23, 0, 1000, (170, 160, 220), .25, .80), 14: (22, 100, 1050, (240, 200, 130), .80, .72), 15: (13, 0, 1000, (120, 20, 60), .85, .90), 16: (10, 100, 1100, (150, 80, 130), .80, .80)}
q, y0, y1, cor, fica, claro = LONGE[N]; im = Image.open(f'{ARTE}fundos/mundo-{q:02d}.jpg').convert('RGB').crop((0, y0, 960, y1)); a = np.asarray(im).astype(np.float32); l = a.mean(2, keepdims=True); t = np.array(cor, np.float32) / (sum(cor) / 3); a = (a * fica + l * t * (1 - fica)) * claro; a = np.clip(a, 0, 255).astype('uint8'); im = Image.fromarray(a); w = Image.new('RGB', (1920, im.height)); w.paste(im, (0, 0)); w.paste(ImageOps.mirror(im), (960, 0)); N == 17 and luas(w); w.save(f'{D}/fundo-a.webp', quality=78, method=5)
b = np.asarray(Image.open(FUN + '/b.png').convert('RGBA')).astype(np.float32); ar = np.array(cor, np.float32) * claro * .30; b[..., :3] = b[..., :3] * .60 + ar * .55; Image.fromarray(np.clip(b, 0, 255).astype('uint8'), 'RGBA').save(f'{D}/fundo-b.webp', quality=80, method=5, alpha_quality=85); shutil.copy(f'{B}/fases/1/frente.webp', f'{D}/frente.webp')
# ---- objetos e bonecos
def folha(n, pasta, *k): fs = glob.glob(pasta + '/*.png'); s = f'{B}/arte/{n}.webp'; novo(fs, s) and subprocess.run([PY, AQ + '/esculpir/monta.py', pasta, f'{B}/arte/{n}', *k], check=True)
folha(f'obj{N}', OBJ, 'ey=.38', 'ex=.5'); T = open(AQ + '/jogo/textos.js').read(); F = T.split(f'FASES[{N}] = {{')[1].split('\n};')[0] if f'FASES[{N}] = {{' in T else T.split(f'\n  {N}: {{')[1].split('\n  }')[0]; L = re.findall(r"'(\w+)'", re.search(r'folhas: \[(.*?)\]', F)[1]); GRANDE = {'gigante', 'raiznegra', 'devorador'}
for n in L:
    p = f'{FIG}/{n}'
    if os.path.exists(p + '/_ficha.json'): f = json.load(open(p + '/_ficha.json')); folha(n, p, f"ex={f['ex']}", f"ey={f['ey']}", f"esc={f['esc']}", 'q=84')
if 'vultos' in L:      # uma folha só com os poucos quadros de quem volta como sombra na última luta: as folhas inteiras deles pesariam 58 MB na memória do celular
    QV = [('semrosto', 'golpe', [1], 'semrosto'), ('guardiao', 'estoca', [2], 'guardiao'), ('kfuturo', 'corre', [3], 'kfuturo'), ('caos', 'golpe', [1], 'caos'), ('kfuturo', 'parado', range(6), 'parado')]; R = []; e = 0
    for f, q, ks, nome in QV: d = json.load(open(f'{B}/arte/{f}.json')); im = Image.open(f'{B}/arte/{f}.webp').convert('RGBA'); e = e or d['e']; assert d['e'] == e; R += [(nome, im.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), c[4:]) for c in (d['q'][q][k] for k in ks)]
    x = y = hl = 0; W = 1024; P = []
    for nome, im, o in R:
        if x + im.width > W: x = 0; y += hl + 4; hl = 0
        P.append((nome, im, o, x, y)); x += im.width + 4; hl = max(hl, im.height)
    FV = Image.new('RGBA', (W, y + hl)); Q = {}
    for nome, im, o, x, y in P: FV.paste(im, (x, y)); Q.setdefault(nome, []).append([x, y, im.width, im.height, *o])
    FV.save(f'{B}/arte/vultos.webp', quality=84, method=5, alpha_quality=88); json.dump({'e': e, 'q': Q}, open(f'{B}/arte/vultos.json', 'w')); print('vultos', FV.size)
for i in range(2, 10):
    if os.path.isdir(f'{FIG}/kx{i}') and len(glob.glob(f'{FIG}/kx{i}/*.png')) >= 60 and int(re.search(r'forma: (\d)', F)[1]) >= i: folha(f'kx{i}', f'{FIG}/kx{i}', 'ey=.1223', 'ex=.5')
# ---- retratos de quem fala e dos aliados
U = lambda im, n: im.save(f'{B}/arte/ui/{n}.webp', quality=86, method=5, alpha_quality=90); KIT = '/home/claude/the3dig/kit/kit-kravenox'
def rosto(n):
    s = f'{B}/arte/ui/f_{n}.webp'
    if os.path.exists(s): return
    im = Image.open(f'{ARTE}cenas/{n}.png').convert('RGBA'); im = im.crop(im.getbbox()); w, h = im.size; q = min(w, h * .46); im = im.crop((int(w / 2 - q / 2), 0, int(w / 2 + q / 2), int(q))).resize((150, 150), 1); U(im, 'f_' + n)
for n in set(re.findall(r"'f_(\w+)'", open(AQ + '/jogo/ui.js').read())):
    if os.path.exists(f'{ARTE}cenas/{n}.png'): rosto(n)
    elif os.path.isdir(f'{KIT}/herois/{n}'):      # os irmãos, a Mãe e a Seraphyne: a frente do kit
        im = Image.open(sorted(glob.glob(f'{KIT}/herois/{n}/01*/frente.png'))[0]).convert('RGBA'); im = im.crop(im.getbbox()); w, h = im.size; q = int(h * (.52 if n == 'thornox' else .40)); cx = int(w * (.5 if n in ('thornox', 'seraphyne') else .45)); im = im.crop((cx - q // 2, 0, cx + q - q // 2, q)).resize((150, 150), 1); U(im, 'f_' + n); U(im, 'a_' + n)
    elif os.path.exists(f'/tmp/ret/{n}.png'): im = Image.open(f'/tmp/ret/{n}.png').convert('RGBA'); U(im.resize((150, 150), 1), 'f_' + n)
if os.path.exists(f'{B}/arte/ui/f_lira.webp'): shutil.copy(f'{B}/arte/ui/f_lira.webp', f'{B}/arte/ui/a_lira.webp')
for m in {m for k in re.findall(r"musica(?:Chefe)?: '(\w+)'", F) for m in [k]}:
    s = f'{B}/som/mus-{m}.mp3'
    if not os.path.exists(s): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{MUS}/{m}.m4a', '-vn', '-ac', '2', '-b:a', '96k', s], check=True)
for f in glob.glob(AQ + '/jogo/*'): shutil.copy(f, B)
for f in glob.glob(AQ + '/icones/*.webp'): shutil.copy(f, B + '/arte/ui/')
if 'tudo' not in sys.argv: s = open(B + '/textos.js').read(); s = re.sub(r'const FEITAS = \d+', f'const FEITAS = {int(os.environ.get("FEITAS", N))}', s); open(B + '/textos.js', 'w').write(s)
print(f'fase {N}:', len(ped), 'pedaços ·', round(sum(os.path.getsize(q) for q in glob.glob(D + '/*')) / 1048576, 1), 'MB da fase · build', round(sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(B) for f in fs) / 1048576, 1), 'MB')
import subprocess as _s; _s.run([PY, AQ + '/aperta.py'], check=True)
