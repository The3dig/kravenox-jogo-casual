# Kravenox Plataforma

O Rone (26/12/2026): "pegar o jogo de plataforma no github, olhar todo material que temos em todos os repositórios, inclusive dos outros jogos mmo e quadros, e usar para refazer esse jogo". Depois de jogar a fase 1: "ficou top", "faz ele inteiro agora, jogo grande", e "não quero a versão antiga, quero essa". No ar fica só este jogo, em `kravenox-jogar/plataforma/`; cada fase entra lá assim que fica pronta e testada.
**Só a Plataforma pode ser mexida**: MMO, Quadros, RPG 2D e os outros são só para copiar.

## A ideia

- **O jogo dele, com a arte dos outros jogos.** A vitalidade cai sem parar e cristal recarrega; ovos de poder (lâmina, centelha, maldição), moedas e loja; em cada lugar um chefe; música original do Kravenox 2D; instala no iPhone pelo Safari. Tudo esculpido em 3D, sombrio.
- **A história do Livro I, na ordem, em 16 fases** (`NOMES` em `jogo/textos.js`). As falas são do livro (repositório `kravenox`, ramo `x/livros-reino-quebrado`). Ponto ambíguo do livro não se define sem perguntar a ele. A Erya fica para o Livro II.
- **Os outros pelo caminho:** Lira (3), Thornox (4), Lyra (7), a Mãe (8), Seraphyne (9 e 10), o Pai (14). Dois andam e lutam ao lado (`junto`), e um aliado pode ser chamado pelo retrato.
- **Ele evolui:** as dez formas do kit, cada uma com um poder (`PODERES`). Três memórias por fase, com o texto do livro.
- **Todo chefe tem lugar alto para fugir** (ele pediu depois da Larva-Mãe).

## Como sai uma fase

Precisa de Python com `bpy numpy scipy scikit-image pillow` em `/home/user/ferr/bl/bin/python` e do kit (`kravenox-jogar`, ramo `claude/new-session-7fm2ni`, pasta `kit-kravenox`).

1. `fases/faseN.py` desenha a fase com as peças de `fases/obra.py` (chão, fosso, chaminé, arena, vento, água, correntes...) e grava `N.txt` (mapa) e `N.json` (quem mora nele). As falas, cores e música ficam em `FASES[N]`; o chefe em `jogo/chefes.js`; o que cada lugar tem de diferente em `jogo/lugares.js`.
2. `esculpir/fila.sh [n]` deixa n trabalhadores esperando; `esculpir/enfila.sh N` põe a fase na fila: camada do meio, objetos e os pedaços de 16 x 15 casas (uns 10 min por fase em 4 núcleos). As figuras: `esculpir/boneco.py`. Se um pedaço faltar, o `.log` dele diz por quê.
3. `python3 monta_fase.py N` junta as fases 1 a N em `build/` (as de cima aparecem no mapa como "em construção").
4. Testes, sem navegador: `testa_alcance.js N [forma]` (dá para chegar em tudo?), `testa_chefe.js N [vezes]` (um robô de reflexo humano luta), `testa_fluxo.js N PASTA [deitado]` (a fase do menu ao fim, com fotos), `testa_controle.js`, `fotos_fase.js`, `folha_fotos.py`.
5. `./leva.sh "mensagem"` leva `build/` para a pasta que vai ao ar, e só para ela, depois de conferir que ninguém mexeu lá. O aplicativo instalado baixa por trás e troca sozinho no menu (`sw.js`, `version.json`).

O que isso não testa: o WebGL e o som de verdade, e o Safari. Esses só no iPhone.

## O jogo (`jogo/`, sem biblioteca)

`textos.js` (palavras, fases, loja), `base.js` (WebGL em lote, som, dedos e controle), `ui.js` (placar, botões, falas, menus, mapa e loja num canvas por cima), `mundo.js` (física, golpes, coisas), `bichos.js`, `chefes.js`, `poderes.js` (formas e aliados), `lugares.js` (vento, água, escuro, feixes, correntes, companheiros), `desenho.js`, `jogo.js`. Deitado ou em pé. Grava em `localStorage`.
