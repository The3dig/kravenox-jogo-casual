# A folha da evolução, no jeito da folha original do Rone ("14. Evolução visual por níveis").
# python3 folha_formas.py PASTA_DAS_MONTADAS SAIDA.jpg
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P, O = sys.argv[1:3]; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); fc = lambda t: ImageFont.truetype(G + 'fontes/cinzel.ttf', t); fa = lambda t: ImageFont.truetype(G + 'fontes/alegreya-sans-bold.ttf', t)
F = [(1, 'Despertar Frágil'), (3, 'Essência Retornando'), (6, 'Espinhos Aflorados'), (10, 'Sede de Poder'), (15, 'Corrupção Crescente'), (21, 'Vontade do Abismo'), (28, 'Forma Corrompida'), (36, 'Asas do Cisma'), (46, 'Poder Terrível'), (58, 'Soberano do Reino Quebrado')]
COR = [(180, 40, 40), (255, 60, 30), (255, 84, 28), (255, 60, 34), (255, 44, 74), (250, 50, 150), (190, 70, 255), (120, 110, 255), (255, 112, 34), (255, 176, 60)]
W, H = 2400, 1500; y, x = np.mgrid[0:H, 0:W]; b = np.zeros((H, W, 3), np.float32) + np.array((13, 9, 17)); b += np.exp(-((x - W / 2) / 1500) ** 2 - ((y - 640) / 760) ** 2)[..., None] * np.array((26, 8, 20)); b += np.random.default_rng(3).normal(0, 1.2, (H, W, 1)); im = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
d.text((W / 2, 128), 'KRAVENOX', font=fc(96), fill=(226, 74, 50), anchor='mm', stroke_width=3, stroke_fill=(30, 6, 8)); d.text((W / 2, 208), 'EVOLUÇÃO VISUAL POR NÍVEIS', font=fc(38), fill=(228, 186, 116), anchor='mm')
for q in ((40, 40, W - 40, H - 40), (50, 50, W - 50, H - 50)): d.rectangle(q, outline=(110, 60, 40), width=2)
# em cima as cinco primeiras; embaixo as cinco com mais lâminas, maiores
for lin, (ids, cy, lw) in enumerate((((0, 1, 2, 3, 4), 726, 440), ((5, 6, 7, 8, 9), 1392, 462))):
    for k, f in enumerate(ids):
        cx = 60 + (W - 120) * (k + .5) / 5; m = Image.open(f'{P}/forma-{f + 1}.png'); e = lw / 1000 * (1.22 if lin == 0 else 1.0); m = m.resize((int(1000 * e), int(900 * e)), Image.LANCZOS); luz = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(luz)
        g = Image.new('L', (1000, 920), 0); ImageDraw.Draw(g).ellipse((310, 290, 690, 630), fill=74 + 7 * f); g = g.filter(ImageFilter.GaussianBlur(62)); im.paste(Image.new('RGBA', g.size, COR[f] + (255,)), (int(cx - 500), int(cy - 670)), g)
        s = Image.new('L', (360, 60), 0); ImageDraw.Draw(s).ellipse((40, 16, 320, 44), fill=190); s = s.filter(ImageFilter.GaussianBlur(9)); im.paste(Image.new('RGBA', s.size, (0, 0, 0, 255)), (int(cx - 180), int(cy - 78)), s)
        im.alpha_composite(m, (int(cx - m.width / 2), int(cy - 50 - m.height * .9667))); d = ImageDraw.Draw(im)
        n = F[f][1]; d.text((cx, cy - 14), n, font=fa(33 if len(n) < 22 else 29), fill=(246, 238, 232), anchor='mm', stroke_width=3, stroke_fill=(10, 6, 12)); d.text((cx, cy + 25), 'nível %d' % F[f][0], font=fa(26), fill=tuple(int(c * .55 + 255 * .45) for c in COR[f]), anchor='mm', stroke_width=2, stroke_fill=(10, 6, 12))
im.convert('RGB').save(O, quality=93); print(im.size, os.path.getsize(O) // 1024, 'KB')
