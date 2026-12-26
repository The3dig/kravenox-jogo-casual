# Testes do Quadros do Cisma

Robôs e conferências usados na revisão de dezembro de 2026. Os caminhos dentro
dos scripts (`/home/user/ferr/...`, `/tmp/...`) são os da máquina da nuvem em
que rodaram: numa sessão nova, ajustar o caminho do Godot e das pastas.

| Arquivo | O que faz |
|---|---|
| `massacre.sh` + `macaco.gd` | "macacos" que tocam e arrastam ao acaso em todas as telas e contam erros e travas |
| `saves.gd` | abre o jogo com 137 progressos estragados e desenha todas as telas |
| `bal.sh` + `balanco.gd` + `resumo_bal.py` | campanhas completas de robô: em que capítulo ele perde e quantas vezes |
| `bal2.sh` | muitas campanhas de robô, 4 por vez, com as derrotas por capítulo |
| `esperto.sh` + `esperto.gd` | robô que joga como gente (troca a loja até achar peça igual e funde tudo), com conta normal ou com tudo no máximo |
| `instrumenta.py` + `eco.sh` + `economia.gd` + `resumo_eco.py` | de onde vem cada cristal, quantas trocas e quanto sobra, por capítulo |
| `varia.sh` | cópia leve do projeto com constantes trocadas, para comparar equilíbrios |
| `chefes.gd` | fotos de cada chefe, dos monstros e do Colosso dentro da luta |
| `inicio.sh` | mede a dificuldade dos primeiros capítulos com vários sorteios |
| `modos.sh` + `modos.gd` | robôs de Horda, Colosso, Refúgio e Caçada, por capítulo e nível |
| `abismo.sh` + `abismo.gd` | ondas e dano do robô no Abismo |
| `abismo2.sh` + `abismo2.py` | muitas partidas de Abismo, 4 por vez, para comparar duas versões |
| `online.gd` | conta, nuvem, ranking, Ordem e Duelo contra o servidor local (`wrangler dev`) |
| `atualiza.js` | quem tem a versão velha recebe a nova sem perder progresso |
| `navegador.js` | abre o site como um iPhone, confere música e o modo sem internet |
| `entalhe.js` | fotos com a área do relógio e do entalhe do iPhone |
| `fotografar.sh` + `fotos.gd`, `luta.gd`, `grade.py` | fotos de todas as telas e de lutas, numa folha só |
| `voltar.gd` | o botão voltar do Android vale uma vez por toque |
| `desempenho.gd` | tempo gasto por quadro em cada tela |
| `historia.gd`, `telas3.gd` | fotos do jogador novo (do 1º toque ao cap. 5) e de todas as telas no meio e no fim do jogo |
| `regras.gd` | confere uma a uma as regras do cristal, da conta forte, da Raiva do Cisma e as artes dos monstros |
| `carrega.js` | filma o carregamento virando a tela de título (com o recorte do iPhone) |
| `cine.gd` | fotos da abertura animada nos segundos pedidos (`--tempos=0.8,3.2,...`) |
| `formas.gd` | fotos das dez formas nas telas do jogo e na luta |
| `formas_web.js` | as formas no navegador, como num iPhone: título, início, Kravenox, tela Formas e janela; mede o pior quadro |
| `cine_web.js` | a abertura no navegador como num iPhone: a imagem anda junto com a trilha? |
| `sons.gd` | qual som cada ação toca, variações, espera entre iguais e volume que cansa |
| `novidades.gd` | confere a página do livro, a Maestria, os botões aos poucos, as conquistas e os avisos |
| `janela_web.js` | as janelas de texto no navegador: conta, copiar e colar o progresso |
| `telas4.gd` | fotos dos modos em ação, telas de leitura, janelas de festa |
| `trancos.js` | quanto a tela trava ao abrir cada lugar, num celular lento simulado |
| `relogio.gd` | abre o jogo em qualquer data e fuso (com o programa `faketime`) e confere evento, passe, festa, presente e missões |
| `celular_novo.js` | celular novo: entrar na conta pela abertura e receber um progresso alto |
| `instalar.js` | o site é instalável? as janelas de instalar do Android e do iPhone |
| `sem_traducao.py` | textos que ainda não têm inglês |

## Os irmãos e os mundos (24/12/2026)

- `irmaos.gd`: chegada pelo capítulo do livro, conquistas, poderes, mapas, prêmios, toques, progresso estragado
  e as peças dos 22 mapas. `godot --headless --path . -s ferramentas/testes/irmaos.gd`
- `irmaos_web.js URL PASTA`: o mesmo caminho no navegador, por toque, medindo engasgos.
- `esperto.gd` aceita `--irmao=lyra --forma=5` (quem vai junto) e `--mapa=lyra` (joga o mapa), para medir a dificuldade.
- `fotos_mundos.gd` e `fotos_irmaos.gd`: fotos da luta em cada mundo e das telas dos irmãos.
- `macaco.gd` e `saves.gd` já passam pela tela, pelos mapas e por dados estragados dos irmãos.

## A ronda com tudo no máximo (26/12/2026)

- `ronda_teste.gd`: liga o personagem de teste dos Ajustes e fotografa o jogo inteiro. `--parte=telas|lutas|modos|janelas|familia|fins|auras|vendas`,
  `--idioma=pt|en`, `--saida=PASTA`. Precisa de tela (`xvfb-run`), em 540 x 960 ou 540 x 1168.
- `macaco.gd` aceita `--perfil=teste` (o macaco com tudo aberto), e `cronicas.gd -- --parte=teste` confere ligar, usar e apagar o personagem de teste.

## O olho e os modos (26/12/2026)

- `olho.py DESTINO`: faz uma cópia do projeto em que cada quadro é conferido: texto fora da tela, texto que passa da caixa, um em cima do outro, botão em
  cima de botão. Qualquer teste rodado na cópia imprime linhas `OLHO`. Não olha as lutas, onde os números voam de propósito.
- `modos_web.js URL PASTA [pt|en] [modos]`: joga os modos por toque na versão web. Acusa `NÃO ANDOU` quando um toque não muda a tela: a primeira versão ficou
  presa na janela da conta e dizia "nenhum erro" sem ter jogado nada. Olhe sempre as fotos.
- `pressao.gd -- --modo=horda --caps=8,20 --niveis=1,3 --vezes=2`: monstros vivos por onda e a menor vida, para acertar a dificuldade.
- `filme_modos.gd -- --modo=cacada --caps=30 --cada=2 --max=20 --saida=PASTA`: o robô joga e fotografa.

## A segunda caça a defeitos (26/12/2026)

Cada um destes achou defeito que as rondas de fotos não viam. Rodam sem tela (`--headless`), menos os marcados com **tela** (`xvfb-run`).

- `dedos.gd`: eventos de toque do celular, com dois dedos, toque cancelado, toque sem querer na hora em que uma janela abre, app indo para o fundo.
- `dedos_web.js URL PASTA`: o mesmo no navegador (anda com um dedo e bate com o outro). No `touchEnd` do emulador vai o dedo que **sai**.
- `reabrir.gd`: salva, lê de novo e compara campo por campo.
- `primeira.gd` (**tela** com `--saida=`): joga do zero como gente e fotografa cada tela na ordem em que aparece; `--guarda=PASTA` deixa o progresso de cada capítulo.
- `mata.gd`: o mesmo jogador, com o app morto em momentos ao acaso; nada pode sumir nem dobrar, e a luta volta de onde estava.
- `servidor_maluco.py PORTA` + `internet_ruim.gd`: respostas quebradas, trocadas, lentas e erro 500 nas telas on-line.
- `fundo.gd` (**tela**): Abismo na onda 30, 75, 150, 400 com o personagem no máximo: tempo por quadro e foto.
- `giro.gd` (**tela**): muda o tamanho da tela no meio de cada luta e modo.
- `pisca.gd` (**tela**, `--fixed-fps 60`): procura piscadas de um quadro só. `vazamento.gd` (**tela**): a memória cresce numa sessão longa?
- `olho.py` agora também confere o painel durante as lutas; `lutas_olho.gd` joga pedaços de lutas e modos na cópia dele.

