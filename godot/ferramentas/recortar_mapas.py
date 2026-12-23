"""Ilustrações dos mundos no mapa e nas Crônicas (assets/mundos/mundo-NN.png, 960 x 400).
Recorta a faixa mais marcante de cada pintura. Os mundos 1, 2 e 8 continuam com
as pinturas conceituais oficiais. As anteriores (pixel art) estão em
versoes-antigas/mapas-2026-12/. Uso: python3 recortar_mapas.py"""
import os
from PIL import Image, ImageEnhance, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); ORIG = os.path.join(AQUI, '../../pedidos-de-arte/originais'); FUNDOS = os.path.join(AQUI, '../assets/fundos'); SAIDA = os.path.join(AQUI, '../assets/mundos')
# mundo: (altura do corte de 0 a 1, luz)
CORTE = {3: (.115, 1.12), 4: (.062, 1.05), 5: (.005, 1.10), 6: (.10, 1.0), 7: (.045, .80), 9: (.545, 1.35), 10: (.045, 1.12), 11: (.10, 1.0), 12: (.245, 1.05), 13: (.140, 1.0), 14: (.50, 1.0), 15: (.42, 1.0), 16: (.10, 1.12), 17: (.50, .86), 18: (.115, 1.0), 19: (.33, .84)}
for w, (y, luz) in CORTE.items():
    f = os.path.join(FUNDOS, 'mundo-%02d.jpg' % w) if w in (10, 13) else os.path.join(ORIG, 'mundo-%02d-gemini.jpg' % w)
    im = Image.open(f).convert('RGB'); h = int(im.width * 400 / 960); t = int(im.height * y); im = im.crop((0, t, im.width, t + h)).resize((960, 400), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 55, 2)); im = ImageEnhance.Brightness(im).enhance(luz); im.save(os.path.join(SAIDA, 'mundo-%02d.png' % w), optimize=True)
# as conceituais oficiais eram escuras demais para o cartão: só um pouco mais de luz
for w, luz in {1: 1.45, 2: 1.12, 8: 1.9}.items():
    im = Image.open(os.path.join(AQUI, '../../versoes-antigas/mapas-2026-12/mundo-%02d.png' % w)).convert('RGB'); ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(luz)).enhance(1.08).save(os.path.join(SAIDA, 'mundo-%02d.png' % w), optimize=True)
print(len(CORTE) + 3, 'ilustrações')
