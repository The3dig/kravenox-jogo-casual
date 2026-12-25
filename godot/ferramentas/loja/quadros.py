# Monta a tira das Crônicas e os cartazes da lista de mundos com as fotos de quadros.gd.
#   python3 ferramentas/loja/quadros.py PASTA [PASTA2 ...]                      -> assets/cronicas/quadros.jpg (8 por linha, 168 x 112)
#   python3 ferramentas/loja/quadros.py --cartazes=5,7,... PASTA                -> assets/mundos/cartaz-NN.jpg (880 x 300), um capítulo por mundo
#   python3 ferramentas/loja/quadros.py --paisagens                             -> assets/mundos/mundo-NN.png (480 x 200): só a pintura, sem ninguém
import json, os, sys
from PIL import Image, ImageEnhance, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); G = AQ + '/../../assets/'; pastas = [a for a in sys.argv[1:] if not a.startswith('--')]; op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
fotos, medida = {}, {}
for p in pastas:
    medida.update(json.load(open(p + '/medida.json')))
    fotos.update({int(f[:2]): p + '/' + f for f in os.listdir(p) if f.endswith('.jpg') and f[:2].isdigit()})
def pedaco(c, alt, sobe):      # uma faixa da largura toda; sobe = quanto acima da cabeça do Kravenox ela começa (em alturas de figura)
    im = Image.open(fotos[c]).convert('RGB'); e = im.size[0] / 480; chao, alto = medida[str(c)][:2]; y = max(0, chao - alto * sobe); return im.crop((0, int(y * e), im.size[0], int((y + alt) * e)))
SOBE = {2: 1.02, 9: .97, 15: 1.05, 17: .90}      # onde a faixa começa, para o rosto de quem aparece caber
if 'cartazes' in op:
    for w, c in enumerate([int(x) for x in op['cartazes'].split(',')], 1):
        a = pedaco(c, 480 * 300 / 880, SOBE.get(w, .93)).resize((880, 300), Image.LANCZOS); ImageEnhance.Contrast(a).enhance(1.05).save(G + 'mundos/cartaz-%02d.jpg' % w, quality=90); print(w, c, os.path.getsize(G + 'mundos/cartaz-%02d.jpg' % w) // 1024, 'KB')
elif 'paisagens' in op:
    FOCO = {1: .20, 2: .22, 3: .12, 4: .16, 5: .06, 6: .24, 7: .16, 8: .10, 9: .30, 10: .30, 11: .14, 12: .24, 13: .10, 14: .60, 15: .52, 16: .34, 17: .40, 18: .16, 19: .42}
    for w in range(1, 20):
        f = G + 'fundos/mundo-%02d.jpg' % w; im = Image.open(f if os.path.exists(f) else G + 'arte/cratera.png').convert('RGB'); L, H = im.size; h = L * 200 / 480; y = (H - h) * FOCO[w]; im.crop((0, int(y), L, int(y + h))).resize((480, 200), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 40, 2)).save(G + 'mundos/mundo-%02d.png' % w, optimize=True)
    print('19 paisagens')
else:
    os.makedirs(G + 'cronicas', exist_ok=True); s = Image.new('RGB', (8 * 168, 10 * 112), (14, 9, 20))
    for c in range(1, 77): s.paste(pedaco(c, 320, 1.02).resize((168, 112), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.7, 60, 2)), (((c - 1) % 8) * 168, (c - 1) // 8 * 112))
    s.save(G + 'cronicas/quadros.jpg', quality=88); print('quadros', os.path.getsize(G + 'cronicas/quadros.jpg') // 1024, 'KB')
