# Kravenox: Quadros do Cisma — para continuar numa conversa nova

Resumo de tudo o que foi feito até 7/11/2026, para continuar o trabalho numa
conversa nova sem perder nada. Leia inteiro antes de mexer.

## Onde está a ponta de cada coisa (1/1/2027)

Várias conversas do Rone trabalham ao mesmo tempo. Ele pediu os três jogos "alinhados" (28/12) e que as conversas do MMO e do jogo casual continuem daqui (1/1).

| O quê | No ar | Código | Quem cuida |
|---|---|---|---|
| Quadros do Cisma | `quadros/`, versão 2026-12-26c | este repositório, `godot/`, ramo `claude/new-session-7fm2ni` | esta conversa |
| Kravenox: Irmãos Espinhos (a Plataforma) | `plataforma/`, 16 fases, completo | este repositório, `plataforma/` (o ramo `claude/plataforma-refeita` já está junto aqui) | feita no canal "plataforma", sobre o começo desta conversa |
| Reino Quebrado Online (MMO) | `mmo/` | `The3dig/Dancer-ragnarok-`; o ramo certo está no alto do `ESTADO.md` de lá | a conversa "Mundo Quebrado MMO" |
| Desenhos para o MMO | | `The3dig/kravenox-jogar`, ramo `claude/new-session-7fm2ni`, `kit-kravenox/` | esta conversa esculpe; a do MMO põe no jogo |
| RPG 2D | `rpg/` | | ninguém: não se mexe |

- **Publicar em `kravenox-jogar`:** partir sempre da `main` recém-buscada e trocar só a pasta do seu jogo. O `mmo/` muda várias vezes por dia.
- **Já entregue ao MMO, não refazer:** 42 peças do nível 20 dos seis heróis, os capacetes em 3D e os dez ícones da janela de chefes (1/1/2027, `kit-kravenox/icones-chefes/`, no ar desde a versão 507). Equipamento por herói das faixas 40, 60 e 85: só se o Rone pedir.
- **27 peças fora do jogo de propósito:** as das regiões, do Abismo Carmesim e do Rei do Vazio, de 26/12. O `ESTADO.md` do MMO registra o motivo, nas palavras do Rone: "equipamento não pode ser genérico senão perde a graça". Não são esquecimento, e não se faz mais peça que sirva a qualquer herói.
- **Montarias:** a amostra esculpida é o Corcel de Cinzas (1/1/2027, `kit-kravenox/montarias/`). As outras oito só depois do sim do Rone.
- **Chefes do kit `mvps`:** dez figuras entregues em 2/1/2027 (`kravenox-jogar/kit-kravenox/mvps/`, com `LEIA-ME.md` e `fonte/`). Quem encaixa no MMO é a conversa dele. Para fazer outra figura em pé, partir de `mvps/fonte/figura.py`.
- **Capas da história:** dez, em 2/1/2027, só no repositório privado (`kravenox/arte/capas-historia/`). O que elas mostram não se descreve em lugar público.
- **Páginas do livro do MMO:** vinte pinturas, em 2/1/2027, na mesma pasta privada das capas, com a oficina (`fonte/pecas.py`) e uma cena por arquivo. Também não se descrevem em lugar público.

## Quem é o Rone e como ele trabalha

- Projeto pessoal do Rone (fora do trabalho). Tudo em **português**: texto,
  nomes de arquivo, commits.
- Joga no **iPhone**. Usa o jogo pelo Safari e, a partir de segunda (9/11),
  como app instalado pelo **AltStore** num Mac emprestado.
- **Sem gastar internet:** a franquia dele acabou por causa do jogo. Nada pode
  baixar coisas grandes a cada abertura. O jogo tem que abrir e funcionar
  **sem internet**.
- **Tudo grátis:** não vai pagar a conta da Apple (US$ 99/ano) nem pôr
  anúncios agora (não compensa).
- Gosta de ver resultado no celular, com prints. Responder curto e claro.
- Regras do repositório `The3dig/kravenox` (CLAUDE.md de lá): o livro é o
  cânone; **toda mudança de rumo entra em `decisoes.md`** e a versão anterior
  fica guardada; nunca apagar material.
- **Não copiar o jogo de referência** (Turnaround Adventure): só a ideia de
  gênero (quadros que o personagem percorre, loja, ondas). Arte, nomes e
  conteúdo são do universo Kravenox.

## Repositórios

| Repositório | O que tem | Branch |
|---|---|---|
| `The3dig/kravenox-jogo-casual` | **o jogo** (Godot 4.7.2 em `godot/`) | `claude/new-session-7fm2ni` (ainda não foi para a `main`) |
| `The3dig/kravenox-jogar` | o site publicado (GitHub Pages): raiz = Cratera do Cisma, `rpg/`, `plataforma/`, `quadros/` = este jogo | `main` (publicação direta) |
| `The3dig/kravenox` | livro, universo, artes, Cratera do Cisma (fonte) | `claude/jogos-offline` (falta juntar na `main`) |
| `The3dig/Gibi-kravenox-` | bíblia e roteiros do gibi | só leitura |

- Jogar no navegador: https://the3dig.github.io/kravenox-jogar/quadros/
- App de iPhone (.ipa, sem assinatura): https://github.com/The3dig/kravenox-jogo-casual/releases/tag/app-iphone
  (montado sozinho pelo workflow `.github/workflows/app-iphone.yml` a cada push em `godot/**`).
- App de Android de teste (.apk): https://github.com/The3dig/kravenox-jogo-casual/releases/tag/app-android
  (montado sozinho por `.github/workflows/app-android.yml`, Android 16 / API 36).

## O jogo hoje

Tudo em `godot/scripts/jogo.gd` (um nó só, desenho em `_draw()`).
Versão atual em Ajustes: **2026-12-26c** (site e apps), com a segunda caça a defeitos (todos os dedos valem, controle que acompanha o dedo, progresso mais seguro), os modos e o Acampamento refeitos, ícones e Ecos esculpidos, auras e molduras esculpidas, a família correndo em 3D, as Crônicas em quadros, as conversas do livro antes de cada capítulo, com os mundos de cara nova, a família de cinco e cinco mapas (ver `decisoes.md`) (códigos de beta tester por pessoa: godot/ferramentas/codigo_beta.py) (português e inglês: dicionário em godot/dados/en.json, função tx()) (Loja do Apoiador: 7 toques na versão em Ajustes liberam tudo para testar) (constante `VERSAO`).
Branch de trabalho desde 9/11: `claude/new-session-7fm2ni` (saiu da
`claude/kravenox-ultima-fogueira`).

- **Mecânica:** o Kravenox anda sem parar por um caminho de quadros; cada quadro
  guarda um poder comprado na loja; ao pisar, o poder dispara. Arrastar itens
  da loja para os quadros (ou tocar e tocar); item igual do mesmo nível funde
  (até nível 5).
- **Poderes (10):** Garras, Espinhos Vorazes, Raio da Essência, Esmagamento,
  Rasgo do Abismo, Cristal de Vida, Passo Predador (pula 2 quadros por nível;
  só o quadro onde cai dispara), Corrida do Cisma (nível n: corre 2n× por 2n
  casas, todas disparam), Escudo de Espinhos (escudo azul por cima da vida),
  Fonte de Essência. Liberados aos poucos (`ITEM_DESDE`).
- **Monstros:** Larva da Essência, Sentinela Esférica, Verme de Dentes (nome
  provisório), Sentinela do Vazio, Raiz Rastejante, Eco Faminto, Fragmento
  Errante, Soldado de Pedra, Servo do Primeiro. Chefes: Larva-Mãe, Sentinela
  sem Rosto, A Coisa que Dormia, O Primeiro Devorador, O Rei do Vazio, Thornox, Caos (cap. 43) e O Primeiro
  Irmão (cap. 46).
  Desde 23/12 são esculpidos em 3D (Blender) por `godot/ferramentas/esculpir/`
  (tem LEIAME); as artes antigas estão em `esculpir/antes/`.
- **Equilíbrio (23/12):** `custo_troca()` (trocar encarece a cada vez), `rende()`
  (tanto por fase da Fonte e afins), `renda_monstros()` e `acompanha()` (os
  monstros seguem parte da vantagem de conta forte), `raiva_n` (Raiva do Cisma:
  +8% de dano por derrota seguida). Medir com
  `ferramentas/testes/`: `esperto.sh` (robô que joga como gente), `eco.sh`
  (de onde vem o cristal) e `bal2.sh` (campanhas inteiras).
- **Estrutura:** 76 capítulos (35 do Livro I + 41 do Livro II, títulos do RPG)
  em 19 mundos de 4. Cada capítulo: 4 fases (a 4ª com chefe) + **fase bônus**
  (monstros atacam uma torre no meio; se aguentar, fragmentos extras).
- **Caminhos crescem:** 8 quadros no mundo 1 até 20 no fim
  (`CAMINHO_DO_MUNDO`, `FORMAS`).
- **Modo Pesadelo** (libera após o Mundo 1): monstros ×1,8 vida e ×1,4 dano,
  fragmentos em dobro, progresso separado (`feitos_p`, `liberado_p`).
- **Telas:** abertura → início (Poder, fragmentos, Normal/Pesadelo, capítulo
  com setas sobre a ilustração do mundo, Começar/Continuar, Presente do dia,
  Missões do dia, Baús dos mundos, "Fora" = fragmentos que juntam até 12 h,
  barra de abas Melhorias · Bestiário · Batalha · Mundos · Ajustes) → mundos
  (ilustração de cada mundo + 4 capítulos) → capítulo.
- **Tela do Kravenox** (toque no rosto dele): Poder, nível (1 + soma das
  melhorias), 10 formas do livro (Despertar Frágil … Soberano do Reino
  Quebrado) que mudam a cor da aura, atributos, cartas Vida/Ataque/Defesa/
  Crítico, Formas, 12 Conquistas, Bestiário.
- **Melhorias permanentes (7):** vida, essência inicial, força, passo, sorte,
  defesa, crítico — compradas com fragmentos.
- **Progresso salvo** em `user://progresso.json` (no navegador vai para o
  IndexedDB). **Continuar de onde parou:** entre as ondas e a cada compra o
  jogo grava a partida (`prog["partida"]`, com o modo); ao recarregar, a tela
  inicial mostra CONTINUAR (inclusive fase bônus).
- **Tela de carregamento do site** (23/12): `ferramentas/web/carregando.html`, com peças
  fotografadas do próprio jogo (`pecas.gd` + `pecas.py`, em `web/tela/`). Se a tela de
  título mudar, refazer as peças. Arquivo guardado no celular tem que ter a impressão
  digital no nome (`versionar.py`): sem isso, quem já joga nunca recebe o novo.
- **Abertura animada** (23/12): `desenhar_cine()` e `cine_*` em `jogo.gd`, imagens em
  `godot/assets/cine` (`ferramentas/cinema.py`), trilha em `ferramentas/musica/abertura.py`.
  Se mudar a cena, suba `CINE` para todos verem a nova uma vez. Para gravar em vídeo:
  `ferramentas/loja/video.sh PASTA cine 19.6`.
- **Mundos** (24/12): cada um tem a sua laje em `godot/assets/lajes/mundo-NN.png` (três variações, feitas por
  `ferramentas/esculpir/lajes.py`), o seu clima (`CLIMA`) e a sua luz (`LUZ_MUNDO`). `mapa_da_tela()` diz qual
  mapa está aberto: 1 a 19 são os mundos, 20 a 24 os mapas da família.
- **A família** (24/12; no código continua "irmãos"): seção "os irmãos" no fim do `jogo.gd` (`IRMAOS`, `PASSOS_IRMAO`, `poder_irmao`,
  `comecar_irmaos`, `desenhar_irmaos`), `tela == "irmaos"`, `tipo_partida == "irmaos"`. Progresso em
  `prog["irmaos"]` (`v` vitórias, `c` chefes, `p` usos do poder, `s` Pesadelo, `m` mapa, `f` forma) e
  `prog["irmao"]` (quem vai junto). Figuras em `assets/irmaos`, feitas por `ferramentas/figuras_irmaos.py` a
  partir dos modelos de `kravenox-jogar/kit-kravenox/herois`. São cinco desde a 24b: Thornox (depois do cap. 6),
  Lyra (10), Seraphyne (18), Erya (50) e a Mãe (55). Quem já tinha passado do 50 recebe as duas por `irmaos_ini2`.
  Para pôr mais alguém: figuras, uma linha em `IRMAOS`, uma laje, um cenário e uma música; a tela usa até 17
  imagens de uma vez, e o limite de `tex_irmao` é 24 (abaixo disso aparece um retângulo branco).
- **O RPG 2D não entra aqui e não se mexe nele** (Rone, 24/12): é um jogo à parte.
- **Os personagens são os mesmos nos três jogos, sem refazer desenho** (Rone, 25/12). Antes de desenhar alguém, ver se já existe
  em `kravenox-jogar/kit-kravenox` (`evolucoes`, `herois`, `criaturas`, `personagens`). Se não existir: o livro primeiro, as cores
  do RPG 2D depois, e o desenho novo vai para o kit.
- **Loja (25c):** catálogo em `LOJA_ITENS` e `TEMPORADAS` (`jogo.gd`); o que aparece em cada aba sai de `blocos_loja()`, usado pelo desenho e pelo
  toque; item em tela cheia: `ficha`. Compra: `comprar()` → `cobranca.gd` → `entregar()`. Hoje **nada é cobrado** (`COMPRAS_LIGADAS := false`): o app
  esconde o que é pago e o site mostra "Em breve". Teste do dono: 7 toques na versão. Teste automático: `testes/loja.gd`. Lista para as lojas:
  `python3 lojas/produtos.py` → `lojas/produtos.md`. **Regra: nada à venda dá vantagem; baú nunca é vendido.**
- **Volta do Passe (25c):** `dia_da_volta()`; o pago volta avulso 90 dias depois da temporada, a skin grátis entra nos baús (`skins_do_bau()`).
- **Item novo na loja:** uma linha em `LOJA_ITENS` (com `"desde"` para aparecer num dia), a arte (`esculpir/LEIAME.md`) e o inglês em `dados/en.json`.
- **História em sequência (25c):** `assistir_historia()`, nas Crônicas; guarda onde parou em `prog["serie_cap"]`.
- **Conversas do livro (25a):** antes de cada capítulo, uma conversa com falas do livro. Falas em
  `godot/ferramentas/historia/cenas.txt` → `python3 cenas.py --livro=PASTA` confere com o livro e grava
  `dados/cenas.json` e `cenas-en.json`. No `jogo.gd`: `CENA_GENTE` (quem tem rosto), `talvez_abrir_cena()`, `andar_cena()`,
  `desenhar_cena()`. Salva em `prog["cena_ate"]` (último capítulo visto) e `prog["cenas"]` (ligado). Rostos em `assets/cenas`,
  feitos por `godot/ferramentas/esculpir/gente.py`; teste: `testes/conversas.gd`.
- **Música:** trilhas do RPG (`godot/musica/*.ogg`: reino, abismo, batalha,
  chefe, espinhos, vitoria, gameover), com fade. Efeitos do Cratera do Cisma
  (`godot/sons/`).
- **Visual:** fundo = pintura da Cratera; quadros de pedra pré-pintados;
  Kravenox em pixel art com 4 passos (o andar com a estátua 3D foi rejeitado);
  ilustrações dos mundos em `godot/assets/mundos/` (pintadas por
  `godot/ferramentas/pintar_mundos.py`; mundos 1, 2 e 8 usam as pinturas
  oficiais); letras Cinzel e Alegreya Sans.

Origem de cada arte: `versoes-antigas/python/assets/LEIAME.md` (pinturas) e
`godot/ferramentas/esculpir/LEIAME.md` (monstros e chefes em 3D).
Histórico de decisões: `decisoes.md` (raiz deste repositório).

## Evoluções de 9/11 (pesquisa de jogos parecidos)

Tudo de `ideias-evolucao.md` entrou (ver `decisoes.md`). Onde fica no código
(`jogo.gd`): constantes `SINERGIAS`, `LENDARIAS`, `BENCAOS`, `TRACOS`,
`PACTOS`, `REGRAS_DESAFIO`, `ECOS`, `CONSTRUCOES`, `NOVIDADES` no topo; a
lógica na seção "evoluções de 9/11/2026" e as telas novas em "telas novas"
(fim do arquivo). `tipo_partida` = capitulo / abismo / desafio. Cada sistema
aparece num capítulo (`liberou(id)`, tabela `NOVIDADES`). Trechos do livro
para Crônicas e eventos: `godot/dados/trechos.json`, gerado por
`godot/ferramentas/extrair_trechos.py` a partir do RPG.
Robô: `-- --robo --abismo --cap=20` e `-- --robo --desafio --cap=30` testam
os modos novos.

## Aba Modos (9/11)

Horda, Colosso, Refúgio e Caçada: seção "modos especiais" no fim do
`jogo.gd` (`comecar_modo`, `atualizar_esp`, `desenhar_esp`, `tela ==
"especial"`, `tipo_partida == "especial"`). Recordes em `prog["modos"]`.
Uma música do RPG por mundo: `MUSICA_MUNDO`.
Sobre vender: a conta da Apple custa ~R$ 550/ano; precisa de ~130-150
pessoas pagando R$ 5. Sugestão dada: testar antes no Google Play (US$ 25 uma
vez) ou itch.io (grátis).

## MMO (não é deste jogo)

O MMO "Reino Quebrado Online" é de outra conversa. Em 10/11 ele foi copiado
para o repositório próprio `The3dig/kravenox-mmo` (falta ligar o GitHub Pages
e, depois, tirar a pasta `mmo/` do `kravenox-jogar`). **Isso fica com a
conversa do MMO**: esta conversa não mexe mais nele. Ao publicar o Quadros,
se a `main` do `kravenox-jogar` tiver mudado, juntar com merge (sem forçar).

## Como trabalhar no jogo

Ferramentas usadas na nuvem (baixar de novo numa sessão nova):

```sh
# Godot 4.7.2 (Linux)
curl -sSL -o g.zip https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip && unzip g.zip
# modelos de Android (o da Web já está no repositório: godot/motor-web/web_nothreads_release.zip)
python3 godot/ferramentas/baixar_modelo.py android_debug.apk,android_release.apk ~/.local/share/godot/export_templates/4.7.2.stable
GD=./Godot_v4.7.2-stable_linux.x86_64
cd godot && $GD --headless --import        # depois de mudar artes
```

- **Testes prontos:** `godot/ferramentas/testes/` (macacos, robôs, saves
  estragados, online, atualização no navegador). Rodar antes de publicar.
- **Temporadas do Passe:** a 3 (A Biblioteca do Fim) já está pronta e abre
  sozinha em 16/1/2027; acaba em 14/2. Para fazer a 4: skins em
  `godot/ferramentas/pintar_skins.py`, itens com `"temp": 4` em `LOJA_ITENS` e a
  trilha em `TEMPORADAS` (no `jogo.gd`), textos em `dados/en.json`.
- **Imagens e vídeo de divulgação:** `godot/ferramentas/loja/` (`fotos.gd` +
  `prints.js` para as imagens; `video.sh` + `legendas.js` + `monta-video.sh`
  para o vídeo).
- **Testar sem tela (robô):** `$GD --headless -- --robo` joga os capítulos em
  sequência, compra melhorias e imprime `ROBO cap N: venceu/perdeu ... bônus`.
  `-- --robo --cap=60` começa no 60 com melhorias no máximo.
- **Prints:** rodar um script `-s teste.gd` com
  `xvfb-run -a -s "-screen 0 600x900x24" $GD --rendering-driver opengl3 -s teste.gd`
  e salvar `root.get_texture().get_image().save_png(...)`.
- **Publicar no site:** `GODOT=$GD godot/ferramentas/publicar.sh <clone do kravenox-jogar>`
  e depois commit + push na `main` do `kravenox-jogar`. O script exporta, dá
  nomes com impressão digital (`versionar.py`), gera o `sw.js` e copia para
  `quadros/`.
- **Testar no navegador:** servir o `kravenox-jogar` em `http://localhost:PORTA`
  e usar o Chromium do Playwright (390×780 ou 390×844 com
  `deviceScaleFactor: 3`). `pkill -f "http.server ..."` mata o próprio shell:
  matar o servidor pelo PID.
- **Commits:** em português, terminando com
  `Co-Authored-By: Claude ...` e `Claude-Session: ...` (o ambiente informa).

## Sem internet (muito importante)

Guia completo: `The3dig/kravenox` → `jogos/JOGAR-SEM-INTERNET.md`.

- Godot na Web **sem o PWA do Godot** (`progressive_web_app/enabled=false`).
- `versionar.py` renomeia `index.wasm/js/pck` com hash e gera `sw.js` a partir
  de `sw-modelo.js`: arquivos grandes saem do cache. Desde 23/12 a página
  também é guardada já na primeira visita, e a versão nova entra na primeira
  abertura com internet depois de publicada (testado com
  `atualiza.js`: progresso, skin e conta continuam iguais).
- Versão nova baixa só o pacote (~10 MB); o motor (17 MB, 5 MB comprimido) e
  as músicas (`mus-*.m4a`, uma por vez) ficam guardados.
- O motor da Web é compilado só com o que o jogo usa:
  `godot/motor-web/montar.sh`. Precisa de `deprecated=yes` (sem isso o jogo
  não abre, porque usa `Color8`).
- `quadros/index.service.worker.js` = cópia do `sw.js` (para aparelhos que
  tinham o service worker antigo do Godot).
- A raiz (Cratera do Cisma) foi convertida do mesmo jeito à mão;
  RPG e Plataforma: página e `version.json` com prazo de 2,5 s.
- Resolução limitada a 2x (script no `head_include` do `export_presets.cfg`).

## O Safari que "reiniciava" o jogo (corrigido em 23/12, falta o Rone confirmar)

- Causa provável: o Godot na Web guarda cada música tocada na memória para
  sempre (medido: de 13 para 34 MB só ao abrir, e crescendo a cada mundo).
- Correção: na Web as músicas tocam por um tocador próprio
  (`godot/ferramentas/musica-web.js`, `window.kxMus`), fora do pacote, com uma
  ou duas na memória por vez. No app continuam no pacote.
- Proteção que continua: a partida é gravada na hora em que a onda acaba.

## App de iPhone grátis (AltStore no Mac)

- Preset "iOS" no `export_presets.cfg` (só gera o projeto do Xcode; team ID
  falso `KRAVENOX00`; compressão ETC2/ASTC ligada; ícone `icone-1024.png`).
- O workflow compila sem assinatura num Mac do GitHub e publica
  `Kravenox-Quadros-do-Cisma.ipa` (28 MB) na release `app-iphone`.
- Passos para o Rone: AltServer (altstore.io) no Mac → Install AltStore no
  iPhone pelo cabo com o Apple ID → confiar no perfil (Ajustes → Geral → VPN e
  Gerenciamento de Dispositivos) → Modo de Desenvolvedor se pedir → baixar o
  .ipa no Wi-Fi → AltStore → My Apps → + → escolher o arquivo. Renovar a cada
  7 dias (AltServer aberto no mesmo Wi-Fi). Progresso do app é separado do
  site.
- **Não foi testado num iPhone de verdade** — pode precisar de ajuste.

## Pendências

- [ ] O Rone confirmar no iPhone: tela cheia sem tarjas, músicas novas e se o
      Safari parou de reiniciar.
- [ ] Pedido de conta depois da 1ª vitória (antes era na entrada): o Rone
      dizer se prefere como está.
- [ ] Mundos 10 e 13 usam cenários compostos com as outras pinturas; se o Rone
      fizer as imagens próprias (pedidos em `pedidos-de-arte/`), é só trocar.
- [ ] Lojas: ver `lojas/PARA-PUBLICAR.md`.
- [ ] "Verme de Dentes" é nome provisório (no livro não tem nome).

## Histórico rápido do que mudou de rumo

1. Fogueira em HTML → 2. Quadros em Python (pygame) → 3. Godot 4.5 (só ele
agora; Python e HTML em `versoes-antigas/`) → artes detalhadas (recortes das
estátuas 3D e pinturas) → andar volta a ser pixel art → capítulos/mundos/
melhorias → caminhos por mundo e crescentes → Escudo, fase bônus, salto,
Corrida → sem internet → tela inicial nova, mundos ilustrados, Pesadelo →
tela do Kravenox e conquistas. Detalhes e motivos em `decisoes.md`.
