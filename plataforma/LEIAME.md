# Kravenox Plataforma, a versão nova

O Rone (26/12/2026): "pegar o jogo de plataforma no github, olhar todo material que temos em todos os repositórios, inclusive dos outros jogos mmo e quadros, e usar para refazer esse jogo".
A versão antiga (`kravenox-jogar/plataforma`) fica no ar, como está, até ele jogar esta e aprovar a troca. **Só a Plataforma pode ser mexida**: MMO, Quadros, RPG 2D e os outros são só para copiar.

## A ideia

- **O jogo dele, com a arte dos outros jogos.** Continua valendo o que ele pediu para a versão antiga: a vitalidade cai sem parar e cristal recarrega, ovos de poder (lâmina, centelha que deixa
  invencível, maldição), moedas e loja, cinco lugares com um chefe em cada um, música original do Kravenox 2D, instala no iPhone pelo Safari. O que muda é a cara: tudo esculpido em 3D, sombrio.
- **A história do livro, na ordem:** Abismo Carmesim (cap. 1), Vila Sem Nome (2 e 3), Templo da Primeira Raiz (4 a 6), Câmara dos Cristais (7), Vale dos Mortos (8). As falas são do livro
  (repositório `kravenox`, ramo `livros-reino-quebrado`). Ponto ambíguo do livro não se define sem perguntar a ele.
- **Ele evolui:** a cada chefe, uma das dez formas do kit, com um poder novo. Pronto: a segunda forma, depois da Larva-Mãe: garras na parede; a fenda da saída ensina o poder.
- **Memórias:** três por fase, escondidas; cada uma mostra um pedaço do texto do livro.
- **Loja:** a mulher das raízes (cap. 2) vende por moeda: vigor, garras, casca, passo e lâmina. Abre no fim da fase e no menu.

## Como a arte é feita (Blender por Python, sem tela)

Precisa de Python com `bpy numpy scipy scikit-image pillow` e do kit (`kravenox-jogar`, ramo `claude/new-session-7fm2ni`, pasta `kit-kravenox`). Os `.sh` esperam o Python em
`/home/user/ferr/bl/bin/python` e o kit em `/home/user/kravenox-jogar/kit-kravenox`.

1. `fases/faseN.py` desenha o mapa em texto (`#` pedra, `~` Essência, `Q` parede que quebra) e a lista do que mora nele. Grava `N.txt` e `N.json`. Mudar só as coisas (e não o mapa) não pede escultura nova.
2. `esculpir/fase_toda.sh 1 /tmp/f1` esculpe a fase **inteira** a partir do mapa e fotografa em pedaços de 16 x 15 casas (24 pedaços, uns 30 min em 4 núcleos).
3. `esculpir/fundos.sh`: os fundos, que emendam dos lados.
4. `esculpir/figuras.sh /tmp/fig` e `kx_mov.py --forma=1`: o Kravenox (com o esqueleto do kit) e os monstros (`bicho_mov.py` dobra a escultura pronta).
5. `esculpir/obj.sh /tmp/obj`: objetos soltos (moeda, cristais, ovo, lâmina, lajes, portão...).
6. `python3 monta_jogo.py /tmp/fig /tmp/obj /tmp/f1 /tmp/fundos`: junta tudo em `build/` (não vai para o repositório), com molduras e ícones do Quadros, músicas do RPG 2D e efeitos do Quadros.

## O jogo (`jogo/`, sem biblioteca)

`textos.js` (palavras, fases, preços da loja), `base.js` (WebGL em lote, som, dedos e controle), `ui.js` (placar, botões, falas, menus e loja num canvas por cima), `mundo.js` (física, golpes, bichos,
chefe, coisas), `desenho.js` (o mundo e a abertura), `jogo.js` (o caminho do jogo e o laço). Deitado ou em pé (em pé os comandos ficam embaixo). Grava em `localStorage` (`kx_plataforma_nova`).

## Testes (sem navegador)

- `node testa_caminho.js 5`: um robô joga a fase inteira com as regras de verdade. `node testa_fase.js 1` (1 min): todo lugar aonde dá para chegar.
- `olho.js` roda o jogo com um celular de mentira e tira fotos. `node testa_telas.js PASTA pe|deitado` passa por todas as telas com o dedo; `node testa_controle.js`, só com teclado/controle.
- O que isso não testa: o WebGL e o som de verdade, e o Safari. Esses só no iPhone.
