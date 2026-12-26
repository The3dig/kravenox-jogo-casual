# Kravenox Plataforma, a versão nova

O Rone (26/12/2026): "se quiser mexer no plataforma fique à vontade, ele é todo seu". A versão antiga (`kravenox-jogar/plataforma`, blocos de brinquedo,
letra de desenho, ovo, fada e lobo) continua guardada e no ar até esta ficar completa. **O RPG 2D não se mexe.**

## A ideia

- **Ação de lado, sombria, com a história do livro.** Cada fase é um lugar do livro, na ordem: Abismo Carmesim (cap. 1), Vila Sem Nome (2 e 3), Templo da
  Primeira Raiz (4 a 6), Câmara dos Cristais (7), Vale dos Mortos (8). A abertura e as falas são do livro.
- **A fome:** a vida escorre devagar até um terço (nunca mata sozinha). Quem alimenta o Kravenox é o que ele derruba: a Essência solta voa para ele e cura.
- **Ele evolui:** a cada chefe, uma das dez formas do kit, com um poder novo (garra na parede, espinhos, avanço, esmagamento). Pronto: a segunda forma, depois da
  Larva-Mãe. A parede da arena se abre e ele sobe a fenda com as garras; é assim que o jogador aprende o poder, sem tutorial.
- **Memórias:** três por fase, escondidas; cada uma mostra um pedaço do texto do livro.
- **Nada é copiado de outro jogo**, nada é vendido.

## Como a arte é feita (Blender por Python, sem tela)

1. `fases/faseN.py` desenha o mapa em texto (`#` pedra, `~` Essência, `Q` parede que quebra) e a lista do que mora nele. Grava `N.txt` e `N.json`.
2. `esculpir/fase_toda.sh 1 /tmp/f1` esculpe a fase **inteira** a partir do mapa e fotografa em pedaços de 16 x 15 casas. A pedra é calculada em coordenadas da
   fase, então os pedaços se encaixam. Uns 2 min por pedaço.
3. `esculpir/fundo3d.py --camada=a|b`: os dois fundos, que emendam dos lados.
4. `esculpir/figuras.sh /tmp/fig`: `kx_mov.py` (o Kravenox, com o esqueleto do kit e poses escritas à mão) e `bicho_mov.py` (dobra a escultura pronta dos monstros).
5. `esculpir/obj.sh /tmp/obj`: objetos soltos.
6. `python3 monta_jogo.py /tmp/fig /tmp/obj /tmp/f1 /tmp/fundos`: junta tudo em `build/` (que não vai para o repositório).

## O jogo (`jogo/`, sem biblioteca)

`base.js` (WebGL em lote, som, dedos), `mundo.js` (física, golpes, bichos, chefe), `jogo.js` (desenho, falas, menus). Deitado ou em pé (em pé os comandos ficam
embaixo). Física em passos de 1/120 s. Grava em `localStorage` (`kx_plataforma`). `sw.js` guarda tudo para jogar sem internet.

## Testes

- `node testa_fase.js 1`: com a física de verdade, procura todos os lugares aonde dá para chegar e diz se cada coisa da fase é alcançável.
- `node testa_chefe.js 20 0.26`: robô com reflexo de gente contra o chefe. `node testa_caminho.js 5`: joga a fase inteira.
- `testes_foto.js` e `testes_cenas.js URL PASTA deitado|pe`: fotos num celular simulado (Playwright).
