"""Dá nome com "impressão digital" aos arquivos da versão Web e gera o sw.js.

Por que: sem isso o Safari baixava o motor do Godot (38 MB) toda vez que o
jogo abria. Com nomes que mudam só quando o conteúdo muda, o service worker
guarda cada arquivo no celular e só baixa de novo o que mudou numa versão
nova (normalmente só o pacote do jogo, ~5 MB; o motor quase nunca muda).

Uso: python3 ferramentas/versionar.py <pasta com o index.html exportado> [nome da caixa] [prefixo do cache velho do Godot]
"""
import hashlib
import json
import re
import sys
from pathlib import Path

pasta = Path(sys.argv[1])
caixa = sys.argv[2] if len(sys.argv) > 2 else "kravenox-quadros"
velho_godot = sys.argv[3] if len(sys.argv) > 3 else "Kravenox: Quadro"


def impressao(arq):
    return hashlib.sha1((pasta / arq).read_bytes()).hexdigest()[:10]


h_motor = impressao("index.wasm")
h_jogo = impressao("index.pck")
motor = f"kx-{h_motor}"
pacote = f"jogo-{h_jogo}.pck"

renomear = {
    "index.wasm": f"{motor}.wasm",
    "index.js": f"{motor}.js",
    "index.audio.worklet.js": f"{motor}.audio.worklet.js",
    "index.audio.position.worklet.js": f"{motor}.audio.position.worklet.js",
    "index.pck": pacote,
}
for velho, novo in renomear.items():
    (pasta / velho).rename(pasta / novo)

html = (pasta / "index.html").read_text()
html = html.replace('<script src="index.js"></script>', f'<script src="{motor}.js"></script>')
m = re.search(r"const GODOT_CONFIG = (\{.*?\});", html)
cfg = json.loads(m.group(1))
cfg["executable"] = motor
cfg["mainPack"] = pacote
cfg["fileSizes"] = {renomear.get(k, k): v for k, v in cfg["fileSizes"].items()}
cfg["serviceWorker"] = ""   # o service worker do Godot buscava a página na internet antes da cópia guardada
html = html.replace(m.group(0), "const GODOT_CONFIG = " + json.dumps(cfg, separators=(",", ":")) + ";")
registro = "navigator.serviceWorker.register('sw.js'"
if registro not in html:
    html = html.replace("</head>", "<script>if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(function(r){r.update();}).catch(function(){});}</script>\n</head>", 1)

# músicas: ficam ao lado da página, cada uma com a sua impressão digital, e o
# navegador só baixa a que vai tocar (musica-web.js)
musicas = {}
origem = Path(__file__).resolve().parents[2] / "site-musicas"
if caixa == "kravenox-quadros" and origem.exists():
    for m4 in sorted(origem.glob("*.m4a")):
        info = json.loads(m4.with_suffix(".json").read_text())
        novo = f"mus-{m4.stem}-{hashlib.sha1(m4.read_bytes()).hexdigest()[:8]}.m4a"
        (pasta / novo).write_bytes(m4.read_bytes())
        musicas[m4.stem] = [novo, round(info["dur"], 7) if info["laco"] else 0]
    tocador = (Path(__file__).parent / "musica-web.js").read_text()
    html = html.replace("</head>", "<script>window.KX_MUSICAS=" + json.dumps(musicas, separators=(",", ":")) + ";\n" + tocador + "</script>\n</head>", 1)
    # a tela vai até a borda do celular (o jogo lê as margens do entalhe)
    html = re.sub(r'(<meta name="viewport" content="[^"]*?)"', r'\1, viewport-fit=cover"', html, count=1)
    # 23/12: a prévia do link (WhatsApp, Instagram), o idioma certo da página (o
    # Chrome oferecia tradução) e o jogo instalável como aplicativo no Android
    web = Path(__file__).parent / "web"
    site = "https://the3dig.github.io/kravenox-jogar/quadros/"
    for de, para in [("capa-link.jpg", "index.capa.jpg"), ("icone-192.png", "index.icone-192.png"), ("icone-512.png", "index.icone-512.png"), ("icone-mascara-512.png", "index.icone-mascara.png")] + [("foto-%d.jpg" % n, "index.foto-%d.jpg" % n) for n in (1, 2, 3, 4)]:
        (pasta / para).write_bytes((web / de).read_bytes())
    nome, frase = "Kravenox: Quadros do Cisma", "Desta vez, você é o vilão. Monte um caminho de poderes e veja a horda cair. Grátis, sem anúncios, joga sem internet."
    (pasta / "index.manifest.json").write_text(json.dumps({
        "id": "/kravenox-jogar/quadros/", "name": nome, "short_name": "Kravenox", "description": frase, "lang": "pt-BR", "dir": "ltr",
        "start_url": "./", "scope": "./", "display": "fullscreen", "display_override": ["fullscreen", "standalone"], "orientation": "portrait",
        "background_color": "#0b0612", "theme_color": "#0b0612", "categories": ["games"],
        "icons": [{"src": "index.icone-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "index.icone-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "index.icone-mascara.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "screenshots": [{"src": "index.foto-%d.jpg" % n, "sizes": "720x1280", "type": "image/jpeg", "form_factor": "narrow"} for n in (1, 2, 3, 4)],
    }, ensure_ascii=False, indent=1))
    html = html.replace('<html lang="en">', '<html lang="pt-BR">', 1)
    html = html.replace("<head>", f"""<head>
<meta property="og:type" content="website"><meta property="og:site_name" content="Kravenox"><meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{nome}"><meta property="og:description" content="{frase}"><meta property="og:url" content="{site}">
<meta property="og:image" content="{site}index.capa.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg">
<meta name="twitter:card" content="summary_large_image"><meta name="description" content="{frase}"><meta name="google" content="notranslate"><meta name="theme-color" content="#0b0612">
<link rel="manifest" href="index.manifest.json"><script>{(web / "instalar.js").read_text()}</script>""", 1)
    assert 'lang="pt-BR"' in html and "og:image" in html, "a página exportada mudou: conferir o <html> e o <head>"
    # 23/12: tela de carregamento igual à de título (web/carregando.html, peças de web/pecas.py). Cada
    # peça tem a impressão digital no nome: a antiga se chamava sempre index.png, e quem já tinha o
    # jogo guardado continuava vendo a primeira, de novembro
    tela, medidas = (web / "carregando.html").read_text(), json.loads((web / "tela" / "medidas.json").read_text())
    for peca, marca in (("fundo.jpg", "__FUNDO__"), ("figura.webp", "__FIGURA__"), ("barra.webp", "__BARRA__"), ("logo-pt.webp", "__LOGO_PT__"), ("logo-en.webp", "__LOGO_EN__")):
        dados = (web / "tela" / peca).read_bytes()
        novo = f"kx-tela-{Path(peca).stem}-{hashlib.sha1(dados).hexdigest()[:8]}{Path(peca).suffix}"
        (pasta / novo).write_bytes(dados)
        renomear[peca] = novo
        tela = tela.replace(marca, novo)
    html, trocas = re.subn(r'<img id="status-splash"[^>]*>', lambda _: tela.replace("__MEDIDAS__", json.dumps(medidas, separators=(",", ":"))), html)
    assert trocas == 1, "a página exportada mudou: conferir o status-splash"
(pasta / "index.html").write_text(html)

# só o que tem impressão digital no nome: o resto o guardador nunca trocaria
guardar = sorted(renomear.values())
sw = (Path(__file__).parent / "sw-modelo.js").read_text()
sw = (sw.replace("__VERSAO__", f"{h_motor}-{h_jogo}").replace("__ARQUIVOS__", json.dumps(guardar)).replace("__MUSICAS__", json.dumps([v[0] for v in musicas.values()]))
      .replace("__CAIXA__", caixa).replace("__VELHO__", velho_godot))
(pasta / "sw.js").write_text(sw)
print("motor", motor, "· pacote", pacote)
