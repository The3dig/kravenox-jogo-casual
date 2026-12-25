"""Pinta as skins do Kravenox a partir dos desenhos que o jogo já usa.

Cada pixel escuro do corpo vira um degradê da cor da skin (pela luminosidade);
os pixels vermelhos (olhos e contorno) viram a cor de destaque da skin.
Saída: assets/skins/<skin>/kravenox.png e kravenox-passo-0..3.png
Uso: python3 ferramentas/pintar_skins.py   (de dentro de godot/)
"""
from PIL import Image
import colorsys, os

# 25/12/2026: todas as skins agora são esculpidas (esculpir/skins3d.py). Este programa fica só como registro: para usar, ponha o nome da skin nova em FAZER
FAZER = ()
SKINS = {
    # nome: (cor do escuro, cor do claro, cor de destaque)
    "gelo": ((18, 40, 70), (190, 235, 255), (120, 240, 255)),
    "ouro": ((60, 40, 10), (255, 220, 120), (255, 60, 40)),
    "sombrio": ((30, 10, 50), (190, 140, 255), (200, 120, 255)),
    "brasa": ((28, 16, 14), (205, 100, 50), (255, 190, 60)),
    "pioneiro": ((10, 34, 28), (150, 255, 200), (90, 255, 160)),
    # 15/11: skins de conquista
    "pesadelo": ((8, 6, 8), (120, 30, 40), (255, 40, 40)),
    "abissal": ((2, 8, 14), (40, 110, 140), (0, 255, 255)),
    "soberano": ((120, 95, 40), (255, 248, 210), (255, 255, 255)),
    "lenda": ((70, 10, 60), (255, 130, 210), (255, 230, 90)),
    # 15/11: skins dos eventos da semana
    "musgo": ((16, 30, 12), (150, 200, 90), (230, 255, 120)),
    "prata": ((70, 75, 90), (240, 245, 255), (255, 60, 60)),
    "estelar": ((10, 12, 40), (130, 150, 255), (255, 255, 255)),
    "forja": ((25, 28, 35), (120, 130, 150), (255, 140, 40)),
    # 17/11: Passe do Cisma, temporada 1 (cisma = trilha grátis; as outras, trilha paga)
    "cisma": ((40, 10, 30), (200, 80, 150), (255, 200, 240)),
    "rubro": ((60, 0, 10), (230, 40, 60), (255, 215, 90)),
    "obsidiana": ((4, 2, 10), (60, 40, 90), (190, 120, 255)),
    "aurora": ((10, 40, 50), (120, 240, 210), (255, 150, 230)),
}
# 22/12: a frente vem da versão em alta da estátua (ferramentas/loja/icone.py)
FONTES = [("ferramentas/loja/kravenox-escuro.png", "kravenox.png")] + [("assets/kravenox-passo-%d.png" % n, "kravenox-passo-%d.png" % n) for n in range(4)]


def mistura(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


for skin, (escuro, claro, destaque) in SKINS.items():
    if skin not in FAZER:
        continue
    pasta = "assets/skins/%s" % skin
    os.makedirs(pasta, exist_ok=True)
    for origem, nome in FONTES:
        im = Image.open(origem).convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                vermelho = s > 0.45 and r > 90 and r > g * 1.6 and r > b * 1.6
                if vermelho:
                    brilho = min(1.0, l * 1.6)
                    c = mistura((0, 0, 0), destaque, min(1.0, 0.35 + brilho))
                else:
                    t = min(1.0, l * 2.6)
                    c = mistura(escuro, claro, t)
                px[x, y] = (c[0], c[1], c[2], a)
        im.save(os.path.join(pasta, nome))
print("skins prontas:", ", ".join(SKINS))


# ------------------------------------------------------------ 22/12: temporada 2 do Passe
# Estas têm desenho por dentro (lava, cristal, estrelas), não só outra cor.
import numpy as np


def celulas(h, w, n, semente):
    """Distância até a célula mais perto e a segunda mais perto (desenho de pedra/cristal)."""
    r = np.random.default_rng(semente)
    pts = r.random((n, 2)) * [h, w]
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt((y[..., None] - pts[:, 0]) ** 2 + (x[..., None] - pts[:, 1]) ** 2)
    o = np.argsort(d, axis=2)
    d1 = np.take_along_axis(d, o[..., :1], 2)[..., 0]
    d2 = np.take_along_axis(d, o[..., 1:2], 2)[..., 0]
    return d1, d2, o[..., 0]


def nuvem(h, w, semente, f=3):
    from PIL import Image as I
    r = np.random.default_rng(semente); t = np.zeros((h, w)); a = 1.0
    for k in range(5):
        g = r.random((f * 2 ** k + 1, f * 2 ** k + 1)).astype(np.float32)
        t += a * np.asarray(I.fromarray(g).resize((w, h), I.BICUBIC)); a *= 0.55
    return (t - t.min()) / (t.max() - t.min())


def especial(skin, im):
    p = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
    r, g, b, a = [p[..., i] for i in range(4)]
    mx, mn = p[..., :3].max(2), p[..., :3].min(2)
    l = (mx + mn) / 2
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-3), 0)
    olho = (s > 0.45) & (r > 0.35) & (r > g * 1.6) & (r > b * 1.6)
    h, w = l.shape
    t = np.clip(l * 2.6, 0, 1)[..., None]
    esc = max(1.0, h / 100)
    if skin == "magma":
        d1, d2, _ = celulas(h, w, 70, 4)
        fenda = np.clip(1 - (d2 - d1) / (1.6 * esc), 0, 1)[..., None] ** 1.2
        calor = nuvem(h, w, 2)[..., None]
        cor = np.array([0.09, 0.05, 0.05]) + t * np.array([0.42, 0.24, 0.20])
        lava = np.array([1.0, 0.34, 0.06]) * (1 - calor) + np.array([1.0, 0.82, 0.28]) * calor
        cor = cor * (1 - fenda) + lava * fenda * (0.55 + 0.6 * calor); destaque = np.array([1.0, 0.86, 0.3])
    elif skin == "essencia":
        d1, d2, i = celulas(h, w, 46, 9)
        tom = np.random.default_rng(3).random(46)[i][..., None]
        borda = np.clip(1 - (d2 - d1) / (0.9 * esc), 0, 1)[..., None]
        cor = np.array([0.20, 0.07, 0.36]) * (0.5 + tom) + t * (np.array([0.62, 0.36, 0.95]) * (0.45 + 0.75 * tom))
        cor = cor + borda * np.array([0.55, 0.42, 0.75]) * 0.6; destaque = np.array([1.0, 0.92, 1.0])
    elif skin == "galaxia":
        n1, n2 = nuvem(h, w, 5)[..., None], nuvem(h, w, 11, 4)[..., None]
        cor = np.array([0.03, 0.04, 0.14]) + n1 * np.array([0.10, 0.12, 0.42]) + np.clip(n2 - 0.45, 0, 1) * np.array([0.75, 0.16, 0.72])
        cor = cor * (0.45 + 1.25 * t); rg = np.random.default_rng(8)
        for _ in range(int(h * w / (90 * esc))):
            y, x = rg.integers(0, h), rg.integers(0, w); k = rg.random()
            rr = 1 if k < 0.9 else 2
            cor[max(0, y - rr + 1):y + rr, max(0, x - rr + 1):x + rr] += 0.35 + 0.65 * k
        destaque = np.array([0.75, 0.95, 1.0])
    elif skin == "natal":
        # bengala doce: listras vermelhas e brancas na diagonal, com a luz do corpo
        y, x = np.mgrid[0:h, 0:w]
        faixa = (np.sin((x + y * 0.9) / (5.2 * esc) + nuvem(h, w, 3)[..., None][..., 0] * 2.2) > 0.15)[..., None]
        cor = np.where(faixa, np.array([0.80, 0.07, 0.10]), np.array([0.95, 0.93, 0.96])) * (0.34 + 0.95 * t)
        destaque = np.array([0.35, 1.0, 0.45])
    # ---- 23/12: temporada 3, A Biblioteca do Fim (papel, tinta, vitral e runas)
    elif skin == "pergaminho":
        # papel velho com linhas de escrita, manchas e a beirada queimada
        from PIL import ImageDraw, ImageFilter
        mancha = nuvem(h, w, 21)[..., None]
        cor = np.array([0.50, 0.37, 0.22]) + t * np.array([0.66, 0.64, 0.54]) - np.clip(mancha - 0.55, 0, 1) * np.array([0.40, 0.45, 0.46])
        q = 3; letra = Image.new("L", (w * q, h * q), 0); dl = ImageDraw.Draw(letra); rg = np.random.default_rng(5); y = 2.5 * esc; linha = 0
        while y < h:
            x = -rg.random() * 6 * esc; linha += 1
            while x < w:
                n = max(4, int(4 + rg.random() * 11)); passo = 0.62 * esc
                pts = []
                for k in range(n):   # letra corrida: sobe e desce miúdo, com uma haste de vez em quando
                    alto = (1.55 if rg.random() < 0.16 else 0.62) * esc
                    xx = x + k * passo; yy = y + np.sin(xx / (22 * esc) + linha) * 1.1 * esc + (alto if k % 2 else -alto) * (0.6 + 0.4 * rg.random())
                    pts.append((xx * q, yy * q))
                dl.line(pts, fill=255, width=max(1, int(0.42 * esc * q)), joint="curve"); x += n * passo + (1.1 + rg.random() * 1.3) * esc
            y += 4.0 * esc
        letra = np.asarray(letra.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
        cor = cor * (1 - 0.70 * letra) + np.array([0.17, 0.08, 0.05]) * 0.70 * letra
        dentro = np.asarray(im.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.0 * esc))).astype(np.float32) / 255
        queima = np.clip((0.94 - dentro) * 1.8, 0, 1)[..., None]
        cor = cor * (1 - queima) + np.array([0.22, 0.09, 0.03]) * queima; destaque = np.array([1.0, 0.42, 0.16])
    elif skin == "tinta":
        # tinta fresca escorrendo: brilho molhado em cima, pingos redondos e preto-azulado embaixo
        yy, xx = np.mgrid[0:h, 0:w]; rg = np.random.default_rng(23); eixo = np.arange(w, dtype=np.float32)
        base = h * 0.40 + np.sin(eixo / (17 * esc) + 0.8) * 3.0 * esc + np.sin(eixo / (7.3 * esc)) * 1.6 * esc
        divisa = base.copy()
        for k in range(13):   # cada pingo é um dedo comprido de ponta redonda
            x0 = (k + 0.2 + 0.6 * rg.random()) * w / 13; larg = (2.0 + 2.2 * rg.random()) * esc; comp = (5 + 34 * rg.random() ** 1.7) * esc
            divisa = np.maximum(divisa, base + comp * np.sqrt(np.clip(1 - np.abs((eixo - x0) / larg) ** 2.6, 0, 1)))
        molhado = np.clip((divisa[None, :] - yy) / (1.0 * esc), 0, 1)[..., None]
        dist = np.abs(yy - divisa[None, :]); beira = np.exp(-(dist / (0.9 * esc)) ** 2)[..., None] * molhado
        fundo = np.array([0.015, 0.018, 0.05]) + t * np.array([0.13, 0.15, 0.30])
        cima = np.array([0.04, 0.04, 0.20]) + t * np.array([0.24, 0.26, 0.86])
        cor = fundo * (1 - molhado) + cima * molhado + beira * np.array([0.40, 0.52, 1.0]) * 0.55
        cor = cor + np.clip(t - 0.60, 0, 1) * 1.7 * np.array([0.75, 0.85, 1.0]) * (0.30 + 0.70 * molhado); destaque = np.array([0.45, 0.86, 1.0])
    elif skin == "vitral":
        # pedaços de vidro colorido presos por chumbo preto, com luz vindo de trás
        d1, d2, i = celulas(h, w, 74, 31); rg = np.random.default_rng(12)
        vidros = np.array([[0.92, 0.10, 0.16], [0.10, 0.30, 0.95], [0.06, 0.66, 0.36], [1.0, 0.66, 0.10], [0.58, 0.16, 0.90], [0.10, 0.74, 0.88]])
        vidro = vidros[rg.integers(0, len(vidros), 74)][i] * (0.75 + 0.5 * rg.random(74))[i][..., None]
        luz = np.clip(1.15 - d1 / (11.0 * esc), 0.25, 1.15)[..., None]
        cor = vidro * (0.22 + 1.05 * t) * (0.55 + 0.75 * luz) + luz ** 3 * 0.14
        chumbo = np.clip(1 - (d2 - d1) / (1.5 * esc), 0, 1)[..., None] ** 0.7
        cor = cor * (1 - chumbo) + np.array([0.03, 0.03, 0.05]) * chumbo; destaque = np.array([1.0, 0.95, 0.70])
    elif skin == "runas":
        # pedra escura gravada com letras antigas acesas
        from PIL import ImageDraw, ImageFilter
        n1 = nuvem(h, w, 41, 5)[..., None]
        cor = (np.array([0.06, 0.07, 0.09]) + t * np.array([0.30, 0.34, 0.38])) * (0.65 + 0.7 * n1)
        g = Image.new("L", (w, h), 0); dl = ImageDraw.Draw(g); rg = np.random.default_rng(17); lado = 9.5 * esc
        tracos = [((0, 0), (0, 1)), ((0, 0), (0.6, 0.35)), ((0.6, 0.35), (0, 0.6)), ((0, 0.5), (0.6, 1)), ((0.6, 0), (0.6, 1)), ((0, 0.3), (0.6, 0.7)), ((0, 1), (0.6, 0.62)), ((0.3, 0), (0.3, 1)), ((0, 0.25), (0.3, 0)), ((0.6, 0.25), (0.3, 0))]
        y = -lado * 0.3; linha = 0
        while y < h:
            x = (-0.4 if linha % 2 else 0.1) * lado
            while x < w:
                if rg.random() < 0.80:
                    ox, oy = x + rg.random() * lado * 0.25, y + rg.random() * lado * 0.3
                    for k in rg.choice(len(tracos), rg.integers(2, 5), replace=False):
                        (ax, ay), (bx, by) = tracos[k]
                        dl.line([(ox + ax * lado * 0.62, oy + ay * lado * 0.72), (ox + bx * lado * 0.62, oy + by * lado * 0.72)], fill=255, width=max(1, int(1.05 * esc)))
                x += lado * 0.98
            y += lado * 1.12; linha += 1
        aceso = np.asarray(g).astype(np.float32)[..., None] / 255
        halo = np.asarray(g.filter(ImageFilter.GaussianBlur(1.7 * esc))).astype(np.float32)[..., None] / 255
        forca = 0.45 + 0.75 * nuvem(h, w, 77, 2)[..., None]
        cor = cor + halo * np.array([0.04, 0.55, 0.46]) * 1.3 * forca; cor = cor * (1 - aceso) + aceso * (np.array([0.35, 1.0, 0.86]) * forca + 0.05)
        destaque = np.array([0.45, 1.0, 0.88])
    else:  # eclipse: preto com a beirada dourada acesa
        from PIL import ImageFilter
        dentro = np.asarray(im.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.6 * esc))).astype(np.float32) / 255
        beira = np.clip((0.97 - dentro) * 1.9, 0, 1)[..., None]
        cor = np.array([0.03, 0.025, 0.05]) + t * np.array([0.26, 0.20, 0.16])
        cor = cor * (1 - beira) + np.array([1.0, 0.74, 0.26]) * beira; destaque = np.array([1.0, 0.85, 0.35])
    brilho = np.clip(0.35 + l * 1.6, 0, 1)[..., None]
    cor = np.where(olho[..., None], destaque * brilho, cor)
    out = np.dstack([np.clip(cor, 0, 1), a])
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


for skin in ("eclipse", "magma", "essencia", "galaxia", "natal"):
    pasta = "assets/skins/%s" % skin
    os.makedirs(pasta, exist_ok=True)
    for origem, nome in FONTES:
        especial(skin, Image.open(origem).convert("RGBA")).save(os.path.join(pasta, nome))
print("skins da temporada 2 prontas")


for skin in ("pergaminho", "tinta", "vitral", "runas"):
    pasta = "assets/skins/%s" % skin
    os.makedirs(pasta, exist_ok=True)
    for origem, nome in FONTES:
        especial(skin, Image.open(origem).convert("RGBA")).save(os.path.join(pasta, nome))
print("skins da temporada 3 prontas")
