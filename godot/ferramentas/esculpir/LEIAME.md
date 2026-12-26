# Escultura dos monstros e chefes

Em 23/12/2026 o Rone avisou que um dos chefes "parecia desenho de criança de 4
anos". Era verdade: A Coisa que Dormia, o Devorador, o Rei do Vazio e cinco
monstros eram recortes chapados feitos por código. Todos foram refeitos em 3D,
seguindo o que o livro diz de cada um.

| Arquivo | O que faz |
|---|---|
| `oficina.py` | volumes (SDF) que viram malha, rocha com placas e fendas, raízes, cristais, dentes, luz de estúdio e a foto com fundo transparente |
| `materiais.py` | osso, couro com escamas, cristal, casca de árvore |
| `coisa.py` | A Coisa que Dormia: pedra, sombra e raízes; no lugar do rosto, uma abertura vertical; dedos de cristal |
| `devorador.py` | O Primeiro Devorador: a asa que cobre o céu |
| `reivazio.py` | O Rei do Vazio: a noite dentro do manto e o orbe que apaga os quadros |
| `caos.py` | Caos (Livro II, fim do cap. 7): corpo de raízes e ossos, seis olhos, cada um com um mundo aceso no fundo, e a marca no peito |
| `primeiro.py` | O Primeiro Irmão (Livro II, cap. 11): quatro braços, seis asas, rosto sem boca, coração negro e as correntes quebradas da prisão |
| `larvamae.py` | Larva-Mãe, com a ninhada nas costas (`--filhote` = a Larva comum) |
| `semrosto.py` | Sentinela sem Rosto (`--comum` = a Sentinela do Vazio) |
| `gigante.py` | o Gigante do Vazio e o punho, do modo Colosso (cap. 17) |
| `menores.py` | esfera, verme, raiz, eco, fragmento, soldado e servo |
| `fotografar.sh` | faz todas as fotos em alta (uns 20 min) |
| `acabamento.py` | recorta, dá contraste e brilho, reduz e grava em `assets/arte` |
| `antes/` | as artes antigas, guardadas |

## Como mudar uma criatura

```
python3 -m venv /tmp/bl && /tmp/bl/bin/pip install bpy numpy scipy scikit-image pillow   # Python 3.13
/tmp/bl/bin/python coisa.py --saida=/tmp/teste.png --passo=0.018 --am=20                 # rascunho, uns 15 s
PY=/tmp/bl/bin/python ./fotografar.sh /tmp/fotos coisa                                   # foto final
python3 acabamento.py /tmp/fotos ../../assets/arte coisa
```

Depois: `godot --headless --import`, `python3 ../ajustar_imports.py` e importar de
novo. O tamanho na tela é o `"alt"` de cada um em `MONSTROS` (`scripts/jogo.gd`).
Todas as artes olham para a direita; o jogo vira sozinho.

## As formas do Kravenox (23/12/2026)

A tela Formas dizia "o Kravenox muda de forma", mas só a cor da aura mudava. Agora ele
segue a folha original do Rone ("evolução visual por níveis") e a regra do universo: a
silhueta é fixa; a evolução acrescenta espinhos, marcas, olhos, aura e corrupção.

| Arquivo | O que faz |
|---|---|
| `formas.py` | as lâminas em brasa e as asas de cada forma (`--forma=2` a `9`), que ficam atrás do boneco no jogo |
| `marcas.py` | as rachaduras acesas do corpo, em três graus |
| `formas_acabamento.py` | clarão, recorte, versões pequenas e a tabela `FORMA_RET` do `jogo.gd` |
| `folha_formas.py` | a folha com as dez formas lado a lado |
| `kravenox3d.py` | o Kravenox inteiro em 3D: a frente medida em cima da arte; lado, costas e cauda pela folha da criatura |
| `evolucoes3d.py` | junta corpo, rachaduras e lâminas: fotos dos três lados e o `modelo.glb` |
| `esqueleto.py` | malha leve, textura, 18 ossos e as animações parado, andando e atacando |
| `kit_mmo.py` | monta o kit `kravenox-jogar/kit-kravenox/evolucoes`, feito para o Reino Quebrado Online |
| `criatura_glb.py` | qualquer criatura desta pasta vira um modelo leve: `python coisa.py --glb=/tmp/coisa.glb --altura=3.86` |
| `kit_criaturas.py` | monta o kit `kravenox-jogar/kit-kravenox/criaturas` e escreve o guia dele |
| `folha_criaturas.py` | a folha com todas na mesma escala, a partir dos recortes de `ver3d/desfile.js` |
| `ver3d/` | abre, mede, fotografa e filma os `.glb` no navegador (foi assim que saiu o vídeo das evoluções) |

```
PY=/tmp/bl/bin/python
for f in 2 3 4 5 6 7 8 9; do $PY formas.py --forma=$f --saida=/tmp/f/f$f.png --w=1000 --am=40; done
python3 marcas.py && python3 formas_acabamento.py /tmp/f && python3 ../ajustar_imports.py
$PY evolucoes3d.py --forma=9 --saida=/tmp/k/9 --vistas=lado,costas --w=1280 --am=18 --glb=1
```

## O caminho e o clima de cada mundo (24/12/2026)

- `lajes.py`: a laje de cada mundo (1 a 19) e dos mapas da família (20 a 24). Cada mundo é um trecho de
  `mundo(w, k)`. `PY=python ./lajes_todas.sh PASTA 320 20 0,1,2` faz as 72 em pouco mais de um minuto;
  `python3 lajes_folha.py PASTA` monta as faixas em `assets/lajes`.
- `clima.py`: as doze partículas brancas que o jogo tinge (`assets/lajes/clima.png`).
- `cenarios.py` e `cenarios_monta.py`: os cenários da Árvore Branca, do Eclipse, da Primeira Cidade, d'As Mil
  Portas e d'O Entre, em três camadas, com o céu, a neblina e o brilho feitos na montagem
  (`assets/fundos/mundo-20.jpg` a 24).
- `porta_mapa.py`: a porta acesa dos quatro cantos d'As Mil Portas (`assets/irmaos/porta.png`).
- O tampo da laje ocupa 239 dos 320 pontos; o miolo rebaixado é calmo, para o desenho do poder aparecer.
- Depois de mudar qualquer arte: importar no Godot, `python3 ../ajustar_imports.py` e importar de novo.

## Os símbolos dos poderes e os golpes (24/12/2026)

- `icones.py --qual=garras --saida=PASTA`: um símbolo em 3D (garras, espinhos, raio, esmagamento, rasgo, cristal, passo,
  corrida, escudo, fonte). `icones_acabamento.py PASTA ../../assets/ui` põe o contorno, a sombra e o tamanho final.
- `icones.py --qual=fx_espinho --w=480 --h=156` e `--qual=fx_pedra0` (a 2) fazem o espinho que voa e as pedras;
  `golpes_arte.py PASTA ../../assets/ui` monta esses dois e desenha a rachadura, a onda e a meia-lua do Rasgo.
- Um símbolo tem de ser lido com 50 pontos de tela, em piso claro e escuro: testar pequeno antes de gostar dele grande.
- Os símbolos antigos estão em `antes/icones/`.

## Monstros leves para o MMO (24/12/2026)

`PY=python ./completas.sh PASTA` refaz as 18 criaturas completas (uns 10 mil triângulos), e `./leves.sh PASTA` faz os
nove monstros comuns, o Caos e o Primeiro Irmão com 2.500 a 3.500 triângulos e texturas de 512, sem relevo
(`criatura_glb.py --tri= --textura= --relevo=0`). Duas coisas aprendidas em 24/12: a sombra dos cantos se mede do lado
certo de cada peça solta (malha de volume sai com as faces para dentro, e osso fino ficava preto), e peças repetidas,
como penas e elos, dividem a mesma área da textura (`objeto['iguais']`, ver `gemeas`). `kit_criaturas.copia` vira cada um para +Z e
`leves_escala.py COMPLETAS LEVES` deixa o corpo do mesmo tamanho. Ficam em `kit-kravenox/criaturas/leves`.

## As pessoas das conversas (25/12/2026)

Antes de cada capítulo, o Kravenox conversa com alguém do livro. Quem ainda não tinha desenho foi esculpido aqui.

- `gente.py`: 35 personagens (e mais duas aparências, a Origem humana e o Silêncio com o rosto de Kravenox), um por função, com a frase do livro que descreve cada um. Usa o rosto, o cabelo e os panos
  da Mãe, da Lyra e da Erya, que ficam em `kravenox-jogar/kit-kravenox/herois/fonte` (ramo `claude/new-session-7fm2ni`).
  O que o livro não diz (cor do cabelo, da roupa) segue os retratos do RPG 2D.
- `gente_acabamento.py`: recorta, dá contraste, reduz e grava em `assets/cenas`, com a medida em `dados/gente.json`.

```
export KIT=/caminho/kravenox-jogar/kit-kravenox/herois/fonte
$PY gente.py --quem=lira --saida=/tmp/g/lira.png --passo=0.04 --am=7 --u=60      # rascunho, uns 20 s (--rosto chega perto)
$PY gente.py --quem=lira --saida=/tmp/f/lira.png --passo=0.026 --am=26 --u=112   # final, um a dois minutos
python3 gente_acabamento.py /tmp/f lira && python3 ../ajustar_imports.py         # e importar de novo no Godot
```

- Para pôr mais alguém: uma função em `gente.py`, uma linha em `CENA_GENTE` (`scripts/jogo.gd`) e as falas em
  `../historia/cenas.txt`. O teste `testes/conversas.gd` acusa quem estiver sem rosto, sem medida ou sem nome em inglês.
- Quem segura alguma coisa na mão direita aparece espelhado no jogo, para o objeto não sair da tela.

## As coisas da loja (25/12/2026)

- `skins3d.py`: as skins esculpidas do Kravenox. Uma função por skin (`gelo`, `ouro`, `reiouro`...), registrada em `SKINS`. Tira a foto de frente, na medida
  exata de `assets/arte/kravenox.png` (100 pontos por unidade), e os nove quadros do andar (`posa()` calcula o passo por cima do esqueleto do kit).
- `desenhos.py`: o que vai gravado na pele (vitral, letras inventadas, constelações, a página do livro, escamas). Sai em `desenhos/`; `desenho()` projeta no corpo.
- `trajes_familia.py`: a escultura aprovada de cada companheira com outras cores (`TROCAS` diz que matiz vira qual). Os do Thornox saem de
  `skins3d.py --skin=thornox-ossos`.
- `familia_corre.py`: a corrida de quem luta ao lado do Kravenox (cinco pessoas, dez formas, seis trajes), com a escultura e o esqueleto do kit e o mesmo
  passo de `skins3d.py`. `familia_corre_acabamento.py PASTA` junta as tiras em `assets/irmaos/corre/` e grava a medida e o passo em `dados/enfeites.json`, chave
  `corre`. Conferir com `testes/cronicas.gd -- --parte=corrida`.
- `mascotes.py` e `caminhos.py`: um mascote ou um piso por função. Os pisos entram em `assets/lajes/mundo-31.png` a `34.png` por `lajes_folha.py`.
- A função `original` de `skins3d.py` é o Kravenox sem skin. Dela só se usa a corrida (`assets/skins/original/anda.png`): a figura de frente continua a
  aprovada, `assets/arte/kravenox.png`.
- `skins3d_acabamento.py PASTA`: recorta tudo, põe o contorno de luz nos passos e grava em `assets/skins`, `trajes`, `mascotes` e `dados/enfeites.json`.

```
export KIT=/caminho/kravenox-jogar/kit-kravenox/herois/fonte
$PY skins3d.py --skin=ouro --frente=/tmp/k/ouro.png --uf=45 --af=8                                          # rascunho, uns 20 s
$PY skins3d.py --skin=ouro --frente=/tmp/k/ouro.png --anda=/tmp/k/ouro-a                                     # final, uns 3 min
$PY trajes_familia.py --quem=lyra --traje=ouro --forma=6 --saida=/tmp/k/trajes/lyra-ouro.png
$PY familia_corre.py --quem=thornox --forma=0 --saida=/tmp/k/corre/thornox-0 --passo=0.034 --larg=10 --alt=9.2 --cz=3.6      # uns 2 min
python3 familia_corre_acabamento.py /tmp/k/corre
$PY mascotes.py --quem=corvo --saida=/tmp/k/mascotes/corvo.png --tam=420
python3 skins3d_acabamento.py /tmp/k && python3 ../ajustar_imports.py       # e importar de novo no Godot
$PY auras3d.py --aura=gelo,ouro --saida=/tmp/a && $PY auras3d.py --moldura=vitral --saida=/tmp/a                # uns 20 s por aura
python3 auras3d_acabamento.py /tmp/a && python3 ../ajustar_imports.py
$PY $KIT/../../criaturas/fonte/ceu.py corvo --saida=/tmp/k/mascotes/corvo.png --passo=0.012 --w=720 --h=720 --am=20 --lado=-34 --cima=2 --vista=2.66 --alvo=0,-.06,.50 --luz=0.8
```

- Skin nova: a função aqui, o nome em `SKINS_3D` (e em `SKINS_COM_COROA`, se tiver coroa) e a linha em `LOJA_ITENS`, no `jogo.gd`. O teste `testes/loja.gd` acusa o
  que faltar.
- `auras3d.py` e `auras3d_acabamento.py`: as 16 auras e as 6 molduras (26/12/2026). Cada aura é uma função que esculpe quatro partes: `sigilo` (o círculo do
  chão, visto de cima), `a` (a peça em pé, em volta dele), `b` e `c` (as que voam). O acabamento junta as quatro numa imagem de 384 x 256 em `assets/auras/`, e as
  molduras saem em `assets/molduras/` (176 x 176, com o quadro no miolo de 149). No `jogo.gd`: `AURAS` diz quantas peças, como voam e para que lado gira;
  `desenhar_aura()` é chamada antes e depois do Kravenox, e `desenhar_moldura()` nos quadros com poder. Aura nova: a função, a linha em `AURAS` e a de `LOJA_ITENS`.
- O corvo saiu de `kit-kravenox/criaturas/fonte/ceu.py corvo` (o de `mascotes.py` tinha a asa cortada e está em `antes/`). Depois do acabamento, `corvo_luar.py`
  põe o contorno de luar, sem o qual ele some no fundo escuro.
- `pintar_skins.py` fazia as skins de pontos. Todas foram esculpidas em 25/12/2026; ele fica como registro.
- `interface3d.py` e `interface3d_acabamento.py PASTA [nomes]`: os ícones da interface e os Ecos (26/12/2026), em `assets/ui/ic_*.png` e `assets/ecos/`. Ícone
  novo: a função com `@ic`, rodar com `--qual=nome --saida=PASTA --px=768 --am=20` e o acabamento.
- `salas3d.py` com `salas3d_acabamento.py PASTA`: os chãos, colunas, portas e torres dos modos, em `assets/salas/`. Com `camp_acabamento.py PASTA`: a clareira
  e as construções do Acampamento, em `assets/camp/`; ele imprime `CAIXA_OBRA`, que se cola no `jogo.gd`.
- Depois de arte nova: `--import`, `python3 ferramentas/ajustar_imports.py`, `--import` de novo.
