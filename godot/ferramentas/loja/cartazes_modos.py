# Os cartazes da tela Modos (26/12/2026), montados com a arte do próprio jogo: assets/modos/NOME.jpg, 912 x 232. O texto fica por cima, à esquerda.
#   python3 ferramentas/loja/cartazes_modos.py [--so=horda,colosso|nada] [--jogos=todos] [--folha=/tmp/x.jpg]
import os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', ''); op = {a[2:].split('=')[0]: a.split('=')[1] for a in sys.argv[1:] if '=' in a}; os.makedirs(G + 'modos', exist_ok=True); W, H = 912, 232; K = 2      # desenha no dobro e reduz
def fig(f, alto, vira=False, corta=None):
    """figura aparada, com a altura pedida (em pontos do cartaz); corta = só a parte de cima"""
    a = Image.open(G + f).convert('RGBA'); a = a.crop(a.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox()); a = a.crop((0, 0, a.width, int(a.height * corta))) if corta else a; k = alto * K / a.height; a = a.resize((max(1, int(a.width * k)), int(alto * K)), Image.LANCZOS); return a.transpose(Image.FLIP_LEFT_RIGHT) if vira else a
def passo(sk, q, alto, vira=False): a = Image.open(G + f'skins/{sk}/anda.png').convert('RGBA'); n = 9; w = a.width // n; b = a.crop((w * q, 0, w * q + w, a.height)); b = b.crop(b.getbbox()); k = alto * K / b.height; b = b.resize((int(b.width * k), int(alto * K)), Image.LANCZOS); return b.transpose(Image.FLIP_LEFT_RIGHT) if vira else b
def fundo(f, y=.5, zoom=1.0, x=.5, luz=1.0, cor=None, borra=0):
    a = Image.open(G + f).convert('RGBA'); a = Image.alpha_composite(Image.new('RGBA', a.size, (8, 5, 14, 255)), a).convert('RGB'); w = a.width / zoom; h = w * H / W; x0, y0 = (a.width - w) * x, (a.height - h) * y; a = a.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W * K, H * K), Image.LANCZOS); a = a.filter(ImageFilter.GaussianBlur(borra * K)) if borra else a; a = ImageEnhance.Brightness(a).enhance(luz); return Image.blend(a, Image.new('RGB', a.size, cor[:3]), cor[3]) if cor else a
def poe(s, a, cx, pe, brilho=None, sombra=True, escuro=0.0):
    """cx, pe = centro e pé da figura, em pontos; brilho = cor da luz que a contorna"""
    x, y = int(cx * K - a.width / 2), int(pe * K - a.height)
    if sombra: m = Image.new('L', s.size, 0); ImageDraw.Draw(m).ellipse((cx * K - a.width * .38, pe * K - 9 * K, cx * K + a.width * .38, pe * K + 7 * K), fill=170); s.paste((4, 2, 8), (0, 0), m.filter(ImageFilter.GaussianBlur(5 * K)))
    if brilho: m = Image.new('L', s.size, 0); m.paste(a.getchannel('A'), (x, y)); g = m.filter(ImageFilter.GaussianBlur(9 * K)).point(lambda v: min(255, int(v * 1.1))); s.paste(ImageChops.screen(s, Image.new('RGB', s.size, brilho)), (0, 0), g)
    b = a.copy(); b = Image.merge('RGBA', (*ImageEnhance.Brightness(b.convert('RGB')).enhance(1 - escuro).split(), b.getchannel('A'))) if escuro else b; s.paste(b, (x, y), b)
def luz(s, cx, cy, r, cor, f=1.0): yy, xx = np.mgrid[0:s.height, 0:s.width]; d = np.clip(1 - np.hypot(xx / K - cx, yy / K - cy) / r, 0, 1) ** 2 * f; a = np.asarray(s).astype(np.float32) / 255; c = np.array(cor, np.float32) / 255; return Image.fromarray(((1 - (1 - a) * (1 - c * d[..., None])).clip(0, 1) * 255).astype(np.uint8))
def raio(s, a, b, cor, sem=1, grosso=5):
    rs = np.random.RandomState(sem); n = 9; p = [(a[0] + (b[0] - a[0]) * t + (rs.uniform(-9, 9) if 0 < i < n - 1 else 0), a[1] + (b[1] - a[1]) * t + (rs.uniform(-13, 13) if 0 < i < n - 1 else 0)) for i, t in enumerate(np.linspace(0, 1, n))]; p = [(x * K, y * K) for x, y in p]; m = Image.new('L', s.size, 0); d = ImageDraw.Draw(m); d.line(p, fill=255, width=grosso * K); s = ImageChops.screen(s, Image.composite(Image.new('RGB', s.size, cor), Image.new('RGB', s.size), m.filter(ImageFilter.GaussianBlur(7 * K)))); ImageDraw.Draw(s).line(p, fill=(255, 250, 255), width=2 * K); return s
def fecha(s, nome):
    a = np.asarray(s.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 70, 2))).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]; y = np.linspace(-1, 1, H)[:, None, None]; e = np.interp(x, [0, .30, .62, 1], [.20, .34, .92, 1.0]) * (1 - .30 * np.abs(y) ** 3); Image.fromarray((a * e).clip(0, 255).astype(np.uint8)).save(G + f'modos/{nome}.jpg', quality=90)
def horda():
    s = fundo('salas/horda.webp', .50, 1.35, .5, 1.05); s = luz(s, 640, 60, 300, (150, 80, 255), .7); poe(s, fig('salas/torre0.webp', 212), 640, 196, (150, 90, 255)); s = luz(s, 640, 14, 60, (190, 120, 255), 1.1); poe(s, fig('ui/ic_essencia.png', 40), 640, 36, (170, 100, 255), False)
    for f, x, y, h, v in (('eco', 486, 176, 92, 0), ('raiz', 806, 172, 82, 0), ('esfera', 556, 186, 74, 0), ('sentinela', 736, 190, 104, 1), ('larva', 858, 214, 74, 1), ('raiz', 446, 222, 94, 0), ('verme', 690, 236, 86, 1), ('larva', 548, 238, 78, 0), ('eco', 796, 240, 112, 1)): poe(s, fig(f'arte/{f}.png', h, v), x, y, (150, 60, 255) if f != 'raiz' else (255, 60, 30))
    poe(s, passo('original', 2, 104), 622, 238, (255, 60, 40)); return s
def colosso():
    s = fundo('salas/ceu.webp', .10, 1.0, .5, 1.15); s = luz(s, 640, 110, 330, (150, 80, 255), .6); poe(s, fig('arte/gigante.png', 480), 640, 500, (190, 120, 255), False); s = luz(s, 640, 212, 100, (255, 60, 90), .9); a = fig('salas/meteoro.webp', 96); poe(s, a, 836, 128, (255, 120, 40), False); poe(s, fig('salas/meteoro.webp', 62), 470, 70, (255, 120, 40), False); poe(s, passo('original', 3, 86, True), 474, 232, (255, 60, 40)); s = raio(s, (486, 168), (632, 206), (210, 150, 255), 4); return s
def refugio():
    s = fundo('salas/quarto.webp', .02, 1.18, .5, 1.25); s = luz(s, 640, 150, 330, (255, 150, 60), .55); m = Image.new('RGB', s.size, (14, 18, 44)); ImageDraw.Draw(s).rectangle((0, 0, s.width, 24 * K), fill=(10, 12, 30))
    for f, x, y, h, v in (('eco', 548, 84, 92, 0), ('sentinela', 730, 84, 98, 1), ('raiz', 640, 78, 82, 0), ('eco', 470, 74, 80, 0), ('esfera', 804, 72, 70, 1)): poe(s, fig(f'arte/{f}.png', h, v), x, y, (150, 60, 255), False, .12)
    poe(s, fig('salas/porta1.webp', 74), 640, 104, (255, 140, 60)); poe(s, fig('salas/pedestal.webp', 54), 498, 200); poe(s, fig('ui/ic_espinhos.png', 62), 498, 186, (255, 40, 60), False); poe(s, fig('salas/pedestal.webp', 54), 792, 200); poe(s, fig('ui/ic_raio.png', 60), 792, 186, (160, 80, 255), False); poe(s, fig('arte/kravenox.png', 138), 642, 238, (255, 80, 40)); s = raio(s, (792, 146), (716, 58), (170, 110, 255), 6); return s
def cacada():
    s = fundo('salas/cripta.webp', .03, 1.0, .5, 1.25); s = luz(s, 640, 100, 340, (255, 170, 80), .5); poe(s, fig('salas/portao1.webp', 120), 640, 92, (255, 200, 90), False); poe(s, fig('salas/pilar_cripta.webp', 150), 506, 200); poe(s, fig('salas/pilar_cripta.webp', 150), 806, 200)
    for f, x, y, h, v in (('sentinela', 720, 168, 104, 1), ('eco', 576, 150, 88, 0), ('verme', 862, 226, 84, 1), ('larva', 446, 230, 74, 0)): poe(s, fig(f'arte/{f}.png', h, v), x, y, (150, 60, 255))
    poe(s, fig('salas/estacas1.webp', 64), 738, 236); poe(s, passo('original', 1, 122), 640, 236, (255, 60, 40)); s = raio(s, (668, 160), (716, 112), (255, 60, 70), 3, 4); return s
def duelo():
    s = fundo('fundos/mundo-04.jpg', .35, 1.0, .5, .85); s = luz(s, 500, 130, 240, (255, 40, 40), .7); s = luz(s, 800, 130, 240, (60, 130, 255), .7); poe(s, fig('arte/kravenox.png', 300, False, .74), 536, 236, (255, 60, 40), False); poe(s, fig('irmaos/thornox-4.png', 330, True, .70), 790, 236, (90, 160, 255), False); s = luz(s, 664, 104, 90, (255, 240, 255), .9); s = raio(s, (664, -6), (664, 238), (230, 200, 255), 8, 6); return s
def irmaos():
    s = fundo('fundos/mundo-20.jpg', .55, 1.0, .5, .80); s = luz(s, 640, 120, 380, (255, 220, 150), .45)
    for q, x, pe, h, c in (('mae-3', 650, 262, 262, (255, 200, 220)), ('seraphyne-4', 446, 264, 256, (190, 120, 255)), ('thornox-4', 846, 268, 262, (255, 210, 90)), ('lyra-2', 548, 262, 200, (120, 210, 255)), ('erya-1', 752, 262, 190, (90, 255, 170))): poe(s, fig(f'irmaos/{q}.png', h), x, pe, c, False)
    poe(s, fig('arte/kravenox.png', 142), 650, 262, (255, 60, 40), False); return s
def abismo():
    s = fundo('fundos/mundo-03.jpg', .55, 1.0, .5, .60, (60, 10, 90, .25)); a = fig('ui/ic_abismo.png', 330); poe(s, a, 650, 280, (150, 70, 255), False); s = luz(s, 650, 116, 230, (150, 70, 255), .6); rs = np.random.RandomState(4)
    for k in range(9): b = fig('arte/fragmento.png', rs.uniform(20, 44)).rotate(rs.uniform(0, 360), expand=True); q = rs.uniform(0, 6.28); poe(s, b, 650 + np.cos(q) * rs.uniform(150, 250), 130 + np.sin(q) * rs.uniform(50, 110), None, False)
    poe(s, passo('original', 5, 128).rotate(-14, expand=True, resample=Image.BICUBIC), 650, 188, (255, 60, 40), False); return s
def desafio():
    s = fundo('fundos/mundo-06.jpg', .30, 1.0, .5, .55, (90, 20, 10, .35)); s = luz(s, 660, 116, 330, (255, 150, 50), .9); poe(s, fig('ui/ic_desafio.png', 300), 660, 268, (255, 190, 80), False)
    for f, x, h, v in (('reivazio', 470, 200, 0), ('devorador', 842, 190, 1)): poe(s, fig(f'arte/{f}.png', h, v), x, 244, (255, 90, 40), False, .15)
    poe(s, fig('arte/kravenox.png', 128), 660, 248, (255, 60, 40), False); return s
# ---- Mais jogos: cada cartaz usa a imagem do próprio jogo (ferramentas/loja/fontes): a capa e os bonecos do RPG 2D, a tela da Plataforma, o dragão do MMO. Vão para assets/jogos.
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontes', '')
def faixa(f, y, zoom=1.0, x=.5, dentro=None): a = Image.open(FT + f).convert('RGB'); a = a.crop(dentro) if dentro else a; w = a.width / zoom; h = w * H / W; x0, y0 = (a.width - w) * x, (a.height - h) * y; return a.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W * K, H * K), Image.LANCZOS)
def pixel(f, alto): a = Image.open(FT + f'rpg-{f}.png').convert('RGBA'); a = a.crop(a.getbbox()); k = max(1, round(alto * K / a.height)); return a.resize((a.width * k, a.height * k), Image.NEAREST)
def j_cratera():
    s = fundo('arte/cratera.png', .62, 1.15, .5, .95); s = luz(s, 650, 120, 320, (150, 70, 255), .5)
    for f, x, y, h, v in (('esfera', 836, 208, 150, 1), ('larva', 470, 226, 96, 0), ('fragmento', 748, 110, 40, 0), ('fragmento', 556, 78, 30, 0)): poe(s, fig(f'arte/{f}.png', h, v), x, y, (150, 60, 255), f != 'fragmento')
    poe(s, fig('arte/kravenox.png', 196), 648, 230, (255, 40, 40)); return s
def j_rpg():
    c = Image.open(FT + 'rpg-capa.png').convert('RGB'); q = c.resize((W * K, W * K), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14 * K)); s = ImageEnhance.Brightness(q.crop((0, int(W * K * .30), W * K, int(W * K * .30) + H * K))).enhance(.8); w = 470 * K; g = c.resize((w, w), Image.LANCZOS); g = g.crop((0, int(w * .13), w, int(w * .13) + H * K)); m = np.ones((H * K, w), np.float32); xx = np.linspace(0, 1, w)[None]; m *= np.clip(np.minimum(xx, 1 - xx) / .16, 0, 1); s.paste(g, (426 * K, 0), Image.fromarray((m * 255).astype(np.uint8)))
    s = ImageEnhance.Contrast(ImageEnhance.Brightness(s).enhance(1.45)).enhance(1.08); s = luz(s, 660, 90, 260, (255, 60, 30), .15)
    for f, x, h in (('t_down_0', 452, 62), ('s_lira_down_0', 520, 56), ('k_down_0', 660, 62), ('s_mae_down_0', 800, 60), ('s_erya_down_0', 866, 48)): poe(s, pixel(f, h), x, 224, (255, 190, 90) if f != 'k_down_0' else (255, 60, 40))
    return s
def j_plataforma(): a = Image.open(FT + 'plataforma-tela.jpg').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT); w = a.width / 1.55; h = w * H / W; x0, y0 = a.width * .345, a.height * .345; s = a.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W * K, H * K), Image.LANCZOS); return ImageEnhance.Brightness(s).enhance(1.12)
def j_mmo():
    a = Image.open(FT + 'bichos-do-ceu.jpg'); s = faixa('bichos-do-ceu.jpg', .34, 1.0, .5, (6, 6, 896, 560)); s = Image.blend(s, Image.new('RGB', s.size, (30, 8, 20)), .10)
    for q, x, pe, h, c in (('seraphyne-5', 474, 262, 214, (190, 120, 255)), ('thornox-5', 846, 268, 224, (255, 210, 90)), ('lyra-4', 562, 262, 166, (120, 210, 255)), ('erya-3', 760, 262, 158, (90, 255, 170))): poe(s, fig(f'irmaos/{q}.png', h), x, pe, c, False)
    poe(s, fig('arte/kravenox.png', 128), 662, 250, (255, 60, 40), False); return s
J = dict(cratera=j_cratera, rpg=j_rpg, plataforma=j_plataforma, mmo=j_mmo)
M = dict(horda=horda, colosso=colosso, refugio=refugio, cacada=cacada, duelo=duelo, irmaos=irmaos, abismo=abismo, desafio=desafio)
for n in ([] if op.get('so') == 'nada' else op['so'].split(',') if 'so' in op else M): fecha(M[n](), n); print(n, os.path.getsize(G + f'modos/{n}.jpg') // 1024, 'KB')
if 'jogos' in op:      # --jogos=todos ou --jogos=rpg,mmo
    for n in (J if op['jogos'] == 'todos' else op['jogos'].split(',')): fecha(J[n](), '../jogos/cartaz-' + n); print(n, os.path.getsize(G + f'jogos/cartaz-{n}.jpg') // 1024, 'KB')
if 'folha' in op:
    f = Image.new('RGB', (2 * (W + 8), 4 * (H + 8)), (30, 24, 40)); [f.paste(Image.open(G + f'modos/{n}.jpg'), (i % 2 * (W + 8), i // 2 * (H + 8))) for i, n in enumerate(M) if os.path.exists(G + f'modos/{n}.jpg')]; f.save(op['folha'], quality=88)
