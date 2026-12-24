# As partículas do clima de cada mundo: uma faixa de 12 desenhos brancos de 64 pontos, que o jogo tinge.
#   python3 clima.py  ->  godot/assets/lajes/clima.png
# 0 luz mole · 1 fagulha · 2 floco · 3 folha · 4 página · 5 pétala · 6 estrela · 7 borboleta · 8 runa · 9 caco · 10 risco · 11 runa do quadro vazio
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 256; T = 64; q = Image.new('RGBA', (12 * T, T)); L = []
def novo(): m = Image.new('L', (S, S), 0); return m, ImageDraw.Draw(m)
def poe(m, i, borra=0, tom=None):
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(borra)) if borra else m).astype(np.float32) / 255; t = np.ones_like(a) if tom is None else np.asarray(tom).astype(np.float32) / 255; im = Image.fromarray((np.dstack([t, t, t, a]) * 255).clip(0, 255).astype(np.uint8), 'RGBA').resize((T, T), Image.LANCZOS); q.paste(im, (i * T, 0))
y, x = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(x - 128, y - 128) / 128
poe(Image.fromarray((np.clip(1 - r, 0, 1) ** 2.2 * 255).astype(np.uint8)), 0)
r1 = np.hypot((x - 128) / 34, (y - 128) / 96); poe(Image.fromarray(((np.clip(1 - r1, 0, 1) ** .7 + .55 * np.clip(1 - r, 0, 1) ** 3).clip(0, 1) * 255).astype(np.uint8)), 1)
m, d = novo()
for k in range(6):
    a = k * np.pi / 3; c, s = np.cos(a), np.sin(a); d.line([(128, 128), (128 + c * 112, 128 + s * 112)], fill=255, width=13)
    for t in (.52, .80):
        for g in (-.9, .9): p = (128 + c * 112 * t, 128 + s * 112 * t); d.line([p, (p[0] + np.cos(a + g) * 34, p[1] + np.sin(a + g) * 34)], fill=255, width=10)
poe(m, 2, 3)
m, d = novo(); t = np.linspace(0, np.pi, 30); d.polygon([(20 + 216 * u / np.pi, 128 - 62 * np.sin(u) ** .8) for u in t] + [(236 - 216 * u / np.pi, 128 + 62 * np.sin(u) ** .8) for u in t], fill=255); tom, e = novo(); e.rectangle((0, 0, S, S), fill=235); e.rectangle((0, 128, S, S), fill=165); e.line([(20, 128), (236, 128)], fill=255, width=9); poe(m, 3, 1, tom)
m, d = novo(); d.polygon([(44, 40), (196, 22), (214, 206), (70, 232)], fill=255); tom, e = novo(); e.rectangle((0, 0, S, S), fill=245); [e.line([(66 + i * 2, 70 + i * 27), (180 + i * 2, 56 + i * 27)], fill=120, width=8) for i in range(6)]; poe(m, 4, 1, tom)
m, d = novo(); d.polygon([(128, 14), (196, 92), (190, 178), (128, 242), (66, 178), (60, 92)], fill=255); tom = Image.fromarray((255 - 90 * np.clip((y - 40) / 200, 0, 1)).astype(np.uint8)); poe(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 128 else 0), 5, 2, tom)
m, d = novo(); d.polygon([p for k in range(4) for p in ((128 + 120 * np.cos(k * np.pi / 2), 128 + 120 * np.sin(k * np.pi / 2)), (128 + 22 * np.cos(k * np.pi / 2 + np.pi / 4), 128 + 22 * np.sin(k * np.pi / 2 + np.pi / 4)))], fill=255); poe(Image.fromarray(np.maximum(np.asarray(m), (np.clip(1 - r * 1.3, 0, 1) ** 2 * 200)).astype(np.uint8)), 6, 2)
m, d = novo(); [d.ellipse(b, fill=255) for b in ((14, 40, 122, 136), (134, 40, 242, 136), (38, 118, 120, 206), (136, 118, 218, 206))]; tom, e = novo(); e.rectangle((0, 0, S, S), fill=235); [e.ellipse(b, fill=140) for b in ((36, 62, 84, 108), (172, 62, 220, 108))]; e.rounded_rectangle((119, 50, 137, 200), 8, fill=40); d.rounded_rectangle((119, 50, 137, 200), 8, fill=255); poe(m, 7, 2, tom)
m, d = novo(); d.line([(80, 40), (80, 216)], fill=255, width=17); d.line([(80, 60), (176, 112), (80, 150)], fill=255, width=17, joint='curve'); d.line([(110, 140), (182, 214)], fill=255, width=17); poe(Image.fromarray(np.maximum(np.asarray(m.filter(ImageFilter.GaussianBlur(2))), np.asarray(m.filter(ImageFilter.GaussianBlur(16))))), 8)
m, d = novo(); d.polygon([(120, 12), (206, 96), (168, 236), (70, 190), (52, 84)], fill=255); tom, e = novo(); e.rectangle((0, 0, S, S), fill=150); e.polygon([(120, 12), (206, 96), (120, 130)], fill=255); e.polygon([(120, 12), (52, 84), (120, 130)], fill=205); poe(m, 9, 1, tom)
r2 = np.hypot((x - 128) / 9, (y - 128) / 124); poe(Image.fromarray((np.clip(1 - r2, 0, 1) ** .6 * 255).astype(np.uint8)), 10, 2)
m, d = novo(); d.ellipse((34, 34, 222, 222), outline=190, width=8); d.line([(128, 78), (128, 178)], fill=255, width=17); d.line([(78, 128), (178, 128)], fill=255, width=17); [d.ellipse((128 + 94 * np.cos(a) - 10, 128 + 94 * np.sin(a) - 10, 128 + 94 * np.cos(a) + 10, 128 + 94 * np.sin(a) + 10), fill=255) for a in (np.pi / 4 + np.arange(4) * np.pi / 2)]; poe(Image.fromarray(np.maximum(np.asarray(m.filter(ImageFilter.GaussianBlur(2))), (np.asarray(m.filter(ImageFilter.GaussianBlur(14))) * .8)).astype(np.uint8)), 11)
q.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/lajes/clima.png'), optimize=True); print(q.size)
