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
