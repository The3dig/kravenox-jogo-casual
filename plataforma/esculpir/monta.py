# Junta os quadros de uma pasta numa folha só (.webp + .json).  python3 monta.py PASTA SAIDA [ey=0.12] [ex=0.5]     ey/ex = onde fica o pé na célula (de baixo para cima)
import sys, glob, json, os, collections; from PIL import Image
P, S = sys.argv[1], sys.argv[2]; K = dict(a.split('=') for a in sys.argv[3:]); ex, ey = float(K.get('ex', .5)), float(K.get('ey', .12)); Q = collections.OrderedDict()
for f in sorted(glob.glob(P + '/*.png')): n, k = os.path.basename(f)[:-4].rsplit('-', 1); Q.setdefault(n, []).append(f)
L = []
for n, fs in Q.items():
    for k, f in enumerate(fs):
        a = Image.open(f).convert('RGBA'); a = a.resize((a.width * int(K.get('amplia', 1)), a.height * int(K.get('amplia', 1))), 1) if 'amplia' in K else a; b = a.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox() or (0, 0, 2, 2); b = (max(0, b[0] - 2), max(0, b[1] - 2), min(a.width, b[2] + 2), min(a.height, b[3] + 2)); L.append((n, k, a.crop(b), b, a.size))
W = int(K.get('larg', 2048)); L2 = sorted(L, key=lambda t: -t[2].height); x = y = h = 0; pos = {}
for n, k, im, b, t in L2:
    if x + im.width + 2 > W: x, y, h = 0, y + h + 2, 0
    pos[n, k] = (x, y); x += im.width + 2; h = max(h, im.height)
A = Image.new('RGBA', (W, y + h)); J = {}
for n, k, im, b, (cw, ch) in L: px, py = pos[n, k]; A.paste(im, (px, py)); fx, fy = cw * ex, ch * (1 - ey); J.setdefault(n, []).append([px, py, im.width, im.height, round((fx - b[0]) / im.width, 4), round(1 - (fy - b[1]) / im.height, 4)])
A.save(S + '.webp', quality=int(K.get('q', 86)), method=5, alpha_quality=92); json.dump(dict(q=J, **(dict(e=float(K['esc'])) if 'esc' in K else {})), open(S + '.json', 'w'), separators=(',', ':')); print(os.path.basename(S), A.size, len(L), 'quadros', os.path.getsize(S + '.webp') // 1024, 'KB')
