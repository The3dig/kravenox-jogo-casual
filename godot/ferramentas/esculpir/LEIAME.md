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
