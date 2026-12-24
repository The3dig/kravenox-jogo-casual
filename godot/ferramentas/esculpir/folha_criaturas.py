# A folha com todas as criaturas na mesma escala, ao lado do Kravenox.
# 1) node ver3d/desfile.js RECORTES 130 coisa=PASTA/coisa.glb@-22 ...   2) python3 folha_criaturas.py RECORTES SAIDA.jpg
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P, O = sys.argv[1:3]; G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); fc = lambda t: ImageFont.truetype(G + 'fontes/cinzel.ttf', t); fa = lambda t: ImageFont.truetype(G + 'fontes/alegreya-sans-bold.ttf', t)
FILAS = [[('gigante', 'O Gigante do Vazio'), ('gigante-punho', 'O punho'), ('reivazio', 'O Rei do Vazio'), ('semrosto', 'Sentinela sem Rosto')],
         [('primeiro', 'O Primeiro Irmão'), ('caos', 'Caos'), ('devorador', 'O Primeiro Devorador')],
         [('coisa', 'A Coisa que Dormia'), ('larvamae', 'Larva-Mãe'), ('kravenox', 'Kravenox')],
         [('larva', 'Larva da Essência'), ('esfera', 'Sentinela Esférica'), ('verme', 'Verme de Dentes'), ('sentinela', 'Sentinela do Vazio'), ('raiz', 'Raiz Rastejante'), ('eco', 'Eco Faminto'), ('fragmento', 'Fragmento Errante'), ('soldado', 'Soldado de Pedra'), ('servo', 'Servo do Primeiro')]]
W = 2400; MARGEM = 110; chao = json.load(open(P + '/chao.json')); im = {n: Image.open(f'{P}/{n}.png').convert('RGBA') for f in FILAS for n, _ in f}
cx = {n: m.getbbox() for n, m in im.items()}; larg = lambda n: cx[n][2] - cx[n][0]; e = min(1.0, min((W - 2 * MARGEM - 40 * (len(f) - 1)) / sum(larg(n) for n, _ in f) for f in FILAS))
alto = [max(chao[n] - cx[n][1] for n, _ in f) * e for f in FILAS]; H = int(250 + sum(alto) + 150 * len(FILAS)); y, x = np.mgrid[0:H, 0:W]; b = np.zeros((H, W, 3), np.float32) + np.array((13, 9, 17)); b += np.exp(-((x - W / 2) / 1500) ** 2 - ((y - H * .45) / (H * .55)) ** 2)[..., None] * np.array((22, 9, 30)); b += np.random.default_rng(3).normal(0, 1.2, (H, W, 1)); q = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(q)
for c in ((40, 40, W - 40, H - 40), (50, 50, W - 50, H - 50)): d.rectangle(c, outline=(96, 66, 120), width=2)
d.text((W / 2, 124), 'CHEFES E MONSTROS', font=fc(82), fill=(196, 150, 255), anchor='mm', stroke_width=3, stroke_fill=(16, 6, 26)); d.text((W / 2, 196), 'todos na mesma escala do Kravenox', font=fa(34), fill=(214, 190, 150), anchor='mm')
base = 250
for f, a in zip(FILAS, alto):
    base += a; lt = 32      # cada um ocupa a largura da figura ou do nome, a que for maior; a letra diminui se a fila não couber
    while True:
        caixa = [max(larg(n) * e, fa(lt).getlength(nome) + 10) for n, nome in f]
        if sum(caixa) + 26 * len(f) <= W - 2 * MARGEM + 40 or lt <= 24: break
        lt -= 1
    vao = (W - 2 * MARGEM + 40 - sum(caixa)) / len(f); px = MARGEM - 20
    for (n, nome), cxa in zip(f, caixa):
        m = im[n].crop(cx[n]); w, h = int(m.width * e), int(m.height * e); m = m.resize((w, h), Image.LANCZOS); meio = px + vao / 2 + cxa / 2; topo = base - (chao[n] - cx[n][1]) * e
        s = Image.new('L', (w + 160, 120), 0); ImageDraw.Draw(s).ellipse((80 + w * .08, 40, 80 + w * .92, 80), fill=200); s = s.filter(ImageFilter.GaussianBlur(16)); q.paste(Image.new('RGBA', s.size, (0, 0, 0, 255)), (int(meio - s.width / 2), int(base - 62)), s)
        q.alpha_composite(m, (int(meio - w / 2), int(topo))); d = ImageDraw.Draw(q); d.text((meio, base + 52), nome, font=fa(lt), fill=(246, 238, 232) if n != 'kravenox' else (255, 120, 96), anchor='mm', stroke_width=3, stroke_fill=(10, 6, 12)); px += cxa + vao
    base += 150
q.convert('RGB').save(O, quality=92); print(q.size, 'escala', round(e, 3), os.path.getsize(O) // 1024, 'KB')
