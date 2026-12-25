# Para publicar o Quadros do Cisma nas lojas

Situação em 23/12/2026. Regras conferidas nessa data; os links estão no fim.
As lojas mudam as regras: conferir de novo na hora de enviar.

## O que já está pronto

| Item | Onde |
|---|---|
| App de Android, feito para o Android 16 (API 36), que o Google exige | montado sozinho a cada mudança: [Releases · App de Android](https://github.com/The3dig/kravenox-jogo-casual/releases/tag/app-android) |
| App de iPhone, feito com o Xcode 26 (SDK do iOS 26), que a Apple exige | [Releases · App de iPhone](https://github.com/The3dig/kravenox-jogo-casual/releases/tag/app-iphone) |
| Nome, descrições e palavras-chave, em português e inglês | `lojas/textos.md` |
| 8 imagens por idioma para cada loja (10 na Apple, o máximo que ela aceita), capa e ícones (refeitas em 24/12/2026; em 25/12 a quarta passou a ser a história do livro; as antigas em `versoes-antigas/lojas-2026-12-23` e `lojas-2026-12-24`) | `lojas/imagens/` |
| Política de privacidade | https://the3dig.github.io/kravenox-jogar/privacidade.html (inglês: `privacy.html`) |
| Vídeo de divulgação de 32 segundos, em português e inglês | entregue ao Rone na conversa; para refazer, `godot/ferramentas/loja/` (`video.sh`, `legendas.js`, `monta-video.sh`) |
| Página para excluir a conta (o Google exige uma na internet) | https://the3dig.github.io/kravenox-jogar/excluir-conta.html |
| Excluir conta dentro do jogo (as duas exigem) | Online → Excluir conta |

## O que só o Rone pode fazer

1. **Criar um e-mail do jogo** (por exemplo, no Gmail). Ele aparece para todo
   mundo nas lojas, então não use o pessoal. Falta colocá-lo na política de
   privacidade (marcado com `<!--CONTATO-->`).
2. **Abrir a conta do Google Play:** US$ 25, uma vez só. Pede documento.
3. **Juntar 12 pessoas com Android** (o e-mail Google de cada uma). Conta
   pessoal nova só publica depois de um teste fechado com pelo menos 12
   pessoas inscritas por 14 dias seguidos. Vale chamar umas 15, para sobrar.
4. **Conta da Apple:** US$ 99 por ano. Dá para deixar para depois do Google.

### Atenção ao endereço

Numa conta pessoal, o Google mostra ao público o nome completo, o país e o
e-mail do jogo. **Se o jogo tiver compras, mostra também o endereço completo.**
Se não quiser o endereço de casa na loja, o caminho é abrir a conta como
empresa (CNPJ) antes de ligar as compras. Vale decidir isso antes do passo 2.

## Ordem que eu sugiro

1. Google primeiro, **sem compras** (é o que o app faz hoje: só mostra o que se
   consegue jogando). Os 14 dias de teste começam a contar.
2. Durante o teste, juntar as opiniões e corrigir.
3. Pedir a publicação no Google.
4. Abrir a conta da Apple e enviar para o TestFlight.
5. Ligar as compras (Passe a R$ 14,90, pacote e confortos) numa atualização.

## Respostas dos formulários

**Google · Segurança dos dados**
- Coleta dados? Sim, só de quem cria conta.
- Quais: *ID do usuário* (o nome de usuário e um número sorteado),
  *outras ações no app* (progresso e recordes) e *outro conteúdo gerado pelo
  usuário* (sugestões).
- Para quê: *funcionalidade do app* e *gerenciamento da conta*. Compartilha com
  terceiros? Não. Dá para usar sem fornecer? Sim, a conta é opcional.
- Criptografia no envio: sim. Dá para pedir exclusão: sim (link acima).

**Apple · Privacidade do app**
- *Identificadores → ID do usuário*, *Conteúdo do usuário → Conteúdo do jogo* e
  *Outros conteúdos do usuário*: ligados à pessoa, só para funcionalidade do
  app, **não** usados para rastreamento. (O app já declara o mesmo.)

**Classificação indicativa (as duas)**
- Violência: de fantasia, contra monstros, sem sangue realista. Medo: leve.
- Sexo, drogas, palavrão, apostas: não.
- Jogadores interagem? Sim: nome no ranking, na Ordem e no Duelo. Não há chat.
- Compras no app: não, por enquanto.
- Itens sorteados: sim, em baús **grátis**, nunca vendidos.

**Público-alvo (Google):** 13 anos ou mais. **Anúncios:** não tem.
**Acesso ao app:** tudo abre sem conta.

## Regras para não esquecer

- **Nunca vender baú, nem moeda que abra baú.** A Lei 15.211/2025 (ECA
  Digital), em vigor desde 17/03/2026, proíbe caixa de recompensa paga em jogo
  que crianças e adolescentes possam acessar. As nossas são grátis, então pode.
- **Nada à venda deixa mais forte** (decisão do Rone: nada de Pay to Win).
- Compra dentro do app só pelo sistema da loja, que fica com uma parte. No
  Google, 15% do primeiro US$ 1 milhão por ano (conferir a tabela na hora).
- **APK de teste mandado por fora da loja:** desde 30/09/2026 o Google exige
  desenvolvedor verificado no Brasil, começando pelos apps instalados por
  lojas. Instalar o arquivo direto ainda funciona, mas isso deve apertar em
  2027. Mais um motivo para usar o teste fechado do Google Play.

## Quando a conta do Google existir (parte técnica)

1. Criar a chave da loja **fora do repositório** e guardar uma cópia segura:
   `keytool -genkeypair -keystore kravenox-loja.keystore -alias kravenox -keyalg RSA -keysize 4096 -validity 10000`
2. No GitHub, em Settings → Secrets and variables → Actions, criar
   `ANDROID_CHAVE_BASE64` (o arquivo em base64) e `ANDROID_CHAVE_SENHA`.
3. Rodar a montagem "App de Android": além do APK, sai o arquivo `.aab` para
   enviar à Play. Testado em 23/12/2026 com uma chave descartável: o arquivo é
   válido, funciona do Android 7 ao 16, atende a exigência de memória de 16 KB
   e o download na loja fica em cerca de 68 MB.
4. Para as compras: criar os produtos na Play, instalar o plugin de cobrança e
   mudar `COMPRAS_LIGADAS` para `true` em `godot/scripts/jogo.gd`.

## Quando a conta da Apple existir (parte técnica)

1. Em App Store Connect → Usuários e acesso → Integrações, criar uma chave de
   API com acesso de administrador.
2. No GitHub, criar os segredos `APPLE_TIME` (Team ID), `APPLE_EMISSOR`
   (Issuer ID), `APPLE_CHAVE_ID` e `APPLE_CHAVE_BASE64` (o arquivo .p8 em base64).
3. Rodar "App de iPhone" à mão, com a opção de enviar para a App Store Connect
   marcada. **Também não foi testado ainda.**
4. O app é só para iPhone (funciona no iPad em modo iPhone), então não precisa
   de imagens de iPad.

## Refazer as imagens

```sh
# fotos do jogo em alta (pt e en), depois a montagem com título e moldura
xvfb-run -a -s "-screen 0 1200x2400x24" $GD --path godot --resolution 1080x2250 -s ferramentas/loja/fotos.gd -- --saida=FOTOS/pt --idioma=pt
python3 godot/ferramentas/loja/icone.py <kravenox>/3d/kravenox-3d-sem-base.jpg FOTOS/figura.png
node godot/ferramentas/loja/prints.js FOTOS lojas/imagens
```

## Fontes

- Google, Android 16 (API 36) para app novo desde 31/08/2026: https://support.google.com/googleplay/android-developer/answer/11926878
- Google, 12 testadores por 14 dias: https://support.google.com/googleplay/android-developer/answer/14151465
- Google, o que aparece do desenvolvedor: https://support.google.com/googleplay/android-developer/answer/13628312
- Google, memória de 16 KB: https://developer.android.com/guide/practices/page-sizes
- Google, exclusão de conta: https://support.google.com/googleplay/android-developer/answer/13327111
- Google, imagens da loja: https://support.google.com/googleplay/android-developer/answer/9866151
- Google, taxas: https://support.google.com/googleplay/android-developer/answer/112622
- Google, desenvolvedor verificado: https://android-developers.googleblog.com/2026/06/android-developer-verification.html
- Apple, SDK do iOS 26 desde 28/04/2026: https://developer.apple.com/news/upcoming-requirements/
- Apple, tamanhos das imagens: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- Apple, TestFlight: https://developer.apple.com/testflight/
- ECA Digital (Lei 15.211/2025): https://planalto.gov.br/ccivil_03/_ato2023-2026/2025/lei/l15211.htm
