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
(pasta / "index.html").write_text(html)

guardar = sorted(renomear.values()) + ["index.png", "index.icon.png", "index.apple-touch-icon.png"]
sw = (Path(__file__).parent / "sw-modelo.js").read_text()
sw = (sw.replace("__VERSAO__", f"{h_motor}-{h_jogo}").replace("__ARQUIVOS__", json.dumps(guardar)).replace("__MUSICAS__", json.dumps([v[0] for v in musicas.values()]))
      .replace("__CAIXA__", caixa).replace("__VELHO__", velho_godot))
(pasta / "sw.js").write_text(sw)
print("motor", motor, "· pacote", pacote)
