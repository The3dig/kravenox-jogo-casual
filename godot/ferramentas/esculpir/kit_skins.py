# Copia para o kit do MMO tudo o que a loja tem de visual, já leve e com as medidas, para nenhuma conversa desenhar de novo.
#   python3 kit_skins.py /caminho/kravenox-jogar/kit-kravenox/skins
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
S = sys.argv[1]; G = os.path.dirname(os.path.abspath(__file__)) + '/../../'; t = open(G + 'scripts/jogo.gd').read(); i = t.index('const LOJA_ITENS'); L = t[i:t.index('\n]', i)].split('\n'); en = json.load(open(G + 'dados/en.json')); med = json.load(open(G + 'dados/enfeites.json')); U = 28 / 100
g = lambda l, k: (re.search('"%s": "([^"]*)"' % k, l) or [0, ''])[1]
def poe(origem, destino, q=90):
    os.makedirs(os.path.dirname(S + '/' + destino), exist_ok=True); a = Image.open(G + origem).convert('RGBA'); a.save(S + '/' + destino, quality=q, method=6, alpha_quality=95); return a
sai, cartas = {'skins': {}, 'mascotes': {}, 'caminhos': {}, 'trajes': {}}, []
for l in L:
    d, id_ = g(l, 'tipo'), g(l, 'id'); base = {'nome': g(l, 'nome'), 'nome_en': en.get(g(l, 'nome'), g(l, 'nome')), 'o_que_e': g(l, 'desc')}
    if d == 'skin':
        s = g(l, 'skin'); a = poe('assets/skins/%s/kravenox.png' % s, 'figuras/%s.webp' % s); b = poe('assets/skins/%s/anda.png' % s, 'passos/%s.webp' % s, 88); x, y, w, h = med['skins'][s]['anda']; lq = b.width // 9
        sai['skins'][s] = dict(base, figura={'largura': a.width, 'altura': a.height, 'pe': [a.width // 2, a.height]}, passos={'quadros': 9, 'largura': lq, 'altura': b.height, 'pe': [round(-x * U), round(-y * U)]}); cartas.append((base['nome'], a))
    elif d == 'traje': n = '%s-%s' % (g(l, 'quem'), g(l, 'traje')); a = poe('assets/trajes/%s.png' % n, 'trajes/%s.webp' % n); x, y, w, h = med['trajes'][n]; k = a.width / w; sai['trajes'][n] = dict(base, quem=g(l, 'quem'), largura=a.width, altura=a.height, pe=[round(-x * k), round(-y * k)])
    elif d == 'mascote': n = id_[8:]; a = poe('assets/mascotes/%s.png' % n, 'mascotes/%s.webp' % n); sai['mascotes'][n] = dict(base, largura=a.width, altura=a.height)
    elif d == 'caminho': n = id_[8:]; num = re.search(r'"%s": \[(\d+)' % id_, t)[1]; a = poe('assets/lajes/mundo-%s.png' % num, 'caminhos/%s.webp' % n); sai['caminhos'][n] = dict(base, largura=a.width, altura=a.height)
json.dump(sai, open(S + '/medidas.json', 'w'), ensure_ascii=False, indent=1)
C, W, H = 7, 230, 312; o = Image.new('RGB', (C * W, -(-len(cartas) // C) * H), '#140f1c'); d = ImageDraw.Draw(o); f = ImageFont.truetype(G + 'fontes/alegreya-sans-bold.ttf', 17)
for k, (n, a) in enumerate(cartas): r = min(214 / a.width, 262 / a.height); b = a.resize((round(a.width * r), round(a.height * r)), Image.LANCZOS); x, y = (k % C) * W, (k // C) * H; o.paste(b, (x + (W - b.width) // 2, y + 270 - b.height), b); d.text((x + W / 2, y + 290), n.replace('Kravenox, ', '').replace('Kravenox ', ''), font=f, fill='#e8c888', anchor='mm')
o.save(S + '/folha.jpg', quality=90); print({k: len(v) for k, v in sai.items()}, o.size, sum(os.path.getsize(os.path.join(p, x)) for p, _, q in os.walk(S) for x in q) // 1024, 'KB')
