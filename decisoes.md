# Decisões

## 2026-11-02: de fogueira em HTML para quadros em Python

- **Era:** "A Última Fogueira", em HTML, com o personagem parado no centro
  defendendo uma fogueira e o jogador tocando nos monstros.
- **Passou a ser:** "Quadros do Cisma", em Python (pygame). O Kravenox anda
  sem parar num anel de quadros e ativa o poder de cada quadro onde pisa.
  Os poderes vêm de uma loja embaixo, com custo. Os monstros são os do livro
  e do gibi, com os sprites que já existem.
- **Por quê:** o Rone pediu Python, nada de HTML, e o mesmo estilo do jogo de
  referência (quadros que o personagem percorre).
- A versão anterior ficou em `versoes-antigas/fogueira-html/`.

## 2026-11-02: versão em Godot 4.5

- **Era:** só a versão em Python.
- **Passou a ser:** a versão em Python continua, e a mesma versão foi passada
  para Godot 4.5 (`godot/`), no mesmo padrão do Cratera do Cisma
  (Compatibility, exportação Web, modo `--robo`).
- **Por quê:** o Rone pediu o jogo em Godot 4. A mecânica (quadros que o
  Kravenox percorre, loja com custo e ondas) fica; não foi feita cópia das
  fases, dos itens nem da arte do jogo de referência.
- **Mudança nas duas versões:** o Kravenox ganhou uma mordida básica, e os
  monstros aceleram depois de 20 s de onda. Sem isso, um tabuleiro só com
  cura e velocidade deixava a onda sem fim.

## 2026-11-02: visual com as artes detalhadas

- **Era:** sprites de pixel art (do Cratera do Cisma e do RPG), fundo
  vermelho liso e interface de cores claras.
- **Passou a ser:** recortes das estátuas 3D e das pinturas conceituais,
  fundo com a pintura da Cratera do Cisma, interface escura de fantasia
  sombria (pedra, roxo do Vazio, ouro velho).
- **Por quê:** o Rone achou os desenhos infantis e pediu o nível de detalhe
  das artes 3D.
- **Monstros:** saíram a Sombra, os Devoradores e A Coisa que Dormia (não têm
  arte detalhada ainda). Entraram o Verme de Dentes (nome provisório: no
  livro ele ainda não tem nome) e, como chefes, a Sentinela sem Rosto
  (onda 10) e o Thornox (onda 15, como no Cratera do Cisma).
- Os sprites antigos continuam em `assets/` e `godot/assets/`.

## 2026-11-02: o andar do Kravenox volta a ser o de antes

- **Era:** o Kravenox da estátua 3D, uma imagem só que balançava ao andar.
- **Passou a ser:** os 4 quadros de passo do Cratera do Cisma (pixel art),
  como na primeira versão. Monstros, fundo e interface continuam com as artes
  detalhadas. O recorte da estátua (`assets/arte/kravenox.png`) segue em uso
  na tela de fim de jogo.
- **Por quê:** o Rone achou o andar novo horrível e preferiu o anterior.

## 2026-11-02: fica só a versão Godot

- **Era:** duas versões iguais, Python (pygame) e Godot 4.5.
- **Passou a ser:** só a versão Godot é atualizada. A versão Python foi para
  `versoes-antigas/python/` (com a pasta `assets/` que ela usava).
- **Por quê:** a do Godot é a que vai para o celular, e manter as duas
  dobrava o trabalho a cada mudança.

## 2026-11-02: capítulos, mundos e melhorias

- **Era:** uma partida só de 15 ondas, sem tela inicial.
- **Passou a ser:** 76 capítulos (os do livro) em 19 mundos de 4; cada
  capítulo tem 4 fases, a última com chefe. Tela de abertura, tela inicial
  com Jogar, Melhorias, Bestiário e Som, mapa dos mundos, melhorias
  permanentes compradas com fragmentos e progresso salvo. Os poderes e os
  monstros vão sendo liberados aos poucos. Entre as ondas o Kravenox espera no
  meio do anel.
- **Por quê:** pedido do Rone: começar simples, ter evolução a cada missão e
  cobrir os 76 capítulos.

## 2026-11-03: caminhos que crescem, Escudo e fase bônus

- **Era:** caminhos de 12 a 16 quadros desde o mundo 1; 4 fases por capítulo.
- **Passou a ser:** o caminho cresce com os mundos (8 quadros no mundo 1, até
  20 no fim). Novo item Escudo de Espinhos. Depois das 4 fases vem uma fase
  bônus em que os monstros atacam uma torre no meio. No fim da onda o
  Kravenox termina o passo, para um instante e anda devagar até o meio.
- **Por quê:** pedido do Rone (o começo já vinha grande demais, a parada
  estava brusca e ele quis o escudo e a fase da torre).

## 2026-11-05: o jogo volta a ficar guardado no celular

- **Era:** sem cache (desligado em 2026-11-02 para as versões novas
  aparecerem), então o Safari baixava ~42 MB toda vez que o jogo abria. Isso
  acabou com a franquia de internet do Rone.
- **Passou a ser:** service worker próprio que guarda os arquivos, com nomes
  que mudam só quando o conteúdo muda; numa versão nova, só baixa o que
  mudou, e a página sempre confere se há versão nova.

## 2026-11-09: o jogo ganha os sistemas da pesquisa de jogos parecidos

- **Era:** a partida era só comprar, posicionar e fundir poderes; fora dela,
  melhorias, missões, baús e conquistas. Barra de abas: Melhorias ·
  Bestiário · Batalha · Mundos · Ajustes.
- **Passou a ser:** tudo o que está em `ideias-evolucao.md`:
  - **Na partida:** combinações entre quadros vizinhos (Grimório), poderes
    lendários (nível 5 + parceiro), escolha de 1 de 3 bênçãos entre as ondas
    (às vezes uma "sombria"), Encruzilhada no meio do capítulo (trecho do
    livro, onda de elite ou fogueira), monstros de elite (blindado, veloz,
    vampiro, divisor), terreno (fenda, altar, pedra maldita), Fúria do
    Kravenox (golpe em todos, muda com a forma), combo, números de dano maiores
    no crítico, tremor de tela, câmera lenta no chefe, vibração (só no app) e
    "arriscar mais uma onda" depois do bônus.
  - **Fora da partida:** Abismo sem Fim (recorde), Desafio do Dia (regra
    sorteada pela data, sem internet), Pactos do Abismo, Crônicas (trechos
    dos capítulos), nível de caça no Bestiário com a ficha de cada monstro,
    Ecos (companheiros abertos pelos baús), Acampamento (6 construções),
    presente do dia em sequência de 7 dias, presente de volta depois de 3 dias
    fora, e as novidades liberadas uma por capítulo.
  - **Abas:** Bestiário saiu da barra (continua na tela do Kravenox) e entrou
    Acampamento.
- **Por quê:** o Rone pediu para analisar jogos parecidos e fazer tudo o que
  agrega interesse.
- **Ficou de fora de propósito:** o Modo Pesadelo continua (os Pactos somam a
  ele, não substituem, para não mexer no progresso já salvo). O mapa do
  capítulo com bifurcação virou a Encruzilhada, que é mais simples.
- **Inventado (não está no livro):** os nomes das bênçãos, das combinações,
  das lendárias, dos pactos e das construções; os Ecos (luzes da Essência,
  sem ser personagem do livro); a Larva-Mãe e a Sentinela sem Rosto já eram
  invenção do jogo. Os textos das Crônicas e dos eventos saem do RPG
  (`kravenox-jogar/rpg/js`), que adapta o livro, pela ferramenta
  `godot/ferramentas/extrair_trechos.py`.

## 2026-11-09: a versão nova aparece sozinha no ícone do iPhone

- **Era:** o jogo abria sempre a página guardada e só buscava a nova "por
  trás", para valer na abertura seguinte. No iPhone o ícone fixado quase
  nunca fecha de verdade (fica suspenso), então a versão nova não aparecia.
- **Passou a ser:** a página (pequena) é buscada primeiro, com prazo de
  2,5 s; sem internet ou com internet lenta abre a guardada. Ao voltar para
  o jogo depois de 5 minutos ou mais fora, ele confere se há versão nova e
  recarrega. Os arquivos grandes continuam guardados (sem gastar internet).
- **Por quê:** o Rone reclamou que a atualização automática não acontecia.

## 2026-11-09: uma música por mundo

- **Era:** 7 trilhas do RPG; a mesma ("abismo") tocava entre as ondas em
  todos os mundos, e "reino" em todos os menus.
- **Passou a ser:** cada um dos 19 mundos tem uma trilha do RPG que combina
  com ele (floresta, Valdora, biblioteca, estrelas…), tocando na tela
  inicial, no mapa e entre as ondas. Batalha, chefe, vitória e derrota
  continuam iguais; a abertura continua com "reino". Lista em
  `MUSICA_MUNDO` (`jogo.gd`). O jogo ficou ~11 MB maior (baixado uma vez).
- **Por quê:** o Rone achou a música boa, mas repetitiva; escolheu uma por mundo.

## 2026-11-09: aba Modos com quatro jeitos novos de jogar

- **Era:** só capítulos, Abismo sem Fim e Desafio do Dia (estes dois em
  botões na tela inicial). Barra de abas com 5 abas.
- **Passou a ser:** aba **Modos** (6 abas na barra) com:
  - **Horda:** multidões vêm de cima, de baixo e dos lados contra a torre;
    o Kravenox ataca sozinho; 10 ondas, com um poder para escolher entre elas.
  - **Colosso:** o "Gigante do Vazio" (nome do capítulo 17; arte da Sentinela
    do Vazio, tingida) ataca marcando áreas vermelhas; o jogador arrasta o
    Kravenox para desviar e o dano dele cresce com o tempo. 90 s, recorde de dano.
  - **Refúgio:** o Kravenox corre para um quarto; o jogador constrói torre,
    raio, cristal (conserta a porta) e fonte (essência) e reforça a porta até
    o amanhecer (2:30).
  - **Caçada:** anda pela sala arrastando o dedo; parado, ataca sozinho;
    10 salas, chefe na 5 e na 10, poder para escolher a cada sala.
  - A aba também abre o Abismo sem Fim e o Desafio do Dia.
- **Por quê:** pedido do Rone, pensando em publicar o jogo. As ideias são de
  gênero (defesa de quarto, horda, chefe gigante, "Archero"); arte, nomes e
  conteúdo são do Kravenox.

## 2026-11-09: Loja do Apoiador, modos mais espaçados e Horda com o que fazer

- **Loja do Apoiador** (botão "Loja" na tela inicial): só visual e conforto,
  **nada de pagar para ganhar** (pedido do Rone). Pacote do Apoiador (aura
  Coroa Rubra, Eco Estelar, moldura dourada, selo), três auras, Moldura de
  Brasa, Velocidade 3× e Coleta de 24 h. Pacotes de fragmentos e "fragmentos
  em dobro" ficaram de fora de propósito. A compra de verdade ainda não está
  ligada (liga quando o jogo for para a Apple ou o Google); para testar, em
  Ajustes tocar 7 vezes na versão.
- **Modos:** eram liberados nos capítulos 5, 6, 7 e 8; passaram a 5 (Horda),
  10 (Colosso), 15 (Refúgio) e 20 (Caçada).
- **Horda:** era só olhar (o Kravenox atirava sozinho em tudo). Passou a ser:
  ele só alcança quem está perto, o jogador arrasta o Kravenox até a horda e
  usa dois golpes com recarga (Esmagar e Espinhos).

## 2026-11-09: Velocidade 4× e Baú do Dia na loja

- **Era:** o item pago dava Velocidade 3× (perto demais do 2× grátis).
- **Passou a ser:** Velocidade 4× (o botão vai 1× → 2× → 4×; acelerado, o
  jogo dá vários passos pequenos para os tiros não atravessarem os monstros).
  No alto da Loja entrou o **Baú do Dia, grátis**: fragmentos (quase sempre),
  às vezes Fúria pela metade na próxima partida ou um monte grande de
  fragmentos, e raramente (5%) um visual da loja (aura ou moldura).
- **Por quê:** pedido do Rone.

## 2026-11-09: Horda com andar natural e torre sólida; "Fora" vira "Vigília"

- **Era:** na Horda o Kravenox deslizava em linha reta, sempre na mesma
  velocidade, e passava por dentro da torre. O bônus de tempo longe se
  chamava "Fora".
- **Passou a ser:** ele acelera e freia aos poucos, as pernas acompanham a
  velocidade, solta poeira nos passos (vale também na Caçada) e a torre é
  sólida: ele bate e desliza pela borda, tem que dar a volta. O bônus virou
  **Vigília do Kravenox** (e o item da loja, "Vigília de 24 horas").
- **Por quê:** o Rone achou a locomoção artificial e o nome "Fora" ruim.

## 2026-11-09: Horda com controle virtual

- **Era:** o Kravenox ia até o ponto onde o dedo estava (o dedo cobria o
  personagem e o controle parecia artificial).
- **Passou a ser:** controle virtual, igual à Caçada: tocar em qualquer lugar
  e arrastar; ele anda na direção arrastada (com aceleração, poeira e a torre
  sólida da versão anterior).
- **Por quê:** o Rone continuou achando a locomoção ruim.

## 2026-11-09: o Kravenox obedece na hora na Horda e na Caçada

- **Era:** aceleração lenta (~0,3 s até a velocidade cheia) e velocidade
  máxima alta: "demora para responder e depois dá uma corrida".
- **Passou a ser:** responde em ~0,1 s, para rápido ao soltar e a velocidade
  máxima caiu de 230/220 para 195 (passo, não disparada).
- **Por quê:** relato do Rone jogando a Horda.

## 2026-11-09: continuar em outro celular, tutorial curto e política de privacidade

- **Continuar em outro celular** (Ajustes): "Copiar progresso" gera um código
  de texto (o progresso comprimido, ~200 a 800 letras) e "Colar progresso" no
  outro celular troca o progresso pelo do código (pede para tocar de novo
  para confirmar). Sem servidor e sem internet. Pedido do Rone, que tem dois
  celulares.
- **Tutorial curto:** só no capítulo 1 de quem está começando, uma mãozinha
  mostra arrastar um poder, iniciar a onda e fundir. Não trava nada e acaba
  na segunda onda. O Rone pediu que não fosse longo.
- **Política de privacidade:** `kravenox-jogar/privacidade.html` (exigida pela
  Apple e pelo Google): o jogo não coleta nada. Ainda falta um contato.

## 2026-11-10: o jogo em inglês

- **Era:** só em português.
- **Passou a ser:** português e inglês (Ajustes → "Idioma / Language"; na
  primeira vez segue o idioma do celular). Todo texto passa por `tx()` na
  hora de desenhar, com o dicionário `godot/dados/en.json` (português →
  inglês; textos com números viram moldes como "Fase %d de %d"). Nomes em
  inglês: "Kravenox: Schism Tiles", Essence Larva, Void Sentinel, Toothed
  Worm, Giant of the Void etc. Os títulos dos capítulos foram traduzidos
  livremente.
- **Ficou em português:** os trechos do livro (Crônicas e eventos), com o
  aviso "text in Portuguese, the book's language". Traduzir o livro é decisão
  do Rone.
- **Por quê:** para o jogo chegar a mais gente se for para as lojas.

## 2026-11-12: o desafio "Sem Trocas" passa a ser sem trocas de verdade

- **Era:** tirava só a troca grátis; trocar custava 4 de essência (o Rone
  trocou várias vezes e venceu, o que contradizia o nome). E na tela final do
  Desafio e do Abismo os dois botões diziam "Início".
- **Passou a ser:** no "Sem Trocas" a loja não troca (botão apagado: compre o
  que vier). O segundo botão do fim do Desafio e do Abismo virou "Modos".
- **Por quê:** relato do Rone com print.

## 2026-11-12: botão "Mais jogos"

- **Passou a ter:** na tela inicial, ao lado da engrenagem, o botão "Mais
  jogos" abre uma tela com os outros jogos do universo (Cratera do Cisma, RPG,
  Plataforma e o MMO), com o ícone de cada um e "Jogar" (abre o link). Os
  ícones foram copiados dos próprios jogos para `godot/assets/jogos/`.
- **Observação:** o MMO aponta para o endereço novo
  (`the3dig.github.io/kravenox-mmo/`), que só funciona depois que a conversa
  do MMO ligar o GitHub Pages daquele repositório.
- **Por quê:** pedido do Rone.

## 2026-11-12: o jogo fica mais difícil

- **Era:** com bênçãos, acampamento, Fúria e lendárias o Kravenox ficava forte
  rápido; o robô vencia os 76 capítulos perdendo poucas vezes, quase só no
  chefe. Um amigo do Rone achou "muito fácil" e pediu monstros com mais vida.
- **Passou a ser:** nos capítulos (não no Abismo nem nos Modos) os monstros
  têm 2,6× a vida e 1,12× o dano (`VIDA_MONSTROS`, `DANO_MONSTROS`); entre as
  ondas a essência caiu (4 + onda + capítulo/4) e a cura passou de 30 para 20.
- **Resultado no robô:** 56 derrotas espalhadas do capítulo 3 ao 76 (máximo
  de 5 tentativas num capítulo) e ainda chega ao fim. Testes: 1,45× e 1,9× de
  vida mal mudaram (o Kravenox mata antes); 2,6× com 1,25× de dano travou o
  robô no capítulo 52.

## 2026-11-12: skins do Kravenox

- **Passou a ter:** quatro skins na Loja do Apoiador (R$ 4,90 cada, só
  visual): Kravenox de Gelo, Dourado, do Vazio e de Brasa. O corpo muda de cor
  e os olhos e o contorno ganham a cor de destaque, no desenho grande e nos 4
  passos. As imagens são pintadas por `godot/ferramentas/pintar_skins.py`
  a partir das artes que o jogo já usa (`godot/assets/skins/`). A lista da
  loja passou a rolar com o dedo (o Baú do Dia fica fixo no alto).
- **Por quê:** um amigo do Rone perguntou "tem skin?"; as auras só mudavam a
  luz em volta, não o corpo.

## 2026-11-12: prêmio de beta tester

- **Passou a ter:** em Ajustes, "Código de presente". O código **BETA-KRAVENOX**
  (vale também BETATESTER, com ou sem hífen e espaços) abre o **Baú do Beta
  Tester**: skin exclusiva **Kravenox Pioneiro** (verde-esmeralda, não é
  vendida), 1 skin da loja à escolha (Gelo, Dourado, Vazio ou Brasa), selo
  "Beta Tester ★" em Ajustes e +100 fragmentos. Vale uma vez por aparelho
  (sem servidor, não dá para limitar por pessoa).
- **Por quê:** o Rone quis premiar os amigos que testam o jogo, com skins
  (o que o amigo mais gostou).
- **Fontes:** ✓, ★ e ♥ não existem nas fontes do jogo (Alegreya Sans e
  Cinzel) e apareciam como quadradinhos no navegador; foram trocados por
  texto ("Ativo", "Pego", "vencido", "Beta Tester", "Apoiador: obrigado!").

## 2026-11-12: código de beta tester pessoal

- **Era:** um código só para todo mundo (BETA-KRAVENOX), que podia circular.
- **Passou a ser:** um código por pessoa. O baú mostra "Para <nome>" e o selo
  em Ajustes fica "Beta Tester: <nome>". O código geral foi desligado. No
  repositório (público) fica só a impressão digital (sha256) de cada código,
  em `CODIGOS_BETA`; o código em si o Rone passa direto para a pessoa.
  Primeiro código: para o Ludivicky. Novos: `python3 godot/ferramentas/codigo_beta.py Nome`.
- **Por quê:** o Rone perguntou como saber que o prêmio é para aquele amigo.

## 2026-11-13: Duelo ao vivo (o único modo online)

- **Passou a ter:** na aba Modos, "Duelo ao vivo": dois jogadores, cada um no
  seu celular, entram numa sala com código de 4 letras e enfrentam a mesma
  horda (mesma semente) ao mesmo tempo, cada um com o seu nível. No alto
  aparecem a torre e a onda do outro, ao vivo; a cada 12 monstros espantados,
  2 vão para o outro; quem segurar a torre por mais tempo vence (e dá para
  pedir revanche). A horda do duelo não tem fim e fica cada vez mais forte; o
  poder vem sozinho a cada 2 ondas (o mesmo para os dois).
- **Servidor:** `servidor-duelo/` (Cloudflare Workers + Durable Objects,
  plano grátis). Só junta os dois, dá a largada e repassa vida, onda e
  ataques; não guarda nada. O endereço vai em `SERVIDOR_DUELO` no `jogo.gd`.
- **Só esse modo usa internet** (a tela avisa); o resto do jogo continua
  funcionando sem ela.
- **Por quê:** o Rone quis jogar contra o amigo ao mesmo tempo e topou ter
  uma parte online.

## 2026-11-13: caminhos em formatos novos

- **Era:** 9 dos 19 mundos usavam anéis retangulares; o amigo do Rone
  (capítulo 26) reclamou que "só tem formato retangular".
- **Passou a ser:** 9 formatos novos (L pequeno, L, escada, S, T, ampulheta,
  H, U, U grande) e só os mundos 1, 2 e 4 continuam com anel simples. O
  tamanho segue crescendo (8 quadros no mundo 1 até 22 no último). Quando o
  formato não tem espaço dentro (o T), o Kravenox espera na casa vazia mais
  perto do meio. Formatos gerados e conferidos por um script (cada casa encosta
  na seguinte e o caminho fecha). Capítulo em andamento num mundo que mudou de
  formato recomeça do começo.
- **Ajuste de dificuldade junto:** com os formatos novos o robô voltou a
  travar no meio do Livro II (capítulos 40 a 52, o trecho que sempre foi o
  mais duro). O reforço dos monstros agora diminui aos poucos do capítulo 20
  ao 50 (vida de 2,6× para 2,0×; dano de 1,12× para 1,0×). Duas rodadas do
  robô: ~30 derrotas espalhadas, no máximo 5 a 7 tentativas num capítulo, e
  chega ao fim.
- O cartão do Duelo ao vivo fica escondido até o servidor estar no ar.

## 2026-11-13: caminhos que se cruzam e baú de cada fase

- **Caminhos que se cruzam:** dois formatos novos, **laço** (15 casas, 1
  cruzamento) e **laço duplo** (20 casas, 2 cruzamentos), nos mundos 8, 13 e
  17 (o 17 espelhado). No cruzamento o Kravenox passa 2 vezes por volta, então
  o poder dali dispara 2 vezes, e a casa tem 4 vizinhas para as combinações; ela
  tem a marca "×2". Para isso o código separou as casas (`ANEL`) da ordem da
  caminhada (`ROTA`). A ampulheta foi para o mundo 16. Pedido do Rone ("pra
  ficar mais difícil" de planejar).
- **Baú de cada fase:** no fim de cada fase dos capítulos (e da fase bônus),
  1 ou 2 fragmentos e uma chance de skin que começa em 1% e sobe 1% a cada baú
  sem skin; em 100% é garantida. A skin vem entre as da loja que faltam e já
  fica em uso ("BAÚ RARO!"). A chance aparece no alto da Loja. Pedido do Rone.
- Robô: 19 derrotas, no máximo 4 tentativas, chega ao fim.

## 2026-11-13: Pesadelo com a mesma dificuldade e o mesmo prêmio

- **Era:** o Pesadelo multiplicava a vida dos monstros por 1,8 e o dano por
  1,4. Quem chegava a ele já tinha as melhorias no máximo e o robô vencia quase
  sem perder (1 derrota). O baú de cada fase dava o mesmo que no Normal.
- **Passou a ser:** vida ×2,7 e dano ×1,7 (`PESADELO_VIDA`, `PESADELO_DANO`),
  além dos reforços do Normal. Os caminhos novos e os cruzamentos já valiam
  (são os mesmos capítulos). Com as melhorias no máximo, o robô perde 16 vezes,
  quase todas do capítulo 56 ao 76, e chega ao fim (com ×3,0 travava no 68). O
  baú de cada fase no Pesadelo dá fragmentos em dobro e a chance de skin sobe
  2% por baú.
- **Por quê:** o Rone pediu que o Pesadelo tivesse a premiação e as mesmas
  dificuldades.

## 2026-11-13: área Online (Ranking semanal e Ordem)

- **Passou a ter** (escondido até o servidor da Cloudflare estar no ar): botão
  "Online" na tela inicial, com:
  - **Ranking semanal:** melhor onda no Abismo, maior dano no Colosso e
    vitórias no Duelo. Toda segunda-feira (UTC) recomeça; o 1º da semana
    passada vira "Soberano da Semana" (título em Ajustes). O recorde é mandado
    sozinho no fim de cada partida; sem internet fica guardado e vai depois.
  - **Ordem (clã):** criar com um nome ou entrar com o código de 5 letras (até
    30 membros). Toda semana nasce um Gigante do Vazio da Ordem com 2500
    golpes por membro; cada partida no Colosso manda golpes (o dano dividido
    pelo dano básico do jogador, para o nível não pesar demais). Derrubado,
    todos pegam 30+ fragmentos e +5% de chance de skin no baú das fases.
  - **Duelo ao vivo** passou a ficar também nesta área.
- **Servidor:** o mesmo `servidor-duelo/` (Durable Objects `Ranking` e
  `Ordem`, plano grátis). Guarda só o nome escolhido no jogo e um número
  aleatório do aparelho (`id_jogador`).
- **Por quê:** pesquisa dos concorrentes (Archero 2 e Capybara Go têm ranking,
  arena e guildas com chefe semanal); escolhidos os que funcionam mesmo com
  poucos jogadores. Arena de "fantasmas" e amigos ficaram para depois.

## 2026-11-13: servidor online no ar

- O servidor (`servidor-duelo/`) foi publicado na conta Cloudflare do Rone em
  `https://kravenox-duelo.kravenox.workers.dev` (plano grátis). Testado pela
  internet: ranking, Ordem e Duelo (sala, largada e ataque). O jogo passou a
  apontar para ele (`SERVIDOR_DUELO`), então o botão "Online" e o Duelo
  aparecem. A chave da Cloudflare está guardada no ambiente "Kravenox jogos"
  do Claude Code (não no repositório). Para publicar de novo:
  `npx wrangler deploy` dentro de `servidor-duelo/`.

## 2026-11-14: código de beta tester desligado por ter vazado

- O primeiro código do Ludivicky foi parar no grupo geral junto com a imagem
  de novidades. Ele foi desligado e o Ludivicky ganhou um código novo (o
  código fica só com o Rone; aqui, só a impressão digital). Quem já tinha
  usado o código antigo continua com as skins.
- Imagens de novidades com código pessoal não são guardadas no repositório
  (ele é público).

## 2026-11-14: o servidor online serve para os outros jogos

- O ranking aceita categorias de outros jogos (`jogo-coisa`, ex.:
  `mmo-nivel`, com opção de somar) e entrou a "sala livre" (`/sala-livre/…`,
  até 8 jogadores, repassa qualquer mensagem): serve para o MMO ter amigos no
  mesmo mundo. A Ordem pode ser a mesma em todos os jogos. Nada do que o
  Quadros usa mudou. Instruções: `servidor-duelo/PARA-OUTROS-JOGOS.md`.
- Publicar agora usa o wrangler 4 (o 3 dava erro 10013 da Cloudflare).

## 2026-11-14: Abismo com recorde ao vivo, trilha de ondas e mais difícil

- **Era:** o recorde (e o ranking) só contava quando o Kravenox caía, então
  aparecia "RECORDE 0" na onda 7; a trilha do alto mostrava as 4 fases dos
  capítulos; o Abismo tinha ficado fora do reforço dos monstros (robô com
  tudo no máximo ia até a onda 53).
- **Passou a ser:** cada onda vencida já conta no recorde e vai para o
  ranking; a trilha mostra as ondas de 5 em 5 com o número de cada uma e o
  chefe a cada 5; monstros do Abismo com vida ×2,2 e crescendo 11% por onda
  (era 9%). Robô com tudo no máximo: onda ~30, em qualquer capítulo.
- **Por quê:** relato do Rone com print ("tem que ter fase até a pessoa
  cansar e bem mais difíceis").
- **Recorde zerado (14/11):** como o Abismo ficou bem mais difícil, o
  recorde de cada aparelho foi zerado uma vez (marca `abismo_v2`) e o ranking
  do Abismo no servidor passou a ser guardado com outro nome ("abismo2"),
  começando vazio. Pedido do Rone.

## 14/11/2026: novo visual do Escudo de Espinhos

- **Era:** uma bolha azul fina em volta do Kravenox, por cima dele.
- **Passou a ser:** um anel de espinhos de cristal azul no chão, girando
  devagar; a metade de trás fica atrás do corpo e a da frente por cima.
  Quanto mais escudo, mais espinhos acesos; pisca branco ao levar golpe.
- **Por quê:** o Rone achou a bolha feia ("esse escudo está zuado"). O
  poder se chama Escudo de *Espinhos*, então o visual passou a combinar.
- **Mudou de novo (14/11, versão 2026-11-14e):** o anel também saiu. O
  escudo aparece só na barra de vida lá em cima (faixa azul e "+N"), que já
  existia. O Rone achou que não precisa de nada em volta do Kravenox.

## 15/11/2026: botão Recomeçar e nova zerada do Abismo

- **Era:** não havia jeito de largar uma partida e começar do zero; e a
  partida do Abismo começada antes do reforço de 14/11 continuava salva e
  subia o recorde de novo (o Rone viu "recorde 6" na onda 7 logo depois de
  zerar).
- **Passou a ser:** botão **Recomeçar** no alto da tela, à direita, entre as
  ondas (capítulo, Abismo e Desafio do Dia). O primeiro toque vira
  "Confirmar?" e o segundo, em até 3 s, recomeça. No Abismo conta como fim
  de partida (recorde e fragmentos do que já fez). Além disso, uma vez só
  (marca `abismo_v3`), o recorde do Abismo zera de novo e a partida antiga
  do Abismo salva no aparelho é descartada.
- **Por quê:** pedido do Rone ("não tá zerando, cria um botão reiniciar").

## 15/11/2026: os outros modos com as mesmas correções do Abismo

- **Era:** na Horda, Caçada, Colosso e Refúgio, tocar em voltar no meio da
  partida saía sem guardar nada (nem recorde nem fragmentos), e o recorde só
  aparecia no menu dos modos.
- **Passou a ser:** voltar no meio encerra a partida e conta o que já fez
  (recorde e fragmentos), mostrando a tela de fim com "Jogar de novo" (que
  serve de recomeçar). O título no alto mostra o recorde ao vivo
  ("HORDA · REC. 3"), que sobe na hora em que passa o anterior. Versão
  2026-11-15b.
- **Por quê:** o Rone pediu para olhar os outros modos depois dos problemas
  do Abismo. A dificuldade desses modos não mudou: eles têm fim (10 ondas,
  10 salas, 1:30, 2:30) e balanço próprio.

## 15/11/2026: desenho novo da Pedra maldita e da Fenda

- **Era:** a Pedra maldita era um X roxo e a Fenda um risco vermelho reto;
  os dois pareciam "erro" ou "proibido" (o Rone perguntou o que era o X).
- **Passou a ser:** Pedra maldita = pedra escura rachada com brilho roxo, um
  cristal de essência e "+1" (não aceita poder, dá 1 de essência a cada
  passo). Fenda = rachadura em zigue-zague com lava e "+50%" (dano do poder
  ali). O Altar continua igual. Versão 2026-11-15c.
- **Por quê:** o desenho tem que dizer o que o quadro faz sem precisar tocar.

## 15/11/2026: recorde do Abismo passa a ser o dano total

- **Era:** o recorde do Abismo era a onda que a pessoa alcançou
  ("RECORDE 6"), e o ranking do Abismo também.
- **Passou a ser:** o recorde é o **dano total** da partida. Uma caixa
  "DANO" no alto sobe a cada golpe e fica dourada quando passa o recorde; o
  título mostra "ABISMO · RECORDE 7.663.717" e a onda continua à direita
  ("ONDA 7"). O ranking do Abismo passou a ser por dano, guardado no servidor
  como "abismo_dano" (começou vazio). No ranking e no botão do Abismo o
  número aparece curto ("7,7 mi"). Robô: ~2,4 milhões na onda 35. Versão
  2026-11-15d.
- **Por quê:** pedido do Rone: "sempre dano é o que empolga mais".

## 15/11/2026: ranking de Poder

- **Era:** o ranking semanal tinha Abismo, Colosso e Duelo.
- **Passou a ser:** primeira aba **Poder**, com o PODER do Kravenox (o
  número da tela do Kravenox: melhorias + capítulos vencidos). O jogo manda
  o poder sozinho quando ele muda (ou a cada 6 h jogando) e na hora em que a
  pessoa abre essa aba. Servidor: categoria "poder". Versão 2026-11-15e.
- **Por quê:** pedido do Rone ("faz ranking de poder").

## 15/11/2026: contas com usuário e senha

- **Era:** o nome no online era só um apelido digitado, opcional. Quem não
  escolhia aparecia como "Jogador" e o ranking ficava sem saber quem é quem
  (o Rone viu dois "Jogador" no ranking de Poder).
- **Passou a ser:** **conta Kravenox** com usuário e senha (botão "Criar
  conta ou entrar" na tela Online e no Ranking). Nas categorias do Kravenox
  (Poder, Abismo, Colosso, Duelo) só aparece quem tem conta, sempre com o
  nome da conta. "Entrar" em outro celular junta os recordes no mesmo
  jogador. O servidor guarda só usuário, um hash PBKDF2 da senha (com sal) e
  o número do jogador; 10 senhas erradas travam a conta por 15 min. O jogo
  continua offline: a conta é só para a parte online. As categorias de
  outros jogos (ex.: "mmo-nivel") não exigem conta. Versão 2026-11-15f.
- **Por quê:** pedido do Rone ("criar usuário e senha igual ao mmo pra
  registrar quem está jogando").

## 15/11/2026: link do Reino Quebrado Online corrigido

- **Era:** o botão "Mais jogos" mandava o MMO para
  `the3dig.github.io/kravenox-mmo/`, que nunca foi ligado (o Ludivicky avisou
  que não abria).
- **Passou a ser:** `the3dig.github.io/kravenox-jogar/mmo/`, onde a conversa
  do MMO publica e atualiza o jogo. Versão 2026-11-15g.

## 15/11/2026: conteúdo para quem já está avançado

- **Era:** depois de avançar, faltava objetivo novo e jeito de mostrar o que
  conquistou (o Ludivicky está bem à frente e ganhou skin no baú).
- **Passou a ser** (versão 2026-11-15h):
  - **Evento da semana** (botão "Evento" no alto à direita da tela inicial):
    muda toda segunda pela data do aparelho, funciona offline. Rodízio:
    Semana do Thornox (25 chefes), da Caçada (2.500 monstros), do Abismo
    (3 milhões de dano somado), da Forja (60 fusões). Prêmio: skin que só sai
    no evento + 40 fragmentos (80 se já tiver a skin). Só conta o que for
    feito naquela semana.
  - **8 skins novas** (pintadas por `ferramentas/pintar_skins.py`):
    conquista: Lendário (76 capítulos), do Pesadelo (76 no Pesadelo),
    Abissal (5 milhões de dano numa partida do Abismo), Soberano (1º lugar
    num ranking semanal); evento: Musgo, Prata, Estelar, Forja. Saem
    sozinhas quando a pessoa cumpre; não se compram.
  - **Coleção de skins** (botão "Skins" na tela do Kravenox): todas as skins,
    as que faltam apagadas com o que fazer para ganhar; toque para usar.
  - **Rastro da skin**: faíscas da cor da skin atrás do Kravenox quando ele
    anda.
  - **Perfil no ranking**: tocar num nome mostra skin, título, poder,
    recorde do Abismo, capítulos, Pesadelo e skins. O ranking mostra a skin
    de cada um ao lado do nome. O jogo manda o perfil sozinho (conta
    necessária).
  - **Sugestões**: botão "Enviar sugestão" na tela Online (com conta, até 10
    por dia, 500 letras). Só quem está em `ADMINS` (wrangler.toml) lê, com o
    botão "Ver sugestões"; o login passou a devolver um token para isso.
  - **"Passaram você!"**: ao abrir o jogo, se alguém passou a pessoa no
    ranking de Poder ou do Abismo naquela semana, aparece um aviso com o nome.
- **Por quê:** pedido do Rone ("faça tudo") depois das sugestões para
  melhorar o jogo para o Ludivicky. Nada disso deixa o Kravenox mais forte.

## 16/11/2026: engrenagem de Ajustes dentro do quadro

- **Era:** a engrenagem do botão de Ajustes (tela inicial) ficava acima do
  centro e maior que a caixa, saindo para fora (print do Rone).
- **Passou a ser:** centralizada e do tamanho da caixa. Versão 2026-11-16a.

## 16/11/2026: Desafio do Dia só uma vez por dia

- **Era:** depois de vencer o Desafio do Dia dava para jogar de novo (valendo
  2 fragmentos).
- **Passou a ser:** vencido, ele fica fechado até o dia seguinte ("Você já
  venceu o desafio de hoje!"), pelo botão da tela inicial e pelo de Modos.
  Perder não conta: dá para tentar de novo no mesmo dia até vencer. Versão
  2026-11-16b.
- **Por quê:** pedido do Rone.
- **Mudou de novo (16/11, versão 2026-11-16c):** **uma tentativa por dia**,
  vencendo ou perdendo (marca `desafio_tentado`). A partida em andamento
  continua podendo ser retomada; o botão Recomeçar não aparece no Desafio.
  Pedido do Rone ("uma tentativa por dia é justa").

## 16/11/2026: seta dos capítulos separada do botão Baús

- **Era:** a seta ">" da tela inicial encostava no botão Baús (print do Rone).
- **Passou a ser:** a coluna da direita (Evento, Presente, Missões, Baús)
  ficou mais junta e as setas desceram um pouco. Versão 2026-11-16c.

## 16/11/2026: login na entrada do jogo

- **Era:** a conta só aparecia na tela Online e no Ranking.
- **Passou a ser:** ao abrir o jogo, quem ainda não tem conta salva no
  celular vê a tela "Conta Kravenox" (Entrar / Criar conta), como no MMO.
  Quem já entrou uma vez não vê nada: a conta fica salva e o jogo só carrega.
  Tem o botão "Jogar sem conta", porque o jogo continua funcionando offline;
  nesse caso a tela volta na próxima vez que abrir o jogo. Versão 2026-11-16d.
- **Por quê:** pedido do Rone.

## 16/11/2026: save em três lugares (o Ludivicky perdeu o progresso)

- **Era:** o save ficava num arquivo só. Se ele estivesse vazio ou estragado
  ao abrir o jogo (a página recarregou bem na hora de gravar, ou o iPhone
  limpou o armazenamento), o jogo começava do zero e, no primeiro
  salvamento, gravava por cima. O Ludivicky perdeu todo o progresso e as
  skins.
- **Passou a ser:** o save é gravado em três lugares (arquivo, cópia do
  arquivo e localStorage do navegador), um de cada vez. Ao abrir, o jogo lê
  os três e usa o mais completo (mais capítulos, melhorias e skins), e já
  grava de novo nos três. Um arquivo estragado não é apagado: fica como
  `progresso-estragado.json`. "Apagar progresso" e "Colar progresso" limpam
  os três. Testado: arquivo estragado, vazio, sumido e jogo novo gravado por
  cima mantêm o progresso; no navegador, apagando os arquivos do jogo, ele
  voltou pelo localStorage. Versão 2026-11-16e.
- **Complemento (16/11, versão 2026-11-16f):** o print do Ludivicky era do
  Chrome no Android. O Chrome pode apagar sozinho os dados de um site quando
  falta espaço no celular, se o site não pediu armazenamento "persistente".
  A página do jogo agora pede (`navigator.storage.persist()`). Conferido que
  a Cratera do Cisma e o Quadros do Cisma guardam o save em pastas diferentes
  (um jogo não apaga o do outro).

## 16/11/2026: progresso salvo na conta e recuperação do Ludivicky

- **Era:** o progresso só existia no celular. O Ludivicky (Android, Chrome)
  perdeu tudo, inclusive skins, e desanimou.
- **Passou a ser** (versão 2026-11-16g):
  - **Progresso salvo na conta**: com conta, o jogo manda uma cópia do save
    para o servidor (no máximo 1 vez por minuto e sempre que o app vai para
    segundo plano). Ao entrar na conta em qualquer celular, ou ao abrir o
    jogo num celular que perdeu o save, o progresso da conta volta sozinho
    ("PROGRESSO RECUPERADO") se for maior que o do celular. O servidor nunca
    troca um save grande por um bem menor (só com "Apagar progresso" de
    propósito) e guarda a versão anterior. Precisa do token da conta: quem
    criou conta antes disso vê a tela de login na entrada para entrar de novo.
  - "Apagar progresso" e "Colar progresso" mantêm a conta.
  - Testado no navegador com o servidor de verdade: celular A no capítulo 21
    criou conta; celular B zerado entrou na conta e voltou no capítulo 21,
    com fragmentos e skin.
  - **Recuperação do Ludivicky:** código de progresso (Ajustes → Colar
    progresso) com capítulo 40 (39 vencidos), melhorias de um jogo real até
    ali (robô), 300 fragmentos e as skins Gelo, Dourado, Vazio, Brasa e
    Pioneiro (baú do beta já aberto). Ele estava no 26 em 13/11 e "longe" em
    16/11; o número exato não foi informado, então foi escolhido para não
    deixar ele para trás. O código não fica no repositório (é pessoal).
  - **Sugestões:** `ADMINS = "roneignacio"` (confirmado pelo Rone).
- **Por quê:** pedido do Rone ("arruma tudo").
- **Código curto (16/11, versão 2026-11-16h):** o código de progresso tinha
  mais de 500 letras. Passou a ser um código curto (formato `LUDI-XXXXX`),
  digitado em Ajustes → Código de presente. No jogo fica só o hash
  (`RECUPERACOES`). O progresso é **somado** ao do aparelho (fica o maior de
  cada coisa: capítulo, melhorias, skins), nunca trocado, e os 300
  fragmentos entram uma vez só. Ferramenta: `ferramentas/codigo_recuperacao.py`.
- **16/11, versão 2026-11-16i:** o código do Ludivicky "falhou". A versão
  com o código estava publicada; o provável é o jogo dele ainda não ter
  atualizado, ou o código ter sido digitado em "Colar progresso". Agora o
  código curto vale também em Colar progresso, e a mensagem de "código não
  existe" mostra a versão do jogo e manda fechar e abrir de novo para
  atualizar.

## 17/11/2026: Passe do Cisma (temporada com trilha grátis e paga)

- **Era:** o único jeito de gerar renda planejado era a Loja do Apoiador
  (itens avulsos, compra ainda não ligada).
- **Passou a ser** (versão 2026-11-17a): **Passe do Cisma**, botão "Passe"
  na tela inicial. Temporada de 30 dias (a 1ª, "O Despertar do Cisma",
  começa em 17/11/2026), 20 níveis de 300 XP. O XP vem do que já se faz no
  jogo, contando só o feito na temporada: capítulo vencido 25, chefe 5,
  monstro 0,1, missão 20, desafio do dia 40, modo 15, evento da semana 200,
  dano no Abismo 1 a cada 20 mil. Quem joga todo dia sobe ~1 nível por dia.
  - **Trilha grátis:** fragmentos em todo nível (baús maiores nos níveis 5,
    10 e 15) e a skin Kravenox do Cisma no 20.
  - **Trilha paga (R$ 14,90):** só visual e conforto: 4× e Vigília de 24 h
    durante a temporada (nível 1), Aura do Cisma (3), skin Rubro (5),
    Moldura do Cisma (8), título "Desperto do Cisma (T1)" (10), skin de
    Obsidiana (12), Aura da Aurora (15), título "Lorde do Cisma (T1)" (18),
    skin Aurora (20). Sem fragmentos nem força a mais (regra do Rone: nada
    de pagar para ganhar). Os itens ganhos ficam para sempre.
  - A compra ainda não está ligada (como na Loja do Apoiador); o modo de
    teste da loja libera a trilha paga para testar.
  - Depois de 30 dias, se não houver temporada 2 definida, o passe mostra
    "a próxima temporada chega em breve".
- **Por quê:** ideia do Rone para gerar renda no futuro ("todo jogo tem o
  passe"). O preço sugerido por ele era R$ 24,99; ficou R$ 14,90 para
  começar (constante `PASSE_PRECO`, fácil de mudar).

## 20/11/2026: revisão para lançar como app

- **Revisão:** robô jogou a campanha inteira (76 capítulos), o Pesadelo
  inteiro depois do Normal (76, com 24 derrotas no caminho), o Abismo (onda
  51) e o Desafio do Dia, sem nenhum erro. Prints de todas as 24 telas em
  português e inglês.
- **Corrigido** (versão 2026-11-20a):
  - Tela Skins em 4 colunas (com 18 skins, a última linha ficava atrás da
    barra de baixo); nomes curtos ("Gelo", "Vazio").
  - **Excluir conta** (Online, dois toques): apaga do servidor conta, perfil,
    progresso na nuvem e o lugar no ranking. Exigência da Apple e do Google
    para apps com conta.
  - **Filtro de nomes** no servidor: palavrões (também com números no lugar
    de letras) e nomes como "admin", "suporte", "oficial" são recusados,
    porque os nomes aparecem para todos.
  - **Preços como "Em breve"** enquanto a compra não estiver ligada
    (`COMPRAS_LIGADAS`): a Apple recusa app que mostra preço de algo que não
    dá para comprar.
  - **Política de privacidade** reescrita: ela ainda dizia que o jogo não
    coleta nada e não usa servidor; agora explica a conta opcional, o que
    fica no servidor, o Duelo, como excluir a conta, compras e crianças.
    Falta o e-mail de contato (pedido ao Rone).

## 20/11/2026: Colosso refeito (visual)

- **Era:** o gigante era uma mancha roxa escura (a arte do Sentinela
  escurecida), os ataques eram retângulos vermelhos chapados e o chão uma
  faixa lisa. O Rone: "parece jogo de menos do que a época do Atari".
- **Passou a ser** (versão 2026-11-20b), mesma jogabilidade:
  - cenário: céu de tempestade, lua, ruínas, relâmpagos no fundo, brasas
    subindo, bruma onde o gigante pisa e chão de pedra em perspectiva;
  - o gigante nas cores da arte, com contorno de luz, olhos acesos e um
    núcleo de energia no peito (onde o raio do Kravenox acerta); balança,
    treme ao levar golpe, racha aos 70% e 35% de vida e fica vermelho no fim;
    o núcleo fica vermelho quando um ataque está para cair;
  - ataques: punho de armadura descendo do céu (pisada), meteoros (chuva),
    raio do céu em coluna (faixa) e onda de fogo no chão com o lugar seguro
    marcado "AQUI!" (onda); todos com aviso no chão, impacto, poeira e
    pedaços;
  - raio do Kravenox em zigue-zague com faíscas; barra do gigante maior,
    dividida em 10 partes e mostrando o dano que acabou de entrar.

## 23/11/2026: primeiro app de Android (APK de teste) e caixas de texto do app

- **Era:** o jogo só existia no navegador. No app, a conta, o código de
  presente, o "colar progresso", o nome, o código da sala, a Ordem e a
  sugestão dependiam de caixas do navegador (no app ou não funcionavam ou só
  colavam da área de transferência).
- **Passou a ser** (versão 2026-11-23a): caixas de texto do próprio jogo
  (teclado do celular) e a tela de conta do app (Entrar / Criar conta /
  Jogar sem conta), também na entrada. No navegador continua como antes.
  Primeiro **APK de teste** (Android 32 e 64 bits, 76 MB, assinado com chave
  de teste), para instalar direto no celular sem publicar. Como gerar:
  `godot/ferramentas/APK-ANDROID.md`.
- **Por quê:** o Rone quer ver o app antes de publicar no Google Play.

## 06/12/2026: fundos dos mundos (imagens do Gemini)

- **Era:** a batalha usava o mesmo fundo (a Cratera do Cisma) nos 76
  capítulos.
- **Passou a ser** (versão 2026-12-06a, completado na 2026-12-06b): cada mundo com imagem própria usa o
  seu fundo na batalha e na tela inicial; sem imagem, continua a Cratera.
  Chegaram os mundos 3, 4, 5, 6, 7, 8, 11 e 12, feitos pelo Rone no Gemini
  com os pedidos de `pedidos-de-arte/`. Os originais ficam em
  `pedidos-de-arte/originais/` como vieram; no jogo (`godot/assets/fundos/`)
  vão recortados para a tela e, os claros demais, escurecidos para os quadros
  continuarem legíveis. Faltam os mundos 2, 9, 10 e 13 a 19.
- **Por quê:** o Rone quer melhorar o jogo usando o Gemini para as imagens.
- **Complemento (06/12, versão 2026-12-06b):** chegaram os mundos 14 a 19.
  Agora têm fundo próprio os mundos 3 a 8 e 11 a 19; faltam 2, 9, 10 e 13
  (o 1 usa a Cratera, que já é dele). As imagens claras (17 e 19) foram
  escurecidas no jogo para os quadros continuarem legíveis.
- **Complemento (06/12, versão 2026-12-06c):** chegaram os mundos 2 e 9. A
  imagem do 2 veio com uma faixa escura retangular no meio (o Gemini levou
  ao pé da letra o "centro mais escuro"); a faixa foi tirada clareando o
  meio de volta. Guardados o original e a versão sem faixa. Falta só
  pedir o 10 e o 13.
- **Complemento (08/12, versão 2026-12-08a):** a tela inicial ainda esticava
  a faixa pequena do mapa (480×200) e o fundo ficava uma mancha borrada
  (print do Rone no capítulo 11). Agora ela usa o fundo vertical do mundo,
  nítido; mundo ainda sem fundo próprio continua com a faixa.

## 23/12/2026: versão "de loja" (2026-12-23a)

Pedido do Rone: "revisa o jogo todo e veja o que pode melhorar em qualidade,
jogabilidade, músicas e até novidades (...) teste massacre o jogo pra termos
algo vendável" e "pode fazer tudo que achar de melhoria, está autorizado".

- **Visual.** Era: caixas lisas com borda fina e ícones feitos de riscos.
  Passou a ser: molduras, botões e ícones próprios (kit em
  `godot/assets/ui/`, gerado por `godot/ferramentas/kit/`), no estilo do
  desenho da tela inicial que o Rone fez no Gemini. O Kravenox de frente e as
  skins vêm agora da foto da estátua 3D em alta. Ícone do app e tela de
  carregamento novos. Os antigos estão em `versoes-antigas/arte-2026-12/`.
- **Tela.** Era: desenho fixo de 480×820, com tarjas pretas em cima e
  embaixo nos celulares compridos. Passou a ser: ocupa a tela toda, respeita
  o entalhe e, no computador, ganha cortinas dos lados.
- **Motor.** Era: Godot 4.5. Passou a ser: Godot 4.7.2 (o Google exige apps
  feitos para o Android 16, que o 4.7 já atende). No site usa um motor
  enxuto, compilado só com o que o jogo precisa (`godot/motor-web/`).
- **Peso.** Era: 72 MB na primeira abertura. Passou a ser: cerca de 28 MB,
  com as músicas fora do pacote, baixadas uma vez e guardadas no celular.
- **Música e efeitos.** Era: sintetizados. Passou a ser: as mesmas
  composições, tocadas com um banco de instrumentos de orquestra livre. Os
  arquivos antigos estão em `versoes-antigas/musicas-2026-11/` e
  `versoes-antigas/sons-2026-11/`. O volume de música e o de efeitos agora
  são separados.
- **Primeira vez no jogo.** Era: pedido de conta na entrada (pedido do
  Rone em novembro). Passou a ser: quem nunca jogou começa direto, e o pedido
  de conta vem depois da primeira vitória; na abertura há o botão "Já tenho
  conta". Por quê: pedir cadastro antes de mostrar o jogo é onde mais gente
  desiste. Quem já joga não percebe diferença. **Se o Rone preferir o pedido
  na entrada, é só voltar.**
- **Capítulos.** Entraram 3 estrelas por capítulo (vencer o chefe, terminar
  com meia vida, torre de pé), com um Baú das Estrelas a cada 12.
- **Monstros e chefes.** Entraram 5 monstros (Raiz, Eco, Fragmento, Soldado
  e Servo do Vazio) e 3 chefes (a Coisa que Dormia, o Devorador e o Rei do
  Vazio), com nomes do RPG do livro. Cada mundo tem a sua fauna.
- **Dificuldade.** Os capítulos 3, 4 e 8 derrubavam quase todo mundo na
  primeira tentativa; os primeiros chefes ficaram mais leves.
- **Modos.** Era: dificuldade única (robôs simples venciam 100% das vezes).
  Passou a ser: níveis sem fim em Horda, Colosso, Refúgio e Caçada; vencer
  abre o próximo, mais difícil e com prêmio maior.
- **Abismo.** Vida dos monstros de 2,2× para 2,05×, porque os monstros novos
  deixaram o começo mais duro. O recorde continua contado em dano.
- **Missões e conquistas.** 9 missões sorteadas, 3 por dia, com um baú por
  completar as três; 34 conquistas.
- **Pausa.** Era: botão de recomeçar solto na luta. Passou a ser: botão de
  pausa com volumes, continuar, recomeçar e sair.
- **Passe.** Temporada 2, "O Eco das Estrelas", com 4 skins desenhadas.
  Continua só visual: nada de Pay to Win.
- **Festa de fim de ano.** De 20/12 a 6/1: neve, gorro, presente em dobro e a
  skin Natalino.
- **Loja.** O modo de teste (7 toques na versão) funciona só na conta do
  dono do jogo.
- **Complemento (versão 2026-12-23b):**
  - **Loja sem "Em breve".** Enquanto a compra não estiver ligada, a loja
    mostra onde cada visual sai de graça ("Nos baús", "Baú do Dia",
    "Conquista"). O pacote e os confortos voltam quando a compra ligar. No app
    das lojas, a trilha paga do Passe também só aparece com a compra ligada,
    porque a Apple recusa app com partes inacabadas. No site ela continua.
  - **Baú do Dia** não dá mais auras e molduras que são só do Passe.
  - **Fúria.** Ganhou uma faixa com o olhar do Kravenox. Corrigido: cada Fúria
    contava duas vezes nas missões e conquistas.
  - **Horda e Duelo.** O chão escuro virou uma praça de pedra com runas; a
    torre é sólida também no Duelo.
  - **Logo.** O enfeite em cima do "E" parecia acento ("KRAVÊNOX"); virou uma
    crista de espinhos. Há uma versão em inglês ("Schism Tiles").
  - **Conta.** Página na internet para excluir a conta (exigência do Google) e
    política de privacidade em inglês.
  - **Lojas.** Textos, imagens e passo a passo em `lojas/`. Baú com sorteio
    nunca será vendido (Lei 15.211/2025, ECA Digital).
- **Complemento (cenários dos mundos 10 e 13):** eram os únicos sem fundo
  próprio e usavam a Cratera. Agora têm cenários compostos com pedaços das
  pinturas que o Rone fez no Gemini: Valdora em chamas contra as montanhas
  geladas, partidas por uma fenda (10), e torres de espinho sob um eclipse
  (13). As imagens próprias, quando chegarem, entram no lugar.
- **Complemento (mapa dos mundos, versão 2026-12-23c):** os cartões dos mundos
  e as Crônicas usavam ilustrações simples em pixel art. Agora mostram
  recortes das pinturas de cada mundo (`godot/ferramentas/recortar_mapas.py`).
  As anteriores estão em `versoes-antigas/mapas-2026-12/`.
- **Testes nos apps:** o GitHub passou a abrir e jogar o app de Android num
  Android 16 simulado e o de iPhone num iPhone simulado
  (`.github/workflows/testar-android.yml` e `testar-iphone.yml`).
- **Complemento (versão 2026-12-23d):**
  - **Crônicas.** Os trechos agora têm tradução para o inglês
    (`godot/dados/trechos-en.json`; tradução a revisar pelo Rone). Saíram as
    instruções de jogo que vinham do RPG ("leve-a até a borda da cidade, a
    leste"), e os capítulos 24 e 35, que estavam sem trecho de história,
    ganharam falas do próprio RPG. Os textos do RPG não mudaram.
  - **Duelo e Ordem** ganharam cena (antes eram só texto e botões).
  - **Tela de carregamento** ocupa o celular inteiro. No app aparecia pequena
    no meio do preto; achado no teste do iPhone simulado.
  - **Nome embaixo do ícone no iPhone:** só "Kravenox" (o nome inteiro
    aparecia cortado).
- **Correção no app de Android (2026-12-23e):** um toque no botão voltar valia
  por dois, e na luta ele saía da partida em vez de abrir a pausa. Achado no
  teste do Android simulado. No site nada muda, por isso ele continua na 23d
  (publicar de novo faria todo mundo baixar 12 MB à toa).
- **Complemento (versão 2026-12-23f): segunda revisão de tudo, tela por tela.**
  - **Começo.** *Era:* abertura → tela inicial → Começar. *Passou a ser:* quem
    é novo toca na abertura e cai direto na história e na primeira luta. Os
    botões da tela inicial aparecem aos poucos (Loja, Presente e Missões depois
    do capítulo 1; Baús, Vigília e Online depois do 2; Passe, Evento e Mais
    jogos depois do 3; "Arriscar" a partir do 3). *Por quê:* eram 9 botões de
    uma vez, antes de a pessoa saber jogar.
  - **A página do livro.** Na primeira vez em cada mundo, a pintura do mundo e
    o trecho do capítulo, escrito aos poucos; também no fim do Livro I e do
    Livro II. No primeiro mundo o Kravenox sai da sombra enquanto o texto
    conta. *Por quê:* o livro é o que o jogo tem de único e quase não
    aparecia para quem só jogava.
  - **Maestria do Cisma.** *Era:* com todas as melhorias no máximo, os
    fragmentos não serviam para mais nada. *Passou a ser:* uma melhoria sem
    fim (+1% de vida e de dano por nível, preço 60 + 12 por nível). Fragmento
    só se ganha jogando: não é "pagar para vencer".
  - **Conta.** O convite mostra as vantagens, espera os outros avisos e, para
    quem disser "Agora não", só volta depois de 3 dias ou 4 capítulos (antes,
    a cada abertura do jogo).
  - **Confirmações.** Apagar progresso, colar progresso, excluir conta e sair
    da Ordem abrem uma janela com Cancelar e Confirmar (era "toque de novo").
    A mesma janela serve no site e nos apps.
  - **Avisos.** As novidades liberadas vêm juntas numa janela, na hora certa.
    Quem perde e tem fragmentos vê o botão Melhorias no lugar de Mundos.
  - **Melhorias com festa.** Comprar acende a linha e mostra o ganho; quando o
    nível muda a forma do Kravenox, uma janela mostra a forma nova (antes
    mudava em silêncio). Nas primeiras vitórias o segundo botão é Melhorias,
    porque quem só apertava "Próximo capítulo" nem descobria que elas existem.
    Um aviso conta que o Pesadelo abriu. Recorde no Abismo tem cara de vitória.
  - **Telas.** Conquistas com os prêmios prontos em cima e "Pegar os prêmios";
    ficha do monstro com desenho e barra de caça; Ecos, Formas, Loja e baú do
    beta tester com as artes em alta; mão desenhada no tutorial.
  - **Sem trancos.** Os ícones e a pintura da tela inicial carregam durante a
    barra da abertura; os monstros do capítulo, enquanto a pessoa monta os
    quadros (o chefe chegava com um tranco); skins em miniatura nas listas
    (menos 30 MB de memória). Num celular lento simulado, abrir a tela inicial
    caiu de 1 s para 0,4 s.
  - **Colar no app.** Dentro do app não existe o "Colar" do sistema: as janelas
    de código ganharam um botão Colar.
  - **Erros corrigidos.** Entrar na conta pela abertura não mostrava resposta;
    trocar rápido de aba no ranking podia deixar a lista da outra aba; com 12
    nomes ou mais, o último ficava embaixo do texto; relógio adiantado travava
    a Vigília; o evento da semana virava às 21h de domingo (agora à
    meia-noite); o Altar dos Ecos não valia para o Eco Dourado; "+1
    fragmentos"; textos em português na versão em inglês.
- **Correção (versão 2026-12-23g):** quem entrava na conta num celular novo, com
  progresso alto, abria a tela Melhorias quebrada (a lista de botões guardada
  não conhecia a linha da Maestria). A 23f ficou no ar da 1h06 às 5h52 de 23/12 (horário de Brasília).
- **Complemento (versão 2026-12-23h):**
  - **Passe, temporada 3: A Biblioteca do Fim.** Começa sozinha em 16/1/2027,
    quando acaba a temporada 2. *Por quê:* sem ela o Passe ficaria só com
    fragmentos, sem nada na trilha paga, justo na época de entrar nas lojas.
    Quatro skins com material próprio, tiradas do mundo 14 do livro:
    Pergaminho (trilha grátis), Tinta, Runas e Vitral; duas auras, uma moldura
    e dois títulos. Os itens só aparecem na loja e na coleção quando a
    temporada começa, e uma janela avisa cada temporada nova.
  - **Instalar no celular (site).** Botão em Ajustes. No Android o Chrome
    instala o jogo como aplicativo, em tela cheia e com o mesmo progresso; no
    iPhone uma janela mostra o passo a passo e lembra da conta, porque o ícone
    novo do iPhone começa do zero.
  - **Prévia do link.** Mandar o link no WhatsApp agora mostra a capa, o nome
    e a frase do jogo (antes ia só o endereço). A página também passou a se
    declarar em português, para o Chrome não oferecer tradução.
  - **Convite da conta** só depois do capítulo 2.
  - **Testes.** O robô que toca em tudo agora também troca de progresso no meio
    do jogo (é o que teria achado o erro da 23f), e há um teste que abre o
    jogo em qualquer data e fuso.

## 2026-12-23: monstros e chefes esculpidos em 3D, e o cristal que sobrava (versão 2026-12-23i)

O Rone jogou e avisou duas coisas: um dos chefes "parecia desenho de criança de
4 anos", e a fase deu cristal demais para trocar a loja, então ficou fácil.

- **Arte dos monstros.**
  - **Era:** A Coisa que Dormia, o Devorador, o Rei do Vazio e cinco monstros
    eram recortes chapados feitos por código; a Larva-Mãe, a Sentinela sem Rosto
    e o Gigante do Colosso eram a pintura do monstro comum esticada.
  - **Passou a ser:** os 14 monstros e chefes e o Gigante foram esculpidos em 3D
    (`godot/ferramentas/esculpir`), cada um como o livro descreve. A Coisa não
    tem mais olho nem boca: é "pedra, sombra e raízes", com uma abertura
    vertical no lugar do rosto e os dedos cobertos por cristais (cap. 7). O
    Gigante é "uma montanha que se move", de armadura e olhos dourados (cap. 17).
    O Servo tem corpo comprido, asas de cristal e olhos vazios (cap. 21). O
    Thornox continua o mesmo.
  - **Por quê:** os recortes destoavam dos cenários, e o ciclope de boca em
    zigue-zague contrariava o livro. As artes antigas ficam em
    `godot/ferramentas/esculpir/antes`.
- **Cristal (essência).** Medido com robôs: até 154 cristais de uma Fonte numa
  fase só, e até 184 trocas de loja numa parada.
  - Trocar custava sempre 2; agora cada troca seguida custa 1 a mais (2, 3, 4...)
    e volta a 2 na fase seguinte.
  - A Fonte rende nas 5 primeiras passadas de cada fase e depois seca. Pedra
    maldita, Raio Faminto e Eco Dourado têm um tanto por fase (10, 15 e 12).
  - O cristal dos monstros cai aos poucos do capítulo 7 ao 16 (até 72%) e volta
    a subir do 30 ao 56, porque os preços também sobem. No Abismo não mudou.
  - O preço da troca e o limite da Fonte também valem no Abismo. Medido com 36
    partidas de cada versão (capítulo 40): dano do meio 5,4 contra 5,0 milhões,
    dentro da variação normal, então os recordes antigos seguem alcançáveis.
- **Conta forte.**
  - **Era:** com as melhorias no máximo, a vida não caía de 85% até o capítulo
    30, com ou sem cristal sobrando.
  - **Passou a ser:** nos capítulos do modo normal, os monstros acompanham parte
    da vantagem de quem tem mais melhorias que o esperado para o capítulo. Quem
    está no esperado não sente nada. A Maestria vale inteira, e o Pesadelo, os
    modos, o Abismo e o Desafio não mudaram.
  - **Por quê:** só limitar o cristal quase não mudava a dificuldade para quem
    já é forte.
  - **Medida** (robô que joga como gente, tudo no máximo): de 100% de vitórias com
    a vida em 88% no pior momento, para 97% com a vida em 77%.
- **Raiva do Cisma (novo).** Cada derrota seguida no mesmo capítulo dá +8% de
  dano na próxima tentativa, até 40%; vencer zera. Aparece na tela da derrota.
  *Por quê:* com o jogo mais difícil, um robô chegou a perder 8 vezes no mesmo
  capítulo; com a Raiva, no máximo 4. Os chefes dos capítulos 20 e 26 também
  ficaram um pouco mais leves.
- **Lojas.** As imagens de batalha, Fúria, chefe, modos e duelo foram refeitas com
  os monstros novos, e as fotos da janela de instalar também.

## 2026-12-23: sons e músicas mais sombrios (versão 2026-12-23j)

O Rone jogou e avisou: o som que faz "clain" ao pegar o item da loja toca de novo
a cada passada e ficou chato; e pediu "ar mais sombrio pras músicas e efeitos".

- **Efeitos.**
  - **Era:** um sino agudo (celesta e glockenspiel) servia para tudo: menus,
    encaixar item e cada passada por Cristal e Fonte. O Escudo tocava uma
    fanfarra de harpa e sino a cada passada. Fundir tocava dois sons juntos.
  - **Passou a ser:** cada ação tem o seu som, e nenhum tem sino agudo. Encaixar
    é uma laje de pedra; fundir, um golpe grave; Cristal, Fonte e Escudo são quase
    um sussurro, com quase 1 segundo de espera entre um e outro, e o Cristal fica
    calado com a vida cheia. Garras, morte de monstro e raio têm variações, e
    qualquer som repetido vai ficando mais baixo.
  - Feitos com pedra, osso, ferro grosso, respiração, metais graves e coro baixo
    (`godot/ferramentas/musica/efeitos.py`), com volume medido no alto-falante do
    celular.
- **Músicas (as 25).** A composição é a mesma do RPG; mudou o clima
  (`godot/ferramentas/musica/sombrio.py` e `orquestra.py`):
  - cinco temas estavam em tom maior e passaram para o tom menor (Além, A Cidade,
    Origem, Estrelas e Sem Nome);
  - os acordes "de esperança" dos outros foram trocados por acordes escuros que
    também servem à melodia (conferido nota por nota por `sombrio.py`);
  - tudo desceu três semitons e ficou um pouco mais lento;
  - no lugar de flauta, celesta, caixinha de música e sinos agudos: clarineta
    grave, fagote, violoncelos, coro de homens, trombones, um sino de igreja ao
    longe, um zumbido grave que nunca para, vento e gemidos de metal.
- **Guardado:** as versões anteriores estão em `versoes-antigas/sons-2026-12-22` e
  `versoes-antigas/musicas-2026-12-22`, com os programas que as geraram.

## 2026-12-23: abertura animada dentro do jogo (versão 2026-12-23k)

O Rone mandou o vídeo de divulgação a um amigo e disse: "isso aí vai ser a abertura e
a propaganda, né, ficou lindo".

- **Era:** só a tela de título (o Kravenox parado e o nome). O vídeo era só propaganda.
- **Passou a ser:** a propaganda continua sendo o vídeo. O jogo ganhou uma abertura
  própria de 19,6 segundos, no mesmo estilo e com as mesmas frases: os olhos no escuro,
  "Você é o vilão", quatro chefes do livro, "Cada quadro é um golpe", Thornox na luz e
  Kravenox na sombra, e o nome.
- **Por que não o vídeo:** ele tem 12 MB e dobraria o download. A abertura é desenhada na
  hora (`cine_*` em `jogo.gd`) e soma 0,3 MB, mais 0,26 MB da trilha, baixada uma vez.
- **Trilha própria** (`godot/ferramentas/musica/abertura.py`), com um golpe em cada corte
  e o tema do Kravenox no fim. A imagem segue o relógio do som.
- Toca uma vez, depois do primeiro toque (no navegador o som só sai depois de um toque).
  Um toque pula. Para rever: "Ver abertura" na tela de título.
- O Thornox da abertura foi recortado da estátua original
  (`kravenox/3d/thornox-estatua-base.jpg`) por `godot/ferramentas/cinema.py`.
- **Primeira loja do novato:** era sorteada e podia vir só cura, deixando a primeira luta
  sem ataque. Agora são duas Garras e um Cristal (8 + 8 + 9, a essência inicial inteira),
  e a segunda loja sempre traz algo que dá para fundir. O resto do jogo continua sorteado.

## 2026-12-23: carregamento novo e pacote mais leve (versão 2026-12-23l)

O Rone gravou a tela do iPhone abrindo o jogo. A gravação mostrou duas falhas:

- **A tela de carregamento era a de novembro.** Ela já tinha sido trocada três vezes, mas
  o arquivo se chamava sempre `index.png`, e o guardador do jogo no celular só busca nome
  novo. **Passou a ser:** todo arquivo guardado leva a impressão digital no nome.
- **O logo e o Kravenox pulavam** quando o jogo entrava, e havia duas barras, uma depois da
  outra. **Passou a ser:** a página de carregamento é montada com fotos da própria tela de
  título, nas mesmas medidas, e a barra continua de onde parou.
- **Pacote do site:** de 13,3 para 10,8 MB. Saíram ícones que só as lojas usam, e as peças
  grandes da interface ganharam compressão leve (conferida lado a lado).
- A mesma gravação confirmou a abertura animada num iPhone de verdade: imagem e som com
  3 a 5 centésimos de segundo de diferença, sem engasgo.

## 2026-12-23: formas do Kravenox que mudam de verdade (versão 2026-12-23m)

A tela Formas dizia que o Kravenox mudava de forma, mas só a cor da luz em volta mudava. O
Rone viu as formas novas e aprovou: "Maravilhoso, isso mesmo, siga a essência, aquele outro
era horrível, vou pedir pra aproveitar essa evolução no mmo".

- **Era:** o mesmo boneco nas dez formas, com uma aura de cor diferente.
- **Passou a ser:** cada forma tem corpo próprio, pela folha original dele ("evolução visual
  por níveis"): rachaduras acesas na casca, lâminas em brasa que brotam dos ombros e do
  quadril, e asas da forma 8 em diante. O tamanho também cresce um pouco.
- **Regra do universo respeitada:** "a silhueta principal é fixa; a evolução acrescenta
  espinhos, marcas, olhos, aura e corrupção". O boneco da estátua continua o mesmo.
- **Níveis:** iguais aos de antes (1, 3, 6, 10, 15, 21, 28, 36, 46 e 58).
- **Tela Formas:** dez cartas; as que faltam aparecem só como sombra. Tocar numa abre a
  imagem grande e diz quantas melhorias faltam. O botão "Mostrar no Kravenox" esconde as
  lâminas de quem prefere o boneco limpo.
- **Publicada** em 23/12 à noite, junto com o Thornox novo, depois do OK do Rone ("pode fazer tudo").

## 2026-12-23: o Kravenox inteiro em 3D, para o Reino Quebrado Online

- **Era:** só existiam imagens. O arquivo 3D da estátua não está guardado em lugar nenhum.
- **Passou a ser:** um corpo 3D esculpido por código, com a frente medida em cima da arte
  oficial e lado, costas e cauda pela folha da criatura. As dez formas saem dele, com 18
  ossos e três animações (parado, andando, atacando), em arquivos de menos de 1 MB.
- Ficam em `kravenox-jogar/kit-kravenox/evolucoes`, só no ramo `claude/new-session-7fm2ni`.
- Os 16 chefes e monstros esculpidos para o jogo também viraram modelos leves, em
  `kravenox-jogar/kit-kravenox/criaturas` (`godot/ferramentas/esculpir/criatura_glb.py`).
- Se o arquivo da estátua (STL) aparecer, ele passa a valer no lugar deste corpo.

## 2026-12-23: o Thornox vira o guardião de luz (versão 2026-12-23m)

- **Era:** a estátua azul de rosto claro, olhos pretos e sorriso aberto, igual em todos os mundos.
- **Passou a ser:** o corpo do Kravenox em azul, olhos dourados acesos, boca fechada com presas e
  runa na testa, com armadura e luz dourada. Aparece na luta, no bestiário e na abertura.
- **Por quê:** ao ver em 3D a versão da estátua, o Rone disse: "tem muito cara de bobão, não gostei
  dele não; se quiser dar uma aperfeiçoada vai servir pro seu jogo também". Depois de ver a nova na
  luta e na abertura: "com luz é melhor, pode fazer tudo".
- **Coerência com o universo:** a ficha diz que "Kravenox e Thornox têm o mesmo corpo: um é a
  sombra, o outro é a luz". No Livro 2 há um Thornox Coroado de roupa negra e sem luz; o Rone
  preferiu o de luz nos jogos.
- **Ele também evolui** (`THORNOX_FORMAS`, em `jogo.gd`): armadura até o mundo 4, aurora até o 9,
  asas até o 14 e o sol do 15 ao 19. O corpo tem sempre o mesmo tamanho na tela.
- As artes são fotos do modelo 3D feito para o MMO (`kravenox-jogar/kit-kravenox/herois/thornox`).
  As antigas estão em `godot/ferramentas/esculpir/antes/thornox-estatua*.png`.

## 2026-12-24: cada mundo com a sua cara (versão 2026-12-24a)

- **Era:** os mesmos quadros cinza nos 19 mundos, só com outro tom, por cima da pintura escurecida.
- **Passou a ser:** um caminho esculpido em 3D para cada mundo (basalto com Essência, pedra com raízes,
  ponte de madeira, calçada em brasa, gelo com neve, ferro, livros, pergaminho, constelações, flores, grama),
  com clima próprio (vaga-lumes, brasas, neve, chuva, páginas, runas, pétalas, borboletas) e a pintura mais clara.
- **Por quê:** o Rone reparou: "eu vi que nos mundos não mudaram muita coisa, né".
- O miolo da laje é calmo de propósito: é onde ficam o "+" e o desenho do poder. As fendas acesas foram
  diminuídas nos mundos 1, 9, 10, 13 e 18 depois de ver a primeira tela de um jogador novo.
- A laje antiga (`assets/ui/laje.png`) continua no projeto e entra sozinha se faltar a do mundo.

## 2026-12-24: os irmãos lutam junto, e três mapas novos (versão 2026-12-24a)

- **Era:** Thornox, Lyra e Seraphyne em 3D eram só do MMO ("favor não misturar", 23/12).
- **Passou a ser:** eles entram no Quadros do Cisma como bônus de quem conquista. Palavras do Rone: "tente
  aproveitar essas imagens pro seu jogo também, quem sabe criar um módulo sobre esses personagens, um bônus
  pra quem conquista algo, ou mapas novos" e "pode juntar os jogos, quem manda é o livro".
- **O livro decide quando cada um chega:** Thornox depois do capítulo 6 (O Sangue dos Irmãos), Lyra depois do
  10 (A Filha Esquecida), Seraphyne depois do 18 (O que Existia Antes). As frases que eles falam na luta são
  do RPG do livro.
- **O que fazem:** um por vez anda atrás do Kravenox e usa um poder de tempos em tempos (Lança de Luz, Barreira
  de Memórias, Mãos do Vazio). Cada um tem dez formas, por conquista: vencer o mapa, capítulos, usos do poder,
  chefes e Pesadelo. Na 3 devolvem parte do golpe, na 6 seguram um golpe fatal por partida, na 10 o poder
  alcança todos. É a mesma ideia das dez evoluções do MMO.
- **Os mapas:** A Primeira Cidade (só elites, e o Devorador vem duas vezes), A Árvore Branca (multidão de fracos,
  e cada volta cura) e O Eclipse (apaga dois poderes de cada vez, mas rende mais essência). Caminho em forma de
  muralha, de árvore e de eclipse, cenário esculpido e música própria. A primeira vitória dá uma aura.
- **Nada disso é vendido.**
- **Equilíbrio, medido com o robô:** sem irmão, a menor vida média fica em 78%; com um irmão na forma 10, de 80%
  a 84%. Na primeira versão a Lyra levava a 95%, então o escudo dela diminuiu e os monstros sentem uma parte
  da ajuda (`acompanha()`). O mapa do Thornox era impossível logo depois do capítulo 6 e ficou mais leve no começo.
- **Depois, no final:** juntar o RPG 2D, que já tem os 76 capítulos (pedido do Rone).

## 2026-12-24: as músicas dos mapas dos irmãos

- O Rone pediu: "cuida bem das músicas que você já estava fazendo novas". As 25 regravadas em 23/12 não
  foram tocadas.
- As três novas seguem o mesmo método: `memoria` (Árvore Branca) e `seraphyne` (Eclipse) são os temas delas no
  RPG do livro, e `auren` (Primeira Cidade) foi para o tom menor, como as outras. Mesmo volume (-18 LUFS),
  mesmo timbre, laço sem emenda.

## 2026-12-24: a família completa, com a Erya e a Mãe (versão 2026-12-24b)

- **Era:** três irmãos (Thornox, Lyra e Seraphyne) e três mapas. A tela chamava-se "Irmãos".
- **Passou a ser:** cinco companheiros e cinco mapas. Como a Mãe não é irmã, a tela virou **"Família"** (botão,
  título e o cartão "Mapas da Família" em Modos).
- **Por quê:** o Rone liberou a sequência inteira: "pode fazer, não precisa mais pedir autorização" e "pode
  fazer tudo".
- **Quando cada uma chega:** nos capítulos em que entram no grupo no RPG do livro. A Erya, depois do 50, que é o 15 do
  Livro II (O Mundo sem Nome); a Mãe, depois do 55, que é o 20 (Quando a Fonte Morreu). No livro elas aparecem antes: a
  Erya no 36 (II-1), e a Mãe é libertada no 47 (II-12). Quem já tinha passado do 50 recebe as duas ao abrir o jogo.
- **O que fazem:** a Erya faz o próximo poder do caminho disparar duas vezes (Mil Possibilidades); a Mãe corta tudo
  em volta e devolve um pouco de vida (Voltem, os Dois). As dez formas seguem as mesmas conquistas dos outros três.
- **Os mapas:** *As Mil Portas* (os monstros saem de quatro portas, mas cada bênção vale por duas) e *O Entre* (quem
  morre volta uma vez, mais fraco, e deixa essência de novo; o caminho cruza em dois lugares). Cada um com cenário,
  caminho esculpido, música e aura próprios. **Nada disso é vendido.**
- **Equilíbrio, medido com o robô nos capítulos 53, 60 e 67:** sem ninguém, a menor vida média fica em 60%; com a
  Erya, de 68% a 69%; com a Mãe na forma 10, 78%. As Mil Portas ficaram em 76% e O Entre em 70%, depois de
  apertados: na primeira medida estavam fáceis demais (79% e 76%).

## 2026-12-24: Caos e o Primeiro Irmão viram chefes

- **Era:** os capítulos 43 e 46 repetiam chefes que já tinham aparecido.
- **Passou a ser:** cada um tem o chefe que o livro põe lá. **Caos** no 43 (Livro II, cap. 8, "O Nascimento do Caos"):
  seis olhos, cada um mostrando um mundo; ele troca dois poderes de lugar, e no fim da onda tudo volta. **O Primeiro
  Irmão** no 46 (cap. 11, "A Prisão entre Mundos"): quatro braços, seis asas, rosto sem boca e coração negro; fica mais
  forte com o tempo e se levanta uma vez. Também são os chefes d'As Mil Portas e d'O Entre.
- **O Caos foi refeito no mesmo dia (24c).** Na 24b ele saiu com o corpo de placas coloridas, porque só o capítulo 8 tinha
  sido lido. O fim do 7 diz como ele é: "um corpo de raízes e ossos, seis olhos no rosto e, no peito, uma marca que
  nenhum deles conhecia". Quem manda é o livro: virou uma caveira de seis olhos, com raízes no lugar dos músculos,
  costelas abertas e a marca acesa. A versão de placas está em `godot/ferramentas/esculpir/antes/caos-de-placas.*`.
- **Conferidos com o texto do livro no mesmo dia:** A Coisa que Dormia (I-7), o Gigante do Vazio (I-17), o Devorador (I-29
  e 30), o Rei do Vazio (I-34) e o Primeiro Irmão (II-11). Esses já estavam de acordo.
- As outras aparições dos chefes antigos não mudaram.

## 2026-12-24: três músicas novas, e as 25 não foram tocadas

- `escolha` (As Mil Portas), `despedida` (O Entre) e `caos` (a luta contra o Caos), com o mesmo método, o mesmo
  volume (-18 LUFS) e o laço sem emenda. A `escolha` nasceu alegre demais e foi para o tom menor.

## 2026-12-24: aviso comprido em duas linhas

- **Era:** a faixa de aviso no alto da luta encolhia a letra até caber numa linha só. A regra d'As Mil Portas ficava
  de ponta a ponta e pequena demais para ler no celular.
- **Passou a ser:** frase comprida quebra em duas linhas do mesmo tamanho. Vale para todos os avisos do jogo.

## 2026-12-24: quem acompanha o Kravenox anda na trilha, do outro lado (versão 2026-12-24d)

- **Era:** um "elástico" puxava o irmão até um ponto ao lado do Kravenox. Ele deslizava por cima dos vãos, cortava as
  quinas na diagonal e trocava de lado quando o Kravenox virava.
- **Passou a ser:** ele pisa nos mesmos quadros, com passos de verdade (quem já tem asas vai planando), mas do outro
  lado da volta. Quando a onda começa, cada um sai do meio para um lado; quando acaba, os dois voltam. Nas 24 trilhas
  ele fica sempre em cima do caminho e nunca a menos de um quadro e meio do Kravenox (está nos testes).
- **Por quê:** o Rone mandou um vídeo: "a movimentação de quem está seguindo o Kravenox meia ruim, sai muito da
  trilha" e "podia ele fazer um outro caminho?".
- **No livro também é assim:** "Thornox pela frente, Kravenox pelas sombras" (Livro I, cap. 7).
- A ajuda da Lyra, da Erya e da Mãe chega ao Kravenox por um fio de luz, já que elas agora estão longe dele. Nada mudou
  na força dos poderes.
- A frase "Fique perto de mim, irmão" não combinava mais e deu lugar a "Então eu vou com você" (Livro I, cap. 24).

## 2026-12-24: símbolos dos poderes em 3D e golpes com arte própria (versão 2026-12-24d)

- **Era:** dez símbolos planos. O do Esmagamento parecia um relógio de pedra, e o dos Espinhos, uma bolinha. Na luta, os
  Espinhos e o Rasgo atiravam bolinhas escuras, e o Esmagamento era um aro fino.
- **Passou a ser:** os dez símbolos esculpidos em 3D, com a mesma forma e a mesma cor de antes, para ninguém ter de
  reaprender. O do Esmagamento é o chão se abrindo dentro de um círculo. Na luta, os espinhos brotam em volta dele e
  saem voando, o chão racha e a onda vai **até o limite exato da área do golpe**, e o Rasgo é uma meia-lua que corta.
  Vale também para a Horda e o Duelo.
- **Por quê:** o Rone: "o símbolo do ataque em área acho ele meio feio e não sugere o ataque em área, e o ataque dos
  espinhos acho ele muito zuado".
- **Dano, alcance e quantidade não mudaram**, só o desenho.
- Os símbolos antigos estão em `godot/ferramentas/esculpir/antes/icones/`.

## 2026-12-24: os companheiros deslizam, sem pulinhos (versão 2026-12-24e)

- **Era:** na 24d, quem ainda não tinha asas (formas 1 a 7) andava com pulinhos, balançando o corpo; da forma 8 em diante, planava.
- **Passou a ser:** os cinco deslizam em todas as formas, um pouco acima do chão e inclinados para onde vão. A trilha e o lado
  oposto ao Kravenox continuam iguais.
- **Por quê:** o Rone, vendo o vídeo da 24d: "não gostei dos pulinhos deles sem andar, prefiro eles deslizando como no final do
  vídeo". As figuras são uma imagem só, sem pernas que se mexem: pular sem andar ficava falso.

## 2026-12-24: o RPG 2D continua um jogo à parte, sem mexer nele

- **Era:** a combinação "depois vamos juntar o 2D ainda no final". Perguntei se podia pôr no Quadros do Cisma uma cena
  curta antes de cada capítulo, e entendi o "Continuar" do Rone como um sim. Ele não tinha lido a pergunta.
- **Passou a ser:** o RPG 2D fica como está, independente, com o link dele ("o 2d tem que ficar original", "o 2d vc não vai
  mexer nele né"). Nada dele foi mudado, e nada das cenas foi publicado.
- **Em aberto, para o Rone pensar:** se o Quadros do Cisma ganha ou não essas cenas. As falas vêm do livro, não do RPG. O
  texto das 76, conferido com o livro e em inglês, está guardado em `godot/ferramentas/historia/`; o jogo não usa.
- **Aprendido:** "Continuar" não vale como resposta a uma pergunta que muda o rumo. Antes de começar, confirmar.

## 2026-12-25: a história do livro entra no jogo, em conversas (versão 2026-12-25a)

- **Era:** o jogo tinha os 76 capítulos, mas quase não contava a história: um trecho do livro ao chegar em cada mundo e as
  Crônicas, que pouca gente abre.
- **Passou a ser:** antes de cada capítulo, uma conversa curta (4 a 8 falas) entre o Kravenox e quem aparece naquele capítulo
  do livro, com a pintura do mundo atrás. Um toque mostra a frase, outro passa; **Pular** fecha.
- **Por quê:** o Rone viu a imagem de exemplo e aprovou: "vc tá trazendo o livro e o 2d pra cá? Se for é genial", "seria
  extraordinário", "fica à vontade, pode fazer tudo". O RPG 2D não foi tocado: continua um jogo à parte.
- **O livro manda:** as 435 falas são frases do livro. `ferramentas/historia/cenas.py` compara cada uma com o texto do
  capítulo e acusa a que não estiver lá ou estiver fora de ordem. Quem fala também foi conferido com o livro (o RPG tinha
  trocado o dono de algumas falas).
- **Não atrapalha quem quer jogar:** aparece uma vez só por capítulo; quem já venceu não vê de novo; dá para desligar nos
  Ajustes ("Conversas do livro"), e quem pula três seguidas recebe esse aviso uma vez. No Pesadelo e nos outros modos não
  aparece. Nas Crônicas, o botão "Ver a conversa" mostra de novo.
- **Convite para o RPG 2D:** nas Crônicas, "Viver a história inteira: jogue o RPG".
- **35 personagens novos em 3D**, esculpidos por `ferramentas/esculpir/gente.py` com a descrição do livro; o que o livro não diz
  segue os retratos do RPG. A lista do que é do livro e do que é escolha do desenho está em
  `kravenox/universo/personagens/elenco-das-conversas.md`.
- **O companheiro aparece na forma que a pessoa já conquistou**, até a sétima: as asas das últimas cobririam quem está ao lado.

## 2026-12-25: os personagens são os mesmos nos três jogos, sem refazer desenho (versão 2026-12-25a)

- **Era:** os 35 personagens novos das conversas seguiam o livro, mas em cores que ele não diz (cabelo, roupa, olhos) alguns
  tinham saído diferentes do RPG 2D: a Velha de capuz vinho, a Criança loira, a Senhora de vestido azul.
- **Passou a ser:** o Rone lembrou que "os personagens têm que bater nos 3 jogos" e explicou: "vc fez já os desenhos pro mmo, é
  só pra não fazer de novo". Então:
  - o Kravenox, a família e os chefes usam **os desenhos que já existiam**, os mesmos do kit do MMO (`kit-kravenox`). Cheguei a
    trocar as cores do Devorador e do Gigante para imitar o RPG e desfiz: ficaram como estavam;
  - os 35 que ainda não existiam em lugar nenhum tiveram as cores acertadas pela tabela do RPG 2D, que é a base;
  - eles vão para o kit (`kit-kravenox/personagens`), para o MMO usar os mesmos.
- **Duas mudanças de aparência que estão no livro:** a Origem fica humana (Livro II, cap. 31; no jogo, a partir do 66) e o
  Primeiro Silêncio ganha "o rosto de Kravenox" (Livro II, cap. 37; no jogo, a partir do 72). Lista: `CENA_MUDA`, em `jogo.gd`.
- **Regra para os próximos:** antes de desenhar alguém, ver se já existe no kit; se não existir, livro primeiro, cores do RPG
  depois, e o desenho novo vai para o kit.

## 2026-12-25: os monstros que marcham não balançam mais como João bobo (versão 2026-12-25b)

- **Era:** a Sentinela do Vazio, o Soldado de Pedra, a Coisa que Dormia, a Sentinela sem Rosto e o Thornox chefe andavam
  tombando a figura inteira para um lado e para o outro, com pulinhos (a cabeça da Sentinela sem Rosto ia e vinha 10 pontos).
- **Passou a ser:** andam firmes, inclinados para onde vão; o peso cai a cada pisada e levanta uma poeira do lado do pé que
  pisou. Os chefes que flutuam (Caos, Rei do Vazio, Devorador, Primeiro Irmão) balançam bem menos: são pesados.
- **Por quê:** o Rone reclamou do andar dos heróis no trailer do MMO, "igual João bobo", e disse lá que no Quadros do Cisma
  acontecia o mesmo. É a mesma queixa dos pulinhos dos companheiros (24e). O Kravenox já trocava de passo sem balanço.
- **Só o desenho mudou:** velocidade, alcance e força são os mesmos.
- **No kit:** o clipe `andando` dos modelos 3D tem o mesmo balanço. O MMO já resolveu do lado dele, calculando o passo por cima
  do esqueleto (`mmo/3d/andar.js`); por isso os `.glb` não foram refeitos. O aviso está nos guias do kit.

## 2026-12-25: a loja refeita para vender de verdade, sem dar vantagem (versão 2026-12-25c)

- **Pedido do Rone:** "revisar a parte das vendas, tudo o que vai ser cobrado... acertar a loja, valores, passes, ver se o passe condiz com as
  novidades, colocar novidades de skin", e depois: "pensa em que mais podem comprar... a intenção é ganhar uma renda a mais com uma coisa que
  tô a vida inteira imaginando... ficar esperto pra depois, com atualização, continuar vendendo, mas não quero que tenha ganho real".
- **Era:** uma lista comprida com miniaturas escuras. As skins à venda eram o mesmo boneco com outra cor. O botão de comprar só abria um aviso.
  O Passe não tinha nada da família, e a temporada 4 (15/2 a 16/3/2027), época provável do lançamento, estava vazia.
- **Passou a ser:**
  - **Skins esculpidas em 3D**, que andam em 3D na luta com passo de verdade (perna, joelho e braço, com a cabeça firme). As quatro de R$ 4,90
    (Gelo, Dourado, Vazio e Brasa) foram refeitas com material de verdade, e quem já tinha ganhou a versão nova. Quatro **lendárias** de R$ 9,90
    são o Kravenox de outros tempos, do livro. As antigas estão em `esculpir/antes/skins/`.
  - **Mascotes** (R$ 3,90), **caminhos** (R$ 3,90) e **trajes da família** (R$ 4,90). Os mascotes e os trajes do Thornox saíram do livro. Os trajes das
    outras são só outras cores da escultura aprovada: não valem como fato do livro.
  - **Passe Lendário**, R$ 24,90: o Passe e, na hora, a skin lendária da temporada e mais um enfeite. Foi ideia do Rone em novembro ("se a pessoa pagar a
    mais, tipo 24,99, recebe bem mais"). O Passe comum continua R$ 14,90.
  - **Temporada 4, A Corte dos Reis**, inteira. A 2 ganhou um mascote na trilha grátis, para todo mundo provar, e a 3, o Livro Vazio.
  - **Preços revistos:** aura de R$ 3,90 para 2,90 e moldura de 2,90 para 1,90 (perto de uma skin, não valiam). Pacotes com desconto conferido por teste.
  - **A Vigília de 24 horas saiu da venda e do Passe:** rendia mais fragmentos, e fragmento é força. Quem já tinha continua com ela.
- **Continua vendendo sozinha:** itens com data aparecem no dia marcado, sem versão nova (`lojas/produtos.md` tem o calendário).
- **O que foi do Passe volta, três meses depois da temporada:** o da trilha paga, avulso (skin R$ 6,90, lendária R$ 9,90); a skin da trilha grátis passa a
  sair nos baús, de graça. Era: quem não jogou naquele mês ficava sem para sempre. Por quê: ninguém é pressionado pelo relógio, a loja tem novidade
  marcada até junho de 2027 sem arte nova, e o Passe segue sendo o melhor negócio (o conteúdo pago de cada um custa bem mais avulso; o teste
  confere). A explicação do Passe avisa disso antes da compra.
- **Ninguém é enganado nem forçado:** sem contagem regressiva, sem oferta que some, sem sorteio pago. A ficha diz o que vem, mostra como fica na luta e
  avisa quando o companheiro do traje ainda não chegou. As contas da loja não estão ligadas: nada é cobrado hoje.
- **Conferido:** `testes/loja.gd` joga a mesma luta com cada item ligado, e o resultado é idêntico.
- **Ideia guardada:** vender a leitura do livro dentro do jogo, quando o Rone terminar a revisão.

## 2026-12-25: as skins que se ganham jogando também foram esculpidas (versão 2026-12-25c)

- **Era:** as 22 skins de conquista, evento, festa e Passe eram o mesmo boneco pintado de outra cor. Ao lado das novas, pareciam de outro jogo.
- **Passou a ser:** cada uma tem material próprio: cristal lapidado, vidro de vulcão, prata lavrada, vitral de igreja, basalto boiando em lava, papel com a
  primeira página do livro escrita no corpo. Andam em 3D na luta. Quem já tinha ganhou a versão nova.
- **Cuidado que fica:** as letras gravadas são inventadas, para não copiar alfabeto nem símbolo que já existe. Desenho em forma de sol com raios
  quebrados foi descartado por lembrar um emblema de ódio: não usar.
- **As lâminas da evolução acompanham a skin (25d):** eram sempre roxas e brigavam com a prata, o ouro e o vitral. Agora têm a cor dela.
- As versões antigas estão em `godot/ferramentas/esculpir/antes/skins/`.

## 2026-12-25: quem já está longe vê a história sem recomeçar (versão 2026-12-25c)

- **Era:** a conversa aparece antes de cada capítulo novo. Quem já tinha vencido só via abrindo capítulo por capítulo nas Crônicas.
- **Passou a ser:** nas Crônicas, "Ver a história desde o começo" passa as conversas de todos os capítulos vencidos, em sequência, com o nome de cada
  um na abertura. Dá para pular para a próxima, sair e continuar depois. Quem já jogava é convidado uma vez, ao abrir o jogo.
- **Por quê:** o Rone perguntou: "vou ter que recomeçar pra ver a história, certo?".

## 2026-12-25: a família corre com as próprias pernas (versão 2026-12-25e)

- **Era:** os cinco companheiros deslizavam um pouco acima do chão (24e). Antes disso davam pulinhos (24d).
- **Passou a ser:** cada um corre de verdade, no mesmo passo do Kravenox: o pé prende no chão e as pernas andam pelo tanto que o corpo
  andou, em qualquer velocidade. São oito quadros de corrida e um parado, para os cinco, nas dez formas e nos seis trajes.
- **Por quê:** o Rone, jogando a 25d: "o Kravenox correndo inclusive está estupendo, a tela sim, menos o Thornox que fica deslizando".
  Ele tinha preferido deslizar porque a figura era uma imagem só; com o corpo em 3D andando, deslizar é que ficou falso.
- **Como:** `godot/ferramentas/esculpir/familia_corre.py` usa a escultura e o esqueleto de cada um (os mesmos do MMO) e o passo de
  `skins3d.py`. As esculturas de vestido ganharam uma meia escura por dentro, senão o sapato aparecia solto na corrida.

## 2026-12-25: o Kravenox sem skin também corre em 3D (versão 2026-12-25e)

- **Era:** só quem usava uma skin esculpida via o Kravenox correr em 3D. Sem skin, a luta mostrava o boneco antigo, em pontos.
- **Passou a ser:** o Kravenox de sempre, preto e de olhos vermelhos, corre com o mesmo passo e a mesma escultura das skins. A figura de frente
  dele, na tela inicial e nas Formas, continua a que o Rone aprovou.
- **Por quê:** com a família correndo de verdade, o boneco em pontos ao lado dela parecia de outro jogo.
- **Como:** função `original` em `godot/ferramentas/esculpir/skins3d.py`; a tira está em `godot/assets/skins/original/anda.png`.

## 2026-12-25: Crônicas em quadros e cartazes dos mundos (versão 2026-12-25e)

- **Era:** a tela das Crônicas mostrava a ilustração antiga do mundo (480 x 200, feita antes das pinturas novas), um texto curto dentro de uma
  caixa grande e quase vazia e três botões empilhados. Os cartões da tela Mundos usavam as mesmas ilustrações.
- **Passou a ser:** cada capítulo é um quadro do storyboard: a pintura do mundo, quem aparece no capítulo em 3D, o título e a frase do livro.
  Embaixo, uma tira com o quadro de cada capítulo vencido (os dois próximos aparecem trancados). Dá para arrastar a imagem para mudar de
  capítulo, tocar nela para ver a conversa e rolar a tira. Cada mundo aberto ganhou um cartaz com quem aparece nele; o trancado mostra só a
  paisagem, para não contar quem vem.
- **Por quê:** o Rone: "gostei muito das storyboards, muito mesmo, só aquela tela que mandei print que achei muito ainda estilo antigo".
- As 19 ilustrações antigas estão em `godot/ferramentas/esculpir/antes/mundos/`. As novas saem do próprio jogo:
  `godot/ferramentas/loja/quadros.gd` fotografa e `quadros.py` monta.

## 2026-12-25: personagem de teste no máximo, só para o dono (versão 2026-12-25e)

- **O pedido do Rone:** "pega o meu char e deixa ele no lvl máximo, que aí consigo entrar em tudo e procurar erros" e "depois a gente deleta ele".
- **Como é:** nos Ajustes, só na conta do dono, há "Personagem de teste (tudo no máximo)". Abre os 76 capítulos (também no Pesadelo), as dez
  formas, a família na décima forma, o acampamento, os ecos, o grimório, a loja e os modos.
- **O progresso de verdade não corre risco:** ele vai para um arquivo à parte antes de ligar (se não der para guardar, o teste não liga), e
  continua na conta. Com o teste ligado, nada é mandado para a conta, para os rankings nem para a Ordem. "Apagar o personagem de teste" traz o
  progresso de volta como estava. "Apagar progresso", com o teste ligado, faz a mesma coisa.
- Se ele não estiver na conta, um código pessoal em "Código de presente" também liga. No repositório fica só a impressão digital.

## 2026-12-26: auras e molduras esculpidas de verdade (versão 2026-12-26a)

- **Era:** a aura só trocava a cor de um brilho fraco atrás do Kravenox, e na luta quase não se via. A moldura era uma linha fina em volta dos
  quadros com poder. As duas são vendidas (R$ 2,90 e R$ 1,90), saem na trilha do Passe e no Pacote do Apoiador.
- **Passou a ser:** cada uma das 16 auras tem um círculo que gira no chão, peças em pé em volta dele (as de trás passam por trás) e coisas que
  voam: neve e cristais no gelo, redemoinho no Vazio, cortinas de luz na aurora, pedras com runas, a tinta que sobe do chão, um eclipse
  debaixo dos pés. As 6 molduras são bordas esculpidas: ouro com rubis, rocha em brasa, ferro com cristal do Cisma, céu com estrelas, vitral e
  prata com safiras. Aparecem na luta, na tela inicial, na do Kravenox, na loja e no Passe. Preços e forma de ganhar não mudaram, e
  continuam sem dar vantagem nenhuma.
- **Por quê:** revisando a loja com tudo aberto, ficou claro que a pessoa pagava e quase não via o que comprou.
- **O corvo do Rei das Asas** (mascote da temporada 4) foi refeito com penas: a asa esquerda saía cortada na imagem. O antigo está em
  `godot/ferramentas/esculpir/antes/mascotes/`. Os mascotes ficaram maiores na luta e, na tela inicial, saíram de cima do botão Pactos.
- **Da mesma revisão:** o nome da forma ficava escondido atrás das asas (foi para o alto da tela Kravenox) e o "COMBO" saía cortado na beirada.
- **Avisos:** um aviso de prêmio podia apagar outro que chegasse junto (o do evento da semana passava por cima do "Nova forma"). Agora cada um
  espera a vez (`avisar()` e `fila_avisos`).
- **Como:** `godot/ferramentas/esculpir/auras3d.py` e `auras3d_acabamento.py`; no jogo, `AURAS`, `desenhar_aura()` e `desenhar_moldura()`.

## 2026-12-26: os modos e o Acampamento refeitos (versão 2026-12-26b)

- **O pedido:** o Rone mandou entrar nos módulos novos e dizer com sinceridade se estavam bons de verdade. Não estavam todos. Bons: Família e os
  mapas dela, Crônicas e conversas, Loja, Passe. Fracos: Horda e Refúgio (chão e paredes lisos, metade da tela preta, sem perigo no começo),
  Caçada repetitiva, Acampamento e Ecos eram listas com bolinhas de luz.
- **Modos, o desenho:** as salas foram esculpidas (`salas3d.py`): a praça da torre, três ambientes na Caçada (masmorra, cripta e templo), o quarto
  do Refúgio com a noite que clareia, o campo e o céu do Colosso. A tela Modos ganhou cartazes (`ferramentas/loja/cartazes_modos.py`).
- **Horda:** antes os monstros vinham um a um e a vida nunca caía. Agora vêm em bandos, quase metade vai atrás do Kravenox, setas avisam o lado, e
  espantar muitos em seguida recarrega os dois golpes.
- **Caçada:** antes era andar em roda e atirar. Agora há colunas que param tiros, estacas que ferem os dois lados, monstros que brilham em
  vermelho e saltam (bater numa coluna deixa eles tontos) e reforços pelo portão da sala 3 em diante.
- **Refúgio:** quando a porta caía, os monstros paravam na soleira (defeito antigo). Agora entram.
- **Acampamento:** era uma lista. Virou uma clareira na beira da Cratera: cada construção aparece nela, com um canteiro enquanto não existe e
  três tamanhos, um por nível. Preços e efeitos não mudaram.
- **Ecos, ícones e avisos:** esculpidos. Os avisos mostram o prêmio (antes eram caixas quase vazias), Mais jogos tem um cartaz por jogo, e cada
  Pacto tem o seu ícone. O gorro de Natal ficou rasgado pelos espinhos. Os desenhos antigos estão em `godot/ferramentas/esculpir/antes/`.
- **Defeitos corrigidos na revisão:** o texto da compra saía da tela (o "+3% de chance de crítico", por exemplo); na Ordem, o Gigante da semana
  aparecia como uma Sentinela; o botão Evento encostava no Baús nas telas curtas.
- **Dificuldade:** medida com robô (`pressao.gd`), não com gente, e com poucas partidas por caso, então serve de guia e não de prova. Nível 1: venceu
  todas (Horda 8 de 8, Caçada 12 de 12, Refúgio 6 de 6). Nível 3: Horda 8 de 8, com a vida caindo até 30% numa delas; Caçada 12 de 12, por um
  fio no capítulo 22 (de 3% a 12%); Refúgio 2 de 5, só com o capítulo 70. Horda no nível 5: 5 de 6; no nível 7: nenhuma de 6. Caçada no nível 5: 3 de 8; no nível 8: nenhuma de 8, e uma delas parou no
  limite de 7 minutos do teste. Falta a opinião de quem joga no celular.
- **Uma pista falsa:** um "impasse" na Caçada (ninguém ganhava nem perdia) era do robô, que fugia em roda e nunca parava para atacar. O jogo estava
  certo; o robô foi corrigido, e os números acima são dele já corrigido.
- **Rumo dos outros jogos:** o RPG 2D nunca se mexe. A Plataforma foi liberada pelo Rone para esta conversa melhorar, depois do que o MMO pedir e
  de terminar a revisão do Quadros do Cisma.

## 2026-12-26: a segunda caça a defeitos (versão 2026-12-26c)

- **O pedido:** "terminar de revisar esse que ainda deve ter muito bug". Tinha. As rondas anteriores olhavam telas paradas; desta vez os robôs
  usaram o jogo como gente usa um celular: dois dedos, app fechado no meio, internet ruim, dia virando, tela girando.
- **O jogo só escutava um dedo.** Na Horda e no Duelo, quem andava com um polegar e batia com o outro não era atendido, e toques rápidos com as
  duas mãos se perdiam nos menus. Agora todos os dedos valem. Conversa e página do livro continuam passando só com o primeiro, para não pular fala.
- **O controle ficou mais vivo:** o círculo acompanha o dedo (virar para o outro lado responde na hora) e o Kravenox anda também no intervalo
  entre as ondas da Horda, quando antes ficava travado.
- **Toque sem querer:** as cartas de poder, o fim da partida e as janelas esperam uns décimos de segundo antes de aceitar toque, porque abrem com
  o dedo do jogador ainda na tela. Toque cancelado pelo celular não vale como clique.
- **Conversas:** o jogo esquecia, ao ser reaberto, até onde a pessoa tinha visto. A conversa do capítulo atual voltava, e o convite para ver a história
  desde o começo aparecia para quem tinha acabado de vê-la.
- **Nuvem:** uma cópia estragada na conta parecia "maior" que a boa e entrava no lugar dela (o jogo voltava ao capítulo 1). Agora é conferida antes de
  comparar, as compras dos dois celulares se somam e o progresso de antes fica guardado em `antes-da-nuvem.json`.
- **Risco:** o pote de quem arrisca mais uma onda sumia se o app fechasse na tela de vitória. Agora fica guardado. E sair pela pausa no meio da onda de
  risco vale como cair (metade), que é o que o jogo promete; antes guardava o pote inteiro.
- **Na tela:** a skin nova ficava escondida atrás das cartas; os monstros viravam manchas brancas na multidão; na Horda o Kravenox saía pela metade.
- **Conferido:** 283 fechamentos ao acaso sem perder nada; a virada do ano (semana 53, festa, Passe) em dois fusos; Abismo até a onda 400; tela girando em
  todos os modos; sessão longa sem a memória crescer. Continua valendo: nada disso foi num celular de verdade.


## 2026-12-26: a Plataforma é refeita do zero (a antiga continua guardada)

- **Era:** o Kravenox Plataforma publicado em `kravenox-jogar/plataforma/` (novembro de 2026): blocos de brinquedo, letra de desenho, ovo, fada, lobo e maldição.
- **Passou a ser:** um jogo de ação de lado, sombrio, com a história do livro na ordem (Abismo Carmesim, Vila Sem Nome, Templo da Primeira Raiz, Câmara dos Cristais,
  Vale dos Mortos). As fases são esculpidas inteiras em 3D a partir de um mapa e fotografadas; o Kravenox evolui a cada chefe, pelas formas da folha do Rone, e ganha um
  poder de cada vez. A vida escorre (a fome) e quem alimenta é o que ele derruba. Fonte em `plataforma/`.
- **Por quê:** o Rone: "se quiser mexer no plataforma fique a vontade ele e todo seu depois que acabar as demandas do mmo e terminar de revisar esse". O jeito antigo tinha a
  cara e as regras parecidas demais com as de um jogo antigo conhecido, e a cara que ele rejeita nos outros jogos (infantil).
- **O que não muda:** a versão antiga fica no ar até as cinco fases novas ficarem prontas, e depois continua guardada em `plataforma/antiga/`. O RPG 2D não se mexe.

## 2027-01-01: a Plataforma virou "Kravenox: Irmãos Espinhos", e quem cuida de quê

- **Era:** a Plataforma nova, começada aqui em 26/12, com cinco fases planejadas.
- **Passou a ser:** um jogo completo de 16 fases, com todo o Livro I, feito em outra conversa do Rone (canal "plataforma") a partir do commit `159cd6f` desta. O nome foi escolhido por
  ele. O código veio do ramo `claude/plataforma-refeita` e agora está junto neste ramo.
- **Por quê:** o Rone pediu lá, com as palavras dele, o jogo inteiro; e em 28/12 pediu para as conversas dos três jogos ficarem alinhadas.
- **Divisão:** esta conversa cuida do Quadros do Cisma e esculpe os desenhos que o MMO pedir; a do MMO cuida do jogo on-line. O RPG 2D não se mexe.
