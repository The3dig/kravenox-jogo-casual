# Kravenox: Quadros do Cisma. Todo o jogo num nó só.
#
# O Kravenox anda sem parar por um caminho de quadros. Cada quadro guarda um
# poder comprado na loja; quando ele pisa no quadro, o poder dispara. Os
# monstros do livro chegam em ondas: 15 ondas, chefe na 5, na 10 e na 15.
#
# O visual vem das artes oficiais: o Kravenox e o Thornox são recortes das
# estátuas 3D (kravenox/3d), os monstros são recortes das pinturas
# conceituais (kravenox/arte/conceitos) e o fundo é a pintura da Cratera do
# Cisma. Tudo é desenhado em _draw() a partir de dados simples.
extends Node2D

const LARG := 480.0
const ALT_BASE := 820.0
var ALT := ALT_BASE        # altura útil: cresce nos celulares compridos (22/12, antes sobravam tarjas pretas)
var TELA := Rect2(0, 0, LARG, ALT_BASE)   # tudo o que aparece, com as sobras dos lados, de cima e de baixo
var TAM := 84.0
var PASSO_GRADE := 94.0
var OX := 57.0
var OY := 200.0
var LOJA_Y := 600.0      # onde começa o painel da loja: ALT - 220
const NIVEL_MAX := 5
const VERSAO := "2026-12-26c"   # aparece em Ajustes: diz qual versão está no aparelho
const FASES := 4             # ondas por capítulo; a 4ª tem chefe
const DANO_MONSTROS := 1.12
const ABISMO_VIDA := 2.05   # 14/11: o Abismo estava fácil (ficou fora do reforço dos capítulos)
const PESADELO_VIDA := 2.7   # 13/11: era 1.8; quem chega ao Pesadelo já tem as melhorias no máximo
const PESADELO_DANO := 1.7   # era 1.4
const VIDA_MONSTROS := 2.6  # 12/11: monstros mais duros (o jogo estava fácil demais)
const TOTAL_CAPITULOS := 76  # Livro I (35) + Livro II (41)
const CAPS_POR_MUNDO := 4
var CENTRO := Vector2(240, 383)   # meio do anel: onde o Kravenox espera entre as ondas
var ANEL: Array = []   # as casas (quadros) do mundo atual, cada uma uma vez (montado em montar_caminho)
var ROTA: Array = []   # a ordem em que o Kravenox anda: índices de ANEL; num cruzamento a mesma casa aparece 2 vezes
var ORDEM_LAJES := []   # os quadros de cima para baixo

# Caminhos dos mundos: voltas fechadas na grade (x, y), na ordem em que o
# Kravenox anda. Começam pequenos e crescem ao longo dos mundos.
const FORMAS := {
	"cruz": [[1, 0], [2, 0], [3, 0], [3, 1], [4, 1], [4, 2], [3, 2], [3, 3], [2, 3], [1, 3], [1, 2], [0, 2], [0, 1], [1, 1]],
	"degrau": [[0, 0], [1, 0], [2, 0], [2, 1], [3, 1], [4, 1], [4, 2], [4, 3], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]],
	"dente": [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [4, 1], [4, 2], [4, 3], [3, 3], [3, 2], [2, 2], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]],
	"cruz grande": [[1, 0], [2, 0], [3, 0], [3, 1], [4, 1], [4, 2], [4, 3], [3, 3], [3, 4], [2, 4], [1, 4], [1, 3], [0, 3], [0, 2], [0, 1], [1, 1]],
	"dois dentes": [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0], [5, 1], [5, 2], [5, 3], [4, 3], [4, 2], [3, 2], [3, 3], [2, 3], [2, 2], [1, 2], [1, 3], [0, 3], [0, 2], [0, 1]],
	"L pequeno": [[0, 0], [1, 0], [1, 1], [2, 1], [3, 1], [3, 2], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]],
	"L": [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [3, 2], [4, 2], [4, 3], [4, 4], [3, 4], [2, 4], [1, 4], [0, 4], [0, 3], [0, 2], [0, 1]],
	"escada": [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2], [3, 3], [4, 3], [5, 3], [5, 4], [4, 4], [3, 4], [2, 4], [1, 4], [0, 4], [0, 3], [0, 2], [0, 1]],
	"S": [[0, 0], [1, 0], [2, 0], [3, 0], [3, 1], [4, 1], [5, 1], [5, 2], [5, 3], [5, 4], [4, 4], [3, 4], [2, 4], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]],
	"T": [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [5, 0], [5, 1], [4, 1], [3, 1], [3, 2], [3, 3], [3, 4], [2, 4], [2, 3], [2, 2], [2, 1], [1, 1], [0, 1]],
	"ampulheta": [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [4, 1], [3, 1], [3, 2], [3, 3], [4, 3], [4, 4], [3, 4], [2, 4], [1, 4], [0, 4], [0, 3], [1, 3], [1, 2], [1, 1], [0, 1]],
	"H": [[0, 0], [1, 0], [1, 1], [2, 1], [3, 1], [3, 0], [4, 0], [4, 1], [4, 2], [4, 3], [4, 4], [3, 4], [3, 3], [2, 3], [1, 3], [1, 4], [0, 4], [0, 3], [0, 2], [0, 1]],
	"U": [[0, 0], [1, 0], [1, 1], [1, 2], [2, 2], [3, 2], [3, 1], [3, 0], [4, 0], [4, 1], [4, 2], [4, 3], [4, 4], [3, 4], [2, 4], [1, 4], [0, 4], [0, 3], [0, 2], [0, 1]],
	"laço": [[2, 0], [2, 1], [2, 2], [2, 3], [2, 4], [1, 4], [0, 4], [0, 3], [0, 2], [1, 2], [2, 2], [3, 2], [4, 2], [4, 1], [4, 0], [3, 0]],
	"laço duplo": [[1, 0], [1, 1], [1, 2], [1, 3], [1, 4], [2, 4], [3, 4], [4, 4], [4, 3], [4, 2], [4, 1], [4, 0], [5, 0], [5, 1], [5, 2], [4, 2], [3, 2], [2, 2], [1, 2], [0, 2], [0, 1], [0, 0]],
	# 24/12: os mapas dos irmãos
	"árvore": [[1, 0], [2, 0], [3, 0], [4, 0], [4, 1], [5, 1], [5, 2], [4, 2], [3, 2], [3, 3], [3, 4], [2, 4], [2, 3], [2, 2], [1, 2], [0, 2], [0, 1], [1, 1]],
	"eclipse": [[1, 0], [2, 0], [3, 0], [4, 0], [4, 1], [5, 1], [5, 2], [5, 3], [4, 3], [4, 4], [3, 4], [2, 4], [1, 4], [1, 3], [0, 3], [0, 2], [0, 1], [1, 1]],
	"muralha": [[0, 0], [1, 0], [1, 1], [2, 1], [2, 0], [3, 0], [3, 1], [4, 1], [4, 0], [5, 0], [5, 1], [5, 2], [5, 3], [4, 3], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1]],
	"marca": [[2, 0], [3, 0], [3, 1], [4, 1], [5, 1], [5, 2], [5, 3], [4, 3], [3, 3], [3, 4], [2, 4], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1], [1, 1], [2, 1]],
	"corrente": [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [2, 3], [2, 4], [1, 4], [0, 4], [0, 3], [1, 3], [2, 3], [3, 3], [4, 3], [4, 2], [4, 1], [3, 1], [2, 1], [1, 1], [0, 1]],
	"U grande": [[0, 0], [1, 0], [1, 1], [1, 2], [2, 2], [3, 2], [4, 2], [4, 1], [4, 0], [5, 0], [5, 1], [5, 2], [5, 3], [5, 4], [4, 4], [3, 4], [2, 4], [1, 4], [0, 4], [0, 3], [0, 2], [0, 1]],
}
# Um caminho por mundo (19): "anel LxA" é um anel retangular. Espelhado = true vira de lado.
const CAMINHO_DO_MUNDO := [
	["anel 3x3", false], ["anel 4x3", false], ["L pequeno", false], ["anel 4x4", false], ["cruz", false],
	["degrau", false], ["L", false], ["laço", false], ["cruz grande", false], ["escada", false],
	["S", false], ["T", false], ["laço duplo", false], ["H", false], ["U", false],
	["ampulheta", false], ["laço", true], ["escada", true], ["U grande", false],
]
# Os 76 capítulos do livro (títulos do RPG em kravenox-jogar/rpg/js)
const CAPITULOS := [
	"O Despertar no Reino Quebrado", "Ecos do Cisma", "As Sentinelas", "A Vila Sem Nome", "A Primeira Raiz",
	"O Sangue dos Irmãos", "A Coisa que Dormia", "Os Sinos do Vazio", "O Abismo entre os Irmãos", "A Filha Esquecida",
	"O Sétimo Sino", "A Escolha", "A Quarta Essência", "O Reino em Guerra", "A Cidade das Cinzas",
	"O Sangue da Essência", "O Gigante do Vazio", "O que Existia Antes", "O Coração do Primeiro", "A Queda de Valdora",
	"A Sala da Fonte", "O Homem que Kravenox Seria", "As Ruínas do Passado", "O Último Caminho", "A Última Batalha",
	"Depois do Fim", "Além das Montanhas", "A Primeira Cidade", "O Mundo que Virá", "A Queda da Primeira Cidade",
	"O Exército das Sombras", "O Rei dos Espinhos", "O Peso da Escolha", "O Rei do Vazio", "A Nova Essência",
	"A Cidade sem Nome", "O Irmão que Morreu", "O Último Rei", "A Guerra dos Mundos", "O Terceiro Espinho",
	"O Primeiro Mundo", "Aquilo que Sou", "O Nascimento do Caos", "A Cidade que Não Existia", "O Pai dos Devoradores",
	"A Prisão entre Mundos", "A Porta", "A Primeira Origem", "Os Antigos", "O Mundo sem Nome",
	"A Cidade dos Espinhos", "O Homem Antes do Rei", "O Rei do Último Mundo", "A Escolha que Não Foi Sua", "Quando a Fonte Morreu",
	"A Biblioteca do Fim", "O Primeiro Leitor", "O Mundo Depois do Fim", "Aquele que Existia Antes", "O Livro de Thornox",
	"O Destino de Thornox", "A Estrada entre as Estrelas", "A Porta Dentro de Thornox", "O que a Fonte Escondeu", "O Caminho até o Fim",
	"O Começo Depois do Fim", "Um Mundo sem Nome", "A Menina que Lembrava", "Aveline", "A Última Escolha de Aveline",
	"A Estrela Azul", "O Primeiro Kravenox", "A Escolha que Faltava", "O Último Inimigo", "O Mundo Verde",
	"O que Fica Depois do Fim",
]
# Começa simples: cada poder e cada monstro aparece a partir de um capítulo.
const ITEM_DESDE := {"garras": 1, "espinhos": 1, "cristal": 1, "raio": 2, "passo": 3, "esmagamento": 5, "fonte": 7, "rasgo": 9, "escudo": 4, "corrida": 6}
const MONSTRO_DESDE := {"larva": 1, "esfera": 2, "verme": 4, "sentinela": 6, "raiz": 10, "eco": 14, "fragmento": 18, "soldado": 26, "servo": 37}
# Melhorias permanentes, compradas com fragmentos ganhos a cada missão.
const MELHORIAS := [
	{"id": "vida", "nome": "Couraça de Espinhos", "desc": "+20 de vida", "max": 20, "custo": 4},
	{"id": "essencia", "nome": "Essência Guardada", "desc": "+6 de essência no começo", "max": 20, "custo": 4},
	{"id": "forca", "nome": "Fúria do Cisma", "desc": "+10% de dano dos poderes", "max": 20, "custo": 6},
	{"id": "passo", "nome": "Passo Predador", "desc": "+6% de velocidade", "max": 5, "custo": 5},
	{"id": "sorte", "nome": "Olho do Vazio", "desc": "+1 troca grátis por onda", "max": 2, "custo": 10},
	{"id": "defesa", "nome": "Pele de Pedra", "desc": "-3% do dano que ele recebe", "max": 10, "custo": 6},
	{"id": "critico", "nome": "Olhos de Brasa", "desc": "+3% de chance de crítico (dano em dobro)", "max": 10, "custo": 6},
]
# As formas do Kravenox (folha de sprites, universo/personagens/kravenox.md):
# ele muda de forma conforme o nível (1 + a soma das melhorias).
const FORMAS_KX := [
	[1, "Despertar Frágil"], [3, "Essência Retornando"], [6, "Espinhos Aflorados"], [10, "Sede de Poder"],
	[15, "Corrupção Crescente"], [21, "Vontade do Abismo"], [28, "Forma Corrompida"], [36, "Asas do Cisma"],
	[46, "Poder Terrível"], [58, "Soberano do Reino Quebrado"],
]
const CONQUISTAS := [
	{"id": "mundo1", "nome": "Vença o Mundo 1", "tipo": "feitos", "meta": 4, "premio": 10, "ic": "batalha"},
	{"id": "caps20", "nome": "Vença 20 capítulos", "tipo": "feitos", "meta": 20, "premio": 25, "ic": "batalha"},
	{"id": "livro1", "nome": "Vença o Livro I (35 capítulos)", "tipo": "feitos", "meta": 35, "premio": 50, "ic": "livro"},
	{"id": "caps55", "nome": "Vença 55 capítulos", "tipo": "feitos", "meta": 55, "premio": 60, "ic": "batalha"},
	{"id": "fim", "nome": "Vença os 76 capítulos", "tipo": "feitos", "meta": 76, "premio": 120, "ic": "coroa"},
	{"id": "est30", "nome": "Junte 30 estrelas", "tipo": "estrelas", "meta": 30, "premio": 20, "ic": "estrelaOuro"},
	{"id": "est100", "nome": "Junte 100 estrelas", "tipo": "estrelas", "meta": 100, "premio": 50, "ic": "estrelaOuro"},
	{"id": "est228", "nome": "Junte 228 estrelas", "tipo": "estrelas", "meta": 228, "premio": 150, "ic": "estrelaOuro"},
	{"id": "mae10", "nome": "Chegue à Maestria 10", "tipo": "maestria", "meta": 10, "premio": 60, "ic": "coroa"},
	{"id": "mae50", "nome": "Chegue à Maestria 50", "tipo": "maestria", "meta": 50, "premio": 200, "ic": "coroa"},
	{"id": "m500", "nome": "Espante 500 monstros", "tipo": "mortes", "meta": 500, "premio": 10, "ic": "caveira"},
	{"id": "m5000", "nome": "Espante 5.000 monstros", "tipo": "mortes", "meta": 5000, "premio": 40, "ic": "caveira"},
	{"id": "m25000", "nome": "Espante 25.000 monstros", "tipo": "mortes", "meta": 25000, "premio": 100, "ic": "caveira"},
	{"id": "chefes", "nome": "Derrote 10 chefes", "tipo": "chefes", "meta": 10, "premio": 15, "ic": "colosso"},
	{"id": "chefes60", "nome": "Derrote 60 chefes", "tipo": "chefes", "meta": 60, "premio": 35, "ic": "colosso"},
	{"id": "chefes250", "nome": "Derrote 250 chefes", "tipo": "chefes", "meta": 250, "premio": 80, "ic": "colosso"},
	{"id": "fusoes", "nome": "Funda itens 30 vezes", "tipo": "fusoes", "meta": 30, "premio": 12, "ic": "dado"},
	{"id": "fusoes300", "nome": "Funda itens 300 vezes", "tipo": "fusoes", "meta": 300, "premio": 45, "ic": "dado"},
	{"id": "nv5", "nome": "Leve um item ao nível 5", "tipo": "nivel5", "meta": 1, "premio": 15, "ic": "melhorias"},
	{"id": "nv5x15", "nome": "Leve 15 itens ao nível 5", "tipo": "nivel5", "meta": 15, "premio": 40, "ic": "melhorias"},
	{"id": "lendas", "nome": "Acenda os 6 poderes lendários", "tipo": "lendarias", "meta": 6, "premio": 60, "ic": "coroa"},
	{"id": "combinas", "nome": "Descubra as 8 combinações", "tipo": "sinergias", "meta": 8, "premio": 40, "ic": "grimorio"},
	{"id": "torre", "nome": "Defenda a torre 10 vezes", "tipo": "bonus", "meta": 10, "premio": 20, "ic": "torre"},
	{"id": "torre60", "nome": "Defenda a torre 60 vezes", "tipo": "bonus", "meta": 60, "premio": 50, "ic": "torre"},
	{"id": "furias", "nome": "Solte a Fúria 40 vezes", "tipo": "furias", "meta": 40, "premio": 25, "ic": "fogueira"},
	{"id": "combo", "nome": "Faça um combo de 20", "tipo": "combo", "meta": 20, "premio": 25, "ic": "corrida"},
	{"id": "modos", "nome": "Jogue 20 partidas nos Modos", "tipo": "modos", "meta": 20, "premio": 25, "ic": "modos"},
	{"id": "missoes", "nome": "Cumpra 30 missões do dia", "tipo": "missoes", "meta": 30, "premio": 40, "ic": "missoes"},
	{"id": "desafios", "nome": "Vença 10 Desafios do Dia", "tipo": "desafios", "meta": 10, "premio": 40, "ic": "desafio"},
	{"id": "abismo1", "nome": "Faça 1 milhão de dano no Abismo", "tipo": "abismo", "meta": 1000000, "premio": 40, "ic": "abismo"},
	{"id": "pesadelo", "nome": "Vença um capítulo no Pesadelo", "tipo": "feitos_p", "meta": 1, "premio": 15, "ic": "pactos"},
	{"id": "pesadelo20", "nome": "Vença 20 capítulos no Pesadelo", "tipo": "feitos_p", "meta": 20, "premio": 60, "ic": "pactos"},
	{"id": "pesadelo76", "nome": "Vença os 76 no Pesadelo", "tipo": "feitos_p", "meta": 76, "premio": 200, "ic": "pactos"},
	{"id": "asas", "nome": "Alcance a forma Asas do Cisma", "tipo": "nivel", "meta": 36, "premio": 30, "ic": "formas"},
	{"id": "soberano", "nome": "Alcance a forma Soberano", "tipo": "nivel", "meta": 58, "premio": 60, "ic": "formas"},
	{"id": "skins8", "nome": "Tenha 8 skins", "tipo": "skins", "meta": 8, "premio": 40, "ic": "colecao"},
]

# ---- evoluções de 9/11/2026 (ideias-evolucao.md) ----
# Quadros vizinhos no caminho que combinam. "*" = dois poderes iguais lado a lado.
const SINERGIAS := [
	{"a": "garras", "b": "espinhos", "nome": "Sangria", "desc": "os golpes desses quadros fazem o monstro sangrar por 3 s"},
	{"a": "raio", "b": "fonte", "nome": "Raio Faminto", "desc": "o raio dá +1 de essência por monstro atingido, até 15 por fase; a fonte rende em dobro"},
	{"a": "cristal", "b": "escudo", "nome": "Cristal Blindado", "desc": "a cura também vira escudo e o escudo também cura"},
	{"a": "esmagamento", "b": "rasgo", "nome": "Tremor do Abismo", "desc": "esses golpes deixam os monstros tontos por 1 s"},
	{"a": "passo", "b": "garras", "nome": "Bote", "desc": "o quadro onde o salto cai dispara duas vezes"},
	{"a": "corrida", "b": "espinhos", "nome": "Rastro de Espinhos", "desc": "correndo, cada casa por onde passa solta espinhos"},
	{"a": "raio", "b": "rasgo", "nome": "Fenda Elétrica", "desc": "o raio pula em mais 3 monstros e o corte atravessa mais", "secreta": true},
	{"a": "*", "b": "*", "nome": "Eco", "desc": "dois poderes iguais lado a lado: +25% de dano cada", "secreta": true},
]
# Poder no nível 5 + o poder parceiro em qualquer quadro = vira lendário na onda seguinte.
const LENDARIAS := {
	"garras": {"par": "passo", "nome": "Garras do Predador", "desc": "golpe muito maior, mais forte e que sempre faz sangrar"},
	"espinhos": {"par": "escudo", "nome": "Coroa de Espinhos", "desc": "24 espinhos que atravessam; cada disparo dá escudo"},
	"rasgo": {"par": "fonte", "nome": "Fenda do Vazio", "desc": "cinco cortes em leque, 50% mais fortes"},
	"raio": {"par": "cristal", "nome": "Tempestade da Essência", "desc": "o raio pula em 12 monstros e cura a cada pulo"},
	"esmagamento": {"par": "corrida", "nome": "Terremoto", "desc": "atinge a tela inteira e deixa todos tontos"},
	"fonte": {"par": "cristal", "nome": "Fonte Eterna", "desc": "muito mais essência e cura a cada passo"},
}
const BENCAOS := [
	{"id": "furia", "nome": "Fúria Antiga", "desc": "+12% de dano dos poderes"},
	{"id": "couro", "nome": "Couro de Espinhos", "desc": "+30 de vida máxima"},
	{"id": "ganancia", "nome": "Ganância", "desc": "cada monstro dá +1 de essência"},
	{"id": "ligeiro", "nome": "Pés Ligeiros", "desc": "o Kravenox anda 12% mais rápido"},
	{"id": "certeiro", "nome": "Olho Certeiro", "desc": "+8% de chance de crítico"},
	{"id": "barganha", "nome": "Barganha", "desc": "os itens da loja custam 1 a menos"},
	{"id": "cantos", "nome": "Cantos do Abismo", "desc": "quadros de canto dão +30% de dano"},
	{"id": "espelho", "nome": "Pele Espelhada", "desc": "devolve 40% do dano que ele leva"},
	{"id": "vampiro", "nome": "Sede", "desc": "cada monstro espantado cura 2 de vida"},
	{"id": "troca", "nome": "Olhar do Vazio", "desc": "+1 troca grátis por onda"},
	{"id": "pacto_sangue", "nome": "Pacto de Sangue", "desc": "dano ×1,5, mas −30% de vida máxima", "sombria": true},
	{"id": "avareza", "nome": "Avareza", "desc": "monstros dão o dobro de essência, mas a loja custa +3", "sombria": true},
	{"id": "frenesi", "nome": "Frenesi", "desc": "anda 30% mais rápido, mas leva 20% mais dano", "sombria": true},
]
const TRACOS := {"blindado": ["Blindado", Color8(170, 180, 200)], "veloz": ["Veloz", Color8(255, 160, 60)],
	"vampiro": ["Vampiro", Color8(255, 50, 70)], "divisor": ["Divisor", Color8(120, 230, 120)]}
const PACTOS := [
	{"id": "velozes", "nome": "Monstros Velozes", "desc": "+25% de velocidade", "pts": 1},
	{"id": "cara", "nome": "Loja Cara", "desc": "itens custam +3", "pts": 1},
	{"id": "robustos", "nome": "Monstros Robustos", "desc": "+40% de vida", "pts": 2},
	{"id": "sem_cura", "nome": "Sem Descanso", "desc": "não cura entre as ondas", "pts": 2},
	{"id": "elites", "nome": "Horda de Elite", "desc": "muito mais monstros de elite", "pts": 2},
	{"id": "fragil", "nome": "Kravenox Frágil", "desc": "−30% de vida máxima", "pts": 3},
	{"id": "furiosos", "nome": "Monstros Furiosos", "desc": "+30% de dano dos monstros", "pts": 3},
]
const ICONE_PACTO := {"velozes": "passo", "cara": "loja", "robustos": "peledepedra", "sem_cura": "fogueira", "elites": "horda", "fragil": "coracao", "furiosos": "olhosdebrasa"}
const REGRAS_DESAFIO := [
	{"id": "duas_armas", "nome": "Só Dois Poderes", "desc": "a loja só vende dois poderes"},
	{"id": "chefe_duplo", "nome": "Chefe Duplo", "desc": "a fase 4 tem dois chefes"},
	{"id": "pressa", "nome": "Pressa", "desc": "monstros 30% mais rápidos"},
	{"id": "sem_trocas", "nome": "Sem Trocas", "desc": "a loja não troca: compre o que vier"},
	{"id": "elites", "nome": "Só Elites", "desc": "todo monstro é de elite"},
	{"id": "vidro", "nome": "Vidro", "desc": "−40% de vida, mas +40% de dano"},
]
# Ecos: luzes da Essência que seguem o Kravenox. Abertos pelos baús dos mundos.
const ECOS := [
	{"id": "rubro", "nome": "Eco Rubro", "desc": "ataca um monstro perto a cada 2 s", "bau": 1, "cor": Color8(255, 80, 70)},
	{"id": "verde", "nome": "Eco Verde", "desc": "cura 4 de vida a cada 4 s", "bau": 2, "cor": Color8(110, 230, 140)},
	{"id": "dourado", "nome": "Eco Dourado", "desc": "+1 de essência a cada 4 s de onda, até 12 por fase", "bau": 3, "cor": Color8(255, 210, 90)},
	{"id": "azul", "nome": "Eco Azul", "desc": "+5 de escudo a cada 4 s", "bau": 4, "cor": Color8(120, 180, 255)},
]
const CONSTRUCOES := [
	{"id": "fogueira", "nome": "Fogueira", "desc": "+5 de cura entre as ondas", "max": 3, "custo": 15},
	{"id": "poco", "nome": "Poço da Essência", "desc": "+1 de essência no fim de cada onda", "max": 3, "custo": 15},
	{"id": "forja", "nome": "Forja", "desc": "um poder pronto: nível 2, 3 ou 4", "max": 3, "custo": 25},
	{"id": "vigia", "nome": "Torre de Vigia", "desc": "+25% de vida da torre na fase bônus", "max": 3, "custo": 12},
	{"id": "altar", "nome": "Altar dos Ecos", "desc": "os Ecos ficam 25% mais fortes", "max": 3, "custo": 20},
	{"id": "biblioteca", "nome": "Biblioteca", "desc": "+1 fragmento por capítulo vencido", "max": 3, "custo": 20},
]
# Cada novidade aparece num capítulo diferente (as primeiras semanas sempre têm algo novo).
const NOVIDADES := [
	{"id": "bencaos", "ic": "estrelaOuro", "desde": 2, "titulo": "BÊNÇÃOS", "texto": "Depois de algumas ondas, escolha 1 de 3 bênçãos. Elas valem até o fim do capítulo."},
	{"id": "sinergias", "ic": "grimorio", "desde": 3, "titulo": "COMBINAÇÕES", "texto": "Poderes vizinhos que combinam ganham efeito extra. Veja as descobertas no Grimório (toque no rosto do Kravenox)."},
	{"id": "encruzilhada", "ic": "mundos", "desde": 3, "titulo": "ENCRUZILHADA", "texto": "No meio do capítulo, escolha o caminho: um trecho do livro, uma onda de elite ou a fogueira."},
	{"id": "acampamento", "ic": "acampamento", "desde": 4, "titulo": "ACAMPAMENTO", "texto": "Construa a fogueira, o poço, a forja e mais. Aba Acampamento, embaixo."},
	{"id": "furia", "ic": "fogueira", "desde": 4, "titulo": "FÚRIA DO KRAVENOX", "texto": "Espantar monstros enche a Fúria. Cheia, toque no botão para um golpe que atinge todos."},
	{"id": "elites", "ic": "caveira", "desde": 5, "titulo": "ELITES", "texto": "Alguns monstros vêm de elite: blindados, velozes, vampiros ou divisores. Valem o dobro."},
	{"id": "terreno", "ic": "raio", "desde": 5, "titulo": "TERRENO", "texto": "Fendas dão +50% de dano, altares curam, pedras malditas não aceitam poder mas dão essência."},
	{"id": "abismo", "ic": "abismo", "desde": 5, "titulo": "ABISMO SEM FIM", "texto": "Ondas sem fim, cada vez mais fortes. Bata o seu recorde."},
	{"id": "desafio", "ic": "desafio", "desde": 6, "titulo": "DESAFIO DO DIA", "texto": "Um capítulo com regra especial, diferente a cada dia. Prêmio grande uma vez por dia."},
	{"id": "modos", "ic": "modos", "desde": 5, "titulo": "MODOS", "texto": "Nova aba Modos, embaixo: a Horda já está aberta. Colosso abre no capítulo 10, Refúgio no 15 e Caçada no 20."},
	{"id": "pesadelo", "ic": "garras", "desde": 5, "titulo": "PESADELO", "texto": "Os capítulos vencidos voltam bem mais difíceis e dão fragmentos em dobro. Botão no alto da tela inicial."},
	{"id": "irmaos", "ic": "irmaos", "desde": 7, "titulo": "A FAMÍLIA", "texto": "O Thornox agora anda com você. Depois chegam a Lyra (capítulo 10), a Seraphyne (18), a Erya (50) e a Mãe (55). Cada um tem um poder, dez formas e um mapa só dele."},
	{"id": "pactos", "ic": "pactos", "desde": 9, "titulo": "PACTOS DO ABISMO", "texto": "Ligue maldições para deixar o jogo mais difícil e ganhar mais fragmentos."},
]
const DESC_MONSTROS := {
	"larva": "Larvas grandes, cinza-arroxeadas, de olhos roxos e boca cheia de dentes. Racham o chão com veios de energia roxa por onde passam.",
	"esfera": "Pequeno autômato redondo de um olho roxo e patas em garra, visto na Cratera do Cisma.",
	"verme": "Vermes esverdeados de boca aberta e dentes afiados, que cercam o Kravenox.",
	"sentinela": "Guerreiros de armadura negra rachada por veios roxos, olhos roxos e espadas. Andam em grupo.",
	"larvamae": "A maior das Larvas da Essência. Chama larvas menores.",
	"semrosto": "Uma Sentinela do Vazio sem rosto, maior que as outras. Chama sentinelas esféricas.",
	"thornox": "O irmão do Kravenox, guardião da luz. Espera no último capítulo de cada mundo, e a cada mundo chega com mais luz.",
	"raiz": "Raízes que andam e se alimentam do Vazio. Curam os monstros que ficam perto delas: acabe com elas primeiro.",
	"eco": "O que sobrou de quem o Cisma levou, sussurrando o seu nome. Quando some, volta mais uma vez, mais fraco.",
	"fragmento": "Pedaço de cristal com vontade própria. A cada golpe que leva, fica mais rápido.",
	"soldado": "Quatro braços, quatro armas e a pele de pedra: golpes fracos quase não fazem nada. Junte poderes e bata forte.",
	"servo": "Vem das nuvens, com asas de cristal. Desvia de um golpe a cada três.",
	"coisa": "Dormia no fundo do reino até os sinos tocarem. Solta uma onda de energia: fique longe quando ela acende.",
	"devorador": "A asa que cobre o céu. Mergulha em cima do Kravenox.",
	"reivazio": "O dono do Trono do Vazio. Apaga quadros do caminho por alguns segundos.",
	"caos": "Nasceu quando os mundos deixaram de ter Reis. Corpo de raízes e ossos, e seis olhos, cada um mostrando um mundo. Troca os seus poderes de lugar; no fim da onda, tudo volta.",
	"primeiro": "Quatro braços, seis asas, um rosto sem boca e um coração negro no peito. Fica mais forte com o tempo, e se recusa a morrer da primeira vez.",
}

# Paleta da fantasia sombria: preto azulado, roxo do Vazio, vermelho do
# Kravenox, ouro velho para a interface.
var NOITE := Color8(12, 10, 18)
var PEDRA := Color8(38, 34, 46)
var PEDRA_CLARA := Color8(58, 52, 70)
var PEDRA_ESC := Color8(20, 18, 26)
var PEDRA_BORDA := Color8(74, 66, 90)
var TINTA := Color8(8, 6, 10)
var BRANCO := Color8(232, 226, 236)
var CINZA := Color8(150, 142, 160)
var OURO := Color8(214, 178, 106)
var OURO_ESC := Color8(120, 94, 52)
var ROXO := Color8(160, 100, 255)
var ROXO_ESC := Color8(60, 34, 100)
var VERMELHO := Color8(214, 40, 44)
var SANGUE := Color8(110, 18, 24)
var VERDE := Color8(90, 200, 120)
var AZUL := Color8(120, 160, 205)

# Poderes do Kravenox (os cinco primeiros vêm do Cratera do Cisma)
var ITENS := {
	"garras": {"nome": "Garras", "custo": 8, "cor": Color8(230, 60, 50), "curta": "Golpe em volta", "desc": "arranha e empurra todos os monstros em volta do Kravenox"},
	"espinhos": {"nome": "Espinhos Vorazes", "custo": 10, "cor": Color8(200, 40, 60), "curta": "Espinhos em roda", "desc": "solta espinhos para todos os lados"},
	"raio": {"nome": "Raio da Essência", "custo": 12, "cor": Color8(170, 110, 255), "curta": "Raio em cadeia", "desc": "um raio pula de um monstro para o outro"},
	"esmagamento": {"nome": "Esmagamento", "custo": 14, "cor": Color8(200, 140, 80), "curta": "Dano em área", "desc": "esmaga o chão e fere tudo numa área grande"},
	"rasgo": {"nome": "Rasgo do Abismo", "custo": 12, "cor": Color8(230, 30, 90), "curta": "Corte que atravessa", "desc": "um corte que vai até o monstro mais perto e atravessa a fila"},
	"cristal": {"nome": "Cristal de Vida", "custo": 9, "cor": Color8(90, 220, 170), "curta": "Cura a vida", "desc": "devolve vida ao Kravenox"},
	"passo": {"nome": "Passo Predador", "custo": 7, "cor": Color8(110, 210, 120), "curta": "Pula quadros", "desc": "o Kravenox dá um salto e pula quadros para a frente: 2 no nível 1, 4 no nível 2, 6 no nível 3, e assim por diante; só o quadro onde ele cai dispara"},
	"corrida": {"nome": "Corrida do Cisma", "custo": 9, "cor": Color8(255, 150, 60), "curta": "Corre mais rápido", "desc": "o Kravenox dispara correndo e todas as casas por onde passa disparam: 2x por 2 casas no nível 1, 4x por 4 casas no nível 2, 6x por 6 casas no nível 3, e assim por diante"},
	"escudo": {"nome": "Escudo de Espinhos", "custo": 10, "cor": Color8(110, 170, 255), "curta": "Escudo extra", "desc": "cria um escudo por cima da vida; quanto maior o nível, mais escudo ele guarda"},
	"fonte": {"nome": "Fonte de Essência", "custo": 10, "cor": Color8(190, 130, 255), "curta": "Dá essência", "desc": "rende essência para gastar na loja, nas 5 primeiras passadas de cada fase"},
}

# Monstros do livro e do gibi (universo/inimigos, biblia/personagens).
# "alt" é a altura na tela em pixels; "anda" é o jeito de se mexer.
var MONSTROS := {
	"larva": {"nome": "Larva da Essência", "hp": 22.0, "vel": 34.0, "dano": 5.0, "premio": 2, "img": "larva", "alt": 44.0, "anda": "rasteja"},
	"esfera": {"nome": "Sentinela Esférica", "hp": 14.0, "vel": 70.0, "dano": 4.0, "premio": 2, "img": "esfera", "alt": 54.0, "anda": "flutua"},
	"verme": {"nome": "Verme de Dentes", "hp": 34.0, "vel": 58.0, "dano": 7.0, "premio": 3, "img": "verme", "alt": 54.0, "anda": "morde"},
	"sentinela": {"nome": "Sentinela do Vazio", "hp": 55.0, "vel": 30.0, "dano": 10.0, "premio": 4, "img": "sentinela", "alt": 100.0, "anda": "marcha"},
	"larvamae": {"nome": "Larva-Mãe", "hp": 420.0, "vel": 18.0, "dano": 20.0, "premio": 40, "img": "larvamae", "alt": 118.0, "anda": "rasteja", "chefe": true},
	"semrosto": {"nome": "Sentinela sem Rosto", "hp": 1100.0, "vel": 14.0, "dano": 28.0, "premio": 80, "img": "semrosto", "alt": 168.0, "anda": "marcha", "chefe": true},
	"thornox": {"nome": "Thornox", "hp": 2300.0, "vel": 16.0, "dano": 35.0, "premio": 0, "img": "thornox", "alt": 134.0, "anda": "marcha", "chefe": true},
	# 22/12: monstros e chefes do RPG do livro (kravenox-jogar/rpg), cada um com um jeito
	"raiz": {"nome": "Raiz Rastejante", "hp": 44.0, "vel": 27.0, "dano": 7.0, "premio": 4, "img": "raiz", "alt": 72.0, "anda": "rasteja"},
	"eco": {"nome": "Eco Faminto", "hp": 21.0, "vel": 48.0, "dano": 6.0, "premio": 3, "img": "eco", "alt": 74.0, "anda": "flutua"},
	"fragmento": {"nome": "Fragmento Errante", "hp": 18.0, "vel": 52.0, "dano": 6.0, "premio": 3, "img": "fragmento", "alt": 62.0, "anda": "gira"},
	"soldado": {"nome": "Soldado de Pedra", "hp": 42.0, "vel": 28.0, "dano": 10.0, "premio": 5, "img": "soldado", "alt": 94.0, "anda": "marcha"},
	"servo": {"nome": "Servo do Primeiro", "hp": 20.0, "vel": 74.0, "dano": 6.0, "premio": 3, "img": "servo", "alt": 70.0, "anda": "flutua"},
	"coisa": {"nome": "A Coisa que Dormia", "hp": 900.0, "vel": 17.0, "dano": 26.0, "premio": 60, "img": "coisa", "alt": 146.0, "anda": "marcha", "chefe": true},
	"devorador": {"nome": "O Primeiro Devorador", "hp": 1000.0, "vel": 22.0, "dano": 26.0, "premio": 60, "img": "devorador", "alt": 150.0, "anda": "flutua", "chefe": true},
	"reivazio": {"nome": "O Rei do Vazio", "hp": 1400.0, "vel": 15.0, "dano": 30.0, "premio": 80, "img": "reivazio", "alt": 172.0, "anda": "flutua", "chefe": true},
	# 24/12: os chefes do Livro II que faltavam (caps. 43 e 46)
	"caos": {"nome": "Caos", "hp": 1300.0, "vel": 16.0, "dano": 28.0, "premio": 80, "img": "caos", "alt": 198.0, "anda": "flutua", "chefe": true},
	"primeiro": {"nome": "O Primeiro Irmão", "hp": 1500.0, "vel": 17.0, "dano": 29.0, "premio": 90, "img": "primeiro", "alt": 176.0, "anda": "flutua", "chefe": true},
}
# 23/12: o Thornox é o irmão de luz e também evolui: quanto mais longe o mundo, mais luz ele
# tem. O corpo tem o mesmo tamanho nas quatro artes; a altura cresce por causa da coroa e das asas.
const THORNOX_FORMAS := [[4, "thornox", 134.0], [9, "thornox-2", 165.0], [14, "thornox-3", 172.0], [99, "thornox-4", 193.0]]   # [até o mundo, arte, altura]


func forma_thornox() -> Array:
	var w := mundo_de(capitulo if tipo_partida == "capitulo" else int(prog["liberado"]))
	for f in THORNOX_FORMAS:
		if w <= int(f[0]):
			return f
	return THORNOX_FORMAS[-1]


func img_monstro(tipo: String) -> String:
	return forma_thornox()[1] if tipo == "thornox" else MONSTROS[tipo]["img"]


func alt_monstro(tipo: String) -> float:
	return forma_thornox()[2] if tipo == "thornox" else float(MONSTROS[tipo]["alt"])


const FILHOTES := {"larvamae": "larva", "semrosto": "esfera", "thornox": "verme", "coisa": "raiz", "devorador": "esfera", "reivazio": "eco", "caos": "fragmento", "primeiro": "eco"}
const MULT_CHEFE := {"larvamae": 1.0, "semrosto": 1.4, "thornox": 1.8, "coisa": 1.25, "devorador": 1.25, "reivazio": 1.55, "caos": 1.40, "primeiro": 1.12}
# Quem aparece em cada mundo (o primeiro é o mais comum). Até o mundo 2, os
# monstros entram um a um, por capítulo (MONSTRO_DESDE).
const FAUNA := [
	["larva", "esfera", "verme", "sentinela"], ["larva", "esfera", "verme", "sentinela"], ["larva", "esfera", "sentinela", "raiz"],
	["sentinela", "larva", "verme", "eco"], ["esfera", "raiz", "eco", "fragmento"], ["fragmento", "esfera", "eco", "sentinela"],
	["verme", "raiz", "soldado", "larva"], ["sentinela", "eco", "verme", "soldado"], ["eco", "larva", "fragmento", "sentinela"],
	["soldado", "fragmento", "servo", "verme"], ["servo", "raiz", "fragmento", "soldado"], ["eco", "esfera", "larva", "fragmento"],
	["verme", "sentinela", "raiz", "soldado"], ["eco", "servo", "fragmento", "esfera"], ["sentinela", "eco", "larva", "soldado"],
	["servo", "fragmento", "esfera", "eco"], ["larva", "raiz", "servo", "soldado"], ["fragmento", "servo", "sentinela", "eco"],
	["raiz", "verme", "servo", "soldado"],
]
# 22/12: os chefes que travavam quem está começando (medido com 16 campanhas de robô:
# os capítulos 3, 4 e 8 derrubavam em média 1 vez cada; agora, menos da metade).
const CHEFE_SUAVE := {2: 0.95, 3: 0.72, 4: 0.72, 7: 0.92, 8: 0.80, 11: 0.88, 12: 0.84, 20: 0.84, 26: 0.86}
# Chefes que têm a ver com o capítulo do livro.
const CHEFE_DO_CAP := {7: "coisa", 17: "semrosto", 34: "reivazio", 43: "caos", 45: "devorador", 46: "primeiro"}

var fonte: Font          # texto corrido (Alegreya Sans)
var fonte_titulo: Font   # títulos (Cinzel)
var tex := {}            # nome -> Texture2D
var tex_branca := {}     # nome -> silhueta branca (piscar ao levar dano)
var fundo: Texture2D
var vinheta: Texture2D
var robo := false        # modo de teste automático (--robo)
var tempo := 0.0

# estado da partida
var onda := 0
var essencia := 25
var hp_max := 150.0
var hp := 150.0
var quadros := []
var k_pos := 0.0
var k_vel := 1.4
var k_rapido := 0.0       # casas que ainda faltam correndo (Corrida do Cisma)
var k_mult := 1.0         # quantas vezes mais rápido ele corre
var k_ultimo := 0
var k_dir := 1
var k_anim := 0.0
var k_flash := 0.0
var monstros := []
var tiros := []
var efeitos := []
var textos := []
var fila := []
var t_spawn := 0.0
var gap := 1.0
var t_onda := 0.0   # depois de 20 s de onda os monstros ficam mais rápidos
var estado := "loja"   # loja / onda / derrota / vitoria
var selec := []        # [] ou ["loja", i] ou ["quadro", i]
var vender := false
var vel_jogo := 1
var trocas_gratis := 1
var brilho := []
var mortes := 0
var msg := ""
var msg_t := 0.0
var loja := []

# telas e progresso
var tela := "abertura"   # abertura / inicio / mundos / melhorias / bestiario / jogo
var t_tela := 0.0
var capitulo := 1
var premio_fim := 0
var k_vis := Vector2.ZERO  # onde o Kravenox está de fato (entre as ondas ele anda até o meio)
var k_no_anel := false     # já chegou ao quadro e está dando a volta
var k_andando := false
var k_pausa := 0.0
var k_salto := 0.0
var fim_onda_t := -1.0   # o último monstro morreu: um instante em câmera lenta antes da loja
var salvar_logo := -1.0  # grava a partida um pouco depois, com tudo parado (gravar dá uma travadinha no Safari)       # quadros que ainda faltam no salto do Passo Predador
var destaque_cap := 0    # capítulo que acabou de ser vencido (brilha no mapa)       # pausa curta ao sair do caminho, antes de ir ao meio
var escudo := 0.0        # escudo por cima da vida (item Escudo)
var escudo_flash := 0.0
var bonus_pendente := false   # venceu a fase 4: falta a fase bônus
var bonus_res := ""           # "" / "ok" / "caiu"
var premio_bonus := 0
var torre_hp := 0.0
var torre_max := 0.0
var torre_flash := 0.0
var rolagem := 0.0       # rolagem do mapa dos mundos
var toque_ini := Vector2.ZERO
var toque_rola := 0.0
var arrastou := false
var arrasto := {}        # item sendo arrastado com o dedo: {"de": "loja"/"quadro", "i", "p", "moveu"}
var prog := {}
var robo_tentativas := 0
var modo := "normal"          # normal / pesadelo
var efeitos_ligados := true
var vibracao_ligada := true
var PAPEL_C := Color8(230, 215, 180)

# estado das evoluções de 9/11
var tipo_partida := "capitulo"   # capitulo / abismo / desafio
var bencaos := []                # ids das bênçãos escolhidas nesta partida
var escolha := {}                # tela de escolha aberta: {"tipo", "titulo", "texto", "opcoes"}
var onda_elite := false          # a próxima onda é só de elites (Encruzilhada)
var terreno := []                # "" / fenda / altar / maldita, por quadro
var golpe := {}                  # efeitos extras do golpe que está acontecendo (sangra, atordoa)
var pendentes := []              # monstros que nascem no fim do quadro (divisores)
var combo := 0
var combo_t := 0.0
var furia := 0.0
var tremor := 0.0
var lento_t := 0.0
var eco_t := 0.0
var eco_ang := 0.0
var em_risco := false
var risco_n := 0
var risco_pote := 0
var desafio := {}                # {"dia", "regra", "capitulo", "armas"}
var trechos := {}
var trechos_en := {}
var cron_cap := 0
# as Crônicas em quadros (25/12)
const QUADRO := Vector2(98, 66)
const QUADRO_VAO := 8.0
var cron_visto := 0        # o capítulo que está na tela
var cron_t := 0.0          # há quantos segundos ele entrou
var cron_lado := 1.0       # de que lado
var cron_ordem := []       # quem aparece, de trás para a frente
var cron_elenco := {}
var cron_fita := 0.0       # quanto a tira de quadros já rolou
var cron_fita_v := 0.0
var cron_fita_ini := 0.0
var cron_pega := false     # o dedo está na tira
var cron_segue := true     # a tira acompanha o capítulo aberto
var cron_limpa := false    # só a imagem, sem textos: usado por ferramentas/loja/quadros.gd
var cap_figuras := 0       # de que capítulo são as figuras quando não há conversa aberta
var tex_quadros: Texture2D
var nova_cronica := false

# som: trilhas do RPG 2D (kravenox-jogar/rpg/music) e efeitos do Cratera do Cisma
const TRILHAS_EM_LACO := ["abismo", "batalha", "chefe", "espinhos", "reino"]
# Uma trilha do RPG por mundo: toca na tela inicial, no mapa e entre as ondas.
const MUSICA_MUNDO := ["abismo", "floresta", "antigo", "valdora", "primeiro", "origem", "alem", "guerra", "reiVazio",
	"guerraMundos", "primeiroMundo", "entre", "cidade", "biblioteca", "fortaleza", "estrelas", "semNome", "aster", "vale"]
const EFEITOS := ["acerto", "corte", "raio", "esmagamento", "dano", "gema", "chefe", "nivel", "thornox", "toque", "estrela", "fusao", "estouro", "onda",
	"colocar", "cura", "fonte", "escudo", "batida"]
# 23/12: os que mais se repetem na luta têm variações (corte1, corte2...), sorteadas sem repetir a última.
const VARIACOES := {"corte": 3, "acerto": 3, "raio": 2}
# Tempo mínimo (ms) entre dois iguais. O Rone achou chato o som que tocava a cada
# passada: os poderes que só curam, rendem ou protegem quase não se ouvem.
const SOM_ESPERA := {"cura": 900, "fonte": 700, "escudo": 900, "corte": 110, "acerto": 90, "raio": 160, "esmagamento": 220, "gema": 90, "dano": 140, "estouro": 400}
var cansaco := {}   # som -> [quanto já tocou, quando]
var ultima_var := {}
var musica: AudioStreamPlayer
var faixa := ""
var som_ligado := true
var efeitos_som := {}
var vozes := []
var ultimo_som := {}


func _ready() -> void:
	randomize()
	robo = "--robo" in OS.get_cmdline_user_args() or "--robo" in OS.get_cmdline_args()
	get_viewport().size_changed.connect(ajustar_tela)
	get_tree().quit_on_go_back = false   # o botão voltar do Android é tratado em voltar_do_aparelho()
	ajustar_tela()
	fonte = load("res://fontes/alegreya-sans-bold.ttf")
	var cinzel := FontVariation.new()
	cinzel.base_font = load("res://fontes/cinzel.ttf")
	cinzel.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 700}
	fonte_titulo = cinzel
	carregar("kravenox")
	preparar_interface()
	# o andar do Kravenox: os 4 quadros de passo do Cratera do Cisma
	for n in 4:
		carregar("kravenox-passo-%d" % n, "")
	fundo = load("res://assets/arte/cratera.png")
	vinheta = gerar_vinheta()
	preparar_som()
	var ft := FileAccess.open("res://dados/trechos.json", FileAccess.READ)
	if ft:
		var dt = JSON.parse_string(ft.get_as_text())
		if dt is Dictionary:
			trechos = dt
	var fe := FileAccess.open("res://dados/trechos-en.json", FileAccess.READ)   # 23/12: tradução dos trechos
	if fe:
		var de = JSON.parse_string(fe.get_as_text())
		if de is Dictionary:
			trechos_en = de
	carregar_idioma()
	carregar_progresso()
	salvar()   # 16/11: já grava nos três lugares ao abrir (se um se perdeu, os outros o refazem)
	if falta_ver_cine() and not robo:
		preparar_cine()
	if js_musica != null:
		var ja = JavaScriptBridge.eval("window.kxBarra?window.kxBarra():0")
		if ja is float or ja is int:
			barra_ini = clampf(float(ja), 0.0, 0.95)
			if barra_ini > 0:
				dura_abertura = 1.1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--servidor-duelo="):
			servidor_duelo = a.substr(17)
	if robo:
		tela = "jogo"
		# --cap=60 começa no capítulo 60 com as melhorias no máximo (para testar o fim)
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--cap="):
				capitulo = int(a.substr(6))
				for m in MELHORIAS:
					prog["melhorias"][m["id"]] = m["max"]
				prog["liberado"] = capitulo
		for a in OS.get_cmdline_user_args():
			if a == "--pesadelo":
				modo = "pesadelo"
				prog["liberado"] = TOTAL_CAPITULOS
				prog["liberado_p"] = TOTAL_CAPITULOS
				for c in range(1, TOTAL_CAPITULOS + 1):
					prog["feitos"][str(c)] = true
			if a == "--abismo":
				prog["liberado"] = maxi(capitulo, 8)
				comecar_abismo()
				return
			if a == "--desafio":
				prog["liberado"] = maxi(capitulo, 12)
				comecar_desafio()
				return
	novo_jogo()


# 22/12: volumes separados e guardados (antes, desligar o som não ficava salvo).
var vol_musica := 80
var vol_efeitos := 90
var mudo := false


func preparar_som() -> void:
	musica = AudioStreamPlayer.new()
	add_child(musica)
	for n in EFEITOS:
		var lista := []
		if VARIACOES.has(n):
			for k in VARIACOES[n]:
				lista.append(load("res://sons/%s%d.wav" % [n, k + 1]))
		else:
			lista.append(load("res://sons/%s.wav" % n))
		efeitos_som[n] = lista
	for _i in 10:
		var v := AudioStreamPlayer.new()
		add_child(v)
		vozes.append(v)
	if OS.has_feature("web"):
		# No navegador a música toca pelo próprio navegador (ver ferramentas/musica-web.js):
		# o motor guardava uma cópia inteira de cada música na memória a cada troca e
		# nunca soltava, e o Safari do iPhone acabava reiniciando o jogo. Assim fica só
		# a música que está tocando, e cada uma é baixada só quando precisa.
		js_musica = JavaScriptBridge.get_interface("kxMus")
	aplicar_volumes()


var js_musica = null


func volume_db_musica() -> float:
	return -5.0 + linear_to_db(maxf(0.001, vol_musica / 100.0))


func volume_db_efeitos() -> float:
	return -7.0 + linear_to_db(maxf(0.001, vol_efeitos / 100.0))


func aplicar_volumes() -> void:
	som_ligado = not mudo and vol_musica > 0
	efeitos_ligados = not mudo and vol_efeitos > 0
	for v in vozes:
		v.volume_db = volume_db_efeitos()
	if js_musica != null:
		js_musica.volume(db_to_linear(volume_db_musica()) if som_ligado else 0.0)
	if not som_ligado:
		musica.stop()
		faixa = ""
	elif not robo:
		if tw_musica and tw_musica.is_valid():
			tw_musica.kill()
		musica.volume_db = volume_db_musica()
		tocar_musica(musica_certa())


func guardar_volumes() -> void:
	prog["vol_musica"] = vol_musica
	prog["vol_efeitos"] = vol_efeitos
	prog["mudo"] = mudo
	salvar()


var tw_musica: Tween


func tocar_musica(nome: String) -> void:
	if nome == faixa or robo or not som_ligado:
		return
	if nome == "abertura":
		tocar_trilha_da_cine()
		return
	faixa = nome
	var laco: bool = nome in TRILHAS_EM_LACO or nome in MUSICA_MUNDO
	if js_musica != null:
		js_musica.tocar(nome, laco)
		return
	if OS.has_feature("web"):
		return
	var st: AudioStreamOggVorbis = load("res://musica/%s.ogg" % nome)
	st.loop = laco
	st.loop_offset = 0.0
	# troca com fade: a música que está tocando abaixa, a nova sobe
	if tw_musica and tw_musica.is_valid():
		tw_musica.kill()
	var tw := create_tween()
	tw_musica = tw
	if musica.playing:
		tw.tween_property(musica, "volume_db", -40.0, 0.5)
	tw.tween_callback(func():
		musica.stream = st
		musica.volume_db = -40.0
		musica.play())
	tw.tween_property(musica, "volume_db", volume_db_musica(), 0.8)


func som(nome: String, tom := 1.0, ganho := 0.0) -> void:
	if robo or not efeitos_ligados or not efeitos_som.has(nome):
		return
	var t_ms := Time.get_ticks_msec()
	if t_ms - int(ultimo_som.get(nome, -10000)) < int(SOM_ESPERA.get(nome, 70)):
		return
	ultimo_som[nome] = t_ms
	# quanto mais o mesmo som se repete, mais baixo ele fica (some a sensação de máquina)
	var q := 0.0
	if cansaco.has(nome):
		q = maxf(0.0, float(cansaco[nome][0]) - (t_ms - int(cansaco[nome][1])) / 900.0)
	cansaco[nome] = [minf(q + 1.0, 8.0), t_ms]
	var lista: Array = efeitos_som[nome]
	var k := 0
	if lista.size() > 1:
		k = (int(ultima_var.get(nome, 0)) + 1 + randi() % (lista.size() - 1)) % lista.size()
		ultima_var[nome] = k
	for v in vozes:
		if not v.playing:
			v.stream = lista[k]
			v.volume_db = volume_db_efeitos() - minf(8.0, maxf(0.0, q - 1.0) * 1.6) + ganho
			v.pitch_scale = tom * randf_range(0.95, 1.05)
			v.play()
			return


func musica_certa() -> String:
	if tela == "abertura":
		return "reino"
	if tela == "cine":
		return "abertura"
	if tela == "especial":
		if esp.get("fim", "") != "":
			return "vitoria" if esp["fim"] == "venceu" else "gameover"
		return {"colosso": "chefe", "refugio": "espinhos", "duelo": "chefe"}.get(esp.get("id", ""), "batalha")
	if tela != "jogo":
		return MUSICA_MUNDO[clampi(mundo_de(cap_atual()) - 1, 0, MUSICA_MUNDO.size() - 1)]
	match estado:
		"onda":
			if onda == FASES:
				return {"thornox": "espinhos", "caos": "caos"}.get(chefe_do_capitulo(), "chefe")
			return "batalha"
		"vitoria":
			return "vitoria"
		"derrota":
			return "gameover"
	if tipo_partida == "irmaos":
		return irmao_def(irmao_mapa)["musica"]
	return MUSICA_MUNDO[clampi(mundo_de(capitulo) - 1, 0, MUSICA_MUNDO.size() - 1)]


func ligar_som(sim: bool) -> void:
	mudo = not sim
	aplicar_volumes()


# As artes são grandes e aparecem pequenas: mipmaps deixam o contorno liso.
func carregar(nome: String, pasta := "arte") -> void:
	var t: Texture2D = load("res://assets/%s/%s.png" % [pasta, nome]) if pasta != "" else load("res://assets/%s.png" % nome)
	var img := t.get_image()
	if img.is_compressed():
		img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	var cor := img.duplicate()
	cor.generate_mipmaps()
	tex[nome] = ImageTexture.create_from_image(cor)
	if img.get_height() > 400:
		img.shrink_x2()   # a silhueta só faz o contorno e o piscar: metade do tamanho basta
	img.adjust_bcs(1.0, 0.0, 1.0)   # tudo cinza médio...
	img.adjust_bcs(2.0, 1.0, 1.0)   # ...e o dobro do brilho: branco, com a mesma transparência
	img.generate_mipmaps()
	tex_branca[nome] = ImageTexture.create_from_image(img)


# 23/12: as artes dos monstros do capítulo entram na memória uma a uma enquanto a
# pessoa monta os quadros. Antes cada uma carregava quando o monstro aparecia, e a
# chegada do chefe dava um tranco no celular.
var fila_arte := []


func preparar_artes(tipos: Array) -> void:
	fila_arte = []
	for t in tipos:
		var n := img_monstro(t)
		if not tex.has(n) and not fila_arte.has(n):
			fila_arte.append(n)


# Os ícones e as molduras das telas entram durante a barra da abertura, um por
# quadro: assim nenhuma tela engasga na primeira vez que abre.
var fila_ui := []
const UI_DOS_MODOS := ["coluna", "lateral", "logo", "logo_en"]


func preparar_interface() -> void:
	for f in DirAccess.get_files_at("res://assets/ui"):
		if f.ends_with(".png.import") and not f.trim_suffix(".png.import") in UI_DOS_MODOS:
			fila_ui.append(f.trim_suffix(".png.import"))


func adiantar_artes() -> void:
	# a abertura animada primeiro; e nada entra na memória no meio dela (daria um tranco no corte)
	if tela == "cine" and float(cine.get("t", 0.0)) > 2.6:
		return
	if not cine_fila.is_empty():
		if (tela == "cine" or t_tela > 0.3) and Engine.get_process_frames() % 2 == 0:
			cine_tex(cine_fila.pop_front())
		return
	if not fila_ui.is_empty() and (tela != "abertura" or t_tela > 0.1):
		# quantas couberem em 5 milésimos de segundo (antes era uma por quadro)
		var ini := Time.get_ticks_usec()
		while not fila_ui.is_empty() and Time.get_ticks_usec() - ini < 5000:
			ui(fila_ui.pop_front())
		if fila_ui.is_empty():
			fundo_do_mundo(mundo_de(cap_atual()))   # a pintura da tela inicial também já fica pronta
		return
	if fila_arte.is_empty():
		adiantar_familia()
		return
	if Engine.get_process_frames() % 5 != 0:
		return
	var n: String = fila_arte.pop_front()
	if not tex.has(n):
		carregar(n)


func gerar_vinheta() -> Texture2D:
	var w := 120
	var h := 205
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var d := Vector2((x - w / 2.0) / (w / 2.0), (y - h * 0.42) / (h / 2.0)).length()
			img.set_pixel(x, y, Color(0.02, 0.01, 0.04, clampf((d - 0.45) * 1.1, 0.0, 0.85)))
	return ImageTexture.create_from_image(img)


# ------------------------------------------------------------ progresso
const ARQUIVO := "user://progresso.json"


# 16/11: o Ludivicky perdeu todo o progresso. Se o arquivo do save estiver
# vazio ou estragado (a página recarregou bem na hora de gravar, ou o iPhone
# limpou o armazenamento), o jogo começava do zero e gravava POR CIMA. Agora
# o save fica em três lugares (arquivo, cópia do arquivo e localStorage do
# navegador) e ao abrir o jogo usa o mais completo. Um arquivo estragado não
# é apagado: fica guardado como progresso-estragado.json.
const ARQUIVO_COPIA := "user://progresso-copia.json"
const ARQUIVO_RUIM := "user://progresso-estragado.json"


func ler_save(caminho: String) -> Dictionary:
	if not FileAccess.file_exists(caminho):
		return {}
	var f := FileAccess.open(caminho, FileAccess.READ)
	if f == null:
		return {}
	var texto := f.get_as_text()
	f.close()
	var d = JSON.parse_string(texto)
	if d is Dictionary and d.has("liberado"):
		return d
	if texto.strip_edges() != "" and caminho == ARQUIVO:
		var g := FileAccess.open(ARQUIVO_RUIM, FileAccess.WRITE)   # guarda o estragado, nunca apaga
		if g:
			g.store_string(texto)
			g.close()
	return {}


func ler_save_navegador() -> Dictionary:
	if not OS.has_feature("web"):
		return {}
	var t = JavaScriptBridge.eval("(function(){try{return localStorage.getItem('kx_progresso')||''}catch(e){return ''}})()")
	var d = JSON.parse_string(str(t)) if str(t) != "" else null
	return d if d is Dictionary and d.has("liberado") else {}


# quanto progresso um save tem (para escolher o mais completo)
func tamanho_save(d: Dictionary) -> int:
	if d.is_empty():
		return -1
	var m := 0
	var mel = d.get("melhorias", {})
	if mel is Dictionary:
		for v in mel.values():
			m += int(v)
	var feitos = d.get("feitos", {})
	var cp = d.get("compras", {})
	return int(d.get("liberado", 1)) * 1000 + (feitos.size() if feitos is Dictionary else 0) * 100 + m * 10 \
		+ (cp.size() if cp is Dictionary else 0) * 50 + mini(int(d.get("fragmentos", 0)), 9)


# 22/12: um save com um pedaço estragado não derruba mais o jogo: o que está com o
# tipo errado sai, e o resto do progresso continua valendo.
const TIPOS_SAVE := {"feitos": {}, "feitos_p": {}, "melhorias": {}, "vistos": {}, "bonus": {}, "baus": {}, "compras": {}, "total": {}, "conquistas": {},
	"grimorio": {}, "obras": {}, "pactos": {}, "modos": {}, "abates": {}, "estrelas": {}, "estrelas_p": {}, "novidades": {}, "partida": {}, "missoes": {}, "passe": {},
	"evento": {}, "festa": {}, "modo_nv": {}, "irmaos": {}, "irmaos_dia": {}, "irmaos_aviso": [], "perfil_env": {}, "poder_env": {}, "pacto_rec": {}, "paginas": {}, "cenas": true, "pendentes_online": [], "rank_pos": {}, "recuperacoes": {}}


func consertar_save(d: Dictionary) -> void:
	for k in TIPOS_SAVE:
		if d.has(k) and typeof(d[k]) != typeof(TIPOS_SAVE[k]):
			d.erase(k)
	for k in ["liberado", "liberado_p", "fragmentos", "seq", "chance_skin", "baus_est", "abismo_rec", "abismo_dano", "coleta_fora", "salvo_em",
			"vol_musica", "vol_efeitos", "furia_presente", "cine", "cena_ate"]:   # número: o arquivo devolve decimal, então não pode ir em TIPOS_SAVE
		if d.has(k) and not (d[k] is float or d[k] is int):
			d.erase(k)
	for k in ["presente", "bau_loja", "desafio_dia", "desafio_tentado", "conta", "token", "nome_duelo", "skin", "aura", "moldura", "eco", "titulo", "idioma", "modo", "irmao",
			"ordem", "ordem_premio", "beta", "beta_nome", "id_jogador", "festa_vista"]:
		if d.has(k) and not d[k] is String:
			d.erase(k)
	for k in ["mudo", "vibracao", "tutorial", "admin", "teste_compras", "abismo_v2", "abismo_v3", "eco_estelar", "beta_frag", "soberano", "forma_escondida", "irmaos_ini", "irmaos_ini2"]:
		if d.has(k) and not d[k] is bool:
			d.erase(k)
	if d.has("fragmentos"):
		d["fragmentos"] = maxi(0, int(d["fragmentos"]))
	if d.is_empty():
		return
	if not d.has("liberado"):
		d["liberado"] = 1
	if d.get("melhorias", null) is Dictionary:
		for k in d["melhorias"].keys():
			if not (d["melhorias"][k] is float or d["melhorias"][k] is int):
				d["melhorias"].erase(k)
		if d["melhorias"].has("maestria"):
			d["melhorias"]["maestria"] = clampi(int(d["melhorias"]["maestria"]), 0, 9999)
		for m in MELHORIAS:
			if d["melhorias"].has(m["id"]):
				var v = d["melhorias"][m["id"]]
				d["melhorias"][m["id"]] = clampi(int(v), 0, int(m["max"])) if v is float or v is int else 0


func carregar_progresso() -> void:
	prog = {"liberado": 1, "feitos": {}, "fragmentos": 0, "melhorias": {}, "vistos": {}, "bonus": {}}
	if robo:
		return
	var melhor := {}
	for d in [ler_save(ARQUIVO), ler_save(ARQUIVO_COPIA), ler_save_navegador()]:
		consertar_save(d)
		var a := tamanho_save(d)
		var b := tamanho_save(melhor)
		if a > b or a == b and a >= 0 and float(d.get("salvo_em", 0.0)) > float(melhor.get("salvo_em", 0.0)):
			melhor = d
	if not melhor.is_empty():
		var d = melhor
		for k in d.keys():   # tudo o que estiver salvo (inclusive a partida em andamento)
			prog[k] = d[k]
	prog["liberado"] = clampi(int(prog["liberado"]), 1, TOTAL_CAPITULOS)
	prog["fragmentos"] = int(prog["fragmentos"])
	if prog.has("pote"):
		var pote = prog["pote"]   # o app fechou com o pote ganho e ainda não recolhido
		prog.erase("pote")
		if pote is int or pote is float:
			prog["fragmentos"] += clampi(int(pote), 0, 5000)
	modo = str(prog.get("modo", "normal"))
	vibracao_ligada = bool(prog.get("vibracao", true))
	vol_musica = clampi(int(prog.get("vol_musica", 80)), 0, 100)
	vol_efeitos = clampi(int(prog.get("vol_efeitos", 90)), 0, 100)
	mudo = bool(prog.get("mudo", false))
	if musica != null:
		aplicar_volumes()
	if not prog.get("abismo_v3", false):
		# 15/11: a partida do Abismo começada antes do reforço continuava e
		# subia o recorde de novo; agora ela é descartada e o recorde zera.
		prog["abismo_v3"] = true
		prog["abismo_v2"] = true
		prog["abismo_rec"] = 0
		var pa = prog.get("partida", null)
		if pa is Dictionary and str(pa.get("tipo", "")) == "abismo":
			prog.erase("partida")
	if not prog.get("abismo_v2", false):
		# 14/11: o Abismo ficou bem mais difícil; o recorde antigo foi zerado
		prog["abismo_v2"] = true
		prog["abismo_rec"] = 0
	idioma = str(prog.get("idioma", idioma_padrao()))
	cache_tx.clear()
	var ultima := float(prog.get("ultima_visita", 0.0))
	if ultima > 0 and agora() - ultima > 3 * 86400:
		# ficou 3 dias ou mais fora: presente maior e Fúria adiantada nas próximas partidas
		prog["volta_pendente"] = true
		prog["furia_presente"] = 3
	prog["ultima_visita"] = agora()
	var pt = prog.get("partida", null)
	if pt is Dictionary:
		# o iPhone recarregou a página no meio de um capítulo: volta nele, no mesmo modo
		modo = str(pt.get("modo", "normal"))
		cap_sel = int(pt.get("capitulo", 0))


func salvar() -> void:
	lento = {}
	if robo:
		return
	prog["salvo_em"] = agora()
	gravar_save(JSON.stringify(prog))
	subir_save.call_deferred()
	checar_poder.call_deferred()
	checar_conquistas_skin.call_deferred()


func mundo_de(c: int) -> int:
	return (c - 1) / CAPS_POR_MUNDO + 1


func feito(c: int) -> bool:
	return prog["feitos"].has(str(c))


# ============================================================ estrelas dos capítulos (22/12)
# Cada capítulo tem 3 estrelas: vencer o chefe, terminar a fase do chefe com
# metade da vida e defender a torre. A cada 12 estrelas, um Baú das Estrelas.
# Ficam guardadas como soma: 1 (venceu) + 2 (vida) + 4 (torre).
const ESTRELAS_POR_BAU := 12
var estrelas_novas := 0    # as que saíram nesta partida (para a tela do fim)


func marca_estrelas(c: int, md := "") -> int:
	if md == "":
		md = modo
	if md == "pesadelo":
		return int(prog.get("estrelas_p", {}).get(str(c), 0)) | (1 if prog.get("feitos_p", {}).has(str(c)) else 0)
	return int(prog.get("estrelas", {}).get(str(c), 0)) | (1 if feito(c) else 0) | (4 if prog.get("bonus", {}).has(str(c)) else 0)


func conta_estrelas(m: int) -> int:
	return (m & 1) + (m >> 1 & 1) + (m >> 2 & 1)


func total_estrelas() -> int:
	var n := 0
	for c in range(1, TOTAL_CAPITULOS + 1):
		n += conta_estrelas(marca_estrelas(c, "normal")) + conta_estrelas(marca_estrelas(c, "pesadelo"))
	return n


func baus_estrela() -> int:
	return maxi(0, total_estrelas() / ESTRELAS_POR_BAU - int(prog.get("baus_est", 0)))


func ganhar_estrela(bit: int) -> void:
	if tipo_partida != "capitulo":
		return
	if marca_estrelas(capitulo) & bit == 0:
		estrelas_novas |= bit
	var ch := "estrelas_p" if modo == "pesadelo" else "estrelas"
	var d: Dictionary = prog.get(ch, {})
	d[str(capitulo)] = int(d.get(str(capitulo), 0)) | bit
	prog[ch] = d


func abrir_bau_estrela() -> void:
	var k := int(prog.get("baus_est", 0)) + 1
	prog["baus_est"] = k
	ganhar(12 + 2 * k, "BAÚ DAS ESTRELAS")
	popup["extra"] = tx("%d estrelas juntadas") % (k * ESTRELAS_POR_BAU)


func estrelas_do_capitulo(c: int, centro: Vector2, tam: float) -> void:
	var m := marca_estrelas(c)
	for k in 3:
		var tem_e := m & (1 << k) != 0
		var p := centro + Vector2((k - 1) * tam * 1.12, (absf(k - 1) * tam * 0.14))
		icone_ui("estrelaOuro", p, tam * (1.12 if k == 1 else 1.0), Color.WHITE if tem_e else Color(0.16, 0.13, 0.2, 0.85))


const FIM_DOS_LIVROS := [35, 76]   # o último capítulo de cada livro


# 23/12, a Raiva do Cisma: cada derrota seguida no mesmo capítulo dá +8% de dano na
# próxima tentativa, até 40%; vencer zera. Assim nenhum capítulo vira um muro.
const RAIVA_PASSO := 0.08
const RAIVA_MAX := 5
var raiva_n := 0   # a desta partida


func raiva_guardada() -> int:
	var r = prog.get("raiva", null)
	if tipo_partida != "capitulo" or not r is Dictionary or str(r.get("cap", "")) != modo + str(capitulo):
		return 0
	return clampi(int(r.get("n", 0)) if r.get("n", 0) is float or r.get("n", 0) is int else 0, 0, RAIVA_MAX)


func fim_capitulo(venceu: bool) -> void:
	cena = {}
	estrelas_novas = 0
	if tipo_partida == "irmaos":
		fim_irmaos(venceu)
		return
	if tipo_partida == "abismo":
		fim_abismo()
		return
	if tipo_partida == "desafio":
		fim_desafio(venceu)
		return
	var lib_antes := int(prog["liberado"])
	if venceu:
		irmao_venceu()
		prog.erase("raiva")
	else:
		prog["raiva"] = {"cap": modo + str(capitulo), "n": mini(RAIVA_MAX, raiva_guardada() + 1)}
	var dobro := 2 if pesadelo_ativo() else 1
	var primeira := venceu and modo == "normal" and not feito(capitulo)
	# quem acabou de ler o trecho na página do mundo não precisa do convite para a crônica
	nova_cronica = venceu and not feito(capitulo) and trechos.has(str(capitulo)) and (capitulo - 1) % CAPS_POR_MUNDO != 0 and not capitulo in FIM_DOS_LIVROS
	if primeira and capitulo in FIM_DOS_LIVROS:
		var k_livro := FIM_DOS_LIVROS.find(capitulo)
		abrir_pagina(tx("Fim do"), tx(["Livro I", "Livro II"][k_livro]), "fim%d" % k_livro)
	if venceu:
		contar_missao("caps")
		contar_total("vitorias")
		if modo == "pesadelo":
			if not prog.has("feitos_p"):
				prog["feitos_p"] = {}
			premio_fim = (3 + mundo_de(capitulo) + (0 if prog["feitos_p"].has(str(capitulo)) else 3)) * dobro
			prog["feitos_p"][str(capitulo)] = true
			prog["liberado_p"] = maxi(int(prog.get("liberado_p", 1)), mini(capitulo + 1, TOTAL_CAPITULOS))
		else:
			premio_fim = 3 + mundo_de(capitulo) + (0 if feito(capitulo) else 3)
			prog["feitos"][str(capitulo)] = true
			prog["liberado"] = maxi(int(prog["liberado"]), mini(capitulo + 1, TOTAL_CAPITULOS))
	else:
		premio_fim = maxi(0, onda - 1) * dobro
	if venceu:
		ganhar_estrela(1)
		if hp >= hp_max * 0.5:
			ganhar_estrela(2)
			contar_missao("vida")
		premio_fim += nivel_obra("biblioteca")
		var pts := pontos_pacto()
		if pts > 0:
			premio_fim = int(round(premio_fim * mult_pacto()))
			var rec: Dictionary = prog.get("pacto_rec", {})
			rec[str(capitulo)] = maxi(int(rec.get(str(capitulo), 0)), pts)
			prog["pacto_rec"] = rec
	irmaos_que_chegaram(lib_antes)
	prog["fragmentos"] = int(prog["fragmentos"]) + premio_fim
	salvar()


# ------------------------------------------------------------ festa ao comprar (23/12)
# Comprar só fazia um som. Agora a linha acende, solta fagulhas e o ganho sobe; e,
# quando o nível muda a forma do Kravenox, uma janela mostra a forma nova.
var compra := {}   # {"r": onde, "txt": o que ganhou, "t": há quanto tempo}


func festejar_compra(r: Rect2, txt: String) -> void:
	compra = {"r": r, "txt": txt, "t": 0.0}
	t_parado = 0.0


func desenhar_compra() -> void:
	if compra.is_empty():
		return
	var f := clampf(float(compra["t"]) / 0.9, 0, 1)
	var r: Rect2 = compra["r"]
	var c := r.get_center()
	brilho_suave(c, r.size.x * (0.35 + 0.35 * f), OURO, 2.0 * pow(1.0 - f, 2))
	for k in 14:
		var a := k * TAU / 14 + 0.3 * (k % 3)
		var p := c + Vector2(cos(a) * r.size.x * 0.5, sin(a) * 60) * (0.35 + 0.75 * sqrt(f))
		brilho_suave(p, 7.0 * (1.0 - f) + 1.0, Color8(255, 220, 140), 2.4 * (1.0 - f))
	# o texto fica inteiro na tela, mesmo quando a compra é num canto (antes "+3% de chance de crítico" saía pela direita)
	var tt := tx(str(compra["txt"]))
	var tam := 21
	while tam > 12 and fonte_titulo.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > LARG - 60:
		tam -= 1
	escrever_dentro(tt, Vector2(c.x, maxf(TOPO_MUNDOS + 14, r.position.y - 2 - 40 * f)), tam, Color(1.0, 0.93, 0.72, clampf((1.0 - f) * 2.2, 0, 1)), true, fonte_titulo)


func mudou_de_forma(antes: int) -> void:
	if forma_atual() > antes and not robo and tela != "jogo":
		popup = {"titulo": "NOVA FORMA!", "texto": "O corpo, a aura e a Fúria do Kravenox mudaram.", "forma": forma_atual()}
		som("chefe")


func custo_melhoria(m: Dictionary) -> int:
	return int(m["custo"]) * (nivel_melhoria(m["id"]) + 1)


func comprar_melhoria(i: int) -> bool:
	var m: Dictionary = MELHORIAS[i]
	var lv := nivel_melhoria(m["id"])
	var c := custo_melhoria(m)
	if lv >= int(m["max"]) or int(prog["fragmentos"]) < c:
		return false
	var forma_antes := forma_atual()
	prog["fragmentos"] = int(prog["fragmentos"]) - c
	prog["melhorias"][m["id"]] = lv + 1
	cache_menu = {}   # a linha da Maestria pode ter aparecido
	salvar()
	som("nivel")
	mudou_de_forma(forma_antes)
	return true


# ------------------------------------------------------------ Maestria (23/12)
# Com todas as melhorias no máximo, os fragmentos não serviam para mais nada. A
# Maestria não tem fim: +1% de vida e de dano por nível, cada um mais caro que o
# outro. Fragmento só se ganha jogando, então não é "pagar para vencer".
const MAESTRIA_DESDE := 45   # nível do Kravenox em que a linha aparece, ainda trancada


func maestria() -> int:
	return nivel_melhoria("maestria")


func maestria_aberta() -> bool:
	return maestria() > 0 or MELHORIAS.all(func(m): return nivel_melhoria(m["id"]) >= int(m["max"]))


func maestria_visivel() -> bool:
	return maestria() > 0 or nivel_kravenox() >= MAESTRIA_DESDE


func custo_maestria() -> int:
	return 60 + 12 * maestria()


func bonus_maestria() -> float:
	return 1.0 + 0.01 * maestria()


func comprar_maestria() -> bool:
	var c := custo_maestria()
	if not maestria_aberta() or int(prog["fragmentos"]) < c:
		return false
	prog["fragmentos"] = int(prog["fragmentos"]) - c
	prog["melhorias"]["maestria"] = maestria() + 1
	salvar()
	som("nivel")
	return true


func pode_melhorar() -> bool:
	if maestria_aberta() and int(prog["fragmentos"]) >= custo_maestria():
		return true
	for m in MELHORIAS:
		if nivel_melhoria(m["id"]) < int(m["max"]) and int(prog["fragmentos"]) >= custo_melhoria(m):
			return true
	return false


func comecar_capitulo(c: int) -> void:
	capitulo = clampi(c, 1, TOTAL_CAPITULOS)
	tipo_partida = "capitulo"
	tela = "jogo"
	novo_jogo()
	retomar_partida()
	pagina = {}
	cena = {}
	if onda == 0 and (capitulo - 1) % CAPS_POR_MUNDO == 0 and modo == "normal" and not feito(capitulo):
		abrir_pagina(tx("Mundo %d") % mundo_de(capitulo), MUNDO_NOMES[mundo_de(capitulo) - 1], "m%d" % mundo_de(capitulo))
	if pagina.is_empty():
		talvez_abrir_cena()


# ------------------------------------------------------------ a página do livro (23/12)
# Na primeira vez em cada mundo, e no fim de cada livro, uma página conta a
# história: a pintura do mundo e o trecho do capítulo, escrito aos poucos. Um
# toque mostra o texto todo; outro fecha.
var pagina := {}


func abrir_pagina(acima: String, titulo: String, chave: String) -> void:
	var vistas: Dictionary = prog.get("paginas", {})
	if robo or vistas.has(chave) or trecho(capitulo) == "":
		return
	vistas[chave] = true
	prog["paginas"] = vistas
	salvar()
	pagina = {"t": 0.0, "acima": acima, "titulo": titulo, "txt": trecho(capitulo), "desperta": chave == "m1"}


func virar_pagina() -> void:
	var n: int = str(pagina["txt"]).length()
	if float(pagina["t"]) * LETRAS_POR_S < n:
		pagina["t"] = float(n) / LETRAS_POR_S
		return
	if float(pagina["t"]) < 0.4:
		return   # um toque que sobrou da tela anterior não fecha a página
	pagina = {}
	som("gema")
	if estado == "loja":
		talvez_abrir_cena()
		if cena.is_empty():
			aviso("Capítulo %d · %s" % [capitulo, CAPITULOS[capitulo - 1]], 3.0)


const LETRAS_POR_S := 46.0


func desenhar_pagina() -> void:
	if pagina.is_empty():
		return
	var t: float = pagina["t"]
	if TELA.size.x > TELA.size.y:
		pintar_fundo()   # tela deitada: a faixa larga atrás e a pintura em pé no meio
	else:
		# a pintura se aproxima devagar
		var z := 1.0 + minf(t, 20.0) * 0.006
		cobrir(textura_fundo(), Rect2(TELA.get_center() - TELA.size * z / 2, TELA.size * z))
	sombra_do_topo(220)
	var y := ALT * 0.585
	if pagina.get("desperta", false):
		# o começo de tudo: o Kravenox sai da sombra enquanto o texto conta
		var ac := clampf((t - 1.0) / 4.5, 0, 1)
		var pe := Vector2(LARG / 2, y - 84)
		brilho_suave(pe + Vector2(0, -120), 200, VERMELHO, (0.5 + 0.9 * ac) * (1.0 + 0.12 * sin(tempo * 2.2)))
		pedestal(pe + Vector2(0, 12), 220)
		desenhar_arte("kravenox", pe + Vector2(0, -10), minf(230, ALT * 0.25), false, Color(0.03, 0.02, 0.04).lerp(Color.WHITE, ac * ac))
		brasas(pe)
	degrade(Rect2(TELA.position.x, y - ALT * 0.20, TELA.size.x, ALT * 0.28), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.92))
	draw_rect(Rect2(TELA.position.x, y + ALT * 0.08, TELA.size.x, TELA.end.y - y - ALT * 0.08), Color(0.03, 0.02, 0.05, 0.92))
	escrever(str(pagina["acima"]).to_upper(), Vector2(LARG / 2, y - 34), 16, Color8(222, 178, 110), true, fonte_titulo)
	letreiro(str(pagina["titulo"]).to_upper(), Vector2(LARG / 2, y), 28, LARG - 40)
	draw_texture_rect(ui("divisa"), Rect2(LARG / 2 - 170, y + 22, 340, 16), false)
	# o texto quebra uma vez só, inteiro, e aparece letra por letra
	var txt := str(pagina["txt"])
	var resta := int(t * LETRAS_POR_S)
	var tam := 19
	var linhas := linhas_do_texto(txt, LARG - 64, tam)
	for k in linhas.size():
		if resta <= 0:
			break
		var l: String = linhas[k]
		var x := LARG / 2 - fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2
		draw_string(fonte, Vector2(x, y + 72 + k * tam * 1.45), l.substr(0, resta), HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color8(244, 236, 222))
		resta -= l.length() + 1
	if resta > 0 and t > 0.4:
		escrever("toque para continuar", Vector2(LARG / 2, ALT - 40), 15, Color(0.86, 0.80, 0.70, 0.55 + 0.4 * sin(tempo * 4)), false)
	draw_rect(TELA, Color(0, 0, 0, clampf(1.0 - t * 1.6, 0, 1)))


# ------------------------------------------------------------ as conversas do livro (25/12)
# Antes de cada capítulo, uma conversa curta com as falas do livro, como no RPG 2D. O Rone: "vc tá trazendo o livro e o
# 2d pra cá? Se for é genial". Só na primeira vez que o capítulo é jogado; dá para pular, rever nas Crônicas e desligar
# nos Ajustes. As falas nascem em ferramentas/historia/cenas.txt, e cenas.py confere cada uma com o livro.
# quem fala -> [de onde vem a figura, qual, altura em relação ao Kravenox, cor]
const CENA_GENTE := {
	"K": ["kx", "", 1.0, Color8(255, 104, 92)],
	"T": ["irmao", "thornox", 1.0, Color8(255, 216, 128)], "L": ["irmao", "lyra", 0.86, Color8(255, 232, 160)],
	"S": ["irmao", "seraphyne", 0.97, Color8(196, 146, 255)], "E": ["irmao", "erya", 0.76, Color8(160, 236, 200)],
	"M": ["irmao", "mae", 0.97, Color8(244, 226, 255)],
	"A Coisa que Dormia": ["chefe", "coisa", 1.12, Color8(255, 150, 90)], "O Devorador": ["chefe", "devorador", 1.05, Color8(196, 130, 255)],
	"O Rei do Vazio": ["chefe", "reivazio", 1.15, Color8(176, 130, 255)], "Caos": ["chefe", "caos", 1.15, Color8(214, 160, 255)],
	"O Primeiro Irmão": ["chefe", "primeiro", 1.06, Color8(255, 120, 130)], "O Primeiro": ["solta", "gigante", 1.02, Color8(196, 140, 255)],
	# feitos para as conversas (ferramentas/esculpir/gente.py), do jeito que o livro descreve cada um
	"P": ["arte", "pai", 1.0, Color8(255, 228, 168)], "A": ["arte", "aster", 1.0, Color8(150, 186, 255)], "O": ["arte", "origem", 0.94, Color8(190, 200, 255)],
	"Mulher das Raízes": ["arte", "raizes", 0.97, Color8(214, 206, 228)], "Lira": ["arte", "lira", 0.92, Color8(130, 255, 220)],
	"Arauto": ["arte", "arauto", 1.10, Color8(255, 90, 100)], "Guardião Branco": ["arte", "guardiao", 1.0, Color8(255, 222, 150)],
	"Um Homem": ["arte", "homem", 0.98, Color8(232, 190, 150)], "Garoto": ["arte", "garoto", 0.90, Color8(255, 190, 140)],
	"Kravenox do Futuro": ["arte", "kfuturo", 1.02, Color8(255, 130, 110)], "O Rei dos Espinhos": ["arte", "reiespinhos", 1.04, Color8(255, 76, 66)],
	"O Rei do Último Mundo": ["arte", "reimundo", 1.04, Color8(206, 210, 232)], "O Thornox Coroado": ["arte", "coroado", 1.04, Color8(150, 160, 236)],
	"O Outro Thornox": ["arte", "outrothornox", 1.0, Color8(226, 232, 255)], "A Serpente": ["arte", "serpente", 1.12, Color8(120, 240, 214)],
	"Arkan": ["arte", "arkan", 1.0, Color8(226, 234, 255)], "Carcereiro": ["arte", "carcereiro", 1.10, Color8(255, 96, 84)],
	"O Último Rei": ["arte", "ultimorei", 1.04, Color8(190, 222, 255)], "O Rei das Asas": ["arte", "asas", 1.04, Color8(180, 164, 255)],
	"A Rainha da Memória": ["arte", "rainha", 0.98, Color8(226, 232, 255)], "O Primeiro Rei": ["arte", "primeirorei", 1.04, Color8(255, 206, 110)],
	"Habitante": ["arte", "habitante", 0.92, Color8(255, 210, 110)], "O Primeiro dos Antigos": ["arte", "antigo", 1.10, Color8(196, 208, 255)],
	"Uma Criança": ["arte", "crianca", 0.86, Color8(255, 208, 146)], "A Velha": ["arte", "velha", 0.97, Color8(206, 236, 250)],
	"O Pai de Armadura Branca": ["arte", "paibranco", 1.04, Color8(176, 190, 255)], "O Primeiro Leitor": ["arte", "leitor", 0.86, Color8(250, 240, 214)],
	"Guarda": ["arte", "guarda", 0.98, Color8(150, 200, 255)], "O Primeiro Silêncio": ["arte", "silencio", 1.10, Color8(176, 188, 255)],
	"O Bibliotecário": ["arte", "bibliotecario", 1.0, Color8(255, 208, 146)], "Liora": ["arte", "liora", 0.92, Color8(255, 196, 130)],
	"Aveline": ["arte", "aveline", 0.97, Color8(255, 132, 116)], "A Senhora": ["arte", "senhora", 0.95, Color8(160, 214, 255)],
	"O Último Inimigo": ["arte", "inimigo", 0.94, Color8(206, 222, 255)], "Azul": ["arte", "azul", 0.90, Color8(130, 206, 255)],
	"A Fonte": ["luz", "", 0.62, Color8(255, 226, 150)],
}
# quem muda de aparência no livro: [quem, a partir de que capítulo, figura]
const CENA_MUDA := [
	["O", 66, "origemh"],                       # Livro II, cap. 31: "Ela parecia humana. Completamente humana"
	["O Primeiro Silêncio", 72, "silenciorosto"],   # Livro II, cap. 37: "agora tinha um rosto: o rosto de Kravenox"
]
const CENA_NOME := {"K": "Kravenox", "T": "Thornox", "L": "Lyra", "S": "Seraphyne", "E": "Erya", "M": "A Mãe", "P": "O Pai", "A": "Aster", "O": "A Origem"}
const CENA_LETRAS := 44.0   # letras por segundo
var cena := {}              # a conversa aberta
var cenas_livro := {}       # "capítulo" -> [[quem, fala], ...]
var cenas_livro_en := {}    # {"falas": {"capítulo": [...]}, "nomes": {...}}
var cenas_puladas := 0      # quantas conversas seguidas a pessoa pulou
var tex_cena := {}
var ret_gente := {}         # medida de cada figura de assets/cenas, em centésimos de unidade, com os pés em (0, 0)


func falas_da_cena(c: int) -> Array:
	if cenas_livro.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://dados/cenas.json"))
		cenas_livro = d if d is Dictionary else {"-": []}
		var en = JSON.parse_string(FileAccess.get_file_as_string("res://dados/cenas-en.json"))
		cenas_livro_en = en if en is Dictionary else {}
	return cenas_livro.get(str(c), [])


func cenas_ligadas() -> bool:
	var v = prog.get("cenas", true)
	return not (v is bool and v == false)


# Até que capítulo a pessoa já viu as conversas (progresso estragado conta como nenhum)
func cena_vista() -> int:
	var v = prog.get("cena_ate", 0)
	return clampi(int(v), 0, TOTAL_CAPITULOS) if v is int or v is float else 0


func talvez_abrir_cena() -> void:
	if robo or not cenas_ligadas() or modo != "normal" or tipo_partida != "capitulo" or onda != 0 or estado != "loja":
		return
	if feito(capitulo) or capitulo <= cena_vista():
		return
	abrir_cena(capitulo)


# rever = aberta pelas Crônicas
func abrir_cena(c: int, rever := false) -> void:
	var falas := falas_da_cena(c)
	if falas.is_empty():
		return
	cena = {"cap": c, "i": 0, "t": 0.0, "tt": 0.0, "falas": falas, "rever": rever, "atores": {}, "ordem": []}
	# o Kravenox já está lá, e também a pessoa com quem ele começa a falar
	for f in falas:
		if f[0] == "K":
			por_ator("K", true)
			break
	if falas[0][0] in ["K", "n"]:
		for f in falas:
			if CENA_GENTE.has(f[0]) and f[0] != "K":
				por_ator(f[0], true)
				break
	som("gema")


func por_ator(quem: String, ja := false) -> void:
	var at: Dictionary = cena["atores"]
	if not at.has(quem):
		var x := 0.27 if quem == "K" else 0.74
		at[quem] = {"x": x if ja else x + (-0.16 if quem == "K" else 0.16), "e": 1.0, "luz": 0.0, "a": 1.0 if ja else 0.0, "s": 0.0}
		if ja and quem != "K" and not at.has("K"):
			at[quem]["x"] = 0.27
	if quem != "K":
		cena["ordem"].erase(quem)
		cena["ordem"].append(quem)   # quem falou por último fica na frente


func passar_cena() -> void:
	var f: Array = cena["falas"][cena["i"]]
	if float(cena["tt"]) < 0.35:
		return   # um toque que sobrou da tela anterior
	if em_serie() and int(cena["i"]) == 0 and float(cena["tt"]) < SERIE_CARTAO:
		cena["tt"] = SERIE_CARTAO   # o toque dispensa o nome do capítulo
		return
	if float(cena["t"]) * CENA_LETRAS < texto_cena(cena["i"]).length():
		cena["t"] = 99.0   # o primeiro toque mostra a frase inteira
		return
	if int(cena["i"]) + 1 >= (cena["falas"] as Array).size():
		if em_serie():
			proxima_da_serie()
		else:
			fechar_cena()
		return
	cena["i"] = int(cena["i"]) + 1
	cena["t"] = 0.0
	som("toque")


# ---- a história em sequência (25/12). O Rone: "vou ter que recomeçar pra ver a história?". Não: nas Crônicas dá para
# assistir às conversas de todos os capítulos já vencidos, uma atrás da outra, e parar e voltar de onde parou.
const SERIE_CARTAO := 1.35   # segundos com o nome do capítulo na tela, antes da conversa


func assistir_historia(c: int) -> void:
	abrir_cena(c, true)
	if cena.is_empty():
		return
	cena["serie"] = true
	prog["serie_cap"] = c
	salvar()


# Em que capítulo a pessoa parou de assistir (progresso estragado conta como o começo)
func serie_parada() -> int:
	var v = prog.get("serie_cap", 0)
	var l := cronicas()
	return int(v) if (v is int or v is float) and l.size() > 1 and int(v) in l and int(v) != l[0] else 0


func em_serie() -> bool:
	return not cena.is_empty() and cena.get("serie", false)


func proxima_da_serie() -> void:
	var l := cronicas()
	var k := l.find(int(cena["cap"]))
	if k >= 0 and k + 1 < l.size():
		tex_cena.clear()
		assistir_historia(l[k + 1])
		return
	cena = {}
	tex_cena.clear()
	t_tela = 0.0
	prog.erase("serie_cap")
	salvar()
	if l.is_empty():
		return   # o progresso foi apagado com a conversa aberta
	som("nivel")
	popup = {"titulo": "A HISTÓRIA ATÉ AQUI", "texto": tx("Você viu tudo até o capítulo %d. Daqui para a frente, ela continua quando você jogar.") % l[-1] if l.size() < TOTAL_CAPITULOS else tx("Você viu a história inteira, do primeiro ao último capítulo.")}


func ret_sair_serie() -> Rect2:
	return Rect2(LARG - 106, 70, 94, 40)


# Quem já venceu capítulos é convidado uma vez.
func convidar_historia() -> bool:
	var n := cronicas().size()
	if prog.has("convite_historia") or n < 2:
		return false
	prog["convite_historia"] = true
	if cena_vista() >= int(cronicas()[-1]):
		return false   # já viu todas jogando
	salvar()
	popup = {"titulo": "A HISTÓRIA DO LIVRO", "texto": tx("O jogo agora conta a história, com as falas do livro. Você já venceu %d capítulos: quer ver as conversas deles, sem recomeçar? Elas também ficam nas Crônicas.") % n, "acao": ["Ver agora", "historia"]}
	som("nivel")
	return true


func acao_popup(faz: String) -> void:
	if faz.begins_with("teste:"):
		if teste_da_loja():
			entregar(faz.trim_prefix("teste:"))
		return
	match faz:
		"passe", "passe_l":
			comprar(id_do_passe(faz == "passe_l"))
		"historia":
			ir_para("cronicas")
			cron_cap = 0
			var l := cronicas()
			if not l.is_empty():
				assistir_historia(l[0])


func fechar_cena() -> void:
	var rever: bool = cena["rever"]
	var c: int = cena["cap"]
	var pulou: bool = int(cena["i"]) + 1 < (cena["falas"] as Array).size()
	cena = {}
	tex_cena.clear()
	t_tela = 0.0
	som("gema")
	if rever:
		return
	prog["cena_ate"] = maxi(cena_vista(), c)
	# quem pula três seguidas fica sabendo, uma vez, que dá para desligar
	cenas_puladas = cenas_puladas + 1 if pulou else 0
	var contar_como_desliga: bool = cenas_puladas == 3 and not prog.has("cena_dica")
	if contar_como_desliga:
		prog["cena_dica"] = true
	salvar()
	if tela == "jogo" and estado == "loja":
		if contar_como_desliga:
			aviso("Para desligar as conversas: Ajustes", 4.0)
		else:
			aviso("Capítulo %d · %s" % [capitulo, CAPITULOS[capitulo - 1]], 3.0)


func gente_cena(quem: String) -> Array:
	var g: Array = CENA_GENTE[quem]
	var c := int(cena["cap"]) if not cena.is_empty() else cap_figuras
	for m in CENA_MUDA:
		if m[0] == quem and c >= int(m[1]):
			return [g[0], m[2], g[2], g[3]]
	return g


func texto_cena(i: int) -> String:
	var en: Array = cenas_livro_en.get("falas", {}).get(str(cena["cap"]), []) if idioma == "en" else []
	return str(en[i]) if i < en.size() else str(cena["falas"][i][1])


func nome_cena(quem: String) -> String:
	var n: String = CENA_NOME.get(quem, quem)
	return str(cenas_livro_en.get("nomes", {}).get(n, n)) if idioma == "en" else n


func ret_pular_cena() -> Rect2:
	return Rect2(LARG - 106, 20, 94, 44)


func andar_cena(dt: float) -> void:
	cena["tt"] = float(cena["tt"]) + dt
	if em_serie() and int(cena["i"]) == 0 and float(cena["tt"]) < SERIE_CARTAO:
		return   # o nome do capítulo ainda está na tela
	cena["t"] = float(cena["t"]) + dt
	var quem: String = cena["falas"][cena["i"]][0]
	if CENA_GENTE.has(quem) and (not cena["atores"].has(quem) or (quem != "K" and cena["ordem"][-1] != quem)):
		por_ator(quem)
	var ordem: Array = cena["ordem"]
	var passo := 1.0 - exp(-dt * 7.0)
	for q in cena["atores"]:
		var a: Dictionary = cena["atores"][q]
		var lugar := ordem.size() - 1 - ordem.find(q)   # 0 = falou por último, 1 = o de antes
		var x := 0.27 if q == "K" else (0.74 if lugar == 0 else (0.51 if lugar == 1 else 1.05))
		var atras: bool = q != "K" and lugar == 1   # a fileira de trás: mais alta, como numa foto de família
		if atras and not cena["atores"].has("K"):
			atras = false   # sem o Kravenox na conversa, quem falou antes ocupa o lado dele
			x = 0.27
		a["x"] = lerpf(a["x"], x, passo)
		a["e"] = lerpf(a["e"], 0.88 if atras else 1.0, passo)
		a["s"] = lerpf(a["s"], 1.0 if atras else 0.0, passo)
		a["a"] = lerpf(a["a"], 1.0 if q == "K" or lugar <= 1 else 0.0, passo)
		a["luz"] = lerpf(a["luz"], 1.0 if q == quem else 0.0, passo)
	# as figuras das próximas falas entram na memória enquanto esta é lida, uma por vez
	if float(cena["t"]) > 0.4 and Engine.get_process_frames() % 6 == 0:
		for f in cena["falas"].slice(int(cena["i"]) + 1):
			if CENA_GENTE.has(f[0]) and adiantar_figura_cena(f[0]):
				break


# Carrega a figura de quem ainda vai falar. true = carregou agora
func adiantar_figura_cena(quem: String) -> bool:
	var g := gente_cena(quem)
	match g[0]:
		"irmao":
			var nome := "%s-%d" % [g[1], forma_cena(g[1]) - 1]
			if not tex_irmaos.has(nome):
				tex_irmao(g[1], forma_cena(g[1]))
				return true
		"chefe":
			if not tex.has(MONSTROS[g[1]]["img"]):
				carregar(MONSTROS[g[1]]["img"])
				return true
		"arte", "solta":
			if not tex_cena.has(g[1]):
				arte_cena(g[1])
				return true
	return false


# A forma que a pessoa já conquistou para o companheiro, sem passar da 7: as asas das últimas cobririam quem está do lado.
func forma_cena(id: String) -> int:
	return mini(forma_irmao(id), 7) if irmao_livre(irmao_def(id)) else 1


func arte_cena(nome: String) -> Texture2D:
	if not tex_cena.has(nome):
		var cam := "res://assets/cenas/%s.png" % nome
		tex_cena[nome] = load(cam if ResourceLoader.exists(cam) else "res://assets/arte/%s.png" % nome)
	return tex_cena[nome]


func medida_gente(nome: String) -> Rect2:
	if ret_gente.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://dados/gente.json"))
		ret_gente = d if d is Dictionary else {"-": []}
	var v: Array = ret_gente.get(nome, [])
	return Rect2(v[0], v[1], v[2], v[3]) if v.size() == 4 else Rect2(-150, -600, 300, 600)


func figura_cena(quem: String, a: Dictionary, chao: float, alto: float) -> void:
	var g := gente_cena(quem)
	var luz: float = a["luz"]
	var alfa: float = a["a"]
	if alfa < 0.02:
		return
	var m := Color(0.33, 0.30, 0.40).lerp(Color.WHITE, luz)
	m.a = alfa
	var h: float = alto * float(g[2]) * float(a["e"]) * (0.97 + 0.03 * luz)
	var base := Vector2(LARG * float(a["x"]), chao - sin(tempo * 1.3 + float(a["x"]) * 9.0) * 2.5 - alto * (0.27 + (1.0 - minf(1.0, float(g[2]))) * 0.95) * float(a["s"]))
	brilho_suave(base - Vector2(0, h * 0.60), h * 0.66, g[3], (0.16 + 0.74 * luz) * alfa)
	match g[0]:
		"kx":
			desenhar_kx(base, h, m, mini(forma_atual(), 6) if mostra_forma() else 0)
		"irmao":
			figura_irmao(g[1], forma_cena(g[1]), base, h / 5.9, m)
		"chefe":
			desenhar_arte(MONSTROS[g[1]]["img"], base, h, true, m)
		"arte":
			var r := medida_gente(g[1])
			# de quem está à direita, espelha: a arma e o livro ficam para dentro da tela (a Serpente já olha para a esquerda)
			girar(base, 0.0, Vector2(-1.0 if float(a["x"]) > 0.4 and g[1] != "serpente" else 1.0, 1.0))
			draw_texture_rect(arte_cena(g[1]), Rect2(r.position * h / 590.0, r.size * h / 590.0), false, m)
			soltar_giro()
		"solta":   # uma arte do jogo, com o pé embaixo
			var t := arte_cena(g[1])
			var tam := t.get_size() * h / t.get_height()
			draw_texture_rect(t, Rect2(base - Vector2(tam.x / 2, tam.y), tam), false, m)
		"luz":   # a Fonte: "uma luz pequena, fraca, mas viva"
			var c := base - Vector2(0, alto * 0.62)
			var bate := 1.0 + 0.10 * sin(tempo * 2.2) + 0.04 * sin(tempo * 5.3)
			brilho_suave(c, h * 0.55 * bate, g[3], (0.35 + 0.65 * luz) * alfa)
			brilho_suave(c, h * 0.22 * bate, Color(1, 1, 0.94), (0.8 + 1.2 * luz) * alfa)
			for k in 9:
				var an := tempo * (0.35 + 0.05 * (k % 3)) + k * TAU / 9
				brilho_suave(c + Vector2(cos(an), sin(an) * 0.8) * h * (0.20 + 0.07 * sin(tempo * 1.7 + k * 2.0)), h * 0.035, g[3].lightened(0.4), (0.8 + 0.8 * luz) * alfa)


func desenhar_cena() -> void:
	var i: int = cena["i"]
	var tt: float = cena["tt"]
	var quem: String = cena["falas"][i][0]
	var pintura := fundo_do_mundo(mundo_de(cena["cap"]))
	if TELA.size.x > TELA.size.y:
		cobrir(pintura, TELA, Color(0.40, 0.38, 0.46))
		cobrir(pintura, Rect2(0, TELA.position.y, LARG, TELA.size.y), Color(0.86, 0.83, 0.92))
	else:
		var z := 1.06 + minf(tt, 40.0) * 0.002   # a pintura se aproxima devagar
		cobrir(pintura, Rect2(TELA.get_center() - TELA.size * z / 2 - Vector2(0, TELA.size.y * 0.03), TELA.size * z), Color(0.86, 0.83, 0.92))
	sombra_do_topo(180)
	var y := ALT * 0.765
	var alto := minf(ALT * 0.53, 540.0)
	var nomes: Array = cena["atores"].keys()
	nomes.sort_custom(func(a, b): return peso_ator(a, quem) < peso_ator(b, quem))
	for q in nomes:
		figura_cena(q, cena["atores"][q], y + 70.0, alto)
	# a caixa da fala
	degrade(Rect2(TELA.position.x, y - 90, TELA.size.x, 96), Color(0.03, 0.015, 0.05, 0.0), Color(0.03, 0.015, 0.05, 0.94))
	draw_rect(Rect2(TELA.position.x, y + 6, TELA.size.x, TELA.end.y - y), Color(0.03, 0.015, 0.05, 0.94))
	placa9("painel", Rect2(10, y + 8, LARG - 20, ALT - y - 24), 24, Color(0.92, 0.90, 0.98))
	var cor: Color = CENA_GENTE[quem][3] if CENA_GENTE.has(quem) else Color8(214, 196, 236)
	if quem != "n":
		var nome := nome_cena(quem).to_upper()
		var w := clampf(fonte_titulo.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 46, 150.0, LARG - 60)
		var rn := Rect2(24 if quem == "K" else LARG - 24 - w, y - 14, w, 42)
		placa9("cartao_ouro", rn, 17)
		escrever_caber(nome, rn.get_center(), 19, cor, w - 26, true, fonte_titulo)
	var txt := texto_cena(i)
	var tam := 25
	var linhas := linhas_do_texto(txt, LARG - 76, tam)
	while tam > 17 and linhas.size() > int((ALT - 58.0 - (y + 72.0)) / (tam * 1.3)) + 1:
		tam -= 1
		linhas = linhas_do_texto(txt, LARG - 76, tam)
	var resta := int(float(cena["t"]) * CENA_LETRAS)
	for k in linhas.size():
		if resta <= 0:
			break
		var l: String = linhas[k]
		draw_string(fonte, Vector2(38, y + 72 + k * tam * 1.3), l.substr(0, resta), HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color8(248, 241, 228) if quem != "n" else Color8(222, 210, 236))
		resta -= l.length() + 1
	# quantas falas são
	var tot: int = cena["falas"].size()
	for k in tot:
		draw_circle(Vector2(LARG / 2 + (k - (tot - 1) / 2.0) * 17, ALT - 36), 4.2 if k == i else 3.0, Color8(255, 214, 128) if k <= i else Color(0.6, 0.55, 0.66, 0.55), true, -1.0, true)
	if resta > 0:
		icone_ui("seta", Vector2(LARG - 44, ALT - 44 + sin(tempo * 5) * 3), 26, Color(1, 1, 1, 0.9), PI / 2)
	escrever_esq(tx("CAPÍTULO %d") % int(cena["cap"]), Vector2(18, 40), 15, Color8(222, 178, 110), fonte_titulo)
	escrever_esq(encurtar(tx(CAPITULOS[int(cena["cap"]) - 1]), fonte, 20, LARG - 140), Vector2(18, 64), 20, BRANCO)
	if em_serie():
		botao(ret_pular_cena(), "Próxima", OURO)
		botao(ret_sair_serie(), "Sair", CINZA)
	else:
		botao(ret_pular_cena(), "Pular" if not cena["rever"] else "Fechar", CINZA)
	if em_serie() and i == 0 and tt < SERIE_CARTAO + 0.35:
		# o nome do capítulo, como a abertura de um episódio
		var ac := clampf((SERIE_CARTAO + 0.35 - tt) / 0.35, 0, 1)
		cobrir(pintura, TELA, Color(0.42, 0.40, 0.46, ac))
		draw_rect(TELA, Color(0.02, 0.01, 0.04, 0.45 * ac))
		var cy := ALT * 0.44
		escrever(tx("CAPÍTULO %d") % int(cena["cap"]), Vector2(LARG / 2, cy - 34), 20, Color(Color8(222, 178, 110), ac), true, fonte_titulo)
		var tc := 33
		var lt := linhas_do_texto(tx(CAPITULOS[int(cena["cap"]) - 1]), LARG - 70, tc)
		for k in lt.size():
			escrever(lt[k], Vector2(LARG / 2, cy + 8 + k * 40), tc, Color(1, 0.97, 0.9, ac), true, fonte_titulo)
	desenhar_cortinas()
	draw_rect(TELA, Color(0, 0, 0, clampf(1.0 - tt * 2.4, 0, 1)))


# quem é desenhado primeiro fica atrás; quem está falando, na frente de todos
func peso_ator(q: String, quem: String) -> int:
	if q == quem:
		return 99
	return 50 if q == "K" else (cena["ordem"] as Array).find(q)


# ------------------------------------------------------------ continuar de onde parou
# O Safari do iPhone às vezes recarrega a página (tela bloqueada, troca de app,
# falta de memória). Entre as ondas o jogo guarda o capítulo, a fase, a vida, a
# essência e os itens dos quadros; ao abrir o capítulo de novo, continua dali.
func salvar_partida() -> void:
	if robo or tela != "jogo" or estado != "loja" or em_risco:
		return
	var qs := []
	for q in quadros:
		qs.append(null if q == null else {"id": q["id"], "nv": int(q["nv"]), "lend": bool(q.get("lend", false))})
	prog["partida"] = {"modo": modo, "capitulo": capitulo, "onda": onda, "essencia": essencia, "hp": hp, "escudo": escudo, "dano": dano_partida,
		"quadros": qs, "loja": loja, "trocas": trocas_gratis, "pagas": trocas_pagas, "bonus_pendente": bonus_pendente,
		"premio_fim": premio_fim, "mortes": mortes, "tamanho": ANEL.size(), "tipo": tipo_partida,
		"bencaos": bencaos, "escolha": escolha, "onda_elite": onda_elite, "furia": furia, "desafio": desafio,
		"mapa": irmao_mapa if tipo_partida == "irmaos" else "", "salvou": irmao_salvou}
	salvar()


func limpar_partida() -> void:
	if prog.has("partida"):
		prog.erase("partida")
		salvar()


func partida_guardada() -> Dictionary:
	var pt = prog.get("partida", null)
	if not (pt is Dictionary and pt.has("capitulo") and pt.has("onda") and pt.get("quadros", null) is Array):
		return {}
	return pt


func retomar_partida() -> void:
	var pt := partida_guardada()
	if pt.is_empty() or int(pt["capitulo"]) != capitulo or int(pt.get("tamanho", -1)) != ANEL.size() or str(pt.get("modo", "normal")) != modo:
		return
	if str(pt.get("tipo", "capitulo")) != tipo_partida:
		return
	bencaos = Array(pt.get("bencaos", []))
	var esc = pt.get("escolha", {})
	escolha = esc if esc is Dictionary else {}
	onda_elite = bool(pt.get("onda_elite", false))
	irmao_salvou = pt.get("salvou", false) == true
	furia = float(pt.get("furia", 0.0))
	hp_max = calc_hp_max()
	k_vel = calc_k_vel()
	onda = int(pt["onda"])
	essencia = int(pt["essencia"])
	hp = minf(hp_max, float(pt["hp"]))
	escudo = float(pt.get("escudo", 0.0))
	dano_partida = float(pt.get("dano", 0.0))
	trocas_gratis = int(pt.get("trocas", 1))
	trocas_pagas = maxi(0, int(pt.get("pagas", 0)))
	bonus_pendente = bool(pt.get("bonus_pendente", false))
	premio_fim = int(pt.get("premio_fim", 0))
	mortes = int(pt.get("mortes", 0))
	for i in mini(ANEL.size(), pt["quadros"].size()):
		var q = pt["quadros"][i]
		quadros[i] = null if q == null else {"id": str(q["id"]), "nv": int(q["nv"]), "lend": bool(q.get("lend", false))}
	var lj: Array = pt.get("loja", [])
	if lj.size() == 3:
		loja = lj.map(func(x): return null if x == null else str(x))
	if tipo_partida == "abismo":
		aviso("Continuando o Abismo: onda %d" % (onda + 1), 3.0)
	elif bonus_pendente:
		aviso("Continuando: falta a fase bônus", 3.0)
	else:
		aviso("Continuando de onde parou: fase %d de %d" % [onda + 1, FASES], 3.0)


func _notification(what: int) -> void:
	# o app foi para segundo plano: guarda (vale entre as ondas) e pausa a luta
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST:
		salvar_partida()
		subir_save(true)
		soltar_dedos()
		if pode_pausar():
			pausado = true
	elif what == NOTIFICATION_WM_GO_BACK_REQUEST:
		voltar_do_aparelho()


# ============================================================ pausa (22/12)
var pausado := false


func pode_pausar() -> bool:
	if tela == "jogo":
		return estado == "onda"
	return tela == "especial" and str(esp.get("fim", "x")) == "" and str(esp.get("id", "")) != "duelo"


func ret_pausa(n: int) -> Rect2:
	return Rect2(LARG / 2 - 130, ALT / 2 + 14 + n * 58, 260, 50)


# Botão voltar do Android: fecha a janela, pausa a luta ou volta uma tela.
# 23/12: o Godot avisa duas vezes o mesmo toque (pela tecla e pela Activity do
# Android); sem esta trava, um toque abria a pausa e já saía da luta. Conta tempo
# e quadros: num celular lento os dois avisos chegam em quadros vizinhos, mas com
# mais de meio segundo entre eles.
var voltou_em := -9999
var voltou_quadro := -99


func voltar_do_aparelho() -> void:
	var ms := Time.get_ticks_msec()
	var quadro := Engine.get_process_frames()
	if ms - voltou_em < 350 or quadro - voltou_quadro < 5:
		return
	voltou_em = ms
	voltou_quadro = quadro
	if tem_formulario():
		formulario_respondido.emit({"acao": "cancelar", "valores": []})   # voltar fecha a janela de texto
		return
	if not cena.is_empty():
		fechar_cena()
	elif tela == "jogo" and not pagina.is_empty():
		virar_pagina()
	elif not popup.is_empty():
		fechar_popup()
	elif tela == "modos" and modo_aberto != "":
		modo_aberto = ""
	elif tela == "jogo" or tela == "especial":
		if pausado:
			sair_da_luta()
		else:
			abrir_pausa()
	elif tela == "cine":
		acabar_cine()
	elif tela == "abertura" or tela == "inicio":
		if tempo < sair_ate:
			salvar()
			get_tree().quit()
		else:
			sair_ate = tempo + 3.0
			popup = {"titulo": "SAIR", "texto": "Toque em voltar de novo para fechar o jogo."}
	elif not ficha.is_empty():
		ficha = {}
	elif tela == "leitura":
		ir_para(leitura_volta)
	elif tela == "irmaos" and irmao_janela:
		irmao_janela = false
	elif tela in ["formas", "conquistas", "grimorio", "cronicas", "ecos", "bestiario", "colecao"]:
		ir_para("kravenox")
	elif tela in ["ranking", "ordem", "sugestoes", "duelo"]:
		if tela == "duelo":
			sair_duelo()
		ir_para("online")
	else:
		ir_para("inicio")


var sair_ate := -1.0


func abrir_pausa() -> void:
	if str(esp.get("fim", "")) != "" and tela == "especial" or tela == "jogo" and estado in ["vitoria", "derrota"]:
		sair_da_luta()
		return
	pausado = true
	reiniciar_ate = -1.0
	som("gema")


func sair_da_luta() -> void:
	pausado = false
	if tela == "especial":
		if esp["fim"] != "":
			ir_para("modos")
		else:
			terminar_modo(false)   # sair no meio conta o que já fez
		return
	if em_risco and estado == "onda":
		risco_pote /= 2   # desistir no meio da onda de risco é o mesmo que cair
	guardar_pote()
	if tipo_partida == "irmaos":
		ir_para("irmaos")
		return
	if tipo_partida != "capitulo" or em_risco:
		ir_para("inicio")
		return
	destaque_cap = capitulo   # volta para o mundo deste capítulo
	ir_para("mundos")


func desenhar_pausa() -> void:
	if not pausado:
		return
	draw_rect(TELA, Color(0.02, 0.01, 0.04, 0.72))
	var r := Rect2(34, ALT / 2 - 168, LARG - 68, 384)
	placa9("painel", r, 24)
	placa9("fita", Rect2(LARG / 2 - 120, r.position.y - 25, 240, 52), 18)
	letreiro("PAUSA", Vector2(LARG / 2, r.position.y), 26, 190)
	for v in [["Música", vol_musica, 0], ["Efeitos", vol_efeitos, 1]]:
		var rv := ret_volume_pausa(v[2])
		escrever_esq(v[0], Vector2(62, rv.get_center().y + 6), 17, BRANCO)
		barra_cheia(Rect2(rv.position + Vector2(0, 5), rv.size - Vector2(0, 10)), v[1] / 100.0, Color8(255, 200, 100), Color8(150, 90, 30))
		medalha(Vector2(rv.position.x + 6 + (rv.size.x - 12) * v[1] / 100.0, rv.get_center().y), 30, "medalha_atual")
	var t := tx(CAPITULOS[capitulo - 1]) if tela == "jogo" and tipo_partida == "capitulo" else ""
	if t != "":
		escrever_caber(tx("Capítulo %d · %s") % [capitulo, t], Vector2(LARG / 2, r.position.y + 48), 15, Color8(206, 198, 216), r.size.x - 40, false)
	botao_ic(ret_pausa(0), "Continuar", VERMELHO, "batalha", true)
	if pode_reiniciar():
		botao_ic(ret_pausa(1), "Toque de novo para confirmar" if tempo < reiniciar_ate else "Recomeçar", AZUL, "recomecar", tempo < reiniciar_ate)
		botao_ic(ret_pausa(2), "Sair", CINZA, "voltar")
	else:
		botao_ic(ret_pausa(1), "Sair e guardar o que fez" if tela == "especial" else "Sair", CINZA, "voltar")


func ret_volume_pausa(n: int) -> Rect2:
	return Rect2(146, ALT / 2 - 92 + n * 42, 230, 30)


func toque_pausa(p: Vector2) -> void:
	for n in 2:
		var rv := ret_volume_pausa(n)
		if rv.grow(8).has_point(p):
			var v := clampi(int(round((p.x - rv.position.x - 6) / (rv.size.x - 12) * 20.0)) * 5, 0, 100)
			if n == 0:
				vol_musica = v
			else:
				vol_efeitos = v
			mudo = false
			aplicar_volumes()
			guardar_volumes()
			som("gema")
			return
	som("toque")
	if ret_pausa(0).has_point(p):
		pausado = false
	elif pode_reiniciar():
		if ret_pausa(1).has_point(p):
			if tempo < reiniciar_ate:
				pausado = false
				reiniciar_partida()
			else:
				reiniciar_ate = tempo + 3.0
		elif ret_pausa(2).has_point(p):
			sair_da_luta()
	elif ret_pausa(1).has_point(p):
		sair_da_luta()


func ir_para(t: String) -> void:
	if tela == "cronicas" or t == "cronicas":
		tex_cena.clear()       # as figuras e a tira de quadros só ficam na memória com as Crônicas abertas
		tex_quadros = null
		cron_visto = 0
		cron_pega = false
	tela = t
	compra = {}   # o brilho de uma compra não atravessa para outra tela
	if t != "modos":
		tex_modos = {}
	if t != "acampamento":
		tex_camp = {}
	tex_salas = {}
	cena = {}   # nenhuma conversa atravessa de uma tela para outra
	ficha = {}
	if t != "loja" and t != "colecao" and tex_enfeite.size() > 6:
		tex_enfeite.clear()   # a arte da loja não fica na memória; a que estiver em uso volta na hora
	t_tela = 0.0
	pausado = false
	rol_vel = 0.0
	if t == "inicio":
		if js_musica != null:
			var wm := mundo_de(cap_atual()) - 1
			js_musica.guardar(",".join([MUSICA_MUNDO[clampi(wm, 0, MUSICA_MUNDO.size() - 1)], "batalha", "chefe", "espinhos", "vitoria", "gameover",
				MUSICA_MUNDO[clampi(wm + 1, 0, MUSICA_MUNDO.size() - 1)]]))
		preparar_irmaos()
		checar_novidades()
		mostrar_aviso_irmao(true)
		talvez_pedir_conta()
		talvez_sugerir_instalar()
		if not ultrapassagem_vista:
			ultrapassagem_vista = true
			verificar_ultrapassagem()
	if t == "ajustes":
		ver_instalar()
	if t == "conquistas":
		lento.erase("conquistas")
		ordenar_conquistas()
	if t == "mundos":
		# vindo de um capítulo, mostra o mundo dele; vindo do início, o próximo capítulo
		var c := capitulo if destaque_cap > 0 else liberado_modo()
		rolagem = clampf((mundo_de(c) - 1) * CARD_ALTO - 60.0, 0.0, rolagem_max())


func nivel_melhoria(id: String) -> int:
	return int(prog["melhorias"].get(id, 0))


# Monta o caminho do mundo do capítulo e calcula o tamanho dos quadros para
# caber na área do tabuleiro (entre o placar e a loja).
func forma_por_nome(nome: String) -> Array:
	if not nome.begins_with("anel "):
		return FORMAS[nome]
	var t := nome.substr(5).split("x")
	var c := int(t[0])
	var l := int(t[1])
	var v := []
	for x in c:
		v.append([x, 0])
	for y in range(1, l):
		v.append([c - 1, y])
	for x in range(c - 2, -1, -1):
		v.append([x, l - 1])
	for y in range(l - 2, 0, -1):
		v.append([0, y])
	return v


func montar_caminho() -> void:
	var w := clampi(mundo_de(capitulo) - 1, 0, CAMINHO_DO_MUNDO.size() - 1)
	var no_mapa := tipo_partida == "irmaos" and tela == "jogo"
	var forma := forma_por_nome(irmao_def(irmao_mapa)["caminho"] if no_mapa else CAMINHO_DO_MUNDO[w][0])
	var espelho: bool = not no_mapa and CAMINHO_DO_MUNDO[w][1]
	var cols := 0
	var lins := 0
	for c in forma:
		cols = maxi(cols, c[0] + 1)
		lins = maxi(lins, c[1] + 1)
	var seq := []
	for c in forma:
		seq.append(Vector2i(cols - 1 - c[0] if espelho else c[0], c[1]))
	if espelho:
		seq.reverse()   # continua andando no sentido horário
	# casas únicas (ANEL) e a ordem da caminhada (ROTA); num cruzamento a casa repete
	ANEL = []
	ROTA = []
	for g in seq:
		var k := ANEL.find(g)
		if k < 0:
			ANEL.append(g)
			k = ANEL.size() - 1
		ROTA.append(k)
	ORDEM_LAJES = range(ANEL.size())
	ORDEM_LAJES.sort_custom(func(a, b): return ANEL[a].y < ANEL[b].y)
	var area := LOJA_Y - 210.0   # a altura entre o placar e a loja
	PASSO_GRADE = minf(94.0, minf(460.0 / cols, area / lins))
	TAM = PASSO_GRADE - 10.0
	OX = (LARG - (cols - 1) * PASSO_GRADE - TAM) / 2.0
	OY = 196.0 + (area - ((lins - 1) * PASSO_GRADE + TAM)) * 0.46
	# ponto de espera: o meio das casas vazias de dentro do caminho
	var soma := Vector2.ZERO
	var n := 0
	for y in range(1, lins - 1):
		for x in range(1, cols - 1):
			if not ANEL.has(Vector2i(x, y)):
				soma += Vector2(OX + x * PASSO_GRADE + TAM / 2, OY + y * PASSO_GRADE + TAM / 2)
				n += 1
	if n == 0:
		# sem espaço dentro (ex.: o T): espera na casa vazia mais perto do meio
		var meio := Vector2.ZERO
		for i in ANEL.size():
			meio += centro_quadro(i)
		meio /= ANEL.size()
		var melhor := meio
		var md := INF
		for y in lins:
			for x in cols:
				if not ANEL.has(Vector2i(x, y)):
					var c := Vector2(OX + x * PASSO_GRADE + TAM / 2, OY + y * PASSO_GRADE + TAM / 2)
					if c.distance_to(meio) < md:
						md = c.distance_to(meio)
						melhor = c
		soma = melhor
		n = 1
	CENTRO = soma / n
	var cel := Vector2i(int((CENTRO.x - OX) / PASSO_GRADE), int((CENTRO.y - OY) / PASSO_GRADE))
	if ANEL.has(cel):
		var md2 := INF
		var alvo := CENTRO
		for y in lins:
			for x in cols:
				if not ANEL.has(Vector2i(x, y)):
					var c2 := Vector2(OX + x * PASSO_GRADE + TAM / 2, OY + y * PASSO_GRADE + TAM / 2)
					if c2.distance_to(CENTRO) < md2:
						md2 = c2.distance_to(CENTRO)
						alvo = c2
		CENTRO = alvo


func novo_jogo() -> void:
	montar_caminho()
	skin_ganha_t = 0.0   # skin ganha no Passe ou num evento não reaparece como "baú raro" na partida
	var chefao := chefe_do_capitulo()
	preparar_artes(tipos_do_capitulo(capitulo) + [chefao, FILHOTES.get(chefao, "larva")])
	fx_furia = {}
	apagados = {}
	onda = 0
	essencia = 25 + 6 * nivel_melhoria("essencia") + 3 * (capitulo - 1)
	bencaos = []
	escolha = {}
	onda_elite = false
	combo = 0
	combo_t = 0.0
	em_risco = false
	risco_n = 0
	risco_pote = 0
	prog.erase("pote")
	pendentes = []
	golpe = {}
	tremor = 0.0
	lento_t = 0.0
	furia = 0.0
	if int(prog.get("furia_presente", 0)) > 0 and liberou("furia"):
		furia = 50.0
		if not robo:
			prog["furia_presente"] = int(prog["furia_presente"]) - 1
	montar_terreno()
	hp_max = calc_hp_max()
	hp = hp_max
	# em caminhos maiores ele anda um pouco mais rápido, para a volta não demorar demais
	k_vel = calc_k_vel()
	k_vis = CENTRO + Vector2(0, -18)
	k_no_anel = false
	k_andando = false
	k_pausa = 0.0
	k_salto = 0.0
	fim_onda_t = -1.0
	escudo = 0.0
	dano_partida = 0.0
	bonus_pendente = false
	bonus_res = ""
	premio_bonus = 0
	torre_hp = 0.0
	quadros = []
	quadros.resize(ANEL.size())
	brilho = []
	brilho.resize(ANEL.size())
	brilho.fill(0.0)
	k_pos = 0.0
	k_rapido = 0.0
	k_mult = 1.0
	k_ultimo = 0
	k_dir = 1
	comecar_irmao()
	monstros = []
	tiros = []
	efeitos = []
	textos = []
	fila = []
	estado = "loja"
	selec = []
	vender = false
	trocas_gratis = trocas_por_onda()
	trocas_pagas = 0
	rendeu = {}
	renda_resto = 0.0
	raiva_n = raiva_guardada()
	mortes = 0
	if tipo_partida == "abismo":
		aviso(tx("Abismo sem Fim · recorde: %s de dano") % num_grande(int(prog.get("abismo_dano", 0))), 3.0)
	elif tipo_partida == "irmaos":
		aviso(irmao_def(irmao_mapa)["regra"], maxf(4.5, irmao_def(irmao_mapa)["regra"].length() * 0.056))
	elif tipo_partida == "desafio":
		aviso("Desafio do Dia: %s" % regra_desafio()["nome"], 3.5)
	elif raiva_n > 0:
		aviso(tx("Raiva do Cisma: +%d%% de dano nesta tentativa") % int(round(RAIVA_PASSO * 100 * raiva_n)), 3.5)
	else:
		aviso("Capítulo %d · %s" % [capitulo, CAPITULOS[capitulo - 1]], 3.0)
	sortear_loja()
	loja_do_tutorial()
	# a Forja do acampamento já deixa um poder no primeiro quadro
	var fj := nivel_obra("forja")
	if fj > 0 and tipo_partida != "desafio":
		var ids := ITENS.keys().filter(func(k): return ITEM_DESDE[k] <= capitulo and not k in ["passo", "corrida"])
		for i in ANEL.size():
			if terreno[i] != "maldita":
				quadros[i] = {"id": ids.pick_random(), "nv": 1 + fj}
				break


# ------------------------------------------------------------ tabuleiro
func centro_quadro(i: int) -> Vector2:
	var g: Vector2i = ANEL[i]
	return Vector2(OX + g.x * PASSO_GRADE + TAM / 2, OY + g.y * PASSO_GRADE + TAM / 2)


func ret_quadro(i: int) -> Rect2:
	var g: Vector2i = ANEL[i]
	return Rect2(OX + g.x * PASSO_GRADE, OY + g.y * PASSO_GRADE, TAM, TAM)


func pos_kravenox() -> Vector2:
	return ponto_da_rota(k_pos)


# Onde fica, na tela, um ponto da trilha (3.5 = no meio do caminho entre o 4º e o 5º quadro).
func ponto_da_rota(p: float) -> Vector2:
	var a := int(p) % ROTA.size()
	var b := (a + 1) % ROTA.size()
	return centro_quadro(ROTA[a]).lerp(centro_quadro(ROTA[b]), p - floorf(p)) + Vector2(0, -18)


func cruzamento(i: int) -> bool:
	return ROTA.count(i) > 1


# ------------------------------------------------------------ loja
func sortear_loja() -> void:
	loja = []
	var ids := ITENS.keys().filter(func(k): return ITEM_DESDE[k] <= capitulo)
	if tipo_partida == "desafio" and regra_desafio()["id"] == "duas_armas":
		ids = Array(desafio.get("armas", ids))
	for _i in 3:
		loja.append(ids.pick_random())


# 23/12: a primeira loja de quem nunca jogou não é sorteada. Podiam sair três Cristais (só
# cura) e a primeira luta ficava sem ataque. São 25 de essência: 8 + 8 + 9, tudo cabe. Na
# segunda sempre vem um poder igual a um que está no quadro: a dica de fundir tem o que mostrar.
func loja_do_tutorial() -> void:
	match passo_tutorial():
		0:
			loja = ["garras", "garras", "cristal"]
		2:
			var iguais := quadros.filter(func(q): return q != null and int(q["nv"]) == 1).map(func(q): return q["id"])
			if not iguais.is_empty() and not iguais.any(func(x): return loja.has(x)):
				loja[1] = "garras" if iguais.has("garras") else iguais[0]


# 23/12: trocar custava sempre 2, e com cristal sobrando dava para trocar até achar
# a loja perfeita (medido com robôs: até 152 trocas numa parada só).
var trocas_pagas := 0


func custo_troca() -> int:
	return 0 if trocas_gratis > 0 else 2 + trocas_pagas


func preco(iid: String) -> int:
	var c: int = ITENS[iid]["custo"] + (capitulo - 1) / 6 - nb("barganha") + 3 * nb("avareza") + (3 if pacto("cara") else 0)
	return maxi(1, c)


# 23/12: Fonte, pedra maldita, Raio Faminto e Eco Dourado rendiam a cada passo, sem
# fim: quanto mais a luta demorava, mais cristal entrava (medido: 154 de uma Fonte
# numa fase só). Agora cada um rende até um tanto por fase.
const FONTE_USOS := 5
# Do capítulo 7 em diante o cristal dos monstros comprava o dobro de peças do começo
# do jogo; a renda desce aos poucos até RENDA_MIN no capítulo 16 e, como os preços
# sobem com os capítulos, volta a subir do 30 ao 56.
const RENDA_MIN := 0.72
const RENDA_FIM := 0.90
var renda_resto := 0.0


func renda_monstros() -> float:
	if tipo_partida == "irmaos" and irmao_mapa == "seraphyne":
		return 1.5
	if tipo_partida != "capitulo":
		return 1.0
	if capitulo <= 16:
		return lerpf(1.0, RENDA_MIN, clampf((capitulo - 6) / 10.0, 0.0, 1.0))
	return lerpf(RENDA_MIN, RENDA_FIM, clampf((capitulo - 30) / 26.0, 0.0, 1.0))


const TETO_FASE := {"pedra": 10, "faminto": 15, "dourado": 12}
var rendeu := {}   # de onde -> quanto já rendeu nesta fase


func rende(de: String, v: int, teto: int) -> int:
	var g := clampi(teto - int(rendeu.get(de, 0)), 0, v)
	rendeu[de] = int(rendeu.get(de, 0)) + g
	return g


func fonte_seca(i: int) -> bool:
	return estado == "onda" and rendeu.has("seca%d" % i)


func valor_venda(q: Dictionary) -> int:
	return (ITENS[q["id"]]["custo"] * int(pow(2, q["nv"] - 1))) / 2 * (2 if q.get("lend", false) else 1)


func colocar(i: int, item: Dictionary) -> bool:
	var q = quadros[i]
	if terreno[i] == "maldita":
		aviso("Pedra maldita: não aceita poder")
		return false
	if q == null:
		quadros[i] = item
		return true
	if q["id"] == item["id"] and q["nv"] == item["nv"] and q["nv"] < NIVEL_MAX and not q.get("lend", false):
		q["nv"] += 1
		contar_total("fusoes")
		if q["nv"] >= NIVEL_MAX:
			contar_total("nivel5")
		som("fusao", 0.9 + 0.08 * q["nv"])
		anel(centro_quadro(i), 10, 60, 0.4, OURO)
		aviso("Fundiu! %s nível %d" % [ITENS[q["id"]]["nome"], q["nv"]])
		return true
	return false


func aviso(t: String, dur := 2.5) -> void:
	msg = t
	msg_t = dur


# ------------------------------------------------------------ ondas
func iniciar_onda() -> void:
	if quadros.all(func(q): return q == null):
		aviso("Coloque pelo menos um poder num quadro!")
		return
	if not escolha.is_empty():
		return
	if capitulo == 1 and onda >= 1 and not robo:
		prog["tutorial"] = true   # o tutorial curto acaba na segunda onda
	salvar_partida()
	onda += 1
	rendeu = {}
	estado = "onda"
	som("onda")
	selec = []
	vender = false
	combo = 0
	evoluir_lendarias()
	apagados = {}
	var tipos := tipos_do_capitulo(capitulo)
	equilibrar_fauna(tipos)
	fila = []
	var quantos := mini(46, 4 + onda * 2 + mini(8, (capitulo - 1) / 3))
	if tipo_partida == "irmaos":
		quantos = int(round(quantos * float({"lyra": 1.7, "thornox": 0.55, "erya": 1.15, "mae": 0.82}.get(irmao_mapa, 1.0))))
	for _i in quantos:
		fila.append(tipos.pick_random())
	if tipo_partida == "irmaos" and irmao_mapa == "thornox" and onda == 2:
		fila.insert(mini(2, fila.size()), chefe_do_capitulo())   # o Devorador já aparece no meio do mapa
		aviso("Chefe: %s!" % MONSTROS[chefe_do_capitulo()]["nome"], 3.0)
		fala_irmao("chefe")
		t_spawn = 0.8
		t_onda = 0.0
		gap = maxf(0.5, 1.5 - capitulo * 0.01)
		return
	if tipo_partida == "abismo":
		if robo:
			print("ROBO abismo onda %d · vida %d/%d · bênçãos %d · dano %s" % [onda, int(hp), int(hp_max), bencaos.size(), num_grande(dano_partida)])
		if onda % 5 == 0:
			var ch: String = ["larvamae", "semrosto", "thornox", "coisa", "devorador", "reivazio"][(onda / 5 - 1) % 6]
			fila.insert(3, ch)
			aviso("Onda %d · Chefe: %s!" % [onda, MONSTROS[ch]["nome"]], 3.0)
		else:
			aviso("Abismo · onda %d" % onda, 1.5)
		t_spawn = 0.8
		t_onda = 0.0
		gap = maxf(0.3, 1.2 - onda * 0.03)
		return
	if em_risco:
		if risco_pote > 0:
			prog["pote"] = risco_pote / 2   # fechar o app no meio da onda de risco também
			salvar()
		for _i in 6 + risco_n * 4:
			fila.append(tipos.pick_random())
		if risco_n % 2 == 0:
			fila.insert(4, chefe_do_capitulo())
		aviso("Risco %d: vença e o pote cresce!" % risco_n, 2.5)
		t_spawn = 0.8
		t_onda = 0.0
		gap = 0.4
		return
	if onda > FASES:
		# fase bônus: muitos monstros, rápidos, indo para a torre do centro
		bonus_pendente = false
		fila = []
		for _i in mini(30, 10 + capitulo / 2):
			fila.append(tipos.pick_random())
		torre_max = (200.0 + 40.0 * capitulo) * (1.0 + 0.25 * nivel_obra("vigia"))
		torre_hp = torre_max
		aviso("Fase bônus: os monstros vão atrás da torre!", 3.0)
		t_spawn = 0.8
		t_onda = 0.0
		gap = 0.45
		return
	if onda == FASES:
		var c := chefe_do_capitulo()
		fila.insert(3, c)
		if tipo_partida == "desafio" and regra_desafio()["id"] == "chefe_duplo":
			fila.insert(8, "larvamae" if c != "larvamae" else "semrosto")
		aviso("Chefe: %s!" % MONSTROS[c]["nome"], 3.0)
		fala_irmao("chefe")
	else:
		aviso("Fase %d de %d" % [onda, FASES], 1.5)
	t_spawn = 0.8
	t_onda = 0.0
	gap = maxf(0.35, 1.3 - onda * 0.1 - capitulo * 0.01)


# Nos dois primeiros capítulos de cada mundo, a Larva-Mãe; no terceiro, a
# Sentinela sem Rosto; no último, o Thornox.
func bonus_ativo() -> bool:
	return onda > FASES and estado == "onda" and not em_risco and tipo_partida == "capitulo"


func chefe_do_capitulo() -> String:
	if tipo_partida == "irmaos" and tela == "jogo":
		return irmao_def(irmao_mapa)["chefe"]
	if CHEFE_DO_CAP.has(capitulo):
		return CHEFE_DO_CAP[capitulo]
	var j := (capitulo - 1) % CAPS_POR_MUNDO
	if j == 3:
		return "thornox"
	var w := mundo_de(capitulo)
	if w <= 2:
		return "semrosto" if j == 2 else "larvamae"
	# do mundo 3 em diante os chefes se revezam
	var l := ["larvamae", "semrosto", "coisa"]
	if w >= 6:
		l.append("devorador")
	if w >= 10:
		l.append("reivazio")
	return l[(w * 2 + j) % l.size()]


# Cada mundo tem monstros diferentes, uns bem mais duros que outros. Aqui a vida
# e o dano são acertados para a onda pesar o mesmo em todos os mundos.
const PESO_VIDA := {"larva": 22.0, "esfera": 14.0, "verme": 34.0, "sentinela": 55.0, "raiz": 56.0, "eco": 30.0, "fragmento": 24.0, "soldado": 74.0, "servo": 29.0}
var ajuste_vida := 1.0
var ajuste_dano := 1.0


func equilibrar_fauna(tipos: Array) -> void:
	ajuste_vida = 1.0
	ajuste_dano = 1.0
	if capitulo < 9:
		return   # os primeiros mundos têm os monstros de sempre
	var v := 0.0
	var d := 0.0
	for t in tipos:
		v += PESO_VIDA[t]
		d += float(MONSTROS[t]["dano"])
	ajuste_vida = clampf(30.0 / (v / tipos.size()), 0.55, 1.12)
	ajuste_dano = clampf(6.4 / (d / tipos.size()), 0.75, 1.1)


# Os monstros do capítulo, com repetição para os mais comuns.
func tipos_do_capitulo(cap: int) -> Array:
	if tipo_partida == "irmaos" and tela == "jogo":
		return fauna_irmao(cap)
	var f: Array = FAUNA[clampi(mundo_de(cap) - 1, 0, FAUNA.size() - 1)]
	var pesos := [4, 3, 3, 3]
	var v := []
	for i in f.size():
		if cap >= int(MONSTRO_DESDE[f[i]]):
			for _k in pesos[i]:
				v.append(f[i])
	return v if not v.is_empty() else ["larva"]


var filho_nasce := false   # o monstro que está nascendo veio de um Divisor


# 23/12: com as melhorias no máximo, a vida nem caía de 85% até o capítulo 30 (medido
# com um robô que joga como gente). Nos capítulos do modo normal, os monstros
# acompanham parte da vantagem de quem tem mais melhorias do que o esperado para o
# capítulo. Quem está no esperado, ou abaixo, não sente nada; a Maestria fica de fora
# (vale inteira) e o Pesadelo já é feito para conta forte.
const ACOMPANHA_VIDA := 0.62
const ACOMPANHA_DANO := 0.62


func melhoria_esperada(id: String) -> float:
	for m in MELHORIAS:
		if m["id"] == id:
			return float(m["max"]) * clampf((capitulo - 1) / 34.0, 0.0, 1.0)
	return 0.0


func acompanha() -> Vector2:
	if tipo_partida != "capitulo" or pesadelo_ativo():
		return Vector2.ONE
	# 24/12: com um irmão junto, os monstros sentem uma parte da ajuda (medido com o robô: sem isto, a
	# Lyra na forma 10 deixava a luta sem perigo nenhum)
	var ajuda := 0.0 if irmao_atual().is_empty() else 0.014 * forma_irmao(irmao_atual()["id"])
	var ataque := func(f: float, c: float) -> float: return (1.0 + 0.1 * f) * (1.0 + 0.03 * c)
	var corpo := func(v: float, d: float) -> float: return (150.0 + 20.0 * v) / (1.0 - 0.03 * d)
	var a: float = ataque.call(nivel_melhoria("forca"), nivel_melhoria("critico")) / ataque.call(melhoria_esperada("forca"), melhoria_esperada("critico"))
	var c: float = corpo.call(nivel_melhoria("vida"), nivel_melhoria("defesa")) / corpo.call(melhoria_esperada("vida"), melhoria_esperada("defesa"))
	return Vector2(pow(maxf(1.0, a), ACOMPANHA_VIDA) * (1.0 + ajuda), pow(maxf(1.0, c), ACOMPANHA_DANO) * (1.0 + ajuda * 1.2))


func criar_monstro(tipo: String, p = null) -> void:
	var m: Dictionary = MONSTROS[tipo]
	if p == null and no_mapa("erya"):
		p = sair_da_porta()
	if p == null:
		match randi_range(0, 2):
			0:
				p = Vector2(-40, randf_range(80, LOJA_Y - 40))
			1:
				p = Vector2(LARG + 40, randf_range(80, LOJA_Y - 40))
			_:
				p = Vector2(randf_range(0, LARG), -40)
	var chefe: bool = m.get("chefe", false)
	if chefe:
		som("thornox" if tipo == "thornox" else "chefe")
	prog["vistos"][tipo] = true
	var cresce := 0.10 * (capitulo - 1) - 0.035 * maxi(0, capitulo - 40)   # cresce mais devagar no Livro II
	var esc := (1.0 + cresce) * (pow(1.11, onda - 1) if tipo_partida == "abismo" else 1.0 + 0.12 * (onda - 1))
	var vida: float = m["hp"] * esc
	if chefe:
		vida = 170.0 * (1.0 + 1.3 * cresce) * MULT_CHEFE[tipo]
		if not pesadelo_ativo() and tipo_partida == "capitulo":
			vida *= CHEFE_SUAVE.get(capitulo, 1.0)
		if tipo_partida == "abismo":
			vida *= 1.0 + 0.5 * (onda / 5 - 1)
		elif em_risco:
			vida *= 1.0 + 0.3 * risco_n
	else:
		vida *= ajuste_vida * (0.62 if tipo_partida == "irmaos" and irmao_mapa == "lyra" else 1.0)
	# os mapas dos irmãos abrem cedo: quem acabou de chegar pega leve, e a força cheia vem uns 18 capítulos depois
	var folga := 1.0
	if tipo_partida == "irmaos":
		folga = lerpf(FOLGA_MAPA.get(irmao_mapa, 0.85), 1.0, clampf((capitulo - int(irmao_def(irmao_mapa)["cap"])) / 18.0, 0.0, 1.0))
		vida *= folga
	if chefe and tipo_partida == "irmaos" and irmao_mapa == "thornox" and onda == 2:
		vida *= 0.40   # a primeira vinda do Devorador é só um aviso
	var forte := PESADELO_VIDA if pesadelo_ativo() else 1.0
	vida *= forte * (1.4 if pacto("robustos") else 1.0)
	if tipo_partida == "abismo":
		vida *= ABISMO_VIDA
	if tipo_partida != "abismo":
		# o reforço diminui um pouco do capítulo 20 ao 50 (o meio do Livro II já é o trecho mais duro)
		vida *= lerpf(VIDA_MONSTROS, 2.0, clampf((capitulo - 20) / 30.0, 0.0, 1.0))
	var vel: float = m["vel"] * (1.25 if pacto("velozes") else 1.0)
	if tipo_partida == "desafio" and regra_desafio()["id"] == "pressa":
		vel *= 1.3
	var dano: float = m["dano"] * 0.7 * (1.0 + 0.03 * (capitulo - 1) + 0.05 * (onda if tipo_partida == "abismo" else mini(onda, 12))) * (PESADELO_DANO if pesadelo_ativo() else 1.0) * (1.3 if pacto("furiosos") else 1.0)
	if tipo_partida != "abismo":
		dano *= lerpf(DANO_MONSTROS, 1.0, clampf((capitulo - 20) / 30.0, 0.0, 1.0))
	if not chefe:
		dano *= ajuste_dano
	elif not pesadelo_ativo() and tipo_partida == "capitulo":
		dano *= CHEFE_SUAVE.get(capitulo, 1.0)
	var junto := acompanha()
	vida *= junto.x
	dano *= junto.y * folga
	var premio: int = m["premio"] if not chefe else 10 + capitulo
	# elite: um traço especial, o dobro de vida e de prêmio
	var traco := ""
	if not chefe and not filho_nasce and liberou("elites"):
		var chance := 0.06 + 0.002 * capitulo + (0.25 if pacto("elites") else 0.0)
		if onda_elite or (tipo_partida == "desafio" and regra_desafio()["id"] == "elites") or (tipo_partida == "irmaos" and irmao_mapa == "thornox"):
			chance = 1.0
		if randf() < chance:
			traco = TRACOS.keys().pick_random()
			vida *= 2.0
			premio *= 2
			dano *= 1.2
			if traco == "veloz":
				vel *= 1.6
	if filho_nasce:
		vida *= 0.4
	monstros.append({"tipo": tipo, "pos": p, "hp": vida, "hp_max": vida, "vel": vel, "dano": dano,
		"premio": premio, "t_ataque": 0.0, "traco": traco, "filho": filho_nasce,
		"sangra": 0.0, "sangra_dps": 0.0, "sangra_tick": 0.5, "tonto": 0.0,
		"flash": 0.0, "anim": randf() * 2.0, "chefe": chefe, "t_poder": 4.0})


# ------------------------------------------------------------ poderes
func ativar(i: int, repete := false) -> void:
	brilho[i] = 0.35
	golpe = {}
	var kb := pos_kravenox()
	if not repete:
		# mordida básica: sempre acerta quem está colado nele (evita empate eterno)
		for m in monstros:
			if m["pos"].distance_to(kb) < 60:
				ferir(m, 5.0 + mini(onda, 12))
		match terreno[i]:
			"altar":
				if hp < hp_max:
					hp = minf(hp_max, hp + 3)
					texto_voa(kb + Vector2(0, -40), "+3", VERDE)
			"maldita":
				if rende("pedra", 1, TETO_FASE["pedra"]) > 0:
					essencia += 1
					texto_voa(kb + Vector2(0, -40), "+1", OURO)
	var q = quadros[i]
	if q != null and apagados.has(i):
		texto_voa(centro_quadro(i), "apagado", Color8(170, 130, 230), 14)
		return
	if q == null:
		combo = 0
		return
	if not repete:
		combo += 1
		if not robo and combo > int(prog.get("total", {}).get("combo", 0)):
			contar_total("combo", combo - int(prog.get("total", {}).get("combo", 0)))
		combo_t = 2.5
	var nv: int = q["nv"]
	var lend: bool = q.get("lend", false)
	var sins := sinergias_do(i)
	for nome in sins:
		descobrir("S:" + nome, "Nova combinação: %s!" % nome)
	var mult := (1.0 + 0.8 * (nv - 1)) * mult_dano() * mult_quadro(i) * (repete_forca if repete else 1.0)
	if "Eco" in sins:
		mult *= 1.25
	if "Sangria" in sins or (lend and q["id"] == "garras"):
		golpe["sangra"] = true
	if "Tremor do Abismo" in sins or (lend and q["id"] == "esmagamento"):
		golpe["tonto"] = true
	var k := pos_kravenox()
	match q["id"]:
		"garras":
			som("corte")
			var r := 105.0 + nv * 10 + (50.0 if lend else 0.0)
			var d_g := 17 * mult * (1.6 if lend else 1.0)
			efeitos.append({"t": "garra", "p": k, "r": r, "vida": 0.3})
			for m in monstros:
				var d: Vector2 = m["pos"] - k
				if d.length() < r:
					ferir(m, d_g)
					if not m["chefe"]:
						m["pos"] += d.normalized() * 16   # o golpe empurra
					efeitos.append({"t": "arranhao", "p": m["pos"] + Vector2(0, -12), "vida": 0.28, "a": randf_range(-1.1, -0.6)})
		"espinhos":
			som("corte")
			var n := 24 if lend else 8 + (nv - 1) * 2
			efeitos.append({"t": "espinheiro", "p": k + Vector2(0, -4), "vida": 0.34, "max": 0.34})
			for j in n:
				var a := float(j) / n * TAU
				tiros.append({"tipo": "espinho", "p": k + Vector2.from_angle(a) * 14.0, "v": Vector2.from_angle(a) * 330, "dano": 9 * mult, "fura": 2 if lend else 0,
					"vida": 1.0, "cor": Color8(30, 30, 40), "r": 5.0, "acertos": [], "golpe": golpe.duplicate()})
			if lend:
				escudo = minf(80.0, escudo + 6)
		"raio":
			som("raio")
			var alvos := monstros.duplicate()
			alvos.sort_custom(func(x, y): return x["pos"].distance_to(k) < y["pos"].distance_to(k))
			var de := k
			var n_alvos := 12 if lend else 2 + nv + (3 if "Fenda Elétrica" in sins else 0)
			var pegou := 0
			for m in alvos.slice(0, n_alvos):
				efeitos.append({"t": "raio", "a": de, "b": m["pos"], "vida": 0.2})
				ferir(m, 15 * mult)
				de = m["pos"]
				pegou += 1
			if lend and pegou > 0:
				hp = minf(hp_max, hp + pegou)
			if "Raio Faminto" in sins and pegou > 0:
				var come := rende("faminto", mini(3, pegou), TETO_FASE["faminto"])
				if come > 0:
					essencia += come
					texto_voa(k + Vector2(0, -44), "+%d" % come, OURO)
		"esmagamento":
			som("esmagamento")
			var r := 900.0 if lend else 150.0 + nv * 12
			esmagar_chao(k + Vector2(0, 18), minf(r, 420.0))
			tremer(0.35 if lend else 0.2, 30)
			for m in monstros:
				if m["pos"].distance_to(k) < r:
					ferir(m, 16 * mult * (1.4 if lend else 1.0))
		"rasgo":
			som("corte")
			var alvo = mais_perto(k)
			var a: float = (alvo["pos"] - k).angle() if alvo != null else randf() * TAU
			var desvios := [0.0]
			if lend:
				desvios = [-0.5, -0.25, 0.0, 0.25, 0.5]
			elif nv >= 5:
				desvios = [-0.3, 0.0, 0.3]
			elif nv >= 3:
				desvios = [-0.2, 0.2]
			var d_r := 24 * mult * (1.5 if lend else 1.0) * (1.2 if "Fenda Elétrica" in sins else 1.0)
			for d in desvios:
				tiros.append({"tipo": "rasgo", "p": k, "v": Vector2.from_angle(a + d) * 480, "dano": d_r, "fura": 99,
					"vida": 1.4, "cor": Color8(220, 30, 90), "r": 12.0 if "Fenda Elétrica" in sins else 9.0, "acertos": [], "golpe": golpe.duplicate()})
		"cristal":
			var cura := 4 + 3 * nv
			if hp < hp_max:
				som("cura")
			hp = minf(hp_max, hp + cura)
			texto_voa(k + Vector2(0, -40), "+%d" % cura, Color8(90, 220, 160))
			anel(k, 10, 50, 0.3, Color8(90, 220, 160))
			if "Cristal Blindado" in sins:
				escudo = minf(20.0 + 20.0 * nv, escudo + cura)
		"passo":
			# salto: pula 2 quadros por nível sem ativar os do meio
			k_salto = float(mini(2 * nv, ROTA.size() - 1))
			k_bote = "Bote" in sins
			texto_voa(k + Vector2(0, -44), "+%d quadros" % int(k_salto), VERDE)
			anel(k + Vector2(0, 18), 10, 40, 0.25, VERDE)
		"corrida":
			k_mult = 2.0 * nv
			k_rapido = 2.0 * nv
			k_rastro = "Rastro de Espinhos" in sins
			texto_voa(k + Vector2(0, -44), "%dx" % int(k_mult), Color8(255, 170, 90))
			anel(k + Vector2(0, 18), 10, 44, 0.25, Color8(255, 150, 60))
		"escudo":
			var teto := 20.0 + 20.0 * nv
			if escudo < teto:
				som("escudo")
				var ganho := minf(4.0 + 4.0 * nv, teto - escudo)
				escudo += ganho
				texto_voa(k + Vector2(0, -44), "+%d escudo" % int(ganho), AZUL)
				anel(k, 20, 46, 0.3, AZUL)
				if "Cristal Blindado" in sins:
					hp = minf(hp_max, hp + ganho / 2)
		"fonte":
			var e := nv * (2 if "Raio Faminto" in sins else 1) + (nv + 4 if lend else 0)
			var veio := rende("fonte%d" % i, e, e * FONTE_USOS)
			if veio > 0:
				som("fonte")
				essencia += veio
				texto_voa(k + Vector2(0, -40), "+%d" % veio, OURO)
				if int(rendeu["fonte%d" % i]) >= e * FONTE_USOS:
					rendeu["seca%d" % i] = 1
					texto_voa(centro_quadro(i) + Vector2(0, 8), "secou", Color8(190, 180, 205), 13)
			if lend:
				hp = minf(hp_max, hp + 8)
	golpe = {}
	anel(centro_quadro(i), 20, 50, 0.25, OURO if lend else ITENS[q["id"]]["cor"])


func anel(p: Vector2, r0: float, r1: float, vida: float, cor: Color) -> void:
	efeitos.append({"t": "anel", "p": p, "r0": r0, "r1": r1, "vida": vida, "max": vida, "cor": cor})


# Cada monstro tem um número; o tiro guarda os números de quem já acertou.
var num_monstro := 0


func ja_acertou(t: Dictionary, m: Dictionary) -> bool:
	if not m.has("n"):
		num_monstro += 1
		m["n"] = num_monstro
	return (t["acertos"] as Array).has(m["n"])


func mais_perto(p: Vector2):
	var melhor = null
	var md := INF
	for m in monstros:
		var d: float = m["pos"].distance_to(p)
		if d < md:
			md = d
			melhor = m
	return melhor


func texto_voa(p: Vector2, t: String, cor: Color, tam := 18) -> void:
	textos.append({"p": p, "txt": t, "cor": cor, "vida": 0.8, "tam": tam})


# ============================================================ poderes dos monstros e chefes novos (22/12)
var apagados := {}   # quadros que o Rei do Vazio apagou: índice -> segundos


func curar_em_volta(r: Dictionary) -> void:
	var curou := false
	for m in monstros:
		if is_same(m, r) or m["hp"] <= 0 or m["hp"] >= m["hp_max"]:
			continue
		if m["pos"].distance_to(r["pos"]) < 120:
			if tempo - float(m.get("curado", -9.0)) < 1.7:
				continue   # duas raízes juntas não curam em dobro
			m["curado"] = tempo
			m["hp"] = minf(m["hp_max"], m["hp"] + m["hp_max"] * (0.01 if m["chefe"] else (0.035 if tipo_partida == "abismo" else 0.08)))
			curou = true
	if curou:
		anel(r["pos"], 14, 120, 0.6, Color8(140, 240, 110))


func poder_do_chefe(m: Dictionary) -> void:
	match m["tipo"]:
		"coisa":
			m["carga"] = 1.1   # acende e depois solta a onda
			som("chefe")
		"devorador":
			m["mergulho"] = 0.8
			som("thornox")
		"reivazio":
			var cheios := []
			for i in quadros.size():
				if quadros[i] != null and not apagados.has(i):
					cheios.append(i)
			if cheios.size() > 1:
				var i: int = cheios.pick_random()
				apagados[i] = 4.5
				anel(centro_quadro(i), 60, 10, 0.5, Color8(120, 60, 220))
				som("raio")
			criar_monstro("eco", m["pos"] + Vector2(randf_range(-50, 50), randf_range(-30, 50)))
		"caos":
			# "Nada permanecia igual": dois poderes trocam de lugar até o fim da onda
			var cheios := []
			for i in quadros.size():
				if quadros[i] != null and not apagados.has(i):
					cheios.append(i)
			cheios.shuffle()
			if cheios.size() > 1:
				# de preferência dois poderes diferentes: trocar iguais não se nota
				var par: int = cheios[1]
				for i in cheios.slice(1):
					if quadros[i]["id"] != quadros[cheios[0]]["id"]:
						par = i
						break
				trocar_quadros(cheios[0], par)
				trocas_caos.append([cheios[0], par])
				som("raio")
			criar_monstro("fragmento", m["pos"] + Vector2(randf_range(-50, 50), randf_range(-30, 50)))
		"primeiro":
			# "Cada golpe o tornava mais forte"
			m["raiva"] = int(m.get("raiva", 0)) + 1
			if m["raiva"] <= 6:
				m["vel"] *= 1.06
				m["dano"] *= 1.05
			anel(m["pos"], 130, 18, 0.6, Color8(255, 50, 80))
			som("chefe")
			criar_monstro("eco", m["pos"] + Vector2(randf_range(-50, 50), randf_range(-30, 50)))
		_:
			for _i in 2:
				criar_monstro(FILHOTES[m["tipo"]], m["pos"] + Vector2(randf_range(-40, 40), randf_range(-40, 40)))


func mover_poder_do_chefe(m: Dictionary, k: Vector2, dt: float) -> void:
	if float(m.get("carga", 0.0)) > 0:
		m["carga"] -= dt
		if m["carga"] <= 0:
			anel(m["pos"], 20, 190, 0.45, Color8(255, 140, 60))
			anel(m["pos"], 10, 150, 0.35, Color8(255, 220, 150))
			tremer(0.5, 90)
			som("esmagamento")
			if m["pos"].distance_to(k) < 185 and not bonus_ativo():
				chefe_acerta(m, 0.8)
	if float(m.get("mergulho", 0.0)) > 0:
		m["mergulho"] -= dt
		var alvo := CENTRO if bonus_ativo() else k
		var d: Vector2 = alvo - m["pos"]
		if d.length() > 46:
			m["pos"] += d.normalized() * minf(d.length(), 420.0 * dt)
		else:
			m["mergulho"] = 0.0
			tremer(0.35, 60)
			if not bonus_ativo():
				chefe_acerta(m, 0.9)


func chefe_acerta(m: Dictionary, f: float) -> void:
	var dano: float = m["dano"] * f * mult_dano_recebido()
	var tira := minf(escudo, dano)
	escudo -= tira
	hp -= dano - tira
	k_flash = 0.2
	som("dano")
	texto_voa(k_vis + Vector2(0, -50), "-%d" % int(dano), AZUL if dano <= tira else VERMELHO)


func ferir(m: Dictionary, dano: float, critico_ok := true) -> void:
	if m["hp"] <= 0:
		return
	dano *= 1.0 + 0.02 * nivel_caca(m["tipo"])
	if m["traco"] == "blindado":
		dano *= 0.6
	match m["tipo"]:
		"soldado":
			# pele de pedra: cada golpe perde uma parte fixa (golpe fraco quase não entra)
			var casca := 3.5 * (1.0 + 0.08 * (capitulo - 1)) if tipo_partida != "especial" else dano_base_esp() * 0.2
			dano = maxf(dano * 0.45, dano - casca)
		"servo":
			if critico_ok:
				m["esquiva"] = (int(m.get("esquiva", 0)) + 1) % 3
				if m["esquiva"] == 0:
					texto_voa(m["pos"] + Vector2(0, -34), "desviou", Color8(170, 220, 255), 13)
					m["pos"] += Vector2(randf_range(-26, 26), randf_range(-14, 14))
					return
		"fragmento":
			m["vel"] = minf(m["vel"] * 1.15, MONSTROS["fragmento"]["vel"] * 2.2)
	var critico := critico_ok and randf() < chance_critico()
	if critico:
		dano *= 2.0
	m["hp"] -= dano
	if tipo_partida == "abismo":
		dano_partida += dano
		dano_evento += dano
	# inteiro no primeiro golpe; em golpes seguidos só clareia (na multidão os monstros viravam manchas brancas)
	m["flash"] = 0.1 if tempo - float(m.get("t_golpe", -9.0)) > 0.3 else maxf(m["flash"], 0.045)
	m["t_golpe"] = tempo
	if golpe.has("sangra"):
		m["sangra"] = 3.0
		m["sangra_dps"] = maxf(m["sangra_dps"], dano * 0.3)
	if golpe.has("tonto"):
		m["tonto"] = 0.3 if m["chefe"] else 1.0
	if critico:
		texto_voa(m["pos"] + Vector2(randf_range(-8, 8), -38), "%d!" % int(dano), OURO, 27)
	elif critico_ok:
		texto_voa(m["pos"] + Vector2(randf_range(-8, 8), -30), str(int(dano)), BRANCO)
	else:
		texto_voa(m["pos"] + Vector2(randf_range(-8, 8), -30), str(int(dano)), Color8(255, 90, 90), 14)
	if m["hp"] <= 0 and m["tipo"] == "primeiro" and not m.get("voltou", false):
		# "a vontade de nunca morrer": na primeira vez, ele se levanta
		m["voltou"] = true
		m["hp"] = m["hp_max"] * 0.35
		m["sangra"] = 0.0
		m["tonto"] = 0.0
		m["vel"] *= 1.2
		for j in 3:
			anel(m["pos"], 20, 120 + j * 60, 0.6 + j * 0.15, Color8(255, 50, 80))
		aviso("Ele se recusa a morrer!", 2.5)
		som("chefe")
		tremer(0.8, 160)
		lento_t = 0.4
		return
	if m["hp"] <= 0:
		contar_total("mortes")
		if not robo:
			var ab: Dictionary = prog.get("abates", {})
			ab[m["tipo"]] = int(ab.get(m["tipo"], 0)) + 1
			prog["abates"] = ab
		if m["chefe"]:
			som("estouro")
			contar_total("chefes")
			soma_irmao(str(irmao_atual().get("id", "")), "c")
			tremer(1.0, 220)
			lento_t = 0.7
		som("acerto")
		mortes += 1
		if m.get("extra", false) and esp.has("mortes_base"):
			esp["mortes_base"] = int(esp["mortes_base"]) + 1
		contar_missao("mortes")
		var premio: int = (m["premio"] + nb("ganancia")) * int(pow(2, nb("avareza")))
		renda_resto += premio * renda_monstros()
		var paga := int(renda_resto + 0.001)
		renda_resto -= paga
		essencia += paga
		if liberou("furia"):
			furia = minf(100.0, furia + (25.0 if m["chefe"] else (6.0 if m["traco"] != "" else 3.0)))
		if nb("vampiro") > 0:
			hp = minf(hp_max, hp + 2 * nb("vampiro"))
		if (m["tipo"] == "eco" or (no_mapa("mae") and not m["chefe"])) and not m["filho"] and m["traco"] != "divisor":
			pendentes.append([m["tipo"], m["pos"]])   # o Eco volta uma vez, mais fraco; no Entre, todos voltam
			anel(m["pos"], 6, 46, 0.5, Color8(150, 120, 220))
		if m["traco"] == "divisor" and not m["filho"]:
			for _i in 2:
				pendentes.append([m["tipo"], m["pos"] + Vector2(randf_range(-24, 24), randf_range(-24, 24))])
		for _i in (40 if m["chefe"] else 10):
			efeitos.append({"t": "part", "p": m["pos"], "v": Vector2.from_angle(randf() * TAU) * randf_range(40, 160), "vida": 0.6})
		if premio > 0:
			texto_voa(m["pos"] + Vector2(0, -10), "+%d" % premio, OURO)


# ------------------------------------------------------------ laço
func _process(delta: float) -> void:
	if robo:
		for _i in 300:
			if not passo_robo():
				return
			atualizar(1.0 / 60.0)
		return
	t_tela += minf(delta, 0.1) if tela == "abertura" else delta   # o 1º quadro demora: a barra não pula
	if js_musica != null and quadros_vivos < 3:
		quadros_vivos += 1
		if quadros_vivos == 3:
			JavaScriptBridge.eval("window.kxPronto&&window.kxPronto()")
	adiantar_artes()
	atualizar_duelo(delta)
	if tela == "duelo":
		atualizar_sala(delta)
	if (tela == "jogo" or tela == "especial") and pausado:
		tempo += delta
	elif tela == "jogo" or tela == "especial":
		if tela == "jogo":
			# acelerado (2× ou 4×): vários passos pequenos, para os tiros não atravessarem os monstros
			for _i in vel_jogo:
				atualizar(minf(delta, 0.05))
		else:
			atualizar_esp(minf(delta, 0.05))
		tremor = maxf(0.0, tremor - delta * 2.5)
	elif tela == "cine":
		tempo += delta
		tremor = maxf(0.0, tremor - delta * 2.5)
		atualizar_cine(delta)
	else:
		tremor = 0.0
		tempo += delta
	if not pagina.is_empty():
		pagina["t"] = float(pagina["t"]) + delta
	if not cena.is_empty():
		andar_cena(minf(delta, 0.05))
	position = pos_tela + (Vector2(randf_range(-1, 1), randf_range(-1, 1)) * tremor * 7.0 if tremor > 0 else Vector2.ZERO)
	atualizar_enfeites(delta)
	if popup.is_empty() and not fila_avisos.is_empty() and pagina.is_empty() and cena.is_empty() and not janela_aberta:
		popup = fila_avisos.pop_front()
	# 22/12: nos menus parados, 30 quadros por segundo (gasta metade da bateria)
	t_parado += delta
	var vivo := tela in ["jogo", "especial", "abertura", "cine"] or not cena.is_empty() or t_parado < 2.5 or t_tela < 1.0 or not voos.is_empty()
	Engine.max_fps = 60 if vivo else 30
	tocar_musica(musica_certa())
	queue_redraw()


# ------------------------------------------------------------ tela inteira (22/12)
# O jogo é desenhado em 480 de largura. A altura (ALT) acompanha o celular, de
# 820 a 1060; em telas largas o jogo fica no meio e o cenário preenche os lados.
# As áreas do entalhe e da barrinha do iPhone ficam livres de botões.
var pos_tela := Vector2.ZERO
var margens := Vector2.ZERO      # em cima e embaixo, em pontos do jogo
var t_parado := 0.0
var dedo := Vector2(-999, -999)  # onde o dedo está (para o botão afundar)
var dedo_t := 9.0
var dedo_baixo := false
var voos := []                   # fragmentos voando até o contador
var frag_vis := -1.0             # número que aparece no contador (sobe contando)
var hp_vis := 0.0                # a parte clara da barra: a vida que acabou de sair


func ler_margens(v: Vector2) -> Vector2:
	if OS.has_feature("web"):
		var t = JavaScriptBridge.eval("""(function(){try{var d=document.createElement('div');d.style.cssText='position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';document.body.appendChild(d);var s=getComputedStyle(d);var r=parseFloat(s.paddingTop||0)+'|'+parseFloat(s.paddingBottom||0)+'|'+window.innerHeight;d.remove();return r}catch(e){return ''}})()""")
		var p := str(t).split("|") if t != null else PackedStringArray()
		if p.size() == 3 and float(p[2]) > 0:
			var k := v.y / float(p[2])
			return Vector2(float(p[0]) * k, float(p[1]) * k * 0.6)
		return Vector2.ZERO
	if OS.has_feature("mobile"):
		var s := DisplayServer.get_display_safe_area()
		var w := DisplayServer.window_get_size()
		if s.size.y > 0 and w.y > 0 and w.y > w.x:
			var k := v.y / w.y
			return Vector2(maxf(0, s.position.y) * k, maxf(0, w.y - s.end.y) * k * 0.6)
	return Vector2.ZERO


func ajustar_tela() -> void:
	var v := get_viewport_rect().size
	if v.x < 10 or v.y < 10:
		return
	margens = ler_margens(v)
	var livre := v.y - margens.x - margens.y
	var e := minf(1.0, livre / ALT_BASE)
	var alt := floorf(clampf(livre / e, ALT_BASE, 1060.0))
	scale = Vector2(e, e)
	pos_tela = Vector2((v.x - LARG * e) / 2.0, margens.x + maxf(0.0, (livre - alt * e) / 2.0)).round()
	position = pos_tela
	TELA = Rect2(-pos_tela / e, v / e)
	if absf(alt - ALT) > 0.5:
		medidas(alt)


func medidas(alt: float) -> void:
	ALT = alt
	LOJA_Y = ALT - 220.0
	var sobra := ALT - ALT_BASE
	SALA = Rect2(24, 192, 432, 780.0 - FIADA * ceilf((240.0 - sobra) / FIADA - 0.001))
	QUARTO = Rect2(54, 286 + sobra * 0.42, 372, 318)
	PORTA_C = Vector2(240, QUARTO.position.y)
	REF_SLOTS = []
	for l in 2:
		for c in 3:
			REF_SLOTS.append(Vector2(120 + c * 120, QUARTO.position.y + 84 + l * 98))
	cache_botoes = {}
	cache_menu = {}
	for t in rol:
		rol[t] = 0.0
	if tela == "jogo":
		montar_caminho()
	elif tela == "especial" and str(esp.get("id", "")) == "cacada" and int(esp.get("sala", 0)) > 0:
		mobiliar_sala()   # a tela mudou de tamanho no meio da Caçada: as colunas e as estacas vão junto com o chão


# Coisas só de enfeite que andam em qualquer tela.
func atualizar_enfeites(dt: float) -> void:
	dedo_t += dt
	for i in outros:
		outros[i]["t"] += dt
	escolha_t = 0.0 if escolha.is_empty() else escolha_t + dt
	if tela == "especial" and str(esp.get("fim", "")) != "":
		esp["t_fim"] = float(esp.get("t_fim", 0.0)) + dt
	if estado != "derrota" and estado != "vitoria":
		t_fim = 0.0
	hp_vis = hp if hp_vis < hp else move_toward(hp_vis, hp, hp_max * 0.6 * dt)
	if not dedo_baixo and absf(rol_vel) > 12.0 and tela != "jogo" and tela != "especial":
		rol_por(rol_ver() + rol_vel * dt)
		rol_vel *= pow(0.035, dt)
		t_parado = 0.0
	var alvo := float(prog.get("fragmentos", 0))
	if frag_vis < 0:
		frag_vis = alvo
	for x in voos:
		x["t"] += dt
	var antes := voos.size()
	voos = voos.filter(func(x): return x["t"] < x["d"])
	if voos.size() < antes:
		som("gema")
	if not compra.is_empty():
		compra["t"] = float(compra["t"]) + dt
		t_parado = 0.0
		if compra["t"] > 0.9:
			compra = {}
	if voos.is_empty() and not popup.has("valor"):
		frag_vis = move_toward(frag_vis, alvo, maxf(4.0, absf(alvo - frag_vis) * 6.0) * dt * 2.0)


# Um aviso de prêmio nunca passa por cima de outro (26/12: o evento da semana apagava o "Nova forma" que chegava junto).
func avisar(p: Dictionary) -> void:
	if popup.is_empty() and fila_avisos.is_empty():
		popup = p
	else:
		fila_avisos.append(p)


# Fecha a janela; se ela dava fragmentos, eles voam até o contador lá em cima.
func fechar_popup() -> void:
	var n := int(popup.get("valor", 0))
	popup = {}
	if n > 0 and tela != "jogo" and tela != "especial":
		voar_fragmentos(Vector2(LARG / 2 - 30, ALT / 2 - 20), n)
	elif tela == "inicio":
		if not robo and convidar_historia():
			return   # logo depois do aviso de novidades
		talvez_pedir_conta()
		talvez_sugerir_instalar()


func voar_fragmentos(de: Vector2, n: int) -> void:
	for k in clampi(n, 3, 12):
		voos.append({"a": de + Vector2(randf_range(-50, 50), randf_range(-24, 24)), "m": Vector2(randf_range(40, 440), randf_range(160, 420)), "t": -0.05 * k, "d": 0.75})


func desenhar_voos() -> void:
	var z := Vector2(LARG - 84, 34)
	for x in voos:
		if x["t"] < 0:
			continue
		var f: float = x["t"] / x["d"]
		f = f * f * (3 - 2 * f)
		var p: Vector2 = (x["a"] as Vector2).lerp(x["m"], f).lerp((x["m"] as Vector2).lerp(z, f), f)
		cristal(p, 10.0 - 3.0 * f, VERMELHO)


var k_bote := false     # Bote: o quadro onde o salto cai dispara duas vezes
var k_rastro := false   # Rastro de Espinhos: correndo, cada casa solta espinhos


func andar_no_anel(dt: float) -> void:
	if k_salto > 0:
		# no salto ele corre bem rápido e só o quadro onde cai dispara
		var antes_s := pos_kravenox().x
		var d := minf(k_salto, k_vel * 7.0 * dt)
		if k_pos + d >= ROTA.size():
			volta_completa()
		k_pos = fmod(k_pos + d, float(ROTA.size()))
		k_salto -= d
		k_anim += dt * k_vel * 14
		var depois_s := pos_kravenox().x
		if absf(depois_s - antes_s) > 0.01:
			k_dir = 1 if depois_s > antes_s else -1
		if k_salto <= 0.001:
			k_salto = 0.0
			var cai_r := int(k_pos + 0.5) % ROTA.size()
			k_ultimo = cai_r
			var cai: int = ROTA[cai_r]
			anel(centro_quadro(cai), 10, 50, 0.3, VERDE)
			ativar(cai)
			dobrar_poder(cai)
			if k_bote:
				k_bote = false
				ativar(cai, true)
		k_vis = pos_kravenox()
		k_andando = true
		return
	# corrida: 2x por 2 casas no nível 1, 4x por 4 casas no nível 2...
	var vel := k_vel * (k_mult if k_rapido > 0 else 1.0)
	if k_rapido > 0:
		k_rapido -= vel * dt
		if k_rapido <= 0:
			k_rapido = 0.0
			k_mult = 1.0
			k_rastro = false
	var antes := pos_kravenox().x
	if k_pos + vel * dt >= ROTA.size():
		volta_completa()
	k_pos = fmod(k_pos + vel * dt, float(ROTA.size()))
	k_anim += dt * vel * 6
	var depois := pos_kravenox().x
	if absf(depois - antes) > 0.01:
		k_dir = 1 if depois > antes else -1
	var atual := int(k_pos + 0.5) % ROTA.size()   # a posição da rota em que ele está pisando
	if atual != k_ultimo:
		k_ultimo = atual
		ativar(ROTA[atual])
		dobrar_poder(ROTA[atual])
		if k_rastro and k_rapido > 0:
			for j in 4:
				tiros.append({"tipo": "espinho", "p": pos_kravenox(), "v": Vector2.from_angle(j * TAU / 4 + PI / 4) * 300, "dano": 9 * mult_dano(),
					"fura": 0, "vida": 0.8, "cor": Color8(30, 30, 40), "r": 5.0, "acertos": [], "golpe": {}})

	k_vis = pos_kravenox()
	k_andando = true


func atualizar(dt: float) -> void:
	if lento_t > 0:
		lento_t -= dt
		dt *= 0.3   # câmera lenta (chefe espantado, Fúria)
	if fim_onda_t > 0:
		fim_onda_t -= dt
		if fim_onda_t > 0.45:
			dt *= 0.4   # câmera lenta: dá para ver o último monstro morrer
	tempo += dt
	if skin_ganha_t <= 0.0 and fx_furia.is_empty():
		msg_t -= dt   # com a janela da skin nova ou a faixa da Fúria na frente, o aviso espera a vez
	for i in ANEL.size():
		brilho[i] = maxf(0.0, brilho[i] - dt)
	var vivos := []
	for e in efeitos:
		e["vida"] -= dt
		if e["t"] == "part":
			e["p"] += e["v"] * dt
		elif e["t"] == "pedra":
			mover_pedra(e, dt)
		if e["vida"] > 0:
			vivos.append(e)
	efeitos = vivos
	for t in textos:
		t["p"].y -= 40 * dt
		t["vida"] -= dt
	textos = textos.filter(func(t): return t["vida"] > 0)
	# Fora do anel ele anda a pé, no passo normal: para o meio quando a onda
	# acaba e de volta ao seu quadro quando a próxima começa.
	mover_irmao(dt)
	k_flash = maxf(0.0, k_flash - dt)
	combo_t -= dt
	if combo_t <= 0:
		combo = 0
	escudo_flash = maxf(0.0, escudo_flash - dt)
	torre_flash = maxf(0.0, torre_flash - dt)
	if k_no_anel and estado != "onda":
		# a onda acabou: termina o passo até o próximo quadro, sem virar no meio
		var antes := k_vis.x
		var alvo_k := floorf(k_pos) + 1.0
		k_pos += k_vel * 0.8 * dt
		k_anim += dt * k_vel * 6
		if k_pos >= alvo_k:
			k_pos = fmod(alvo_k, float(ROTA.size()))
			k_no_anel = false
			k_pausa = 0.35
		k_vis = pos_kravenox()
		k_andando = true
		if absf(k_vis.x - antes) > 0.01:
			k_dir = 1 if k_vis.x > antes else -1
	elif k_pausa > 0 and estado != "onda":
		k_pausa -= dt
		k_andando = false
	elif not (estado == "onda" and k_no_anel):
		var alvo := pos_kravenox() if estado == "onda" else CENTRO + Vector2(0, -18)
		var d := alvo - k_vis
		# desacelera nos últimos passos, para chegar sem tranco
		var passo_px := k_vel * PASSO_GRADE * dt * clampf(d.length() / 45.0, 0.35, 1.0)
		k_andando = d.length() > 0.5
		if d.length() <= passo_px:
			k_vis = alvo
			k_andando = false
			if estado == "onda":
				k_no_anel = true
				k_ultimo = int(k_pos + 0.5) % ROTA.size()
		else:
			k_vis += d.normalized() * passo_px
			k_anim += dt * k_vel * 6
			if absf(d.x) > 1:
				k_dir = 1 if d.x > 0 else -1
	if estado != "onda":
		for t in tiros:
			t["p"] += t["v"] * dt
			t["vida"] -= dt
		tiros = tiros.filter(func(t): return t["vida"] > 0)
		if salvar_logo > 0:
			salvar_logo -= dt
			if salvar_logo <= 0 and not k_andando:
				salvar_logo = -1.0
				salvar_partida()
			elif salvar_logo <= 0:
				salvar_logo = 0.1
		return

	# o Kravenox anda sem parar (depois de chegar ao anel)
	if k_no_anel:
		andar_no_anel(dt)

	if not fila.is_empty():
		t_spawn -= dt
		if t_spawn <= 0:
			criar_monstro(fila.pop_front())
			t_spawn = gap * randf_range(0.6, 1.3)

	t_onda += dt
	var pressa := 1.0 + maxf(0.0, t_onda - 20.0) * 0.05
	var k := k_vis
	var novos := []
	for m in monstros:
		m["anim"] += dt
		m["flash"] -= dt
		if m["sangra"] > 0:
			m["sangra"] -= dt
			m["sangra_tick"] -= dt
			if m["sangra_tick"] <= 0:
				m["sangra_tick"] = 0.5
				ferir(m, m["sangra_dps"] * 0.5, false)
		if m["tonto"] > 0:
			m["tonto"] -= dt
			continue
		var alvo_m: Vector2 = CENTRO + Vector2(0, -10) if bonus_ativo() else k
		var para: Vector2 = alvo_m - m["pos"]
		var alcance := 70.0 if m["chefe"] else (44.0 if bonus_ativo() else 34.0)
		if float(m.get("carga", 0.0)) > 0 or float(m.get("mergulho", 0.0)) > 0:
			pass   # chefe preparando ou soltando o poder: ver mover_poder_do_chefe()
		elif para.length() > alcance:
			m["pos"] += para.normalized() * m["vel"] * pressa * dt
		else:
			m["t_ataque"] -= dt
			if m["t_ataque"] <= 0:
				m["t_ataque"] = 1.0
				if bonus_ativo():
					torre_hp -= m["dano"]
					torre_flash = 0.15
					som("esmagamento")
					texto_voa(CENTRO + Vector2(0, -70), "-%d" % int(m["dano"]), VERMELHO)
				else:
					var dano: float = m["dano"] * mult_dano_recebido()
					if m["traco"] == "vampiro":
						m["hp"] = minf(m["hp_max"], m["hp"] + dano * 0.5)
					if nb("espelho") > 0:
						ferir(m, dano * 0.4 * nb("espelho"), false)
					if devolve_irmao() > 0:
						ferir(m, dano * devolve_irmao(), false)
					if liberou("furia"):
						furia = minf(100.0, furia + 1.5)
					if dano >= 15:
						tremer(0.25, 40)
					if escudo > 0:
						var tira := minf(escudo, dano)
						escudo -= tira
						dano -= tira
						escudo_flash = 0.2
					hp -= dano
					som("dano")
					k_flash = 0.15
					texto_voa(k + Vector2(0, -50), "-%d" % int(m["dano"]), AZUL if dano <= 0 else VERMELHO)
		if m["tipo"] == "raiz":
			m["t_poder"] -= dt
			if m["t_poder"] <= 0:
				m["t_poder"] = 1.8
				curar_em_volta(m)
		if m["chefe"]:
			mover_poder_do_chefe(m, k, dt)
			m["t_poder"] -= dt
			if m["t_poder"] <= 0:
				m["t_poder"] = 5.0
				novos.append(m)
	for m in novos:
		poder_do_chefe(m)
	for i in apagados.keys():
		apagados[i] -= dt
		if apagados[i] <= 0:
			apagados.erase(i)

	for t in tiros:
		t["p"] += t["v"] * dt
		t["vida"] -= dt
		for m in monstros:
			if m["hp"] <= 0 or ja_acertou(t, m):
				continue
			var raio := 50.0 if m["chefe"] else 18.0
			if m["pos"].distance_to(t["p"]) < raio + t["r"]:
				golpe = t.get("golpe", {})
				ferir(m, t["dano"])
				golpe = {}
				t["acertos"].append(m["n"])
				if t["fura"] <= 0:
					t["vida"] = 0.0
					break
				t["fura"] -= 1
	tiros = tiros.filter(func(t): return t["vida"] > 0)
	monstros = monstros.filter(func(m): return m["hp"] > 0)
	for pn in pendentes:
		filho_nasce = true
		criar_monstro(pn[0], pn[1])
		filho_nasce = false
	pendentes.clear()
	atualizar_eco(dt)
	atualizar_irmao(dt)

	if hp <= 0:
		irmao_segura()
	if hp <= 0 and em_risco:
		# caiu arriscando: o capítulo já estava vencido, fica com metade do pote
		hp = 0.0
		var metade := risco_pote / 2
		prog["fragmentos"] = int(prog["fragmentos"]) + metade
		premio_fim += metade
		risco_pote = 0
		prog.erase("pote")
		bonus_res = "risco_caiu"
		monstros.clear()
		fila.clear()
		tiros.clear()
		estado = "vitoria"
		salvar()
	elif hp <= 0:
		hp = 0.0
		estado = "derrota"
		fim_capitulo(false)
		limpar_partida()
	elif bonus_ativo() and torre_hp <= 0:
		# a torre caiu: acaba o bônus, o capítulo já estava vencido
		torre_hp = 0.0
		bonus_res = "caiu"
		monstros.clear()
		fila.clear()
		tiros.clear()
		estado = "vitoria"
		limpar_partida()
	elif fila.is_empty() and monstros.is_empty():
		desfazer_caos()
		# o último monstro morreu: a onda acaba e o progresso é gravado NA HORA (se o
		# Safari recarregar logo depois, nada se perde); a câmera lenta é só visual
		fim_onda_t = 0.9
		efeitos.append({"t": "anel", "p": k_vis, "r0": 20, "r1": 160, "vida": 0.6, "max": 0.6, "cor": OURO})
		if em_risco:
			risco_pote += (3 + mundo_de(capitulo)) * risco_n * (2 if pesadelo_ativo() else 1)
			bonus_res = "risco"
			estado = "vitoria"
			prog["pote"] = risco_pote   # se o app fechar agora, o pote entra na próxima abertura
			salvar()
		elif bonus_ativo():
			bonus_res = "ok"
			bau_de_fase()
			if not prog.has("bonus"):
				prog["bonus"] = {}
			if modo != "pesadelo":
				prog["bonus"][str(capitulo)] = true
			ganhar_estrela(4)
			premio_bonus = int(round((2 + mundo_de(capitulo)) * (2 if pesadelo_ativo() else 1) * mult_pacto()))
			contar_missao("bonus")
			contar_total("bonus")
			premio_fim += premio_bonus
			prog["fragmentos"] = int(prog["fragmentos"]) + premio_bonus
			estado = "vitoria"
			limpar_partida()
		elif tipo_partida in ["desafio", "irmaos"] and onda >= FASES:
			fim_capitulo(true)
			estado = "vitoria"
			limpar_partida()
		elif tipo_partida == "capitulo" and onda >= FASES:
			fim_capitulo(true)
			bonus_pendente = true
			estado = "loja"
			descanso_entre_ondas()
			essencia += 3 + capitulo / 3
			aviso("Capítulo vencido! Agora a fase bônus: defenda a torre", 4.0)
			oferecer_escolha()
			salvar_partida()
		else:
			estado = "loja"
			if tipo_partida == "abismo":
				# o recorde e o ranking já contam a cada onda vencida.
				# 15/11: o recorde do Abismo passou a ser o DANO total da partida.
				prog["abismo_rec"] = maxi(int(prog.get("abismo_rec", 0)), onda)
				if int(dano_partida) > int(prog.get("abismo_dano", 0)):
					prog["abismo_dano"] = int(dano_partida)
				if onda % 5 == 0:   # 22/12: de 5 em 5 ondas (e no fim), para não pesar no servidor
					enviar_recorde("abismo", int(dano_partida))
			var premio := descanso_entre_ondas()
			aviso("Onda vencida! +%d de essência" % premio, 3.0)
			oferecer_escolha()
			salvar_partida()


# Entre as ondas: essência, cura (Fogueira), trocas e loja nova.
func descanso_entre_ondas() -> int:
	bau_de_fase()
	var premio := 4 + mini(onda, 15) + capitulo / 4 + nivel_obra("poco")
	if onda_elite:
		onda_elite = false
		premio += 25
		prog["fragmentos"] = int(prog["fragmentos"]) + 3
		aviso("Elites vencidas! +25 de essência e +3 fragmentos", 3.0)
	essencia += premio
	if not pacto("sem_cura"):
		hp = minf(hp_max, hp + 20 + 5 * nivel_obra("fogueira"))
	trocas_gratis = trocas_por_onda()
	trocas_pagas = 0
	sortear_loja()
	loja_do_tutorial()
	return premio


# ------------------------------------------------------------ toque
var cache_botoes := {}
var cache_menu := {}


func botoes() -> Dictionary:
	if not cache_botoes.is_empty():
		return cache_botoes
	var b := {}
	cache_botoes = b
	for i in 3:
		b["loja%d" % i] = Rect2(20 + i * 149, LOJA_Y + 44, 142, 110)
	b["trocar"] = Rect2(16, ALT - 60, 132, 48)
	b["lixo"] = Rect2(154, ALT - 60, 82, 48)
	b["onda"] = Rect2(242, ALT - 60, 222, 48)
	b["vel"] = Rect2(LARG - 64, 88, 52, 38)
	b["som"] = Rect2(LARG - 108, 88, 40, 38)
	b["voltar"] = Rect2(10, 9, 42, 36)
	b["reiniciar"] = Rect2(LARG - 134, 134, 122, 32)
	b["denovo"] = Rect2(LARG / 2 - 130, ALT / 2 + 92, 260, 58)
	b["mundos"] = Rect2(LARG / 2 - 130, ALT / 2 + 160, 260, 50)
	b["arriscar"] = Rect2(LARG / 2 - 130, ALT / 2 + 220, 260, 50)
	for i in 3:
		b["esc%d" % i] = Rect2(26, ALT / 2 - 80 + i * 126, LARG - 52, 114)
	return b


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventScreenTouch or ev is InputEventScreenDrag:
		outro_dedo(ev)
		return
	anotar_dedo(ev)
	if pausado and (tela == "jogo" or tela == "especial"):
		if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and ev.pressed:
			toque_pausa(make_input_local(ev).position)
		return
	if tela == "especial":
		entrada_esp(ev)
		return
	if not cena.is_empty():
		if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and ev.pressed:
			var pc: Vector2 = make_input_local(ev).position
			if em_serie() and ret_sair_serie().grow(5).has_point(pc):
				fechar_cena()
			elif ret_pular_cena().grow(5 if em_serie() else 8).has_point(pc):
				if em_serie():
					proxima_da_serie()
				else:
					fechar_cena()
			else:
				passar_cena()
		return
	if tela == "jogo" and not pagina.is_empty():
		if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and ev.pressed:
			virar_pagina()
		return
	if ev is InputEventMouseButton:
		var p: Vector2 = make_input_local(ev).position
		if ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			if rol_max() > 0:
				rol_por(rol_ver() + (70.0 if ev.button_index == MOUSE_BUTTON_WHEEL_DOWN else -70.0))
			return
		if ev.button_index != MOUSE_BUTTON_LEFT:
			return
		if tela == "jogo":
			if ev.pressed:
				if not arrasto.is_empty() and int(arrasto.get("dedo", -1)) != -1:
					if not toca_peca(p):
						clique(p)   # outro dedo está carregando um poder: este só aperta botão
				elif not comecar_arrasto(p):
					clique(p)
			elif not arrasto.is_empty() and int(arrasto.get("dedo", -1)) == -1:
				if ev.canceled:
					arrasto = {}
				else:
					soltar_arrasto(p)
			return
		# nos menus o toque vale ao soltar, para o mapa poder rolar com o dedo
		if ev.pressed:
			toque_ini = p
			toque_onde = onde_toca()
			toque_rola = rol_ver()
			rol_vel = 0.0
			arrastou = false
			cron_pega = tela == "cronicas" and popup.is_empty() and absf(p.y - y_cronica("fita") - QUADRO.y / 2) < QUADRO.y / 2 + 9
			cron_fita_ini = cron_fita
			cron_fita_v = 0.0
		elif not arrastou:
			cron_pega = false
			# o celular cancelou o toque (gesto de sair, aviso por cima) ou a tela mudou debaixo do dedo: não é um clique
			if not ev.canceled and toque_onde == onde_toca():
				clique_menu(p)
		elif tela == "ajustes":
			guardar_volumes()
		elif tela == "cronicas":
			soltar_cronica(p)
	elif ev is InputEventMouseMotion and tela == "jogo" and not arrasto.is_empty() and int(arrasto.get("dedo", -1)) == -1:
		var p: Vector2 = make_input_local(ev).position
		if p.distance_to(toque_ini) > 10:
			arrasto["moveu"] = true
		arrasto["p"] = p
	elif ev is InputEventMouseMotion and tela != "jogo" and (ev.button_mask & MOUSE_BUTTON_MASK_LEFT):
		# as listas rolam com o dedo e continuam deslizando um pouco ao soltar
		var p: Vector2 = make_input_local(ev).position
		if popup.is_empty():
			if tela == "ajustes" and arrastar_volume(p):
				arrastou = true
				return
			if p.distance_to(toque_ini) > 10 and (rol_max() > 0 or tela == "cronicas"):
				arrastou = true
			if cron_pega and arrastou:
				var nova := cron_fita_ini - (p.x - toque_ini.x)
				cron_fita_v = lerpf(cron_fita_v, (nova - cron_fita) / maxf(0.008, get_process_delta_time()), 0.4)
				cron_fita = nova
				cron_segue = false
			if arrastou and rol_max() > 0:
				var novo := toque_rola - (p.y - toque_ini.y)
				rol_vel = lerpf(rol_vel, (novo - rol_ver()) / maxf(0.008, get_process_delta_time()), 0.4)
				rol_por(novo)
	elif ev is InputEventKey and ev.pressed and ev.keycode == KEY_SPACE and tela == "jogo" and estado == "loja":
		iniciar_onda()


# ------------------------------------------------------------ mais de um dedo (26/12)
# O motor só transforma em "mouse" o primeiro dedo; os outros chegam aqui. Sem isto, quem andava com um polegar na Horda e batia
# com o outro não era atendido, e toques rápidos com as duas mãos se perdiam nos menus.
var dedo_novo := false    # acabou de chegar um toque em forma de mouse: o evento de dedo que vem logo atrás, no mesmo lugar, é ele mesmo
var outros := {}          # os outros dedos na tela: {índice: {"ini", "p", "t", "moveu", "onde"}}
var quem_toca := -1       # de quem é o toque atendido agora (-1: o primeiro dedo, ou o mouse). No iPhone os outros números podem ser negativos: compare só com -1
var toque_onde := ""      # em que tela (ou janela) o dedo encostou


# Onde um toque cairia agora: se mudar entre encostar e soltar, o toque não vale (era para a tela de antes).
func onde_toca() -> String:
	return "%s|%s|%s|%s" % [tela, str(popup.get("titulo", "")) if not popup.is_empty() else "-", modo_aberto, not ficha.is_empty()]


func outro_dedo(ev: InputEvent) -> void:
	t_parado = 0.0
	var i: int = ev.index
	var p: Vector2 = make_input_local(ev).position
	if ev is InputEventScreenDrag:
		if not outros.has(i):
			return
		var d: Dictionary = outros[i]
		d["p"] = p
		if p.distance_to(d["ini"]) > 10.0:
			d["moveu"] = true
		if tela == "especial":
			if esp.get("joy_ini") != null and int(esp.get("joy_dedo", -1)) == i:
				esp["joy"] = p
			if str(esp.get("id", "")) == "colosso":
				esp["alvo_x"] = p.x
		elif tela == "jogo" and not arrasto.is_empty() and int(arrasto.get("dedo", -1)) == i:
			arrasto["p"] = p
			if d["moveu"]:
				arrasto["moveu"] = true
		return
	if ev.pressed:
		if dedo_novo and p.distance_to(dedo) < 3.0:
			dedo_novo = false   # é o primeiro dedo, que já foi atendido como mouse
			return
		if dedo_baixo and dedo_t < 0.25 and p.distance_to(dedo) < 40.0:
			return   # o mesmo polegar encostando em dois pontos não vale por dois
		outros[i] = {"ini": p, "p": p, "t": 0.0, "moveu": false, "onde": onde_toca()}
		quem_toca = i
		if pausado and (tela == "jogo" or tela == "especial"):
			toque_pausa(p)
		elif tela == "especial":
			toque_esp(p)
		elif tela == "jogo":
			if cena.is_empty() and pagina.is_empty():   # conversa e página do livro passam só com o primeiro dedo
				if arrasto.is_empty() and comecar_arrasto(p):
					arrasto["dedo"] = i
				elif arrasto.is_empty() or not toca_peca(p):
					clique(p)
		elif cena.is_empty():
			som("toque")
		quem_toca = -1
		return
	if not outros.has(i):
		return
	var o: Dictionary = outros[i]
	outros.erase(i)
	if tela == "especial":
		if int(esp.get("joy_dedo", -1)) == i:
			esp["joy_ini"] = null
			esp["joy_dedo"] = -1
	elif tela == "jogo":
		if not arrasto.is_empty() and int(arrasto.get("dedo", -1)) == i:
			if ev.canceled:
				arrasto = {}
			else:
				soltar_arrasto(p)
	elif not ev.canceled and not o["moveu"] and not (arrastou and dedo_baixo) and o["onde"] == onde_toca() and cena.is_empty():
		clique_menu(p)


# O ponto está em cima de um poder (na loja da fase ou num quadro)?
func toca_peca(p: Vector2) -> bool:
	var b := botoes()
	for i in 3:
		if b["loja%d" % i].has_point(p):
			return true
	return quadro_em(p) >= 0


# O controle virtual está livre para este dedo?
func livre_para_andar() -> bool:
	if esp.get("joy_ini") == null:
		return true
	var d := int(esp.get("joy_dedo", -1))
	return d == quem_toca or (d == -1 and not dedo_baixo) or (d != -1 and not outros.has(d))


# O app saiu da frente: nenhum dedo continua valendo.
func soltar_dedos() -> void:
	outros = {}
	dedo_baixo = false
	dedo_novo = false
	arrasto = {}
	arrastou = true   # se o dedo ainda estiver na tela quando voltar, soltar não é um clique
	if tela == "especial":
		esp["joy_ini"] = null
		esp["joy_dedo"] = -1


# ------------------------------------------------------------ rolagem das listas (22/12)
var rol := {}        # quanto cada tela de lista já rolou
var rol_vel := 0.0   # velocidade depois de soltar o dedo


func rol_ver() -> float:
	match tela:
		"mundos":
			return rolagem
		"passe":
			return rol_passe
		"loja":
			return rol_loja
	return float(rol.get(tela, 0.0))


func rol_max() -> float:
	match tela:
		"mundos":
			return rolagem_max()
		"passe":
			return rol_passe_max() if temporada_ativa() else 0.0
		"loja":
			return rol_loja_max()
		"conquistas":
			return maxf(0.0, TOPO_MUNDOS + 8 + conq_desce() + CONQUISTAS.size() * CONQ_ALTO + 8 - (ALT - 86))
		"grimorio":
			return maxf(0.0, TOPO_MUNDOS + 72 + (SINERGIAS.size() + LENDARIAS.size()) * 58 + 8 - (ALT - 86))
		"modos":
			return maxf(0.0, TOPO_MUNDOS + 8 + lista_modos().size() * MODO_ALTO + 6 - (ALT - 86))
		"bestiario":
			return maxf(0.0, TOPO_MUNDOS + 8 + ceilf(ORDEM_BESTIARIO.size() / 2.0) * 154 + 8 - (ALT - 86))
		"leitura":
			return maxf(0.0, leitura_alt + TOPO_MUNDOS + 30 - (ALT - 86))
		"colecao":
			return colecao_max()
	return 0.0


func rol_por(v: float) -> void:
	v = clampf(v, 0.0, rol_max())
	match tela:
		"mundos":
			rolagem = v
		"passe":
			rol_passe = v
		"loja":
			rol_loja = v
		_:
			rol[tela] = v


# Indica que há mais coisa para baixo.
func seta_de_mais() -> void:
	if rol_max() - rol_ver() > 6:
		degrade(Rect2(0, ALT - 128, LARG, 44), Color(0.04, 0.03, 0.06, 0.0), Color(0.04, 0.03, 0.06, 0.9))
		icone_ui("seta", Vector2(LARG / 2, ALT - 98 + sin(tempo * 4) * 2), 17, Color(1, 1, 1, 0.85), PI / 2)


func clique(p: Vector2) -> void:
	clique_jogo(p)
	if tela == "jogo" and estado == "loja":
		salvar_partida()


func clique_jogo(p: Vector2) -> void:
	var b := botoes()
	if skin_ganha_t > 0.3 and estado != "onda" and (estado == "loja" or t_fim > 1.4):
		skin_ganha_t = 0.3   # tocar fecha a janela da skin nova
		return
	if estado == "derrota" or estado == "vitoria":
		if t_fim > 0.0 and t_fim < 0.5:
			return
		if estado == "vitoria" and pode_arriscar() and b["arriscar"].has_point(p):
			arriscar()
		elif estado == "vitoria" and nova_cronica and tipo_partida == "capitulo" and ret_cronica_nova().has_point(p):
			guardar_pote()
			cron_cap = capitulo
			ir_para("cronicas")
		elif b["denovo"].has_point(p):
			guardar_pote()
			if tipo_partida == "abismo":
				comecar_abismo()
			elif tipo_partida == "irmaos":
				comecar_irmaos(irmao_mapa)
			elif tipo_partida == "desafio":
				ir_para("inicio")
			elif estado == "vitoria" and capitulo >= TOTAL_CAPITULOS:
				ir_para("inicio")
			else:
				comecar_capitulo(capitulo + (1 if estado == "vitoria" else 0))
		elif b["mundos"].has_point(p):
			guardar_pote()
			if sugere_melhorar():
				ir_para("melhorias")
				return
			if tipo_partida == "irmaos":
				ir_para("irmaos")
				return
			if tipo_partida != "capitulo":
				ir_para("modos")
				return
			destaque_cap = capitulo if estado == "vitoria" else 0
			ir_para("mundos")
		return
	if not escolha.is_empty() and estado == "loja":
		for i in escolha["opcoes"].size():
			if b["esc%d" % i].has_point(p) and escolha_t < ESPERA_ESCOLHA:
				return   # as cartas acabaram de abrir: este toque era para outra coisa
			if b["esc%d" % i].has_point(p):
				escolher(i)
				return
		if not b["voltar"].has_point(p):
			return
	if estado == "onda" and b["onda"].has_point(p):
		if furia >= 100.0:
			soltar_furia()
		return
	if b["voltar"].has_point(p):
		abrir_pausa()   # 22/12: abre a pausa (continuar, recomeçar, som, sair)
		return
	if b["vel"].has_point(p):
		vel_jogo = 2 if vel_jogo == 1 else (4 if vel_jogo == 2 and tem("vel4") else 1)
		return
	if b["som"].has_point(p):
		ligar_som(mudo)
		guardar_volumes()
		return
	if estado != "loja":
		return
	for i in 3:
		if b["loja%d" % i].has_point(p) and loja[i] != null:
			if essencia < preco(loja[i]):
				aviso("Essência insuficiente")
				return
			vender = false
			selec = [] if selec == ["loja", i] else ["loja", i]
			return
	if b["trocar"].has_point(p):
		if desafio_regra_ativa("sem_trocas"):
			aviso("Desafio Sem Trocas: a loja não troca")
			return
		var custo := custo_troca()
		if essencia >= custo:
			essencia -= custo
			if trocas_gratis > 0:
				trocas_gratis -= 1   # 22/12: antes usar uma troca grátis gastava todas
			else:
				trocas_pagas += 1
				if trocas_pagas == 2 and not robo and not prog.get("dica_troca", false):
					prog["dica_troca"] = true
					aviso("Cada troca seguida custa 1 a mais. Na próxima fase volta a 2.", 4.0)
			sortear_loja()
			selec = []
		else:
			aviso("Essência insuficiente")
		return
	if b["lixo"].has_point(p):
		vender = not vender
		selec = []
		aviso("Toque num quadro para vender" if vender else "", 2.0)
		return
	if b["onda"].has_point(p):
		iniciar_onda()
		return
	for i in ANEL.size():
		if ret_quadro(i).has_point(p):
			if quadros[i] == null and cruzamento(i) and selec.is_empty() and not vender:
				aviso("Cruzamento: o Kravenox passa aqui 2 vezes por volta, então o poder dispara 2 vezes", 3.5)
				return
			if quadros[i] == null and terreno[i] != "" and selec.is_empty() and not vender:
				aviso({"fenda": "Fenda: o poder deste quadro dá +50% de dano", "altar": "Altar: cura 3 de vida a cada passo",
					"maldita": "Pedra maldita: não aceita poder, mas dá 1 de essência a cada passo, até 10 por fase"}[terreno[i]], 3.0)
				return
			clique_quadro(i)
			return
	selec = []


func clique_quadro(i: int) -> void:
	var q = quadros[i]
	if terreno[i] == "maldita" and not selec.is_empty():
		aviso("Pedra maldita: não aceita poder")
		selec = []
		return
	if vender:
		if q != null:
			var v := valor_venda(q)
			essencia += v
			quadros[i] = null
			aviso("Vendido por %d" % v)
		vender = false
		return
	if not selec.is_empty() and selec[0] == "loja":
		var li: int = selec[1]
		var iid: String = loja[li]
		var custo := preco(iid)
		var vazio: bool = quadros[i] == null
		if essencia >= custo and colocar(i, {"id": iid, "nv": 1}):
			essencia -= custo
			if vazio:
				som("colocar")   # quando funde, colocar() já toca o som de fundir
			loja[li] = null
		elif essencia >= custo:
			aviso("Quadro ocupado (só funde item igual e de mesmo nível)")
		selec = []
		return
	if not selec.is_empty() and selec[0] == "quadro":
		var de: int = selec[1]
		selec = []
		if de == i:
			return
		var item = quadros[de]
		if q == null:
			quadros[i] = item
			quadros[de] = null
			som("toque")
		elif colocar(i, item.duplicate()):
			quadros[de] = null
		else:
			quadros[i] = item   # troca de lugar
			quadros[de] = q
			som("toque")
		return
	if q != null:
		selec = ["quadro", i]


# Modo --robo: compra sozinho entre as ondas (prefere fundir) e inicia a próxima.
func passo_robo() -> bool:
	if tipo_partida != "capitulo" and (estado == "vitoria" or estado == "derrota"):
		print("ROBO %s: %s na onda %d · cap %d · bênçãos %s · fragmentos %d" % [tipo_partida, estado, onda, capitulo, str(bencaos), premio_fim])
		get_tree().quit()
		return false
	if estado == "onda" and furia >= 100.0:
		soltar_furia()
	if not escolha.is_empty():
		var ops: Array = escolha["opcoes"]
		var k := 0
		for j in ops.size():
			if not ops[j].get("sombria", false):
				k = j
				break
		escolher(k)
		return true
	if estado == "vitoria" or estado == "derrota":
		var venceu := estado == "vitoria"
		var gastou := true
		while gastou:
			gastou = false
			var melhor := -1
			for i in MELHORIAS.size():
				var m: Dictionary = MELHORIAS[i]
				if nivel_melhoria(m["id"]) < int(m["max"]) and int(prog["fragmentos"]) >= custo_melhoria(m):
					if melhor < 0 or custo_melhoria(m) < custo_melhoria(MELHORIAS[melhor]):
						melhor = i
			if melhor >= 0:
				gastou = comprar_melhoria(melhor)
			elif liberou("acampamento"):
				for i in CONSTRUCOES.size():
					if comprar_obra(i):
						gastou = true
						break
		print("ROBO cap %d: %s na fase %d (tentativa %d) · bônus %s · fragmentos %d · melhorias %s" % [capitulo,
			"venceu" if venceu else "perdeu", onda, robo_tentativas + 1, bonus_res, int(prog["fragmentos"]), str(prog["melhorias"])])
		if venceu:
			robo_tentativas = 0
			if capitulo >= TOTAL_CAPITULOS and modo == "normal" and "--depois-pesadelo" in OS.get_cmdline_user_args():
				print("ROBO: venceu o normal; agora o Pesadelo, com o que juntou")
				modo = "pesadelo"
				comecar_capitulo(1)
				return true
			if capitulo >= TOTAL_CAPITULOS:
				print("ROBO fim: venceu os %d capítulos" % TOTAL_CAPITULOS)
				get_tree().quit()
				return false
			comecar_capitulo(capitulo + 1)
		else:
			robo_tentativas += 1
			if robo_tentativas >= 8:
				print("ROBO fim: parou no capítulo %d" % capitulo)
				get_tree().quit()
				return false
			comecar_capitulo(capitulo)
		return true
	if estado != "loja":
		return true
	var b := botoes()
	for i in 3:
		if loja[i] != null and essencia >= preco(loja[i]):
			clique(b["loja%d" % i].get_center())
			var alvo := -1
			for k in ANEL.size():
				if quadros[k] != null and quadros[k]["id"] == loja[i] and quadros[k]["nv"] == 1:
					alvo = k
					break
			if alvo < 0:
				for k in ANEL.size():
					if quadros[k] == null and terreno[k] != "maldita":
						alvo = k
						break
			if alvo >= 0:
				clique(ret_quadro(alvo).get_center())
			else:
				selec = []
	if essencia - custo_troca() >= 12 and quadros.any(func(q): return q == null or q["nv"] < 3):
		clique(b["trocar"].get_center())
		return true
	clique(b["onda"].get_center())
	return true



# ------------------------------------------------------------ desenho
func caixa(r: Rect2, cor: Color, raio := 6, borda := 0, cor_borda := Color.BLACK, centro := true, sombra := 0) -> void:
	# 22/12: as caixas com borda usam as molduras do kit (assets/ui); as lisas e
	# os contornos continuam simples
	if centro and borda > 0 and cor.a > 0.05 and r.size.x >= 40 and cor_borda != TINTA:
		var a := clampf(cor.a / 0.85, 0.0, 1.0)
		if r.size.y < 34:
			placa9("barra", r, 10, Color(1, 1, 1, a))
			return
		var nome := "cartao"
		var quente := cor_borda.r > 0.6 and cor_borda.g > 0.45 and cor_borda.b < 0.6
		if sombra >= 8:
			nome = "painel"
		elif quente and borda >= 2:
			nome = "cartao_ouro"
		elif cor_borda.r > 0.5 and cor_borda.g < 0.35 and cor_borda.b < 0.4 and borda >= 2:
			nome = "cartao_sangue"
		elif cor_borda.b > 0.6 and cor_borda.g < 0.6 and cor_borda.r > 0.35 and cor_borda.a > 0.45:
			nome = "cartao_roxo"
		placa9(nome, r, 24 if nome == "painel" else 17, Color(1, 1, 1, a))
		if nome == "cartao" and cor_borda.s > 0.35 and not quente and cor_borda.a > 0.3:
			draw_style_box(estilo(Color(0, 0, 0, 0), 7, 1, Color(cor_borda, cor_borda.a * 0.7), false), r.grow(-3))
		return
	if sombra > 0 and centro:
		draw_style_box(estilo(Color(0, 0, 0, 0.45), raio + 1, 0, Color.BLACK, true), Rect2(r.position + Vector2(0, 3), r.size + Vector2(0, 1)))
	draw_style_box(estilo(cor, raio, borda, cor_borda, centro), r)


# Estilos lisos guardados: antes cada caixa criava um objeto novo a cada quadro.
var cache_estilo := {}


func estilo(cor: Color, raio: int, borda: int, cor_borda: Color, centro: bool) -> StyleBoxFlat:
	var ch := hash([cor.to_rgba32(), raio, borda, cor_borda.to_rgba32(), centro])
	var sb: StyleBoxFlat = cache_estilo.get(ch)
	if sb != null:
		return sb
	if cache_estilo.size() > 500:
		cache_estilo.clear()
	sb = StyleBoxFlat.new()
	sb.bg_color = cor
	sb.draw_center = centro
	sb.set_corner_radius_all(raio)
	# sem suavização: gera muitas formas por caixa e pesava no celular
	sb.anti_aliasing = false
	sb.corner_detail = 4
	if borda > 0:
		sb.set_border_width_all(borda)
		sb.border_color = cor_borda
	cache_estilo[ch] = sb
	return sb


# ------------------------------------------------------------ kit visual (22/12)
# Molduras, botões e ícones em assets/ui, gerados por ferramentas/kit/kit.js
# (arte própria, em SVG). As molduras vêm em 3x e esticam pelo meio (9 pedaços).
var tex_ui := {}
var base_tr := Transform2D.IDENTITY   # posição e tamanho de tudo que se desenha (janelas que crescem ao abrir)


func ui(nome: String) -> Texture2D:
	var t = tex_ui.get(nome)
	if t == null:
		t = load("res://assets/ui/%s.png" % nome)
		tex_ui[nome] = t
	return t


func girar(c: Vector2, giro := 0.0, esc := Vector2.ONE) -> void:
	draw_set_transform_matrix(base_tr * Transform2D(giro, esc, 0.0, c))


func soltar_giro() -> void:
	draw_set_transform_matrix(base_tr)


func placa9(nome: String, r: Rect2, m: float, mod := Color.WHITE) -> void:
	var t := ui(nome)
	var e := 1.0 / 3.0
	var menor := minf(r.size.x, r.size.y)
	if menor < m * 2.0:
		e *= menor / (m * 2.0)   # caixa pequena: os cantos encolhem junto
	girar(r.position, 0.0, Vector2(e, e))
	RenderingServer.canvas_item_add_nine_patch(get_canvas_item(), Rect2(Vector2.ZERO, r.size / e), Rect2(Vector2.ZERO, t.get_size()), t.get_rid(),
		Vector2(m, m) * 3.0, Vector2(m, m) * 3.0, RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, mod)
	soltar_giro()


# Ícone do kit com o centro em c e o lado de tam pontos.
func icone_ui(nome: String, c: Vector2, tam: float, mod := Color.WHITE, giro := 0.0) -> void:
	var s := tam * 72.0 / 64.0
	if giro == 0.0:
		draw_texture_rect(ui("ic_" + nome), Rect2(c - Vector2(s, s) / 2, Vector2(s, s)), false, mod)
		return
	girar(c, giro)
	draw_texture_rect(ui("ic_" + nome), Rect2(-Vector2(s, s) / 2, Vector2(s, s)), false, mod)
	soltar_giro()


# Imagem que cobre o retângulo todo, sem deformar.
func cobrir(t: Texture2D, r: Rect2, mod := Color.WHITE, foco := 0.5) -> void:
	var s := t.get_size()
	var e := maxf(r.size.x / s.x, r.size.y / s.y)
	var f := r.size / e
	draw_texture_rect_region(t, r, Rect2(Vector2((s.x - f.x) / 2, (s.y - f.y) * foco), f), mod)


func sombra_do_topo(alt: float) -> void:
	degrade(Rect2(TELA.position.x, TELA.position.y, TELA.size.x, alt - TELA.position.y), Color(0.02, 0.01, 0.03, 0.9), Color(0.02, 0.01, 0.03, 0.0))


# Nos computadores e tablets: cortinas escuras dos lados do jogo.
func desenhar_cortinas() -> void:
	if TELA.size.x <= LARG + 2:
		return
	for lado in [-1.0, 1.0]:
		var x0: float = TELA.position.x if lado < 0 else LARG
		var w: float = -TELA.position.x if lado < 0 else TELA.end.x - LARG
		draw_rect(Rect2(x0, TELA.position.y, w, TELA.size.y), Color(0.025, 0.015, 0.04, 0.80))
		var bx: float = -5.0 if lado < 0 else LARG
		draw_texture_rect(ui("coluna"), Rect2(bx, TELA.position.y, 5, TELA.size.y), false)


func selo(c: Vector2, tam := 22.0) -> void:
	var s := tam * (1.0 + 0.08 * sin(tempo * 5))
	draw_texture_rect(ui("selo"), Rect2(c - Vector2(s, s) / 2, Vector2(s, s)), false)


# Guarda onde o dedo está, para o botão afundar e fazer barulhinho.
func anotar_dedo(ev: InputEvent) -> void:
	t_parado = 0.0
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		dedo = make_input_local(ev).position
		dedo_baixo = ev.pressed
		dedo_novo = ev.pressed
		dedo_t = 0.0
		if ev.pressed and tela != "jogo" and tela != "especial":
			som("toque")
	elif ev is InputEventMouseMotion and dedo_baixo:
		dedo = make_input_local(ev).position


func apertado(r: Rect2) -> bool:
	if dedo_baixo and dedo_t < 1.2 and r.has_point(dedo):
		return true
	for i in outros:
		if outros[i]["t"] < 1.2 and r.has_point(outros[i]["p"]):
			return true
	return false


# Texto que encolhe para caber na largura (o inglês às vezes é mais comprido).
func escrever_caber(t: String, c: Vector2, tam: int, cor: Color, larg: float, contorno := true, f: Font = null) -> void:
	var ff := f if f != null else fonte
	var tt := tx(t)
	while tam > 9 and ff.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > larg:
		tam -= 1
	escrever(t, c, tam, cor, contorno, f)


# Retângulo com degradê vertical (pedra iluminada de cima)
func degrade(r: Rect2, cima: Color, baixo: Color) -> void:
	draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
		PackedColorArray([cima, cima, baixo, baixo]))


# Brilho redondo: uma imagem pronta de degradê, tingida (antes eram 6 círculos
# por brilho, o que pesava muito no celular).
var tex_brilho: Texture2D


func brilho_suave(c: Vector2, r: float, cor: Color, forca := 1.0) -> void:
	if tex_brilho == null:
		var n := 64
		var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for y in n:
			for x in n:
				var d := Vector2(x + 0.5 - n / 2.0, y + 0.5 - n / 2.0).length() / (n / 2.0)
				var a := clampf(1.0 - d, 0.0, 1.0)
				img.set_pixel(x, y, Color(1, 1, 1, a * a * 0.9 + a * 0.1))
		img.generate_mipmaps()
		tex_brilho = ImageTexture.create_from_image(img)
	draw_texture_rect(tex_brilho, Rect2(c - Vector2(r, r), Vector2(r, r) * 2), false, Color(cor, minf(1.0, 0.42 * forca)))


func escrever(t: String, centro: Vector2, tam: int, cor: Color, sombreado := true, f: Font = null) -> void:
	t = tx(t)
	if f == null:
		f = fonte
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var p := Vector2(centro.x - w / 2, centro.y + tam * 0.36)
	if sombreado:
		draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 6, Color(TINTA, cor.a * 0.9))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


# Como escrever, mas nunca cortado na beirada. O que nasce fora da tela (monstro que ainda não entrou) fica fora mesmo
func escrever_dentro(t: String, centro: Vector2, tam: int, cor: Color, sombreado := true, f: Font = null) -> void:
	if centro.x > 0.0 and centro.x < LARG:
		var meia := (fonte if f == null else f).get_string_size(tx(t), HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x / 2.0 + 5.0
		centro.x = clampf(centro.x, meia, maxf(meia, LARG - meia))
	escrever(t, centro, tam, cor, sombreado, f)


func escrever_esq(t: String, p: Vector2, tam: int, cor: Color, f: Font = null) -> void:
	t = tx(t)
	if f == null:
		f = fonte
	draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 6, Color(TINTA, 0.9))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)


func botao(r: Rect2, t: String, cor: Color, ativo := true, cheio := false) -> void:
	var nome := "botao_escuro"
	var mod := Color.WHITE
	var letra := cor
	if not ativo:
		nome = "botao_cinza"
		mod = Color(0.72, 0.72, 0.78)
		letra = Color8(150, 142, 162)
	elif cor == VERMELHO:
		nome = "botao_vermelho"
	elif cor == AZUL:
		nome = "botao_azul"
	elif cor == VERDE:
		nome = "botao_verde"
	elif cor == ROXO:
		nome = "botao_roxo"
	elif cor == CINZA:
		nome = "botao_cinza"
	elif cheio:
		nome = "botao_ouro"
	if ativo:
		letra = BRANCO if cheio else (cor.lightened(0.45) if nome != "botao_escuro" else OURO)
		if not cheio and nome != "botao_escuro":
			mod = Color(0.70, 0.68, 0.74)
	var rr := r
	if ativo and apertado(r):
		mod = Color(mod.r * 0.8, mod.g * 0.8, mod.b * 0.8)
		rr = Rect2(r.position + Vector2(1.5, 2.5), r.size - Vector2(3, 3))
	placa9(nome, rr.grow(2), 14, mod)
	if t != "":
		escrever_caber(t, rr.get_center(), 18 if r.size.y >= 34 else 15, letra, r.size.x - 14, true)


# Seta de voltar no alto das telas.
func botao_voltar(r: Rect2) -> void:
	botao(r, "", OURO)
	icone_ui("voltar", r.get_center() + Vector2(-1, 0), 20)


func cristal(c: Vector2, s: float, cor := Color(0, 0, 0, 0)) -> void:
	if cor.a == 0:
		cor = ROXO
	brilho_suave(c, s * 2.2, cor, 0.8)
	if cor == ROXO or cor == VERMELHO:
		icone_ui("essencia" if cor == ROXO else "fragmento", c, s * 2.3)
		return
	var pts := PackedVector2Array([c + Vector2(0, -s), c + Vector2(s * 0.6, -s * 0.15), c + Vector2(0, s), c + Vector2(-s * 0.6, -s * 0.15)])
	draw_colored_polygon(pts, cor.darkened(0.3))
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -s), c + Vector2(s * 0.6, -s * 0.15), c + Vector2(0, s * 0.1)]), cor.lightened(0.35))
	pts.append(pts[0])
	draw_polyline(pts, Color(TINTA, 0.8), 1.2, true)


# Desenha uma arte com o pé em "base", altura "alt" na tela.
func desenhar_arte(nome: String, base: Vector2, alt: float, virar: bool, mod := Color.WHITE,
		branco := false, giro := 0.0, esmaga := Vector2.ONE) -> Rect2:
	if not tex.has(nome):
		carregar(nome)
	var t: Texture2D = tex_branca[nome] if branco else tex[nome]
	if not branco and nome.begins_with("kravenox"):
		var sk := skin_atual()
		if sk != "":
			t = textura_skin(sk, nome)
	var esc := alt / (600.0 if nome == "kravenox" else float(t.get_height()))
	var tam := t.get_size() * esc
	girar(base, giro, Vector2(-esmaga.x if virar else esmaga.x, esmaga.y))
	draw_texture_rect(t, Rect2(Vector2(-tam.x / 2, -tam.y), tam), false, mod)
	soltar_giro()
	return Rect2(base.x - tam.x / 2, base.y - tam.y * esmaga.y, tam.x, tam.y * esmaga.y)


# Contorno de luz: a silhueta branca tingida, desenhada em volta da arte.
func contorno(nome: String, base: Vector2, alt: float, virar: bool, cor: Color, giro := 0.0, esmaga := Vector2.ONE) -> void:
	for d in [Vector2(-1.6, 0), Vector2(1.6, 0), Vector2(0, -1.6), Vector2(0, 1.6)]:
		desenhar_arte(nome, base + d, alt, virar, cor, true, giro, esmaga)


func sombra_chao(c: Vector2, rx: float, a := 0.55) -> void:
	girar(c, 0.0, Vector2(1, 0.28))
	for k in 3:
		draw_circle(Vector2.ZERO, rx * (1.0 - k * 0.2), Color(0, 0, 0, a * 0.4))
	soltar_giro()


func desenhar_fundo(veu := 0.38) -> void:
	# a pintura do mundo (6/12: cada mundo com o seu, feitos no Gemini; sem
	# imagem própria, a Cratera do Cisma), escurecida para o que vem por cima aparecer
	pintar_fundo()
	draw_rect(TELA, Color(0.03, 0.02, 0.06, veu))
	draw_texture_rect(vinheta, TELA, false)
	# névoa roxa lenta sobre a cratera
	for k in 3:
		var p := Vector2(LARG / 2 + sin(tempo * 0.2 + k * 2.1) * 120, ALT * 0.476 + cos(tempo * 0.17 + k) * 80)
		brilho_suave(p, 170, ROXO_ESC, 0.5)


func pintar_fundo() -> void:
	if TELA.size.x > TELA.size.y:
		# tela deitada: a mesma pintura, grande e escura, atrás da que fica em pé no meio
		cobrir(textura_fundo(), TELA, Color(0.45, 0.44, 0.52))
		cobrir(textura_fundo(), Rect2(0, TELA.position.y, LARG, TELA.size.y))
		return
	cobrir(textura_fundo(), TELA)


func _draw() -> void:
	if not cena.is_empty():
		desenhar_cena()
		transicao()
		return
	match tela:
		"abertura":
			desenhar_abertura()
		"cine":
			desenhar_cine()
		"inicio":
			desenhar_inicio()
		"mundos":
			desenhar_mundos()
		"melhorias":
			desenhar_melhorias()
		"bestiario":
			desenhar_bestiario()
		"missoes":
			desenhar_missoes()
		"kravenox":
			desenhar_kravenox_tela()
		"formas":
			desenhar_formas()
		"irmaos":
			desenhar_irmaos()
		"conquistas":
			desenhar_conquistas()
		"ajustes":
			desenhar_ajustes()
		"acampamento":
			desenhar_acampamento()
		"pactos":
			desenhar_pactos()
		"grimorio":
			desenhar_grimorio()
		"cronicas":
			desenhar_cronicas()
		"ecos":
			desenhar_ecos()
		"modos":
			desenhar_modos()
		"loja":
			desenhar_loja_apoiador()
		"jogos":
			desenhar_jogos()
		"beta":
			desenhar_beta()
		"duelo":
			desenhar_duelo()
		"online":
			desenhar_online()
		"ranking":
			desenhar_ranking()
		"ordem":
			desenhar_ordem()
		"colecao":
			desenhar_colecao()
		"passe":
			desenhar_passe()
		"evento":
			desenhar_evento()
		"sugestoes":
			desenhar_sugestoes()
		"leitura":
			desenhar_leitura()
		"especial":
			desenhar_esp()
		_:
			desenhar_jogo()


func desenhar_jogo() -> void:
	desenhar_cenario()
	desenhar_portas()
	desenhar_lajes()
	for i in ANEL.size():
		desenhar_quadro(i)
	desenhar_sentido()
	desenhar_sinergias()
	desenhar_clima(mapa_da_tela(), Rect2(0, 118, LARG, LOJA_Y - 118))
	desenhar_mundo()
	desenhar_topo()   # por cima dos monstros que entram pelo alto
	desenhar_loja()
	desenhar_tutorial()
	desenhar_arrasto()
	desenhar_aviso()
	desenhar_faixa_furia()
	if not escolha.is_empty() and estado == "loja":
		desenhar_escolha()
	if not (estado in ["vitoria", "derrota"]) and pagina.is_empty() and cena.is_empty():
		desenhar_skin_ganha()   # por cima das cartas: o primeiro toque fecha esta janela, então ela tem de estar à vista
	if (estado == "derrota" or estado == "vitoria") and pagina.is_empty():
		desenhar_fim()
		if t_fim > 1.4:
			desenhar_skin_ganha()   # skin que saiu no último baú: aparece depois das estrelas
	desenhar_pagina()
	desenhar_pausa()
	desenhar_cortinas()
	transicao()


# Faixa de aviso no alto do jogo.
func desenhar_aviso() -> void:
	if msg_t <= 0 or msg == "" or not escolha.is_empty() or (tela == "jogo" and (skin_ganha_t > 0.0 and skin_ganha != "" or not fx_furia.is_empty())):
		return
	var linhas := duas_linhas(tx(msg), 15, LARG - 70)
	var tam := 18 if linhas.size() == 1 else 16
	var w := 0.0
	for l in linhas:
		while tam > 11 and fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > LARG - 70:
			tam -= 1
	for l in linhas:
		w = maxf(w, fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x)
	var a := clampf(msg_t * 2, 0, 1)
	var r := Rect2(LARG / 2 - w / 2 - 22, 170, w + 44, 36 + (linhas.size() - 1) * 22)
	placa9("fita", r.grow_individual(6, 0, 6, 2), 18, Color(1, 1, 1, a))
	for i in linhas.size():
		escrever(linhas[i], r.get_center() + Vector2(0, (i - (linhas.size() - 1) / 2.0) * 21), tam, Color(1, 0.95, 0.85, a), true)


# Frase que não cabe em uma linha no tamanho pedido vira duas, cortada no espaço mais perto do meio.
func duas_linhas(t: String, tam: int, larg: float) -> Array:
	if fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x <= larg:
		return [t]
	var corte := -1
	for i in t.length():
		if t[i] == " " and (corte < 0 or absi(i - t.length() / 2) < absi(corte - t.length() / 2)):
			corte = i
	return [t] if corte < 0 else [t.left(corte), t.substr(corte + 1)]


func desenhar_fim() -> void:
	draw_rect(TELA, Color(0.02, 0.01, 0.03, 0.80))
	var venceu := estado == "vitoria"
	var bom := venceu or (tipo_partida == "abismo" and abismo_novo_rec)   # recorde no Abismo também é festa
	var final := venceu and capitulo >= TOTAL_CAPITULOS and tipo_partida == "capitulo"
	t_fim += minf(get_process_delta_time(), 0.05)
	var meio := ALT / 2
	var base := Vector2(LARG / 2, meio - 118)
	if bom:
		for k in 12:
			var a := tempo * 0.35 + k * TAU / 12
			var c0 := base + Vector2(0, -78)
			draw_polygon(PackedVector2Array([c0, c0 + Vector2.from_angle(a - 0.11) * 330, c0 + Vector2.from_angle(a + 0.11) * 330]), PackedColorArray([Color(OURO, 0.30), Color(OURO, 0), Color(OURO, 0)]))
	var titulo := "O REINO É DO KRAVENOX" if final else ("CAPÍTULO CONCLUÍDO" if venceu else "O KRAVENOX CAIU")
	var t2 := "Capítulo %d · %s" % [capitulo, CAPITULOS[capitulo - 1]] if venceu else "Chegou à fase %d de %d" % [onda, FASES]
	if tipo_partida == "abismo":
		titulo = "NOVO RECORDE!" if abismo_novo_rec else "O ABISMO VENCEU"
		t2 = tx("Onda %d · dano %s") % [maxi(0, onda - 1), num_grande(dano_partida)]
	elif tipo_partida == "irmaos":
		titulo = "MAPA VENCIDO" if venceu else "O KRAVENOX CAIU"
		if venceu:
			t2 = tx(irmao_def(irmao_mapa)["mapa"])
	elif tipo_partida == "desafio":
		titulo = "DESAFIO VENCIDO" if venceu else "DESAFIO PERDIDO"
		t2 = "Desafio do Dia · %s" % regra_desafio()["nome"]
	elif bonus_res == "risco" or bonus_res == "risco_caiu":
		titulo = "O POTE CRESCEU" if bonus_res == "risco" else "CAIU ARRISCANDO"
	var tem_estrelas := venceu and tipo_partida == "capitulo"
	brilho_suave(base + Vector2(0, -70), 130, OURO if bom else VERMELHO, 0.8)
	desenhar_kx(base, 150, Color.WHITE if bom else Color(0.45, 0.4, 0.5))
	var zanga := raiva_guardada() if estado == "derrota" else 0
	var pn := Rect2(24, meio - 112, LARG - 48, 214 if tem_estrelas else (194 if zanga > 0 else 176))
	placa9("painel", pn, 24)
	placa9("fita", Rect2(34, pn.position.y - 25, LARG - 68, 54), 18)
	letreiro(titulo, Vector2(LARG / 2, pn.position.y + 1), 25, 360, Color8(255, 240, 205) if bom else Color8(255, 190, 180), Color8(222, 150, 60) if bom else Color8(170, 30, 36))
	escrever_caber(t2, Vector2(LARG / 2, pn.position.y + 46), 17, BRANCO, pn.size.x - 40)
	var y := pn.position.y + 74
	if tem_estrelas:
		var m := marca_estrelas(capitulo)
		var nomes := ["Chefe vencido", "Meia vida ou mais", "Torre de pé"]
		for k in 3:
			var tem_e := m & (1 << k) != 0
			var nova := estrelas_novas & (1 << k) != 0
			var f := clampf((t_fim - 0.25 - k * 0.28) / 0.25, 0, 1) if nova else 1.0
			var p := Vector2(LARG / 2 + (k - 1) * 118, y + 14)
			icone_ui("estrelaOuro", p, 46, Color(0.16, 0.13, 0.2, 0.9))
			if nova and f > 0 and estrelas_novas & (8 << k) == 0:
				estrelas_novas |= 8 << k   # o som de cada estrela toca uma vez
				som("estrela", 1.0 + 0.12 * k)
			if tem_e and f > 0:
				if nova and f < 1:
					brilho_suave(p, 70, OURO, 1.6 * (1 - f))
				icone_ui("estrelaOuro", p, 46 * (2.0 - f) if nova else 46.0, Color(1, 1, 1, f), (1 - f) * 1.4)
			escrever_caber(nomes[k], p + Vector2(0, 32), 12, Color8(255, 214, 130) if tem_e else CINZA, 112, false)
		y += 62
	icone_ui("fragmento", Vector2(LARG / 2 - 78, y + 16), 34)
	escrever_esq("+%d fragmentos" % int(premio_fim * clampf(t_fim * 1.6, 0, 1)), Vector2(LARG / 2 - 54, y + 24), 22, Color8(255, 190, 176))
	var nota := ""
	var cor_n := OURO
	if tipo_partida == "irmaos" and venceu:
		if irmao_premio != "":
			nota = tx("Você ganhou a %s! Para usar ou trocar, abra a Loja.") % tx(item_loja(irmao_premio)["nome"])
		else:
			nota = "Uma vez por dia, o prêmio é maior."
			cor_n = CINZA
	elif bonus_res == "ok":
		nota = "Bônus: a torre ficou de pé! (+%d)" % premio_bonus
	elif bonus_res == "caiu":
		nota = "Bônus: a torre caiu"
		cor_n = CINZA
	elif bonus_res == "risco":
		nota = "Pote do risco: %d fragmentos (cair = perde metade)" % risco_pote
	elif bonus_res == "risco_caiu":
		nota = "Ficou com metade do pote"
		cor_n = CINZA
	elif not venceu and sugere_melhorar():
		nota = tx("Você tem %d fragmentos. Fique mais forte antes de tentar de novo!") % int(prog["fragmentos"])
		cor_n = Color8(255, 214, 130)
	elif not venceu:
		nota = DICAS_DERROTA[(capitulo + onda) % DICAS_DERROTA.size()]
		cor_n = Color8(205, 196, 216)
	if nota != "":
		texto_quebrado(nota, Vector2(48, y + 42), LARG - 96, 14, cor_n, 2, true)
	if zanga > 0:
		var tz := tx("Raiva do Cisma: +%d%% de dano na próxima tentativa") % int(round(RAIVA_PASSO * 100 * zanga))
		var wz := minf(LARG - 120, fonte.get_string_size(tz, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x)
		icone_ui("fogueira", Vector2(LARG / 2 - wz / 2 - 8, pn.end.y - 27), 24 + 2 * sin(tempo * 6))
		escrever_caber(tz, Vector2(LARG / 2 + 10, pn.end.y - 26), 15, Color8(255, 140, 110), LARG - 120)
	if nova_cronica and venceu and tipo_partida == "capitulo":
		botao_ic(ret_cronica_nova(), "Ler a crônica nova", ROXO, "cronicas")
	var t_botao := "Início" if final else ("Próximo capítulo" if venceu else "Tentar de novo")
	if tipo_partida == "abismo":
		t_botao = "Tentar de novo"
	elif tipo_partida == "irmaos":
		t_botao = "Jogar de novo" if venceu else "Tentar de novo"
	elif tipo_partida == "desafio":
		t_botao = "Início"
	elif bonus_res == "risco":
		t_botao = "Guardar e seguir"
	botao(botoes()["denovo"], t_botao, VERMELHO, true, true)
	if sugere_melhorar():
		botao_ic(botoes()["mundos"], "Melhorias", OURO, "melhorias", true)
		selo(botoes()["mundos"].position + Vector2(botoes()["mundos"].size.x - 6, 5), 22)
	else:
		botao(botoes()["mundos"], "Mundos" if tipo_partida == "capitulo" else ("Família" if tipo_partida == "irmaos" else "Modos"), AZUL, true, false)
	if venceu and pode_arriscar():
		botao(botoes()["arriscar"], "Arriscar mais uma onda", OURO, true, false)


func ret_cronica_nova() -> Rect2:
	return Rect2(LARG / 2 - 110, ALT / 2 + (282 if pode_arriscar() else 222), 220, 42)


# Tem fragmentos para gastar e caiu (ou ainda está nas primeiras melhorias): o
# botão azul vira "Melhorias".
func sugere_melhorar() -> bool:
	return tipo_partida == "capitulo" and pode_melhorar() and (estado == "derrota" or estado == "vitoria" and nivel_kravenox() <= 3)


var t_fim := 0.0
const DICAS_DERROTA := [
	"Dica: junte dois poderes iguais para subir de nível.",
	"Dica: poderes que combinam, lado a lado, ligam uma corrente de luz e ficam mais fortes.",
	"Dica: gaste os fragmentos em Melhorias antes de tentar de novo.",
	"Dica: guarde a Fúria para a hora do chefe.",
	"Dica: quadros com rachadura de fogo dão +50% de dano.",
	"Dica: Cristal de Vida e Escudo seguram as últimas fases.",
]


func desenhar_escolha() -> void:
	draw_rect(TELA, Color(0.02, 0.01, 0.04, 0.88))
	var b := botoes()
	var ops: Array = escolha["opcoes"]
	var y: float = b["esc0"].position.y - 140
	var txt := str(escolha.get("texto", ""))
	placa9("fita", Rect2(30, y - 28, LARG - 60, 54), 18)
	letreiro(str(escolha["titulo"]), Vector2(LARG / 2, y - 1), 23, 340)
	if txt != "":
		var ht := altura_texto(txt, LARG - 72, 16)
		texto_quebrado(txt, Vector2(36, y + 36 + clampf((84 - ht) / 2, 0, 16 if ht < 30 else 84)), LARG - 72, 16 if ht < 100 else 14, Color8(238, 230, 214), 6, true)
	for i in ops.size():
		var op: Dictionary = ops[i]
		var r: Rect2 = b["esc%d" % i]
		var sombria: bool = op.get("sombria", false)
		var cor := VERMELHO if sombria else OURO
		var ap := apertado(r)
		placa9("cartao_sangue" if sombria else "cartao_ouro", r.grow(-2) if ap else r.grow(1), 17, Color(0.8, 0.8, 0.8) if ap else Color.WHITE)
		var c := r.position + Vector2(52, r.size.y / 2)
		draw_texture_rect(ui("botao_redondo"), Rect2(c - Vector2(37, 37), Vector2(74, 74)), false)
		brilho_suave(c, 40, cor, 0.7 + 0.2 * sin(tempo * 3 + i))
		if escolha["tipo"] == "bencao":
			icone_ui(ICONE_BENCAO.get(str(op.get("id", "")), "estrelaOuro"), c, 44)
		elif escolha["tipo"] == "hab":
			icone(str(op["icone"]), c, 0.72)
		else:
			icone_escolha(str(op["id"]), c)
		var h_op := 26.0 + altura_texto(str(op["desc"]), r.size.x - 118, 15)
		var y_op := r.position.y + (r.size.y - h_op) / 2
		escrever_esq(encurtar(op["nome"], fonte_titulo, 18, r.size.x - 116), Vector2(r.position.x + 102, y_op + 16), 18, Color8(255, 170, 160) if sombria else Color8(255, 220, 140), fonte_titulo)
		texto_quebrado(str(op["desc"]), Vector2(r.position.x + 102, y_op + 27), r.size.x - 118, 15, BRANCO, 3)
		if sombria:
			escrever("SOMBRIA", Vector2(r.end.x - 54, r.position.y + 16), 11, Color8(255, 110, 110), true, fonte_titulo)


func icone_escolha(id: String, c: Vector2) -> void:
	icone_ui({"livro": "livro", "seguir": "cronicas", "elite": "caveira", "fogueira": "fogueira", "descansar": "fogueira"}.get(id, "essencia"), c, 46)


# Ícone de cada bênção.
const ICONE_BENCAO := {"furia": "espada", "couro": "escudo", "ganancia": "essencia", "ligeiro": "corrida", "certeiro": "cacada", "barganha": "vender",
	"cantos": "modos", "espelho": "ecos", "vampiro": "coracao", "troca": "dado", "pacto_sangue": "pactos", "avareza": "baus", "frenesi": "fogueira"}


# Texto em várias linhas, alinhado à esquerda (ou centralizado). Devolve a altura usada.
func texto_quebrado(t: String, p: Vector2, largura: float, tam: int, cor: Color, max_linhas := 12, centro := false) -> float:
	t = tx(t)
	var palavras := t.split(" ")
	var linhas := []
	var atual := ""
	for w in palavras:
		var tenta := (atual + " " + w).strip_edges()
		if fonte.get_string_size(tenta, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > largura and atual != "":
			linhas.append(atual)
			atual = w
		else:
			atual = tenta
	if atual != "":
		linhas.append(atual)
	if linhas.size() > max_linhas:
		linhas = linhas.slice(0, max_linhas)
		linhas[-1] = encurtar(linhas[-1] + " …", fonte, tam, largura)
	var alt := tam * 1.3
	for i in linhas.size():
		if centro:
			escrever(linhas[i], Vector2(p.x + largura / 2, p.y + i * alt + tam * 0.5), tam, cor, false)
		else:
			draw_string(fonte, Vector2(p.x, p.y + (i + 1) * alt - tam * 0.3), linhas[i], HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)
	return linhas.size() * alt


# Correntes de luz entre quadros vizinhos que combinam.
func desenhar_sinergias() -> void:
	if not liberou("sinergias"):
		return
	var n := ROTA.size()
	for p in n:
		var i: int = ROTA[p]
		var j: int = ROTA[(p + 1) % n]
		if j == i:
			continue
		var a = quadros[i]
		var b = quadros[j]
		if a == null or b == null:
			continue
		var nome := nome_sinergia(a["id"], b["id"])
		if nome == "":
			continue
		var pa := centro_quadro(i)
		var pb := centro_quadro(j)
		var meio := (pa + pb) / 2
		var pulsa := 0.6 + 0.4 * sin(tempo * 4 + i)
		draw_line(pa.lerp(pb, 0.3), pa.lerp(pb, 0.7), Color(ROXO, 0.35 * pulsa), 9, true)
		draw_line(pa.lerp(pb, 0.3), pa.lerp(pb, 0.7), Color8(230, 200, 255), 2.5, true)
		var d := PackedVector2Array([meio + Vector2(0, -6), meio + Vector2(6, 0), meio + Vector2(0, 6), meio + Vector2(-6, 0)])
		draw_colored_polygon(d, OURO if nome != "Eco" else Color8(230, 200, 255))


func desenhar_terreno(i: int, r: Rect2) -> void:
	var c := r.get_center()
	match terreno[i]:
		"fenda":
			# rachadura em zigue-zague com lava por dentro e "+50%" (era um risco
			# reto que parecia sinal de proibido)
			var u0 := r.size.x / 76.0
			var pts := PackedVector2Array([c + Vector2(-6, -28) * u0, c + Vector2(4, -14) * u0, c + Vector2(-6, -2) * u0,
				c + Vector2(6, 10) * u0, c + Vector2(-2, 20) * u0, c + Vector2(4, 30) * u0])
			var calor := 0.6 + 0.25 * sin(tempo * 3 + i)
			brilho_suave(c, 30 * u0, Color8(255, 90, 40), 0.5 * calor)
			draw_polyline(pts, Color8(30, 10, 10), 9 * u0, true)
			draw_polyline(pts, Color(Color8(255, 90, 40), calor), 4 * u0, true)
			draw_polyline(pts, Color8(255, 220, 140), 1.5, true)
			escrever("+50%", c + Vector2(-14, -22) * u0 + Vector2(-4, 0), int(13 * u0), Color8(255, 170, 110), true)
		"altar":
			draw_arc(c, r.size.x * 0.36, 0, TAU, 30, Color(OURO, 0.45), 2, true)
			for k in 4:
				var a := k * TAU / 4 + tempo * 0.5
				draw_circle(c + Vector2.from_angle(a) * r.size.x * 0.36, 2.5, Color(OURO, 0.8))
		"maldita":
			# 15/11: era um X roxo, que parecia "erro" ou "bloqueado". Agora é
			# uma pedra escura rachada com um cristal de essência e "+1".
			var u := r.size.x / 76.0
			var pedra := PackedVector2Array()
			for k in 9:
				var a := k * TAU / 9 - PI / 2
				var raio := (27.0 + 4.0 * sin(k * 2.7)) * u
				pedra.append(c + Vector2(0, 6 * u) + Vector2(cos(a) * raio * 1.1, sin(a) * raio * 0.8))
			draw_colored_polygon(pedra, Color8(38, 30, 48))
			var borda := pedra.duplicate()
			borda.append(pedra[0])
			draw_polyline(borda, Color8(70, 56, 86), 2, true)
			# rachaduras com brilho roxo pulsando
			var luz := 0.55 + 0.3 * sin(tempo * 2.5 + i)
			var r1 := PackedVector2Array([c + Vector2(-8, -6) * u, c + Vector2(0, 4) * u, c + Vector2(-4, 14) * u, c + Vector2(4, 24) * u])
			var r2 := PackedVector2Array([c + Vector2(0, 4) * u, c + Vector2(12, 8) * u, c + Vector2(20, 2) * u])
			for rr in [r1, r2]:
				draw_polyline(rr, Color(ROXO, luz * 0.5), 5, true)
				draw_polyline(rr, Color8(210, 160, 255), 1.5, true)
			# cristal de essência saindo da pedra, com "+1"
			cristal(c + Vector2(-16, -20) * u, 10 * u)
			escrever("+1", c + Vector2(18, -22) * u, int(16 * u), Color8(220, 180, 255), true)


func desenhar_topo() -> void:
	sombra_do_topo(160)
	botao_voltar(botoes()["voltar"])
	var t := "FASE %d/%d" % [maxi(onda, 1) if estado == "onda" else mini(onda + 1, FASES), FASES]
	if onda > FASES or bonus_pendente:
		t = "BÔNUS"
	if em_risco:
		t = "RISCO %d" % risco_n
	elif tipo_partida == "abismo":
		t = "ONDA %d" % (onda if estado == "onda" else onda + 1)
	var w := fonte_titulo.get_string_size(tx(t), HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	escrever_esq(t, Vector2(LARG - 14 - w, 32), 14, BRANCO, fonte_titulo)
	var tit_txt := tx("PESADELO · ") if pesadelo_ativo() else ""
	tit_txt += tx("CAP. %d") % capitulo + " · " + tx(CAPITULOS[capitulo - 1]).to_upper()
	if tipo_partida == "abismo":
		tit_txt = tx("ABISMO · RECORDE ") + num_grande(recorde_dano_ao_vivo())
	elif tipo_partida == "irmaos":
		tit_txt = tx(irmao_def(irmao_mapa).get("cheio", irmao_def(irmao_mapa)["nome"])).to_upper() + " · " + tx(irmao_def(irmao_mapa)["mapa"]).to_upper()
	elif tipo_partida == "desafio":
		tit_txt = tx("DESAFIO · ") + tx(regra_desafio()["nome"]).to_upper()
	var tit := encurtar(tit_txt, fonte_titulo, 13, LARG - 86 - w)
	escrever_esq(tit, Vector2(60, 32), 13, Color8(250, 214, 140), fonte_titulo)
	if tipo_partida == "abismo":
		desenhar_trilha_abismo()
		desenhar_dano_abismo()
	else:
		desenhar_trilha_fases()
	# essência
	placa9("barra", Rect2(12, 87, 118, 40), 10)
	icone_ui("essencia", Vector2(35, 106), 32)
	escrever_esq(str(essencia), Vector2(54, 115), 23, BRANCO)
	barra_vida(Rect2(136, 87, LARG - 136 - 114, 40))
	botao(botoes()["vel"], "x%d" % vel_jogo, OURO, true, vel_jogo > 1)
	var bs: Rect2 = botoes()["som"]
	botao(bs, "", OURO)
	icone_ui("mudo" if mudo else "som", bs.get_center(), 24)


# Barra de vida: moldura, vida, a vida que acabou de sair (clara) e o escudo (azul).
func barra_vida(r: Rect2) -> void:
	placa9("barra", r, 10)
	var d := Rect2(r.position + Vector2(5, 5), r.size - Vector2(10, 11))
	var fr := clampf(hp / hp_max, 0, 1)
	var fv := clampf(hp_vis / hp_max, 0, 1)
	if fv > fr:
		draw_rect(Rect2(d.position, Vector2(d.size.x * fv, d.size.y)), Color(1, 0.86, 0.72, 0.75))
	if fr > 0:
		var perigo := fr < 0.3
		var pul := 0.5 + 0.5 * sin(tempo * 9) if perigo else 0.0
		degrade(Rect2(d.position, Vector2(d.size.x * fr, d.size.y)), Color8(236, 60, 58).lerp(Color8(255, 170, 120), pul * 0.6), Color8(126, 14, 24))
		draw_rect(Rect2(d.position, Vector2(d.size.x * fr, d.size.y * 0.32)), Color(1, 1, 1, 0.17))
	for k in range(1, 4):
		draw_rect(Rect2(d.position.x + d.size.x * k / 4.0 - 0.5, d.position.y, 1, d.size.y), Color(0, 0, 0, 0.35))
	if escudo > 0:
		degrade(Rect2(d.position + Vector2(0, d.size.y - 7), Vector2(d.size.x * clampf(escudo / hp_max, 0, 1), 7)), Color8(170, 215, 255), Color8(60, 120, 230))
	var tv := "%d / %d" % [int(ceilf(maxf(0, hp))), int(hp_max)]
	if escudo > 0:
		tv += "  +%d" % int(escudo)
	escrever_caber(tv, r.get_center() + Vector2(8, -1), 17, BRANCO, r.size.x - 40)
	icone_ui("coracao", Vector2(r.position.x + 5, r.get_center().y - 1), 28 * (1.0 + (0.12 * sin(tempo * 9) if fr < 0.3 else 0.0)))


func desenhar_trilha_fases() -> void:
	var y := 62.0
	var x0 := 64.0
	var x1 := LARG - 84.0
	draw_line(Vector2(x0, y), Vector2(x1 + 40, y), Color(0, 0, 0, 0.75), 7)
	draw_line(Vector2(x0, y), Vector2(x1 + 40, y), Color8(70, 52, 60), 3)
	var feito_x := x0 + (x1 - x0) * clampf((onda - 1) / float(FASES - 1), 0, 1)
	if onda > 1:
		draw_line(Vector2(x0, y), Vector2(feito_x, y), VERMELHO, 3.5)
	var no_bonus := onda > FASES or bonus_pendente
	if no_bonus:
		draw_line(Vector2(x1, y), Vector2(x1 + 40, y), OURO, 3.5)
	for o in range(1, FASES + 1):
		var p := Vector2(x0 + (x1 - x0) * (o - 1) / (FASES - 1), y)
		var feita := o < onda or (o == onda and estado != "onda")
		var atual := o == onda and estado == "onda"
		var tam := 26.0 if o == FASES else 21.0
		if atual:
			brilho_suave(p, 26, VERMELHO, 1.6)
			tam += 2.0 + sin(tempo * 6)
		draw_texture_rect(ui("medalha_atual" if atual else ("medalha_feito" if feita else "medalha_trancado")), Rect2(p - Vector2(tam, tam) / 2, Vector2(tam, tam)), false)
		if o == FASES:
			icone_ui("caveira", p, tam * 0.58, Color.WHITE if atual or feita else Color(0.6, 0.55, 0.65))
		elif feita:
			icone_ui("certo", p, tam * 0.5)
		else:
			escrever(str(o), p, 11, BRANCO if atual else Color8(180, 170, 190), true)
	var pe := Vector2(x1 + 44, y)
	if onda > FASES and estado == "onda":
		brilho_suave(pe, 28, OURO, 1.4)
	icone_ui("torre", pe, 27, Color.WHITE if no_bonus else Color(0.45, 0.42, 0.5))


# A laje de pedra do caminho (assets/ui). A versão vazia já traz o "+" roxo.
func textura_laje(vazia: bool) -> Texture2D:
	return ui("laje_vazia" if vazia else "laje")


func desenhar_quadro(i: int) -> void:
	var r := ret_quadro(i)
	var q = quadros[i]
	var sel := selec == ["quadro", i]
	var luz: float = brilho[i] / 0.35
	if faixa_lajes() == null:
		draw_texture_rect(textura_laje(q == null and terreno[i] != "maldita"), r.grow(4), false, cor_da_pedra())
	elif q == null and terreno[i] == "":
		# quadro vazio: a runa de "ponha um poder aqui", na luz do mundo
		var luz_m: Color = LUZ_MUNDO[mapa_da_tela() - 1] if caminho_atual() == "" else CAMINHOS[caminho_atual()][1]
		var rr := TAM * 0.30
		brilho_suave(r.get_center(), TAM * 0.50, Color(0.03, 0.02, 0.05), 1.0)
		draw_texture_rect_region(tex_clima(), Rect2(r.get_center() - Vector2(rr, rr), Vector2(rr, rr) * 2), Rect2(11 * 64, 0, 64, 64), Color(luz_m.lightened(0.15), 0.80 + 0.14 * sin(tempo * 1.8 + i)))
	if terreno[i] != "":
		desenhar_terreno(i, r)
	if apagados.has(i):
		brilho_suave(r.get_center(), 62, Color8(90, 40, 170), 1.2)
	if cruzamento(i):
		# cruzamento: o Kravenox passa aqui duas vezes por volta
		draw_line(r.position + Vector2(6, r.size.y / 2), r.end - Vector2(6, r.size.y / 2), Color(OURO, 0.18), 3)
		draw_line(r.position + Vector2(r.size.x / 2, 6), r.end - Vector2(r.size.x / 2, 6), Color(OURO, 0.18), 3)
		caixa(Rect2(r.end - Vector2(30, r.size.y - 4), Vector2(26, 18)), Color(0.1, 0.07, 0.02, 0.9), 5, 1, OURO)
		escrever("×2", r.end - Vector2(17, r.size.y - 13), 12, OURO, false)
	var mol := moldura_atual()
	if mol != "" and q != null:
		desenhar_moldura(mol, r.grow(1))
	var lend: bool = q != null and q.get("lend", false)
	if lend:
		brilho_suave(r.get_center(), 62, OURO, 0.7 + 0.3 * sin(tempo * 3))
		caixa(r.grow(1), Color(0, 0, 0, 0), 7, 2, OURO, false)
	if luz > 0:
		caixa(r.grow(1), Color(0, 0, 0, 0), 7, 3, Color(ROXO, luz), false)
		brilho_suave(r.get_center(), 60, ROXO, luz)
	if sel or (vender and q != null):
		caixa(r.grow(3), Color(0, 0, 0, 0), 8, 3, OURO if sel else VERMELHO, false)
	var c := r.get_center()
	if q == null:
		pass   # o "+" roxo já vem na imagem da laje vazia
	elif not (not arrasto.is_empty() and arrasto["moveu"] and arrasto["de"] == "quadro" and arrasto["i"] == i):
		if apagados.has(i):
			icone_ui(q["id"], c + Vector2(0, -4), 52, Color(0.22, 0.18, 0.3))
			icone_ui("abismo", c + Vector2(0, -4), 40, Color(1, 1, 1, 0.75), -tempo * 2.5)
		elif q["id"] == "fonte" and fonte_seca(i):
			icone_ui("fonte", c + Vector2(0, -4), 52, Color(0.42, 0.40, 0.48))   # já rendeu o que podia nesta fase
		else:
			if faixa_lajes() != null:
				brilho_suave(c + Vector2(0, -2), TAM * 0.62, Color(0.03, 0.02, 0.05), 1.5)
			icone(q["id"], c + Vector2(0, -4), 0.95)
		if lend:
			# coroa dourada: poder lendário
			var cc := c + Vector2(0, -TAM / 2 + 8)
			poli([cc + Vector2(-12, 5), cc + Vector2(-12, -5), cc + Vector2(-6, 0), cc + Vector2(0, -8), cc + Vector2(6, 0), cc + Vector2(12, -5), cc + Vector2(12, 5)], OURO, 1.2)
		# nível em marcas douradas
		var n: int = q["nv"]
		for k in n:
			var p := Vector2(c.x + (k - (n - 1) / 2.0) * 11, r.end.y - 12)
			draw_colored_polygon(PackedVector2Array([p + Vector2(0, -6), p + Vector2(5.4, 0), p + Vector2(0, 6), p + Vector2(-5.4, 0)]), TINTA)
			draw_colored_polygon(PackedVector2Array([p + Vector2(0, -4.4), p + Vector2(3.9, 0), p + Vector2(0, 4.4), p + Vector2(-3.9, 0)]), OURO if n < NIVEL_MAX else Color8(255, 120, 90))
			draw_colored_polygon(PackedVector2Array([p + Vector2(0, -4.4), p + Vector2(3.9, 0), p + Vector2(-3.9, 0)]), Color(1, 1, 1, 0.4))


func poli(pts: Array, cor: Color, borda := 0.0, cor_borda := Color(0, 0, 0, 0.85)) -> void:
	var p := PackedVector2Array(pts)
	draw_colored_polygon(p, cor)
	if borda > 0:
		p.append(p[0])
		draw_polyline(p, cor_borda, borda, true)


func icone(iid: String, c: Vector2, e: float) -> void:
	var cor: Color = ITENS[iid]["cor"]
	brilho_suave(c, 36 * e, cor, 0.9)
	var gira := 0.0
	var sobe := 0.0
	if iid == "fonte":
		sobe = sin(tempo * 2.2 + c.x) * 1.5
	elif iid == "raio":
		gira = sin(tempo * 7 + c.x) * 0.03
	icone_ui(iid, c - Vector2(0, sobe), 58 * e, Color.WHITE, gira)
	if iid == "fonte":
		for k in 3:
			var a := tempo * 1.5 + k * TAU / 3
			draw_circle(c + Vector2(cos(a), sin(a) * 0.5) * 24 * e, 1.8 * e, Color(1, 0.9, 1, 0.8))


# ============================================================ o caminho de cada mundo (24/12)
# O Rone reparou que "nos mundos não mudaram muita coisa": eram os mesmos quadros cinza em
# todos, por cima da pintura escurecida. Agora cada mundo tem a laje dele, esculpida em 3D
# (ferramentas/esculpir/lajes.py), o seu clima e o cenário mais à mostra. 20 a 22 são os
# mapas dos irmãos: a Árvore Branca, o Eclipse e a Primeira Cidade.
const LUZ_MUNDO := [Color8(186, 120, 255), Color8(130, 240, 150), Color8(170, 190, 255), Color8(255, 160, 80), Color8(214, 170, 255),
	Color8(90, 220, 255), Color8(190, 236, 255), Color8(170, 180, 210), Color8(200, 180, 255), Color8(224, 160, 255),
	Color8(255, 220, 130), Color8(255, 208, 110), Color8(255, 100, 70), Color8(255, 214, 140), Color8(110, 210, 255),
	Color8(190, 210, 255), Color8(210, 246, 140), Color8(150, 216, 255), Color8(236, 250, 150), Color8(150, 222, 255),
	Color8(204, 140, 255), Color8(255, 220, 120), Color8(110, 240, 170), Color8(255, 190, 170)]
# [desenho, quantos, cor, menor, maior, anda x, anda y, balanço, gira, pisca, força] (ferramentas/esculpir/clima.py)
const CLIMA := [
	[[1, 14, Color8(176, 100, 255), 10, 20, 4, -24, 14, 0, 1, 0.9], [0, 5, Color8(110, 60, 190), 120, 200, 7, 0, 20, 0, 0, 0.16]],
	[[0, 16, Color8(150, 255, 160), 9, 18, 6, -5, 34, 0, 2, 1.0], [3, 6, Color8(96, 140, 60), 12, 18, 9, 26, 26, 1, 0, 0.75]],
	[[0, 6, Color8(120, 150, 230), 130, 220, 12, 0, 16, 0, 0, 0.17], [0, 14, Color8(200, 212, 255), 5, 9, 9, 11, 14, 0, 1, 0.7]],
	[[1, 20, Color8(255, 130, 44), 8, 18, 12, -48, 20, 0, 1, 1.0], [0, 10, Color8(150, 134, 130), 7, 12, 16, 22, 18, 0, 0, 0.5]],
	[[0, 18, Color8(228, 200, 255), 6, 13, 3, -10, 18, 0, 2, 0.9], [6, 4, Color8(255, 220, 150), 12, 20, 0, -6, 10, 0, 2, 0.8]],
	[[6, 10, Color8(120, 230, 255), 12, 22, 0, -24, 12, 0, 2, 0.9], [0, 12, Color8(80, 190, 255), 6, 12, 0, -36, 8, 0, 1, 0.8]],
	[[2, 26, Color8(240, 250, 255), 8, 17, -18, 50, 24, 1, 0, 0.9]],
	[[10, 26, Color8(170, 184, 214), 26, 40, -46, 430, 0, 0, 0, 0.42], [1, 7, Color8(255, 80, 50), 7, 12, 8, -30, 16, 0, 1, 0.8]],
	[[9, 10, Color8(206, 194, 255), 11, 21, 3, -9, 14, 1, 1, 0.8], [6, 8, Color8(236, 230, 255), 8, 15, 0, -4, 6, 0, 2, 0.8]],
	[[1, 12, Color8(255, 120, 50), 8, 16, 8, -42, 18, 0, 1, 1.0], [1, 12, Color8(110, 196, 255), 8, 16, -8, -42, 18, 0, 1, 1.0]],
	[[6, 7, Color8(196, 140, 255), 11, 20, 4, -9, 16, 0, 2, 0.9], [6, 7, Color8(96, 240, 206), 11, 20, -4, -7, 16, 0, 2, 0.9], [0, 8, Color8(255, 220, 120), 6, 12, 2, -10, 20, 0, 2, 0.9]],
	[[0, 18, Color8(255, 210, 110), 6, 12, 0, -14, 16, 0, 2, 0.95], [6, 6, Color8(255, 230, 160), 12, 20, 0, -8, 10, 0, 2, 0.9]],
	[[1, 18, Color8(255, 66, 40), 8, 16, -10, -30, 20, 0, 1, 1.0], [0, 9, Color8(120, 34, 30), 8, 14, 12, 20, 18, 0, 0, 0.6]],
	[[4, 8, Color8(246, 230, 192), 16, 26, -14, 20, 38, 1, 0, 0.85], [0, 14, Color8(255, 220, 150), 5, 10, 4, -8, 14, 0, 2, 0.8]],
	[[8, 13, Color8(100, 206, 255), 13, 23, 0, -20, 16, 0, 2, 0.85], [0, 8, Color8(140, 220, 255), 6, 11, 0, -26, 10, 0, 1, 0.7]],
	[[6, 18, Color8(222, 236, 255), 8, 18, 1, 0, 2, 0, 2, 0.95], [10, 2, Color8(210, 226, 255), 60, 90, 170, 230, 0, 0, 0, 0.7]],
	[[3, 8, Color8(158, 206, 96), 12, 19, 14, 16, 28, 1, 0, 0.85], [0, 12, Color8(240, 255, 190), 5, 10, 6, -8, 18, 0, 2, 0.8]],
	[[5, 13, Color8(224, 242, 255), 11, 18, -12, 20, 30, 1, 0, 0.9], [0, 12, Color8(130, 206, 255), 7, 14, 0, -12, 14, 0, 2, 0.9]],
	[[7, 5, Color8(255, 220, 96), 16, 24, 15, -5, 46, 0, 3, 1.0], [3, 7, Color8(150, 206, 80), 11, 17, 10, 18, 26, 1, 0, 0.85], [0, 8, Color8(255, 250, 200), 6, 11, 4, -8, 18, 0, 2, 0.8]],
	[[3, 12, Color8(140, 220, 255), 12, 20, -8, 20, 28, 1, 0, 0.9], [0, 14, Color8(200, 242, 255), 7, 14, 0, -14, 14, 0, 2, 0.95]],
	[[9, 10, Color8(222, 200, 255), 11, 22, 0, -10, 18, 1, 1, 0.85], [1, 14, Color8(168, 80, 255), 8, 16, 0, -34, 14, 0, 1, 1.0]],
	[[0, 18, Color8(255, 226, 140), 7, 14, 0, -18, 14, 0, 2, 0.95], [6, 8, Color8(255, 242, 196), 11, 20, 0, -10, 10, 0, 2, 0.9]],
	[[4, 7, Color8(242, 234, 204), 14, 23, -9, -14, 34, 1, 0, 0.85], [0, 16, Color8(130, 255, 186), 6, 13, 3, -12, 22, 0, 2, 0.95], [6, 6, Color8(255, 226, 150), 10, 18, 0, -8, 10, 0, 2, 0.9]],
	[[0, 5, Color8(200, 140, 170), 130, 210, 8, 0, 18, 0, 0, 0.15], [6, 13, Color8(255, 214, 196), 8, 17, 0, -10, 10, 0, 2, 0.95], [9, 7, Color8(236, 226, 250), 10, 18, -3, 8, 16, 1, 1, 0.8]],
]
const VEU_MUNDO := {4: 0.10, 10: 0.16, 14: 0.12, 15: 0.24, 18: 0.12, 19: 0.20, 20: 0.14, 22: 0.22, 23: 0.18, 24: 0.14}   # quanto a pintura escurece na luta; os outros, 0.06
var tex_lajes := {}
var tex_clima_: Texture2D


# Qual mapa está na tela: 1 a 19 são os mundos; 20 a 24, os da família.
func mapa_da_tela() -> int:
	if tela == "jogo" and tipo_partida == "irmaos":
		return int(irmao_def(irmao_mapa)["w"])
	if tela == "irmaos":
		return int(irmao_aberto()["w"])
	return clampi(mundo_de(cap_do_fundo()), 1, LUZ_MUNDO.size())


# A faixa com as três variações da laje deste mapa. Só a do mapa atual fica na memória.
func faixa_lajes() -> Texture2D:
	var w := mapa_da_tela()
	if caminho_atual() != "":
		w = int(CAMINHOS[caminho_atual()][0])
	if not tex_lajes.has(w):
		tex_lajes.clear()
		var cam := "res://assets/lajes/mundo-%02d.png" % w
		tex_lajes[w] = load(cam) if ResourceLoader.exists(cam) else null
	return tex_lajes[w]


func tex_clima() -> Texture2D:
	if tex_clima_ == null:
		tex_clima_ = load("res://assets/lajes/clima.png")
	return tex_clima_


func desenhar_lajes() -> void:
	var t := faixa_lajes()
	if t == null:
		return
	var u := (TAM + 4.0) / 239.0   # o tampo ocupa 239 dos 320 pontos de cada desenho
	for i in ORDEM_LAJES:
		var k: int = (i * 7 + ANEL[i].x * 3 + ANEL[i].y * 5) % 3
		draw_texture_rect_region(t, Rect2(ret_quadro(i).get_center() - Vector2(160, 160) * u, Vector2(320, 320) * u), Rect2(k * 320, 0, 320, 320))


# O cenário da luta: a pintura do mundo respirando devagar, com o véu mais leve e a névoa na cor dele.
func desenhar_cenario() -> void:
	var w := mapa_da_tela()
	if TELA.size.x > TELA.size.y:
		pintar_fundo()
	else:
		var s := 1.035 + 0.02 * sin(tempo * 0.11)
		var t := TELA.size * s
		cobrir(textura_fundo(), Rect2(TELA.get_center() - t / 2 + Vector2(sin(tempo * 0.07) * 6, cos(tempo * 0.09) * 5), t))
	draw_rect(TELA, Color(0.03, 0.02, 0.06, float(VEU_MUNDO.get(w, 0.06))))
	draw_texture_rect(vinheta, TELA, false, Color(1, 1, 1, 0.75))
	var luz: Color = LUZ_MUNDO[w - 1]
	for k in 2:
		brilho_suave(Vector2(LARG / 2 + sin(tempo * 0.2 + k * 2.6) * 120, ALT * 0.44 + cos(tempo * 0.17 + k) * 90), 190, luz.darkened(0.45), 0.34)


# Partículas do clima. Nada fica guardado: a posição sai do tempo e do número de cada uma.
func desenhar_clima(w: int, area: Rect2, forca := 1.0) -> void:
	var t := tex_clima()
	var j := 0
	for c in CLIMA[w - 1]:
		j += 1
		for k in int(c[1]):
			var h := k * 12.9898 + j * 78.233 + w * 3.7
			var a := absf(fmod(sin(h) * 43758.5453, 1.0))
			var b := absf(fmod(sin(h * 1.7 + 2.3) * 24634.6345, 1.0))
			var vel := 0.6 + 0.8 * b
			var fase := a * TAU
			var x := fposmod(a * area.size.x + float(c[5]) * vel * tempo + float(c[7]) * sin(tempo * (0.5 + b * 0.6) + fase), area.size.x + 60.0) - 30.0
			var y := fposmod(b * area.size.y * 1.37 + float(c[6]) * vel * tempo, area.size.y + 60.0) - 30.0
			var alfa: float = float(c[10]) * forca * clampf(minf(y, area.size.y - y) / 70.0, 0.0, 1.0)
			var s := lerpf(float(c[3]), float(c[4]), b)
			var esc := Vector2(s, s)
			match int(c[9]):
				1:
					alfa *= 0.55 + 0.45 * sin(tempo * (3.0 + b * 3.0) + fase)
				2:
					alfa *= maxf(0.0, 0.35 + 0.65 * sin(tempo * (0.9 + b * 1.1) + fase))
				3:
					esc.x *= 0.35 + 0.65 * absf(sin(tempo * 9.0 + fase))   # asas batendo
			if alfa < 0.02:
				continue
			var p := area.position + Vector2(x, y)
			var orig := Rect2(int(c[0]) * 64, 0, 64, 64)
			if int(c[8]) == 1:
				girar(p, tempo * (0.5 + b) * (1.0 if k % 2 == 0 else -1.0) + fase, Vector2(1, 0.55 + 0.45 * absf(sin(tempo * 1.3 + fase))))
				draw_texture_rect_region(t, Rect2(-esc / 2, esc), orig, Color(c[2], alfa))
				soltar_giro()
			elif int(c[0]) == 10:
				girar(p, -atan2(float(c[5]), float(c[6])))   # risco de chuva ou estrela cadente, na direção em que cai
				draw_texture_rect_region(t, Rect2(-esc / 2, esc), orig, Color(c[2], alfa))
				soltar_giro()
			else:
				draw_texture_rect_region(t, Rect2(p - esc / 2, esc), orig, Color(c[2], alfa))


# Tom da pedra de cada mundo: só para a laje antiga, se faltar a esculpida.
const TOM_PEDRA := [Color(1, 1, 1), Color(0.90, 1.02, 0.86), Color(1.04, 0.92, 0.92), Color(1.08, 0.94, 0.84), Color(1.06, 0.98, 0.84),
	Color(0.90, 0.98, 1.08), Color(0.94, 1.0, 1.08), Color(0.92, 0.90, 0.98), Color(0.94, 0.88, 1.08), Color(1.08, 0.90, 0.84),
	Color(1.0, 0.98, 0.90), Color(0.90, 0.94, 1.10), Color(0.98, 0.90, 0.94), Color(1.06, 0.96, 0.84), Color(0.96, 0.92, 1.06),
	Color(0.86, 0.94, 1.12), Color(1.08, 1.04, 0.98), Color(0.84, 0.98, 1.12), Color(0.88, 1.08, 0.88)]


func cor_da_pedra() -> Color:
	return TOM_PEDRA[clampi(mundo_de(capitulo) - 1, 0, TOM_PEDRA.size() - 1)]


# Setinhas de luz que correm pelo caminho: mostram para onde o Kravenox anda.
func desenhar_sentido() -> void:
	var n := ROTA.size()
	for p in n:
		var a := centro_quadro(ROTA[p])
		var b := centro_quadro(ROTA[(p + 1) % n])
		var onda_l := fmod(tempo * 5.0 - p + n * 10.0, float(n))
		var luz := 0.16 + 0.6 * maxf(0.0, 1.0 - onda_l / 2.5)
		var d := (b - a).normalized()
		var m := (a + b) / 2
		var l := d.orthogonal()
		draw_polyline(PackedVector2Array([m - d * 2.4 + l * 4, m + d * 2.4, m - d * 2.4 - l * 4]), Color(OURO, luz), 2.4, true)


func desenhar_mundo() -> void:
	var k := k_vis
	var itens := []
	desenhar_efeitos_chao()
	for m in monstros:
		itens.append([m["pos"].y, m])
	itens.append([k.y, null])
	if not irmao_atual().is_empty():
		itens.append([irmao_p.y - 2, "irmao"])
	if bonus_ativo() or (estado == "vitoria" and bonus_res in ["ok", "caiu"]):
		itens.append([CENTRO.y + 20, "torre"])
	itens.sort_custom(func(a, b): return a[0] < b[0])
	for it in itens:
		var m = it[1]
		if m == null:
			desenhar_kravenox(k)
		elif m is String:
			if m == "irmao":
				desenhar_irmao_luta()
			else:
				desenhar_torre()
		else:
			desenhar_monstro(m, k)
	desenhar_efeitos()
	desenhar_fala_irmao()


# 24/12: os golpes com arte própria (ferramentas/esculpir/golpes_arte.py). Antes os espinhos e o rasgo eram bolinhas, e o
# esmagamento, um aro fino. O Rone achou "muito zuado", e o golpe em área "não sugere o ataque em área".
func esmagar_chao(p: Vector2, r: float) -> void:
	efeitos.append({"t": "cratera", "p": p, "r": r, "g": randf() * TAU, "vida": 0.85, "max": 0.85})
	for j in (14 if r > 210.0 else 9):
		var a := randf() * TAU
		efeitos.append({"t": "pedra", "p": p + Vector2(cos(a), sin(a) * 0.6) * randf_range(10, 30), "v": Vector2(cos(a) * randf_range(50, 190), -randf_range(170, 360)), "k": j % 3,
			"g": randf() * TAU, "vg": randf_range(-9.0, 9.0), "tam": randf_range(13, 25), "chao": p.y + sin(a) * 44.0, "vida": 0.9})


func mover_pedra(e: Dictionary, dt: float) -> void:
	e["v"].y += 980.0 * dt
	e["p"] += e["v"] * dt
	e["g"] += e["vg"] * dt
	if e["p"].y > e["chao"] and e["v"].y > 0:
		e["p"].y = e["chao"]
		e["v"] = Vector2(e["v"].x * 0.45, e["v"].y * -0.28)
		e["vg"] *= 0.4


# O que fica no chão, por baixo dos personagens.
func desenhar_efeitos_chao() -> void:
	for e in efeitos:
		if e["t"] != "cratera":
			continue
		var f: float = 1.0 - clampf(e["vida"] / e["max"], 0, 1)
		var r: float = e["r"]
		var abre := 1.0 - pow(1.0 - minf(1.0, f * 5.0), 3.0)
		brilho_suave(e["p"], r * 1.1 * abre, Color8(255, 116, 30), 1.2 * (1.0 - f))
		var lado := r * 1.8 * (0.55 + 0.45 * abre)
		girar(e["p"], e["g"])
		draw_texture_rect(ui("fx_rachadura"), Rect2(-lado / 2, -lado / 2, lado, lado), false, Color(1, 1, 1, clampf((1.0 - f) * 1.7, 0, 1)))
		soltar_giro()
		# a onda anda até o limite exato da área do golpe
		var ondaf := minf(1.0, f * 1.8)
		if ondaf < 1.0:
			var lo := r * 2.27 * (0.18 + 0.82 * (1.0 - pow(1.0 - ondaf, 2.2)))
			draw_texture_rect(ui("fx_onda"), Rect2(e["p"] - Vector2(lo, lo) / 2, Vector2(lo, lo)), false, Color(1, 1, 1, 1.0 - ondaf * ondaf))


func desenhar_tiro(t: Dictionary) -> void:
	var some := clampf(t["vida"] * 7.0, 0, 1)
	match str(t.get("tipo", "")):
		"espinho":
			var d: Vector2 = t["v"].normalized()
			var ld := d.orthogonal() * 5.5
			var c: float = 38.0 + t["r"] * 2.0
			var rabo: Vector2 = t["p"] - d * c * 0.42
			draw_polygon(PackedVector2Array([rabo - ld, rabo + ld, rabo - d * 44.0]), PackedColorArray([Color(1.0, 0.24, 0.14, 0.8 * some), Color(1.0, 0.24, 0.14, 0.8 * some), Color(0.7, 0.05, 0.2, 0.0)]))
			var te := ui("fx_espinho")
			var he := c * te.get_height() / te.get_width()
			girar(t["p"], d.angle())
			draw_texture_rect(te, Rect2(-c * 0.56, -he / 2, c, he), false, Color(1, 1, 1, some))
			soltar_giro()
		"rasgo":
			var tr := ui("fx_rasgo")
			var hr: float = 42.0 + t["r"] * 3.0
			var lr := hr * tr.get_width() / tr.get_height()
			brilho_suave(t["p"], hr * 0.75, Color(1.0, 0.12, 0.36), 0.8 * some)
			for j in [2, 1, 0]:
				girar(t["p"] - t["v"] * 0.024 * j, t["v"].angle())
				draw_texture_rect(tr, Rect2(-lr * 0.72, -hr / 2, lr, hr), false, Color(1, 1, 1, [1.0, 0.36, 0.15][j] * some))
				soltar_giro()
		_:
			brilho_suave(t["p"], t["r"] * 3, t["cor"], 1.2)
			draw_circle(t["p"], t["r"], t["cor"])
			draw_circle(t["p"], t["r"] * 0.5, Color(1, 0.9, 0.9, 0.9))


func desenhar_efeitos() -> void:
	# tiros: orbes com brilho
	for t in tiros:
		desenhar_tiro(t)
	for e in efeitos:
		match e["t"]:
			"espinheiro":
				# os espinhos brotam em volta dele, girando, e só então voam
				var f: float = 1.0 - clampf(e["vida"] / e["max"], 0, 1)
				var le := 138.0 * (0.35 + 0.65 * (1.0 - pow(1.0 - f, 3.0)))
				girar(e["p"], f * 0.8)
				draw_texture_rect(ui("ic_espinhos"), Rect2(-le / 2, -le / 2, le, le), false, Color(1, 1, 1, clampf((1.0 - f) * 1.7, 0, 1)))
				soltar_giro()
			"pedra":
				var tp: float = e["tam"]
				girar(e["p"], e["g"])
				draw_texture_rect_region(ui("fx_pedras"), Rect2(-tp / 2, -tp / 2, tp, tp), Rect2(e["k"] * 56, 0, 56, 56), Color(1, 1, 1, clampf(e["vida"] * 4.0, 0, 1)))
				soltar_giro()
			"poeira":
				var a := clampf(e["vida"] / 0.45, 0, 1)
				draw_circle(e["p"], 3.0 + 4.0 * (1.0 - a), Color(0.55, 0.5, 0.6, 0.35 * a))
			"part":
				var a := clampf(e["vida"] / 0.6, 0, 1)
				draw_circle(e["p"], 2.5, Color(ROXO.lightened(0.3), a))
				draw_circle(e["p"], 6, Color(ROXO, a * 0.2))
			"anel":
				var f := clampf(1.0 - e["vida"] / e["max"], 0, 1)
				var rr := lerpf(e["r0"], e["r1"], f)
				draw_arc(e["p"], rr, 0, TAU, 48, Color(e["cor"], (1.0 - f) * 0.35), 9, true)
				draw_arc(e["p"], rr, 0, TAU, 48, Color(e["cor"], 1.0 - f), 2.5, true)
			"lanca":
				# a Lança de Luz do Thornox: um feixe que afina e um clarão onde bate
				var f: float = clampf(e["vida"] / e["max"], 0, 1)
				var dl: Vector2 = (e["b"] - e["a"]).normalized()
				var ld := dl.orthogonal()
				var pt: Vector2 = e["a"].lerp(e["b"], clampf((1.0 - f) * 4.0, 0, 1))
				for cam in [[11.0, 0.30], [5.0, 0.75], [2.0, 1.0]]:
					var cl: Color = e["cor"] if cam[0] > 3 else Color(1, 0.98, 0.88)
					draw_colored_polygon(PackedVector2Array([e["a"] - ld * cam[0] * 0.25 * f, pt - ld * cam[0] * f, pt + dl * 16.0 * f, pt + ld * cam[0] * f, e["a"] + ld * cam[0] * 0.25 * f]), Color(cl, cam[1] * f))
				brilho_suave(e["b"], 46 * (1.4 - f), e["cor"], 1.6 * f)
			"elo":
				# um fio de luz que sai da mão do irmão e chega ao Kravenox, onde ele estiver
				var f: float = 1.0 - clampf(e["vida"] / e["max"], 0, 1)
				var ae: Vector2 = e["a"]
				var be := k_vis + Vector2(0, -10)
				var ce := (ae + be) / 2 + Vector2(0, -minf(90.0, ae.distance_to(be) * 0.35))
				var ant_e := ae
				for j in range(1, 17):
					var u := j / 16.0
					var pe := ae.lerp(ce, u).lerp(ce.lerp(be, u), u)
					var luz_e := clampf(1.0 - absf(u - f * 1.25) * 3.0, 0.0, 1.0)
					if luz_e > 0.0:
						draw_line(ant_e, pe, Color(e["cor"], 0.35 * luz_e), 9.0, true)
						draw_line(ant_e, pe, Color(Color(e["cor"]).lightened(0.5), luz_e), 3.0, true)
					ant_e = pe
			"vazio":
				# as Mãos do Vazio: um buraco escuro que se fecha, com o aro violeta
				var f: float = clampf(e["vida"] / e["max"], 0, 1)
				var rv: float = e["r"] * (0.25 + 0.75 * f)
				brilho_suave(e["p"], rv * 1.25, e["cor"], 0.9 * f)
				brilho_suave(e["p"], rv * 0.9, Color(0.02, 0.0, 0.05), 1.9 * f)
				draw_arc(e["p"], rv * 0.82, 0, TAU, 40, Color(e["cor"], 0.9 * f), 3.0, true)
				for j in 7:
					var ang := j * TAU / 7 + tempo * 5.0
					draw_line(e["p"] + Vector2.from_angle(ang) * rv, e["p"] + Vector2.from_angle(ang + 0.5) * rv * 0.45, Color(e["cor"].lightened(0.4), 0.75 * f), 2.0, true)
			"quinta":
				# a Quinta Marca da Erya: quatro pedras se abrem em cruz, e a dela fica no centro
				var f: float = clampf(e["vida"] / e["max"], 0, 1)
				brilho_suave(e["p"], 64, e["cor"], 1.1 * f)
				for j in 5:
					var c5: Vector2 = e["p"] + (Vector2.ZERO if j == 4 else Vector2.from_angle(j * TAU / 4) * (16.0 + 34.0 * (1.0 - f * f)))
					pedra_da_marca(c5, (10.0 if j == 4 else 7.0) * (0.55 + 0.45 * f), Color(1, 1, 1, f) if j == 4 else Color(e["cor"], f))
			"giro":
				# a lâmina antiga da Mãe: um corte inteiro em volta do Kravenox
				var f: float = 1.0 - clampf(e["vida"] / e["max"], 0, 1)
				var rg: float = minf(e["r"], 190.0) * (0.55 + 0.45 * sqrt(f))
				var ag := -PI / 2 + TAU * 1.05 * f
				var al := 1.0 - f * f
				for cam in [[20.0, 0.22, 1.9], [7.0, 0.65, 1.5], [2.2, 1.0, 1.1]]:
					draw_arc(e["p"], rg, ag - cam[2], ag, 26, Color(e["cor"] if cam[0] > 3 else Color(1, 0.97, 0.94), cam[1] * al), cam[0], true)
				brilho_suave(e["p"] + Vector2.from_angle(ag) * rg, 30, e["cor"], 1.4 * al)
			"troca":
				# o Caos troca dois poderes de lugar: duas pedras se cruzam
				var f: float = 1.0 - clampf(e["vida"] / e["max"], 0, 1)
				var or_: Vector2 = (e["b"] - e["a"]).orthogonal() * 0.22
				for s in [1.0, -1.0]:
					var ini: Vector2 = e["a"] if s > 0 else e["b"]
					var fim_: Vector2 = e["b"] if s > 0 else e["a"]
					var ct: Vector2 = (ini + fim_) / 2 + or_ * s
					var ant := ini
					for j in range(1, 13):
						var u := j / 12.0
						var pq := ini.lerp(ct, u).lerp(ct.lerp(fim_, u), u)
						draw_line(ant, pq, Color(1.0, 0.72, 0.36, (1.0 - f) * 0.9) if s > 0 else Color(0.70, 0.46, 1.0, (1.0 - f) * 0.9), 5.0, true)
						ant = pq
					var ug := minf(1.0, f * 1.5)
					pedra_da_marca(ini.lerp(ct, ug).lerp(ct.lerp(fim_, ug), ug), 9.0 * (1.0 - f * 0.6), Color(1, 0.94, 0.84, 1.0 - f * f))
			"garra":
				# uma varrida rápida em volta dele, que some no fim
				var f: float = 1.0 - e["vida"] / 0.3
				var a0 := -PI / 2 + f * TAU * 0.9
				var alfa := 1.0 - f * f
				var rr: float = e["r"] * (0.75 + 0.25 * f)
				draw_arc(e["p"], rr, a0 - 1.6, a0, 24, Color(0.9, 0.1, 0.1, 0.25 * alfa), 16, true)
				draw_arc(e["p"], rr, a0 - 1.2, a0, 20, Color(1, 0.35, 0.3, 0.7 * alfa), 5, true)
				draw_arc(e["p"], rr, a0 - 0.7, a0, 14, Color(1, 0.9, 0.85, alfa), 2, true)
			"arranhao":
				# três riscos de garra em cima do monstro
				var f: float = clampf(1.0 - e["vida"] / 0.28, 0, 1)
				var dir := Vector2.from_angle(e["a"])
				var lado := dir.orthogonal()
				var alfa := 1.0 if f < 0.6 else (1.0 - f) / 0.4
				var cresce := minf(1.0, f * 3.0)
				for j in 3:
					var o: Vector2 = e["p"] + lado * (j - 1) * 8 - dir * 16
					var fim := o + dir * 32 * cresce
					draw_line(o, fim, Color(0.7, 0.05, 0.08, 0.6 * alfa), 6, true)
					draw_line(o, fim, Color(1, 0.85, 0.8, alfa), 2, true)
			"raio":
				var a: Vector2 = e["a"]
				var b: Vector2 = e["b"]
				var pts := PackedVector2Array([a])
				for j in range(1, 7):
					pts.append(a.lerp(b, j / 7.0) + Vector2(randf_range(-9, 9), randf_range(-9, 9)))
				pts.append(b)
				draw_polyline(pts, Color(ROXO, 0.35), 8, true)
				draw_polyline(pts, Color8(235, 215, 255), 2, true)
	var chefe = null
	for m in monstros:
		if m["chefe"]:
			chefe = m
			break
	if chefe != null:
		barra_chefe(Rect2(44, 134, LARG - 60, 22), chefe, MONSTROS[chefe["tipo"]]["nome"])
	for t in textos:
		var cor: Color = t["cor"]
		cor.a = minf(1.0, t["vida"] * 2)
		var tam: int = t.get("tam", 18)
		var pop := 1.0 + 0.6 * clampf((t["vida"] - 0.65) / 0.15, 0, 1) if tam > 20 else 1.0
		escrever_dentro(t["txt"], t["p"], int(tam * pop), cor)


# Barra de vida dos chefes, com a caveira, o nome e a parte que acabou de sair.
func barra_chefe(r: Rect2, m: Dictionary, nome: String) -> void:
	var fr := clampf(float(m["hp"]) / float(m["hp_max"]), 0, 1)
	m["hp_vis"] = maxf(float(m["hp"]), lerpf(float(m.get("hp_vis", m["hp"])), float(m["hp"]), 0.06))
	placa9("barra", r, 10)
	var d := Rect2(r.position + Vector2(5, 4), r.size - Vector2(10, 9))
	draw_rect(Rect2(d.position, Vector2(d.size.x * clampf(float(m["hp_vis"]) / float(m["hp_max"]), 0, 1), d.size.y)), Color(1, 0.92, 0.85, 0.8))
	var brabo := fr <= 0.33
	degrade(Rect2(d.position, Vector2(d.size.x * fr, d.size.y)), Color8(255, 96, 84) if brabo else Color8(196, 110, 255), Color8(130, 14, 28) if brabo else Color8(82, 26, 150))
	draw_rect(Rect2(d.position, Vector2(d.size.x * fr, d.size.y * 0.32)), Color(1, 1, 1, 0.18))
	for k in range(1, 10):
		draw_rect(Rect2(d.position.x + d.size.x * k / 10.0, d.position.y, 1, d.size.y), Color(0, 0, 0, 0.4))
	icone_ui("caveira", Vector2(r.position.x - 8, r.get_center().y), 34)
	escrever_caber(tx(nome).to_upper(), Vector2(r.get_center().x + 6, r.get_center().y - 1), 13, BRANCO, r.size.x - 40, true, fonte_titulo)


func desenhar_kravenox(k: Vector2) -> void:
	# Mesmo andar da primeira versão: troca de quadro de passo, sem balanço.
	var n := (int(k_anim) % 4) if k_andando else 0
	var nome := "kravenox-passo-%d" % n
	var base := k + Vector2(0, 30)
	sombra_chao(base, 30)
	if k_salto > 0:
		# rastro verde do salto
		for j in 3:
			draw_circle(k + Vector2(-k_dir * (12 + j * 12), -4), 14 - j * 3, Color(VERDE, 0.25 - j * 0.07))
	if k_rapido > 0:
		# riscos de velocidade laranja atrás dele
		var laranja := Color8(255, 150, 60)
		for j in 4:
			var y := -20.0 + j * 11
			var tam := 18.0 + 6 * minf(k_mult, 6.0) + (j % 2) * 8
			var ini := k + Vector2(-k_dir * 18, y)
			draw_line(ini, ini + Vector2(-k_dir * tam, 0), Color(laranja, 0.55), 3, true)
	brilho_suave(k + Vector2(0, -4), 48, cor_forma(), 0.4 + (0.6 * (0.5 + 0.5 * sin(tempo * 8)) if furia >= 100.0 else 0.0))
	desenhar_rastro_skin(k)
	var aura := aura_atual()
	if aura != "":
		desenhar_aura(aura, base - Vector2(0, 3), 78, false)
	if mostra_forma():
		desenhar_costas(base, 0.112, forma_atual())
	var sk3 := tira_da_skin(skin_atual())
	if sk3 != "":
		# um quadro a cada 4 pontos andados: o pé não escorrega, em qualquer velocidade
		if k_andando and passo3d_p != Vector2.INF:
			passo3d = fmod(passo3d + minf(k.distance_to(passo3d_p), 30.0) / 4.0, 8.0)
		passo3d_p = k
		passo_da_skin(sk3, base, 12.0, int(passo3d) if k_andando else 8, k_dir < 0)
	else:
		desenhar_arte(nome, base, 68, k_dir < 0)
	if aura != "":
		desenhar_aura(aura, base - Vector2(0, 3), 78, true)
	var masc := mascote_atual()
	if masc != "":
		# flutua atrás do ombro, um pouco atrasado, como quem segue
		var alvo_m := k + Vector2(-k_dir * 41, -53 + sin(tempo * 2.3) * 5)
		if masc_p == Vector2.INF or masc_p.distance_to(alvo_m) > 160:
			masc_p = alvo_m
		masc_p = masc_p.lerp(alvo_m, 1.0 - exp(-get_process_delta_time() * 6.0))
		desenhar_mascote(masc, masc_p, 47)
	var e := eco_atual()
	if not e.is_empty():
		var pe := pos_eco()
		desenhar_eco(str(e["id"]), pe, 31, 1.1)
	if combo >= 3 and estado == "onda":
		var tc := "COMBO x%d" % combo
		escrever_dentro(tc, k + Vector2(0, -74), 15 + mini(combo, 12), OURO.lerp(VERMELHO, minf(1.0, combo / 15.0)), true, fonte_titulo)
	if k_flash > 0:
		if sk3 != "":
			passo_da_skin(sk3, base, 12.0, int(passo3d) if k_andando else 8, k_dir < 0, Color(3.0, 0.5, 0.5, clampf(k_flash * 4, 0, 0.8)))
		else:
			desenhar_arte(nome, base, 68, k_dir < 0, Color(1, 0.3, 0.3, k_flash * 4), true)


func desenhar_monstro(m: Dictionary, k: Vector2) -> void:
	var info: Dictionary = MONSTROS[m["tipo"]]
	var alt := alt_monstro(m["tipo"])
	var img := img_monstro(m["tipo"])
	var p: Vector2 = m["pos"]
	var t: float = m["anim"]
	var base := p + Vector2(0, alt * 0.4)
	var giro := 0.0
	var esmaga := Vector2.ONE
	var sobe := 0.0
	match info["anda"]:
		"rasteja":
			var s := sin(t * 5)
			esmaga = Vector2(1.0 + 0.07 * s, 1.0 - 0.07 * s)
		"flutua":
			sobe = 10 + sin(t * 3) * 5
			giro = sin(t * 2) * (0.03 if m["chefe"] else 0.06)   # os grandes quase não balançam: pesam mais
		"morde":
			var s := maxf(0.0, sin(t * 6))
			esmaga = Vector2(1.0 + 0.08 * s, 1.0 - 0.05 * s)
			giro = -0.08 * s
		"marcha":
			# Anda firme, inclinado para onde vai, e o peso cai a cada pisada. Antes a figura inteira tombava para um lado e
			# para o outro, "igual João bobo" (Rone, 24/12)
			var f := fmod(t * 1.25, 1.0)
			var peso := exp(-5.0 * f)
			giro = 0.04 if p.x < k.x else -0.04
			esmaga = Vector2(1.0 + 0.022 * peso, 1.0 - 0.026 * peso)
			var lado := 1.0 if fmod(t * 1.25, 2.0) < 1.0 else -1.0
			for j in 3:   # a poeira do pé que pisou
				draw_circle(base + Vector2(lado * alt * 0.15 + (j - 1) * alt * 0.07 * (0.6 + f), -alt * 0.035 * f), alt * (0.028 + 0.030 * f), Color(0.74, 0.70, 0.84, 0.20 * (1.0 - f)))
	var virar := p.x > k.x   # as artes olham para a direita
	if info["anda"] == "gira":
		giro = t * 1.1
		sobe = 8 + sin(t * 2.6) * 4
	sombra_chao(base, alt * 0.42, 0.6)
	if m["chefe"]:
		brilho_suave(p, alt * 0.9, ROXO if m["tipo"] != "thornox" else AZUL, 0.6 + 0.2 * sin(tempo * 2))
	var mod := Color.WHITE
	var luz := AZUL if m["tipo"] == "thornox" else ROXO
	if m["filho"]:
		alt *= 0.75
		if m["tipo"] == "eco":
			mod.a = 0.62
			luz = Color8(190, 170, 255)
	if float(m.get("carga", 0.0)) > 0:
		# a Coisa acende antes de soltar a onda
		var f: float = 1.0 - float(m["carga"]) / 1.1
		brilho_suave(p, 60 + 130 * f, Color8(255, 130, 50), 0.6 + f)
		draw_arc(p, 185, 0, TAU, 48, Color(Color8(255, 150, 70), 0.25 + 0.4 * f), 2.5, true)
	if m["traco"] != "":
		luz = TRACOS[m["traco"]][1]
		brilho_suave(p, alt * 0.8, luz, 0.6)
	contorno(img, base - Vector2(0, sobe), alt, virar, Color(luz, 0.8 if m["traco"] != "" else (0.5 if m["chefe"] else 0.36)), giro, esmaga)
	var r := desenhar_arte(img, base - Vector2(0, sobe), alt, virar, mod, false, giro, esmaga)
	if m["flash"] > 0:
		desenhar_arte(img, base - Vector2(0, sobe), alt, virar, Color(1.0, 0.95, 0.93, 0.66 * clampf(m["flash"] / 0.1, 0.0, 1.0)), true, giro, esmaga)
	if m["sangra"] > 0:
		for j in 2:
			var f := fmod(tempo * 2 + j * 0.5, 1.0)
			draw_circle(p + Vector2(-6 + j * 12, -4 + f * 22), 2.5, Color(0.8, 0.05, 0.1, 1.0 - f))
	if m["tonto"] > 0:
		for j in 3:
			var a := tempo * 6 + j * TAU / 3
			draw_circle(Vector2(p.x, r.position.y - 4) + Vector2(cos(a) * 14, sin(a) * 4), 3, Color8(255, 230, 120))
	if m["traco"] != "":
		escrever(TRACOS[m["traco"]][0], Vector2(p.x, r.position.y - 18), 11, luz, true)
	if m["hp"] < m["hp_max"] and not m["chefe"]:
		var w := 34.0
		var y := r.position.y - 8
		draw_rect(Rect2(p.x - w / 2 - 1, y - 1, w + 2, 5), Color(0, 0, 0, 0.8))
		draw_rect(Rect2(p.x - w / 2, y, w * m["hp"] / m["hp_max"], 3), VERMELHO)


func desenhar_loja() -> void:
	var b := botoes()
	var painel := Rect2(2, LOJA_Y, LARG - 4, ALT - LOJA_Y - 2)
	draw_rect(Rect2(0, LOJA_Y + 14, LARG, TELA.end.y - LOJA_Y), Color8(9, 5, 13))
	placa9("painel", painel, 24)
	placa9("fita", Rect2(LARG / 2 - 84, LOJA_Y - 21, 168, 42), 18)
	letreiro("LOJA", Vector2(LARG / 2, LOJA_Y - 1), 18, 120)
	var ativa := estado == "loja"
	for i in 3:
		var r: Rect2 = b["loja%d" % i]
		var iid = loja[i]
		var esc_sel: bool = selec == ["loja", i]
		if iid == null:
			placa9("cartao", r, 17, Color(0.55, 0.55, 0.6))
			icone_ui("certo", r.get_center() + Vector2(0, -8), 30, Color(0.5, 0.5, 0.55))
			escrever("vendido", r.get_center() + Vector2(0, 22), 14, Color(CINZA, 0.6), false)
			continue
		var custo := preco(iid)
		var pode := essencia >= custo and ativa
		var segura: bool = not arrasto.is_empty() and arrasto["moveu"] and arrasto["de"] == "loja" and arrasto["i"] == i
		var mod := Color.WHITE if pode or esc_sel else Color(0.62, 0.60, 0.68)
		if not ativa:
			mod = Color(0.45, 0.43, 0.5)
		placa9("cartao_ouro" if esc_sel else "cartao", r, 17, mod)
		var cx := r.get_center().x
		escrever_caber(ITENS[iid]["nome"], Vector2(cx, r.position.y + 16), 14, Color(1, 0.95, 0.86, mod.r), r.size.x - 14)
		if not segura:
			icone(iid, Vector2(r.position.x + 38, r.position.y + 54), 0.82)
		texto_quebrado(ITENS[iid]["curta"], Vector2(r.position.x + 66, r.position.y + 30), r.size.x - 74, 12, Color(0.86, 0.82, 0.92, mod.r), 3)
		var pp := Rect2(cx - 36, r.end.y - 34, 72, 27)
		placa9("barra", pp, 10, mod)
		icone_ui("essencia", pp.position + Vector2(20, 13), 21, mod)
		escrever_esq(str(custo), pp.position + Vector2(34, 20), 19, BRANCO if essencia >= custo else Color8(255, 100, 96))
	if desafio_regra_ativa("sem_trocas"):
		botao(b["trocar"], "Sem trocas", CINZA, false)
	else:
		var gratis := trocas_gratis > 0
		var pode_t := ativa and essencia >= custo_troca()
		botao(b["trocar"], "", AZUL, pode_t, gratis)
		var rt: Rect2 = b["trocar"]
		icone_ui("dado", rt.position + Vector2(24, 23), 28, Color.WHITE if pode_t else Color(0.5, 0.5, 0.55))
		escrever_caber("Trocar", rt.position + Vector2(84, 15), 16, BRANCO if pode_t else CINZA, 84)
		if gratis:
			escrever_caber(tx("grátis") + (" ×%d" % trocas_gratis if trocas_gratis > 1 else ""), rt.position + Vector2(84, 33), 13, Color8(150, 240, 180) if ativa else CINZA, 84)
		else:
			icone_ui("essencia", rt.position + Vector2(76, 33), 15)
			escrever_esq(str(custo_troca()), rt.position + Vector2(86, 38), 14, BRANCO if pode_t else CINZA)
	botao(b["lixo"], "", VERMELHO, ativa, vender)
	icone_ui("vender", b["lixo"].position + Vector2(20, 24), 26, Color.WHITE if ativa else Color(0.5, 0.5, 0.55))
	escrever_caber("Vender", b["lixo"].position + Vector2(56, 24), 14, BRANCO if ativa else CINZA, 46)
	var ro: Rect2 = b["onda"]
	if estado == "onda" and liberou("furia"):
		var cheia := furia >= 100.0
		if cheia:
			brilho_suave(ro.get_center(), 130, cor_forma(), 0.8 + 0.5 * sin(tempo * 8))
		barra_cheia(ro, furia / 100.0, cor_forma().lightened(0.25), cor_forma().darkened(0.45))
		icone_ui("fogueira", ro.position + Vector2(26, 23), 32 + (4 * sin(tempo * 8) if cheia else 0.0), Color.WHITE if cheia else Color(0.75, 0.7, 0.75))
		escrever_caber("SOLTAR A FÚRIA!" if cheia else "Fúria %d%%" % int(furia), ro.get_center() + Vector2(14, -1), 18 if cheia else 16, BRANCO, 166, true, fonte_titulo if cheia else null)
	else:
		var t_onda := ("Fase bônus" if bonus_pendente else tx("Iniciar onda %d") % (onda + 1)) if ativa else "Onda em andamento"
		if ativa and em_risco:
			t_onda = tx("Onda de risco %d") % risco_n
		if ativa and monstros.is_empty():
			brilho_suave(ro.get_center(), 120, VERMELHO, 0.35 + 0.2 * sin(tempo * 3))
		botao_ic(ro, t_onda, VERMELHO, "torre" if bonus_pendente else "batalha", true, ativa)
	var dica := "Arraste o item até um quadro" if passo_tutorial() < 0 else ""   # no tutorial, a faixa dourada já diz
	if estado == "onda":
		dica = "Monstros: %d  ·  na fila: %d" % [monstros.size(), fila.size()]
	elif vender:
		dica = "Toque num quadro para vender o item"
	elif not selec.is_empty() and selec[0] == "loja" and loja[selec[1]] != null:
		var it: Dictionary = ITENS[loja[selec[1]]]
		dica = "%s: %s. Toque num quadro." % [it["nome"], it["desc"]]
	elif not selec.is_empty() and selec[0] == "quadro" and quadros[selec[1]] != null:
		var q: Dictionary = quadros[selec[1]]
		dica = "%s nível %d: %s. Toque em outro quadro para mover." % [ITENS[q["id"]]["nome"], q["nv"], ITENS[q["id"]]["desc"]]
		if q.get("lend", false):
			dica = "LENDÁRIO %s: %s." % [LENDARIAS[q["id"]]["nome"], LENDARIAS[q["id"]]["desc"]]
		var sins := sinergias_do(selec[1])
		if not sins.is_empty():
			dica = tx("Combina: %s. ") % ", ".join(sins.map(func(x): return tx(x))) + tx(dica)
	desenhar_dica(dica, Vector2(LARG / 2, LOJA_Y + 32), LARG - 36)


# ============================================================ telas de menu
const MSG_ABERTURA := ["Despertando no Reino Quebrado...", "Ouvindo os ecos do Cisma...", "Juntando a Essência...", "Toque para começar"]
var dura_abertura := 1.8   # no site a página já encheu quase toda a barra: aqui só termina (1,1 s)
var barra_ini := 0.0       # quanto da barra a página de carregamento já tinha enchido
var quadros_vivos := 0     # avisa a página depois do primeiro quadro desenhado
const ORDEM_BESTIARIO := ["larva", "esfera", "verme", "sentinela", "raiz", "eco", "fragmento", "soldado", "servo", "larvamae", "semrosto", "coisa", "devorador", "reivazio", "caos", "primeiro", "thornox"]
const CARD_MUNDO := 168.0
const TOPO_MUNDOS := 118.0


func encurtar(t: String, f: Font, tam: int, largura: float) -> String:
	t = tx(t)
	if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x <= largura:
		return t
	while t.length() > 4 and f.get_string_size(t + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > largura:
		t = t.substr(0, t.length() - 1)
	return t.strip_edges() + "…"


func total_mundos() -> int:
	return (TOTAL_CAPITULOS + CAPS_POR_MUNDO - 1) / CAPS_POR_MUNDO


func rolagem_max() -> float:
	return maxf(0.0, TOPO_MUNDOS + total_mundos() * CARD_ALTO + 100 - ALT)



const MUNDO_NOMES := [
	"A Cratera do Cisma", "A Floresta das Raízes", "O Abismo dos Sinos", "Valdora em Cinzas", "O Olho do Primeiro",
	"A Sala da Fonte", "Além das Montanhas", "O Exército das Sombras", "O Trono do Vazio", "A Guerra dos Mundos",
	"O Primeiro Mundo", "A Porta entre Mundos", "A Cidade dos Espinhos", "A Biblioteca do Fim", "O Livro de Thornox",
	"A Estrada entre as Estrelas", "O Começo Depois do Fim", "A Estrela Azul", "O Mundo Verde",
]
# 22/12: três por dia, sorteadas pela data (antes eram sempre as mesmas).
const MISSOES := [
	{"id": "mortes", "nome": "Espante 150 monstros", "meta": 150, "premio": 6, "ic": "caveira", "desde": 1},
	{"id": "caps", "nome": "Vença 2 capítulos", "meta": 2, "premio": 8, "ic": "batalha", "desde": 1},
	{"id": "bonus", "nome": "Defenda a torre na fase bônus", "meta": 1, "premio": 6, "ic": "torre", "desde": 1},
	{"id": "fusoes", "nome": "Funda poderes 10 vezes", "meta": 10, "premio": 6, "ic": "dado", "desde": 1},
	{"id": "chefes", "nome": "Derrote 3 chefes", "meta": 3, "premio": 8, "ic": "colosso", "desde": 1},
	{"id": "furias", "nome": "Solte a Fúria 3 vezes", "meta": 3, "premio": 6, "ic": "fogueira", "desde": 4},
	{"id": "modos", "nome": "Jogue 2 partidas nos Modos", "meta": 2, "premio": 8, "ic": "modos", "desde": 6},
	{"id": "mortes2", "nome": "Espante 400 monstros", "meta": 400, "premio": 10, "ic": "caveira", "desde": 8},
	{"id": "vida", "nome": "Termine um chefe com meia vida", "meta": 1, "premio": 7, "ic": "coracao", "desde": 3},
]


func missoes_hoje() -> Array:
	var lib := int(prog["liberado"])
	var l := MISSOES.filter(func(m): return lib >= int(m["desde"]))
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("missoes" + hoje())
	var v := []
	while v.size() < 3 and not l.is_empty():
		var k := rng.randi() % l.size()
		if not (str(l[k]["id"]).begins_with("mortes") and v.any(func(x): return str(x["id"]).begins_with("mortes"))):
			v.append(l[k])
		l.remove_at(k)
	return v


func feito_da_missao(ms: Dictionary) -> int:
	var id := "mortes" if ms["id"] == "mortes2" else str(ms["id"])
	return int(missoes_do_dia().get(id, 0))
var tex_mundo := {}
var tex_cartaz := {}
var cap_sel := 0          # capítulo escolhido na tela inicial (0 = o próximo)
var popup := {}           # {"titulo", "texto", "valor", "acao"}
var fila_avisos := []     # prêmios que chegaram com outro aviso na tela: cada um aparece quando o anterior fecha


var mapa_quadro := -1   # no mapa, no máximo uma ilustração carregada por quadro


# O cartaz de cada mundo na lista: a pintura nova com quem aparece nos capítulos dele (ferramentas/loja/quadros.gd). Mundo
# trancado mostra só a paisagem, para não contar quem vem.
func cartaz_do_mundo(w: int, aberto: bool) -> Texture2D:
	if not aberto:
		w = -w
	if not tex_cartaz.has(w):
		if mapa_quadro == Engine.get_process_frames():
			t_parado = 0.0
			return null
		mapa_quadro = Engine.get_process_frames()
		tex_cartaz[w] = load("res://assets/mundos/cartaz-%02d.jpg" % w) if w > 0 else arte_mundo(-w)
	return tex_cartaz[w]


func arte_mundo(w: int) -> Texture2D:
	if not tex_mundo.has(w):
		tex_mundo[w] = load("res://assets/mundos/mundo-%02d.png" % w)
	return tex_mundo[w]


# ------------------------------------------------------------ recompensas da tela inicial
var adiantado := 0.0   # segundos à frente do relógio: só os testes mexem, para ver a loja e o Passe de outros meses


func hoje() -> String:
	if adiantado != 0.0:
		return Time.get_date_string_from_unix_time(int(agora()) + int(Time.get_time_zone_from_system().get("bias", 0)) * 60)
	return Time.get_date_string_from_system()


func agora() -> float:
	return Time.get_unix_time_from_system() + adiantado


func missoes_do_dia() -> Dictionary:
	var m = prog.get("missoes", null)
	if not (m is Dictionary) or m.get("dia", "") != hoje():
		m = {"dia": hoje(), "mortes": 0, "caps": 0, "bonus": 0, "pegas": []}
		prog["missoes"] = m
	return m


func contar_missao(id: String, n := 1) -> void:
	if robo:
		return
	var m := missoes_do_dia()
	m[id] = int(m.get(id, 0)) + n


func missoes_prontas() -> int:
	var m := missoes_do_dia()
	var n := 0
	var pegas := 0
	for ms in missoes_hoje():
		if m["pegas"].has(ms["id"]):
			pegas += 1
		elif feito_da_missao(ms) >= int(ms["meta"]):
			n += 1
	if pegas == 3 and not m["pegas"].has("bau"):
		n += 1
	return n


func presente_disponivel() -> bool:
	return prog.get("presente", "") != hoje()


func valor_presente() -> int:
	return 5 + mundo_de(int(prog["liberado"]))


func valor_fora() -> int:
	# enquanto você está fora, o Kravenox junta fragmentos (até 12 horas)
	var ultimo := float(prog.get("coleta_fora", 0.0))
	if ultimo <= 0 or ultimo > agora() + 120.0:   # nunca coletou, ou o relógio do aparelho esteve adiantado
		prog["coleta_fora"] = agora()
		return 0
	var horas := clampf((agora() - ultimo) / 3600.0, 0.0, 24.0 if comprado("fora24") else 12.0)
	return int(horas * (1.0 + mundo_de(int(prog["liberado"])) / 5.0))


func baus_prontos() -> Array:
	var v := []
	var pegos: Dictionary = prog.get("baus", {})
	for w in range(1, total_mundos() + 1):
		var c1 := mini(w * CAPS_POR_MUNDO, TOTAL_CAPITULOS)
		var completo := true
		for c in range((w - 1) * CAPS_POR_MUNDO + 1, c1 + 1):
			if not feito(c):
				completo = false
		if completo and not pegos.has(str(w)):
			v.append(w)
	return v


func ganhar(n: int, titulo: String) -> void:
	prog["fragmentos"] = int(prog["fragmentos"]) + n
	salvar()
	som("nivel")
	popup = {"titulo": titulo, "texto": "+%d fragmentos" % n, "valor": n, "t": 0.0}


func poder() -> int:
	var p := 100
	for m in MELHORIAS:
		p += nivel_melhoria(m["id"]) * 35
	p += maestria() * 15
	p += prog["feitos"].size() * 12 + prog.get("feitos_p", {}).size() * 20
	return p


# ------------------------------------------------------------ modo pesadelo
func pesadelo_liberado() -> bool:
	return feito(CAPS_POR_MUNDO)   # depois de vencer o mundo 1


func liberado_modo() -> int:
	if modo == "pesadelo":
		var c := int(prog.get("liberado_p", 1))
		while c > 1 and not feito(c):
			c -= 1
		return c
	return int(prog["liberado"])


func capitulo_disponivel(c: int) -> bool:
	if modo == "pesadelo":
		return feito(c) and c <= int(prog.get("liberado_p", 1))
	return c <= int(prog["liberado"])


# ------------------------------------------------------------ botões dos menus
func botoes_menu() -> Dictionary:
	# (a linha da Maestria aparece ou some quando o progresso troca: conta, código, recuperação)
	if not cache_menu.is_empty() and cache_menu.has("melhoria%d" % MELHORIAS.size()) == maestria_visivel():
		return cache_menu
	var b := {}
	cache_menu = b
	var sobra := ALT - ALT_BASE
	b["voltar"] = Rect2(12, 14, 44, 40)
	b["ajustes"] = Rect2(12, 94, 40, 40)
	b["avatar"] = Rect2(10, 8, 76, 76)
	b["kx_formas"] = Rect2(12, 124, 74, 74)
	b["kx_conquistas"] = Rect2(12, 204, 74, 74)
	b["kx_bestiario"] = Rect2(12, 284, 74, 74)
	for i in 4:
		b["kx_carta%d" % i] = Rect2(12 + i * 115, ALT - 290, 111, 200)
	b["normal"] = Rect2(112, 154, 126, 38)
	b["pesadelo"] = Rect2(242, 154, 126, 38)
	b["ant"] = Rect2(20, ALT - 384 + sobra * 0.1, 60, 70)
	b["prox"] = Rect2(400, ALT - 384 + sobra * 0.1, 60, 70)
	b["jogar"] = Rect2(98, ALT - 208, 284, 74)
	# 16/11: coluna da direita mais junta, para não encostar na seta dos capítulos
	# 22/12: nos celulares compridos as colunas abrem um pouco
	var vao := 78.0 + minf(16.0, sobra * 0.07)
	var vao_d := vao if sobra > 40 else 76.6   # na tela curta as quatro cabem juntas, sem encostar na seta
	for k in 4:
		b[["presente", "missoes", "baus", "evento"][k]] = Rect2(LARG - 86, 142 + vao_d * k, 74, 74)
	b["kx_colecao"] = Rect2(12, 128 + 80 * 3 if sobra > 50 else 366.0, 74, 74)
	b["fora"] = Rect2(12, ALT - 292, 80, 74)
	b["irmaos"] = Rect2(LARG - 92, ALT - 292, 80, 74)
	b["loja"] = Rect2(224, 19, 92, 38)
	b["jogos"] = Rect2(58, 95, 122, 38)
	b["online"] = Rect2(185, 95, 96, 38)
	b["passe"] = Rect2(286, 95, 96, 38)
	b["desafio"] = Rect2(12, 196, 74, 74)
	b["abismo"] = Rect2(12, 196 + vao, 74, 74)
	b["pactos"] = Rect2(12, 196 + vao * 2, 74, 74)
	b["kx_grimorio"] = Rect2(LARG - 86, 124, 74, 74)
	b["kx_cronicas"] = Rect2(LARG - 86, 204, 74, 74)
	b["kx_ecos"] = Rect2(LARG - 86, 284, 74, 74)
	for i in CONSTRUCOES.size():
		var ro := ret_linha_obra(i)
		b["obra%d" % i] = Rect2(ro.end.x - 112, ro.get_center().y - 21, 104, 42)
	for i in PACTOS.size():
		b["pacto%d" % i] = Rect2(LARG - 142, 176 + i * 66 + 11, 112, 40)
	for i in ECOS.size():
		b["eco%d" % i] = Rect2(LARG - 146, 150 + i * 120 + 33, 112, 44)
	var y_ver := y_cronica("ver")
	b["cr_ant"] = Rect2(16, y_ver - 3, 64, 56)
	b["cr_prox"] = Rect2(LARG - 80, y_ver - 3, 64, 56)
	b["vibracao"] = Rect2(326, 205, 132, 36)
	b["cenas"] = Rect2(326, 246, 132, 36)
	b["cr_cena"] = Rect2(LARG / 2 - 118, y_ver, 236, 50)
	b["cr_serie"] = Rect2(14, y_cronica("pe"), 288, 46)
	b["cr_rpg"] = Rect2(310, y_cronica("pe"), LARG - 324, 46)
	var nomes := ["melhorias", "acampamento", "inicio", "modos", "mundos", "ajustes_aba"]
	for i in 6:
		b["aba_" + nomes[i]] = Rect2(i * 80, ALT - 82, 80, 82)
	var n_mel := MELHORIAS.size() + (1 if maestria_visivel() else 0)
	for i in n_mel:   # a última, quando aparece, é a Maestria
		b["melhoria%d" % i] = Rect2(346, TOPO_MUNDOS + 24 + i * vao_da_lista(n_mel, 85.0 if n_mel == 7 else 77.0), 112, 44)
	for i in 4:
		b["missao%d" % i] = Rect2(346, 142 + i * 106 + 24, 112, 46)
	b["musica"] = Rect2(186, 129, 214, 30)
	b["efeitos"] = Rect2(186, 168, 214, 30)
	b["idioma"] = Rect2(326, 287, 132, 36)
	var esp_aj := minf(10.0, sobra * 0.05)
	var y_aj := 362.0 + esp_aj
	b["conta_aj"] = Rect2(22, y_aj, 214, 46)
	b["codigo"] = Rect2(244, y_aj, 214, 46)
	b["copiar_prog"] = Rect2(22, y_aj + 54 + esp_aj, 214, 46)
	b["colar_prog"] = Rect2(244, y_aj + 54 + esp_aj, 214, 46)
	y_aj += 154 + esp_aj * 3
	b["ajuda"] = Rect2(22, y_aj, 214, 46)
	b["creditos"] = Rect2(244, y_aj, 214, 46)
	b["privacidade"] = Rect2(22, y_aj + 54 + esp_aj, 214, 46)
	b["apagar"] = Rect2(244, y_aj + 54 + esp_aj, 214, 46)
	b["versao"] = Rect2(120, y_aj + 118 + esp_aj * 2, 240, 44)
	b["instalar"] = Rect2(LARG / 2 - 140, ALT - 136, 280, 44)
	b["teste_max"] = Rect2(LARG / 2 - 150, b["versao"].end.y + 10, 300, 44)
	b["popup_ok"] = Rect2(LARG / 2 - 90, ALT / 2 + 30, 180, 50)
	return b


# Espaço entre as linhas de uma lista de n itens: abre um pouco nas telas altas.
func vao_da_lista(n: int, minimo: float) -> float:
	return clampf((ALT - 86 - TOPO_MUNDOS - 10) / n, minimo, minimo * 1.18)


func cap_atual() -> int:
	var lib := liberado_modo()
	if cap_sel <= 0 or not capitulo_disponivel(cap_sel):
		return lib
	return cap_sel


func abas(p: Vector2, b: Dictionary) -> bool:
	if p.y < ALT - 82:
		return false
	if b["aba_melhorias"].has_point(p):
		ir_para("melhorias")
	elif b["aba_acampamento"].has_point(p):
		if liberou("acampamento"):
			ir_para("acampamento")
		else:
			popup = {"titulo": "ACAMPAMENTO", "texto": "Vença o capítulo 3 para montar o acampamento"}
	elif b["aba_inicio"].has_point(p):
		ir_para("inicio")
	elif b["aba_modos"].has_point(p):
		if liberou("modos"):
			ir_para("modos")
		else:
			popup = {"titulo": "MODOS", "texto": "Vença o capítulo 4 para liberar os modos"}
	elif b["aba_mundos"].has_point(p):
		destaque_cap = 0
		ir_para("mundos")
	elif b["aba_ajustes_aba"].has_point(p):
		ir_para("ajustes")
	return true


func clique_menu(p: Vector2) -> void:
	if tela == "cine":
		if float(cine.get("t", 9.0)) > 0.4:   # um toque pula a abertura
			acabar_cine()
		return
	var b := botoes_menu()
	if not popup.is_empty():
		if popup.has("t") and float(popup["t"]) < 0.25:
			return   # a janela acabou de aparecer: este toque era para o que estava embaixo
		var ac: Array = popup.get("acao", [])
		var ra: Rect2 = popup.get("ra", Rect2())
		fechar_popup()
		if ac.size() == 2 and ra.has_point(p):
			acao_popup(str(ac[1]))
		return
	if not ficha.is_empty():
		clique_ficha(p)   # a ficha cobre a tela toda, até a barra de baixo
		return
	if skin_ganha_t > 0.3:
		skin_ganha_t = 0.3   # tocar fecha a janela da skin nova
		return
	if tela == "modos" and modo_aberto != "":
		clique_janela_modo(p)
		return
	match tela:
		"abertura":
			if t_tela >= dura_abertura and novato() and Rect2(LARG / 2 - 110, ALT - 92, 220, 44).has_point(p):
				abrir_conta()
				return
			if t_tela >= dura_abertura:
				som("gema")
				if falta_ver_cine() or not novato() and Rect2(LARG / 2 - 110, ALT - 92, 220, 44).has_point(p):
					comecar_cine()
				else:
					sair_da_abertura()
			return
		"duelo":
			if b["voltar"].has_point(p):
				sair_duelo()
				ir_para("online" if online_disponivel() else "modos")
				return
		"ranking", "ordem", "sugestoes":
			if b["voltar"].has_point(p):
				perfil_aberto = {}
				ir_para("online")
				return
		"leitura":
			if b["voltar"].has_point(p):
				ir_para(leitura_volta)
				return
			if leitura == "privacidade" and Rect2(LARG / 2 - 130, ALT - 150, 260, 46).has_point(p):
				abrir_link(LINK_PRIVACIDADE if idioma == "pt" else LINK_PRIVACIDADE.replace("privacidade.html", "privacy.html"))
				return
		"colecao":
			if b["voltar"].has_point(p):
				ir_para("kravenox")
				return
		"evento", "passe":
			if b["voltar"].has_point(p):
				ir_para("inicio")
				return
		"irmaos":
			if b["voltar"].has_point(p) and not irmao_janela:
				ir_para("inicio")
				return
			if clique_irmaos(p):
				return
		"mundos", "melhorias", "missoes", "ajustes", "kravenox", "acampamento", "pactos", "modos", "loja", "jogos", "online":
			if b["voltar"].has_point(p):
				ir_para("inicio")
				return
		"formas", "conquistas", "grimorio", "cronicas", "ecos", "bestiario":
			if b["voltar"].has_point(p):
				ir_para("kravenox")
				return
			if tela == "formas" and clique_formas(p):
				return
	if tela != "abertura" and abas(p, b):
		return
	match tela:
		"inicio":
			var c := cap_atual()
			if b["avatar"].has_point(p):
				ir_para("kravenox")
				return
			if estreia() and not (b["jogar"].has_point(p) or b["ajustes"].has_point(p) or b["avatar"].has_point(p) or b["pesadelo"].has_point(p)):
				return
			for id_b in DEPOIS_DE:
				if not aparece(id_b) and b[id_b].has_point(p):
					return   # botão que ainda não apareceu
			if b["loja"].has_point(p):
				ir_para("loja")
			elif b["jogos"].has_point(p):
				ir_para("jogos")
			elif b["online"].has_point(p) and online_disponivel():
				reenviar_pendentes()
				ir_para("online")
			elif b["jogar"].has_point(p):
				som("gema")
				comecar_capitulo(c)
			elif b["desafio"].has_point(p) and liberou("desafio"):
				tentar_desafio()
			elif b["abismo"].has_point(p) and liberou("abismo"):
				som("gema")
				comecar_abismo()
			elif b["pactos"].has_point(p) and liberou("pactos"):
				ir_para("pactos")
			elif b["irmaos"].has_point(p) and liberou("irmaos"):
				irmao_sel = ""
				irmao_ver = 0
				ir_para("irmaos")
			elif b["ajustes"].has_point(p):
				ir_para("ajustes")
			elif b["normal"].has_point(p):
				modo = "normal"
				cap_sel = 0
				prog["modo"] = modo
				salvar()
			elif b["pesadelo"].has_point(p):
				if pesadelo_liberado():
					modo = "pesadelo"
					cap_sel = 0
					prog["modo"] = modo
					salvar()
				else:
					popup = {"titulo": "PESADELO", "texto": "Vença o Mundo 1 para liberar"}
			elif b["ant"].has_point(p):
				var n := c - 1
				while n >= 1 and not capitulo_disponivel(n):
					n -= 1
				if n >= 1:
					cap_sel = n
			elif b["prox"].has_point(p):
				if c + 1 <= TOTAL_CAPITULOS and capitulo_disponivel(c + 1):
					cap_sel = c + 1
			elif b["presente"].has_point(p):
				if presente_disponivel():
					# sequência de dias: cresce a cada dia seguido; faltar um dia volta duas casas
					var seq := int(prog.get("seq", 0))
					seq = (seq % 7) + 1 if prog.get("presente", "") == ontem() else maxi(1, seq - 1)
					prog["seq"] = seq
					prog["presente"] = hoje()
					var v := int(round(valor_presente() * (1.0 + 0.25 * (seq - 1)))) + (30 if seq == 7 else 0)
					ganhar(v * (2 if festa() else 1), "PRESENTE · DIA %d DE 7" % seq)
					contar_festa()
				else:
					popup = {"titulo": "PRESENTE DO DIA", "texto": "Volte amanhã para outro presente"}
			elif b["evento"].has_point(p):
				som("gema")
				ir_para("evento")
			elif b["passe"].has_point(p):
				som("gema")
				rol_passe = 0.0
				ir_para("passe")
			elif b["missoes"].has_point(p):
				ir_para("missoes")
			elif b["baus"].has_point(p):
				var bs := baus_prontos()
				if baus_estrela() > 0:
					abrir_bau_estrela()
				elif bs.is_empty():
					var te := total_estrelas()
					popup = {"titulo": "BAÚS", "texto": tx("Baú do mundo: vença os 4 capítulos de um mundo.") + " " + tx("Baú das Estrelas: junte %d estrelas (faltam %d). Cada capítulo dá até 3: vencer, terminar o chefe com metade da vida e defender a torre.") % [ESTRELAS_POR_BAU, ESTRELAS_POR_BAU - te % ESTRELAS_POR_BAU]}
				else:
					var w: int = bs[0]
					if not prog.has("baus"):
						prog["baus"] = {}
					prog["baus"][str(w)] = true
					ganhar(10 + 2 * w, "BAÚ DO MUNDO %d" % w)
					for e in ECOS:
						if int(e["bau"]) == w:
							popup["extra"] = "Novo companheiro: %s!" % e["nome"]
							if str(prog.get("eco", "")) == "":
								prog["eco"] = e["id"]
								salvar()
			elif b["fora"].has_point(p):
				var v := valor_fora()
				if v > 0:
					prog["coleta_fora"] = agora()
					ganhar(v, "VIGÍLIA DO KRAVENOX")
				else:
					popup = {"titulo": "VIGÍLIA DO KRAVENOX", "texto": "Enquanto você está longe, o Kravenox fica de vigília e junta os fragmentos que encontra (até %d horas)." % (24 if comprado("fora24") else 12)}
		"mundos":
			if p.y < TOPO_MUNDOS:
				return
			for c in range(1, TOTAL_CAPITULOS + 1):
				if no_capitulo_card(c).distance_to(p) < 32:
					if capitulo_disponivel(c):
						som("gema")
						comecar_capitulo(c)
					else:
						som("dano")
					return
		"melhorias":
			if maestria_visivel() and b["melhoria%d" % MELHORIAS.size()].has_point(p):
				if comprar_maestria():
					festejar_compra(Rect2(12, b["melhoria%d" % MELHORIAS.size()].position.y - 18, LARG - 24, 73), "+1% de vida e de dano")
				else:
					som("dano")
				return
			for i in MELHORIAS.size():
				if b["melhoria%d" % i].has_point(p):
					if comprar_melhoria(i):
						festejar_compra(Rect2(12, b["melhoria%d" % i].position.y - 18, LARG - 24, 80), MELHORIAS[i]["desc"])
					else:
						som("dano")
					return
		"kravenox":
			if b["kx_grimorio"].has_point(p):
				ir_para("grimorio")
			elif b["kx_cronicas"].has_point(p):
				cron_cap = 0
				ir_para("cronicas")
			elif b["kx_ecos"].has_point(p):
				ir_para("ecos")
			elif b["kx_colecao"].has_point(p):
				ir_para("colecao")
			elif b["kx_formas"].has_point(p):
				ir_para("formas")
			elif b["kx_conquistas"].has_point(p):
				ir_para("conquistas")
			elif b["kx_bestiario"].has_point(p):
				ir_para("bestiario")
			else:
				for i in 4:
					if b["kx_carta%d" % i].has_point(p):
						var idx := indice_melhoria(CARTAS_KX[i])
						if comprar_melhoria(idx):
							festejar_compra(b["kx_carta%d" % i], MELHORIAS[idx]["desc"])
						else:
							som("dano")
						return
		"conquistas":
			if p.y < TOPO_MUNDOS:
				return
			if conq_desce() > 0.0 and ret_pegar_tudo().has_point(p):
				pegar_conquistas()
				return
			if ordem_conq.size() != CONQUISTAS.size():
				ordenar_conquistas()
			for i in CONQUISTAS.size():
				if ret_conquista(i).has_point(p):
					var c: Dictionary = CONQUISTAS[ordem_conq[i]]
					var pegas: Dictionary = prog.get("conquistas", {})
					if progresso_conquista(c) >= int(c["meta"]) and not pegas.has(c["id"]):
						pegas[c["id"]] = true
						prog["conquistas"] = pegas
						lento.erase("conquistas")
						ganhar(int(c["premio"]), "CONQUISTA!")
					return
		"missoes":
			var m := missoes_do_dia()
			var hj := missoes_hoje()
			if b["missao3"].has_point(p) and hj.all(func(x): return m["pegas"].has(x["id"])) and not m["pegas"].has("bau"):
				m["pegas"].append("bau")
				if not skins_faltando().is_empty():
					prog["chance_skin"] = mini(100, chance_skin() + 3)
				ganhar(10 + mundo_de(int(prog["liberado"])), "BAÚ DAS MISSÕES")
				if not skins_faltando().is_empty():
					popup["extra"] = "+3% de chance de skin no baú das fases"
				return
			for i in hj.size():
				var ms: Dictionary = hj[i]
				if b["missao%d" % i].has_point(p) and feito_da_missao(ms) >= int(ms["meta"]) and not m["pegas"].has(ms["id"]):
					m["pegas"].append(ms["id"])
					contar_total("missoes")
					ganhar(int(ms["premio"]) + mundo_de(int(prog["liberado"])) / 2, "MISSÃO CUMPRIDA")
					return
		"loja":
			clique_loja(p)
		"beta":
			clique_beta(p)
		"duelo":
			clique_duelo(p)
		"online":
			clique_online(p)
		"ranking":
			clique_ranking(p)
		"ordem":
			clique_ordem(p)
		"colecao":
			clique_colecao(p)
		"passe":
			clique_passe(p)
		"jogos":
			for i in JOGOS_NOSSOS.size():
				if ret_jogo(i).has_point(p):
					som("gema")
					abrir_link(JOGOS_NOSSOS[i]["url"])
					return
		"modos":
			var lista := lista_modos()
			if modo_aberto != "":
				clique_janela_modo(p)
				return
			if p.y < TOPO_MUNDOS:
				return
			for i in lista.size():
				if ret_modo(i).has_point(p):
					if int(prog["liberado"]) >= int(lista[i]["desde"]):
						som("gema")
						if lista[i]["id"] == "duelo":
							ir_para("duelo")
						elif lista[i]["id"] == "irmaos":
							irmao_ver = 0
							ir_para("irmaos")
						elif lista[i]["id"] in MODOS_COM_NIVEL:
							modo_aberto = lista[i]["id"]
						else:
							comecar_modo(lista[i]["id"])
					else:
						som("dano")
					return
		"acampamento":
			for i in CONSTRUCOES.size():
				if b["obra%d" % i].has_point(p):
					if comprar_obra(i):
						obra_foco = i
						t_foco_obra = tempo
						obra_nova = true
						var po := no_camp(LUGAR_OBRA[CONSTRUCOES[i]["id"]])
						festejar_compra(Rect2(clampf(po.x - 95, 10, LARG - 200), po.y - 92, 190, 84), "%s · nível %d" % [CONSTRUCOES[i]["nome"], nivel_obra(CONSTRUCOES[i]["id"])])
					else:
						som("dano")
					return
			var qual := obra_em(p)
			if qual < 0:
				for i in CONSTRUCOES.size():
					if ret_linha_obra(i).has_point(p):
						qual = i
			if qual >= 0:
				obra_foco = qual
				t_foco_obra = tempo
				obra_nova = false
				som("toque")
		"pactos":
			for i in PACTOS.size():
				if b["pacto%d" % i].has_point(p):
					var pc: Dictionary = prog.get("pactos", {})
					pc[PACTOS[i]["id"]] = not bool(pc.get(PACTOS[i]["id"], false))
					prog["pactos"] = pc
					salvar()
					som("gema")
					return
		"ecos":
			for i in ECOS.size():
				if b["eco%d" % i].has_point(p) and eco_liberado(ECOS[i]):
					prog["eco"] = "" if str(prog.get("eco", "")) == ECOS[i]["id"] else ECOS[i]["id"]
					salvar()
					som("gema")
					return
		"cronicas":
			var lista := cronicas()
			if lista.is_empty():
				return
			var k := clampi(lista.find(cron_cap), 0, lista.size() - 1)
			if b["cr_ant"].has_point(p):
				mudar_cronica(-1)
			elif b["cr_prox"].has_point(p):
				mudar_cronica(1)
			elif b["cr_cena"].has_point(p) or (p.y > TOPO_MUNDOS and p.y < y_cronica("ver") - 130.0):   # tocar na imagem também abre
				abrir_cena(lista[k], true)
			elif b["cr_serie"].has_point(p) and lista.size() > 1:
				assistir_historia(serie_parada() if serie_parada() > 0 else lista[0])
			elif ret_rpg(lista.size()).has_point(p):
				for jg in JOGOS_NOSSOS:
					if str(jg["url"]).ends_with("/rpg/"):
						abrir_link(jg["url"])
			else:
				for i in lista.size():
					if ret_quadro_cron(i).grow(3).has_point(p):
						if lista[i] != cron_cap:
							cron_cap = lista[i]
							som("gema")
						return
		"bestiario":
			for i in ORDEM_BESTIARIO.size():
				var tipo: String = ORDEM_BESTIARIO[i]
				if p.y > TOPO_MUNDOS and ret_bicho(i).has_point(p) and prog["vistos"].has(tipo):
					var n := int(prog.get("abates", {}).get(tipo, 0))
					var nv := nivel_caca(tipo)
					popup = {"titulo": MONSTROS[tipo]["nome"].to_upper(), "texto": DESC_MONSTROS[tipo], "bicho": tipo, "abates": n, "caca": nv,
						"meta": [10, 50, 100, 100][nv]}
					som("gema")
					return
		"ajustes":
			if instala != "" and b["instalar"].has_point(p):
				instalar_jogo()
			elif b["codigo"].has_point(p):
				pedir_codigo()
			elif b["idioma"].has_point(p):
				trocar_idioma()
			elif b["copiar_prog"].has_point(p):
				copiar_progresso()
			elif b["colar_prog"].has_point(p):
				colar_progresso()
			elif b["conta_aj"].has_point(p):
				if conta() != "":
					ir_para("online")
				elif online_disponivel():
					abrir_conta()
			elif b["ajuda"].has_point(p):
				abrir_leitura("ajuda")
			elif b["creditos"].has_point(p):
				abrir_leitura("creditos")
			elif b["privacidade"].has_point(p):
				abrir_leitura("privacidade")
			elif b["teste_max"].has_point(p) and (em_teste() or bool(prog.get("admin", false))):
				if em_teste():
					desligar_teste()
				elif await confirmar("Personagem de teste", "Abre tudo e põe o Kravenox no nível máximo, para procurar erros. O seu progresso de verdade fica guardado e volta quando você apagar o personagem.", "Criar"):
					ligar_teste()
			elif b["versao"].has_point(p) and (OS.is_debug_build() or bool(prog.get("admin", false))):
				# 22/12: o modo de teste da loja é só da conta do dono (antes, 7 toques
				# liberavam tudo que é pago para qualquer pessoa)
				toques_versao += 1
				if toques_versao >= 7:
					toques_versao = 0
					prog["teste_compras"] = not bool(prog.get("teste_compras", false))
					salvar()
					popup = {"titulo": "MODO DE TESTE DA LOJA", "texto": "Ligado: a loja mostra os preços e as compras são de mentira. Nada é cobrado." if prog["teste_compras"] else "Desligado."}
			elif b["cenas"].has_point(p):
				prog["cenas"] = not cenas_ligadas()
				salvar()
				som("gema")
			elif b["vibracao"].has_point(p):
				vibracao_ligada = not vibracao_ligada
				prog["vibracao"] = vibracao_ligada
				salvar()
				if vibracao_ligada:
					Input.vibrate_handheld(60)
			elif arrastar_volume(p):
				som("gema")
				guardar_volumes()
			elif b["apagar"].has_point(p):
				apagar_progresso()


# ------------------------------------------------------------ personagem de teste no máximo (25/12)
# O Rone: "pega o meu char e deixa ele no lvl máximo, que aí consigo entrar em tudo e procurar erros" e "depois a gente deleta ele".
# Só a conta do dono vê o botão. O progresso de verdade vai para um arquivo à parte (e já está na conta); enquanto o teste está
# ligado, nada é mandado para a conta nem para os rankings. Apagar o personagem traz o progresso de volta como estava.
const ARQUIVO_ANTES := "user://antes-do-teste.json"
const CODIGO_TESTE := "1339af9d471178f9d9e2c9aba7008f05a09282cb0a9bb7f246aa614c3c2c6072"   # impressão digital do código do dono, para quando ele não estiver na conta


func em_teste() -> bool:
	return liga(prog.get("teste_max", false))


func aviso_do_teste() -> bool:
	if em_teste():
		popup = {"titulo": "PERSONAGEM DE TESTE", "texto": "Primeiro apague o personagem de teste (nos Ajustes). O seu progresso de verdade volta como estava."}
	return em_teste()


func progresso_antes_do_teste() -> Dictionary:
	var l := [ler_save(ARQUIVO_ANTES)]
	if OS.has_feature("web"):
		var t = JavaScriptBridge.eval("(function(){try{return localStorage.getItem('kx_antes_do_teste')||''}catch(e){return ''}})()")
		var d = JSON.parse_string(str(t)) if str(t) != "" else null
		if d is Dictionary:
			l.append(d)
	for d in l:
		if d is Dictionary and d.has("feitos") and not liga(d.get("teste_max", false)):
			return d
	return {}


# Tudo aberto e no máximo: capítulos, estrelas, pesadelo, melhorias, acampamento, família, loja...
func progresso_maximo(de: Dictionary) -> Dictionary:
	var d := de.duplicate(true)
	d.erase("partida")
	d["liberado"] = TOTAL_CAPITULOS
	d["liberado_p"] = TOTAL_CAPITULOS
	for k in ["feitos", "feitos_p", "estrelas", "estrelas_p", "bonus", "melhorias", "obras", "vistos", "abates", "baus", "grimorio", "irmaos", "novidades", "compras", "modo_nv"]:
		if not d.get(k, null) is Dictionary:
			d[k] = {}
	for c in range(1, TOTAL_CAPITULOS + 1):
		for k in ["feitos", "feitos_p", "bonus"]:
			d[k][str(c)] = true
		d["estrelas"][str(c)] = 7
		d["estrelas_p"][str(c)] = 7
	for m in MELHORIAS:
		d["melhorias"][m["id"]] = int(m["max"])
	d["melhorias"]["maestria"] = maxi(20, int(d["melhorias"].get("maestria", 0)))
	for o in CONSTRUCOES:
		d["obras"][o["id"]] = int(o["max"])
	for t in MONSTROS:
		d["vistos"][t] = true
		d["abates"][t] = maxi(100, int(d["abates"].get(t, 0)))
	for w in range(1, mundo_de(TOTAL_CAPITULOS) + 1):
		d["baus"][str(w)] = true
	for s in SINERGIAS:
		d["grimorio"]["S:" + str(s["nome"])] = true
	for s in LENDARIAS:
		d["grimorio"]["L:" + str(s)] = true
	for h in IRMAOS:
		d["irmaos"][h["id"]] = {"f": 10, "m": 1, "v": 60, "p": 600, "c": 40, "s": 10}
	for n in NOVIDADES:
		d["novidades"][n["id"]] = true
	for it in LOJA_ITENS:
		if str(it["id"]) != "" and not d["compras"].has(it["id"]):
			d["compras"][it["id"]] = "teste"
	for md in ["horda", "colosso", "refugio", "cacada"]:
		d["modo_nv"][md] = maxi(10, int(d["modo_nv"].get(md, 1)))
	if str(d.get("irmao", "")) == "":
		d["irmao"] = "thornox"
	# os contadores chegam à maior meta de cada conquista, e com eles o Passe e o evento da semana também terminam
	if not d.get("total", null) is Dictionary:
		d["total"] = {}
	for q in CONQUISTAS:
		d["total"][q["tipo"]] = maxi(int(q["meta"]), int(d["total"].get(q["tipo"], 0)))
	d["total"]["vitorias"] = maxi(400, int(d["total"].get("vitorias", 0)))
	d["passe"] = {"t": temporada_idx(), "base": {}, "g": [], "p": []}
	for k in [id_do_passe(), id_do_passe(true)]:
		if not d["compras"].has(k):
			d["compras"][k] = "teste"
	d["evento"] = {"semana": semana_idx(), "base": 0, "feito": false, "visto": false}
	d["irmaos_aviso"] = []
	d["fragmentos"] = 99999
	d["eco_estelar"] = true
	d["soberano"] = true
	d["tutorial"] = true
	d["convite_historia"] = true
	d["notas_vistas"] = NOTAS_VERSAO
	d["teste_max"] = true
	return d


func ligar_teste() -> void:
	if em_teste():
		return
	subir_save(true)   # a conta fica com o progresso de verdade, como ele está agora
	var texto := JSON.stringify(prog)
	var f := FileAccess.open(ARQUIVO_ANTES, FileAccess.WRITE)
	if f:
		f.store_string(texto)
		f.close()
	if OS.has_feature("web"):
		JavaScriptBridge.eval("try{localStorage.setItem('kx_antes_do_teste',%s)}catch(e){}" % JSON.stringify(texto))
	var guardado := progresso_antes_do_teste()
	if int(guardado.get("liberado", 0)) != int(prog["liberado"]) or guardado["feitos"].size() != prog["feitos"].size():
		popup = {"titulo": "PERSONAGEM DE TESTE", "texto": "Não consegui guardar o seu progresso de verdade, então não liguei o teste. Nada mudou."}
		return
	prog = progresso_maximo(prog)
	depois_de_trocar_progresso()
	som("nivel")
	popup = {"titulo": "PERSONAGEM DE TESTE", "texto": "Tudo aberto e no nível máximo. O seu progresso de verdade está guardado, e nada daqui vai para a conta nem para o ranking. Para voltar: Ajustes, Apagar o personagem de teste."}


func desligar_teste() -> void:
	if await confirmar("Apagar o personagem de teste", "O seu progresso de verdade volta como estava antes.", "Apagar"):
		voltar_do_teste()


func voltar_do_teste() -> void:
	var d := progresso_antes_do_teste()
	if d.is_empty():
		# o arquivo sumiu: o progresso de verdade ainda está na conta
		d = {"liberado": 1, "feitos": {}, "conta": prog.get("conta", ""), "token": prog.get("token", ""), "id_jogador": prog.get("id_jogador", ""), "admin": prog.get("admin", false)}
	apagar_saves()
	gravar_save(JSON.stringify(d))
	carregar_progresso()
	if FileAccess.file_exists(ARQUIVO_ANTES):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(ARQUIVO_ANTES))
	if OS.has_feature("web"):
		JavaScriptBridge.eval("try{localStorage.removeItem('kx_antes_do_teste')}catch(e){}")
	depois_de_trocar_progresso()
	som("nivel")
	popup = {"titulo": "PERSONAGEM APAGADO", "texto": tx("O seu progresso voltou: capítulo %d, %d fragmentos.") % [int(prog["liberado"]), int(prog["fragmentos"])]}
	if conta() != "":
		baixar_save(false)


func depois_de_trocar_progresso() -> void:
	fila_avisos = []   # os avisos eram do progresso que saiu
	cap_sel = 0
	modo = "normal"
	cache_menu = {}
	cache_loja = {}
	irmao_sel = ""
	irmao_ver = 0
	familia_pronta = ""
	cena = {}
	salvar()


func apagar_progresso() -> void:
	if em_teste():
		desligar_teste()
		return
	var aviso_ap := "Capítulos, melhorias, fragmentos e skins voltam ao zero. Não dá para desfazer."
	if conta() != "":
		aviso_ap = "Capítulos, melhorias, fragmentos e skins voltam ao zero, também na sua conta. Não dá para desfazer."
	if not await confirmar("Apagar progresso", aviso_ap, "Apagar"):
		return
	var manter := {"conta": prog.get("conta", ""), "token": prog.get("token", ""), "id_jogador": prog.get("id_jogador", ""), "admin": prog.get("admin", false)}
	apagar_saves()
	fila_avisos = []
	carregar_progresso()
	for k in manter:
		if str(manter[k]) != "":
			prog[k] = manter[k]
	salvar()
	subir_save(true, true)   # de propósito: a conta também recomeça
	cap_sel = 0
	modo = "normal"
	cache_menu = {}
	popup = {"titulo": "PROGRESSO APAGADO", "texto": "O jogo começa do capítulo 1"}


# ------------------------------------------------------------ desenho da tela inicial
func botao_icone(r: Rect2, tipo: String, rotulo: String, alerta := false) -> void:
	var ap := apertado(r)
	var mod := Color(0.8, 0.8, 0.8) if ap else Color.WHITE
	var rr := Rect2(r.position + Vector2(1.5, 2), r.size - Vector2(3, 3)) if ap else r
	if rotulo == "":
		draw_texture_rect(ui("botao_redondo"), rr.grow(3), false, mod)
		icone_ui(tipo, rr.get_center(), rr.size.y * 0.62, mod)
		if alerta:
			selo(rr.position + Vector2(rr.size.x - 4, 6))
		return
	draw_texture_rect(ui("lateral"), rr.grow(2), false, mod)
	var c := rr.get_center() + Vector2(0, -9)
	var tam := rr.size.x * 0.60
	match tipo:
		"evento":
			var ev := evento_atual()
			brilho_suave(c, 30, ev["cor"], 0.9)
			# quanto falta: um aro de ouro por trás da ampulheta
			var fr := clampf(float(progresso_evento()) / float(ev["meta"]), 0, 1)
			if fr > 0:
				draw_arc(c, tam * 0.53, 0, TAU, 36, Color(0.0, 0.0, 0.0, 0.55), 5, true)
				draw_arc(c, tam * 0.53, -PI / 2, -PI / 2 + TAU * fr, 36, Color8(255, 196, 96), 3, true)
			icone_ui("evento", c, tam * 0.86, mod)
		"colecao":
			var sk := skin_atual()
			brilho_suave(c, 30, item_loja("skin_" + sk)["cor"] if sk != "" else VERMELHO, 0.8)
			var tk: Texture2D = tex["kravenox"] if sk == "" else textura_skin(sk, "kravenox")
			draw_texture_rect(tk, ret_da_skin(tk, c + Vector2(0, 21), 42), false)
		"ecos":
			var ec := eco_atual()
			brilho_suave(c, 30, ec["cor"] if not ec.is_empty() else Color8(200, 180, 255), 0.9)
			icone_ui("ecos", c, tam, mod)
		"abismo":
			brilho_suave(c, 32, ROXO, 1.0)
			icone_ui("abismo", c, tam, mod, -tempo * 0.5)
		"desafio":
			brilho_suave(c, 32, Color8(255, 160, 60), 0.9)
			icone_ui("desafio", c, tam * 1.05, mod, sin(tempo * 0.6) * 0.12)
		"fora", "missoes", "presente", "baus", "formas", "conquistas", "bestiario", "pactos", "grimorio", "cronicas", _:
			var luz: Color = {"fora": ROXO, "missoes": AZUL, "pactos": VERMELHO, "grimorio": ROXO, "bestiario": ROXO, "formas": cor_forma()}.get(tipo, OURO)
			brilho_suave(c, 30, luz, 0.7)
			var pula := absf(sin(tempo * 3.0)) * 3.0 if alerta and tipo in ["presente", "baus"] else 0.0
			icone_ui(tipo, c - Vector2(0, pula), tam, mod)
	escrever_caber(rotulo, Vector2(rr.get_center().x, rr.end.y - 11), 12, BRANCO, rr.size.x - 10)
	if alerta:
		selo(rr.position + Vector2(rr.size.x - 5, 6))


func desenhar_abas() -> void:
	desenhar_cortinas()
	draw_rect(Rect2(0, ALT - 78, LARG, TELA.end.y - ALT + 79), Color8(9, 5, 13))
	draw_texture_rect(ui("abas"), Rect2(0, ALT - 86, LARG, 86), false)
	var b := botoes_menu()
	var itens := [["aba_melhorias", "Melhorias", "melhorias"], ["aba_acampamento", "Acampamento", "acampamento"],
		["aba_inicio", "Batalha", "inicio"], ["aba_modos", "Modos", "modos"], ["aba_mundos", "Mundos", "mundos"], ["aba_ajustes_aba", "Ajustes", "ajustes"]]
	for it in itens:
		var r: Rect2 = b[it[0]]
		var ativo: bool = tela == it[2]
		if ativo:
			draw_texture_rect(ui("aba_ativa"), Rect2(r.position + Vector2(0, -4), Vector2(80, 86)), false)
		var c := r.get_center() + Vector2(0, -9 - (3 if ativo else 0))
		var trancada: bool = it[2] in ["modos", "acampamento"] and not liberou(it[2])
		var mod := Color.WHITE if ativo else Color(0.62, 0.58, 0.68)
		if apertado(r):
			mod = Color(0.9, 0.85, 0.8)
		if trancada:
			mod = Color(0.32, 0.30, 0.38)
		if ativo:
			brilho_suave(c, 40, Color8(255, 150, 70), 0.9)
		icone_ui({"inicio": "batalha", "ajustes": "engrenagem"}.get(it[2], it[2]), c, 42 if ativo else 34, mod)
		if trancada:
			icone_ui("cadeado", c + Vector2(12, 9), 18)
		escrever_caber(it[1], Vector2(r.get_center().x, r.end.y - 15), 12, Color8(255, 226, 170) if ativo else Color8(170, 160, 182), 76, true)
		if it[2] == "melhorias" and pode_melhorar() or it[2] == "acampamento" and not trancada and pode_construir():
			selo(r.position + Vector2(r.size.x - 18, 14), 19)
	desenhar_voos()
	transicao()


# Cada tela aparece saindo do escuro, bem rápido.
func transicao() -> void:
	if t_tela < 0.16:
		draw_rect(TELA, Color(0.02, 0.01, 0.03, 1.0 - t_tela / 0.16))


# O desenho que vai no alto de cada aviso (antes eram caixas quase vazias, só com uma linha). Quando o aviso dá uma coisa da
# loja, ele traz "item" e mostra a própria coisa; quando dá fragmentos, "valor".
const ICONE_AVISO := {"A HISTÓRIA ATÉ AQUI": "cronicas", "A HISTÓRIA DO LIVRO": "livro", "SAIR": "voltar", "ACAMPAMENTO": "acampamento", "MODOS": "modos", "PESADELO": "caveira", "PRESENTE DO DIA": "presente",
	"BAÚS": "baus", "VIGÍLIA DO KRAVENOX": "fora", "MODO DE TESTE DA LOJA": "loja", "TESTE DA LOJA": "loja", "PERSONAGEM DE TESTE": "engrenagem", "PERSONAGEM APAGADO": "recomecar", "PROGRESSO APAGADO": "recomecar",
	"DESAFIO DO DIA": "desafio", "FESTA DE FIM DE ANO": "presente", "BAÚ DO DIA": "baus", "COMPRA DE TESTE": "loja", "TRILHA PAGA LIBERADA": "passe", "COMPRA": "loja", "RESTAURAR COMPRAS": "loja",
	"CÓDIGO INVÁLIDO": "fechar", "PROGRESSO CARREGADO": "celular", "CÓDIGO DE PRESENTE": "presente", "DUELO AO VIVO": "duelo", "ORDEM": "ordem", "CONTA": "internet", "SUGESTÃO": "livro", "PASSARAM VOCÊ!": "trofeu",
	"PROGRESSO RECUPERADO": "celular", "PROGRESSO DE VOLTA!": "celular", "TRILHA PAGA": "passe", "EXCLUIR CONTA": "internet", "CONTA EXCLUÍDA": "certo", "INSTALADO": "certo"}


func icone_do_aviso() -> String:
	for k in ["valor", "lista", "bicho", "forma", "irmao", "item"]:
		if popup.has(k):
			return ""
	return str(popup.get("ic", ICONE_AVISO.get(str(popup["titulo"]), "")))


func desenhar_popup() -> void:
	if popup.is_empty():
		desenhar_skin_ganha()   # skin ganha no Passe, num evento ou numa conquista: mostra o desenho
		return
	popup["t"] = float(popup.get("t", 0.0)) + minf(get_process_delta_time(), 0.05)
	var t := float(popup["t"])
	draw_rect(TELA, Color(0, 0, 0, 0.68 * clampf(t * 6, 0, 1)))
	# a janela cresce ao abrir, passando um pouquinho do tamanho
	var f := clampf(t / 0.22, 0, 1)
	var esc := 0.7 + 0.3 * (1.0 + 2.2 * pow(f - 1.0, 3) + 1.2 * pow(f - 1.0, 2))
	var meio := Vector2(LARG / 2, ALT / 2)
	base_tr = Transform2D(0.0, Vector2(esc, esc), 0.0, meio - meio * esc)
	soltar_giro()
	var premio: bool = popup.has("valor")
	var linhas := 0.0
	if not premio:
		linhas = altura_texto(str(popup["texto"]), LARG - 124, 16)
	var lista: Array = popup.get("lista", [])
	var ic_a := icone_do_aviso()
	var alt := 236.0 if premio else clampf(linhas + 138, 164, 430) + (70.0 if ic_a != "" else 0.0)
	if popup.has("item"):
		alt = linhas + 138 + 166
	if not lista.is_empty():
		alt = 112.0
		for l in lista:
			alt += alto_da_linha(l, LARG - 72)
	if popup.has("bicho"):
		alt = linhas + 366.0
	if popup.has("forma"):
		alt = 372.0
	if popup.has("irmao"):
		alt = 432.0
	var r := Rect2(36, ALT / 2 - alt / 2, LARG - 72, alt)
	if premio or popup.has("forma") or popup.has("irmao") or popup.has("item"):
		# raios de luz girando atrás do prêmio
		for k in 10:
			var a := tempo * 0.5 + k * TAU / 10
			var p0 := meio + Vector2.from_angle(a - 0.12) * 260
			var p1 := meio + Vector2.from_angle(a + 0.12) * 260
			draw_polygon(PackedVector2Array([meio, p0, p1]), PackedColorArray([Color(OURO, 0.34), Color(OURO, 0), Color(OURO, 0)]))
	placa9("painel", r, 24)
	var ft := Rect2(LARG / 2 - 172, r.position.y - 22, 344, 46)
	placa9("fita", ft, 18)
	escrever_caber(popup["titulo"], ft.get_center() + Vector2(0, -1), 18, Color8(255, 226, 160), 290, true, fonte_titulo)
	if premio:
		var a := clampf(t * 3 - 0.3, 0, 1)
		var cy := r.position.y + 96
		brilho_suave(Vector2(LARG / 2, cy), 90 * a, VERMELHO, 1.2)
		var n := int(int(popup["valor"]) * clampf(t * 1.8 - 0.3, 0, 1))
		icone_ui("fragmento", Vector2(LARG / 2 - 62, cy), 62 * a, Color.WHITE, sin(tempo * 2.2) * 0.12)
		escrever("+%d" % n, Vector2(LARG / 2 + 26, cy), 42, BRANCO, true, fonte_titulo)
		escrever("fragmentos", Vector2(LARG / 2, cy + 44), 16, Color8(255, 180, 165), false)
		if popup.has("extra"):
			escrever_caber(popup["extra"], Vector2(LARG / 2, cy + 68), 15, Color8(200, 180, 255), r.size.x - 40, false)
	elif not lista.is_empty():
		var py := r.position.y + 40
		for k in lista.size():
			var ap := clampf((t - 0.12 - k * 0.07) * 6, 0, 1)
			var hl := alto_da_linha(lista[k], r.size.x)
			icone_ui(lista[k][0], Vector2(r.position.x + 48 - (1 - ap) * 20, py + hl / 2 - 3), 38, Color(1, 1, 1, ap))
			var tem_t: bool = lista[k].size() > 2
			var alt_t := altura_texto(lista[k][1], r.size.x - 104, 15)
			var yt := py + (hl - 6 - alt_t - (22 if tem_t else 0)) / 2
			if tem_t:
				escrever_esq(lista[k][2], Vector2(r.position.x + 80, yt + 15), 14, Color(0.98, 0.84, 0.55, ap), fonte_titulo)
				yt += 22
			texto_quebrado(lista[k][1], Vector2(r.position.x + 80, yt), r.size.x - 104, 15, Color(0.94, 0.91, 0.88, ap), 4)
			py += hl
	elif popup.has("irmao"):
		var hp_ := irmao_def(popup["irmao"])
		var ni := int(popup["forma_i"])
		var mi := medida_irmao(popup["irmao"], ni)
		var ui_ := minf(234.0 / (-mi.position.y / 100.0 + 0.2), 330.0 / (mi.size.x / 100.0))
		var bi := Vector2(LARG / 2, r.position.y + 274 - sin(tempo * 1.4) * 2)
		brilho_suave(bi + Vector2(0, -100), 170, hp_["cor"], 1.5 + 0.3 * sin(tempo * 3))
		figura_irmao(popup["irmao"], ni, bi, ui_ * clampf(t * 5.0, 0.4, 1.0))
		escrever_caber(hp_["formas"][ni - 1], Vector2(LARG / 2, r.position.y + 302), 22, Color(hp_["cor"]).lightened(0.5), r.size.x - 40, true, fonte_titulo)
		texto_quebrado(popup["texto"], Vector2(r.position.x + 24, r.position.y + 318), r.size.x - 48, 15, Color8(230, 222, 214), 3, true)
	elif popup.has("forma"):
		var fm := int(popup["forma"])
		var cf: Color = CORES_FORMA[fm]
		var bf := Vector2(LARG / 2, r.position.y + 236 - sin(tempo * 1.4) * 2)
		brilho_suave(bf + Vector2(0, -95), 150, cf, 1.8 + 0.3 * sin(tempo * 3))
		var sobe: float = maxf(600.0, -float(FORMA_RET[fm][1]) if FORMA_RET.has(fm) else 0.0) / 600.0 * float(FORMA_TAM[fm])
		desenhar_kx(bf, minf(176.0, 200.0 / sobe), Color(0.03, 0.02, 0.05) if popup.get("sombra", false) else Color.WHITE, fm)
		escrever_caber("Nível %d" % int(FORMAS_KX[fm][0]) if popup.get("so_ver", false) else FORMAS_KX[fm][1], Vector2(LARG / 2, r.position.y + 262), 17 if popup.get("so_ver", false) else 21, cf.lightened(0.45), r.size.x - 40, true, fonte_titulo)
		escrever_caber(popup["texto"], Vector2(LARG / 2, r.position.y + 290), 15, Color8(230, 222, 214), r.size.x - 40, false)
	elif popup.has("bicho"):
		retrato_monstro(popup["bicho"], Vector2(LARG / 2, r.position.y + 196 - absf(sin(tempo * 1.6)) * 3), 150)
		texto_quebrado(popup["texto"], Vector2(r.position.x + 26, r.position.y + 212), r.size.x - 52, 16, Color8(238, 230, 220), 14, true)
		var nv_c := int(popup["caca"])
		var yb := r.position.y + 226 + linhas
		escrever(tx("Caça nível %d") % nv_c + (" · " + tx("+%d%% de dano contra ele") % (2 * nv_c) if nv_c > 0 else ""), Vector2(LARG / 2, yb + 6), 15, OURO, false)
		barra_cheia(Rect2(LARG / 2 - 130, yb + 20, 260, 24), 1.0 if nv_c >= 3 else float(popup["abates"]) / int(popup["meta"]), Color8(190, 130, 255), Color8(84, 36, 150))
		escrever(tx("%s espantados") % num_grande(popup["abates"]) if nv_c >= 3 else "%s / %s" % [num_grande(popup["abates"]), num_grande(popup["meta"])], Vector2(LARG / 2, yb + 31), 14, BRANCO, true)
	else:
		var desce := 0.0
		if popup.has("item"):
			var cx := Vector2(LARG / 2, r.position.y + 116)
			var it_a := item_loja(str(popup["item"]))
			brilho_suave(cx, 120, it_a.get("cor", OURO), 1.0 + 0.2 * sin(tempo * 3))
			arte_do_item(it_a, cx, 150.0 * clampf(t * 5.0, 0.4, 1.0))
			desce = 158
		elif ic_a != "":
			var ci := Vector2(LARG / 2, r.position.y + 72)
			brilho_suave(ci, 62, OURO, 0.55 + 0.1 * sin(tempo * 2.4))
			icone_ui(ic_a, ci, 66 * clampf(t * 5.0, 0.5, 1.0))
			desce = 68
		texto_quebrado(popup["texto"], Vector2(r.position.x + 26, r.position.y + 44 + desce), r.size.x - 52, 16, Color8(238, 230, 220), 14, true)
	var bo := Rect2(LARG / 2 - 76, r.end.y - 60, 152, 42)
	if popup.has("acao"):
		popup["ra"] = Rect2(LARG / 2 + 6, r.end.y - 62, 160, 46)
		bo = Rect2(LARG / 2 - 166, r.end.y - 60, 152, 42)
		placa9("botao_cinza", bo.grow(2), 14)
		escrever("Depois", bo.get_center(), 18, Color8(214, 206, 224), true)
		placa9("botao_ouro", (popup["ra"] as Rect2).grow(2), 14)
		escrever_caber(popup["acao"][0], (popup["ra"] as Rect2).get_center(), 18, BRANCO, 140, true)
	else:
		placa9("botao_ouro", bo.grow(2), 14)
		escrever("Pegar!" if premio else "Certo", bo.get_center(), 18, BRANCO, true)
	base_tr = Transform2D.IDENTITY
	soltar_giro()


# Altura de uma linha das janelas com lista: [ícone, texto, título (se houver)].
func alto_da_linha(l: Array, larg: float) -> float:
	return maxf(52.0, altura_texto(str(l[1]), larg - 104, 15) + (22.0 if l.size() > 2 else 0.0) + 16.0)


# As linhas de um texto já traduzido, quebrado na largura dada.
func linhas_do_texto(t: String, largura: float, tam: int) -> Array:
	var linhas := []
	var atual := ""
	for w in t.split(" "):
		var tenta := (atual + " " + w).strip_edges()
		if atual != "" and fonte.get_string_size(tenta, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > largura:
			linhas.append(atual)
			atual = w
		else:
			atual = tenta
	if atual != "":
		linhas.append(atual)
	return linhas


# Altura que um texto ocupa, quebrado na largura dada.
func altura_texto(t: String, largura: float, tam: int) -> float:
	var n := 1
	var atual := ""
	for w in tx(t).split(" "):
		var tenta := (atual + " " + w).strip_edges()
		if atual != "" and fonte.get_string_size(tenta, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > largura:
			n += 1
			atual = w
		else:
			atual = tenta
	return n * tam * 1.3


# Primeira vez no jogo: a tela inicial mostra só o essencial. O resto aparece
# depois do primeiro capítulo vencido.
func estreia() -> bool:
	return prog["feitos"].is_empty()


# 23/12: os botões da tela inicial aparecem aos poucos, conforme os capítulos vencidos
# (antes, 9 de uma vez depois do primeiro). Quem já passou do 3 vê todos.
const DEPOIS_DE := {"loja": 1, "presente": 1, "missoes": 1, "baus": 2, "fora": 2, "online": 2, "evento": 3, "passe": 3, "jogos": 3}


func aparece(id: String) -> bool:
	return prog["feitos"].size() + prog.get("feitos_p", {}).size() >= int(DEPOIS_DE.get(id, 0))


func desenhar_inicio() -> void:
	var c := cap_atual()
	var w := mundo_de(c)
	var b := botoes_menu()
	pintar_fundo()
	draw_rect(TELA, Color(0.03, 0.02, 0.06, 0.16))
	sombra_do_topo(250)
	degrade(Rect2(TELA.position.x, ALT * 0.62, TELA.size.x, ALT * 0.38), Color(0.02, 0.01, 0.04, 0.0), Color(0.03, 0.02, 0.05, 0.95))
	if modo == "pesadelo":
		draw_rect(TELA, Color(0.35, 0.0, 0.02, 0.24))
	# o Kravenox no centro, em cima do pedestal
	var base := Vector2(LARG / 2, ALT - 262)
	brasas(base)
	pedestal(base + Vector2(0, 14), 250)
	brilho_suave(base + Vector2(0, -100), 130, cor_forma(), 0.5 + 0.1 * sin(tempo * 1.5))
	var pe := base + Vector2(0, -12 - sin(tempo * 1.4) * 3)
	var alto := minf(212 + (ALT - ALT_BASE) * 0.30, (pe.y - b["normal"].end.y - 134) * (0.84 if festa() else 1.0))   # sem cobrir o título
	var ir_h := irmao_atual()
	if not ir_h.is_empty():
		# quem está com ele espera um passo atrás, do lado direito
		var bi := base + Vector2(112, -16 + sin(tempo * 1.2 + 1.0) * 2)
		brilho_suave(bi + Vector2(0, -60), 78, ir_h["cor"], 0.55)
		figura_da_familia(ir_h["id"], forma_irmao(ir_h["id"]), bi, alto * 0.112 * float(ir_h["u"]) / 11.0, Color(0.94, 0.94, 0.97), true)
	if aura_atual() != "":
		desenhar_aura(aura_atual(), base + Vector2(0, -6), alto, false)
	desenhar_kx(pe, alto)
	if aura_atual() != "":
		desenhar_aura(aura_atual(), base + Vector2(0, -6), alto, true)
	if mascote_atual() != "":
		desenhar_mascote(mascote_atual(), pe + Vector2(-116, -alto * 0.70 + sin(tempo * 1.6) * 5), 74)
	if festa():
		if not skin_atual() in SKINS_COM_COROA:   # coroa e gorro não combinam
			gorro(pe, alt_kx(alto))
		neve()
	# barra do alto: o Kravenox, o poder e os fragmentos
	var av: Rect2 = b["avatar"]
	draw_texture_rect(ui("avatar"), av.grow(2), false)
	var tk: Texture2D = tex["kravenox"] if skin_atual() == "" else textura_skin(skin_atual(), "kravenox")
	brilho_suave(av.get_center(), 34, cor_forma(), 0.8)
	draw_texture_rect_region(tk, av.grow(-9), busto_da_skin(tk))
	draw_texture_rect(ui("nivel"), Rect2(av.end.x - 25, av.position.y - 5, 36, 30), false)
	escrever(str(nivel_kravenox()), Vector2(av.end.x - 7, av.position.y + 8), 14, BRANCO, true)
	placa9("barra", Rect2(98, 20, 120, 36), 10)
	escrever_esq("PODER", Vector2(108, 43), 11, Color8(255, 170, 120), fonte_titulo)
	escrever_caber(str(poder()), Vector2(186, 38), 18, OURO, 52)
	if em_teste():
		caixa(Rect2(98, 60, 120, 22), Color(0.45, 0.04, 0.05, 0.95), 7, 1, Color8(255, 150, 120))
		escrever("TESTE", Vector2(158, 71), 13, BRANCO, true, fonte_titulo)
	pilula_fragmentos(LARG - 12, 19)
	botao_icone(b["ajustes"], "engrenagem", "")
	if aparece("loja"):
		botao_ic(b["loja"], "Loja", OURO, "loja", true)
		if bau_loja_pronto():
			selo(b["loja"].position + Vector2(b["loja"].size.x - 4, 3), 20)
	if aparece("jogos"):
		botao_ic(b["jogos"], "Mais jogos", ROXO, "jogos")
	if online_disponivel() and aparece("online"):
		botao_ic(b["online"], "Online", VERDE, "internet")
	if aparece("passe"):
		botao_ic(b["passe"], "Passe", OURO, "passe", true)
		if passe_tem_premio():
			selo(b["passe"].position + Vector2(b["passe"].size.x - 4, 3), 20)
	# Normal / Pesadelo
	var mp := pesadelo_liberado()
	placa9("barra", b["normal"].merge(b["pesadelo"]).grow(6), 12)
	botao(b["normal"], "Normal", AZUL, true, modo == "normal")
	botao(b["pesadelo"], "Pesadelo" if mp else "", VERMELHO, mp, modo == "pesadelo")
	if not mp:
		escrever_caber("Pesadelo", b["pesadelo"].get_center() + Vector2(-10, 0), 18, Color8(150, 142, 162), b["pesadelo"].size.x - 44)
		icone_ui("cadeado", Vector2(b["pesadelo"].end.x - 19, b["pesadelo"].get_center().y), 20)
	# capítulo escolhido, com setas
	var yt: float = b["normal"].end.y + 40
	letreiro("CAPÍTULO %d" % c, Vector2(LARG / 2, yt), 36, 250)
	estrelas_do_capitulo(c, Vector2(LARG / 2, yt + 33), 22)
	escrever_caber(CAPITULOS[c - 1], Vector2(LARG / 2, yt + 60), 18, Color8(255, 214, 130), 268)
	escrever_caber("Mundo %d · %s" % [w, MUNDO_NOMES[w - 1]], Vector2(LARG / 2, yt + 82), 14, Color8(205, 196, 216), 268)
	var pode_ant := c > 1
	var pode_prox := c + 1 <= TOTAL_CAPITULOS and capitulo_disponivel(c + 1)
	for lado in [["ant", -1.0, pode_ant], ["prox", 1.0, pode_prox]]:
		var r: Rect2 = b[lado[0]]
		var s: float = lado[1]
		var pul := sin(tempo * 3) * 2.0 * s if lado[2] else 0.0
		icone_ui("seta", r.get_center() + Vector2(pul, 0), 46, Color.WHITE if lado[2] else Color(0.35, 0.32, 0.4, 0.7), 0.0 if s > 0 else PI)
	# botões laterais
	if aparece("presente"):
		botao_icone(b["presente"], "presente", "Presente", presente_disponivel())
		botao_icone(b["missoes"], "missoes", "Missões", de_vez_em_quando("missoes", missoes_prontas) > 0)
	if aparece("baus"):
		botao_icone(b["baus"], "baus", "Baús", de_vez_em_quando("baus", func(): return baus_prontos().size() + baus_estrela()) > 0)
	if aparece("evento"):
		botao_icone(b["evento"], "evento", "Evento", evento_cumprido_sem_ver())
	if aparece("fora"):
		var vf := valor_fora()
		botao_icone(b["fora"], "fora", "Vigília +%d" % vf if vf > 0 else "Vigília", vf >= 1)
	if liberou("irmaos"):
		botao_icone(b["irmaos"], "irmaos", "Família", irmaos_com_novidade())
	if liberou("desafio"):
		botao_icone(b["desafio"], "desafio", "Desafio", not desafio_feito_hoje() and str(prog.get("desafio_tentado", "")) != hoje())
	if liberou("abismo"):
		var ptb := partida_guardada()
		var rot := "Abismo"
		if not ptb.is_empty() and str(ptb.get("tipo", "")) == "abismo":
			rot = "Onda %d" % (int(ptb["onda"]) + 1)
		botao_icone(b["abismo"], "abismo", rot)
	if liberou("pactos"):
		botao_icone(b["pactos"], "pactos", "%d pts" % pontos_pacto() if pontos_pacto() > 0 else "Pactos")
	# começar / continuar
	var pt := partida_guardada()
	var continua := not pt.is_empty() and int(pt["capitulo"]) == c and str(pt.get("modo", "normal")) == modo and str(pt.get("tipo", "capitulo")) == "capitulo"
	var rj: Rect2 = b["jogar"]
	var ap := apertado(rj)
	brilho_suave(rj.get_center(), 170, VERMELHO, 0.35 + 0.12 * sin(tempo * 2.4))
	var ra := Rect2(rj.get_center() - Vector2(150, 44), Vector2(300, 88))
	draw_texture_rect(ui("comecar"), ra.grow(-3.0 if ap else 1.2 * sin(tempo * 2.4)), false, Color(0.82, 0.82, 0.82) if ap else Color.WHITE)
	letreiro("CONTINUAR" if continua else "COMEÇAR", rj.get_center() + Vector2(0, -7 if continua else 0), 27, 210)
	if continua:
		var fase_txt := "bônus" if pt.get("bonus_pendente", false) else "fase %d" % (int(pt["onda"]) + 1)
		escrever(fase_txt, rj.get_center() + Vector2(0, 17), 13, Color8(255, 220, 200), true)
	var yn: float = rj.end.y + 16
	if modo == "pesadelo":
		escrever_caber("Monstros bem mais fortes · fragmentos em dobro · chance de skin 2x mais rápida", Vector2(LARG / 2, yn), 13, Color8(255, 160, 150), LARG - 20)
		yn += 18
	if pontos_pacto() > 0:
		escrever_caber("Pactos: %d pontos · fragmentos ×%s" % [pontos_pacto(), num_dec(mult_pacto(), 2)], Vector2(LARG / 2, yn), 13, Color8(224, 170, 255), LARG - 20)
	if modo == "normal" and prog["feitos"].size() >= TOTAL_CAPITULOS and pontos_pacto() == 0:
		escrever_caber("Você venceu os 76 capítulos. O Pesadelo espera!", Vector2(LARG / 2, yn), 14, Color8(255, 190, 140), LARG - 20)
	desenhar_abas()
	if not estreia() and nivel_kravenox() == 1 and pode_melhorar() and popup.is_empty():
		var am: Rect2 = b["aba_melhorias"]
		var rd := Rect2(8, am.position.y - 46, 316, 40)
		placa9("cartao_ouro", rd, 14)
		escrever_caber("Gaste os fragmentos aqui e fique mais forte!", rd.get_center() + Vector2(0, -1), 14, BRANCO, rd.size.x - 24, true)
		mao(am.get_center() + Vector2(2, 2 + 4 * sin(tempo * 5)), fmod(tempo, 1.4) / 1.4)
	desenhar_popup()


# Letras grandes com brilho de metal: a sombra, o ouro escuro e o claro por cima.
func letreiro(t: String, c: Vector2, tam: int, larg := 400.0, claro := Color8(255, 246, 222), escuro := Color8(214, 150, 72)) -> void:
	t = tx(t)
	while tam > 12 and fonte_titulo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > larg:
		tam -= 1
	var w := fonte_titulo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var p := Vector2(c.x - w / 2, c.y + tam * 0.36)
	draw_string_outline(fonte_titulo, p + Vector2(0, 2.5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 9, Color(0, 0, 0, 0.55 * claro.a))
	draw_string_outline(fonte_titulo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 6, Color(TINTA, claro.a))
	draw_string(fonte_titulo, p + Vector2(0, 1.6), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, escuro)
	draw_string(fonte_titulo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, claro)


# Botão com um ícone à esquerda do texto.
func botao_ic(r: Rect2, t: String, cor: Color, ic: String, cheio := false, ativo := true) -> void:
	botao(r, "", cor, ativo, cheio)
	var d := Vector2(1.5, 2.5) if apertado(r) and ativo else Vector2.ZERO
	var lado := minf(r.size.y * 0.66, 30.0)
	var tt := tx(t)
	var tam := 17
	var livre := r.size.x - lado - 18
	while tam > 10 and fonte.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > livre:
		tam -= 1
	var w := fonte.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var x := r.get_center().x - (w + lado + 5) / 2
	icone_ui(ic, Vector2(x + lado / 2, r.get_center().y) + d, lado, Color.WHITE if ativo else Color(0.5, 0.5, 0.55))
	escrever_esq(tt, Vector2(x + lado + 5, r.get_center().y + tam * 0.36) + d, tam, BRANCO if ativo else CINZA)


const CARD_ALTO := 262.0


func no_capitulo_card(c: int) -> Vector2:
	var w := mundo_de(c) - 1
	var j := (c - 1) % CAPS_POR_MUNDO
	return Vector2(84 + j * 104, TOPO_MUNDOS + w * CARD_ALTO - rolagem + 200)


func medalha(c: Vector2, tam: float, nome: String) -> void:
	draw_texture_rect(ui(nome), Rect2(c - Vector2(tam, tam) / 2, Vector2(tam, tam)), false)


func desenhar_mundos() -> void:
	desenhar_fundo(0.7)
	var lib := liberado_modo()
	for w in total_mundos():
		var y := TOPO_MUNDOS + w * CARD_ALTO - rolagem
		if y > ALT or y + CARD_ALTO < TOPO_MUNDOS - 10:
			continue
		var c0 := w * CAPS_POR_MUNDO + 1
		var c1 := mini(c0 + CAPS_POR_MUNDO - 1, TOTAL_CAPITULOS)
		var aberto := capitulo_disponivel(c0)
		var atual := lib >= c0 and lib <= c1
		var r := Rect2(14, y, LARG - 28, CARD_ALTO - 14)
		caixa(r, Color(0.06, 0.05, 0.08, 0.95), 12, 2 if atual else 1, OURO if atual else Color(PEDRA_BORDA, 0.9), true, 6)
		# a ilustração do mundo
		var ri := Rect2(r.position + Vector2(6, 6), Vector2(r.size.x - 12, 150))
		var tm := cartaz_do_mundo(w + 1, aberto)
		if tm != null:
			var fonte_r := Rect2(0, (tm.get_height() - tm.get_width() * ri.size.y / ri.size.x) / 2.0, tm.get_width(), tm.get_width() * ri.size.y / ri.size.x)
			draw_texture_rect_region(tm, ri, fonte_r, Color.WHITE if aberto else Color(0.35, 0.32, 0.4))
		degrade(Rect2(ri.position, Vector2(ri.size.x, 56)), Color(0, 0, 0, 0.75), Color(0, 0, 0, 0))
		degrade(Rect2(ri.position + Vector2(0, ri.size.y - 40), Vector2(ri.size.x, 40)), Color(0, 0, 0, 0), Color(0.06, 0.05, 0.08, 0.9))
		escrever_esq("MUNDO %d" % (w + 1), ri.position + Vector2(12, 24), 14, OURO if aberto else CINZA, fonte_titulo)
		escrever_esq(MUNDO_NOMES[w], ri.position + Vector2(12, 46), 18, BRANCO if aberto else CINZA)
		var livro := "Livro I" if c1 <= 35 else ("Livro II" if c0 > 35 else "Livro I e II")
		var wi := fonte.get_string_size(tx(livro), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		escrever_esq(livro, Vector2(ri.end.x - 12 - wi, ri.position.y + 22), 13, CINZA)
		if not aberto:
			icone_ui("cadeado", ri.get_center(), 48)
		if prog.get("baus", {}).has(str(w + 1)):
			escrever("baú aberto", Vector2(ri.end.x - 44, ri.end.y - 14), 12, OURO, true)
		# os 4 capítulos embaixo
		draw_line(no_capitulo_card(c0), no_capitulo_card(c1), Color(0, 0, 0, 0.7), 6)
		for c in range(c0, c1 + 1):
			var p := no_capitulo_card(c)
			var venceu: bool = prog.get("feitos_p", {}).has(str(c)) if modo == "pesadelo" else feito(c)
			if c < c1 and venceu:
				draw_line(p, no_capitulo_card(c + 1), SANGUE, 3)
			if venceu:
				if c == destaque_cap and t_tela < 3.0:
					brilho_suave(p, 60, OURO, 1.6 * (1.0 - t_tela / 3.0) + 0.3 * sin(tempo * 6))
				medalha(p, 50, "medalha_atual")
				escrever(str(c), p, 18, Color8(70, 34, 10), false)
				estrelas_do_capitulo(c, p + Vector2(0, 31), 17)
			elif capitulo_disponivel(c):
				brilho_suave(p, 50, VERMELHO, 1.0 + 0.4 * sin(tempo * 4))
				medalha(p, 54 + 2 * sin(tempo * 4), "medalha_feito")
				escrever(str(c), p, 20, BRANCO)
			else:
				medalha(p, 46, "medalha_trancado")
				icone_ui("cadeado", p, 22, Color(0.7, 0.68, 0.75))
		if atual:
			escrever(encurtar("Próximo: %d · %s" % [lib, CAPITULOS[lib - 1]], fonte, 14, r.size.x - 30), Vector2(LARG / 2, ri.end.y - 13), 15, Color8(255, 226, 160), true)
	seta_de_mais()
	var te := total_estrelas()
	cabecalho("MUNDOS · PESADELO" if modo == "pesadelo" else "MUNDOS", tx("%d estrelas · próximo Baú das Estrelas em %d") % [te, ESTRELAS_POR_BAU - te % ESTRELAS_POR_BAU])
	desenhar_abas()


func desenhar_missoes() -> void:
	desenhar_fundo(0.60)
	cabecalho("MISSÕES DO DIA", "Renovam todo dia. Cumpra as três e abra o baú das missões.")
	var m := missoes_do_dia()
	var b := botoes_menu()
	var hj := missoes_hoje()
	var pegas := 0
	for i in hj.size():
		var ms: Dictionary = hj[i]
		var bb: Rect2 = b["missao%d" % i]
		var r := Rect2(12, bb.position.y - 24, LARG - 24, 96)
		var meta := int(ms["meta"])
		var feito_n := mini(feito_da_missao(ms), meta)
		var pego: bool = m["pegas"].has(ms["id"])
		var pronto := feito_n >= meta
		if pego:
			pegas += 1
		placa9("cartao_ouro" if pronto and not pego else "cartao", r, 17, Color(0.72, 0.7, 0.78) if pego else Color.WHITE)
		var c := r.position + Vector2(42, 48)
		draw_texture_rect(ui("botao_redondo"), Rect2(c - Vector2(33, 33), Vector2(66, 66)), false)
		icone_ui(str(ms["ic"]), c, 40)
		texto_quebrado(ms["nome"], r.position + Vector2(84, 14), 240, 16, Color8(250, 214, 140), 2)
		barra_cheia(Rect2(r.position + Vector2(84, 62), Vector2(176, 18)), float(feito_n) / meta, Color8(240, 90, 70), Color8(140, 20, 26))
		escrever_esq("%d / %d" % [feito_n, meta], r.position + Vector2(268, 76), 13, Color8(206, 198, 216))
		if pego:
			icone_ui("certo", bb.get_center(), 32)
		elif pronto:
			botao_preco(bb, int(ms["premio"]) + mundo_de(int(prog["liberado"])) / 2, true)
		else:
			botao_preco_apagado(bb, int(ms["premio"]) + mundo_de(int(prog["liberado"])) / 2)
	# o baú de quem cumpre as três
	var b3: Rect2 = b["missao3"]
	var rb := Rect2(12, b3.position.y - 24, LARG - 24, 96)
	var aberto: bool = m["pegas"].has("bau")
	var pode := pegas == 3 and not aberto
	placa9("cartao_ouro" if pode else "cartao", rb, 17, Color(0.72, 0.7, 0.78) if aberto else Color.WHITE)
	var cb := rb.position + Vector2(42, 48)
	if pode:
		brilho_suave(cb, 60, OURO, 1.0 + 0.3 * sin(tempo * 5))
	icone_ui("baus", cb - Vector2(0, absf(sin(tempo * 4)) * 4 if pode else 0.0), 58, Color.WHITE if pode or aberto else Color(0.55, 0.52, 0.6))
	escrever_esq("Baú das missões", rb.position + Vector2(84, 36), 17, Color8(250, 214, 140), fonte_titulo)
	texto_quebrado("Aberto! Volte amanhã." if aberto else "Pegue as três recompensas para abrir.", rb.position + Vector2(84, 44), 244, 14, Color8(206, 198, 216), 2)
	if aberto:
		icone_ui("certo", b3.get_center(), 32)
	else:
		botao(b3, "Abrir" if pode else "%d / 3" % pegas, OURO if pode else CINZA, pode, pode)
	desenhar_abas()
	desenhar_popup()


func desenhar_ajustes() -> void:
	desenhar_fundo(0.66)
	cabecalho("AJUSTES")
	var b := botoes_menu()
	placa9("cartao", Rect2(10, 118, LARG - 20, 213), 17)
	controle_volume("Música", b["musica"], vol_musica, "som" if vol_musica > 0 and not mudo else "mudo")
	controle_volume("Efeitos", b["efeitos"], vol_efeitos, "som" if vol_efeitos > 0 and not mudo else "mudo")
	escrever_esq("Vibração (app)", Vector2(28, b["vibracao"].get_center().y + 7), 18, BRANCO)
	botao(b["vibracao"], "Ligado" if vibracao_ligada else "Desligado", VERDE if vibracao_ligada else CINZA, true, vibracao_ligada)
	escrever_esq("Conversas do livro", Vector2(28, b["cenas"].get_center().y + 7), 18, BRANCO)
	botao(b["cenas"], "Ligado" if cenas_ligadas() else "Desligado", VERDE if cenas_ligadas() else CINZA, true, cenas_ligadas())
	escrever_esq("Idioma / Language", Vector2(28, b["idioma"].get_center().y + 7), 18, BRANCO)
	botao(b["idioma"], "Português" if idioma == "pt" else "English", OURO, true, true)
	titulo_secao("Conta e progresso", b["conta_aj"].position.y - 18)
	botao_ic(b["conta_aj"], conta() if conta() != "" else "Criar conta ou entrar", VERDE, "internet", conta() == "")
	botao_ic(b["codigo"], "Código de presente", OURO, "presente")
	botao_ic(b["copiar_prog"], "Copiar progresso", AZUL, "cronicas")
	botao_ic(b["colar_prog"], "Colar progresso", AZUL, "missoes")
	titulo_secao("Sobre o jogo", b["ajuda"].position.y - 18)
	botao_ic(b["ajuda"], "Como jogar", ROXO, "livro")
	botao_ic(b["creditos"], "Créditos", ROXO, "estrelaOuro")
	botao_ic(b["privacidade"], "Privacidade", CINZA, "cadeado")
	botao_ic(b["apagar"], "Apagar progresso", VERMELHO, "caveira")
	var selos := []
	if prog.get("compras", {}).has("apoiador"):
		selos.append(tx("Apoiador: obrigado!"))
	if str(prog.get("titulo", "")) != "":
		selos.append(str(prog["titulo"]))
	if prog.get("beta", "") != "":
		selos.append(tx("Beta Tester") + (": " + str(prog["beta_nome"]) if str(prog.get("beta_nome", "")) != "" else ""))
	var yv: float = b["versao"].position.y
	if not selos.is_empty():
		escrever_caber("   ·   ".join(selos), Vector2(LARG / 2, yv - 6), 14, Color8(170, 255, 200), LARG - 40)
	escrever("Kravenox: Quadros do Cisma", Vector2(LARG / 2, yv + 14), 15, OURO, true, fonte_titulo)
	escrever(tx("versão ") + VERSAO, Vector2(LARG / 2, yv + 34), 13, CINZA, false)
	if instala != "":
		botao_ic(b["instalar"], "Instalar no celular", OURO, "celular", true)
	if em_teste():
		botao_ic(b["teste_max"], "Apagar o personagem de teste", VERMELHO, "caveira", true)
	elif bool(prog.get("admin", false)):
		botao_ic(b["teste_max"], "Personagem de teste (tudo no máximo)", ROXO, "estrelaOuro")
	desenhar_abas()
	desenhar_popup()


func titulo_secao(t: String, y: float) -> void:
	draw_texture_rect(ui("divisa"), Rect2(20, y - 16, LARG - 40, 14), false)
	escrever(t, Vector2(LARG / 2, y + 2), 15, Color8(250, 214, 140), true, fonte_titulo)


# Volume: arraste a bolinha (ou toque na barra). 0 desliga.
func controle_volume(nome: String, r: Rect2, v: int, ic: String) -> void:
	escrever_esq(nome, Vector2(62, r.get_center().y + 7), 18, BRANCO)
	icone_ui(ic, Vector2(40, r.get_center().y), 26)
	barra_cheia(Rect2(r.position + Vector2(0, 5), r.size - Vector2(0, 10)), v / 100.0, Color8(255, 200, 100), Color8(150, 90, 30))
	var p := Vector2(r.position.x + 6 + (r.size.x - 12) * v / 100.0, r.get_center().y)
	draw_texture_rect(ui("medalha_atual"), Rect2(p - Vector2(15, 15), Vector2(30, 30)), false)
	escrever("%d%%" % v, Vector2(r.end.x + 32, r.get_center().y), 15, BRANCO, false)


func arrastar_volume(p: Vector2) -> bool:
	var b := botoes_menu()
	for id in ["musica", "efeitos"]:
		var r: Rect2 = b[id].grow(9)
		if r.has_point(toque_ini):
			var v := clampi(int(round((p.x - b[id].position.x - 6) / (b[id].size.x - 12) * 20.0)) * 5, 0, 100)
			if id == "musica":
				vol_musica = v
			else:
				vol_efeitos = v
			mudo = false
			aplicar_volumes()
			return true
	return false


func logo(centro: Vector2, larg := 420.0) -> void:
	brilho_suave(centro + Vector2(0, -8), larg * 0.42, VERMELHO, 0.7 + 0.12 * sin(tempo * 2))
	var t := ui("logo_en" if idioma == "en" else "logo")
	var s := Vector2(larg, larg * t.get_height() / t.get_width())
	draw_texture_rect(t, Rect2(centro - s / 2, s), false)


func pilula_fragmentos(direita: float, y: float) -> void:
	var n := int(prog["fragmentos"]) if frag_vis < 0 or absf(frag_vis - float(prog["fragmentos"])) < 1.0 else int(frag_vis)
	var w := larg_pilula()
	var r := Rect2(direita - w, y, w, 38)
	placa9("barra", r, 10)
	icone_ui("fragmento", r.position + Vector2(21, 18), 30)
	escrever_esq(str(n), r.position + Vector2(39, 26), 22, BRANCO)


func cabecalho(titulo: String, nota := "") -> void:
	var h := TOPO_MUNDOS - 8
	draw_rect(Rect2(TELA.position.x, TELA.position.y, TELA.size.x, h - TELA.position.y), Color8(12, 8, 17))
	degrade(Rect2(0, TELA.position.y, LARG, h - TELA.position.y), Color8(34, 25, 44), Color8(13, 8, 18))
	draw_texture_rect(ui("borda_topo"), Rect2(0, h - 4, LARG, 8), false)
	botao_voltar(botoes_menu()["voltar"])
	var cab := LARG - 74 - larg_pilula() - 26
	var tam := 23
	while tam > 13 and fonte_titulo.get_string_size(tx(titulo), HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > cab:
		tam -= 1
	escrever_esq(titulo, Vector2(68, 45), tam, Color8(250, 214, 140), fonte_titulo)
	pilula_fragmentos(LARG - 12, 15)
	if nota != "":
		texto_quebrado(nota, Vector2(22, 70), LARG - 44, 14, Color8(196, 186, 208), 2, true)


func larg_pilula() -> float:
	return fonte.get_string_size(str(maxi(int(prog["fragmentos"]), int(frag_vis))), HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 54


func novato() -> bool:
	return conta() == "" and prog["feitos"].is_empty() and online_disponivel()


# ============================================================ abertura animada (23/12)
# O Rone viu o vídeo de divulgação e quis aquilo como abertura do jogo. O vídeo pesaria
# 12 MB; aqui as mesmas ideias são desenhadas na hora, com as artes que o jogo já tem e
# umas poucas em alta (ferramentas/cinema.py). Toca uma vez, depois do primeiro toque
# (no navegador o som só sai depois de um toque); um toque pula; dá para rever na abertura.
# Os tempos são os da trilha (ferramentas/musica/abertura.py): mudou aqui, mude lá.
const CINE := 1              # suba quando a abertura mudar: todos veem a nova uma vez
const CINE_ROSTO := 3.125
const CINE_CHEFES := 5.625
const CINE_CORTE := 1.25     # cada chefe
const CINE_QUADROS := 10.625
const CINE_JUNTOS := 12.5
const CINE_IRMAOS := 13.125
const CINE_NOME := 15.625
const CINE_FIM := 19.6
# arte, nome, altura, onde ficam os pés (parte da altura da tela), cor da luz
const CINE_CHEFE := [["coisa", "A Coisa que Dormia", 420.0, 0.690, Color(0.45, 0.35, 1.0)], ["devorador", "O Primeiro Devorador", 392.0, 0.660, Color(1.0, 0.27, 0.14)],
	["reivazio", "O Rei do Vazio", 590.0, 0.745, Color(0.72, 0.50, 1.0)], ["gigante", "O Gigante do Vazio", 600.0, 0.840, Color(0.85, 0.35, 1.0)]]
const CINE_ANEL := [["garras", -1, -1], ["raio", 0, -1], ["esmagamento", 1, -1], ["espinhos", 1, 0], ["rasgo", 1, 1], ["cristal", 0, 1], ["escudo", -1, 1], ["fonte", -1, 0]]
# segundo, som, tom, tremor, vibração (ms), volume (dB). Quem manda é a trilha: os efeitos
# ficam por baixo. "fusao" e "corte" batem um pouco depois de começar, por isso saem antes;
# "-" cala tudo (o respiro antes dos golpes grandes) e "" só treme.
const CINE_CORACAO := [0.55, 1.45, 2.15, 2.62]
const CINE_SONS := [[0.55, "batida", 1.0, 0.0, 0, -9.0], [1.45, "batida", 1.0, 0.0, 0, -9.0], [2.15, "batida", 1.05, 0.0, 0, -9.5], [2.62, "batida", 1.10, 0.0, 0, -12.0], [2.93, "-", 1.0, 0.0, 0, 0.0],
	[3.125, "esmagamento", 0.85, 1.0, 90, -4.0], [3.75, "estouro", 0.9, 0.7, 60, -7.0],
	[5.625, "esmagamento", 1.0, 0.6, 40, -6.0], [6.805, "corte", 0.8, 0.0, 0, -4.0], [6.875, "", 1.0, 0.6, 40, 0.0], [8.12, "raio", 0.8, 0.6, 40, -5.0], [9.375, "esmagamento", 0.8, 0.9, 60, -5.0],
	[10.625, "colocar", 0.90, 0.2, 0, -7.0], [10.833, "colocar", 0.93, 0.2, 0, -7.0], [11.042, "colocar", 0.96, 0.2, 0, -7.0], [11.25, "colocar", 0.99, 0.2, 0, -6.5],
	[11.458, "colocar", 1.02, 0.25, 0, -6.5], [11.667, "colocar", 1.05, 0.25, 0, -6.0], [11.875, "colocar", 1.08, 0.3, 0, -6.0], [12.083, "colocar", 1.12, 0.3, 0, -5.5],
	[12.2, "fusao", 1.0, 0.0, 0, -5.0], [12.5, "raio", 0.8, 1.0, 80, -7.0], [15.42, "-", 1.0, 0.0, 0, 0.0], [15.625, "estouro", 0.8, 1.0, 120, -4.0]]
var cine := {}        # t = segundo da cena, i = próximo som, volta = para onde ir quando acaba
var cine_artes := {}  # imagens da abertura: soltas da memória quando ela acaba
var cine_fila := []


func falta_ver_cine() -> bool:
	return int(prog.get("cine", 0)) < CINE


# As imagens e a trilha entram aos poucos na tela de título (ou nos segundos escuros do começo).
func preparar_cine() -> void:
	cine_fila = ["cine/olhos.png", "cine/figura.png"]
	for c in CINE_CHEFE:
		cine_fila.append("cine/fundo-%s.jpg" % c[0])
		cine_fila.append("arte/%s.png" % c[0])
	cine_fila.append("cine/thornox.png")
	if js_musica != null:
		js_musica.preparar("abertura")


func cine_tex(nome: String) -> Texture2D:
	if not cine_artes.has(nome):
		cine_artes[nome] = load("res://assets/" + nome)
	return cine_artes[nome]


func comecar_cine(volta := "") -> void:
	if cine_artes.is_empty():
		preparar_cine()
	cine = {"t": 0.0, "i": 0, "volta": volta, "letras": 0}
	ir_para("cine")
	if js_musica != null:
		js_musica.calar(0.4)
		faixa = ""


func acabar_cine() -> void:
	cine = {}
	cine_fila = []
	cine_artes = {}
	if falta_ver_cine():
		prog["cine"] = CINE
		salvar()
	sair_da_abertura()


func sair_da_abertura() -> void:
	ir_para("inicio")
	if estreia() and conta() == "":
		comecar_capitulo(1)   # 23/12: quem é novo cai direto na história e na primeira luta


# Em que segundo a trilha da abertura está (-1 = não está tocando).
func segundo_da_trilha() -> float:
	if faixa != "abertura" or OS.has_feature("movie"):
		return -1.0
	if js_musica != null:
		return float(js_musica.posicao())
	if musica.playing and musica.stream != null and musica.stream.resource_path.ends_with("abertura.ogg"):
		return musica.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency()
	return -1.0


func atualizar_cine(delta: float) -> void:
	var dt := minf(delta, 0.1)
	var m := segundo_da_trilha()
	if m >= 0.0:
		# a imagem segue o relógio do som: corrige aos poucos, ou de uma vez se o celular engasgou
		var dif := m - float(cine["t"]) - dt
		dt = maxf(0.0, dt + (dif if absf(dif) > 0.35 else dif * 0.15))
	cine["t"] = float(cine["t"]) + dt
	while int(cine["i"]) < CINE_SONS.size() and float(cine["t"]) >= float(CINE_SONS[int(cine["i"])][0]):
		var s: Array = CINE_SONS[int(cine["i"])]
		cine["i"] = int(cine["i"]) + 1
		if float(cine["t"]) - float(s[0]) < 0.3:   # se o celular engasgou, não despeja os atrasados
			if s[1] == "-":
				calar_efeitos(0.1)
			elif s[1] != "":
				cansaco.erase(s[1])
				som(s[1], s[2], s[5])
			if float(s[3]) > 0:
				tremer(s[3], s[4])
	if float(cine["t"]) >= CINE_FIM:
		acabar_cine()


func calar_efeitos(em: float) -> void:
	for v in vozes:
		if v.playing:
			var tw := create_tween()
			tw.tween_property(v, "volume_db", -50.0, em)
			tw.tween_callback(v.stop)


# A trilha começa no mesmo segundo da cena, mesmo se demorar a baixar.
func tocar_trilha_da_cine() -> void:
	if cine.is_empty():
		return
	if js_musica != null:
		if vol_musica > 0 and not mudo and bool(js_musica.tocarDe("abertura", float(cine["t"]))):
			faixa = "abertura"
		return
	if OS.has_feature("web"):
		return
	faixa = "abertura"
	if tw_musica and tw_musica.is_valid():
		tw_musica.kill()
	var tw := create_tween()
	tw_musica = tw
	if musica.playing:
		tw.tween_property(musica, "volume_db", -40.0, 0.35)
	tw.tween_callback(func():
		if cine.is_empty():
			return
		var st: AudioStreamOggVorbis = load("res://musica/abertura.ogg")
		st.loop = false
		musica.stream = st
		musica.volume_db = volume_db_musica()
		musica.play(float(cine["t"]) + AudioServer.get_output_latency()))


# Letra de cartaz: contorno escuro e ouro em camadas. O "pulo" é escala, para não criar um
# tamanho novo de letra a cada quadro.
func letra_cartaz(t: String, c: Vector2, tam: int, larg: float, a := 1.0, pulo := 1.0, giro := 0.0, claro := Color(1.0, 0.95, 0.82), escuro := Color(0.78, 0.36, 0.12)) -> void:
	if a <= 0.0:
		return
	t = tx(t)
	var w := fonte_titulo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var e := minf(1.0, larg / maxf(1.0, w)) * pulo
	girar(c, giro, Vector2(e, e))
	var p := Vector2(-w / 2, tam * 0.36)
	draw_string_outline(fonte_titulo, p + Vector2(0, tam * 0.05), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, int(tam * 0.24), Color(0, 0, 0, 0.45 * a))
	draw_string_outline(fonte_titulo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, int(tam * 0.13), Color(TINTA, a))
	for k in 5:
		draw_string(fonte_titulo, p + Vector2(0, (4 - k) * tam * 0.011), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(escuro.lerp(claro, k / 4.0), a))
	soltar_giro()


# O Kravenox em contraluz, com o meio dos olhos em "olho".
func cine_figura(olho: Vector2, larg: float, mod := Color.WHITE) -> Rect2:
	var t := cine_tex("cine/figura.png")
	var s := Vector2(larg, larg * t.get_height() / t.get_width())
	var r := Rect2(olho - Vector2(s.x * 0.4995, s.y * 0.314), s)
	draw_texture_rect(t, r, false, mod)
	return r


func cine_olhos_em(r: Rect2, abre: float, forca: float) -> void:
	var s := r.size
	var c := r.position + Vector2(s.x * 0.5046, s.y * 0.3094)
	for lado in [-0.1475, 0.1475]:
		brilho_suave(c + Vector2(lado * s.x, 0), s.x * 0.20 * (0.5 + 0.5 * abre), Color(1.0, 0.10, 0.06), forca)
	var t := Vector2(s.x * 0.4159, s.y * 0.098 * abre)
	draw_texture_rect(cine_tex("cine/olhos.png"), Rect2(c - t / 2, t), false, Color(1, 1, 1, minf(1.0, abre * 3.0)))


# valor que anda entre pontos [segundo, valor]
func no_tempo(t: float, pts: Array) -> float:
	for k in range(1, pts.size()):
		if t < pts[k][0]:
			return lerpf(pts[k - 1][1], pts[k][1], smoothstep(pts[k - 1][0], pts[k][0], t))
	return pts[-1][1]


func desenhar_cine() -> void:
	if cine.is_empty():
		draw_rect(TELA, Color.BLACK)
		return
	var t: float = cine["t"]
	if t < CINE_ROSTO:
		cine_escuro(t)
	elif t < CINE_CHEFES:
		cine_rosto(t - CINE_ROSTO)
	elif t < CINE_QUADROS:
		cine_chefe(mini(int((t - CINE_CHEFES) / CINE_CORTE), 3), fmod(t - CINE_CHEFES, CINE_CORTE))
	elif t < CINE_IRMAOS:
		cine_quadros(t - CINE_QUADROS)
	elif t < CINE_NOME:
		cine_irmaos(t - CINE_IRMAOS)
	else:
		cine_nome(t - CINE_NOME)
	# clarão em cada corte
	var perto := 9.0
	for h in [CINE_ROSTO, CINE_ROSTO + 0.625, CINE_CHEFES, CINE_CHEFES + CINE_CORTE, CINE_CHEFES + CINE_CORTE * 2, CINE_CHEFES + CINE_CORTE * 3, CINE_JUNTOS, CINE_IRMAOS, CINE_NOME]:
		if t >= h:
			perto = t - h
	if perto < 0.22:
		draw_rect(TELA, Color(1.0, 0.95, 0.90, 0.85 * pow(1.0 - perto / 0.22, 2)))
	# faixas de cinema: abrem no nome
	var fx := ALT * 0.045 * no_tempo(t, [[0.0, 0.0], [0.5, 1.0], [CINE_NOME, 1.0], [CINE_NOME + 0.35, 0.0]])
	if fx > 0:
		draw_rect(Rect2(TELA.position, Vector2(TELA.size.x, fx - TELA.position.y)), Color.BLACK)
		draw_rect(Rect2(TELA.position.x, ALT - fx, TELA.size.x, TELA.end.y - ALT + fx), Color.BLACK)
	if t > 1.2:
		escrever("toque para pular", Vector2(LARG / 2, ALT - maxf(16.0, ALT * 0.0225)), 13, Color(0.80, 0.76, 0.84, 0.42 * minf(1.0, (t - 1.2) * 2.0) * clampf((CINE_FIM - 0.6 - t) * 2.0, 0.0, 1.0)), false)


# 1. No escuro, os olhos abrem no ritmo do coração.
func cine_escuro(t: float) -> void:
	# as letras grandes são preparadas aqui, escondidas atrás do preto, uma por quadro
	var L := [["VOCÊ É", 46], ["O VILÃO.", 78], ["CHEFES SAÍDOS DO LIVRO", 25], ["CADA QUADRO", 38], ["É UM GOLPE", 60], ["THORNOX", 38], ["KRAVENOX", 48]]
	for c in CINE_CHEFE:
		L.append([tx(c[1]).to_upper(), 36])
	if t > 0.7 and int(cine["letras"]) < L.size():
		letra_cartaz(L[int(cine["letras"])][0], Vector2(LARG / 2, ALT / 2), L[int(cine["letras"])][1], 440)
		cine["letras"] = int(cine["letras"]) + 1
	draw_rect(TELA, Color.BLACK)
	var pulso := 0.0
	for b in CINE_CORACAO:
		if t >= b:
			pulso = maxf(pulso, exp(-(t - b) * 5.0))
	var abre := no_tempo(t, [[0.0, 0.0], [0.55, 0.0], [0.80, 0.34], [1.40, 0.28], [1.47, 0.04], [1.70, 0.66], [2.10, 0.60], [2.16, 0.08], [2.42, 1.0], [9.0, 1.0]])
	var v := 0.02 + 0.13 * pulso * minf(1.0, t / 1.4) + 0.05 * smoothstep(2.2, 3.0, t)
	var r := cine_figura(Vector2(LARG / 2, ALT * 0.40), 560.0 + 14.0 * t, Color(v, v * 0.8, v * 0.9))
	if abre > 0.01:
		cine_olhos_em(r, abre, (0.5 + 1.3 * pulso) * abre)
	var a := no_tempo(t, [[0.0, 0.0], [0.85, 0.0], [1.35, 1.0], [2.65, 1.0], [2.95, 0.0]])
	escrever("Você não enfrenta o vilão.", Vector2(LARG / 2, ALT * 0.72 + 8.0 * (1.0 - a)), 27, Color(0.96, 0.93, 0.98, a))


# 2. O rosto: "Você é o vilão."
func cine_rosto(k: float) -> void:
	var ce := Vector2(LARG / 2, ALT * 0.385)
	cobrir(fundo, TELA.grow(20 + 8 * k), Color(0.34, 0.20, 0.32))
	for g in [[430.0, 1.5], [300.0, 1.3], [210.0, 1.0]]:
		brilho_suave(ce + Vector2(0, -20), g[0], Color(1.0, 0.16, 0.08), g[1] * (0.85 + 0.15 * sin(k * 9.0)))
	draw_texture_rect(vinheta, TELA, false)
	brasas(Vector2(LARG / 2, ALT * 0.86), 30)
	var r := cine_figura(ce, 690.0 * (1.0 + 0.32 * exp(-k * 9.0)) * (1.0 + 0.035 * k))
	cine_olhos_em(r, 1.0, 1.1 + 0.4 * sin(k * 9.0))
	degrade(Rect2(TELA.position.x, ALT * 0.52, TELA.size.x, ALT * 0.22), Color(0.03, 0.01, 0.04, 0.0), Color(0.03, 0.01, 0.04, 0.96))
	draw_rect(Rect2(TELA.position.x, ALT * 0.74, TELA.size.x, TELA.end.y - ALT * 0.74), Color(0.03, 0.01, 0.04, 0.96))
	letra_cartaz("VOCÊ É", Vector2(LARG / 2, ALT * 0.725), 46, 400, minf(1.0, k * 8.0), 1.0 + 0.4 * exp(-k * 12.0), 0.0, Color(0.98, 0.96, 1.0), Color(0.62, 0.55, 0.70))
	if k >= 0.625:
		letra_cartaz("O VILÃO.", Vector2(LARG / 2, ALT * 0.725 + 70), 78, 440, 1.0, 1.0 + 0.9 * exp(-(k - 0.625) * 13.0))


# 3. Os chefes do livro, um por golpe da trilha.
func cine_chefe(i: int, k: float) -> void:
	var c: Array = CINE_CHEFE[i]
	var lado := 1.0 if i % 2 == 0 else -1.0
	var anda := (k / CINE_CORTE - 0.5) * lado
	cobrir(cine_tex("cine/fundo-%s.jpg" % c[0]), TELA.grow(26 + 14 * k), Color(0.80, 0.80, 0.84))
	draw_rect(TELA, Color(0.02, 0.01, 0.04, 0.25))
	var pe := Vector2(LARG / 2 - anda * 34.0, ALT * float(c[3]))
	var alt := minf(float(c[2]), ALT * 0.62)
	brilho_suave(pe - Vector2(0, alt * 0.52), 300, c[4], 1.5 + 1.6 * exp(-k * 7.0))
	draw_texture_rect(vinheta, TELA, false)
	var t := cine_tex("arte/%s.png" % c[0])
	var z := (1.0 + 0.30 * exp(-k * 10.0)) * (1.0 + 0.05 * k)
	var s := Vector2(alt * t.get_width() / t.get_height(), alt) * z
	var luz := clampf((k - 0.05) / 0.16, 0.0, 1.0)      # chega como sombra contra o clarão e ganha luz
	draw_texture_rect(t, Rect2(pe - Vector2(s.x / 2, alt * 0.5 + s.y * 0.5), s), false, Color(luz, luz, luz))
	# riscos de velocidade nos primeiros instantes
	if k < 0.5:
		for q in 12:
			var y := ALT * (0.08 + 0.62 * fmod(q * 0.618, 1.0))
			var x := fmod(q * 173.0 + k * (1500.0 + 90.0 * q), LARG + 260.0) - 130.0
			x = x if lado > 0 else LARG - x
			draw_line(Vector2(x, y), Vector2(x + 110 * lado, y), Color(1, 1, 1, 0.22 * (1.0 - k / 0.5)), 2)
	degrade(Rect2(TELA.position.x, ALT * 0.64, TELA.size.x, ALT * 0.18), Color(0.02, 0.01, 0.04, 0.0), Color(0.02, 0.01, 0.04, 0.96))
	draw_rect(Rect2(TELA.position.x, ALT * 0.82, TELA.size.x, TELA.end.y - ALT * 0.82), Color(0.02, 0.01, 0.04, 0.96))
	# a faixa com o nome entra pelo lado
	var entra := exp(-k * 13.0) * (TELA.size.x + 80.0) * -lado
	var y0 := ALT * 0.79
	var e := Vector2(TELA.position.x - 40 + entra, y0 + 8 * lado)
	var d := Vector2(TELA.end.x + 40 + entra, y0 - 8 * lado)
	var h := Vector2(0, 74)
	var esc: Color = c[4]
	draw_polygon(PackedVector2Array([e, d, d + h, e + h]), PackedColorArray([Color(esc.darkened(0.80), 0.95), Color(esc.darkened(0.45), 0.95), Color(esc.darkened(0.60), 0.95), Color(esc.darkened(0.90), 0.95)]))
	for b in [e, e + h]:
		draw_line(b, b + (d - e), Color(0.08, 0.03, 0.02), 6, true)
		draw_line(b, b + (d - e), OURO, 2.6, true)
	letra_cartaz(tx(c[1]).to_upper(), Vector2(LARG / 2 + entra * 0.6 + anda * 14.0, y0 + 37), 36, 430, 1.0, 1.0, (d - e).angle())
	var a := minf(1.0, (k + CINE_CORTE * i) * 4.0)
	letra_cartaz("CHEFES SAÍDOS DO LIVRO", Vector2(LARG / 2, ALT * 0.098), 25, 440, a)


# 4. "Cada quadro é um golpe": os quadros caem em volta do Kravenox e batem juntos.
func cine_quadros(k: float) -> void:
	var ce := Vector2(LARG / 2, ALT * 0.385)
	var j := k - (CINE_JUNTOS - CINE_QUADROS)
	cobrir(fundo, TELA.grow(24 - 6 * k), Color(0.46, 0.38, 0.58))
	brilho_suave(ce, 330, ROXO, 0.9 + (2.2 * exp(-j * 3.0) if j >= 0 else 0.0))
	draw_texture_rect(vinheta, TELA, false)
	var passo := 140.0
	var gol := (1.0 + 0.10 * exp(-j * 7.0)) if j >= 0 else 1.0
	for n in CINE_ANEL.size():
		var a := k - n * 0.20833
		if a < 0:
			break
		var q: Array = CINE_ANEL[n]
		var c := ce + Vector2(q[1], q[2]) * passo * gol
		var cai := exp(-a * 17.0)
		var z := (1.0 + 1.9 * cai) * gol
		var cor: Color = ITENS[q[0]]["cor"]
		# poeira e clarão ao bater no chão
		if a < 0.45:
			brilho_suave(c, 66 + 120 * a, cor, 2.2 * (1.0 - a / 0.45))
			draw_arc(c, 50 + 130 * a, 0, TAU, 28, Color(1, 0.95, 0.85, 0.5 * (1.0 - a / 0.45)), 3.0 * (1.0 - a / 0.45) + 0.5, true)
		if j >= 0:
			brilho_suave(c, 92, cor, 2.4 * exp(-j * 2.6) + 0.5)
		girar(c, 0.10 * cai * (1 if n % 2 == 0 else -1), Vector2(z, z))
		draw_texture_rect(textura_laje(false), Rect2(-61, -61, 122, 122), false, Color(1, 1, 1, minf(1.0, a * 14.0)))
		icone_ui(q[0], Vector2(0, -3), 80, Color(1, 1, 1, minf(1.0, a * 14.0)))
		soltar_giro()
	desenhar_arte("kravenox", ce + Vector2(0, 66 - 6 * absf(sin(k * PI / 0.20833 / 2.0)) * (1.0 if j < 0 else 0.0)), 138 * gol, false)
	if j >= 0:
		# todos ao mesmo tempo: onda e raios saindo dos quadros
		for w in 3:
			var ra := 90.0 + (j * (620.0 + 140.0 * w))
			draw_arc(ce, ra, 0, TAU, 56, Color(Color(0.80, 0.60, 1.0).lerp(Color(1, 0.85, 0.6), w / 2.0), 0.75 * maxf(0.0, 1.0 - j / 0.6)), 10.0 - 2.5 * w, true)
		for n in CINE_ANEL.size():
			var q: Array = CINE_ANEL[n]
			var dir := Vector2(q[1], q[2]).normalized()
			var de := ce + Vector2(q[1], q[2]) * passo + dir * 52.0
			var pts := raio_zigue(de, de + dir * (110.0 + 900.0 * j), 8, 16.0, int(j * 24.0) * 31 + n)
			var cor: Color = ITENS[q[0]]["cor"]
			draw_polyline(pts, Color(cor, 0.55 * maxf(0.0, 1.0 - j / 0.6)), 8, true)
			draw_polyline(pts, Color(1, 1, 1, 0.9 * maxf(0.0, 1.0 - j / 0.6)), 2.6, true)
	degrade(Rect2(TELA.position.x, ALT * 0.60, TELA.size.x, ALT * 0.12), Color(0.02, 0.01, 0.04, 0.0), Color(0.02, 0.01, 0.04, 0.85))
	draw_rect(Rect2(TELA.position.x, ALT * 0.72, TELA.size.x, TELA.end.y - ALT * 0.72), Color(0.02, 0.01, 0.04, 0.85))
	letra_cartaz("CADA QUADRO", Vector2(LARG / 2, ALT * 0.745), 38, 420, minf(1.0, k * 4.0), 1.0, 0.0, Color(0.98, 0.96, 1.0), Color(0.62, 0.55, 0.70))
	if j >= 0:
		letra_cartaz("É UM GOLPE", Vector2(LARG / 2, ALT * 0.745 + 58), 60, 440, 1.0, 1.0 + 0.8 * exp(-j * 13.0))


# 5. Os irmãos: a luz do Thornox em cima, a sombra do Kravenox subindo.
func cine_irmaos(k: float) -> void:
	if k > 2.32:
		draw_rect(TELA, Color.BLACK)      # o respiro da trilha antes do nome
		return
	var sobe := 0.15 * pow(k / 2.32, 1.6)
	var x0 := TELA.position.x
	var x1 := TELA.end.x
	var yc := ALT * (0.53 - sobe)
	var inc := 0.24                          # o corte é inclinado
	var e := Vector2(x0, yc + (LARG / 2 - x0) * inc)
	var d := Vector2(x1, yc + (LARG / 2 - x1) * inc)
	# em cima, a luz
	draw_polygon(PackedVector2Array([TELA.position, Vector2(x1, TELA.position.y), d, e]), PackedColorArray([Color(0.10, 0.30, 0.55), Color(0.16, 0.42, 0.68), Color(0.02, 0.06, 0.16), Color(0.02, 0.05, 0.14)]))
	brilho_suave(Vector2(LARG * 0.60, ALT * 0.12), 360, Color(0.55, 0.85, 1.0), 1.9)
	for n in 5:
		var ar := 1.25 + n * 0.24 + 0.05 * sin(k * 1.3 + n)
		var o := Vector2(LARG * 0.66, TELA.position.y - 30)
		draw_colored_polygon(PackedVector2Array([o, o + Vector2(cos(ar), sin(ar)) * ALT, o + Vector2(cos(ar + 0.10), sin(ar + 0.10)) * ALT]), Color(0.70, 0.90, 1.0, 0.07))
	var th := cine_tex("cine/thornox.png")
	var lt := 432.0 * (1.0 + 0.03 * k)
	draw_texture_rect(th, Rect2(LARG * 0.46 + 12 * k - lt / 2, ALT * 0.085, lt, lt * th.get_height() / th.get_width()), false)
	# embaixo, a sombra: tudo o que passa do corte fica escondido
	var baixo := PackedVector2Array([e, d, Vector2(x1, TELA.end.y), Vector2(x0, TELA.end.y)])
	draw_polygon(baixo, PackedColorArray([Color(0.42, 0.04, 0.05), Color(0.50, 0.07, 0.05), Color(0.05, 0.0, 0.02), Color(0.03, 0.0, 0.02)]))
	var f := cine_tex("cine/figura.png")
	var lf := 640.0 * (1.0 + 0.05 * k)
	var r := Rect2(Vector2(LARG * 0.54 - 14 * k, ALT * (0.80 - sobe)) - Vector2(lf * 0.4995, lf * f.get_height() / f.get_width() * 0.314), Vector2(lf, lf * f.get_height() / f.get_width()))
	var uv := PackedVector2Array()
	for p in baixo:
		uv.append((p - r.position) / r.size)
	draw_polygon(baixo, PackedColorArray([Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE]), uv, f)
	cine_olhos_em(r, 1.0, 0.9 + 0.5 * sin(k * 10.0))
	# a fenda entre os dois
	var fenda := raio_zigue(e, d, 15, 5.0 + 5.0 * k, int(k * 18.0) * 7)
	draw_polyline(fenda, Color(0.75, 0.55, 1.0, 0.35), 16, true)
	draw_polyline(fenda, Color(1.0, 0.85, 0.70, 0.7), 6, true)
	draw_polyline(fenda, Color(1, 1, 1, 0.95), 2.2, true)
	var g := (d - e).angle()
	var a := minf(1.0, k * 5.0)
	letra_cartaz("THORNOX", Vector2(124 + 10 * k, e.y - (124 - x0) * inc - 42), 38, 230, a, 1.0, g, Color(0.94, 0.99, 1.0), Color(0.36, 0.66, 0.95))
	letra_cartaz("KRAVENOX", Vector2(LARG * 0.56 - 12 * k, ALT * 0.895), 48, 330, a, 1.0, g, Color(1.0, 0.90, 0.84), Color(0.86, 0.20, 0.14))
	if k > 2.16:
		draw_rect(TELA, Color(0, 0, 0, (k - 2.16) / 0.16))


# 6. O nome.
func cine_nome(k: float) -> void:
	cobrir(fundo, TELA.grow(30 - 5 * k), Color(0.52, 0.40, 0.60))
	var pe := Vector2(LARG / 2, ALT * 0.955)
	var al := minf(ALT * 0.60, 600.0) * (1.0 + 0.10 * exp(-k * 6.0) + 0.012 * k)
	for g in [[360.0, 1.5], [230.0, 1.3]]:
		brilho_suave(pe - Vector2(0, al * 0.60), g[0], Color(1.0, 0.16, 0.08), g[1])
	# relâmpagos atrás, cada vez mais raros
	for n in 3:
		var q := fmod(k * 1.1 + n * 0.41, 1.0)
		if q < 0.12 and k < 2.6:
			var x := LARG * (0.12 + 0.76 * fmod(n * 0.618 + floorf(k * 1.1 + n * 0.41) * 0.37, 1.0))
			var pts := raio_zigue(Vector2(x, TELA.position.y), Vector2(x + 40 - 40 * n, ALT * 0.62), 10, 18, int(k * 30.0) + n * 77)
			draw_polyline(pts, Color(0.70, 0.45, 1.0, 0.5), 7, true)
			draw_polyline(pts, Color(1, 1, 1, 0.9), 2, true)
	draw_texture_rect(vinheta, TELA, false)
	brasas(Vector2(LARG / 2, ALT * 0.92), 34)
	var f := cine_tex("cine/figura.png")
	var s := Vector2(al * f.get_width() / f.get_height(), al)
	var r := Rect2(pe - Vector2(s.x / 2, s.y), s)
	draw_texture_rect(f, r, false)
	cine_olhos_em(r, 1.0, 0.9 + 0.4 * sin(k * 4.0))
	degrade(Rect2(TELA.position.x, ALT * 0.84, TELA.size.x, TELA.end.y - ALT * 0.84), Color(0.03, 0.01, 0.04, 0.0), Color(0.03, 0.01, 0.04, 0.9))
	logo(Vector2(LARG / 2, ALT * 0.195), 446.0 * (1.0 + 0.75 * exp(-k * 11.0) + 0.012 * k))
	var some := clampf((k - (CINE_FIM - CINE_NOME - 0.6)) / 0.55, 0.0, 1.0)
	if some > 0:
		draw_rect(TELA, Color(0, 0, 0, some))


func desenhar_abertura() -> void:
	desenhar_fundo(0.42)
	var base := Vector2(LARG / 2, ALT - 250)
	brasas(base)
	logo(Vector2(LARG / 2, 150 + (ALT - ALT_BASE) * 0.25), 430)
	pedestal(base, 250)
	brilho_suave(base + Vector2(0, -130), 170, VERMELHO, 0.55)
	desenhar_kx(base + Vector2(0, -26 - sin(tempo * 1.4) * 3), 270)
	if festa():
		gorro(base + Vector2(0, -26 - sin(tempo * 1.4) * 3), alt_kx(270))
		neve()
	var fr := clampf(t_tela / dura_abertura, 0, 1)
	if fr < 1:
		barra_cheia(Rect2(LARG / 2 - 160, ALT - 172, 320, 24), lerpf(barra_ini, 1.0, fr), Color8(240, 80, 60), Color8(130, 16, 24))
		escrever(MSG_ABERTURA[2 if barra_ini > 0 else mini(int(fr * 3), 2)], Vector2(LARG / 2, ALT - 122), 18, Color(BRANCO, 0.9))
	else:
		var a := 0.55 + 0.45 * sin(tempo * 4)
		escrever(MSG_ABERTURA[3], Vector2(LARG / 2, ALT - 150), 23, Color(Color8(255, 226, 170), a), true, fonte_titulo)
		if novato():
			botao_ic(Rect2(LARG / 2 - 110, ALT - 92, 220, 44), "Já tenho conta", CINZA, "internet")
		elif not falta_ver_cine():
			botao_ic(Rect2(LARG / 2 - 110, ALT - 92, 220, 44), "Ver abertura", CINZA, "seta")
	desenhar_popup()
	desenhar_cortinas()
	transicao()


# Barra de progresso do kit: moldura e enchimento com brilho.
func barra_cheia(r: Rect2, fr: float, claro: Color, escuro: Color) -> void:
	placa9("barra", r, 10)
	fr = clampf(fr, 0, 1)
	if fr <= 0:
		return
	var m := clampf(r.size.y * 0.17, 2.6, 5.0)
	var d := Rect2(r.position + Vector2(m + 1, m), Vector2((r.size.x - 2 * m - 2) * fr, r.size.y - 2 * m - 0.6))
	degrade(d, claro, escuro)
	draw_rect(Rect2(d.position, Vector2(d.size.x, d.size.y * 0.34)), Color(1, 1, 1, 0.16))
	if fr < 0.995:
		draw_rect(Rect2(d.end.x - 2, d.position.y, 2, d.size.y), Color(1, 1, 1, 0.45))


# O pedestal de pedra com o anel aceso.
func pedestal(base: Vector2, larg: float) -> void:
	var t := ui("pedestal")
	var s := Vector2(larg, larg * t.get_height() / t.get_width())
	draw_texture_rect(t, Rect2(base + Vector2(-s.x / 2, -s.y * 0.60), s), false)
	brilho_suave(base + Vector2(0, -s.y * 0.12), larg * 0.30, VERMELHO, 0.5 + 0.2 * sin(tempo * 2.3))


# Brasas subindo atrás do Kravenox (sem guardar nada: a posição sai do tempo).
func brasas(base: Vector2, n := 22) -> void:
	for k in n:
		var v := 0.05 + 0.035 * fmod(k * 0.618, 1.0)
		var f := fmod(tempo * v + k * 0.137, 1.0)
		var x := LARG * fmod(k * 0.7548, 1.0) + sin(tempo * 0.8 + k * 2.4) * 16
		var p := Vector2(x, lerpf(base.y + 90, base.y - 420, f))
		var a := sin(f * PI) * (0.45 + 0.4 * fmod(k * 0.41, 1.0))
		draw_circle(p, 1.1 + 1.5 * fmod(k * 0.33, 1.0), Color(1.0, 0.45 + 0.3 * fmod(k * 0.27, 1.0), 0.2, a))


func desenhar_melhorias() -> void:
	desenhar_fundo(0.62)
	cabecalho("MELHORIAS", "Cada capítulo dá fragmentos. Gaste aqui para ficar mais forte.")
	var b := botoes_menu()
	for i in MELHORIAS.size():
		var m: Dictionary = MELHORIAS[i]
		var bb: Rect2 = b["melhoria%d" % i]
		var r := Rect2(12, bb.position.y - 18, LARG - 24, 80 if not maestria_visivel() else 73)
		var lv := nivel_melhoria(m["id"])
		var mx := int(m["max"])
		linha_de_lista(r, ICONE_MELHORIA.get(m["id"], "estrela"), m["nome"], m["desc"], lv, mx, VERMELHO)
		if lv >= mx:
			botao(bb, "MÁXIMO", CINZA, false)
		else:
			botao_preco(bb, custo_melhoria(m))
	if maestria_visivel():
		var bm: Rect2 = b["melhoria%d" % MELHORIAS.size()]
		var rm := Rect2(12, bm.position.y - 18, LARG - 24, 73)
		var ab := maestria_aberta()
		placa9("cartao_roxo", rm, 17, Color.WHITE if ab else Color(0.6, 0.58, 0.66))
		var cm := rm.position + Vector2(39, rm.size.y / 2)
		draw_texture_rect(ui("botao_redondo"), Rect2(cm - Vector2(31, 31), Vector2(62, 62)), false)
		if ab:
			brilho_suave(cm, 34, OURO, 0.8 + 0.2 * sin(tempo * 3))
		icone_ui("coroa" if ab else "cadeado", cm, 37 if ab else 30)
		escrever_esq("Maestria do Cisma", rm.position + Vector2(78, 26), 15, Color8(250, 214, 140) if ab else CINZA, fonte_titulo)
		if ab:
			escrever_esq("+1% de vida e de dano, sem fim", rm.position + Vector2(78, 44), 14, Color8(206, 198, 216))
			escrever_esq(tx("Nível %d") % maestria() + "  ·  +%d%%" % maestria(), rm.position + Vector2(78, 61), 13, Color8(214, 180, 255))
			botao_preco(bm, custo_maestria())
		else:
			texto_quebrado("Abre com todas as melhorias no máximo.", rm.position + Vector2(78, 32), 250, 14, CINZA, 2)
	desenhar_abas()
	desenhar_compra()
	desenhar_popup()


func ret_bicho(i: int) -> Rect2:
	return Rect2(12 + (i % 2) * 230, TOPO_MUNDOS + 6 + (i / 2) * 154 - rol_de("bestiario"), 226, 148)


const ICONE_MELHORIA := {"vida": "coracao", "essencia": "essencia", "forca": "espada", "passo": "passo", "sorte": "olhovazio", "defesa": "peledepedra", "critico": "olhosdebrasa",
	"fogueira": "fogueira", "poco": "fonte", "forja": "esmagamento", "vigia": "torre", "altar": "ecos", "biblioteca": "livro"}


# Uma linha de lista: ícone redondo, nome, descrição e as marcas de nível.
func linha_de_lista(r: Rect2, ic: String, nome: String, desc: String, lv: int, mx: int, cor: Color) -> void:
	placa9("cartao_ouro" if lv >= mx else "cartao", r, 17)
	var c := r.position + Vector2(39, r.size.y / 2)
	draw_texture_rect(ui("botao_redondo"), Rect2(c - Vector2(31, 31), Vector2(62, 62)), false)
	brilho_suave(c, 28, cor, 0.35 + 0.5 * float(lv) / mx)
	icone_ui(ic, c, 37)
	escrever_esq(encurtar(nome, fonte_titulo, 15, 246), r.position + Vector2(78, 26), 15, Color8(250, 214, 140), fonte_titulo)
	escrever_esq(encurtar(desc, fonte, 14, 244), r.position + Vector2(78, 46), 14, Color8(206, 198, 216))
	var vao := minf(15.0, 236.0 / mx)
	for k in mx:
		var p := r.position + Vector2(83 + k * vao, 62)
		var s := minf(5.4, vao * 0.46)
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, 0), p + Vector2(0, s), p + Vector2(-s, 0)]), Color(0, 0, 0, 0.8))
		s -= 1.1
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, 0), p + Vector2(0, s), p + Vector2(-s, 0)]), cor.lightened(0.15) if k < lv else Color8(62, 54, 74))


# Botão com o preço em fragmentos.
func botao_preco(r: Rect2, custo: int, sempre := false) -> void:
	var pode := sempre or int(prog["fragmentos"]) >= custo
	botao(r, "", OURO, pode, pode)
	var t := str(custo)
	var w := fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
	var x := r.get_center().x - (w + 26) / 2
	var d := Vector2(1.5, 2.5) if pode and apertado(r) else Vector2.ZERO
	icone_ui("fragmento", Vector2(x + 11, r.get_center().y - 1) + d, 26, Color.WHITE if pode else Color(0.55, 0.5, 0.55))
	escrever_esq(t, Vector2(x + 26, r.get_center().y + 7) + d, 20, BRANCO if pode else Color8(170, 150, 160))


# O monstro com luz atrás: muitos são escuros e sumiam no fundo escuro.
func retrato_monstro(tipo: String, base: Vector2, alto: float, visto := true) -> void:
	var img := img_monstro(tipo)
	var luz := Color8(120, 170, 255) if tipo == "thornox" else Color8(176, 120, 255)
	brilho_suave(base + Vector2(0, -alto * 0.48), alto * 0.95, luz, 1.1 if visto else 0.2)
	sombra_chao(base, alto * 0.44)
	if not visto:
		desenhar_arte(img, base, alto, false, Color(0, 0, 0, 0.92))
		return
	contorno(img, base, alto, false, Color(luz.lightened(0.35), 0.5))
	desenhar_arte(img, base, alto, false)


func desenhar_bestiario() -> void:
	desenhar_fundo(0.62)
	for i in ORDEM_BESTIARIO.size():
		var tipo: String = ORDEM_BESTIARIO[i]
		var info: Dictionary = MONSTROS[tipo]
		var r := ret_bicho(i)
		if r.end.y < TOPO_MUNDOS - 10 or r.position.y > ALT - 80:
			continue
		var visto: bool = prog["vistos"].has(tipo)
		var chefe: bool = info.get("chefe", false)
		caixa(r, Color(0.06, 0.05, 0.08, 0.93), 10, 1, Color(ROXO if chefe else PEDRA_BORDA, 0.8), true, 6)
		var base := r.position + Vector2(r.size.x / 2, 97)
		retrato_monstro(tipo, base, 80, visto)
		escrever_caber(info["nome"] if visto else "???", r.position + Vector2(r.size.x / 2, 112), 16, BRANCO if visto else CINZA, r.size.x - 24, false)
		var nota := "Chefe" if chefe else "Desde o capítulo %d" % MONSTRO_DESDE[tipo]
		if visto and nivel_caca(tipo) > 0:
			nota += " · caça nv %d" % nivel_caca(tipo)
		escrever_caber(nota, r.position + Vector2(r.size.x / 2, 128), 12, Color8(200, 160, 255) if chefe else CINZA, r.size.x - 24, false)
	seta_de_mais()
	cabecalho("BESTIÁRIO", "Toque num monstro para ver a ficha e o nível de caça.")
	desenhar_abas()
	desenhar_popup()


# Dica da loja: cabe em até duas linhas pequenas.
func desenhar_dica(t: String, c: Vector2, largura: float) -> void:
	t = tx(t)
	if fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x <= largura:
		escrever(t, c, 14, CINZA, false)
		return
	var palavras := t.split(" ")
	var l1 := ""
	var i := 0
	while i < palavras.size() and fonte.get_string_size((l1 + " " + palavras[i]).strip_edges(), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x <= largura:
		l1 = (l1 + " " + palavras[i]).strip_edges()
		i += 1
	var l2 := " ".join(palavras.slice(i))
	escrever(l1, c + Vector2(0, -6), 13, Color8(220, 210, 230), false)
	escrever(encurtar(l2, fonte, 13, largura), c + Vector2(0, 9), 13, Color8(220, 210, 230), false)


# ------------------------------------------------------------ arrastar com o dedo
# Segurar um item da loja (ou de um quadro) e soltar num quadro. Um toque
# rápido, sem arrastar, continua valendo como antes: toca no item e depois no
# quadro.
func comecar_arrasto(p: Vector2) -> bool:
	if estado != "loja" or vender or not escolha.is_empty() or skin_ganha_t > 0.3:
		return false
	var b := botoes()
	for i in 3:
		if b["loja%d" % i].has_point(p) and loja[i] != null and essencia >= preco(loja[i]):
			arrasto = {"de": "loja", "i": i, "p": p, "moveu": false}
			toque_ini = p
			return true
	for i in ANEL.size():
		if ret_quadro(i).has_point(p) and quadros[i] != null:
			arrasto = {"de": "quadro", "i": i, "p": p, "moveu": false}
			toque_ini = p
			return true
	return false


func soltar_arrasto(p: Vector2) -> void:
	var a := arrasto
	arrasto = {}
	if not a["moveu"]:
		clique(toque_ini)   # foi só um toque
		return
	var alvo := quadro_em(p)
	if alvo < 0:
		selec = []
		return
	selec = [a["de"], a["i"]]
	clique_quadro(alvo)
	salvar_partida()


func quadro_em(p: Vector2) -> int:
	for i in ANEL.size():
		if ret_quadro(i).grow(6).has_point(p):
			return i
	return -1


func item_arrastado():
	if arrasto.is_empty():
		return null
	if arrasto["de"] == "loja":
		return {"id": loja[arrasto["i"]], "nv": 1}
	return quadros[arrasto["i"]]


func desenhar_arrasto() -> void:
	if arrasto.is_empty() or not arrasto["moveu"]:
		return
	var item = item_arrastado()
	if item == null:
		return
	var alvo := quadro_em(arrasto["p"])
	if alvo >= 0 and not (arrasto["de"] == "quadro" and alvo == arrasto["i"]):
		var q = quadros[alvo]
		var funde: bool = q != null and q["id"] == item["id"] and q["nv"] == item["nv"] and q["nv"] < NIVEL_MAX
		var ok: bool = (q == null or funde or arrasto["de"] == "quadro") and terreno[alvo] != "maldita"
		var cor := OURO if ok else VERMELHO
		caixa(ret_quadro(alvo).grow(4), Color(0, 0, 0, 0), 9, 3, cor, false)
		brilho_suave(ret_quadro(alvo).get_center(), 60, cor, 0.8)
		if funde:
			escrever("Fundir!", ret_quadro(alvo).get_center() + Vector2(0, 30), 15, OURO)
	var c: Vector2 = arrasto["p"] + Vector2(0, -36)   # um pouco acima do dedo, para dar para ver
	caixa(Rect2(c - Vector2(40, 40), Vector2(80, 80)), Color(0.08, 0.06, 0.1, 0.85), 10, 2, OURO, true, 8)
	icone(item["id"], c, 0.95)


# A torre da fase bônus, no meio do caminho: pedra escura com o cristal roxo.
func desenhar_torre() -> void:
	var base := CENTRO + Vector2(0, 12)
	var caiu := torre_hp <= 0
	var fr := clampf(torre_hp / maxf(1.0, torre_max), 0, 1)
	var bate := Color(1.0, 0.5, 0.45) if torre_flash > 0 else (Color(0.42, 0.38, 0.44) if caiu else Color.WHITE)
	var treme := Vector2(randf_range(-2, 2), 0) if torre_flash > 0 else Vector2.ZERO
	var lado := 164.0
	sombra_chao(base, 58)
	peca("torre0" if fr > 0.66 else ("torre1" if fr > 0.28 else "torre2"), base + treme, lado, bate, 0.88)
	if caiu:
		for k in 4:
			brilho_suave(base + Vector2(-30 + k * 20, -40 - fposmod(tempo * 26 + k * 17, 60)), 34, Color8(60, 50, 66), 1.2)
		return
	if fr <= 0.28:
		for k in 3:
			brilho_suave(base + Vector2(-22 + k * 22, -88 + (k % 2) * 40), 30 + 6 * sin(tempo * 13 + k * 2), Color8(255, 110, 40), 1.3)
	var sobe := sin(tempo * 2.4) * 3
	var alto := base + Vector2(0, -lado * 0.86 + sobe)
	brilho_suave(alto, 50, ROXO.lerp(VERMELHO, clampf(1.2 - fr * 1.8, 0, 1)), 1.2 + 0.3 * sin(tempo * 3))
	icone_ui("essencia", alto, 44)
	barra_cheia(Rect2(base + Vector2(-44, -lado * 0.88 - 38), Vector2(88, 13)), fr, Color8(196, 120, 255), Color8(90, 34, 160))


# ============================================================ a tela do Kravenox
const CARTAS_KX := ["vida", "forca", "defesa", "critico"]
const CORES_FORMA := [Color8(180, 40, 40), Color8(255, 60, 30), Color8(255, 84, 28), Color8(255, 60, 34),
	Color8(255, 44, 74), Color8(250, 50, 150), Color8(190, 70, 255), Color8(120, 110, 255),
	Color8(255, 112, 34), Color8(255, 176, 60)]


# ============================================================ as formas (23/12)
# A tela Formas dizia "o Kravenox muda de forma", mas só a cor da aura mudava. Agora segue
# a folha original do Rone (evolução visual por níveis) e a regra do universo: a silhueta é
# fixa; a evolução acrescenta espinhos, marcas, olhos, aura e corrupção.
# Camadas: lâminas em brasa atrás, o corpo (com a skin que a pessoa usa), as rachaduras e os
# olhos acesos. Peças feitas em ferramentas/esculpir (formas.py, marcas.py, formas_acabamento.py).
const FORMA_TAM := [0.88, 0.90, 0.92, 0.94, 0.95, 0.96, 0.98, 1.0, 1.02, 1.04]
const FORMA_MARCA := [0, 1, 1, 1, 2, 2, 3, 3, 3, 3]
const FORMA_RET := {2: [-280, -467, 568, 184], 3: [-311, -510, 615, 481], 4: [-337, -551, 667, 532], 5: [-356, -598, 707, 586], 6: [-377, -649, 762, 639], 7: [-406, -741, 797, 736], 8: [-416, -777, 832, 773], 9: [-468, -823, 936, 819]}      # x, y, largura e altura das lâminas; 600 pontos = altura do boneco, pés em (0, 0)
const FORMA_TXT := ["Acordou fraco, com os poderes perdidos.", "A Essência volta a correr por dentro da casca.", "As primeiras lâminas brotam das costas.",
	"Quanto mais força, mais ele quer.", "A corrupção se espalha e as lâminas não param de crescer.", "O Abismo chama, e ele responde.",
	"A casca já não segura o que tem dentro.", "As lâminas viram asas.", "Até o vazio desvia do caminho dele.", "Tudo o que foi tomado, ele recuperou."]
var tex_formas := {}
var tex_mini_formas: Texture2D


func mostra_forma() -> bool:
	return not bool(prog.get("forma_escondida", false))


func alt_kx(alt: float) -> float:
	return alt * float(FORMA_TAM[forma_atual()]) if mostra_forma() else alt


# Imagens grandes: ficam só as quatro últimas na memória (lâminas e rachaduras de duas formas).
func tex_forma(nome: String, sem_cor := false) -> Texture2D:
	var arq := nome
	if sem_cor:
		nome += "-sem-cor"
	if not tex_formas.has(nome):
		while tex_formas.size() >= 4:
			tex_formas.erase(tex_formas.keys()[0])
		var img := (load("res://assets/formas/%s.png" % arq) as Texture2D).get_image()
		if img.is_compressed():
			img.decompress()
		if sem_cor:
			img.adjust_bcs(1.35, 1.15, 0.0)   # quem desenha põe a cor da skin
		img.generate_mipmaps()   # na luta ele aparece pequeno
		tex_formas[nome] = ImageTexture.create_from_image(img)
	return tex_formas[nome]


# As lâminas (e as asas), que respiram devagar. e = tamanho (1 = 600 pontos de altura). Acompanham a cor da skin:
# de prata na prata, de fogo no magma (antes eram sempre roxas e brigavam com ela)
func desenhar_costas(base: Vector2, e: float, f: int, mod := Color.WHITE) -> void:
	var sk := skin_atual()
	if not FORMA_RET.has(f) or sk == "reiasas":   # o Rei das Asas já tem as dele
		return
	var pinta := sk in SKINS_3D
	if pinta:
		mod = mod * Color(item_loja("skin_" + sk)["cor"]).lightened(0.15)
	var q: Array = FORMA_RET[f]
	var bate := sin(tempo * 1.7) * (0.012 + 0.004 * f)
	girar(base - Vector2(0, 300 * e), 0.0, Vector2(1.0 + bate, 1.0 - bate * 0.6))
	draw_texture_rect(tex_forma("forma-%d" % f, pinta), Rect2(q[0] * e, (q[1] + 300) * e, q[2] * e, q[3] * e), false, mod)
	soltar_giro()


# O Kravenox de frente, com a forma dele. f = -1: a atual (respeita a opção de esconder)
func desenhar_kx(base: Vector2, alt: float, mod := Color.WHITE, f := -1) -> void:
	if f < 0:
		if not mostra_forma():
			desenhar_arte("kravenox", base, alt, false, mod)
			return
		f = forma_atual()
	alt *= float(FORMA_TAM[f])
	var e := alt / 600.0
	var cor: Color = CORES_FORMA[f]
	desenhar_costas(base, e, f, mod)
	desenhar_arte("kravenox", base, alt, false, mod)
	if int(FORMA_MARCA[f]) > 0 and not skin_atual() in SKINS_3D:
		draw_texture_rect(tex_forma("marcas-%d" % int(FORMA_MARCA[f])), Rect2(base.x - 240 * e, base.y - 600 * e, 480 * e, 600 * e), false, Color(cor.lightened(0.12) * mod, (0.84 + 0.16 * sin(tempo * 2.1)) * mod.a))
	if f > 0 and not skin_atual() in SKINS_3D:
		for x in [-71.0, 70.0]:
			brilho_suave(Vector2(base.x + x * e, base.y - 417 * e), 74 * e, cor, (0.18 + 0.13 * f) * mod.v * (0.9 + 0.1 * sin(tempo * 3.0)))


# Miniatura pronta (as dez numa imagem só), para a tela Formas.
func mini_forma(f: int, r: Rect2, mod := Color.WHITE) -> void:
	if tex_mini_formas == null:
		tex_mini_formas = load("res://assets/formas/mini.png")
	draw_texture_rect_region(tex_mini_formas, r, Rect2((f % 5) * 260, (f / 5) * 234, 260, 234), mod)


func contar_total(id: String, n := 1) -> void:
	if robo:
		return
	var t: Dictionary = prog.get("total", {})
	t[id] = int(t.get(id, 0)) + n
	prog["total"] = t
	if id in ["fusoes", "chefes", "modos", "furias"]:
		contar_missao(id, n)


func indice_melhoria(id: String) -> int:
	for i in MELHORIAS.size():
		if MELHORIAS[i]["id"] == id:
			return i
	return 0


func nivel_kravenox() -> int:
	var n := 1
	for m in MELHORIAS:
		n += nivel_melhoria(m["id"])
	return n + maestria()


func forma_atual() -> int:
	var nv := nivel_kravenox()
	var f := 0
	for i in FORMAS_KX.size():
		if nv >= int(FORMAS_KX[i][0]):
			f = i
	return f


func cor_forma() -> Color:
	var a := cor_aura()
	if a.a > 0:
		return a
	return CORES_FORMA[forma_atual()]


func progresso_conquista(c: Dictionary) -> int:
	match c["tipo"]:
		"feitos":
			return prog["feitos"].size()
		"feitos_p":
			return prog.get("feitos_p", {}).size()
		"nivel":
			return nivel_kravenox()
		"maestria":
			return maestria()
		"estrelas":
			return total_estrelas()
		"abismo":
			return int(prog.get("abismo_dano", 0))
		"skins":
			return lista_skins().filter(func(s): return s != "" and tem("skin_" + s)).size()
		"sinergias":
			return prog.get("grimorio", {}).keys().filter(func(k): return str(k).begins_with("S:")).size()
		"lendarias":
			return prog.get("grimorio", {}).keys().filter(func(k): return str(k).begins_with("L:")).size()
	return int(prog.get("total", {}).get(c["tipo"], 0))


# Contas um pouco pesadas que as telas pedem a cada quadro: valem por meio segundo.
var lento := {}


func de_vez_em_quando(id: String, conta: Callable) -> int:
	var c: Array = lento.get(id, [-9.0, 0])
	if tempo - float(c[0]) > 0.5 or tempo < float(c[0]):
		c = [tempo, conta.call()]
		lento[id] = c
	return c[1]


func conquistas_prontas() -> int:
	return de_vez_em_quando("conquistas", contar_conquistas_prontas)


func contar_conquistas_prontas() -> int:
	var n := 0
	var pegas: Dictionary = prog.get("conquistas", {})
	for c in CONQUISTAS:
		if progresso_conquista(c) >= int(c["meta"]) and not pegas.has(c["id"]):
			n += 1
	return n


func icone_pequeno(tipo: String, c: Vector2, cor: Color) -> void:
	match tipo:
		"vida":
			draw_circle(c + Vector2(-7, -4), 9, cor)
			draw_circle(c + Vector2(7, -4), 9, cor)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-15, 0), c + Vector2(15, 0), c + Vector2(0, 16)]), cor)
			draw_circle(c + Vector2(-9, -7), 3, Color(1, 1, 1, 0.6))
		"forca":
			for k in [-1.0, 1.0]:
				draw_line(c + Vector2(-14 * k, 14), c + Vector2(13 * k, -14), Color8(220, 220, 230), 5, true)
				draw_line(c + Vector2(-10 * k, 4), c + Vector2(-3 * k, 11), cor, 4, true)
		"defesa":
			poli([c + Vector2(0, -17), c + Vector2(14, -11), c + Vector2(12, 5), c + Vector2(0, 17), c + Vector2(-12, 5), c + Vector2(-14, -11)], cor, 1.5)
			poli([c + Vector2(0, -12), c + Vector2(8, -8), c + Vector2(7, 3), c + Vector2(0, 11)], Color(1, 1, 1, 0.25))
		"critico":
			var e := []
			for k in 10:
				e.append(c + Vector2.from_angle(-PI / 2 + k * TAU / 10) * (17.0 if k % 2 == 0 else 7.0))
			poli(e, cor, 1.5)


func desenhar_kravenox_tela() -> void:
	desenhar_fundo(0.55)
	var cf := cor_forma()
	var f := forma_atual()
	var nv := nivel_kravenox()
	# poder e forma
	escrever("PODER", Vector2(LARG / 2, 136), 13, Color8(255, 170, 120), true, fonte_titulo)
	escrever(str(poder()), Vector2(LARG / 2, 166), 34, OURO, true)
	# o Kravenox com a aura da forma
	var b := botoes_menu()
	var base := Vector2(LARG / 2, b["kx_carta0"].position.y - 118)
	brasas(base, 14)
	pedestal(base + Vector2(0, 12), 210)
	brilho_suave(base + Vector2(0, -95), 150, cf, 0.7 + 0.15 * sin(tempo * 2))
	var alto_kx := minf(196.0 + (ALT - ALT_BASE) * 0.6, 270.0)
	if aura_atual() != "":
		desenhar_aura(aura_atual(), base + Vector2(0, -4), alto_kx, false)
	desenhar_kx(base + Vector2(0, -10 - sin(tempo * 1.4) * 3), alto_kx)
	if aura_atual() != "":
		desenhar_aura(aura_atual(), base + Vector2(0, -4), alto_kx, true)
	botao_icone(b["kx_formas"], "formas", "Formas")
	botao_icone(b["kx_conquistas"], "conquistas", "Conquistas", conquistas_prontas() > 0)
	botao_icone(b["kx_bestiario"], "bestiario", "Bestiário")
	botao_icone(b["kx_grimorio"], "grimorio", "Grimório")
	botao_icone(b["kx_cronicas"], "cronicas", "Crônicas")
	botao_icone(b["kx_ecos"], "ecos", "Ecos")
	botao_icone(b["kx_colecao"], "colecao", "Skins")
	# barra até a próxima forma
	var ini := int(FORMAS_KX[f][0])
	var prox := int(FORMAS_KX[f + 1][0]) if f + 1 < FORMAS_KX.size() else ini
	var fr := 1.0 if prox == ini else clampf(float(nv - ini) / float(prox - ini), 0, 1)
	var yb: float = b["kx_carta0"].position.y - 84
	barra_cheia(Rect2(30, yb, LARG - 60, 26), fr, cf.lightened(0.25), cf.darkened(0.35))
	escrever("Nível %d" % nv, Vector2(LARG / 2, yb + 12), 15, BRANCO)
	if f + 1 < FORMAS_KX.size():
		escrever_caber("Próxima forma: %s (nível %d)" % [FORMAS_KX[f + 1][1], prox], Vector2(LARG / 2, yb + 38), 14, Color8(206, 198, 216), LARG - 40)
	else:
		escrever("Forma final alcançada", Vector2(LARG / 2, yb + 38), 14, OURO)
	# atributos
	var atr := [["vida", "%d" % int((150 + 20 * nivel_melhoria("vida")) * bonus_maestria()), Color8(230, 60, 70)],
		["forca", "+%d%%" % int(round(((1.0 + 0.1 * nivel_melhoria("forca")) * bonus_maestria() - 1.0) * 100)), Color8(240, 160, 60)],
		["defesa", "-%d%%" % (3 * nivel_melhoria("defesa")), Color8(110, 170, 255)],
		["critico", "%d%%" % (3 * nivel_melhoria("critico")), Color8(200, 120, 255)]]
	# as quatro cartas de evolução
	var nomes := {"vida": "Vida", "forca": "Ataque", "defesa": "Defesa", "critico": "Crítico"}
	var fundos := {"vida": "botao_verde", "forca": "botao_ouro", "defesa": "botao_azul", "critico": "botao_roxo"}
	var curto := {"vida": "+20 de vida", "forca": "+10% de dano", "defesa": "-3% de dano sofrido", "critico": "+3% de crítico"}
	for i in 4:
		var id: String = CARTAS_KX[i]
		var m: Dictionary = MELHORIAS[indice_melhoria(id)]
		var r: Rect2 = b["kx_carta%d" % i]
		var lv := nivel_melhoria(id)
		var mx := int(m["max"])
		var cx := r.get_center().x
		var ap := apertado(r) and lv < mx
		placa9(fundos[id], r.grow(-1) if ap else r.grow(2), 14, Color(0.62, 0.62, 0.68) if not ap else Color(0.5, 0.5, 0.55))
		escrever_caber(nomes[id], Vector2(cx, r.position.y + 18), 17, BRANCO, r.size.x - 12, true, fonte_titulo)
		brilho_suave(Vector2(cx, r.position.y + 62), 40, atr[i][2], 0.9)
		icone_ui(ICONE_MELHORIA[id], Vector2(cx, r.position.y + 62), 54)
		escrever(atr[i][1], Vector2(cx, r.position.y + 104), 19, BRANCO, true)
		escrever_caber(curto[id], Vector2(cx, r.position.y + 124), 12, Color(1, 1, 1, 0.9), r.size.x - 10)
		escrever("Nv %d/%d" % [lv, mx], Vector2(cx, r.position.y + 140), 12, Color(1, 1, 1, 0.7))
		var bb := Rect2(r.position.x + 7, r.end.y - 46, r.size.x - 14, 40)
		if lv >= mx:
			botao(bb, "MÁX", CINZA, false)
		else:
			botao_preco(bb, custo_melhoria(m))
	cabecalho("KRAVENOX", tx("Forma %d") % (f + 1) + " · " + tx(FORMAS_KX[f][1]))   # aqui, e não em cima da figura: as asas das últimas formas cobriam o nome
	desenhar_abas()
	desenhar_compra()
	desenhar_popup()


func ret_forma(i: int) -> Rect2:
	var topo := TOPO_MUNDOS + 4.0
	var h := minf(150.0, (ALT - 130.0 - topo) / 5.0)
	return Rect2(12 + (i % 2) * 231, topo + (i / 2) * h, 225, h - 7)


func ret_mostra_forma() -> Rect2:
	return Rect2(LARG / 2 - 140, ret_forma(8).end.y + 7, 280, 34)


func desenhar_formas() -> void:
	desenhar_fundo(0.65)
	cabecalho("FORMAS", "O Kravenox muda de forma conforme o nível: cada melhoria comprada soma 1.")
	var f := forma_atual()
	var nv := nivel_kravenox()
	for i in FORMAS_KX.size():
		var r := ret_forma(i)
		var tem := nv >= int(FORMAS_KX[i][0])
		var cor: Color = CORES_FORMA[i]
		caixa(r, Color(0.06, 0.05, 0.08, 0.93), 10, 2 if i == f else 1, OURO if i == f else Color(PEDRA_BORDA, 0.8), true, 4)
		# como uma carta: a figura no meio, o nome embaixo, o nível no canto
		var h := r.size.y - 18
		brilho_suave(Vector2(r.get_center().x, r.position.y + h * 0.58), h * 0.72, cor, 1.1 if tem else 0.6)
		mini_forma(i, Rect2(r.get_center().x - h * 0.555, r.position.y + 2, h * 1.111, h), Color.WHITE if tem else Color(0.03, 0.02, 0.05, 1.0))
		degrade(Rect2(r.position.x + 3, r.end.y - 40, r.size.x - 6, 37), Color(0.04, 0.03, 0.06, 0.0), Color(0.04, 0.03, 0.06, 0.94))
		escrever_caber(FORMAS_KX[i][1], Vector2(r.get_center().x, r.end.y - 13), 15, BRANCO if tem else CINZA, r.size.x - 14, true)
		escrever_esq(str(int(FORMAS_KX[i][0])), r.position + Vector2(10, 21), 14, cor.lightened(0.45) if tem else CINZA, fonte_titulo)
		if i == f:
			escrever_caber("ATUAL", Vector2(r.end.x - 32, r.position.y + 15), 12, OURO, 56, true, fonte_titulo)
		elif not tem:
			icone_ui("cadeado", Vector2(r.end.x - 18, r.position.y + 17), 20, Color(0.75, 0.73, 0.8))
	botao(ret_mostra_forma(), "Mostrar no Kravenox: Sim" if mostra_forma() else "Mostrar no Kravenox: Não", VERDE if mostra_forma() else CINZA, true, mostra_forma())
	desenhar_abas()
	desenhar_popup()


func clique_formas(p: Vector2) -> bool:
	if ret_mostra_forma().has_point(p):
		prog["forma_escondida"] = mostra_forma()
		salvar()
		som("toque")
		return true
	for i in FORMAS_KX.size():
		if ret_forma(i).has_point(p):
			var falta := int(FORMAS_KX[i][0]) - nivel_kravenox()
			popup = {"titulo": FORMAS_KX[i][1], "forma": i, "so_ver": true, "sombra": falta > 0,
				"texto": FORMA_TXT[i] if falta <= 0 else (tx("Falta comprar %d melhorias") % falta if falta > 1 else tx("Falta comprar 1 melhoria"))}
			som("toque")
			return true
	return false


const CONQ_ALTO := 62.0
var ordem_conq := []   # 23/12: ao abrir a tela, os prêmios prontos vêm primeiro e os já pegos por último


func ordenar_conquistas() -> void:
	var pegas: Dictionary = prog.get("conquistas", {})
	var l := []
	for i in CONQUISTAS.size():
		var c: Dictionary = CONQUISTAS[i]
		l.append(i + (2000 if pegas.has(c["id"]) else (0 if progresso_conquista(c) >= int(c["meta"]) else 1000)))
	l.sort()
	ordem_conq = l.map(func(x): return x % 1000)


# Com dois prêmios prontos ou mais, a lista começa com um botão que pega todos.
func conq_desce() -> float:
	return 58.0 if conquistas_prontas() >= 2 else 0.0


func ret_pegar_tudo() -> Rect2:
	return Rect2(70, TOPO_MUNDOS + 10 - rol_de("conquistas"), LARG - 140, 44)


func ret_conquista(i: int) -> Rect2:
	return Rect2(12, TOPO_MUNDOS + 6 + conq_desce() + i * CONQ_ALTO - rol_de("conquistas"), LARG - 24, CONQ_ALTO - 5)


func pegar_conquistas() -> void:
	var pegas: Dictionary = prog.get("conquistas", {})
	var soma := 0
	var n := 0
	for c in CONQUISTAS:
		if progresso_conquista(c) >= int(c["meta"]) and not pegas.has(c["id"]):
			pegas[c["id"]] = true
			soma += int(c["premio"])
			n += 1
	if n == 0:
		return
	prog["conquistas"] = pegas
	lento.erase("conquistas")
	rol["conquistas"] = 0.0
	ganhar(soma, "CONQUISTA!" if n == 1 else "%d CONQUISTAS!" % n)


func desenhar_conquistas() -> void:
	desenhar_fundo(0.65)
	var pegas: Dictionary = prog.get("conquistas", {})
	var prontas := pegas.size() + conquistas_prontas()
	if ordem_conq.size() != CONQUISTAS.size():
		ordenar_conquistas()
	if conq_desce() > 0.0 and ret_pegar_tudo().end.y > TOPO_MUNDOS:
		botao_ic(ret_pegar_tudo(), tx("Pegar os %d prêmios") % conquistas_prontas(), OURO, "presente", true)
	for i in CONQUISTAS.size():
		var c: Dictionary = CONQUISTAS[ordem_conq[i]]
		var r := ret_conquista(i)
		if r.end.y < TOPO_MUNDOS - 10 or r.position.y > ALT - 80:
			continue
		var meta := int(c["meta"])
		var feito_n := mini(progresso_conquista(c), meta)
		var pronta := feito_n >= meta
		var pega: bool = pegas.has(c["id"])
		placa9("cartao_ouro" if pronta and not pega else "cartao", r, 17, Color(0.72, 0.7, 0.78) if pega else Color.WHITE)
		var ci := r.position + Vector2(33, r.size.y / 2)
		icone_ui(str(c["ic"]), ci, 36, Color.WHITE if pronta else Color(0.5, 0.47, 0.55))
		escrever_esq(encurtar(c["nome"], fonte, 15, 254), r.position + Vector2(62, 24), 15, Color8(255, 220, 150) if pronta else BRANCO)
		barra_cheia(Rect2(r.position + Vector2(62, 33), Vector2(180, 15)), float(feito_n) / meta, Color8(240, 90, 70), Color8(140, 20, 26))
		escrever_esq("%s/%s" % [num_curto(feito_n), num_curto(meta)], r.position + Vector2(250, 45), 12, Color8(206, 198, 216))
		var bb := Rect2(r.end.x - 100, r.position.y + 10, 88, 37)
		if pega:
			icone_ui("certo", bb.get_center(), 28)
		else:
			botao_preco(bb, int(c["premio"]), pronta) if pronta else botao_preco_apagado(bb, int(c["premio"]))
	seta_de_mais()
	cabecalho("CONQUISTAS", tx("%d de %d completas") % [prontas, CONQUISTAS.size()])
	desenhar_abas()
	desenhar_popup()


func botao_preco_apagado(r: Rect2, n: int) -> void:
	placa9("botao_cinza", r.grow(2), 14, Color(0.6, 0.6, 0.66))
	icone_ui("fragmento", r.get_center() + Vector2(-17, -1), 24, Color(0.6, 0.55, 0.6))
	escrever_esq(str(n), r.get_center() + Vector2(-3, 6), 17, Color8(180, 165, 175))


# ============================================================ evoluções de 9/11/2026
# (ideias-evolucao.md: bênçãos, combinações, lendárias, terreno, elites, Fúria,
# Ecos, acampamento, Abismo sem Fim, Desafio do Dia, Pactos, Crônicas)

func nb(id: String) -> int:
	return bencaos.count(id)


func pacto(id: String) -> bool:
	return tipo_partida in ["capitulo", "abismo"] and liberou("pactos") and bool(prog.get("pactos", {}).get(id, false))


func pontos_pacto() -> int:
	var n := 0
	for pc in PACTOS:
		if pacto(pc["id"]):
			n += int(pc["pts"])
	return n


func mult_pacto() -> float:
	return 1.0 + 0.15 * pontos_pacto()


func pesadelo_ativo() -> bool:
	return modo == "pesadelo" and tipo_partida == "capitulo"


func liberou(id: String) -> bool:
	for n in NOVIDADES:
		if n["id"] == id:
			return int(prog["liberado"]) >= int(n["desde"])
	return true


func nivel_obra(id: String) -> int:
	return int(prog.get("obras", {}).get(id, 0))


func nivel_caca(tipo: String) -> int:
	var n := int(prog.get("abates", {}).get(tipo, 0))
	return 3 if n >= 100 else (2 if n >= 50 else (1 if n >= 10 else 0))


func regra_desafio() -> Dictionary:
	return REGRAS_DESAFIO[clampi(int(desafio.get("regra", 0)), 0, REGRAS_DESAFIO.size() - 1)]


func desafio_regra_ativa(id: String) -> bool:
	return tipo_partida == "desafio" and regra_desafio()["id"] == id


func chance_critico() -> float:
	return 0.03 * nivel_melhoria("critico") + 0.08 * nb("certeiro")


func mult_dano() -> float:
	var m := (1.0 + 0.1 * nivel_melhoria("forca")) * bonus_maestria() * (1.0 + 0.12 * nb("furia")) * pow(1.5, nb("pacto_sangue"))
	if desafio_regra_ativa("vidro"):
		m *= 1.4
	return m * (1.0 + 0.02 * mini(combo, 10)) * (1.0 + RAIVA_PASSO * raiva_n)


func mult_quadro(i: int) -> float:
	var m := 1.0
	if terreno[i] == "fenda":
		m *= 1.5
	if nb("cantos") > 0 and canto(i):
		m *= 1.0 + 0.3 * nb("cantos")
	return m


func mult_dano_recebido() -> float:
	return (1.0 - 0.03 * nivel_melhoria("defesa")) * pow(1.2, nb("frenesi"))


func calc_hp_max() -> float:
	var v := (150.0 + 20 * nivel_melhoria("vida")) * bonus_maestria() + 30 * nb("couro")
	v *= pow(0.7, nb("pacto_sangue"))
	if pacto("fragil"):
		v *= 0.7
	if desafio_regra_ativa("vidro"):
		v *= 0.6
	return roundf(v)


func calc_k_vel() -> float:
	# em caminhos maiores ele anda um pouco mais rápido, para a volta não demorar demais
	return 1.4 * (1.0 + 0.06 * nivel_melhoria("passo")) * sqrt(ROTA.size() / 12.0) * (1.0 + 0.12 * nb("ligeiro")) * pow(1.3, nb("frenesi"))


func trocas_por_onda() -> int:
	if desafio_regra_ativa("sem_trocas"):
		return 0
	return 1 + nivel_melhoria("sorte") + nb("troca")


var ultima_vibra := 0


func tremer(forca: float, ms: int) -> void:
	tremor = maxf(tremor, forca)
	if vibracao_ligada and not robo and ms > 0 and Time.get_ticks_msec() - ultima_vibra > 150:
		ultima_vibra = Time.get_ticks_msec()
		Input.vibrate_handheld(ms)


# ------------------------------------------------------------ terreno
func montar_terreno() -> void:
	terreno = []
	terreno.resize(ANEL.size())
	terreno.fill("")
	if not liberou("terreno") or mundo_de(capitulo) < 2:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = capitulo * 7919 + (17 if tipo_partida == "abismo" else 0) + (hash(str(desafio.get("dia", ""))) if tipo_partida == "desafio" else 0)
	var n := 1 + (1 if mundo_de(capitulo) >= 6 else 0) + (1 if ANEL.size() >= 16 else 0)
	var tipos := ["fenda", "altar", "maldita"]
	for _k in n:
		var i := rng.randi_range(1, ANEL.size() - 1)
		if terreno[i] == "":
			terreno[i] = tipos[rng.randi_range(0, 2)]


func vizinhos(i: int) -> Array:
	var v := []
	var n := ROTA.size()
	for p in n:
		if ROTA[p] == i:
			for q in [ROTA[(p - 1 + n) % n], ROTA[(p + 1) % n]]:
				if q != i and not q in v:
					v.append(q)
	return v


func canto(i: int) -> bool:
	var n := ROTA.size()
	var p := ROTA.find(i)
	if p < 0 or cruzamento(i):
		return false
	var a: Vector2i = ANEL[ROTA[(p - 1 + n) % n]]
	var b: Vector2i = ANEL[i]
	var c: Vector2i = ANEL[ROTA[(p + 1) % n]]
	return (b - a) != (c - b)


# ------------------------------------------------------------ combinações e lendárias
func nome_sinergia(a: String, b: String) -> String:
	if a == b:
		return "Eco"
	for sn in SINERGIAS:
		if (sn["a"] == a and sn["b"] == b) or (sn["a"] == b and sn["b"] == a):
			return sn["nome"]
	return ""


func sinergias_do(i: int) -> Array:
	var v := []
	var q = quadros[i]
	if q == null or not liberou("sinergias"):
		return v
	for j in vizinhos(i):
		var o = quadros[j]
		if o == null:
			continue
		var nome := nome_sinergia(q["id"], o["id"])
		if nome != "" and not nome in v:
			v.append(nome)
	return v


func descobrir(chave: String, texto: String) -> void:
	if robo:
		return
	var g: Dictionary = prog.get("grimorio", {})
	if g.has(chave):
		return
	g[chave] = true
	prog["grimorio"] = g
	if texto != "":
		aviso(texto, 3.0)
		som("nivel")


func evoluir_lendarias() -> void:
	for i in ANEL.size():
		var q = quadros[i]
		if q == null or q.get("lend", false) or int(q["nv"]) < NIVEL_MAX or not LENDARIAS.has(q["id"]):
			continue
		var par: String = LENDARIAS[q["id"]]["par"]
		if quadros.any(func(o): return o != null and o["id"] == par):
			q["lend"] = true
			anel(centro_quadro(i), 10, 140, 0.9, OURO)
			tremer(0.5, 120)
			som("chefe")
			descobrir("L:" + str(q["id"]), "")
			contar_total("lendarias")
			aviso("LENDÁRIO: %s!" % LENDARIAS[q["id"]]["nome"], 3.5)


# ------------------------------------------------------------ escolhas entre as ondas
func oferecer_escolha() -> void:
	if tipo_partida == "abismo":
		if onda % 3 == 0 and liberou("bencaos"):
			abrir_bencaos()
		return
	if onda == 2 and liberou("encruzilhada"):
		escolha = {"tipo": "encruzilhada", "titulo": "ENCRUZILHADA", "texto": "Três caminhos se abrem no meio do capítulo.", "opcoes": [
			{"id": "livro", "nome": "Trilha do Livro", "desc": "um trecho deste capítulo do livro e uma escolha"},
			{"id": "elite", "nome": "Caminho da Elite", "desc": "a próxima onda é só de elites; vencendo, +25 de essência e +3 fragmentos"},
			{"id": "fogueira", "nome": "Fogueira", "desc": "cura toda a vida e dá 20 de escudo"}]}
	elif onda in [1, 3] and liberou("bencaos"):
		abrir_bencaos()


func abrir_bencaos() -> void:
	# cada bênção vale no máximo 3 vezes na mesma partida
	var boas := BENCAOS.filter(func(x): return not x.get("sombria", false) and nb(x["id"]) < 3)
	boas.shuffle()
	var ops := boas.slice(0, 3)
	var sombrias := BENCAOS.filter(func(x): return x.get("sombria", false) and nb(x["id"]) < 3)
	if not sombrias.is_empty():
		if ops.size() < 3:
			ops.append(sombrias.pick_random())
		elif randf() < 0.3:
			ops[2] = sombrias.pick_random()
	if ops.is_empty():
		return
	escolha = {"tipo": "bencao", "titulo": "ESCOLHA UMA BÊNÇÃO", "texto": "Aqui, cada bênção vale por duas." if no_mapa("erya") else "Vale até o fim do capítulo.", "opcoes": ops}


func trecho(c: int) -> String:
	if idioma == "en" and trechos_en.has(str(c)):
		return str(trechos_en[str(c)])
	return str(trechos.get(str(c), ""))


const ESPERA_ESCOLHA := 0.4   # as cartas abrem com o dedo do jogador ainda na tela: um toque nesse instante não escolhe
var escolha_t := 9.0


func escolher(i: int) -> void:
	escolha_t = 0.0
	var op: Dictionary = escolha["opcoes"][i]
	var tipo: String = escolha["tipo"]
	escolha = {}
	som("nivel")
	match tipo:
		"hab":
			aplicar_hab(op["id"])
		"bencao":
			aplicar_bencao(op["id"])
			if no_mapa("erya") and nb(op["id"]) < 3:
				aplicar_bencao(op["id"])   # nas Mil Portas, cada bênção vale por duas
		"encruzilhada":
			match op["id"]:
				"livro":
					var t := trecho(capitulo)
					if t == "":
						t = "O caminho segue pelo capítulo %d." % capitulo
					escolha = {"tipo": "evento", "titulo": CAPITULOS[capitulo - 1].to_upper(), "texto": "“%s”" % t, "opcoes": [
						{"id": "descansar", "nome": "Descansar", "desc": "cura toda a vida"},
						{"id": "vozes", "nome": "Ouvir a Essência", "desc": "ganha uma bênção ao acaso, mas perde 20% da vida"},
						{"id": "seguir", "nome": "Seguir em frente", "desc": "+20 de essência"}]}
				"elite":
					onda_elite = true
					aviso("A próxima onda é só de elites!", 3.0)
				"fogueira":
					hp = hp_max
					escudo = maxf(escudo, 20.0)
					aviso("A fogueira cura toda a vida", 2.5)
		"evento":
			match op["id"]:
				"descansar":
					hp = hp_max
				"vozes":
					var boas := BENCAOS.filter(func(x): return not x.get("sombria", false))
					aplicar_bencao(boas.pick_random()["id"])
					hp = maxf(1.0, hp * 0.8)
				"seguir":
					essencia += 20
	salvar_partida()


func aplicar_bencao(id: String) -> void:
	bencaos.append(id)
	var antes := hp_max
	hp_max = calc_hp_max()
	if hp_max > antes:
		hp += hp_max - antes
	hp = minf(hp, hp_max)
	k_vel = calc_k_vel()
	if id == "troca":
		trocas_gratis += 1
	for b in BENCAOS:
		if b["id"] == id:
			aviso("Bênção: %s" % b["nome"], 2.5)
	contar_total("bencaos")


# ------------------------------------------------------------ Fúria e Ecos
func soltar_furia() -> void:
	furia = 0.0
	contar_total("furias")
	var f := forma_atual()
	var dano := (30.0 + 22.0 * f) * (1.0 + 0.1 * nivel_melhoria("forca")) * bonus_maestria() * (1.0 + 0.08 * capitulo)
	for m in monstros.duplicate():
		ferir(m, dano * (0.5 if m["chefe"] else 1.0))
	hp = minf(hp_max, hp + hp_max * 0.1)
	anel(k_vis, 20, 460, 0.7, cor_forma())
	anel(k_vis, 10, 240, 0.5, BRANCO)
	tremer(1.0, 160)
	lento_t = 0.5
	som("thornox")
	fx_furia = {"t": 0.0, "nome": str(FORMAS_KX[f][1]), "cor": cor_forma()}


# 23/12: a Fúria é o golpe mais forte do jogo e ganhou uma entrada à altura: um
# clarão e uma faixa com o olhar do Kravenox (na skin em uso) e o nome da forma.
var fx_furia := {}


func desenhar_faixa_furia() -> void:
	if fx_furia.is_empty():
		return
	fx_furia["t"] += get_process_delta_time()
	var t: float = fx_furia["t"]
	if t > 1.25:
		fx_furia = {}
		return
	var cor: Color = fx_furia["cor"]
	if t < 0.3:
		draw_rect(TELA, Color(cor.lightened(0.55), 0.55 * (1.0 - t / 0.3)))
	var entra := 1.0 - pow(1.0 - clampf(t / 0.18, 0, 1), 3)
	var sai := pow(clampf((t - 1.0) / 0.25, 0, 1), 2)
	var x := lerpf(-LARG - 60, 0, entra) + sai * (LARG + 60)
	var y := 150.0 + (ALT - ALT_BASE) * 0.12
	var h := 112.0
	var topo_e := Vector2(x - 30, y + 14)
	var topo_d := Vector2(x + LARG + 30, y - 14)
	var baixo := Vector2(0, h)
	draw_polygon(PackedVector2Array([topo_e, topo_d, topo_d + baixo, topo_e + baixo]), PackedColorArray([Color(cor.darkened(0.78), 0.97), Color(cor.darkened(0.25), 0.97), Color(cor.darkened(0.62), 0.97), Color(0.03, 0.01, 0.05, 0.97)]))
	# riscos de velocidade
	for k in 11:
		var py := 10.0 + float((k * 37) % 96)
		var px := fmod(float((k * 131) % 560) + t * (700.0 + 60 * k), 620.0) - 70
		draw_line(Vector2(x + px, y + 14 - px * 0.053 + py), Vector2(x + px + 90, y + 14 - (px + 90) * 0.053 + py), Color(1, 1, 1, 0.13), 2)
	var sk := skin_atual()
	var tk: Texture2D = tex["kravenox"] if sk == "" else textura_skin(sk, "kravenox")
	brilho_suave(Vector2(x + 108, y + 62), 110, cor, 1.1)
	draw_texture_rect_region(tk, Rect2(Vector2(x + 8, y - 26 - 4 * entra), Vector2(212, 140)), busto_da_skin(tk, Rect2(48, 0, 384, 384.0 * 140.0 / 212.0)))
	for b in [topo_e, topo_e + baixo]:
		draw_line(b, b + (topo_d - topo_e), Color(0.10, 0.04, 0.02), 7, true)
		draw_line(b, b + (topo_d - topo_e), OURO, 3.5, true)
	var pulo := 1.0 + 0.35 * (1.0 - clampf(t / 0.28, 0, 1))
	letreiro("FÚRIA!", Vector2(x + 342, y + 40), int(42 * pulo), 250, Color8(255, 246, 226), cor.lightened(0.25))
	escrever_caber(tx(fx_furia["nome"]).to_upper(), Vector2(x + 342, y + 78), 16, Color8(255, 226, 170), 240, true, fonte_titulo)


func eco_liberado(e: Dictionary) -> bool:
	return prog.get("baus", {}).has(str(e["bau"]))


func eco_atual() -> Dictionary:
	var id := str(prog.get("eco", ""))
	for e in ECOS:
		if e["id"] == id and eco_liberado(e):
			return e
	return {}


var eco_sobra := 0.0


func pos_eco() -> Vector2:
	return k_vis + Vector2(cos(tempo * 2.2) * 40, sin(tempo * 2.2) * 14 - 44)


func atualizar_eco(dt: float) -> void:
	var e := eco_atual()
	if e.is_empty():
		return
	eco_t -= dt
	if eco_t > 0:
		return
	var f := 1.0 + 0.25 * nivel_obra("altar")
	var pe := pos_eco()
	match e["id"]:
		"rubro":
			eco_t = 2.0
			var alvo = mais_perto(pe)
			if alvo != null and alvo["pos"].distance_to(pe) < 280:
				efeitos.append({"t": "raio", "a": pe, "b": alvo["pos"], "vida": 0.2})
				ferir(alvo, (10.0 + 1.5 * capitulo) * f * (1.0 + 0.1 * nivel_melhoria("forca")) * bonus_maestria())
		"verde":
			eco_t = 4.0
			if hp < hp_max:
				var c := 4.0 * f
				hp = minf(hp_max, hp + c)
				texto_voa(pe, "+%d" % int(c), VERDE, 15)
		"dourado":
			eco_t = 4.0
			eco_sobra += f
			var g := int(eco_sobra)
			eco_sobra -= g
			g = rende("dourado", g, TETO_FASE["dourado"])
			if g > 0:
				essencia += g
				texto_voa(pe, "+%d" % g, OURO, 15)
		"azul":
			eco_t = 4.0
			escudo = minf(60.0, escudo + 5.0 * f)


# ------------------------------------------------------------ arriscar depois do bônus
func pode_arriscar() -> bool:
	return tipo_partida == "capitulo" and bonus_res in ["ok", "risco"] and (bonus_res == "risco" or prog["feitos"].size() >= 3 or modo == "pesadelo")


func arriscar() -> void:
	em_risco = true
	risco_n += 1
	estado = "loja"
	bonus_res = ""
	limpar_partida()
	monstros.clear()
	fila.clear()
	tiros.clear()
	descanso_entre_ondas()
	aviso("Mais uma onda! Se cair, fica com metade do pote", 3.0)


func guardar_pote() -> void:
	if risco_pote > 0:
		prog["fragmentos"] = int(prog["fragmentos"]) + risco_pote
		premio_fim += risco_pote
		risco_pote = 0
		prog.erase("pote")
		salvar()
	em_risco = false


# ------------------------------------------------------------ Abismo sem Fim e Desafio do Dia
var abismo_novo_rec := false


var abismo_rec_inicio := 0


func comecar_abismo() -> void:
	abismo_rec_inicio = int(prog.get("abismo_dano", 0))
	tipo_partida = "abismo"
	capitulo = clampi(int(prog["liberado"]), 4, TOTAL_CAPITULOS)
	tela = "jogo"
	novo_jogo()
	retomar_partida()


func fim_abismo() -> void:
	var feitas := maxi(0, onda - 1)
	prog["abismo_rec"] = maxi(int(prog.get("abismo_rec", 0)), feitas)
	abismo_novo_rec = int(dano_partida) > abismo_rec_inicio
	prog["abismo_dano"] = maxi(int(prog.get("abismo_dano", 0)), int(dano_partida))
	enviar_recorde("abismo", int(dano_partida))
	premio_fim = int(round(feitas * (0.5 + mundo_de(capitulo) / 8.0) * mult_pacto()))
	prog["fragmentos"] = int(prog["fragmentos"]) + premio_fim
	limpar_partida()
	salvar()


func gerar_desafio() -> Dictionary:
	var dia := hoje()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("desafio " + dia)
	var lib := clampi(int(prog["liberado"]), 2, TOTAL_CAPITULOS)
	var cap := rng.randi_range(maxi(2, lib - 10), lib)
	var regra := rng.randi_range(0, REGRAS_DESAFIO.size() - 1)
	var ataques := ["garras", "espinhos", "raio", "esmagamento", "rasgo"].filter(func(k): return ITEM_DESDE[k] <= cap)
	var armas := []
	while armas.size() < mini(2, ataques.size()):
		var a: String = ataques[rng.randi_range(0, ataques.size() - 1)]
		if not a in armas:
			armas.append(a)
	return {"dia": dia, "regra": regra, "capitulo": cap, "armas": armas}


func desafio_feito_hoje() -> bool:
	return prog.get("desafio_dia", "") == hoje()


# 16/11: uma tentativa por dia no Desafio do Dia. Vencendo ou perdendo, ele
# só volta no dia seguinte; a partida em andamento (salva entre as ondas)
# continua podendo ser retomada.
func tentar_desafio() -> void:
	var pt := partida_guardada()
	var em_andamento := not pt.is_empty() and str(pt.get("tipo", "")) == "desafio" and str(pt.get("desafio", {}).get("dia", "")) == hoje()
	if desafio_feito_hoje():
		som("dano")
		popup = {"titulo": "DESAFIO DO DIA", "texto": "Você já venceu o desafio de hoje! Um novo desafio chega amanhã."}
		return
	if str(prog.get("desafio_tentado", "")) == hoje() and not em_andamento:
		som("dano")
		popup = {"titulo": "DESAFIO DO DIA", "texto": "Você já usou a tentativa de hoje. Um novo desafio chega amanhã!"}
		return
	prog["desafio_tentado"] = hoje()
	salvar()
	som("gema")
	comecar_desafio()


func comecar_desafio() -> void:
	desafio = gerar_desafio()
	tipo_partida = "desafio"
	capitulo = int(desafio["capitulo"])
	tela = "jogo"
	novo_jogo()
	var pt := partida_guardada()
	if not pt.is_empty() and str(pt.get("tipo", "")) == "desafio" and str(pt.get("desafio", {}).get("dia", "")) == hoje():
		retomar_partida()


func fim_desafio(venceu: bool) -> void:
	if venceu:
		irmao_venceu()
	if venceu and not desafio_feito_hoje():
		premio_fim = 15 + 3 * mundo_de(capitulo)
		prog["desafio_dia"] = hoje()
		contar_total("desafios")
	elif venceu:
		premio_fim = 2
	else:
		premio_fim = maxi(0, onda - 1)
	prog["fragmentos"] = int(prog["fragmentos"]) + premio_fim
	limpar_partida()
	salvar()


# ============================================================ telas novas
func ontem() -> String:
	var bias := int(Time.get_time_zone_from_system().get("bias", 0))
	return Time.get_date_string_from_unix_time(int(agora()) + bias * 60 - 86400)


# Ao chegar à tela inicial: presente de quem voltou depois de muito tempo e
# o aviso de cada novidade liberada (uma por vez).
# Uma vez por versão grande, quem já jogava vê a lista do que mudou.
const NOTAS_VERSAO := "2026-12-26c"
const NOTAS := [   # [versão em que entrou, ícone, texto], da mais nova para a mais velha
	["2026-12-26c", "modos", "Os dois polegares valem: ande com um e bata com o outro na Horda e no Duelo"],
	["2026-12-26c", "cronicas", "Consertos: a conversa que você já viu não volta mais ao reabrir o jogo, e o pote de quem arrisca fica guardado"],
	["2026-12-26b", "acampamento", "O Acampamento virou um lugar de verdade: cada construção aparece na clareira e cresce em três tamanhos"],
	["2026-12-26b", "modos", "Modos refeitos: salas esculpidas, a Horda vem em bandos, a Caçada tem saltos e reforços, e no Refúgio eles entram se a porta cair"],
	["2026-12-26b", "ecos", "Ecos, ícones e avisos esculpidos, e cartazes novos em Modos e em Mais jogos"],
	["2026-12-26a", "loja", "As auras ganharam vida: cada uma tem o seu círculo no chão, peças em volta e luzes que voam"],
	["2026-12-26a", "passe", "Molduras esculpidas para os quadros com poder, e um corvo novo"],
	["2026-12-25e", "irmaos", "Quem luta ao lado do Kravenox agora corre com as próprias pernas"],
	["2026-12-25e", "cronicas", "Crônicas em quadros: cada capítulo vencido vira uma cena com quem aparece nele, e os mundos ganharam cartazes novos"],
	["2026-12-25c", "loja", "Loja nova, com skins esculpidas em 3D que andam de verdade na luta, mascotes, caminhos e trajes para a família"],
	["2026-12-25c", "colecao", "Todas as skins foram refeitas em 3D, uma por uma: cristal, prata, vitral, magma... Quem já tinha ganhou a versão nova"],
	["2026-12-25c", "livro", "Veja a história desde o começo sem recomeçar o jogo: toque no rosto do Kravenox e em Crônicas"],
	["2026-12-25c", "passe", "O primeiro mascote é de graça: a Estrela da Origem, no nível 15 do Passe"],
	["2026-12-25a", "cronicas", "A história do livro entrou no jogo: uma conversa curta antes de cada capítulo, com as falas do livro"],
	["2026-12-25a", "irmaos", "Mais de trinta personagens do livro ganharam rosto, do Arauto à menina Azul"],
	["2026-12-25a", "livro", "Dá para pular, rever nas Crônicas e desligar nos Ajustes"],
	["2026-12-24d", "esmagamento", "Os dez poderes têm símbolos novos, esculpidos em 3D"],
	["2026-12-24d", "espinhos", "Golpes refeitos: os espinhos brotam e voam, o chão racha até onde o Esmagamento alcança, e o Rasgo corta em meia-lua"],
	["2026-12-24d", "irmaos", "Quem luta com o Kravenox agora anda na trilha e cuida do outro lado do caminho"],
	["2026-12-24b", "irmaos", "A Erya e a Mãe se juntam à família: cinco companheiros, cada um com um poder e dez formas"],
	["2026-12-24b", "caveira", "Dois chefes novos, como o livro descreve: Caos, de seis olhos, e o Primeiro Irmão, de seis asas"],
	["2026-12-24b", "mundos", "Dois mapas novos: As Mil Portas e O Entre, com regra e música próprias"],
	["2026-12-24a", "mundos", "Os 19 mundos têm cara nova: um caminho diferente em cada um, com neve, brasas, páginas ao vento e vaga-lumes"],
	["2026-12-24a", "irmaos", "Thornox, Lyra e Seraphyne lutam ao lado do Kravenox: cada um tem um poder e dez formas para conquistar"],
	["2026-12-24a", "fragmento", "Três mapas novos, um de cada irmão, com regra e música próprias"],
	["2026-12-23m", "formas", "O Kravenox agora muda de forma de verdade: lâminas, rachaduras em brasa e asas"],
	["2026-12-23m", "escudo", "Thornox refeito: um guardião de luz que cresce junto com os mundos"],
	["2026-12-23l", "tempo2", "Abre mais rápido: tela de carregamento nova e 2,5 MB a menos para baixar"],
	["2026-12-23k", "batalha", "Abertura animada: para ver de novo, toque em Ver abertura na primeira tela"],
	["2026-12-23j", "som", "Som mais sombrio: músicas regravadas e efeitos novos na luta"],
	["2026-12-23i", "caveira", "Todos os monstros e chefes refeitos, do jeito que o livro descreve"],
	["2026-12-23i", "modos", "Colosso: o Gigante do Vazio agora é uma montanha viva"],
	["2026-12-23i", "dado", "Loja mais justa: cada troca seguida custa 1 a mais, e a Fonte seca depois de 5 passadas"],
	["2026-12-23i", "fogueira", "Perdeu? A Raiva do Cisma dá +8% de dano na próxima tentativa"],
	["2026-12-23f", "livro", "A história do livro abre cada mundo novo"],
	["2026-12-23f", "coroa", "Maestria: sem fim, para quem já comprou todas as melhorias"],
	["2026-12-23f", "conquistas", "Conquistas: pegue todos os prêmios de uma vez"],
	["2026-12-23", "modos", "Horda, Colosso, Refúgio e Caçada com níveis sem fim"],
	["2026-12-23", "estrelaOuro", "Estrelas nos capítulos: a cada 12, um Baú das Estrelas"],
	["2026-12-23", "batalha", "Monstros e chefes novos, vindos do livro"],
	["2026-12-23", "passe", "Passe do Cisma: temporada 2, O Eco das Estrelas"],
]


# 23/12: quando começa uma temporada do Passe, uma janela conta (ela vira sozinha, pela data).
func avisar_temporada() -> bool:
	if not temporada_ativa() or not aparece("passe"):
		return false
	var agora_t := temporada_idx()
	var antes := int(numero_do_save("temp_vista")) if prog.has("temp_vista") else agora_t
	prog["temp_vista"] = agora_t
	if agora_t <= antes:
		return false
	salvar()
	var tp := temporada_def()
	var nomes := []
	for trilha in (["gratis", "pago"] if mostra_pago() else ["gratis"]):
		for n in tp[trilha]:
			var id := str(tp[trilha][n].get("item", ""))
			if id.begins_with("skin_"):
				nomes.append(tx(item_loja(id)["nome"]).replace("Kravenox ", "").replace(" Kravenox", "").trim_prefix("de ").trim_prefix("do ").trim_prefix("da "))
	var lista := [["passe", "20 níveis de prêmios, do começo."]]
	if not nomes.is_empty():
		lista.append(["colecao", tx("Skins novas: ") + ", ".join(PackedStringArray(nomes)) + "."])
	lista.append(["certo", "O que você já ganhou continua seu."])
	popup = {"titulo": "PASSE: TEMPORADA NOVA", "texto": "", "lista": lista}
	som("nivel")
	return true


func notas_novas() -> Array:
	var vista := str(prog.get("notas_vistas", ""))
	return NOTAS.filter(func(n): return str(n[0]) > vista).slice(0, 6).map(func(n): return [n[1], n[2]])   # as seis mais novas: mais que isso não cabe na tela


func checar_novidades() -> void:
	if not robo and popup.is_empty() and str(prog.get("notas_vistas", "")) != NOTAS_VERSAO:
		var notas := notas_novas()
		prog["notas_vistas"] = NOTAS_VERSAO
		if not prog["feitos"].is_empty() and not notas.is_empty():
			salvar()
			popup = {"titulo": "O QUE HÁ DE NOVO", "texto": "", "lista": notas}
			som("nivel")
			return
	if robo or not popup.is_empty():
		return
	if prog.get("beta", "") == "escolher":
		tela = "beta"
		return
	if prog.get("volta_pendente", false):
		prog.erase("volta_pendente")
		ganhar(20 + 5 * mundo_de(int(prog["liberado"])), "BEM-VINDO DE VOLTA")
		popup["extra"] = "Fúria pela metade nas próximas 3 partidas"
		return
	# 23/12: tudo que abriu aparece numa janela só (antes era um aviso por visita, e
	# eles chegavam depois de o jogador já ter usado a novidade)
	var vistas: Dictionary = prog.get("novidades", {})
	var novas := []
	if prog["feitos"].size() > 6 or not prog.get("feitos_p", {}).is_empty():
		vistas["pesadelo"] = true   # quem já passou dali conhece o Pesadelo
	for n in NOVIDADES:
		if int(prog["liberado"]) >= int(n["desde"]) and not vistas.has(n["id"]) and novas.size() < 5:
			vistas[n["id"]] = true
			novas.append([str(n["ic"]), str(n["texto"]), str(n["titulo"])])
	if not novas.is_empty():
		prog["novidades"] = vistas
		salvar()
		popup = {"titulo": "NOVO NO JOGO", "texto": "", "lista": novas}
		som("nivel")
		return
	if convidar_historia():
		return
	if avisar_temporada():
		return
	if festa() and str(prog.get("festa_vista", "")) != festa_ano() and not prog["feitos"].is_empty():
		prog["festa_vista"] = festa_ano()
		salvar()
		popup = {"titulo": "FESTA DE FIM DE ANO", "texto": "Até 6 de janeiro, o Presente do dia vem em dobro! Abra o presente em 3 dias diferentes e ganhe a skin Kravenox Natalino."}


func custo_obra(o: Dictionary) -> int:
	return int(o["custo"]) * (nivel_obra(o["id"]) + 1) * 2


func comprar_obra(i: int) -> bool:
	var o: Dictionary = CONSTRUCOES[i]
	var lv := nivel_obra(o["id"])
	var c := custo_obra(o)
	if lv >= int(o["max"]) or int(prog["fragmentos"]) < c:
		return false
	prog["fragmentos"] = int(prog["fragmentos"]) - c
	var ob: Dictionary = prog.get("obras", {})
	ob[o["id"]] = lv + 1
	prog["obras"] = ob
	salvar()
	som("nivel")
	return true


func pode_construir() -> bool:
	for o in CONSTRUCOES:
		if nivel_obra(o["id"]) < int(o["max"]) and int(prog["fragmentos"]) >= custo_obra(o):
			return true
	return false


# ---- a cena do acampamento (26/12)
# Antes era só uma lista. Agora a clareira na beira da Cratera ocupa o alto da tela, e cada construção aparece nela: um
# canteiro com estacas enquanto não existe e três figuras diferentes, uma por nível (ferramentas/esculpir/salas3d.py,
# obra_*). O lugar cresce com o jogador. Medida do chão: x para o lado, y para o fundo (1 = 42 pontos na tela pequena).
const LUGAR_OBRA := {"vigia": Vector2(-3.75, 1.75), "altar": Vector2(0.0, 2.45), "biblioteca": Vector2(3.70, 1.75), "poco": Vector2(-3.55, -2.05), "fogueira": Vector2(0.0, -0.95), "forja": Vector2(3.45, -2.05)}
# a caixa de cada figura dentro do quadro (0 a 1), medida por camp_acabamento.py
const CAIXA_OBRA := {"altar1": Rect2(0.269, 0.469, 0.466, 0.425), "altar2": Rect2(0.172, 0.447, 0.656, 0.484), "altar3": Rect2(0.172, 0.237, 0.656, 0.694), "base": Rect2(0.166, 0.541, 0.672, 0.381), "biblioteca1": Rect2(0.188, 0.634, 0.566, 0.316), "biblioteca2": Rect2(0.194, 0.356, 0.566, 0.591), "biblioteca3": Rect2(0.134, 0.197, 0.728, 0.750), "fogueira1": Rect2(0.263, 0.600, 0.478, 0.319), "fogueira2": Rect2(0.222, 0.287, 0.566, 0.647), "fogueira3": Rect2(0.044, 0.287, 0.891, 0.662), "forja1": Rect2(0.200, 0.594, 0.725, 0.303), "forja2": Rect2(0.200, 0.416, 0.728, 0.481), "forja3": Rect2(0.069, 0.194, 0.859, 0.734), "poco1": Rect2(0.253, 0.544, 0.553, 0.378), "poco2": Rect2(0.175, 0.269, 0.647, 0.653), "poco3": Rect2(0.175, 0.200, 0.647, 0.722), "vigia1": Rect2(0.284, 0.506, 0.431, 0.403), "vigia2": Rect2(0.284, 0.388, 0.431, 0.522), "vigia3": Rect2(0.256, 0.153, 0.481, 0.756)}
var obra_foco := -1
var obra_nova := false      # a que está em foco acabou de ser comprada: ela cresce e levanta poeira
var t_foco_obra := -9.0
var tex_camp := {}


func camp_tex(nome: String) -> Texture2D:
	if not tex_camp.has(nome):
		tex_camp[nome] = load("res://assets/camp/%s.webp" % nome)
	return tex_camp[nome]


func alto_linha_obra() -> float:
	return clampf(62.0 + (ALT - 820.0) * 0.045, 62.0, 72.0)


func ret_cena_camp() -> Rect2:
	var y0 := TOPO_MUNDOS - 6
	return Rect2(0, y0, LARG, ALT - 86 - CONSTRUCOES.size() * alto_linha_obra() - 8 - y0)


func ret_linha_obra(i: int) -> Rect2:
	var a := alto_linha_obra()
	return Rect2(12, ret_cena_camp().end.y + 5 + i * a, LARG - 24, a - 4)


func escala_camp() -> float:
	return maxf(0.7, (0.8 * ret_cena_camp().size.y + 56.0) / 505.0)   # a imagem sempre alcança o alto da cena


# Onde um ponto do chão da clareira aparece na tela.
func no_camp(p: Vector2) -> Vector2:
	var r := ret_cena_camp()
	var s := escala_camp()
	var pe := (412.0 - 30.0 * -3.1) * s + (r.size.y - 250.0) * 0.20   # a parte da imagem que encosta no pé da cena
	return Vector2(LARG / 2 + 60.0 * s * p.x, r.end.y - pe + (412.0 - 30.0 * p.y) * s)


func desenhar_cena_camp() -> void:
	var r := ret_cena_camp()
	var s := escala_camp()
	var fogo := nivel_obra("fogueira")
	var topo := no_camp(Vector2(0, 412.0 / 30.0)).y
	degrade(Rect2(TELA.position.x, r.position.y, TELA.size.x, r.size.y), Color8(20, 12, 34), Color8(16, 11, 20))
	# só a parte da imagem que cabe na cena
	var y0 := maxf(topo, r.position.y)
	draw_texture_rect_region(camp_tex("camp"), Rect2(LARG / 2 - 360 * s, y0, 720 * s, r.end.y - y0), Rect2(0, (y0 - topo) / s * 1.5, 1080, (r.end.y - y0) / s * 1.5), Color.WHITE if fogo > 0 else Color(0.60, 0.66, 0.92))
	# a fogueira ilumina a clareira, e a luz dela treme
	var pf := no_camp(LUGAR_OBRA["fogueira"])
	if fogo > 0:
		brilho_suave(pf + Vector2(0, -18), (120 + 34 * fogo) * s / 0.7, Color8(255, 130, 50), 0.34 + 0.10 * fogo + 0.05 * sin(tempo * 11.0) + 0.04 * sin(tempo * 17.3))
	if nivel_obra("poco") > 0:
		brilho_suave(no_camp(LUGAR_OBRA["poco"]) + Vector2(0, -30), 62, ROXO, 0.30 + 0.16 * nivel_obra("poco") + 0.08 * sin(tempo * 2.1))
	if nivel_obra("altar") > 0:
		brilho_suave(no_camp(LUGAR_OBRA["altar"]) + Vector2(0, -50), 70, ROXO, 0.24 + 0.16 * nivel_obra("altar") + 0.08 * sin(tempo * 1.7 + 1.0))
	for fila in [["vigia", "altar", "biblioteca"], ["fogueira"], ["kravenox"], ["poco", "forja"]]:
		for id in fila:
			if id == "kravenox":
				var k := no_camp(Vector2(-1.72, -2.65))
				var ir_h := irmao_atual()
				if not ir_h.is_empty():
					var bi := no_camp(Vector2(1.62, -2.65))
					sombra_chao(bi, 20, 0.5)
					figura_da_familia(ir_h["id"], forma_irmao(ir_h["id"]), bi, 7.4 * s / 0.7 * float(ir_h["u"]) / 11.0, Color(0.92, 0.88, 0.90), true)
				sombra_chao(k, 24, 0.55)
				desenhar_kx(k + Vector2(0, -sin(tempo * 1.4) * 1.5), 72 * s / 0.7, Color(1.0, 0.94, 0.90))
			else:
				desenhar_obra(id, s)
	# fagulhas que sobem do fogo
	if fogo > 0:
		for k in 3 + 4 * fogo:
			var u := fposmod(tempo * (0.30 + 0.05 * (k % 4)) + k * 0.371, 1.0)
			var pp := pf + Vector2(sin(k * 2.4 + tempo * 1.3 + u * 4.0) * (8.0 + 24.0 * u), -26 - 120 * u * s / 0.7)
			draw_circle(pp, 1.9 * (1.0 - u * 0.6), Color(1.0, 0.66 - 0.3 * u, 0.22, 0.95 * (1.0 - u)))
	degrade(Rect2(TELA.position.x, r.position.y, TELA.size.x, 26), Color(0, 0, 0, 0.55), Color(0, 0, 0, 0))
	degrade(Rect2(TELA.position.x, r.end.y - 34, TELA.size.x, 34), Color(0, 0, 0, 0), Color(0.03, 0.02, 0.05, 0.94))


func desenhar_obra(id: String, s: float) -> void:
	var i := 0
	while str(CONSTRUCOES[i]["id"]) != id:
		i += 1
	var o: Dictionary = CONSTRUCOES[i]
	var lv := nivel_obra(id)
	var p := no_camp(LUGAR_OBRA[id])
	var lado := 232.0 * s
	var foco := clampf(1.0 - (tempo - t_foco_obra - 1.6) / 0.5, 0, 1) if obra_foco == i else 0.0
	var novo := clampf((tempo - t_foco_obra) / 0.45, 0, 1) if obra_foco == i and obra_nova else 1.0
	if foco > 0.0:
		brilho_suave(p + Vector2(0, -24), 74 * s / 0.7, OURO, 0.9 * foco)
	sombra_chao(p + Vector2(0, 3), 44 * s / 0.7, 0.45)
	var cresce := 1.0 + 0.16 * sin(novo * PI) if novo < 1.0 else 1.0
	var t := camp_tex("base" if lv == 0 else "%s%d" % [id, mini(lv, 3)])
	draw_texture_rect(t, Rect2(p.x - lado * cresce / 2, p.y - lado * 0.80 * cresce, lado * cresce, lado * cresce), false, Color(0.80, 0.80, 0.92) if lv == 0 else Color.WHITE)
	if novo < 1.0:
		# a poeira de quem acabou de construir
		for k in 9:
			var a := PI + PI * k / 8.0
			draw_circle(p + Vector2(cos(a) * (30 + 46 * novo), sin(a) * (8 + 14 * novo) - 4), 9 * (1.0 - novo) + 2, Color(0.72, 0.62, 0.52, 0.55 * (1.0 - novo)))
	if lv < int(o["max"]) and int(prog["fragmentos"]) >= custo_obra(o):
		var ya := p.y - (lado * (0.34 if lv == 0 else 0.52)) - 4 * sin(tempo * 3.2 + i)
		icone_ui("melhorias", Vector2(p.x, ya), 25)
	if foco > 0.0 and not obra_nova:
		var nome := tx(o["nome"]) + ("" if lv == 0 else " · " + tx("nível %d") % lv)
		var w := fonte.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 24
		var rn := Rect2(clampf(p.x - w / 2, 6, LARG - 6 - w), minf(p.y + 8, ret_cena_camp().end.y - 30), w, 26)
		placa9("barra", rn, 10, Color(1, 1, 1, foco))
		escrever(nome, rn.get_center(), 14, Color(1.0, 0.90, 0.66, foco), true)


# Qual construção está embaixo do dedo (-1 = nenhuma).
func obra_em(p: Vector2) -> int:
	if not ret_cena_camp().has_point(p):
		return -1
	var melhor := -1
	var perto := 62.0
	for i in CONSTRUCOES.size():
		var d := (no_camp(LUGAR_OBRA[CONSTRUCOES[i]["id"]]) + Vector2(0, -26)).distance_to(p)
		if d < perto:
			perto = d
			melhor = i
	return melhor


func desenhar_acampamento() -> void:
	pintar_fundo()
	draw_rect(TELA, Color(0.03, 0.02, 0.05, 0.80))
	desenhar_cena_camp()
	cabecalho("ACAMPAMENTO", "Construções que valem para todas as partidas.")
	var b := botoes_menu()
	for i in CONSTRUCOES.size():
		var o: Dictionary = CONSTRUCOES[i]
		var r := ret_linha_obra(i)
		var lv := nivel_obra(o["id"])
		var mx := int(o["max"])
		var foco := clampf(1.0 - (tempo - t_foco_obra - 1.2) / 0.5, 0, 1) if obra_foco == i else 0.0
		placa9("cartao_ouro" if lv >= mx else "cartao", r, 14)
		if foco > 0.0:
			brilho_suave(r.get_center(), 210, OURO, 0.20 * foco)
		# a figura do nível de agora (apagada, se ainda não foi construída)
		var nf := "%s%d" % [o["id"], maxi(1, lv)]
		var cx: Rect2 = CAIXA_OBRA[nf]
		var ef := minf(62.0 / cx.size.x, (r.size.y - 9) / cx.size.y)
		var cf := Vector2(r.position.x + 41, r.get_center().y)
		draw_texture_rect_region(camp_tex(nf), Rect2(cf - cx.size * ef / 2, cx.size * ef), Rect2(cx.position * 320, cx.size * 320), Color.WHITE if lv > 0 else Color(0.36, 0.35, 0.44))
		var my := r.get_center().y
		escrever_esq(encurtar(o["nome"], fonte_titulo, 15, 170), Vector2(r.position.x + 80, my - 8), 15, Color8(250, 214, 140), fonte_titulo)
		var nx := r.position.x + 80 + fonte_titulo.get_string_size(encurtar(tx(o["nome"]), fonte_titulo, 15, 170), HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 16
		for k in mx:
			var p := Vector2(nx + k * 14, my - 13)
			for q in [[5.4, Color(0, 0, 0, 0.8)], [4.3, Color8(255, 172, 82) if k < lv else Color8(62, 54, 74)]]:
				draw_colored_polygon(PackedVector2Array([p + Vector2(0, -q[0]), p + Vector2(q[0], 0), p + Vector2(0, q[0]), p + Vector2(-q[0], 0)]), q[1])
		escrever_esq(encurtar(o["desc"], fonte, 14, 252), Vector2(r.position.x + 80, my + 15), 14, Color8(206, 198, 216))
		var bb: Rect2 = b["obra%d" % i]
		if lv >= mx:
			botao(bb, "PRONTA", CINZA, false)
		else:
			botao_preco(bb, custo_obra(o))
	desenhar_abas()
	desenhar_compra()
	desenhar_popup()


func desenhar_pactos() -> void:
	desenhar_fundo(0.7)
	draw_rect(TELA, Color(0.25, 0.0, 0.03, 0.18))
	cabecalho("PACTOS DO ABISMO", "Mais difícil, mais fragmentos. Valem nos capítulos e no Abismo.")
	escrever("%d pontos · fragmentos ×%s" % [pontos_pacto(), num_dec(mult_pacto(), 2)], Vector2(LARG / 2, 160), 18, Color8(255, 150, 160), true)
	var b := botoes_menu()
	for i in PACTOS.size():
		var pc: Dictionary = PACTOS[i]
		var lig := pacto(pc["id"])
		var r := Rect2(16, 176 + i * 66, LARG - 32, 60)
		caixa(r, Color(0.12, 0.03, 0.05, 0.93) if lig else Color(0.06, 0.05, 0.08, 0.93), 10, 2 if lig else 1, VERMELHO if lig else Color(PEDRA_BORDA, 0.9), true, 4)
		var ci := r.position + Vector2(33, 30)
		brilho_suave(ci, 30, VERMELHO, 0.8 if lig else 0.2)
		icone_ui(ICONE_PACTO[pc["id"]], ci, 40, Color.WHITE if lig else Color(0.62, 0.58, 0.66))
		escrever_esq(encurtar(tx("%s  ·  %d pt%s") % [tx(pc["nome"]), int(pc["pts"]), "s" if int(pc["pts"]) > 1 else ""], fonte_titulo, 15, 242), r.position + Vector2(62, 26), 15, Color8(255, 150, 150) if lig else OURO, fonte_titulo)
		escrever_esq(encurtar(pc["desc"], fonte, 13, 242), r.position + Vector2(62, 47), 13, Color8(200, 190, 208))
		botao(b["pacto%d" % i], "Ligado" if lig else "Desligado", VERMELHO if lig else CINZA, true, lig)
	desenhar_abas()


func desenhar_grimorio() -> void:
	desenhar_fundo(0.65)
	var g: Dictionary = prog.get("grimorio", {})
	var y := TOPO_MUNDOS + 8 - rol_de("grimorio")
	escrever_esq("COMBINAÇÕES (quadros vizinhos)", Vector2(16, y + 16), 14, Color8(212, 186, 255), fonte_titulo)
	y += 26
	var achadas := 0
	for sn in SINERGIAS:
		var achou := g.has("S:" + sn["nome"])
		achadas += 1 if achou else 0
		var secreta: bool = sn.get("secreta", false)
		var nome: String = sn["nome"] if achou else ("??? " + tx("(secreta)") if secreta else "???")
		var par := tx("dois poderes iguais") if sn["a"] == "*" else "%s + %s" % [tx(ITENS[sn["a"]]["nome"]), tx(ITENS[sn["b"]]["nome"])]
		linha_grimorio(y, "" if secreta and not achou else str(sn["a"]), "" if secreta and not achou else str(sn["b"]), nome,
			tx(sn["desc"]) if achou else tx("dica: ") + (tx("descubra sozinho") if secreta else par), achou, ROXO)
		y += 58
	y += 6
	escrever_esq("LENDÁRIAS (nível 5 + parceiro no caminho)", Vector2(16, y + 16), 14, OURO, fonte_titulo)
	y += 26
	for id in LENDARIAS:
		var ld: Dictionary = LENDARIAS[id]
		var achou := g.has("L:" + id)
		achadas += 1 if achou else 0
		linha_grimorio(y, id, str(ld["par"]), ld["nome"] if achou else "???", tx(ld["desc"]) if achou else "%s 5 + %s" % [tx(ITENS[id]["nome"]), tx(ITENS[ld["par"]]["nome"])], achou, OURO)
		y += 58
	seta_de_mais()
	cabecalho("GRIMÓRIO", tx("Poderes que combinam, lado a lado no caminho. Descobertos: %d de %d") % [achadas, SINERGIAS.size() + LENDARIAS.size()])
	desenhar_abas()


func linha_grimorio(y: float, a: String, b: String, nome: String, desc: String, achou: bool, cor: Color) -> void:
	var r := Rect2(12, y, LARG - 24, 54)
	if r.end.y < TOPO_MUNDOS - 10 or y > ALT - 80:
		return
	placa9(("cartao_ouro" if cor == OURO else "cartao_roxo") if achou else "cartao", r, 17, Color.WHITE if achou else Color(0.75, 0.73, 0.8))
	for k in 2:
		var ic := a if k == 0 else b
		var c := r.position + Vector2(30 + k * 42, 27)
		if ic == "*":   # dois poderes iguais, quaisquer: o par vai trocando
			ic = ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"][int(tempo / 1.3) % 8]
		if ic == "":
			escrever("?", c, 24, Color(CINZA, 0.8), true, fonte_titulo)
		else:
			icone_ui(ic, c, 36, Color.WHITE if achou else Color(0.5, 0.47, 0.55))
	escrever("+", r.position + Vector2(51, 27), 16, OURO, true)
	escrever_esq(encurtar(nome, fonte_titulo, 15, r.size.x - 116), r.position + Vector2(100, 19), 15, Color8(255, 224, 150) if achou else CINZA, fonte_titulo)
	texto_quebrado(desc, r.position + Vector2(100, 20), r.size.x - 110, 12, Color8(214, 206, 224) if achou else Color8(160, 152, 172), 2)


func cronicas() -> Array:
	var v := []
	for c in range(1, TOTAL_CAPITULOS + 1):
		if feito(c):
			v.append(c)
	return v


# De baixo para cima: os dois botões do pé, a tira de quadros e "Ver a conversa"
func y_cronica(o: String) -> float:
	var pe := ALT - 82.0 - 54.0
	var fita := pe - 16.0 - QUADRO.y
	return pe if o == "pe" else (fita if o == "fita" else fita - 18.0 - 50.0)


# Com um capítulo só, não há história para ver em sequência: o botão do RPG fica no meio.
func ret_rpg(quantos: int) -> Rect2:
	return botoes_menu()["cr_rpg"] if quantos > 1 else Rect2(LARG / 2 - 110, y_cronica("pe"), 220, 46)


func ret_quadro_cron(i: int) -> Rect2:
	return Rect2(Vector2(LARG / 2 - QUADRO.x / 2 + i * (QUADRO.x + QUADRO_VAO) - cron_fita, y_cronica("fita")), QUADRO)


# O Kravenox à esquerda, quem mais fala à direita e o seguinte atrás, como nas conversas.
func montar_elenco(c: int) -> void:
	var n := {}
	for f in falas_da_cena(c):
		if CENA_GENTE.has(f[0]):
			n[f[0]] = int(n.get(f[0], 0)) + str(f[1]).length()
	var outros := n.keys().filter(func(q): return q != "K")
	outros.sort_custom(func(a, b): return n[a] > n[b] or (n[a] == n[b] and str(a) < str(b)))
	var lugares := []
	if n.has("K"):
		lugares = [["K", 0.26 if not outros.is_empty() else 0.5, 0.0]]
	elif not outros.is_empty():
		lugares = [[outros.pop_front(), 0.27 if not outros.is_empty() else 0.5, 0.0]]
	if not outros.is_empty():
		lugares.append([outros[0], 0.74, 0.0])
	if outros.size() > 1:
		lugares.push_front([outros[1], 0.50, 1.0])
	cron_ordem = []
	cron_elenco = {}
	for l in lugares:
		cron_ordem.append(l[0])
		cron_elenco[l[0]] = {"x": l[1], "x0": l[1], "e": 0.86 if l[2] > 0 else 1.0, "s": l[2], "luz": 0.62 if l[2] > 0 else 1.0, "a": 0.0}
	# só as figuras deste capítulo ficam na memória
	cap_figuras = c
	var usa := cron_ordem.map(func(q): return gente_cena(q)[1])
	cap_figuras = 0
	for nome in tex_cena.keys():
		if not nome in usa:
			tex_cena.erase(nome)


func mexer_cronica(dt: float, k: int, total: int) -> void:
	var vao := QUADRO.x + QUADRO_VAO
	if cron_visto != cron_cap:
		if cron_visto == 0:
			cron_fita = k * vao
		cron_lado = -1.0 if cron_cap < cron_visto else 1.0
		cron_visto = cron_cap
		cron_t = 0.0
		cron_segue = true
		cron_fita_v = 0.0
		montar_elenco(cron_cap)
	cron_t += dt
	# as figuras entram na memória uma por quadro; a imagem só abre com todas prontas
	cap_figuras = cron_cap
	for q in cron_ordem:
		if adiantar_figura_cena(q):
			cron_t = 0.0
			break
	cap_figuras = 0
	if cron_pega:
		return
	if absf(cron_fita_v) > 10.0:
		cron_fita += cron_fita_v * dt
		cron_fita_v *= exp(-dt * 3.4)
	elif cron_segue:
		cron_fita = lerpf(cron_fita, k * vao, 1.0 - exp(-dt * 9.0))
	cron_fita = clampf(cron_fita, 0.0, (total - 1) * vao)


func mudar_cronica(passo: int) -> void:
	var lista := cronicas()
	if lista.is_empty():
		return
	var k := clampi(lista.find(cron_cap) + passo, 0, lista.size() - 1)
	if lista[k] != cron_cap:
		cron_cap = lista[k]
		som("gema")


# O dedo saiu da tela depois de arrastar: na imagem, vira a página; na tira, ela continua rolando.
func soltar_cronica(p: Vector2) -> void:
	var d := p - toque_ini
	if not cron_pega and absf(d.x) > 44.0 and absf(d.x) > absf(d.y):
		mudar_cronica(1 if d.x < 0 else -1)
	cron_pega = false


# O Rone: "gostei muito das storyboards, muito mesmo, só aquela tela que achei muito ainda estilo antigo". Em vez da ilustração
# velha e de uma caixa meio vazia, a tela é um quadro do storyboard: a pintura do mundo, quem aparece no capítulo, a frase do livro
# e a tira com os quadros de todos os capítulos vencidos.
func desenhar_cronicas() -> void:
	var lista := cronicas()
	if lista.is_empty():
		desenhar_fundo(0.6)
		cabecalho("CRÔNICAS", "Pedaços da história do Kravenox. Cada capítulo vencido abre mais um.")
		escrever("Vença um capítulo para liberar a primeira crônica.", Vector2(LARG / 2, 300), 15, CINZA)
		desenhar_abas()
		return
	if not cron_cap in lista:
		cron_cap = lista[-1]
	var c := cron_cap
	var k := lista.find(c)
	var mostra := lista.size() + mini(2, TOTAL_CAPITULOS - lista.size())   # os dois próximos aparecem trancados
	mexer_cronica(get_process_delta_time(), k, mostra)
	# o texto encosta no botão, e a imagem fica com tudo o que sobra em cima
	var t := trecho(c)
	t = "“" + t + "”" if t != "" else tx("(o trecho deste capítulo ainda não foi guardado)")
	var tam := 18
	var linhas := linhas_do_texto(t, LARG - 52, tam)
	while tam > 14 and linhas.size() > 5:
		tam -= 1
		linhas = linhas_do_texto(t, LARG - 52, tam)
	var so_pt: bool = idioma != "pt" and not trechos_en.has(str(c))
	var y_txt := y_cronica("ver") - 14.0 - linhas.size() * tam * 1.32 - (17.0 if so_pt else 0.0)
	var y_tit := y_txt - 36.0
	var entra := 1.0 - pow(1.0 - clampf(cron_t / 0.5, 0.0, 1.0), 3.0)
	# a pintura do mundo
	var pintura := fundo_do_mundo(mundo_de(c))
	if TELA.size.x > TELA.size.y:
		cobrir(pintura, TELA, Color(0.40, 0.38, 0.46))
		cobrir(pintura, Rect2(0, TELA.position.y, LARG, TELA.size.y), Color(0.90, 0.87, 0.95))
	else:
		var z := 1.07 + 0.015 * sin(tempo * 0.15)
		cobrir(pintura, Rect2(TELA.get_center() - TELA.size * z / 2 - Vector2(0, TELA.size.y * 0.025), TELA.size * z), Color(0.90, 0.87, 0.95))
	# quem aparece
	var chao := y_tit + 14.0
	var alto := minf((chao - TOPO_MUNDOS - 2.0) / 1.10, 432.0)
	cap_figuras = c
	for q in cron_ordem:
		var a: Dictionary = cron_elenco[q]
		a["x"] = float(a["x0"]) + cron_lado * 0.09 * (1.0 - entra)
		a["a"] = entra
		figura_cena(q, a, chao, alto)
	cap_figuras = 0
	if cron_limpa:
		return
	var esc := Color(0.03, 0.015, 0.05)
	degrade(Rect2(TELA.position.x, y_tit - 118, TELA.size.x, 104), Color(esc, 0.0), Color(esc, 0.95))
	draw_rect(Rect2(TELA.position.x, y_tit - 14.5, TELA.size.x, TELA.end.y - y_tit + 14.5), Color(esc, 0.95))
	# o capítulo e a frase do livro
	escrever(tx("CAPÍTULO %d") % c, Vector2(LARG / 2, y_tit - 32), 15, Color8(222, 178, 110), true, fonte_titulo)
	letreiro(CAPITULOS[c - 1], Vector2(LARG / 2, y_tit - 4), 27, LARG - 36)
	draw_texture_rect(ui("divisa"), Rect2(LARG / 2 - 150, y_tit + 15, 300, 14), false)
	for i in linhas.size():
		escrever(linhas[i], Vector2(LARG / 2, y_txt + (i + 0.5) * tam * 1.32), tam, Color(PAPEL_C, clampf((cron_t - 0.10 - i * 0.07) * 5.0, 0.0, 1.0)), false)
	if so_pt:
		escrever("(texto em português, a língua do livro)", Vector2(LARG / 2, y_cronica("ver") - 20.0), 12, CINZA, false)
	var b := botoes_menu()
	for lado in [["cr_ant", PI, k > 0], ["cr_prox", 0.0, k < lista.size() - 1]]:
		icone_ui("seta", b[lado[0]].get_center(), 40, Color.WHITE if lado[2] else Color(0.35, 0.32, 0.4, 0.7), lado[1])
	botao_ic(b["cr_cena"], "Ver a conversa", OURO, "livro", true)
	desenhar_fita(lista, k, mostra)
	if lista.size() > 1:
		var par := serie_parada()
		botao_ic(b["cr_serie"], tx("Continuar a história · capítulo %d") % par if par > 0 else tx("Ver a história desde o começo"), OURO, "cronicas", true)
	# 25/12: quem gostou da história encontra o RPG 2D, que conta o livro inteiro
	botao_ic(ret_rpg(lista.size()), "Jogar o RPG", ROXO, "mundos")
	cabecalho("CRÔNICAS", "Pedaços da história do Kravenox. Cada capítulo vencido abre mais um.")
	desenhar_abas()


# A tira de quadros: um por capítulo vencido, e os dois próximos trancados.
func desenhar_fita(lista: Array, k: int, mostra: int) -> void:
	var y := y_cronica("fita")
	draw_rect(Rect2(TELA.position.x, y - 9, TELA.size.x, QUADRO.y + 18), Color(0, 0, 0, 0.55))
	for yy in [y - 9, y + QUADRO.y + 9]:
		draw_line(Vector2(TELA.position.x, yy), Vector2(TELA.end.x, yy), Color(OURO, 0.32), 1.0)
	if tex_quadros == null:
		tex_quadros = load("res://assets/cronicas/quadros.jpg")
	for i in mostra:
		var r := ret_quadro_cron(i)
		if r.end.x < TELA.position.x - 6 or r.position.x > TELA.end.x + 6:
			continue
		if i >= lista.size():
			caixa(r, Color(0.06, 0.05, 0.085, 0.95), 5, 1, Color(1, 1, 1, 0.13))
			icone_ui("cadeado", r.get_center(), 24, Color(0.6, 0.57, 0.66))
			continue
		var j: int = int(lista[i]) - 1
		var este := i == k
		if este:
			r = r.grow(5)
			brilho_suave(r.get_center(), 78, OURO, 0.9)
		draw_texture_rect_region(tex_quadros, r, Rect2((j % 8) * 168.0, (j / 8) * 112.0, 168, 112), Color.WHITE if este else Color(0.66, 0.62, 0.72))
		caixa(r, Color(0, 0, 0, 0), 4, 2 if este else 1, OURO if este else Color(OURO, 0.38), false)
		var pn := r.position + Vector2(16, r.size.y - 12)
		draw_rect(Rect2(pn - Vector2(13, 9), Vector2(26, 18)), Color(0.02, 0.01, 0.03, 0.72))
		escrever(str(lista[i]), pn, 13, Color8(255, 226, 160) if este else Color8(206, 196, 214), false)


const ICONE_ECO := {"rubro": "espada", "verde": "coracao", "dourado": "essencia", "azul": "escudinho"}


# Os Ecos eram bolinhas brancas. Agora cada um tem um corpo (assets/ecos): garras no Rubro, folhas no Verde, coroa no Dourado, placas de escudo no Azul.
# Quem tem o Eco Estelar vê a estrela por trás dele.
func desenhar_eco(id: String, c: Vector2, lado: float, luz := 1.0) -> void:
	var cor := Color8(255, 210, 90)
	for x in ECOS:
		if x["id"] == id:
			cor = x["cor"]
	brilho_suave(c, lado * 0.85, cor, luz)
	if eco_estelar() or id == "estelar":
		girar(c, -tempo * 0.7)
		draw_texture_rect(tex_de("res://assets/ecos/estelar.png"), Rect2(-lado * 0.86, -lado * 0.86, lado * 1.72, lado * 1.72), false, Color(1, 1, 1, 0.85))
		soltar_giro()
		if id == "estelar":
			return
	girar(c, tempo * (1.6 if id == "rubro" else 0.6), Vector2.ONE * (1.0 + 0.05 * sin(tempo * 4)))
	draw_texture_rect(tex_de("res://assets/ecos/%s.png" % id), Rect2(-lado / 2, -lado / 2, lado, lado), false)
	soltar_giro()


# Uma luz viva: miolo branco, halo da cor e três fagulhas girando em volta.
func luz_do_eco(c: Vector2, cor: Color, f := 1.0, fase := 0.0) -> void:
	brilho_suave(c, 24 * f, cor, 1.7)
	brilho_suave(c, 14 * f, cor.lightened(0.45), 2.4)
	for k in 3:
		var a := tempo * 2.6 + fase + k * TAU / 3
		var p := c + Vector2(cos(a) * 13, sin(a) * 8) * f
		brilho_suave(p, 4.5 * f, cor.lightened(0.3), 2.2)
	draw_circle(c, 4.2 * f, Color(1, 1, 1, 0.95))


func desenhar_ecos() -> void:
	desenhar_fundo(0.68)
	cabecalho("ECOS", "Luzes da Essência que seguem o Kravenox. Um por vez.")
	var b := botoes_menu()
	var atual := str(prog.get("eco", ""))
	for i in ECOS.size():
		var e: Dictionary = ECOS[i]
		var tem := eco_liberado(e)
		var r := Rect2(16, 150 + i * 120, LARG - 32, 110)
		caixa(r, Color(0.06, 0.05, 0.08, 0.93), 10, 2 if atual == e["id"] else 1, OURO if atual == e["id"] else Color(PEDRA_BORDA, 0.9), true, 6)
		var c := r.position + Vector2(56, 55)
		draw_texture_rect(ui("botao_redondo"), Rect2(c - Vector2(42, 42), Vector2(84, 84)), false)
		if tem:
			desenhar_eco(e["id"], c + Vector2(0, sin(tempo * 2 + i) * 3 - 2), 62, 1.4)
			icone_ui(ICONE_ECO[e["id"]], c + Vector2(29, 26), 25)
		else:
			icone_ui("cadeado", c, 34, Color(0.6, 0.57, 0.66))
		escrever_esq(e["nome"], r.position + Vector2(110, 40), 17, OURO if tem else CINZA, fonte_titulo)
		texto_quebrado(e["desc"] if tem else "Abra o baú do Mundo %d" % int(e["bau"]), r.position + Vector2(110, 50), 206 if tem else 300, 14, Color8(206, 198, 216), 2)
		if tem:
			botao(b["eco%d" % i], "Em uso" if atual == e["id"] else "Usar", OURO, true, atual == e["id"])
	if nivel_obra("altar") > 0:
		escrever("Altar dos Ecos: +%d%% de força" % (25 * nivel_obra("altar")), Vector2(LARG / 2, 660), 14, Color8(200, 180, 255), false)
	desenhar_abas()


# ============================================================ modos especiais (aba Modos, 9/11)
# Quatro jeitos diferentes de jogar, fora dos capítulos: Horda (defender a
# torre de multidões), Colosso (desviar de um gigante e bater cada vez mais
# forte), Refúgio (fechar-se num quarto e construir até o amanhecer) e Caçada
# (andar pela sala com o dedo; parado, o Kravenox ataca sozinho).
const MODOS := [
	{"id": "horda", "nome": "Horda", "desc": "Multidões cercam a torre. Vá até elas e use Esmagar e Espinhos. Aguente 10 ondas.", "desde": 5},
	{"id": "colosso", "nome": "Colosso", "desc": "O Gigante do Vazio ataca sem parar. Arraste o Kravenox para desviar; o dano dele cresce com o tempo.", "desde": 10},
	{"id": "refugio", "nome": "Refúgio", "desc": "Corra para o quarto e feche a porta. Construa torres e conserte a porta até o amanhecer.", "desde": 15},
	{"id": "cacada", "nome": "Caçada", "desc": "Ande com o dedo; parado, o Kravenox ataca sozinho. Desvie dos saltos e atravesse 10 salas.", "desde": 20},
]
const HABS := [
	{"id": "multi", "nome": "Tiro Duplo", "desc": "+1 golpe por ataque", "icone": "espinhos"},
	{"id": "cadencia", "nome": "Fúria Rápida", "desc": "ataca 25% mais rápido", "icone": "corrida"},
	{"id": "fura", "nome": "Golpe Perfurante", "desc": "cada golpe atravessa +1 monstro", "icone": "rasgo"},
	{"id": "forte", "nome": "Golpe Pesado", "desc": "+30% de dano", "icone": "garras"},
	{"id": "explode", "nome": "Estouro da Essência", "desc": "os golpes explodem ao acertar", "icone": "esmagamento"},
	{"id": "raio", "nome": "Raio em Cadeia", "desc": "a cada 3 s um raio pula entre monstros", "icone": "raio"},
	{"id": "anel", "nome": "Anel de Espinhos", "desc": "a cada 3 s solta espinhos em roda", "icone": "espinhos"},
	{"id": "muralha", "nome": "Muralha", "desc": "a torre ganha +25% de vida e é consertada", "icone": "escudo", "modo": "horda"},
	{"id": "vida", "nome": "Cristal de Vida", "desc": "+25% de vida máxima e cura tudo", "icone": "cristal"},
	{"id": "escudo", "nome": "Escudo de Espinhos", "desc": "+40 de escudo a cada sala", "icone": "escudo", "modo": "cacada"},
]
const REF_OBRAS := [
	{"id": "espinhos", "nome": "Torre", "curta": "atira", "custo": 20},
	{"id": "raio", "nome": "Raio", "curta": "em cadeia", "custo": 35},
	{"id": "cristal", "nome": "Cristal", "curta": "conserta", "custo": 25},
	{"id": "fonte", "nome": "Fonte", "curta": "essência", "custo": 15},
]
const FIADA := 48.0   # altura de uma fiada do chão da Caçada, na tela
var SALA := Rect2(24, 192, 432, 540)
var QUARTO := Rect2(54, 286, 372, 318)
var REF_SLOTS := [Vector2(120, 370), Vector2(240, 370), Vector2(360, 370), Vector2(120, 468), Vector2(240, 468), Vector2(360, 468)]
var PORTA_C := Vector2(240, 286)


# ============================================================ as salas dos modos (26/12)
# O Rone: "entre nos módulos novos e fale se estão bons de verdade". Não estavam: chão, paredes, torre e portas eram desenhos lisos, e metade da tela ficava
# preta. Agora são esculpidos (ferramentas/esculpir/salas3d.py) e ficam em assets/salas. Só o modo aberto fica na memória.
var tex_salas := {}


func sala_tex(nome: String) -> Texture2D:
	if not tex_salas.has(nome):
		tex_salas[nome] = load("res://assets/salas/%s.webp" % nome)
	return tex_salas[nome]


func peca(nome: String, c: Vector2, lado: float, mod := Color.WHITE, pe := 0.5) -> void:
	# uma peça quadrada: c = o ponto do chão, pe = a que altura do quadro ele fica (0 = alto, 1 = pé)
	draw_texture_rect(sala_tex(nome), Rect2(c - Vector2(lado / 2, lado * pe), Vector2(lado, lado)), false, mod)
var esp := {}
var tiros_m := []   # tiros dos monstros (Caçada)


func lista_modos() -> Array:
	var v := MODOS.duplicate()
	v.append({"id": "irmaos", "nome": "Mapas da Família", "desc": "Um mapa para cada um que luta ao seu lado, com regra, chefe e música próprios.", "desde": 7})
	v.append({"id": "abismo", "nome": "Abismo sem Fim", "desc": "Ondas sem fim no caminho de quadros, cada vez mais fortes.", "desde": 5})
	v.append({"id": "desafio", "nome": "Desafio do Dia", "desc": "Um capítulo com regra especial, diferente a cada dia.", "desde": 6})
	if not "SUBDOMINIO" in servidor_duelo:   # só aparece quando o servidor estiver no ar
		v.insert(0, {"id": "duelo", "nome": "Duelo ao vivo", "desc": "Você contra um amigo, cada um no seu celular, a mesma horda. Precisa de internet.", "desde": 5})
	return v


func rec_modo(id: String) -> int:
	return int(prog.get("modos", {}).get(id, 0))


func texto_rec(id: String) -> String:
	var r := rec_modo(id)
	match id:
		"horda":
			return "Recorde: %d de 10 ondas" % r
		"cacada":
			return "Recorde: %d de 10 salas" % r
		"colosso":
			return "Recorde: %d de dano" % r
		"refugio":
			return "Recorde: %d:%02d de 2:30" % [r / 60, r % 60]
		"irmaos":
			return tx("Vencidos: %d de %d") % [IRMAOS.filter(func(h): return conta_irmao(h["id"], "m") > 0).size(), IRMAOS.size()]
		"abismo":
			return tx("Recorde: %s de dano") % num_grande(int(prog.get("abismo_dano", 0)))
		"desafio":
			return "Feito hoje!" if desafio_feito_hoje() else ("Tentativa de hoje usada" if str(prog.get("desafio_tentado", "")) == hoje() else "Uma tentativa por dia")
		"duelo":
			return "Vitórias: %d" % int(prog.get("modos", {}).get("duelo_vitorias", 0))
	return ""


func nv_esp() -> int:
	return clampi(int(prog["liberado"]), 1, TOTAL_CAPITULOS)


func cresce_esp() -> float:
	var l := nv_esp()
	return 0.10 * (l - 1) - 0.035 * maxi(0, l - 40)


func dano_base_esp() -> float:
	return 14.0 * (1.0 + cresce_esp()) * mult_dano() * (1.0 + 0.3 * hb("forte"))


func hb(id: String) -> int:
	return Array(esp.get("habs", [])).count(id)


func tipos_monstro() -> Array:
	return tipos_do_capitulo(nv_esp())


func nasce(tipo: String, p: Vector2, mult_hp := 1.0, premio := 0) -> Dictionary:
	var m: Dictionary = MONSTROS[tipo]
	var chefe: bool = m.get("chefe", false)
	var c := cresce_esp()
	var vida: float = m["hp"] * (1.0 + c) * mult_hp
	if chefe:
		vida = 170.0 * (1.0 + 1.3 * c) * MULT_CHEFE[tipo] * mult_hp
	var id_m := str(esp.get("id", ""))
	vida *= pow(float(NIVEL_VIDA.get(id_m, 1.0)), esp_nv() - 1)
	prog["vistos"][tipo] = true
	var d := {"tipo": tipo, "pos": p, "hp": vida, "hp_max": vida, "vel": float(m["vel"]),
		"dano": m["dano"] * 0.7 * (1.0 + 0.03 * (nv_esp() - 1)) * pow(float(NIVEL_DANO.get(id_m, 1.0)), esp_nv() - 1), "premio": premio, "t_ataque": 0.6, "traco": "",
		"filho": false, "sangra": 0.0, "sangra_dps": 0.0, "sangra_tick": 0.5, "tonto": 0.0, "flash": 0.0,
		"anim": randf() * 2.0, "chefe": chefe, "t_poder": 2.5}
	monstros.append(d)
	if chefe:
		som("thornox" if tipo == "thornox" else "chefe")
	return d


func borda(lado: String) -> Vector2:
	match lado:
		"cima":
			return Vector2(randf_range(30, LARG - 30), -30)
		"baixo":
			return Vector2(randf_range(30, LARG - 30), ALT + 30)
		"esq":
			return Vector2(-30, randf_range(140, ALT - 120))
		"dir":
			return Vector2(LARG + 30, randf_range(140, ALT - 120))
		"esq_alto":
			return Vector2(-30, randf_range(120, 280))
		_:
			return Vector2(LARG + 30, randf_range(120, 280))


# ============================================================ níveis dos modos (22/12)
# Horda, Colosso, Refúgio e Caçada tinham sempre a mesma dificuldade, e robôs
# simples venciam 100% das partidas. Agora vencer abre o nível seguinte: monstros
# mais fortes e prêmio maior, sem fim. Dá para voltar a um nível mais fácil.
const MODOS_COM_NIVEL := ["horda", "colosso", "refugio", "cacada"]
const NIVEL_VIDA := {"horda": 1.28, "cacada": 1.30, "colosso": 1.0, "refugio": 1.34}
const NIVEL_DANO := {"horda": 1.14, "cacada": 1.16, "colosso": 1.22, "refugio": 1.18}
var modo_aberto := ""     # o modo com a janela aberta, na aba Modos
var modo_nivel := {}      # nível escolhido em cada modo


func nivel_max_modo(id: String) -> int:
	return maxi(1, int(prog.get("modo_nv", {}).get(id, 1)) if prog.get("modo_nv", {}) is Dictionary else 1)


func nivel_do_modo(id: String) -> int:
	return clampi(int(modo_nivel.get(id, 999)), 1, nivel_max_modo(id))


func esp_nv() -> int:
	return int(esp.get("nv", 1))


func comecar_modo(id: String) -> void:
	modo_aberto = ""
	if id == "abismo":
		comecar_abismo()
		return
	if id == "desafio":
		tentar_desafio()
		return
	tipo_partida = "especial"
	raiva_n = 0
	bencaos = []
	combo = 0
	furia = 0.0
	escolha = {}
	monstros = []
	tiros = []
	efeitos = []
	textos = []
	tiros_m = []
	pendentes = []
	golpe = {}
	escudo = 0.0
	essencia = 0
	k_salto = 0.0
	k_rapido = 0.0
	k_flash = 0.0
	k_dir = 1
	lento_t = 0.0
	tremor = 0.0
	msg_t = 0.0
	tex_salas = {}
	esp = {"id": id, "t": 0.0, "fim": "", "habs": [], "onda": 0, "fila": [], "t_spawn": 1.5, "t_tiro": 0.6,
		"t_extra": 3.0, "pausa": 1.0, "premio": 0, "pontos": 0, "limpa": true, "acc": 0.0,
		"nv": nivel_do_modo(id) if id in MODOS_COM_NIVEL else 1}
	hp_max = calc_hp_max()
	hp = hp_max
	preparar_artes(tipos_do_capitulo(int(prog["liberado"])) + ["larvamae", "semrosto", "thornox"])
	if id == "colosso":
		for n in ["gigante", "punho"]:
			if not tex.has(n):
				carregar(n)
	tela = "especial"
	t_tela = 0.0
	if id == "duelo":
		var rng := RandomNumberGenerator.new()
		rng.seed = int(duelo.get("semente", 1))
		esp["rng"] = rng
		esp["t_envio"] = 0.0
		esp["mortes_base"] = mortes
	match id:
		"horda", "duelo":
			CENTRO = Vector2(240, 470)
			torre_max = 420.0 * (1.0 + cresce_esp()) * (1.0 + 0.25 * nivel_obra("vigia"))
			torre_hp = torre_max
			k_vis = CENTRO + Vector2(0, 74)
			esp["cd"] = {"esmagar": 0.0, "espinhos": 0.0}
			esp["alvo"] = null
			aviso("Arraste o Kravenox até a horda!" if id == "horda" else "Duelo! Segure a torre mais tempo que o outro", 3.0)
		"cacada":
			esp["sala"] = 0
			proxima_sala()
		"colosso":
			k_vis = Vector2(240, 640)
			esp["alvo_x"] = 240.0
			esp["dano"] = 0.0
			esp["ataques"] = []
			esp["t_ataque"] = 2.5
			var vida := dano_base_esp() * 1000.0   # igual em todos os níveis: o recorde de dano continua valendo
			esp["boss"] = {"hp": vida, "hp_max": vida, "flash": 0.0, "hp_vis": vida}
			esp["fx"] = []
			esp["raios"] = []
			esp["brasas"] = []
			esp["relampago"] = 0.0
			esp["t_relampago"] = 3.0
			for _i in 36:
				esp["brasas"].append({"p": Vector2(randf_range(0, LARG), randf_range(150, 700)), "v": randf_range(12, 40), "f": randf() * TAU, "tam": randf_range(1.0, 2.6)})
		"refugio":
			k_vis = Vector2(240, 780)
			essencia = 40
			esp["slots"] = [null, null, null, null, null, null]
			esp["sel"] = "espinhos"
			esp["porta_max"] = 260.0 * (1.0 + cresce_esp())
			esp["porta"] = esp["porta_max"]
			esp["porta_nv"] = 1
			esp["quebrada"] = false
			esp["t_garra"] = 0.8
			esp["t_spawn"] = 3.0
			aviso("Corra para o quarto! Escolha uma obra e toque num lugar", 4.0)


func abrir_habs() -> void:
	var id: String = esp["id"]
	var ops := HABS.filter(func(h): return (not h.has("modo") or h["modo"] == id) and hb(h["id"]) < 3)
	ops.shuffle()
	escolha = {"tipo": "hab", "titulo": "ESCOLHA UM PODER", "texto": "", "opcoes": ops.slice(0, 3)}


func aplicar_hab(id: String) -> void:
	esp["habs"].append(id)
	match id:
		"muralha":
			torre_max *= 1.25
			torre_hp = minf(torre_max, torre_hp + torre_max * 0.5)
		"vida":
			hp_max = roundf(calc_hp_max() * (1.0 + 0.25 * hb("vida")))
			hp = hp_max
		"escudo":
			escudo += 40.0
	for h in HABS:
		if h["id"] == id:
			aviso(h["nome"], 2.0)


const GOLPES_HORDA := {"esmagar": ["Esmagar", 6.0], "espinhos": ["Espinhos", 5.0]}


func botao_golpe(g: String) -> Rect2:
	return Rect2(16, ALT - 94, 150, 82) if g == "esmagar" else Rect2(LARG - 166, ALT - 94, 150, 82)


func usar_golpe(g: String) -> void:
	if esp["cd"][g] > 0:
		return
	esp["cd"][g] = GOLPES_HORDA[g][1]
	var k := k_vis
	if g == "esmagar":
		som("esmagamento")
		tremer(0.4, 60)
		esmagar_chao(k + Vector2(0, 18), 170.0)
		golpe = {"tonto": true}
		for m in monstros:
			if m["pos"].distance_to(k) < 170:
				ferir(m, dano_base_esp() * 4.0)
		golpe = {}
	else:
		som("corte")
		for j in 18:
			tiros.append({"tipo": "espinho", "p": k, "v": Vector2.from_angle(j * TAU / 18) * 360, "dano": dano_base_esp() * 1.6, "fura": 2,
				"vida": 1.1, "cor": Color8(30, 30, 40), "r": 6.0, "acertos": [], "golpe": {"sangra": true}})


func cadencia_esp() -> float:
	return 0.5 / (1.0 + 0.25 * hb("cadencia"))


# O Kravenox ataca os monstros mais perto (um golpe por alvo; Tiro Duplo = mais golpes).
func disparar(de: Vector2) -> void:
	var vivos := monstros.filter(func(m): return m["hp"] > 0)
	if vivos.is_empty():
		return
	if esp.get("pilares", []).is_empty():
		vivos.sort_custom(func(a, b): return a["pos"].distance_to(de) < b["pos"].distance_to(de))
	else:
		for m in vivos:
			m["longe"] = m["pos"].distance_to(de) + (1000.0 if tapado(de, m["pos"]) else 0.0)
		vivos.sort_custom(func(a, b): return a["longe"] < b["longe"])
	var n := 1 + hb("multi")
	som("corte")
	for i in n:
		var alvo: Dictionary = vivos[i % vivos.size()]
		var dir: Vector2 = (alvo["pos"] - de).normalized()
		if i >= vivos.size():
			dir = dir.rotated(0.22 * (i - vivos.size() + 1) * (1 if i % 2 == 0 else -1))
		k_dir = 1 if dir.x >= 0 else -1
		tiros.append({"p": de, "v": dir * 480, "dano": dano_base_esp(), "fura": hb("fura"), "vida": 1.6,
			"cor": Color8(230, 40, 70), "r": 4.0, "tipo": "espinho", "acertos": [], "golpe": {}, "explode": hb("explode") > 0})


func extras_esp(de: Vector2, dt: float) -> void:
	esp["t_extra"] -= dt
	if esp["t_extra"] > 0:
		return
	esp["t_extra"] = 3.0
	if hb("raio") > 0 and not monstros.is_empty():
		som("raio")
		var alvos := monstros.duplicate()
		alvos.sort_custom(func(x, y): return x["pos"].distance_to(de) < y["pos"].distance_to(de))
		var a := de
		for m in alvos.slice(0, 3 + 2 * hb("raio")):
			efeitos.append({"t": "raio", "a": a, "b": m["pos"], "vida": 0.2})
			ferir(m, dano_base_esp() * 1.2)
			a = m["pos"]
	if hb("anel") > 0:
		var n := 8 + 4 * hb("anel")
		for j in n:
			tiros.append({"tipo": "espinho", "p": de, "v": Vector2.from_angle(j * TAU / n) * 330, "dano": dano_base_esp() * 0.8, "fura": 0,
				"vida": 1.0, "cor": Color8(30, 30, 40), "r": 5.0, "acertos": [], "golpe": {}})


func atualizar_tiros(dt: float) -> void:
	for t in tiros:
		t["p"] += t["v"] * dt
		t["vida"] -= dt
		if bate_pilar(t["p"]):
			t["vida"] = 0.0
			anel(t["p"], 3, 16, 0.18, Color8(200, 190, 220))
			continue
		for m in monstros:
			if m["hp"] <= 0 or ja_acertou(t, m):
				continue
			var raio := 50.0 if m["chefe"] else 18.0
			if m["pos"].distance_to(t["p"]) < raio + t["r"]:
				golpe = t.get("golpe", {})
				ferir(m, t["dano"])
				golpe = {}
				t["acertos"].append(m["n"])
				if t.get("explode", false):
					anel(t["p"], 8, 64, 0.25, Color8(255, 150, 80))
					for o in monstros:
						if o != m and o["hp"] > 0 and o["pos"].distance_to(t["p"]) < 64:
							ferir(o, t["dano"] * 0.5, false)
				if t["fura"] <= 0:
					t["vida"] = 0.0
					break
				t["fura"] -= 1
	tiros = tiros.filter(func(t): return t["vida"] > 0)


func atualizar_tiros_m(dt: float) -> void:
	for t in tiros_m:
		t["p"] += t["v"] * dt
		t["vida"] -= dt
		if bate_pilar(t["p"]):
			t["vida"] = 0.0
			continue
		if t["p"].distance_to(k_vis + Vector2(0, -6)) < 22:
			ferir_kx(t["dano"])
			t["vida"] = 0.0
	tiros_m = tiros_m.filter(func(t): return t["vida"] > 0)


func ferir_kx(dano: float) -> void:
	dano *= mult_dano_recebido()
	if str(esp.get("id", "")) == "colosso":
		dano *= pow(float(NIVEL_DANO["colosso"]), esp_nv() - 1)
	var antes := dano
	if escudo > 0:
		var tira := minf(escudo, dano)
		escudo -= tira
		dano -= tira
		escudo_flash = 0.2
	hp -= dano
	k_flash = 0.15
	som("dano")
	texto_voa(k_vis + Vector2(0, -50), "-%d" % int(antes), AZUL if dano <= 0 else VERMELHO)
	if antes >= 15:
		tremer(0.25, 40)


# O Kravenox anda com o dedo: acelera e freia aos poucos, mexe as pernas no
# ritmo da velocidade e solta poeira a cada passo. Na Horda a torre é sólida.
func andar_kx(desejada: Vector2, dt: float) -> void:
	var v: Vector2 = esp.get("vel_k", Vector2.ZERO)
	# responde quase na hora (~0,1 s) e para rápido ao soltar
	v = v.lerp(desejada, minf(1.0, dt * (24.0 if desejada.length() > v.length() else 28.0)))
	esp["vel_k"] = v
	var rapidez := v.length()
	if rapidez < 8.0:
		return
	var novo := k_vis + v * dt
	if esp["id"] in ["horda", "duelo"]:
		# a torre é sólida: o Kravenox desliza pela borda dela
		var c := CENTRO + Vector2(0, 8)
		var raio := 46.0
		var d := novo - c
		d.y *= 1.6   # a base da torre é mais larga que funda
		if d.length() < raio:
			var fora := d.normalized() if d.length() > 0.01 else Vector2.DOWN
			novo = c + Vector2(fora.x * raio, fora.y * raio / 1.6)
			esp["vel_k"] = v.slide(fora.normalized()) * 0.9
	k_vis = novo
	k_andando = true
	k_anim += dt * rapidez / 20.0
	if absf(v.x) > 6:
		k_dir = 1 if v.x > 0 else -1
	esp["t_poeira"] = float(esp.get("t_poeira", 0.0)) - dt
	if esp["t_poeira"] <= 0 and rapidez > 80:
		esp["t_poeira"] = 0.22
		for j in 3:
			efeitos.append({"t": "poeira", "p": k_vis + Vector2(randf_range(-10, 10), 28), "v": Vector2(-v.x * 0.15 + randf_range(-20, 20), randf_range(-24, -8)), "vida": 0.45})


# Anda até o alvo; devolve true quando está perto e pode atacar.
func mover_monstro(m: Dictionary, alvo: Vector2, dt: float, alcance := 34.0) -> bool:
	m["anim"] += dt
	m["flash"] -= dt
	if m["sangra"] > 0:
		m["sangra"] -= dt
		m["sangra_tick"] -= dt
		if m["sangra_tick"] <= 0:
			m["sangra_tick"] = 0.5
			ferir(m, m["sangra_dps"] * 0.5, false)
	if m["tonto"] > 0:
		m["tonto"] -= dt
		return false
	var para: Vector2 = alvo - m["pos"]
	var alc := alcance + (36.0 if m["chefe"] else 0.0)
	if para.length() > alc:
		m["pos"] += para.normalized() * m["vel"] * dt
		return false
	m["t_ataque"] -= dt
	if m["t_ataque"] <= 0:
		m["t_ataque"] = 1.0
		return true
	return false


func envelhecer_efeitos(dt: float) -> void:
	var vivos := []
	for e in efeitos:
		e["vida"] -= dt
		if e["t"] == "part" or e["t"] == "poeira":
			e["p"] += e["v"] * dt
		elif e["t"] == "pedra":
			mover_pedra(e, dt)
		if e["vida"] > 0:
			vivos.append(e)
	efeitos = vivos
	for t in textos:
		t["p"].y -= 40 * dt
		t["vida"] -= dt
	textos = textos.filter(func(t): return t["vida"] > 0)


func atualizar_esp(dt: float) -> void:
	if lento_t > 0:
		lento_t -= dt
		dt *= 0.3
	tempo += dt
	msg_t -= dt
	envelhecer_efeitos(dt)
	k_flash = maxf(0.0, k_flash - dt)
	escudo_flash = maxf(0.0, escudo_flash - dt)
	torre_flash = maxf(0.0, torre_flash - dt)
	if esp.get("fim", "") != "" or not escolha.is_empty():
		k_andando = false
		return
	esp["t"] += dt
	k_andando = false
	match esp["id"]:
		"horda", "duelo":
			atualizar_horda(dt)
		"cacada":
			atualizar_cacada(dt)
		"colosso":
			atualizar_colosso(dt)
		"refugio":
			atualizar_refugio(dt)
	atualizar_tiros(dt)
	atualizar_tiros_m(dt)
	monstros = monstros.filter(func(m): return m["hp"] > 0)
	pendentes.clear()
	atualizar_eco(dt)
	if hp <= 0 and esp["fim"] == "":
		hp = 0.0
		terminar_modo(false)


# ------------------------------------------------------------ Horda
func andar_na_horda(dt: float) -> void:
	# o Kravenox vai até onde o dedo está
	# controle virtual: o dedo arrasta a partir de onde tocou (como na Caçada)
	var desejada := Vector2.ZERO
	if esp.get("joy_ini") != null:
		var mov := rumo_do_dedo()
		if mov.length() > 0.15:
			desejada = mov * 195.0 * (1.0 + 0.06 * nivel_melhoria("passo"))
	elif esp.get("alvo") != null:
		# (teste automático) ir até um ponto
		var d: Vector2 = esp["alvo"] - Vector2(0, 40) - k_vis
		desejada = d.normalized() * 230.0 * clampf(d.length() / 60.0, 0.0, 1.0)
	andar_kx(desejada, dt)
	k_vis.x = clampf(k_vis.x, 36, LARG - 36)   # com 20 ele saía pela metade da tela
	k_vis.y = clampf(k_vis.y, 150, ALT - 140)
	for g in esp["cd"]:
		esp["cd"][g] = maxf(0.0, esp["cd"][g] - dt)


func atualizar_horda(dt: float) -> void:
	var w: int = esp["onda"]
	andar_na_horda(dt)   # antes de tudo: entre uma onda e outra o dedo também manda (até 26/12 ele ficava travado no intervalo)
	if esp["fila"].is_empty() and monstros.all(func(m): return m.get("extra", false)):
		if not esp["limpa"]:
			esp["limpa"] = true
			esp["pontos"] = w
			var e_duelo: bool = esp["id"] == "duelo"
			if w >= 10 and not e_duelo:
				terminar_modo(true)
				return
			torre_hp = minf(torre_max, torre_hp + torre_max * 0.12)
			if not e_duelo and w > 0:
				hp = minf(hp_max, hp + hp_max * 0.15)
			if e_duelo:
				# no duelo o poder vem sozinho (o mesmo para os dois, pela semente)
				if w > 0 and w % 2 == 0:
					var ops := HABS.filter(func(h): return (not h.has("modo") or h["modo"] == "horda") and hb(h["id"]) < 3)
					if not ops.is_empty():
						aplicar_hab(ops[esp["rng"].randi() % ops.size()]["id"])
			else:
				abrir_habs()
			esp["pausa"] = 1.2
			return
		esp["pausa"] -= dt
		if esp["pausa"] <= 0:
			w += 1
			esp["onda"] = w
			esp["limpa"] = false
			var lados: Array = [["cima"], ["baixo"], ["esq", "dir"], ["cima", "baixo"], ["cima", "baixo", "esq", "dir"]][(w - 1) % 5]
			esp["lados"] = lados
			var tipos := tipos_monstro()
			var fila := []
			if esp["id"] == "duelo":
				var rng: RandomNumberGenerator = esp["rng"]
				lados = [["cima"], ["baixo"], ["esq", "dir"], ["cima", "baixo"], ["cima", "baixo", "esq", "dir"]][rng.randi() % 5]
				esp["lados"] = lados
				for _i in mini(90, 16 + 7 * w):
					fila.append(tipos[rng.randi() % tipos.size()])
				if w % 5 == 0:
					fila.insert(8, ["larvamae", "semrosto", "thornox"][(w / 5 - 1) % 3])
			else:
				# 26/12: horda de verdade. Chegam em bandos, mais fracos e em maior número, e um em cada três vai atrás do Kravenox
				# (antes a vida dele nunca caía, e os primeiros níveis eram um passeio)
				for _i in 30 + 13 * w:
					fila.append(tipos.pick_random())
				if w == 5:
					fila.insert(12, "larvamae")
				if w == 10:
					fila.insert(12, "thornox")
			esp["fila"] = fila
			esp["t_spawn"] = 0.3
			var nomes := {"cima": "de cima", "baixo": "de baixo", "esq": "da esquerda", "dir": "da direita"}
			var de_onde: String = (" e " if idioma == "pt" else " and ").join(lados.map(func(x): return tx(nomes[x])))
			if esp["id"] == "duelo":
				aviso(tx("Onda %d · vem %s") % [w, de_onde], 2.5)
			else:
				aviso(tx("Onda %d de 10 · vem %s") % [w, de_onde], 2.5)
		return
	esp["t_spawn"] -= dt
	if esp["t_spawn"] <= 0 and not esp["fila"].is_empty():
		esp["t_spawn"] = maxf(0.08, 0.34 - w * 0.022)
		var tipo: String = esp["fila"].pop_front()
		if esp["id"] == "duelo":
			# no duelo a horda cresce sem parar: alguém cai em poucos minutos
			var md := nasce(tipo, borda(esp["lados"].pick_random()), (1.0 if not MONSTROS[tipo].get("chefe", false) else 1.2) * 0.8 * pow(1.16, w - 1))
			md["dano"] *= 1.0 + 0.12 * (w - 1)
		else:
			esp["fila"].push_front(tipo)
			esp["t_spawn"] = maxf(0.75, 1.7 - w * 0.09)
			if monstros.size() < 70:
				soltar_bando(w)
	espalhar_monstros()
	contar_seguidos(dt)
	for m in monstros:
		if m.get("caca", false):
			if mover_monstro(m, k_vis, dt):
				ferir_kx(m["dano"] * 0.8)
			continue
		if mover_monstro(m, CENTRO + Vector2(0, -10), dt, 46.0):
			torre_hp -= m["dano"]
			torre_flash = 0.15
			som("esmagamento")
			texto_voa(CENTRO + Vector2(0, -70), "-%d" % int(m["dano"]), VERMELHO)
	var de := k_vis + Vector2(0, -22)
	esp["t_tiro"] -= dt
	if esp["t_tiro"] <= 0:
		# só alcança quem está perto: é preciso levar o Kravenox até a horda
		var perto = mais_perto(de)
		if perto != null and perto["pos"].distance_to(de) < 190:
			esp["t_tiro"] = cadencia_esp()
			disparar(de)
	extras_esp(de, dt)
	if esp["id"] == "duelo":
		# a cada 12 espantados, 2 monstros vão para o outro; e conta como estou
		if mortes - int(esp["mortes_base"]) >= 12:
			esp["mortes_base"] = int(esp["mortes_base"]) + 12
			enviar_duelo({"t": "ataque", "n": 2})
			texto_voa(k_vis + Vector2(0, -70), tx("Ataque enviado!"), Color8(255, 150, 140), 18)
		esp["t_envio"] -= dt
		if esp["t_envio"] <= 0:
			esp["t_envio"] = 0.5
			enviar_duelo({"t": "estado", "torre": int(100 * torre_hp / maxf(1.0, torre_max)), "onda": w, "mortes": mortes})
	if torre_hp <= 0:
		torre_hp = 0.0
		esp["pontos"] = maxi(0, w - 1)
		if esp["id"] == "duelo":
			enviar_duelo({"t": "estado", "torre": 0, "onda": w, "mortes": mortes})
			enviar_duelo({"t": "caiu", "tempo": esp["t"]})
			esp["motivo"] = "eu_caiu"
		terminar_modo(false)


# Um bando sai junto do mesmo lado; os mais rápidos na frente.
func soltar_bando(w: int) -> void:
	var lado: String = esp["lados"].pick_random()
	var meio := borda(lado)
	var longe := 1.0 + 0.011 * maxi(0, nv_esp() - 8)   # quem está mais adiante no livro bate muito mais forte: a horda acompanha
	for _i in mini(7 + int(w * 1.3), esp["fila"].size()):
		var tipo: String = esp["fila"].pop_front()
		var chefe: bool = MONSTROS[tipo].get("chefe", false)
		var p := meio
		if lado in ["cima", "baixo"]:
			p.x = clampf(meio.x + randf_range(-110, 110), 12, LARG - 12)
			p.y += randf_range(0, 70) * (-1 if lado == "cima" else 1)
		else:
			p.y = clampf(meio.y + randf_range(-110, 110), 140, ALT - 120)
			p.x += randf_range(0, 70) * (-1 if lado == "esq" else 1)
		var m := nasce(tipo, p, (1.3 if chefe else 1.05) * (1.0 + 0.13 * w) * longe)
		m["dano"] *= 1.35 * longe
		if not chefe:
			m["vel"] *= randf_range(1.08, 1.40)
			m["caca"] = randf() < 0.45


# Os monstros não andam um dentro do outro: cada um olha só os vizinhos da lista, para não pesar.
func espalhar_monstros() -> void:
	var n := monstros.size()
	for i in n:
		var a: Dictionary = monstros[i]
		for k in range(1, mini(5, n)):
			var b: Dictionary = monstros[(i + k * 3) % n]
			var d: Vector2 = a["pos"] - b["pos"]
			var l := d.length()
			if l > 0.5 and l < 24.0:
				var em := d / l * (24.0 - l) * 0.22
				a["pos"] += em * (0.2 if a["chefe"] else 1.0)
				b["pos"] -= em * (0.2 if b["chefe"] else 1.0)


# Espantar muitos em seguida dá um número que cresce; em 40, 100, 180 e 280 os dois golpes ficam prontos na hora.
const MARCOS_SEGUIDOS := [40, 100, 180, 280, 400]


func contar_seguidos(dt: float) -> void:
	var novas := mortes - int(esp.get("mortes_c", mortes))
	esp["mortes_c"] = mortes
	if novas > 0:
		esp["seq"] = int(esp.get("seq", 0)) + novas
		esp["t_seq"] = 1.7
		var mk := int(esp.get("marco", 0))
		if mk < MARCOS_SEGUIDOS.size() and int(esp["seq"]) >= MARCOS_SEGUIDOS[mk]:
			esp["marco"] = mk + 1
			for g in esp["cd"]:
				esp["cd"][g] = 0.0
			som("fusao")
			texto_voa(k_vis + Vector2(0, -104), tx("Golpes prontos!"), OURO, 21)
	elif esp.get("seq", 0) > 0:
		esp["t_seq"] = float(esp["t_seq"]) - dt
		if esp["t_seq"] <= 0:
			esp["seq"] = 0
			esp["marco"] = 0


# ------------------------------------------------------------ Caçada
# 26/12: as salas deixaram de ser todas iguais. São três lugares (masmorra, cripta e templo), com colunas que param tiros e monstros e estacas que sobem do chão
# e ferem quem estiver em cima, inclusive os monstros. Posições em partes da sala.
const PILARES_SALA := [[], [Vector2(0.27, 0.42), Vector2(0.73, 0.42)], [Vector2(0.5, 0.40), Vector2(0.20, 0.62), Vector2(0.80, 0.62)],
	[Vector2(0.24, 0.33), Vector2(0.76, 0.33), Vector2(0.24, 0.62), Vector2(0.76, 0.62)], [Vector2(0.17, 0.52), Vector2(0.83, 0.52)],
	[Vector2(0.5, 0.33), Vector2(0.5, 0.60)], [Vector2(0.30, 0.36), Vector2(0.62, 0.50), Vector2(0.28, 0.66)], [Vector2(0.20, 0.44), Vector2(0.5, 0.52), Vector2(0.80, 0.44)],
	[Vector2(0.32, 0.30), Vector2(0.68, 0.30), Vector2(0.20, 0.56), Vector2(0.80, 0.56), Vector2(0.5, 0.68)], [Vector2(0.18, 0.40), Vector2(0.82, 0.40)]]
const ESTACAS_SALA := [[], [], [Vector2(0.5, 0.60)], [Vector2(0.5, 0.47)], [], [Vector2(0.24, 0.47), Vector2(0.76, 0.47)], [Vector2(0.52, 0.30), Vector2(0.72, 0.68)],
	[Vector2(0.35, 0.34), Vector2(0.65, 0.34), Vector2(0.5, 0.70)], [Vector2(0.5, 0.42), Vector2(0.34, 0.72), Vector2(0.66, 0.72)], [Vector2(0.5, 0.56)]]
const MIOLO_PILAR := 17.0    # a parte da coluna que para tiros (a mesma conta diz quem está escondido)
const CICLO_ESTACAS := 2.8   # 1,7 s baixas, 0,45 de aviso, o resto em pé


func tema_sala(s: int) -> String:
	return "masmorra" if s <= 3 else ("cripta" if s <= 6 else "templo")


func na_sala(v: Vector2) -> Vector2:
	return SALA.position + v * SALA.size


func fase_estaca(i: int) -> float:
	return fposmod(float(esp["t"]) + i * 0.9, CICLO_ESTACAS)


# Empurra para fora de uma coluna (a base é mais larga que funda, como as figuras).
func fora_dos_pilares(p: Vector2, r: float, rumo := 0.0) -> Vector2:
	for c in esp.get("pilares", []):
		var d: Vector2 = p - c
		d.y *= 1.45
		var l := d.length()
		if l < 24.0 + r:
			d = d / l if l > 0.01 else Vector2.DOWN
			if absf(d.x) < 0.02:
				# bem de frente ele escorrega para o lado (o lado para onde está indo), em vez de ficar empurrando a coluna
				d = Vector2(0.05 * (signf(rumo) if absf(rumo) > 0.01 else (1.0 if p.x >= c.x else -1.0)), d.y).normalized()
			p = c + Vector2(d.x, d.y / 1.45) * (24.0 + r)
	return p


func bate_pilar(p: Vector2) -> bool:
	for c in esp.get("pilares", []):
		if p.distance_to(c + Vector2(0, -14)) < MIOLO_PILAR:
			return true
	return false


func tapado(a: Vector2, b: Vector2) -> bool:
	for c in esp.get("pilares", []):
		if Geometry2D.get_closest_point_to_segment(c + Vector2(0, -14), a, b).distance_to(c + Vector2(0, -14)) < MIOLO_PILAR + 2.0:
			return true
	return false


# Quem tem uma coluna no caminho mira ao lado dela, sempre pelo mesmo lado, até enxergar o Kravenox.
func desviar(m: Dictionary, alvo: Vector2) -> Vector2:
	for c in esp.get("pilares", []):
		var b: Vector2 = c + Vector2(0, -14)
		var p: Vector2 = m["pos"]
		if Geometry2D.get_closest_point_to_segment(b, p, alvo).distance_to(b) < 32.0 and p.distance_to(alvo) > 40.0:
			var n := (alvo - p).normalized().orthogonal()
			if not m.has("lado_p"):
				m["lado_p"] = 1.0 if n.dot(p - b) >= 0.0 else -1.0
			return b + n * float(m["lado_p"]) * 54.0
	m.erase("lado_p")
	return alvo


# O bote (26/12): a Caçada era andar em roda e atirar. Agora quem enxerga o Kravenox de perto se agacha, brilha em vermelho por
# meio segundo e salta em linha reta. Sair da frente basta; com uma coluna no caminho, ele bate nela e fica tonto.
const BOTE_AVISO := 0.55
const DANO_CACADA := 2.3


func bote(m: Dictionary, dt: float) -> bool:
	if float(m["tonto"]) > 0.0:
		m["prep"] = 0.0
		m["arr"] = 0.0
		return false
	if float(m.get("arr", 0.0)) > 0.0:
		m["arr"] -= dt
		m["anim"] += dt * 2.5
		m["flash"] -= dt
		m["pos"] += m["dir_b"] * (165.0 + float(m["vel"]) * 2.2) * dt
		var solto := fora_dos_pilares(m["pos"] + Vector2(0, 14), 10.0) - Vector2(0, 14)
		if solto.distance_to(m["pos"]) > 1.5:
			m["pos"] = solto
			m["arr"] = 0.0
			m["tonto"] = 1.6
			anel(m["pos"], 4, 34, 0.35, Color8(255, 220, 120))
			som("esmagamento")
		elif m["pos"].distance_to(k_vis) < 30.0:
			m["arr"] = 0.0
			ferir_kx(float(m["dano"]) * 1.25)
		if m["arr"] <= 0.0:
			m["espera_b"] = randf_range(2.4, 4.6)
		return true
	if float(m.get("prep", 0.0)) > 0.0:
		m["prep"] -= dt
		m["flash"] -= dt
		if m["prep"] <= 0.0:
			m["arr"] = 0.44
		return true
	m["espera_b"] = float(m.get("espera_b", randf_range(1.0, 3.6))) - dt
	if int(esp["sala"]) < 2 or m["espera_b"] > 0.0:
		return false
	var d: Vector2 = k_vis - m["pos"]
	if d.length() < 56.0 or d.length() > 180.0 or tapado(m["pos"], k_vis):
		return false
	var juntos := 0
	for x in monstros:
		if float(x.get("prep", 0.0)) > 0.0 or float(x.get("arr", 0.0)) > 0.0:
			juntos += 1
	if juntos >= 1 + int(esp["sala"]) / 3:
		return false
	m["prep"] = BOTE_AVISO
	m["dir_b"] = d.normalized()
	return true


# Quando sobram poucos, chegam reforços pelo portão (da sala 3 em diante, uma vez por sala).
func reforcos() -> void:
	var s: int = esp["sala"]
	if s < 3 or s >= 10 or bool(esp.get("reforco", false)) or monstros.size() > 2 or monstros.is_empty():
		return
	esp["reforco"] = true
	aviso("Reforços!", 1.4)
	som("chefe")
	for i in 2 + s / 3:
		var p := Vector2(240 + (i - (1 + s / 3) / 2.0) * 46.0, SALA.position.y + 46 + 12 * (i % 2))
		var mc := nasce(tipos_monstro().pick_random(), p, 2.0 * (1.0 + 0.18 * s))
		mc["dano"] *= DANO_CACADA
		mc["vel"] *= 1.12
		anel(p, 6, 40, 0.45, VERMELHO)


# No chão, por onde o bote vai passar.
func avisar_botes() -> void:
	for m in monstros:
		var pr := float(m.get("prep", 0.0))
		if pr <= 0.0:
			continue
		var f := 1.0 - pr / BOTE_AVISO
		var a: Vector2 = m["pos"] + Vector2(0, 16)
		var dir: Vector2 = m["dir_b"]
		var lado := dir.orthogonal() * 15.0
		var fim := a + dir * (40.0 + 95.0 * f)
		draw_polygon(PackedVector2Array([a - lado, fim - lado, fim + dir * 20.0, fim + lado, a + lado]),
			PackedColorArray([Color(1, 0.10, 0.06, 0.10), Color(1, 0.12, 0.06, 0.50), Color(1, 0.35, 0.16, 0.75), Color(1, 0.12, 0.06, 0.50), Color(1, 0.10, 0.06, 0.10)]))
		brilho_suave(m["pos"], 44, VERMELHO, 0.8 + 0.8 * f)


func mobiliar_sala() -> void:
	var k := clampi(int(esp["sala"]) - 1, 0, 9)
	esp["pilares"] = PILARES_SALA[k].map(na_sala)
	esp["estacas"] = ESTACAS_SALA[k].map(na_sala)


func proxima_sala() -> void:
	esp["sala"] = int(esp["sala"]) + 1
	esp["porta"] = false
	esp["limpa"] = false
	esp["t_sala"] = 0.0
	esp["reforco"] = false
	esp["joy_ini"] = null
	k_vis = Vector2(240, SALA.end.y - 50)
	tiros_m.clear()
	tiros.clear()
	if hb("escudo") > 0:
		escudo += 40.0 * hb("escudo")
	var s: int = esp["sala"]
	mobiliar_sala()
	esp["furou"] = {}
	var tipos := tipos_monstro()
	for _i in (4 if s < 3 else 3) + s:
		var p := fora_dos_pilares(SALA.position + Vector2(randf_range(36, 396), randf_range(44, 40 + SALA.size.y * 0.50)), 18.0)
		var mc := nasce(tipos.pick_random(), p, 2.0 * (1.0 + 0.18 * s))
		mc["dano"] *= DANO_CACADA
		mc["vel"] *= 1.12
		anel(p, 6, 34, 0.4, ROXO)
	if s == 5:
		nasce("larvamae", Vector2(240, SALA.position.y + 100), 1.4)
	if s == 10:
		nasce("thornox", Vector2(240, SALA.position.y + 100), 1.6)
	esp["t_tiro"] = 0.8
	aviso("Sala %d de 10" % s, 2.0)


func atualizar_cacada(dt: float) -> void:
	esp["t_sala"] = float(esp.get("t_sala", 0.0)) + dt
	var mov := Vector2.ZERO
	if esp.get("joy_ini") != null:
		mov = rumo_do_dedo()
	andar_kx(mov * 195.0 * (1.0 + 0.06 * nivel_melhoria("passo")) if mov.length() > 0.15 else Vector2.ZERO, dt)
	k_vis = fora_dos_pilares(k_vis + Vector2(0, 20), 12.0, mov.x) - Vector2(0, 20)
	k_vis.x = clampf(k_vis.x, SALA.position.x + 22, SALA.end.x - 22)
	k_vis.y = clampf(k_vis.y, SALA.position.y + 26, SALA.end.y - 24)
	espetar()
	if mov.length() > 0.15:
		esp["t_tiro"] = minf(esp["t_tiro"], 0.12)   # ataca logo que parar
	else:
		esp["t_tiro"] -= dt
		if esp["t_tiro"] <= 0 and not monstros.is_empty():
			esp["t_tiro"] = cadencia_esp() * 1.1
			disparar(k_vis + Vector2(0, -20))
		extras_esp(k_vis, dt)
	for m in monstros:
		if m["tipo"] == "esfera":
			# a sentinela esférica fica de longe e atira
			m["anim"] += dt
			m["flash"] -= dt
			if m["tonto"] > 0:
				m["tonto"] -= dt
				continue
			var d: Vector2 = k_vis - m["pos"]
			if d.length() > 230 or tapado(m["pos"], k_vis):   # atrás de uma coluna ela não atira: dá a volta até enxergar
				var ae := desviar(m, k_vis)
				m["rumo"] = ae.x - m["pos"].x
				m["pos"] += (ae - m["pos"]).normalized() * m["vel"] * dt
			elif d.length() < 150:
				m["pos"] -= d.normalized() * m["vel"] * 0.7 * dt
			m["t_poder"] -= dt
			if m["t_poder"] <= 0:
				m["t_poder"] = 1.8
				tiros_m.append({"p": m["pos"], "v": d.normalized() * 210, "dano": m["dano"], "vida": 3.0})
		elif m["chefe"]:
			if mover_monstro(m, k_vis, dt):
				ferir_kx(m["dano"])
			m["t_poder"] -= dt
			if m["t_poder"] <= 0:
				m["t_poder"] = 3.0
				for j in 10:
					tiros_m.append({"p": m["pos"], "v": Vector2.from_angle(j * TAU / 10 + tempo) * 170, "dano": m["dano"] * 0.6, "vida": 3.5})
		elif not bote(m, dt):
			var av := desviar(m, k_vis)
			m["rumo"] = av.x - m["pos"].x
			if mover_monstro(m, av, dt, 34.0 if av == k_vis else 4.0) and av == k_vis:
				ferir_kx(m["dano"])
		if not m["chefe"]:
			m["pos"] = fora_dos_pilares(m["pos"] + Vector2(0, 14), 10.0, float(m.get("rumo", 0.0))) - Vector2(0, 14)
		m["pos"].x = clampf(m["pos"].x, SALA.position.x + 16, SALA.end.x - 16)
		m["pos"].y = clampf(m["pos"].y, SALA.position.y + 20, SALA.end.y - 16)
	reforcos()
	if monstros.is_empty() and not esp["limpa"]:
		esp["limpa"] = true
		esp["pontos"] = esp["sala"]
		if esp["sala"] >= 10:
			terminar_modo(true)
			return
		tiros_m.clear()
		abrir_habs()
		esp["porta"] = true
		if esp["sala"] == 5:
			# depois do chefe do meio, um respiro
			hp = minf(hp_max, hp + hp_max * 0.4)
			aviso("A Larva-Mãe caiu: você recuperou o fôlego!", 3.0)
		else:
			aviso("A porta abriu! Ande até ela", 3.0)
	if esp["porta"] and k_vis.y < SALA.position.y + 56 and absf(k_vis.x - 240) < 50:
		proxima_sala()


# As estacas ferem uma vez por subida.
func espetar() -> void:
	for i in esp.get("estacas", []).size():
		var c: Vector2 = esp["estacas"][i]
		var volta := int((float(esp["t"]) + i * 0.9) / CICLO_ESTACAS)
		if fase_estaca(i) < 2.15 or esp["furou"].get(i, -1) == volta:
			continue
		esp["furou"][i] = volta
		var perto := absf(k_vis.x - c.x) < 120 and absf(k_vis.y - c.y) < 160
		if perto:
			som("corte")
		if absf(k_vis.x - c.x) < 30 and absf(k_vis.y + 20 - c.y) < 26:
			ferir_kx(hp_max * 0.07)
		for m in monstros:
			if absf(m["pos"].x - c.x) < 32 and absf(m["pos"].y + 14 - c.y) < 28:
				ferir(m, m["hp_max"] * (0.05 if m["chefe"] else 0.30))


# ------------------------------------------------------------ Colosso
func atualizar_colosso(dt: float) -> void:
	var t: float = esp["t"]
	if t >= 90.0:
		terminar_modo(true)
		return
	var dx: float = esp["alvo_x"] - k_vis.x
	if absf(dx) > 3:
		k_vis.x += signf(dx) * minf(absf(dx), 470.0 * dt)
		k_andando = true
		k_anim += dt * 10
		k_dir = 1 if dx > 0 else -1
	k_vis.x = clampf(k_vis.x, 40, LARG - 40)
	var boss: Dictionary = esp["boss"]
	boss["flash"] = maxf(0.0, boss["flash"] - dt)
	esp["t_tiro"] -= dt
	if esp["t_tiro"] <= 0:
		esp["t_tiro"] = 0.45
		var mult := 1.0 + t / 15.0
		var crit := randf() < chance_critico()
		var d := dano_base_esp() * mult * (2.0 if crit else 1.0)
		boss["hp"] -= d
		boss["flash"] = 0.06
		esp["dano"] += d
		var alvo := pos_nucleo() + Vector2(randf_range(-26, 26), randf_range(-30, 30))
		esp["raios"].append({"a": k_vis + Vector2(0, -24), "b": alvo, "vida": 0.18, "crit": crit})
		for _i in (10 if crit else 5):
			fx_colosso(alvo, Vector2.from_angle(randf() * TAU) * randf_range(60, 220), randf_range(0.2, 0.45), Color8(220, 170, 255) if not crit else OURO, randf_range(1.5, 3.5), 0.0)
		texto_voa(alvo, ("%d!" if crit else "%d") % int(d), OURO if crit else BRANCO, 26 if crit else 18)
		som("corte")
		if boss["hp"] <= 0:
			esp["matou"] = true
			tremer(1.0, 300)
			terminar_modo(true)
			return
	esp["t_ataque"] -= dt
	if esp["t_ataque"] <= 0:
		esp["t_ataque"] = maxf(0.62, (2.3 - t * 0.016) * maxf(0.7, 1.0 - 0.03 * (esp_nv() - 1)))
		var tipos := ["pisada", "faixa", "onda", "chuva"] if t > 20 else ["pisada", "faixa"]
		match tipos.pick_random():
			"pisada":
				esp["ataques"].append({"tipo": "circ", "x": k_vis.x, "r": 75.0, "t": 1.1, "max": 1.1, "fonte": "punho"})
			"faixa":
				esp["ataques"].append({"tipo": "col", "x": clampf(k_vis.x + randf_range(-40, 40), 50, LARG - 50), "w": 110.0, "t": 1.0, "max": 1.0})
			"onda":
				esp["ataques"].append({"tipo": "lin", "x": randf_range(70, LARG - 70), "w": 120.0, "t": 1.4, "max": 1.4})
			"chuva":
				for _i in 3:
					esp["ataques"].append({"tipo": "circ", "x": randf_range(40, LARG - 40), "r": 55.0, "t": randf_range(0.9, 1.4), "max": 1.4, "fonte": "meteoro"})
	for a in esp["ataques"]:
		a["t"] -= dt
		if a["t"] <= 0 and not a.get("feito", false):
			a["feito"] = true
			var pega := false
			match a["tipo"]:
				"circ":
					pega = absf(k_vis.x - a["x"]) < a["r"]
				"col":
					pega = absf(k_vis.x - a["x"]) < a["w"] / 2
				"lin":
					pega = absf(k_vis.x - a["x"]) > a["w"] / 2
			tremer(0.3, 0)
			som("esmagamento")
			impacto_colosso(a)
			if pega:
				ferir_kx(hp_max * (0.25 if t < 60 else 0.34))
	esp["ataques"] = esp["ataques"].filter(func(a): return a["t"] > -0.35)
	animar_colosso(dt)


# ------------------------------------------------------------ Refúgio
func custo_ref(id: String, nv: int) -> int:
	for o in REF_OBRAS:
		if o["id"] == id:
			return int(o["custo"]) * (nv + 1)
	return 99


func custo_porta() -> int:
	return 30 * int(esp["porta_nv"])


func atualizar_refugio(dt: float) -> void:
	var t: float = esp["t"]
	if t >= 150.0:
		esp["pontos"] = 150
		terminar_modo(true)
		return
	esp["pontos"] = int(t)
	var casa := Vector2(240, QUARTO.end.y - 58)
	var d := casa - k_vis
	if d.length() > 3:
		k_vis += d.normalized() * minf(d.length(), 300.0 * dt)
		k_andando = true
		k_anim += dt * 10
	# renda: 2 por segundo + as fontes
	var fontes := 0
	for s in esp["slots"]:
		if s != null and s["id"] == "fonte":
			fontes += int(s["nv"])
	esp["acc"] += dt * (2.0 + 1.5 * fontes)
	while esp["acc"] >= 1.0:
		esp["acc"] -= 1.0
		essencia += 1
	# monstros chegam por cima e pelos lados, até a porta
	esp["t_spawn"] -= dt
	if esp["t_spawn"] <= 0:
		esp["t_spawn"] = maxf(0.52, 1.5 - t * 0.0080)
		nasce(tipos_monstro().pick_random(), borda(["cima", "cima", "esq_alto", "dir_alto"].pick_random()), 1.65 * (1.0 + t / 40.0), 1)
	if t >= 75 and not esp.get("chefe1", false):
		esp["chefe1"] = true
		nasce("larvamae", borda("cima"), 1.4, 10)
		aviso("A Larva-Mãe vem para a porta!", 2.5)
	if t >= 130 and not esp.get("chefe2", false):
		esp["chefe2"] = true
		nasce("semrosto", borda("cima"), 1.3, 15)
		aviso("A Sentinela sem Rosto!", 2.5)
	var quebrada: bool = esp["quebrada"]
	for m in monstros:
		if not quebrada:
			if mover_monstro(m, PORTA_C + Vector2(0, -16), dt, 30.0):
				esp["porta"] -= m["dano"]
				torre_flash = 0.15
				som("esmagamento")
				texto_voa(PORTA_C + Vector2(0, -30), "-%d" % int(m["dano"]), VERMELHO)
		else:
			# a porta caiu: entram pela porta e vão atrás do Kravenox
			var dentro: bool = m["pos"].y > PORTA_C.y + 8
			if dentro:
				if mover_monstro(m, k_vis, dt):
					ferir_kx(m["dano"] * 0.7)
			else:
				mover_monstro(m, PORTA_C + Vector2(clampf(m["pos"].x - PORTA_C.x, -30, 30), 26), dt, 6.0)
	if not quebrada and esp["porta"] <= 0:
		esp["porta"] = 0.0
		esp["quebrada"] = true
		tremer(0.6, 150)
		aviso("A porta caiu! Conserte com Cristais", 3.0)
	elif quebrada and esp["porta"] >= esp["porta_max"] * 0.5:
		esp["quebrada"] = false
		aviso("A porta foi consertada!", 2.0)
	# o Kravenox se defende quando eles entram
	esp["t_garra"] -= dt
	if esp["t_garra"] <= 0:
		esp["t_garra"] = 0.6
		var perto := false
		for m in monstros:
			if m["pos"].distance_to(k_vis) < 104:
				perto = true
				ferir(m, dano_base_esp() * 1.5)
		if perto:
			efeitos.append({"t": "garra", "p": k_vis, "r": 104.0, "vida": 0.3})
			som("corte")
	espalhar_monstros()
	# as obras
	for i in REF_SLOTS.size():
		var s = esp["slots"][i]
		if s == null:
			continue
		s["t"] -= dt
		if s["t"] > 0:
			continue
		var pos: Vector2 = REF_SLOTS[i]
		var nv: int = s["nv"]
		match s["id"]:
			"espinhos":
				s["t"] = 1.0 / (1.0 + 0.15 * (nv - 1))
				var alvo = mais_perto(pos)
				if alvo != null and alvo["pos"].distance_to(pos) < 330:
					tiros.append({"p": pos, "v": (alvo["pos"] - pos).normalized() * 460, "dano": dano_base_esp() * 0.7 * (1.0 + 0.6 * (nv - 1)),
						"fura": 0, "vida": 1.2, "cor": Color8(230, 40, 70), "r": 6.0, "acertos": [], "golpe": {}})
			"raio":
				s["t"] = 2.2
				var alvos := monstros.filter(func(m): return m["pos"].distance_to(pos) < 360)
				alvos.sort_custom(func(x, y): return x["pos"].distance_to(pos) < y["pos"].distance_to(pos))
				var a := pos
				for m in alvos.slice(0, 2 + nv):
					efeitos.append({"t": "raio", "a": a, "b": m["pos"], "vida": 0.2})
					ferir(m, dano_base_esp() * 0.9 * (1.0 + 0.5 * (nv - 1)))
					a = m["pos"]
				if not alvos.is_empty():
					som("raio")
			"cristal":
				s["t"] = 1.0
				if esp["porta"] < esp["porta_max"]:
					esp["porta"] = minf(esp["porta_max"], esp["porta"] + 4.0 * nv)
			"fonte":
				s["t"] = 99.0


func clique_refugio(p: Vector2) -> void:
	for i in 5:
		if Rect2(10 + i * 93, ALT - 96, 88, 88).has_point(p):
			if i < 4:
				esp["sel"] = REF_OBRAS[i]["id"]
			else:
				var c := custo_porta()
				if essencia >= c:
					essencia -= c
					esp["porta_nv"] += 1
					esp["porta_max"] *= 1.5
					esp["porta"] = esp["porta_max"]
					esp["quebrada"] = false
					som("fusao")
					aviso("Porta reforçada!", 2.0)
				else:
					aviso("Essência insuficiente")
			return
	for i in REF_SLOTS.size():
		if p.distance_to(REF_SLOTS[i] + Vector2(0, -8)) < 48:
			var s = esp["slots"][i]
			if s == null:
				var c := custo_ref(esp["sel"], 0)
				if essencia >= c:
					essencia -= c
					esp["slots"][i] = {"id": esp["sel"], "nv": 1, "t": 0.3}
					som("colocar")
				else:
					aviso("Essência insuficiente")
			elif int(s["nv"]) < NIVEL_MAX:
				var c := custo_ref(s["id"], int(s["nv"]))
				if essencia >= c:
					essencia -= c
					s["nv"] += 1
					som("fusao")
					aviso("%s nível %d" % [ITENS[s["id"]]["nome"], s["nv"]])
				else:
					aviso("Melhorar custa %d" % c)
			return


# ------------------------------------------------------------ fim, toque e desenho
func terminar_modo(venceu: bool) -> void:
	if esp["fim"] != "":
		return
	esp["fim"] = "venceu" if venceu else "perdeu"
	var id: String = esp["id"]
	var pontos: int = esp["pontos"]
	if id == "duelo":
		pontos = int(esp["onda"])
		var md0: Dictionary = prog.get("modos", {})
		if venceu:
			md0["duelo_vitorias"] = int(md0.get("duelo_vitorias", 0)) + 1
			enviar_recorde("duelo", 1)
		prog["modos"] = md0
		esp["premio"] = (8 if venceu else 3) + mundo_de(nv_esp()) / 3
		esp["pontos"] = pontos
		esp["recorde"] = false
		prog["fragmentos"] = int(prog["fragmentos"]) + int(esp["premio"])
		duelo["fase"] = "fim"
		som("nivel" if venceu else "dano")
		salvar()
		return
	if id == "colosso":
		pontos = int(esp["dano"])
		enviar_recorde("colosso", pontos)
		esp["golpes_ordem"] = 0
		if str(prog.get("ordem", "")) != "":
			esp["golpes_ordem"] = golpes_colosso(esp["dano"])
			enviar_online({"tipo": "ordem", "codigo": prog["ordem"], "golpes": esp["golpes_ordem"]})
	if venceu and id in ["horda", "cacada"]:
		pontos = 10
	var rec := rec_modo(id)
	esp["recorde"] = pontos > rec
	var md: Dictionary = prog.get("modos", {})
	md[id] = maxi(rec, pontos)
	prog["modos"] = md
	var premio := 0
	match id:
		"horda", "cacada":
			premio = pontos + (6 if venceu else 0)
		"colosso":
			premio = int(esp["dano"] / (14.0 * (1.0 + cresce_esp()) * mult_dano()) / 100.0) + (8 if esp.get("matou", false) else 0)
		"refugio":
			premio = int(esp["t"] / 20.0) + (6 if venceu else 0)
	premio = int(premio * (1.0 + mundo_de(nv_esp()) / 12.0) * (1.0 + 0.2 * (esp_nv() - 1)))
	if venceu and id in MODOS_COM_NIVEL and esp_nv() >= nivel_max_modo(id):
		# venceu no nível mais alto que tinha: abre o próximo
		var mn: Dictionary = prog.get("modo_nv", {}) if prog.get("modo_nv", {}) is Dictionary else {}
		mn[id] = esp_nv() + 1
		prog["modo_nv"] = mn
		modo_nivel[id] = esp_nv() + 1
		esp["abriu"] = true
	esp["premio"] = premio
	esp["pontos"] = pontos
	prog["fragmentos"] = int(prog["fragmentos"]) + premio
	contar_total("modos")
	som("nivel" if venceu else "dano")
	salvar()


func entrada_esp(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		var p: Vector2 = make_input_local(ev).position
		if ev.pressed:
			toque_esp(p)
		else:
			if int(esp.get("joy_dedo", -1)) == -1:
				esp["joy_ini"] = null
			esp["alvo"] = null
	elif ev is InputEventMouseMotion and (ev.button_mask & MOUSE_BUTTON_MASK_LEFT):
		var p: Vector2 = make_input_local(ev).position
		if esp.get("joy_ini") != null and int(esp.get("joy_dedo", -1)) == -1:
			esp["joy"] = p
		if esp.get("id", "") == "colosso":
			esp["alvo_x"] = p.x


const RAIO_JOY := 50.0


# Para onde o dedo empurra (0 a 1). Quando ele passa do raio, o controle vem junto: antes o meio ficava parado, e para virar para o
# outro lado o dedo tinha de voltar o caminho todo ("demora pra responder").
func rumo_do_dedo() -> Vector2:
	var d: Vector2 = esp["joy"] - esp["joy_ini"]
	if d.length() > RAIO_JOY:
		esp["joy_ini"] = esp["joy"] - d.normalized() * RAIO_JOY
	return (d / RAIO_JOY).limit_length(1.0)


func comecar_a_andar(p: Vector2) -> void:
	if livre_para_andar():
		esp["joy_ini"] = p
		esp["joy"] = p
		esp["joy_dedo"] = quem_toca


func toque_esp(p: Vector2) -> void:
	var b := botoes()
	if esp["fim"] != "":
		if float(esp.get("t_fim", 9.0)) < 0.7:
			return   # quem estava jogando ainda está com o dedo na tela: não sai nem recomeça sem ver o resultado
		if b["voltar"].has_point(p) and esp["id"] != "duelo":
			ir_para("modos")
			return
		if esp["id"] == "duelo":
			if b["denovo"].has_point(p):
				if ws != null:
					duelo["fase"] = "dois" if Array(duelo.get("nomes", [])).size() == 2 else "esperando"
				else:
					duelo = {}
				ir_para("duelo")
			elif b["mundos"].has_point(p):
				sair_duelo()
				ir_para("modos")
			return
		if b["denovo"].has_point(p):
			comecar_modo(esp["id"])
		elif b["mundos"].has_point(p):
			ir_para("modos")
		return
	if not escolha.is_empty():
		if escolha_t < ESPERA_ESCOLHA:
			return
		for i in escolha["opcoes"].size():
			if b["esc%d" % i].has_point(p):
				escolher(i)
				return
		return
	if Rect2(LARG - 54, 88, 42, 38).has_point(p):
		ligar_som(mudo)
		guardar_volumes()
		return
	if b["voltar"].has_point(p):
		if esp["id"] != "duelo":
			abrir_pausa()
			return
		if esp["id"] == "duelo":
			# sair no meio do duelo é desistir
			enviar_duelo({"t": "caiu", "tempo": esp["t"]})
			esp["motivo"] = "eu_caiu"
			terminar_modo(false)
			return
		# 15/11: sair no meio conta o que já fez (recorde e fragmentos), como no
		# Abismo; antes saía sem guardar nada
		terminar_modo(false)
		return
	match esp["id"]:
		"horda", "duelo":
			for g in GOLPES_HORDA:
				if botao_golpe(g).has_point(p):
					usar_golpe(g)
					return
			comecar_a_andar(p)
		"cacada":
			comecar_a_andar(p)
		"colosso":
			esp["alvo_x"] = p.x
		"refugio":
			clique_refugio(p)


func nome_modo(id: String) -> String:
	if id == "duelo":
		return "Duelo ao vivo"
	for m in lista_modos():
		if m["id"] == id:
			return m["nome"]
	return id


# De que lado vem o próximo bando: setas na beirada, no intervalo e no começo da onda.
func avisar_lados() -> void:
	if esp.get("lados", []).is_empty() or esp["fila"].is_empty():
		return
	var f := 0.55 + 0.45 * sin(tempo * 7.0)
	for l in esp["lados"]:
		var p: Vector2 = {"cima": Vector2(240, 158), "baixo": Vector2(240, ALT - 128), "esq": Vector2(26, CENTRO.y), "dir": Vector2(LARG - 26, CENTRO.y)}[l]
		var g: float = {"cima": PI / 2, "baixo": -PI / 2, "esq": 0.0, "dir": PI}[l]
		brilho_suave(p, 46, VERMELHO, 0.9 * f)
		icone_ui("seta", p + Vector2.from_angle(g) * 5.0 * f, 27, Color(1.0, 0.45, 0.35, 0.55 + 0.45 * f), g)


# Horda e Duelo: praça de pedra com runas em volta da torre (23/12; esculpida em 26/12). As runas
# acendem quando a torre apanha e ficam vermelhas quando ela está perto de cair.
func desenhar_arena() -> void:
	var c := CENTRO
	draw_texture_rect(sala_tex("horda"), Rect2(c - Vector2(280, 620), Vector2(560, 1240)), false)
	var fr := clampf(torre_hp / maxf(1.0, torre_max), 0, 1)
	var luz := ROXO.lerp(VERMELHO, clampf(1.2 - fr * 1.6, 0, 1))
	brilho_suave(c, 215, luz, 0.35 + 0.12 * sin(tempo * 2.0) + (0.5 if torre_flash > 0 else 0.0))
	for p in [Vector2(-196, -128), Vector2(196, -128), Vector2(-196, 150), Vector2(196, 150)]:
		tocha(c + p)


func desenhar_esp() -> void:
	var id: String = esp["id"]
	desenhar_fundo(0.32 if id in ["horda", "duelo"] else 0.62)
	match id:
		"horda", "duelo":
			desenhar_arena()
		"cacada":
			desenhar_sala()
		"refugio":
			desenhar_quarto()
		"colosso":
			# a cena foi desenhada para 820 de altura: nas telas compridas ela desce
			var dy := (ALT - ALT_BASE) * 0.62
			draw_rect(Rect2(TELA.position, Vector2(TELA.size.x, dy - TELA.position.y + 2)), Color8(8, 4, 16))
			base_tr = Transform2D(0.0, Vector2(0, dy))
			soltar_giro()
			desenhar_colosso()
	desenhar_efeitos_chao()
	var itens := []
	for m in monstros:
		itens.append([m["pos"].y, m])
	itens.append([k_vis.y, null])
	if id == "horda" or id == "duelo":
		itens.append([CENTRO.y + 8, "torre"])
	for c in esp.get("pilares", []):
		itens.append([c.y - 14, c])
	itens.sort_custom(func(a, b): return a[0] < b[0])
	for it in itens:
		if it[1] == null:
			desenhar_kravenox(k_vis)
		elif it[1] is String:
			desenhar_torre()
		elif it[1] is Vector2:
			sombra_chao(it[1], 32)
			peca("pilar_" + tema_sala(int(esp["sala"])), it[1], 112, Color.WHITE, 0.88)
		else:
			if it[1].get("caca", false):
				brilho_suave(it[1]["pos"] + Vector2(0, 8), 30, VERMELHO, 0.8)   # este vem atrás do Kravenox, e não da torre
			desenhar_monstro(it[1], k_vis)
	for t in tiros_m:
		# os tiros dos monstros: um caco de Essência com rastro (eram bolinhas)
		var dt_: Vector2 = t["v"].normalized()
		var lt := dt_.orthogonal() * 6.0
		draw_polygon(PackedVector2Array([t["p"] - lt, t["p"] + lt, t["p"] - dt_ * 34.0]), PackedColorArray([Color(0.72, 0.30, 1.0, 0.75), Color(0.72, 0.30, 1.0, 0.75), Color(0.45, 0.10, 0.9, 0.0)]))
		brilho_suave(t["p"], 22, Color8(210, 90, 255), 1.3)
		icone_ui("essencia", t["p"], 27, Color.WHITE, dt_.angle() + PI / 2)
	desenhar_efeitos()
	if id == "colosso":
		desenhar_colosso_frente()
		base_tr = Transform2D.IDENTITY
		soltar_giro()
	desenhar_topo_esp()
	if id == "refugio":
		desenhar_painel_refugio()
	if id == "duelo" and not duelo.get("op", {}).is_empty():
		var op: Dictionary = duelo["op"]
		var r := Rect2(16, 132, LARG - 32, 30)
		caixa(r, Color(0.08, 0.03, 0.05, 0.9), 8, 1, Color(VERMELHO, 0.7))
		var fr := clampf(float(op.get("torre", 0)) / 100.0, 0, 1)
		degrade(Rect2(r.position + Vector2(3, 3), Vector2((r.size.x - 6) * fr, r.size.y - 6)), Color8(150, 60, 70), Color8(80, 20, 30))
		escrever(tx("%s · torre %d%% · onda %d") % [nome_op(), int(op.get("torre", 0)), int(op.get("onda", 0))], r.get_center(), 14, BRANCO, true)
	if id == "horda" and esp["fim"] == "":
		avisar_lados()
		var sq := int(esp.get("seq", 0))
		if sq >= 6:
			var fq := clampf(sq / 60.0, 0, 1)
			escrever_dentro("×%d" % sq, k_vis + Vector2(0, -82), int(17 + 15 * fq), OURO.lerp(VERMELHO, fq), true, fonte_titulo)
	if (id == "horda" or id == "duelo") and esp["fim"] == "":
		for g in GOLPES_HORDA:
			var r := botao_golpe(g)
			var cd: float = esp["cd"][g]
			var pronto := cd <= 0
			var ap := apertado(r) and pronto
			if pronto:
				brilho_suave(r.get_center(), 80, OURO, 0.5 + 0.25 * sin(tempo * 5))
			placa9("cartao_ouro" if pronto else "cartao", r.grow(-2) if ap else r, 17, Color.WHITE if pronto else Color(0.7, 0.68, 0.75))
			if not pronto:
				draw_rect(Rect2(r.position + Vector2(5, r.size.y - 9), Vector2((r.size.x - 10) * (1.0 - cd / GOLPES_HORDA[g][1]), 4)), OURO)
			icone_ui("esmagamento" if g == "esmagar" else "espinhos", r.position + Vector2(37, r.size.y / 2), 48, Color.WHITE if pronto else Color(0.5, 0.48, 0.55))
			escrever_esq(encurtar(GOLPES_HORDA[g][0], fonte_titulo, 15, r.size.x - 74), r.position + Vector2(68, 36), 15, BRANCO if pronto else CINZA, fonte_titulo)
			escrever_esq("pronto!" if pronto else "%.0f s" % ceilf(cd), r.position + Vector2(69, 58), 15, Color8(255, 220, 130) if pronto else CINZA)
		if esp["t"] < 7:
			faixa_dica("Toque e arraste em qualquer lugar para andar", ALT - 118)
	if id in ["cacada", "horda"] and esp["fim"] == "" and esp.get("joy_ini") != null:
		var c: Vector2 = esp["joy_ini"]
		draw_arc(c, 50, 0, TAU, 32, Color(OURO, 0.5), 3, true)
		draw_circle(c + (esp["joy"] - c).limit_length(50), 18, Color(OURO, 0.6))
	desenhar_aviso()
	if not escolha.is_empty():
		desenhar_escolha()
	if esp["fim"] != "":
		desenhar_fim_esp()
	desenhar_pausa()
	desenhar_cortinas()
	transicao()


func desenhar_topo_esp() -> void:
	sombra_do_topo(170)
	botao_voltar(botoes()["voltar"])
	var id: String = esp["id"]
	var dir := ""
	match id:
		"horda":
			dir = tx("ONDA %d") % maxi(1, int(esp["onda"])) + "/10"
		"duelo":
			dir = "ONDA %d" % maxi(1, int(esp["onda"]))
		"cacada":
			dir = tx("SALA %d") % int(esp["sala"]) + "/10"
		"colosso":
			var r := maxi(0, int(90.0 - esp["t"]))
			dir = "%d:%02d" % [r / 60, r % 60]
		"refugio":
			var r := maxi(0, int(150.0 - esp["t"]))
			dir = tx("AMANHECER") + " %d:%02d" % [r / 60, r % 60]
	var w := fonte_titulo.get_string_size(tx(dir), HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
	escrever_esq(dir, Vector2(LARG - 14 - w, 32), 15, BRANCO, fonte_titulo)
	var titulo := tx(nome_modo(id)).to_upper()
	if id != "duelo":
		# recorde ao vivo: sobe na hora em que passa o anterior
		titulo += " · " + tx("REC.") + " " + formato_rec_esp(id, maxi(rec_modo(id), pontos_esp_ao_vivo()))
	escrever_esq(encurtar(titulo, fonte_titulo, 14, LARG - 84 - w), Vector2(60, 32), 14, Color8(250, 214, 140), fonte_titulo)
	# progresso do modo: uma linha com as etapas
	var etapas := 0
	var feitas := 0.0
	match id:
		"horda":
			etapas = 10
			feitas = float(esp["onda"]) - 1.0
		"cacada":
			etapas = 10
			feitas = float(esp["sala"]) - 1.0
		"refugio":
			feitas = float(esp["t"]) / 150.0
		"colosso":
			feitas = float(esp["t"]) / 90.0
	if etapas > 0:
		for k in etapas:
			var px := 74.0 + k * (LARG - 148.0) / (etapas - 1)
			if k < etapas - 1:
				draw_line(Vector2(px, 60), Vector2(px + (LARG - 148.0) / (etapas - 1), 60), VERMELHO if k < feitas - 0.5 else Color8(60, 50, 66), 3)
			var agora_e := k == int(feitas)
			if agora_e:
				brilho_suave(Vector2(px, 60), 18, VERMELHO, 1.5)
			medalha(Vector2(px, 60), 19.0 if agora_e else 14.0, "medalha_atual" if agora_e else ("medalha_feito" if k < feitas else "medalha_trancado"))
			if k == 4 or k == 9:
				icone_ui("caveira", Vector2(px, 60), 12)
	elif id != "duelo":
		barra_cheia(Rect2(74, 53, LARG - 148, 14), feitas, Color8(255, 214, 130), Color8(170, 90, 40))
	# caixa da esquerda: o que importa em cada modo
	placa9("barra", Rect2(12, 87, 126, 40), 10)
	match id:
		"refugio":
			icone_ui("essencia", Vector2(35, 106), 32)
			escrever_esq(str(essencia), Vector2(54, 115), 23, BRANCO)
		"horda", "duelo":
			icone_ui("torre", Vector2(35, 106), 31)
			escrever_esq("%d%%" % int(100 * torre_hp / maxf(1.0, torre_max)), Vector2(56, 114), 20, Color8(214, 190, 255))
		"colosso":
			icone_ui("espada", Vector2(35, 106), 30)
			escrever_esq("×%s" % String.num(1.0 + esp["t"] / 15.0, 1).replace(".", "," if idioma == "pt" else "."), Vector2(56, 114), 20, OURO)
		"cacada":
			icone_ui("grimorio", Vector2(35, 106), 29)
			escrever_esq(str(esp["habs"].size()), Vector2(58, 114), 21, Color8(214, 190, 255))
	barra_vida(Rect2(144, 87, LARG - 144 - 60, 40))
	var bs: Rect2 = Rect2(LARG - 54, 88, 42, 38)
	botao(bs, "", OURO)
	icone_ui("mudo" if mudo else "som", bs.get_center(), 24)
	if id == "colosso":
		barra_chefe(Rect2(44, 134, LARG - 60, 24), esp["boss"], "Gigante do Vazio")


func desenhar_sala() -> void:
	# a sala inteira é uma imagem de 480 x 880, feita para a tela mais comprida. Nas curtas saem fiadas inteiras do meio, e a emenda cai numa junta do chão
	var t := sala_tex(tema_sala(int(esp["sala"])))
	var e := t.get_width() / 480.0
	var tira := 780.0 - SALA.size.y
	var y0 := SALA.position.y - 60.0
	draw_texture_rect_region(t, Rect2(0, y0, 480, 390), Rect2(0, 0, 480 * e, 390 * e))
	draw_texture_rect_region(t, Rect2(0, y0 + 390, 480, 490 - tira), Rect2(0, (390 + tira) * e, 480 * e, (490 - tira) * e))
	for x in [98.0, 382.0]:
		var f := 1.0 + 0.10 * sin(tempo * 11 + x) + 0.06 * sin(tempo * 23 + x)
		icone_ui("tocha", Vector2(x, SALA.position.y - 14), 40)
		brilho_suave(Vector2(x, SALA.position.y - 26), 96 * f, Color8(255, 140, 50), 0.7)
	for i in esp.get("estacas", []).size():
		var fs := fase_estaca(i)
		var ce: Vector2 = esp["estacas"][i]
		if fs > 1.7 and fs < 2.15:
			ce += Vector2(sin(tempo * 60.0) * 1.2, 0)
			brilho_suave(ce, 52, VERMELHO, 1.4)
		peca("estacas1" if fs >= 2.15 else "estacas0", ce, 66)
	avisar_botes()
	var c := Vector2(240, SALA.position.y + 8)
	var aberta: bool = esp.get("porta", false)
	peca("portao1" if aberta else "portao0", c, 142, Color.WHITE, 0.90)
	if aberta:
		brilho_suave(c + Vector2(0, -26), 96, OURO, 1.2 + 0.3 * sin(tempo * 5))
		icone_ui("seta", c + Vector2(0, 40 + sin(tempo * 6) * 4), 30, Color.WHITE, -PI / 2)
	if esp["fim"] == "" and escolha.is_empty() and int(esp["sala"]) == 1 and esp["t"] < 6:
		faixa_dica("Arraste o dedo para andar · parado, ele ataca", SALA.end.y - 142)
	elif esp["fim"] == "" and escolha.is_empty() and int(esp["sala"]) == 2 and float(esp.get("t_sala", 0.0)) < 5.0:
		faixa_dica("Brilhou em vermelho? Ele vai saltar: saia da frente!", SALA.end.y - 142)
	elif esp["fim"] == "" and escolha.is_empty() and int(esp["sala"]) == 3 and float(esp.get("t_sala", 0.0)) < 5.0:
		faixa_dica("As estacas ferem os monstros também", SALA.end.y - 142)


func tocha(p: Vector2) -> void:
	var f := 1.0 + 0.10 * sin(tempo * 11 + p.x) + 0.06 * sin(tempo * 23 + p.x)
	brilho_suave(p + Vector2(0, -6), 86 * f, Color8(255, 140, 50), 0.75)
	icone_ui("tocha", p, 38)
	brilho_suave(p + Vector2(0, -11), 15 * f, Color8(255, 220, 130), 1.4)


func faixa_dica(t: String, y: float) -> void:
	var tam := 15
	var tt := tx(t)
	while tam > 10 and fonte.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > LARG - 50:
		tam -= 1
	var w := fonte.get_string_size(tt, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	placa9("barra", Rect2(LARG / 2 - w / 2 - 16, y - 16, w + 32, 32), 10, Color(1, 1, 1, 0.9))
	escrever(t, Vector2(LARG / 2, y - 1), tam, Color8(240, 232, 220), false)


func desenhar_quarto() -> void:
	var q := QUARTO
	var dia := clampf((float(esp["t"]) - 95.0) / 55.0, 0, 1)   # a noite clareia até o amanhecer
	draw_texture_rect(sala_tex("clareira"), Rect2(-29, q.position.y - 530, 538, 1210), false, Color(0.72, 0.80, 1.05).lerp(Color(1.75, 1.28, 0.98), dia))
	if dia > 0:
		degrade(Rect2(TELA.position.x, TELA.position.y, TELA.size.x, q.position.y - TELA.position.y), Color(1.0, 0.66, 0.34, 0.62 * dia), Color(1.0, 0.5, 0.3, 0.05 * dia))
	draw_texture_rect(sala_tex("quarto"), Rect2(0, q.position.y - 74, 480, 460), false)
	brilho_suave(q.get_center(), 250, Color8(255, 150, 70), 0.28 + 0.04 * sin(tempo * 7))
	for x in [q.position.x + 62, q.end.x - 62]:
		var f := 1.0 + 0.10 * sin(tempo * 11 + x) + 0.06 * sin(tempo * 23 + x)
		icone_ui("tocha", Vector2(x, q.position.y - 14), 38)
		brilho_suave(Vector2(x, q.position.y - 25), 84 * f, Color8(255, 140, 50), 0.7)
	var fr := clampf(esp["porta"] / esp["porta_max"], 0, 1)
	var treme := Vector2(randf_range(-2, 2), randf_range(-1, 2)) if torre_flash > 0 else Vector2.ZERO
	if esp["quebrada"]:
		peca("porta2", PORTA_C + Vector2(0, 2), 126, Color.WHITE)
	else:
		peca("porta1" if fr < 0.5 else "porta0", PORTA_C + Vector2(0, -16) + treme, 126, Color.WHITE if torre_flash <= 0 else Color(1.0, 0.5, 0.42))
	barra_cheia(Rect2(PORTA_C.x - 48, q.position.y - 72, 96, 14), fr, Color8(255, 196, 110), Color8(150, 80, 30))
	escrever("Nv %d" % int(esp["porta_nv"]), Vector2(PORTA_C.x, q.position.y - 83), 13, Color8(255, 220, 160))
	for i in REF_SLOTS.size():
		var c: Vector2 = REF_SLOTS[i]
		var s = esp["slots"][i]
		sombra_chao(c + Vector2(0, 12), 46)
		if s == null:
			var pode := essencia >= custo_ref(esp["sel"], 0)
			peca("pedestal", c + Vector2(0, 6), 92, Color(0.74, 0.70, 0.72))
			if pode:
				brilho_suave(c, 46, OURO, 0.5 + 0.35 * sin(tempo * 4))
			icone_ui(esp["sel"], c + Vector2(0, -6), 36, Color(1, 1, 1, 0.26 + (0.14 * sin(tempo * 4) if pode else 0.0)))
			escrever("+", c + Vector2(0, -6), 25, Color(OURO, 0.95 if pode else 0.35), true)
		else:
			var it_cor: Color = ITENS[s["id"]]["cor"]
			peca("pedestal", c + Vector2(0, 6), 92, Color(0.86, 0.81, 0.82))
			brilho_suave(c + Vector2(0, -4), 52, it_cor, 0.8)
			icone(s["id"], c + Vector2(0, -16 + sin(tempo * 2.2 + i) * 2.5), 0.80)
			for k in int(s["nv"]):
				var pp: Vector2 = c + Vector2((k - (int(s["nv"]) - 1) / 2.0) * 12, 26)
				draw_colored_polygon(PackedVector2Array([pp + Vector2(0, -6), pp + Vector2(5.4, 0), pp + Vector2(0, 6), pp + Vector2(-5.4, 0)]), TINTA)
				draw_colored_polygon(PackedVector2Array([pp + Vector2(0, -4.4), pp + Vector2(3.8, 0), pp + Vector2(0, 4.4), pp + Vector2(-3.8, 0)]), OURO)


func desenhar_painel_refugio() -> void:
	draw_rect(Rect2(0, ALT - 90, LARG, TELA.end.y - ALT + 91), Color8(9, 5, 13))
	placa9("painel", Rect2(0, ALT - 104, LARG, 104), 20)
	for i in 5:
		var r := Rect2(10 + i * 93, ALT - 96, 88, 88)
		var c := r.position + Vector2(r.size.x / 2, 30)
		var custo := custo_porta() if i == 4 else int(REF_OBRAS[i]["custo"])
		var pode := essencia >= custo
		var sel: bool = i < 4 and esp["sel"] == REF_OBRAS[i]["id"]
		placa9("cartao_ouro" if sel else "cartao", r, 15, Color.WHITE if pode or sel else Color(0.65, 0.62, 0.7))
		if i < 4:
			icone(REF_OBRAS[i]["id"], c, 0.62)
			escrever_caber(REF_OBRAS[i]["nome"], r.position + Vector2(r.size.x / 2, 56), 13, BRANCO, 78)
		else:
			peca("porta0", c, 56)
			escrever_caber("Reforçar", r.position + Vector2(r.size.x / 2, 56), 13, BRANCO, 78)
		icone_ui("essencia", r.position + Vector2(29, 73), 18)
		escrever_esq(str(custo), r.position + Vector2(40, 79), 16, BRANCO if pode else Color8(255, 110, 100))
	if esp["t"] < 9 and esp["fim"] == "":
		faixa_dica("Escolha a obra embaixo e toque numa base do quarto", QUARTO.end.y + 34)
		faixa_dica("Tocar numa obra pronta melhora ela", QUARTO.end.y + 70)


# ------------------------------------------------------------ Colosso: visual (20/11)
# Refeito: o Rone achou o Colosso "pior que jogo de Atari". Agora tem céu de
# tempestade, lua, ruínas, brasas, névoa, chão de pedra, o gigante nas cores
# da arte com olhos e núcleo acesos (racha conforme perde vida), punho que
# desce, meteoros, raio do céu e onda de fogo com o ponto seguro marcado.
# 23/12: o gigante e o punho foram esculpidos em 3D (ferramentas/esculpir/gigante.py),
# como no capítulo 17: uma montanha de armadura, de olhos dourados.
const COL_BASE := Vector2(240, 640)
const COL_ALT := 484.0
const COL_NUCLEO := 0.468   # altura do buraco do núcleo na arte


func pos_gigante() -> Vector2:
	var t: float = esp.get("t", 0.0)
	var balanco := Vector2(sin(t * 0.7) * 10, sin(t * 1.6) * 4)
	var boss: Dictionary = esp["boss"]
	if boss["flash"] > 0:
		balanco += Vector2(sin(tempo * 97.0) * 4, cos(tempo * 83.0) * 2)   # treme ao levar golpe (igual em tudo que usa a posição)
	return COL_BASE + balanco


func pos_nucleo() -> Vector2:
	return pos_gigante() + Vector2(0, -COL_ALT * COL_NUCLEO)


func fx_colosso(p: Vector2, v: Vector2, vida: float, cor: Color, tam: float, gravidade: float) -> void:
	if esp["fx"].size() < 220:
		esp["fx"].append({"p": p, "v": v, "vida": vida, "max": vida, "cor": cor, "tam": tam, "g": gravidade})


func impacto_colosso(a: Dictionary) -> void:
	match a["tipo"]:
		"circ":
			esmagar_chao(Vector2(a["x"], 664), a["r"] * 1.1)
			for _i in 26:
				var ang := randf_range(PI, TAU)
				fx_colosso(Vector2(a["x"], 660), Vector2(cos(ang) * randf_range(60, 260), sin(ang) * randf_range(80, 320)),
					randf_range(0.4, 0.9), Color8(120, 100, 130) if randf() < 0.6 else Color8(255, 140, 80), randf_range(2, 5), 700.0)
		"col":
			for _i in 22:
				fx_colosso(Vector2(a["x"] + randf_range(-a["w"] / 2, a["w"] / 2), 660), Vector2(randf_range(-80, 80), randf_range(-380, -120)),
					randf_range(0.3, 0.7), Color8(220, 180, 255), randf_range(1.5, 3.5), 500.0)
		"lin":
			for _i in 30:
				var x := randf_range(0, LARG)
				if absf(x - a["x"]) > a["w"] / 2:
					fx_colosso(Vector2(x, 660), Vector2(randf_range(-30, 30), randf_range(-260, -90)), randf_range(0.4, 0.8), Color8(255, 110, 200), randf_range(2, 4), 200.0)


func animar_colosso(dt: float) -> void:
	var boss: Dictionary = esp["boss"]
	boss["hp_vis"] = maxf(boss["hp"], move_toward(float(boss.get("hp_vis", boss["hp"])), boss["hp"], boss["hp_max"] * 0.35 * dt))
	for f in esp["fx"]:
		f["vida"] -= dt
		f["v"].y += f["g"] * dt
		f["p"] += f["v"] * dt
	esp["fx"] = esp["fx"].filter(func(f): return f["vida"] > 0)
	for r in esp["raios"]:
		r["vida"] -= dt
	esp["raios"] = esp["raios"].filter(func(r): return r["vida"] > 0)
	for b in esp["brasas"]:
		b["p"].y -= b["v"] * dt
		b["p"].x += sin(esp["t"] * 1.3 + b["f"]) * 12 * dt
		if b["p"].y < 150:
			b["p"] = Vector2(randf_range(0, LARG), randf_range(660, 720))
	esp["relampago"] = maxf(0.0, esp["relampago"] - dt)
	esp["t_relampago"] -= dt
	if esp["t_relampago"] <= 0:
		esp["t_relampago"] = randf_range(3.5, 7.0)
		esp["relampago"] = 0.35
		esp["raio_ceu"] = Vector2(randf_range(40, LARG - 40), 0)


func raio_zigue(a: Vector2, b: Vector2, partes: int, amp: float, semente: int) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = semente
	var pts := PackedVector2Array([a])
	var n := (b - a).orthogonal().normalized()
	for k in range(1, partes):
		pts.append(a.lerp(b, float(k) / partes) + n * rng.randf_range(-amp, amp))
	pts.append(b)
	return pts


# Um desenho visto de cima, deitado no chão e girando.
func decalque(nome: String, c: Vector2, raio: float, giro: float, mod := Color.WHITE, chato := 0.34) -> void:
	draw_set_transform_matrix(base_tr * Transform2D(Vector2(cos(giro), sin(giro) * chato), Vector2(-sin(giro), cos(giro) * chato), c))
	draw_texture_rect(sala_tex(nome), Rect2(-raio, -raio, raio * 2, raio * 2), false, mod)
	soltar_giro()


func anel_no_chao(c: Vector2, raio: float, cor: Color, grosso: float) -> void:
	girar(c, 0.0, Vector2(1, 0.34))
	draw_arc(Vector2.ZERO, raio, 0, TAU, 44, cor, grosso, true)
	soltar_giro()


func desenhar_colosso() -> void:
	var boss: Dictionary = esp["boss"]
	var t: float = esp["t"]
	var vida := clampf(boss["hp"] / boss["hp_max"], 0, 1)
	var furia := vida < 0.33
	# céu de tempestade (a faixa de cima, nas telas compridas, é a mesma imagem espelhada)
	var cor_ceu := Color(1.18, 0.86, 0.84) if furia else Color.WHITE
	var ce := sala_tex("ceu")
	draw_texture_rect(ce, Rect2(-60, 0, 600, 780), false, cor_ceu)
	draw_set_transform_matrix(base_tr * Transform2D(Vector2(1, 0), Vector2(0, -1), Vector2.ZERO))
	draw_texture_rect_region(ce, Rect2(-60, 0, 600, 200), Rect2(0, 0, ce.get_width(), ce.get_width() / 3.0), cor_ceu)
	soltar_giro()
	brilho_suave(Vector2(352, 222), 150, Color8(200, 160, 255), 0.25 + 0.06 * sin(tempo * 0.8))
	# relâmpago no fundo
	if esp.get("relampago", 0.0) > 0:
		var ra: Vector2 = esp.get("raio_ceu", Vector2(100, 0))
		var al: float = esp["relampago"] / 0.35
		draw_rect(Rect2(0, 0, LARG, 600), Color(0.8, 0.7, 1.0, 0.12 * al))
		var zz := raio_zigue(ra, ra + Vector2(randf_range(-60, 60), 420), 9, 26, int(ra.x))
		draw_polyline(zz, Color(0.75, 0.6, 1, 0.35 * al), 6, true)
		draw_polyline(zz, Color(1, 1, 1, 0.8 * al), 1.6, true)
	# o gigante
	var g := pos_gigante()
	brilho_suave(g + Vector2(0, -COL_ALT * 0.55), 300, Color8(255, 40, 70) if furia else Color8(140, 70, 255), 0.55 + 0.15 * sin(tempo * 2))
	contorno("gigante", g, COL_ALT, false, Color(Color8(255, 70, 90) if furia else Color8(190, 130, 255), 0.6))
	desenhar_arte("gigante", g, COL_ALT, false, Color(1.0, 0.86, 0.90) if furia else Color.WHITE)
	if boss["flash"] > 0:
		desenhar_arte("gigante", g, COL_ALT, false, Color(1, 0.9, 1, 0.14), true)
	var w := COL_ALT * 955.0 / 900.0
	# a parte de baixo da arte (névoa clara) some numa bruma escura
	var cor_bruma := Color8(72, 18, 48) if not furia else Color8(100, 20, 34)
	var rb := Rect2(-20, 486, LARG + 40, 116)
	degrade(rb, Color(cor_bruma, 0.0), cor_bruma)
	for k in 5:
		brilho_suave(Vector2(g.x - w * 0.4 + k * w * 0.2, 590 + sin(tempo + k) * 6), 90, Color(cor_bruma).darkened(0.2), 1.0)
	# rachaduras que acendem conforme ele perde vida
	var nucleo := pos_nucleo()
	var cor_racha := Color8(255, 90, 120) if furia else Color8(200, 140, 255)
	if vida < 0.7:
		for rr in [[Vector2(-28, -28), Vector2(-56, -58), Vector2(-94, -66)], [Vector2(30, -26), Vector2(62, -54), Vector2(72, -98)], [Vector2(-4, 40), Vector2(-18, 74), Vector2(-8, 112)]]:
			var pts := PackedVector2Array()
			for v in rr:
				pts.append(nucleo + v)
			draw_polyline(pts, Color(cor_racha, 0.35), 6, true)
			draw_polyline(pts, Color(1, 0.9, 1, 0.9), 1.5, true)
	if vida < 0.35:
		for rr in [[Vector2(-40, 18), Vector2(-84, 48), Vector2(-92, 100)], [Vector2(40, 14), Vector2(88, 40), Vector2(84, 92)], [Vector2(-14, -40), Vector2(-24, -82), Vector2(-60, -118)]]:
			var pts2 := PackedVector2Array()
			for v in rr:
				pts2.append(nucleo + v)
			draw_polyline(pts2, Color(cor_racha, 0.35), 6, true)
			draw_polyline(pts2, Color(1, 0.9, 1, 0.9), 1.5, true)
	# olhos: dourados na arte; na fúria ficam vermelhos
	var cor_olho := Color8(255, 60, 60) if furia else Color8(255, 190, 90)
	for ox in [-0.053 * w, 0.053 * w]:
		var po := Vector2(g.x + ox, g.y - COL_ALT * 0.776)
		brilho_suave(po, 34, cor_olho, 1.0 + 0.25 * sin(tempo * 3))
		if furia:
			brilho_suave(po, 15, cor_olho, 1.6)
	# núcleo: fica vermelho quando um ataque está carregando
	var carregando := false
	for a in esp["ataques"]:
		if a["t"] > 0 and a["t"] < 0.5:
			carregando = true
	var cor_n := Color8(255, 60, 80) if carregando or furia else Color8(190, 120, 255)
	var pulso := 1.0 + 0.15 * sin(tempo * 6)
	brilho_suave(nucleo, 92 * pulso, cor_n, 1.0)
	draw_circle(nucleo, 27, Color(cor_n.darkened(0.6), 0.85))
	draw_circle(nucleo, 19 * pulso, Color(cor_n, 0.65))
	draw_circle(nucleo, 12 * pulso, Color(cor_n.lightened(0.45), 0.85))
	draw_circle(nucleo, 6.5, Color(1, 1, 1, 0.95))
	for k in 3:
		var gi := tempo * (2.4 - k * 0.6) * (-1 if k == 1 else 1) + k * 2.1
		draw_arc(nucleo, 18.0 + k * 4.0, gi, gi + 1.8, 14, Color(cor_n.lightened(0.4), 0.8), 2.2, true)
	for k in 6:
		var an := tempo * 1.5 + k * TAU / 6
		draw_line(nucleo + Vector2.from_angle(an) * 34, nucleo + Vector2.from_angle(an) * (44 + 6 * sin(tempo * 8 + k)), Color(cor_n, 0.55), 2, true)
	# névoa onde ele pisa
	for k in 7:
		var fx := fmod(k * 83.0 + t * (8 + k * 2), LARG + 160) - 80
		brilho_suave(Vector2(fx, 586 + (k % 3) * 8), 120, Color8(70, 40, 90), 0.75)
	# o campo de pedra, em perspectiva baixa
	draw_rect(Rect2(TELA.position.x, 606, TELA.size.x, maxf(460.0, TELA.end.y - 600.0)), Color8(16, 9, 22))
	draw_texture_rect(sala_tex("campo"), Rect2(-60, 598, 600, 440), false, Color(1.15, 0.90, 0.92) if furia else Color.WHITE)
	degrade(Rect2(TELA.position.x, 860, TELA.size.x, 200), Color(0.03, 0.015, 0.05, 0.0), Color(0.03, 0.015, 0.05, 0.92))
	# avisos dos ataques no chão
	for a in esp["ataques"]:
		var f: float = clampf(1.0 - a["t"] / a["max"], 0, 1)
		if a["t"] <= 0:
			continue
		var pisca := 0.5 + 0.5 * sin(tempo * (10 + 20 * f))
		var c := Vector2(a["x"], 664)
		match a["tipo"]:
			"circ":
				brilho_suave(c, a["r"] * 1.1, Color8(255, 60, 30), 0.7 * f)
				decalque("impacto_a", c, a["r"] * 1.06, 0.4 * f, Color(1, 1, 1, 0.45 + 0.55 * f))
				anel_no_chao(c, a["r"] * (1.45 - 0.45 * f), Color(1, 0.8, 0.5, 0.25 + 0.65 * f), 3.0)
			"col":
				brilho_suave(c, a["w"] * 0.8, Color8(170, 80, 255), 0.9 * f)
				decalque("impacto_a", c, a["w"] * 0.56, -0.5 * f, Color(0.62, 0.42, 1.9, 0.45 + 0.55 * f))
				var wc: float = a["w"]
				degrade(Rect2(a["x"] - wc / 2, 120, wc, 544), Color(0.45, 0.10, 0.85, 0.02), Color(0.62, 0.22, 1.0, 0.12 + 0.34 * f))
				var fc := sala_tex("feixe")
				var hc := wc * 2.25
				for q in 3:
					draw_texture_rect(fc, Rect2(a["x"] - wc / 2, 664.0 - hc * (q + 1) + fposmod(tempo * 240.0, 12.0), wc, hc), false, Color(0.9, 0.7, 1.3, (0.05 + 0.26 * f * f) * (0.65 + 0.35 * pisca)))
				for xx in [a["x"] - a["w"] / 2, a["x"] + a["w"] / 2]:
					degrade(Rect2(xx - 1.5, 150, 3, 514), Color(0.8, 0.5, 1, 0.0), Color(0.9, 0.6, 1, (0.35 + 0.55 * f) * (0.6 + 0.4 * pisca)))
				for k in 5:
					var yy := 664.0 - fposmod(tempo * 260 + k * 103, 514.0)
					brilho_suave(Vector2(a["x"] + sin(k * 2.4 + tempo * 3) * a["w"] * 0.34, yy), 16, Color8(210, 150, 255), 1.2 * f)
			"lin":
				for k in 11:
					var xr := -16.0 + k * 51.0
					if absf(xr - a["x"]) < a["w"] / 2 + 12:
						continue
					decalque("impacto_a", Vector2(xr, 664 + (k % 2) * 16), 34, k * 1.3, Color(1.2, 0.5, 1.0, 0.35 + 0.65 * f))
				brilho_suave(c, a["w"] * 0.72, Color8(80, 255, 180), 0.6 + 0.3 * pisca)
				decalque("impacto_b", c, a["w"] * 0.56, tempo * 0.9, Color(1, 1, 1, 0.70 + 0.30 * pisca))
				escrever("AQUI!", c + Vector2(0, -104 - 5 * pisca), 19, Color8(150, 255, 200), true, fonte_titulo)
	if t < 6:
		faixa_dica("Arraste para os lados para desviar dos ataques", 760)


# o que fica na frente do Kravenox: punho, meteoros, raio do céu, onda de fogo,
# o raio do Kravenox, faíscas e brasas
func desenhar_colosso_frente() -> void:
	for a in esp["ataques"]:
		var f: float = clampf(1.0 - a["t"] / a["max"], 0, 1)
		var depois := clampf(-a["t"] / 0.35, 0, 1)   # 0 = acabou de bater, 1 = sumiu
		match a["tipo"]:
			"circ":
				if a.get("fonte", "") == "punho":
					if a["t"] > 0 and f > 0.55:
						var y := lerpf(150, 640, pow((f - 0.55) / 0.45, 2.2))
						desenhar_punho(Vector2(a["x"], y), 1.0)
					elif a["t"] <= 0 and depois < 0.6:
						desenhar_punho(Vector2(a["x"], 640 - depois * 20), 1.0 - depois)
				elif a["t"] > 0 and f > 0.3:
					var ff := (f - 0.3) / 0.7
					var mp := Vector2(a["x"] - 120 * (1 - ff), lerpf(-40, 650, ff))
					brilho_suave(mp, 70, Color8(255, 130, 60), 1.0)
					girar(mp, 0.35)
					draw_texture_rect(sala_tex("meteoro"), Rect2(-0.645 * 150, -0.808 * 150, 150, 150), false)
					soltar_giro()
				if a["t"] <= 0:
					anel_no_chao(Vector2(a["x"], 664), a["r"] * (0.6 + depois * 1.3), Color(1, 0.85, 0.7, 1.0 - depois), 9 * (1 - depois) + 1)
					brilho_suave(Vector2(a["x"], 650), a["r"] * 1.5, Color8(255, 150, 80), 1.6 * (1 - depois))
			"col":
				if a["t"] <= 0:
					var wv: float = a["w"] * (1.0 - depois * 0.7)
					brilho_suave(Vector2(a["x"], 450), wv * 2.2, Color8(190, 110, 255), 1.4 * (1 - depois))
					var ff := sala_tex("feixe")
					var hv := wv * 2.25
					var yv := 676.0 - hv + fposmod(tempo * 900.0, hv)
					while yv > -240.0:
						var corta := clampf((yv + hv - 676.0) / hv, 0.0, 1.0)   # a ponta não passa do chão
						draw_texture_rect_region(ff, Rect2(a["x"] - wv / 2, yv, wv, hv * (1.0 - corta)), Rect2(0, 0, ff.get_width(), ff.get_height() * (1.0 - corta)), Color(1.2, 1.1, 1.3, 1.0 - depois))
						yv -= hv
					draw_rect(Rect2(a["x"] - wv / 8, -200, wv / 4, 870), Color(1, 1, 1, 0.75 * (1 - depois)))
					brilho_suave(Vector2(a["x"], 664), wv * 1.6, Color8(220, 170, 255), 1.8 * (1 - depois))
			"lin":
				if a["t"] <= 0:
					var sobe := clampf(depois * 5.0, 0, 1) * (1.0 - clampf((depois - 0.6) / 0.4, 0, 1) * 0.5)
					for k in 12:
						var xx := -14.0 + k * 46.0
						if absf(xx - a["x"]) < a["w"] / 2 + 4:
							continue
						var hh := (92.0 + 26.0 * sin(k * 2.7)) * sobe
						if hh > 6.0:
							draw_texture_rect(sala_tex("cristais"), Rect2(xx - 42, 690 + (k % 2) * 10 - hh * 0.96, 84, hh), false, Color(1, 1, 1, 1.0 - clampf((depois - 0.55) / 0.45, 0, 1)))
	# raio do Kravenox no núcleo
	for r in esp["raios"]:
		var al: float = r["vida"] / 0.18
		var zz := raio_zigue(r["a"], r["b"], 8, 16, int(tempo * 30) + int(r["b"].x))
		var cor := OURO if r["crit"] else Color8(200, 150, 255)
		draw_polyline(zz, Color(cor, 0.35 * al), 9, true)
		draw_polyline(zz, Color(1, 1, 1, al), 2.2, true)
		brilho_suave(r["b"], 46, cor, 1.3 * al)
		draw_circle(r["b"], 7 * al, Color(1, 1, 1, al))
	# faíscas e pedaços
	for f in esp["fx"]:
		var a2: float = f["vida"] / f["max"]
		draw_circle(f["p"], f["tam"] * (0.5 + 0.5 * a2), Color(f["cor"], a2))
	# brasas subindo
	for b in esp["brasas"]:
		var c := Color8(255, 150, 90) if int(b["f"] * 10) % 3 == 0 else Color8(200, 120, 255)
		draw_circle(b["p"], b["tam"], Color(c, 0.35 + 0.35 * sin(tempo * 3 + b["f"])))


func desenhar_punho(c: Vector2, alfa: float) -> void:
	brilho_suave(c + Vector2(0, -40), 120, Color8(150, 80, 255), 0.8 * alfa)
	contorno("punho", c + Vector2(0, 14), 240, false, Color(Color8(190, 130, 255), 0.45 * alfa))
	desenhar_arte("punho", c + Vector2(0, 14), 240, false, Color(1, 1, 1, alfa))


func desenhar_fim_esp() -> void:
	draw_rect(TELA, Color(0.02, 0.01, 0.03, 0.80))
	var venceu: bool = esp["fim"] == "venceu"
	var id: String = esp["id"]
	var bom: bool = venceu or esp.get("recorde", false)
	var base := Vector2(LARG / 2, ALT / 2 - 118)
	if bom:
		for k in 12:
			var a := tempo * 0.35 + k * TAU / 12
			var c0 := base + Vector2(0, -78)
			draw_polygon(PackedVector2Array([c0, c0 + Vector2.from_angle(a - 0.11) * 330, c0 + Vector2.from_angle(a + 0.11) * 330]), PackedColorArray([Color(OURO, 0.30), Color(OURO, 0), Color(OURO, 0)]))
	brilho_suave(base + Vector2(0, -70), 130, OURO if bom else VERMELHO, 0.8)
	desenhar_kx(base, 150, Color.WHITE if bom else Color(0.45, 0.4, 0.5))
	var titulo := "NOVO RECORDE!" if esp.get("recorde", false) and not venceu else ("VITÓRIA!" if venceu else "FIM")
	if id == "duelo":
		titulo = "VOCÊ VENCEU!" if venceu else "VOCÊ PERDEU"
	var pn := Rect2(24, ALT / 2 - 112, LARG - 48, 188)
	placa9("painel", pn, 24)
	placa9("fita", Rect2(34, pn.position.y - 25, LARG - 68, 54), 18)
	letreiro(titulo, Vector2(LARG / 2, pn.position.y + 1), 26, 350, Color8(255, 240, 205) if bom else Color8(255, 190, 180), Color8(222, 150, 60) if bom else Color8(170, 30, 36))
	var t2 := ""
	if id == "duelo":
		titulo = "VOCÊ VENCEU!" if venceu else "VOCÊ PERDEU"
		var op: Dictionary = duelo.get("op", {})
		match str(esp.get("motivo", "")):
			"op_caiu":
				t2 = tx("A torre de %s caiu primeiro!") % nome_op()
			"op_saiu":
				t2 = tx("%s saiu do duelo.") % nome_op()
			"conexao":
				t2 = tx("A conexão caiu.")
			_:
				t2 = tx("Sua torre caiu primeiro.")
	match id:
		"horda":
			t2 = "Aguentou %d de 10 ondas" % int(esp["pontos"])
		"cacada":
			t2 = "Atravessou %d de 10 salas" % int(esp["pontos"])
		"colosso":
			t2 = (tx("Derrubou o Gigante! ") if esp.get("matou", false) else "") + tx("Dano total: %s" % num_grande(int(esp["pontos"])))
			if int(esp.get("golpes_ordem", 0)) > 0:
				escrever(tx("+%d golpes no Gigante da Ordem") % int(esp["golpes_ordem"]), Vector2(LARG / 2, ALT / 2 + 240), 14, Color8(200, 170, 255), true)
		"refugio":
			t2 = "Chegou ao amanhecer!" if venceu else "Aguentou %d:%02d" % [int(esp["pontos"]) / 60, int(esp["pontos"]) % 60]
	escrever_caber(t2, Vector2(LARG / 2, ALT / 2 - 62), 18, BRANCO, 390)
	icone_ui("fragmento", Vector2(LARG / 2 - 78, ALT / 2 - 24), 36)
	escrever_esq("+%d fragmentos" % int(esp["premio"]), Vector2(LARG / 2 - 54, ALT / 2 - 16), 22, Color8(255, 190, 176))
	if id == "duelo":
		var op: Dictionary = duelo.get("op", {})
		escrever_caber(tx("Você: onda %d  ·  %s: onda %d") % [int(esp["onda"]), nome_op(), int(op.get("onda", 0))], Vector2(LARG / 2, ALT / 2 + 20), 15, Color8(206, 198, 216), 390, false)
		botao(botoes()["denovo"], "Revanche" if ws != null else "Nova sala", VERMELHO, true, true)
		botao(botoes()["mundos"], "Sair", AZUL)
		return
	if esp.get("abriu", false):
		escrever_caber(tx("Nível %d aberto!") % (esp_nv() + 1), Vector2(LARG / 2, ALT / 2 + 16), 20, OURO, 390, true, fonte_titulo)
	else:
		escrever_caber(tx("Nível %d") % esp_nv(), Vector2(LARG / 2, ALT / 2 + 14), 17, OURO, 390, true, fonte_titulo)
	escrever_caber(texto_rec(id), Vector2(LARG / 2, ALT / 2 + 42), 14, Color8(206, 198, 216), 390, false)
	botao(botoes()["denovo"], "Próximo nível" if esp.get("abriu", false) else ("Jogar de novo" if venceu else "Tentar de novo"), VERMELHO, true, true)
	botao(botoes()["mundos"], "Modos", AZUL)


const MODO_ALTO := 122.0
var tex_modos := {}


# O cartaz de cada modo (assets/modos, montado com a arte do jogo por ferramentas/loja/cartazes_modos.py). A parte da esquerda é escura: é onde vai o texto.
func cartaz_do_modo(id: String) -> Texture2D:
	if not tex_modos.has(id):
		tex_modos[id] = load("res://assets/modos/%s.jpg" % id)
	return tex_modos[id]


func desenhar_modos() -> void:
	desenhar_fundo(0.62)
	var lista := lista_modos()
	for i in lista.size():
		var m: Dictionary = lista[i]
		var r := ret_modo(i)
		if r.end.y < TOPO_MUNDOS - 10 or r.position.y > ALT - 80:
			continue
		var ok := int(prog["liberado"]) >= int(m["desde"])
		var ap := ok and apertado(r)
		if ap:
			r = r.grow(-1.5)
		caixa(r, Color(0.06, 0.05, 0.08, 0.95), 12, 1, Color(OURO, 0.75) if ok else Color(PEDRA_BORDA, 0.8), true, 6)
		var ri := r.grow(-5)
		draw_texture_rect(cartaz_do_modo(m["id"]), ri, false, (Color.WHITE if not ap else Color(0.8, 0.8, 0.8)) if ok else Color(0.30, 0.28, 0.35))
		draw_polygon(PackedVector2Array([ri.position, ri.position + Vector2(ri.size.x * 0.66, 0), Vector2(ri.position.x + ri.size.x * 0.66, ri.end.y), Vector2(ri.position.x, ri.end.y)]),
			PackedColorArray([Color(0.03, 0.02, 0.05, 0.86), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.86)]))
		escrever_esq(m["nome"], ri.position + Vector2(13, 27), 19, Color8(255, 222, 150) if ok else CINZA, fonte_titulo)
		if ok:
			texto_quebrado(m["desc"], ri.position + Vector2(13, 34), ri.size.x * 0.55, 13, Color8(236, 230, 242), 4)
			var tr := tx(texto_rec(m["id"]))
			if m["id"] in MODOS_COM_NIVEL:
				tr = tx("Nível %d") % nivel_max_modo(m["id"]) + "  ·  " + tr
			escrever_esq(tr, Vector2(ri.position.x + 13, ri.end.y - 9), 13, Color8(214, 188, 255))
		else:
			icone_ui("cadeado", Vector2(ri.end.x - 40, ri.get_center().y), 42)
			escrever_esq("Vença o capítulo %d para liberar" % (int(m["desde"]) - 1), ri.position + Vector2(13, 56), 14, CINZA)
	seta_de_mais()
	cabecalho("MODOS", "Jeitos diferentes de jogar. Todos dão fragmentos.")
	desenhar_abas()
	desenhar_janela_modo()
	desenhar_popup()


func ret_janela_modo() -> Rect2:
	return Rect2(28, ALT / 2 - 200, LARG - 56, 380)


func desenhar_janela_modo() -> void:
	if modo_aberto == "":
		return
	var m := {}
	for x in lista_modos():
		if x["id"] == modo_aberto:
			m = x
	if m.is_empty():
		return
	draw_rect(TELA, Color(0, 0, 0, 0.66))
	var r := ret_janela_modo()
	placa9("painel", r, 24)
	placa9("fita", Rect2(LARG / 2 - 160, r.position.y - 26, 320, 54), 18)
	letreiro(tx(m["nome"]).to_upper(), Vector2(LARG / 2, r.position.y), 24, 260)
	var rc := Rect2(r.position.x + 14, r.position.y + 32, r.size.x - 28, (r.size.x - 28) * 232.0 / 912.0)
	draw_texture_rect(cartaz_do_modo(modo_aberto), rc, false)
	caixa(rc, Color(0, 0, 0, 0), 4, 1, Color(OURO, 0.7), false)
	icone_ui(modo_aberto, rc.position + Vector2(56, rc.size.y / 2), 66)
	texto_quebrado(m["desc"], Vector2(r.position.x + 28, r.position.y + 138), r.size.x - 56, 15, Color8(232, 224, 238), 3, true)
	# escolha do nível
	var nv := nivel_do_modo(modo_aberto)
	var mx := nivel_max_modo(modo_aberto)
	var y := r.position.y + 226
	placa9("barra", Rect2(LARG / 2 - 92, y - 25, 184, 50), 12)
	escrever(tx("Nível %d") % nv, Vector2(LARG / 2, y - 6), 21, OURO if nv == mx else BRANCO, true, fonte_titulo)
	escrever_caber("o mais alto que você abriu" if nv == mx else "já vencido", Vector2(LARG / 2, y + 13), 12, Color8(206, 198, 216), 170, false)
	icone_ui("seta", Vector2(LARG / 2 - 126, y), 36, Color.WHITE if nv > 1 else Color(0.35, 0.32, 0.4, 0.7), PI)
	icone_ui("seta", Vector2(LARG / 2 + 126, y), 36, Color.WHITE if nv < mx else Color(0.35, 0.32, 0.4, 0.7))
	escrever_caber(tx("Perigo ×%s · prêmio ×%s") % [String.num(pow(maxf(float(NIVEL_VIDA[modo_aberto]), float(NIVEL_DANO[modo_aberto])), nv - 1), 1).replace(".", "," if idioma == "pt" else "."),
		String.num(1.0 + 0.2 * (nv - 1), 1).replace(".", "," if idioma == "pt" else ".")], Vector2(LARG / 2, y + 42), 14, Color8(255, 200, 150), r.size.x - 40)
	escrever_caber(texto_rec(modo_aberto), Vector2(LARG / 2, y + 62), 13, Color8(200, 170, 255), r.size.x - 40, false)
	botao_ic(ret_jogar_modo(), "Jogar", VERMELHO, "batalha", true)
	icone_ui("fechar", r.position + Vector2(r.size.x - 26, 30), 26)


func ret_jogar_modo() -> Rect2:
	var r := ret_janela_modo()
	return Rect2(LARG / 2 - 120, r.end.y - 76, 240, 56)


func clique_janela_modo(p: Vector2) -> void:
	var r := ret_janela_modo()
	var y := r.position.y + 226
	if ret_jogar_modo().has_point(p):
		comecar_modo(modo_aberto)
	elif Rect2(LARG / 2 - 160, y - 34, 68, 68).has_point(p):
		modo_nivel[modo_aberto] = maxi(1, nivel_do_modo(modo_aberto) - 1)
	elif Rect2(LARG / 2 + 92, y - 34, 68, 68).has_point(p):
		modo_nivel[modo_aberto] = mini(nivel_max_modo(modo_aberto), nivel_do_modo(modo_aberto) + 1)
	elif not r.has_point(p) or Rect2(r.end.x - 52, r.position.y + 2, 50, 52).has_point(p):
		modo_aberto = ""


func ret_modo(i: int) -> Rect2:
	return Rect2(12, TOPO_MUNDOS + 6 + i * MODO_ALTO - rol_de("modos"), LARG - 24, MODO_ALTO - 5)


func rol_de(t: String) -> float:
	return float(rol.get(t, 0.0))


func icone_modo(id: String, c: Vector2, ok: bool) -> void:
	var luz: Color = {"horda": ROXO, "colosso": ROXO, "abismo": ROXO, "refugio": OURO, "desafio": OURO}.get(id, VERMELHO)
	brilho_suave(c, 34, luz, 0.8 if ok else 0.15)
	icone_ui({"abismo": "abismo", "ranking": "trofeu", "ordem": "ordem"}.get(id, id), c, 42, Color.WHITE if ok else Color(0.35, 0.33, 0.4), -tempo * 0.5 if id == "abismo" and ok else 0.0)


# ============================================================ Loja do Apoiador (9/11)
# Só visual e conforto: nada aqui deixa o Kravenox mais forte (sem "pagar para
# ganhar"). A compra de verdade ainda não está ligada: liga quando o jogo for
# para a loja da Apple ou do Google. Para testar, em Ajustes toque 7 vezes na
# versão (liga e desliga o "modo de teste da loja").
const LOJA_ITENS := [
	# preço em reais = o que se paga; no app, quem manda é o preço que a loja do celular informar, na moeda da pessoa.
	# "desde" = o dia em que o item aparece sozinho na loja (sem precisar de versão nova); "mundo" = a pintura atrás dele
	{"id": "boasvindas", "nome": "Pacote do Começo", "preco": "R$ 6,90", "tipo": "pacote", "cor": Color8(90, 170, 255), "itens": ["skin_brasa", "mascote_chama", "aura_ouro"],
		"desc": "Uma skin esculpida, um mascote e uma aura para começar com estilo."},
	{"id": "apoiador", "nome": "Pacote do Apoiador", "preco": "R$ 9,90", "tipo": "pacote", "cor": Color8(255, 70, 50), "itens": ["skin_rubra"],
		"desc": "A skin da Coroa Rubra, que só existe aqui, a aura dela, o Eco Estelar, a moldura dourada e o selo de Apoiador."},
	{"id": "elementos", "nome": "Coleção Elementos", "preco": "R$ 14,90", "tipo": "pacote", "cor": Color8(255, 205, 90), "itens": ["skin_gelo", "skin_ouro", "skin_sombrio", "skin_brasa"],
		"desc": "As quatro skins esculpidas de uma vez: Gelo, Ouro, Vazio e Brasa."},
	{"id": "familia", "nome": "Pacote da Família", "preco": "R$ 17,90", "tipo": "pacote", "desde": "2027-02-15", "cor": Color8(190, 140, 255), "itens": ["traje_thornox_ausencia", "traje_lyra_ouro", "traje_seraphyne_carmesim", "traje_erya_outono", "traje_mae_noite"],
		"desc": "Um traje para cada um dos cinco companheiros."},
	# lendárias: o Kravenox de outros tempos, como o livro conta. Uma nova a cada temporada
	{"id": "skin_espinhos", "nome": "Rei dos Espinhos", "preco": "R$ 9,90", "tipo": "skin", "skin": "espinhos", "raro": true, "mundo": 9, "desde": "2026-12-25", "cor": Color8(255, 52, 38), "desc": "armadura negra em brasa, capa de sangue e a coroa de espinhos"},
	{"id": "skin_futuro", "nome": "Kravenox do Futuro", "preco": "R$ 9,90", "tipo": "skin", "skin": "futuro", "raro": true, "mundo": 6, "desde": "2026-12-25", "cor": Color8(255, 110, 90), "desc": "mais velho, mais ferido e com uma armadura que ele ainda não conhece"},
	{"id": "skin_ossos", "nome": "Rei do Último Mundo", "preco": "R$ 9,90", "tipo": "skin", "skin": "ossos", "raro": true, "mundo": 14, "desde": "2027-01-16", "cor": Color8(214, 208, 232), "desc": "armadura e coroa feitas com os ossos de mundos mortos"},
	{"id": "skin_silencio", "nome": "O Silêncio", "preco": "R$ 9,90", "tipo": "skin", "skin": "silencio", "raro": true, "mundo": 18, "desde": "2027-02-15", "cor": Color8(178, 178, 208), "desc": "todo feito de escuro, desfazendo-se em fumaça"},
	{"id": "skin_rubra", "nome": "Kravenox da Coroa Rubra", "preco": "Pacote", "tipo": "skin", "skin": "rubra", "raro": true, "mundo": 1, "desde": "2026-12-25", "cor": Color8(255, 74, 58), "desc": "coroa de rubis e um coração de fogo no peito", "exclusivo": true, "como": "Vem no Pacote do Apoiador."},
	{"id": "aura_gelo", "nome": "Aura do Gelo Azul", "preco": "R$ 2,90", "tipo": "aura", "cor": Color8(120, 200, 255), "desc": "um floco de neve girando no chão, cristais em volta e neve caindo"},
	{"id": "aura_ouro", "nome": "Aura Dourada", "preco": "R$ 2,90", "tipo": "aura", "cor": Color8(255, 205, 90), "desc": "um círculo de ouro gravado, pontas douradas e moedas no ar"},
	{"id": "aura_vazio", "nome": "Aura do Vazio", "preco": "R$ 2,90", "tipo": "aura", "cor": Color8(150, 60, 255), "desc": "um redemoinho do Vazio no chão e chamas escuras em volta"},
	{"id": "skin_gelo", "nome": "Kravenox de Gelo", "preco": "R$ 4,90", "tipo": "skin", "skin": "gelo", "cor": Color8(120, 200, 255), "desc": "gelo de verdade, com pingentes e cristais nos ombros"},
	{"id": "skin_ouro", "nome": "Kravenox Dourado", "preco": "R$ 4,90", "tipo": "skin", "skin": "ouro", "cor": Color8(255, 205, 90), "desc": "ouro maciço, martelado e polido, com rubis"},
	{"id": "skin_sombrio", "nome": "Kravenox do Vazio", "preco": "R$ 4,90", "tipo": "skin", "skin": "sombrio", "cor": Color8(170, 110, 255), "desc": "pedra negra rachada de luz roxa, com ametistas brotando"},
	{"id": "skin_brasa", "nome": "Kravenox de Brasa", "preco": "R$ 4,90", "tipo": "skin", "skin": "brasa", "cor": Color8(255, 140, 50), "desc": "carvão aceso, com fogo no fundo das rachaduras"},
	{"id": "skin_pioneiro", "nome": "Kravenox Pioneiro", "preco": "Beta", "tipo": "skin", "skin": "pioneiro", "cor": Color8(90, 255, 160), "desc": "jade com a insígnia de ouro de quem testou o jogo antes de todo mundo", "exclusivo": true},
	# 15/11: skins que só saem jogando (conquistas e evento da semana)
	{"id": "skin_lenda", "nome": "Kravenox Lendário", "preco": "Conquista", "tipo": "skin", "skin": "lenda", "cor": Color8(255, 130, 210), "desc": "cristal de vinho com veios de ouro, para quem venceu os 76 capítulos", "exclusivo": true, "como": "Vença os 76 capítulos."},
	{"id": "skin_pesadelo", "nome": "Kravenox do Pesadelo", "preco": "Conquista", "tipo": "skin", "skin": "pesadelo", "cor": Color8(255, 40, 40), "desc": "chifres, fumaça e fogo nas rachaduras, para quem venceu os 76 capítulos no Pesadelo", "exclusivo": true, "como": "Vença os 76 capítulos no Pesadelo."},
	{"id": "skin_abissal", "nome": "Kravenox Abissal", "preco": "Conquista", "tipo": "skin", "skin": "abissal", "cor": Color8(0, 255, 255), "desc": "um bicho do fundo do mar, com luz própria, para quem fez 5 milhões de dano numa partida do Abismo", "exclusivo": true, "como": "Faça 5 milhões de dano numa partida do Abismo."},
	{"id": "skin_soberano", "nome": "Kravenox Soberano", "preco": "Conquista", "tipo": "skin", "skin": "soberano", "cor": Color8(255, 248, 210), "desc": "armadura e coroa de ouro, para quem ficou em 1º lugar num ranking da semana", "exclusivo": true, "como": "Fique em 1º lugar num ranking semanal (online)."},
	{"id": "skin_musgo", "nome": "Kravenox de Musgo", "preco": "Evento", "tipo": "skin", "skin": "musgo", "cor": Color8(180, 230, 100), "desc": "pedra antiga coberta de musgo, do evento Semana do Thornox", "exclusivo": true, "como": "Cumpra o evento Semana do Thornox."},
	{"id": "skin_prata", "nome": "Kravenox de Prata", "preco": "Evento", "tipo": "skin", "skin": "prata", "cor": Color8(240, 245, 255), "desc": "prata lavrada com a marca das garras, do evento Semana da Caçada", "exclusivo": true, "como": "Cumpra o evento Semana da Caçada."},
	{"id": "skin_estelar", "nome": "Kravenox Estelar", "preco": "Evento", "tipo": "skin", "skin": "estelar", "cor": Color8(150, 170, 255), "desc": "a noite com as constelações acesas, do evento Semana do Abismo", "exclusivo": true, "como": "Cumpra o evento Semana do Abismo."},
	{"id": "skin_forja", "nome": "Kravenox da Forja", "preco": "Evento", "tipo": "skin", "skin": "forja", "cor": Color8(255, 140, 40), "desc": "ferro saindo da forja, com as juntas em brasa, do evento Semana da Forja", "exclusivo": true, "como": "Cumpra o evento Semana da Forja."},
	# 17/11: Passe do Cisma, temporada 1 (ganhos no passe, não se compram avulsos)
	{"id": "skin_cisma", "nome": "Kravenox do Cisma", "preco": "Passe", "tipo": "skin", "skin": "cisma", "cor": Color8(230, 110, 190), "desc": "partido ao meio: metade sombra, metade luz", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 20 da trilha grátis."},
	{"id": "skin_rubro", "nome": "Kravenox Rubro", "preco": "Passe", "tipo": "skin", "skin": "rubro", "cor": Color8(240, 50, 70), "desc": "laca vermelha com escamas em fio de ouro", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 5 da trilha paga."},
	{"id": "skin_obsidiana", "nome": "Kravenox de Obsidiana", "preco": "Passe", "tipo": "skin", "skin": "obsidiana", "cor": Color8(190, 120, 255), "desc": "vidro de vulcão lascado, com o fio roxo e azul", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 12 da trilha paga."},
	{"id": "skin_aurora", "nome": "Kravenox Aurora", "preco": "Passe", "tipo": "skin", "skin": "aurora", "cor": Color8(120, 240, 210), "desc": "a noite gelada com a aurora correndo pelo corpo", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 20 da trilha paga."},
	{"id": "aura_cisma", "nome": "Aura do Cisma", "preco": "Passe", "tipo": "aura", "cor": Color8(230, 80, 200), "desc": "o chão rachado em magenta e cacos do Cisma girando", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 3 da trilha paga."},
	{"id": "aura_aurora", "nome": "Aura da Aurora", "preco": "Passe", "tipo": "aura", "cor": Color8(120, 240, 210), "desc": "cortinas de aurora dançando em volta dele", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 15 da trilha paga."},
	{"id": "moldura_cisma", "nome": "Moldura do Cisma", "preco": "Passe", "tipo": "moldura", "cor": Color8(230, 80, 200), "desc": "os quadros com poder ganham borda rachada, com cristais do Cisma", "exclusivo": true, "como": "Passe do Cisma (temporada 1), nível 8 da trilha paga."},
	# 22/12: Passe do Cisma, temporada 2
	{"id": "skin_eclipse", "nome": "Kravenox do Eclipse", "preco": "Passe", "tipo": "skin", "skin": "eclipse", "cor": Color8(255, 200, 90), "desc": "todo escuro, com a luz do sol vazando pela borda", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 20 da trilha grátis."},
	{"id": "skin_magma", "nome": "Kravenox de Magma", "preco": "Passe", "tipo": "skin", "skin": "magma", "cor": Color8(255, 110, 40), "desc": "rocha escura boiando em lava", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 5 da trilha paga."},
	{"id": "skin_essencia", "nome": "Kravenox de Essência", "preco": "Passe", "tipo": "skin", "skin": "essencia", "cor": Color8(190, 110, 255), "desc": "o corpo inteiro lapidado num cristal de Essência", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 12 da trilha paga."},
	{"id": "skin_galaxia", "nome": "Kravenox Galáxia", "preco": "Passe", "tipo": "skin", "skin": "galaxia", "cor": Color8(110, 150, 255), "desc": "um céu cheio de estrelas dentro dele", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 20 da trilha paga."},
	{"id": "aura_magma", "nome": "Aura de Magma", "preco": "Passe", "tipo": "aura", "cor": Color8(255, 110, 40), "desc": "um anel de rocha em brasa, com faíscas e fogo", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 3 da trilha paga."},
	{"id": "aura_estrelas", "nome": "Aura das Estrelas", "preco": "Passe", "tipo": "aura", "cor": Color8(120, 160, 255), "desc": "uma constelação no chão e estrelas em órbita", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 15 da trilha paga."},
	{"id": "moldura_estrelas", "nome": "Moldura das Estrelas", "preco": "Passe", "tipo": "moldura", "cor": Color8(120, 160, 255), "desc": "os quadros com poder ganham borda de céu, com estrelas nos cantos", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 8 da trilha paga."},
	# 23/12: Passe do Cisma, temporada 3, A Biblioteca do Fim. Com "temp", o item só
	# aparece na coleção e na loja quando a temporada dele começa (16/1/2027).
	{"id": "skin_pergaminho", "nome": "Kravenox de Pergaminho", "preco": "Passe", "tipo": "skin", "skin": "pergaminho", "cor": Color8(236, 200, 140), "desc": "papel velho, com a primeira página do livro escrita no corpo", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 20 da trilha grátis."},
	{"id": "skin_tinta", "nome": "Kravenox de Tinta", "preco": "Passe", "tipo": "skin", "skin": "tinta", "cor": Color8(90, 110, 255), "desc": "tinta fresca escorrendo pelo corpo", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 5 da trilha paga."},
	{"id": "skin_runas", "nome": "Kravenox de Runas", "preco": "Passe", "tipo": "skin", "skin": "runas", "cor": Color8(90, 255, 225), "desc": "pedra escura gravada com letras antigas acesas", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 12 da trilha paga."},
	{"id": "skin_vitral", "nome": "Kravenox de Vitral", "preco": "Passe", "tipo": "skin", "skin": "vitral", "cor": Color8(255, 190, 90), "desc": "vidro colorido preso por chumbo, com uma rosácea no peito", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 20 da trilha paga."},
	{"id": "aura_tinta", "nome": "Aura de Tinta", "preco": "Passe", "tipo": "aura", "cor": Color8(80, 90, 255), "desc": "tinta viva que sobe do chão em gotas", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 3 da trilha paga."},
	{"id": "aura_runas", "nome": "Aura das Runas", "preco": "Passe", "tipo": "aura", "cor": Color8(70, 255, 215), "desc": "um círculo de runas, com pedras acesas em volta", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 15 da trilha paga."},
	{"id": "moldura_vitral", "nome": "Moldura de Vitral", "preco": "Passe", "tipo": "moldura", "cor": Color8(255, 190, 90), "desc": "os quadros com poder ganham borda de vitral colorido", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 8 da trilha paga."},
	{"id": "skin_natal", "nome": "Kravenox Natalino", "preco": "Festa", "tipo": "skin", "skin": "natal", "cor": Color8(255, 90, 90), "desc": "listras de bengala doce, da Festa de fim de ano", "exclusivo": true, "como": "Abra o Presente do dia em 3 dias da Festa de fim de ano (20/12 a 6/1)."},
	# 24/12: ganhas na primeira vitória em cada mapa dos irmãos
	{"id": "aura_sol", "nome": "Aura do Sol", "preco": "Conquista", "tipo": "aura", "cor": Color8(255, 214, 110), "desc": "o sol da Primeira Cidade aceso debaixo dele", "exclusivo": true, "como": "Vença o mapa A Primeira Cidade."},
	{"id": "aura_fonte", "nome": "Aura da Fonte", "preco": "Conquista", "tipo": "aura", "cor": Color8(120, 214, 255), "desc": "a água da Fonte em ondas, jatos e bolhas", "exclusivo": true, "como": "Vença o mapa A Árvore Branca."},
	{"id": "aura_eclipse", "nome": "Aura do Eclipse", "preco": "Conquista", "tipo": "aura", "cor": Color8(196, 130, 255), "desc": "um eclipse debaixo dos pés e luas em volta", "exclusivo": true, "como": "Vença o mapa O Eclipse."},
	{"id": "aura_marca", "nome": "Aura da Quinta Marca", "preco": "Conquista", "tipo": "aura", "cor": Color8(120, 240, 176), "desc": "as quatro marcas em volta e, no centro, a quinta: ele", "exclusivo": true, "como": "Vença o mapa As Mil Portas."},
	{"id": "aura_manha", "nome": "Aura da Manhã", "preco": "Conquista", "tipo": "aura", "cor": Color8(255, 190, 164), "desc": "pétalas e fachos da primeira manhã", "exclusivo": true, "como": "Vença o mapa O Entre."},
	{"id": "moldura_brasa", "nome": "Moldura de Brasa", "preco": "R$ 1,90", "tipo": "moldura", "cor": Color8(255, 90, 40), "desc": "os quadros com poder ganham borda de rocha em brasa"},
	{"id": "vel4", "nome": "Velocidade 4×", "preco": "R$ 4,90", "tipo": "conforto", "cor": Color8(214, 178, 106), "desc": "o botão de velocidade ganha o 4×, para sempre"},
	# a "Vigília de 24 horas" saiu da venda em 25/12: rendia mais fragmentos, e fragmento é força. Nada à venda dá vantagem.
	# ---- a família
	{"id": "traje_thornox_ausencia", "nome": "Thornox da Ausência", "preco": "R$ 4,90", "tipo": "traje", "quem": "thornox", "traje": "ausencia", "mundo": 18, "desde": "2026-12-25", "cor": Color8(206, 214, 240), "desc": "olhos brancos e roupa negra: o outro Thornox do livro"},
	{"id": "traje_seraphyne_carmesim", "nome": "Seraphyne Carmesim", "preco": "R$ 4,90", "tipo": "traje", "quem": "seraphyne", "traje": "carmesim", "mundo": 1, "desde": "2026-12-25", "cor": Color8(255, 70, 74), "desc": "armadura e capa da cor do Abismo Carmesim"},
	{"id": "traje_erya_outono", "nome": "Erya do Outono", "preco": "R$ 4,90", "tipo": "traje", "quem": "erya", "traje": "outono", "mundo": 23, "desde": "2026-12-25", "cor": Color8(255, 164, 80), "desc": "o vestido e as portas em tons de folha seca"},
	{"id": "traje_lyra_ouro", "nome": "Lyra Dourada", "preco": "R$ 4,90", "tipo": "traje", "quem": "lyra", "traje": "ouro", "mundo": 20, "desde": "2027-01-16", "cor": Color8(255, 210, 110), "desc": "vestido de ouro velho e cristais de âmbar"},
	{"id": "traje_mae_noite", "nome": "A Mãe da Noite", "preco": "R$ 4,90", "tipo": "traje", "quem": "mae", "traje": "noite", "mundo": 24, "desde": "2027-02-15", "cor": Color8(130, 160, 255), "desc": "um vestido feito de céu escuro, com as estrelas em volta"},
	# ---- mascotes: coisas do livro que seguem o Kravenox
	{"id": "mascote_chama", "nome": "Chama Azul", "preco": "R$ 3,90", "tipo": "mascote", "mundo": 19, "desde": "2026-12-25", "cor": Color8(90, 170, 255), "desc": "a chama das janelas da última cidade, numa lanterna de ferro"},
	{"id": "mascote_mundinho", "nome": "Mundinho do Aster", "preco": "R$ 3,90", "tipo": "mascote", "mundo": 13, "desde": "2026-12-25", "cor": Color8(110, 190, 255), "desc": "um mundo inteiro, do tamanho de uma maçã"},
	{"id": "mascote_semente", "nome": "Semente de Azul", "preco": "R$ 3,90", "tipo": "mascote", "mundo": 19, "desde": "2026-12-25", "cor": Color8(130, 255, 170), "desc": "a semente que a menina Azul escolheu plantar, já brotando"},
	# ---- caminhos: os quadros da trilha com outro piso, em qualquer mundo
	{"id": "caminho_ouro", "nome": "Caminho de Ouro", "preco": "R$ 3,90", "tipo": "caminho", "desde": "2026-12-25", "cor": Color8(255, 205, 90), "desc": "barras de ouro lavradas, com rubis nos cantos"},
	{"id": "caminho_essencia", "nome": "Caminho da Essência", "preco": "R$ 3,90", "tipo": "caminho", "desde": "2026-12-25", "cor": Color8(180, 100, 255), "desc": "pedra negra com a Essência correndo por dentro"},
	{"id": "caminho_estrelas", "nome": "Caminho das Estrelas", "preco": "R$ 3,90", "tipo": "caminho", "desde": "2026-12-25", "cor": Color8(120, 160, 255), "desc": "um pedaço de céu polido como vidro"},
	{"id": "caminho_ossos", "nome": "Caminho de Ossos", "preco": "R$ 3,90", "tipo": "caminho", "desde": "2027-01-16", "cor": Color8(230, 216, 190), "desc": "o chão do último mundo"},
	# ---- mascotes do Passe
	{"id": "mascote_estrela", "nome": "Estrela da Origem", "preco": "Passe", "tipo": "mascote", "cor": Color8(170, 196, 255), "desc": "uma das estrelas dos olhos da Origem", "exclusivo": true, "como": "Passe do Cisma (temporada 2), nível 15 da trilha grátis."},
	{"id": "mascote_livrovazio", "nome": "Livro Vazio", "preco": "Passe", "tipo": "mascote", "cor": Color8(255, 208, 120), "desc": "o livro do Primeiro Leitor, que bate as capas como asas", "exclusivo": true, "temp": 3, "como": "Passe do Cisma (temporada 3), nível 14 da trilha paga."},
	# ---- 25/12: Passe do Cisma, temporada 4, A Corte dos Reis (começa em 15/2/2027)
	{"id": "skin_marmore", "nome": "Kravenox de Mármore", "preco": "Passe", "tipo": "skin", "skin": "marmore", "mundo": 10, "cor": Color8(255, 214, 130), "desc": "uma estátua branca, com ouro onde rachou", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 20 da trilha grátis."},
	{"id": "skin_reiouro", "nome": "Kravenox, o Primeiro Rei", "preco": "Passe", "tipo": "skin", "skin": "reiouro", "raro": true, "mundo": 11, "cor": Color8(255, 184, 70), "desc": "a armadura dourada, a capa e a coroa do Primeiro Rei", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 5 da trilha paga."},
	{"id": "skin_reibranco", "nome": "Kravenox, o Último Rei", "preco": "Passe", "tipo": "skin", "skin": "reibranco", "raro": true, "mundo": 10, "cor": Color8(150, 210, 255), "desc": "armadura branca e uma coroa de luz fria", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 12 da trilha paga."},
	{"id": "skin_reiasas", "nome": "Kravenox, o Rei das Asas", "preco": "Passe", "tipo": "skin", "skin": "reiasas", "raro": true, "mundo": 10, "cor": Color8(150, 130, 255), "desc": "armadura de corvo e asas negras", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 20 da trilha paga."},
	{"id": "traje_thornox_ossos", "nome": "Thornox da Coroa de Ossos", "preco": "Passe", "tipo": "traje", "quem": "thornox", "traje": "ossos", "mundo": 10, "cor": Color8(150, 160, 236), "desc": "armadura negra e a coroa de ossos", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 14 da trilha paga."},
	{"id": "mascote_corvo", "nome": "Corvo do Rei das Asas", "preco": "Passe", "tipo": "mascote", "cor": Color8(150, 130, 255), "desc": "um corvo de olhos claros, que nunca pousa", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 17 da trilha paga."},
	{"id": "aura_corte", "nome": "Aura da Corte", "preco": "Passe", "tipo": "aura", "cor": Color8(255, 196, 96), "desc": "um círculo de coroa, com safiras e pontas de ouro", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 3 da trilha paga."},
	{"id": "moldura_corte", "nome": "Moldura da Corte", "preco": "Passe", "tipo": "moldura", "cor": Color8(150, 210, 255), "desc": "os quadros com poder ganham borda de prata, com safiras", "exclusivo": true, "temp": 4, "como": "Passe do Cisma (temporada 4), nível 8 da trilha paga."},
]
# as esculpidas em 3D: na luta andam em 3D também (ferramentas/esculpir/skins3d.py)
const SKINS_3D := ["gelo", "ouro", "sombrio", "brasa", "marmore", "espinhos", "futuro", "ossos", "silencio", "rubra", "reiouro", "reibranco", "reiasas",
	"magma", "essencia", "obsidiana", "prata", "pioneiro", "rubro", "runas", "vitral", "aurora", "abissal", "musgo", "cisma", "forja", "soberano", "lenda", "natal", "eclipse", "pesadelo", "galaxia", "tinta", "estelar", "pergaminho"]
const SKINS_COM_COROA := ["espinhos", "ossos", "rubra", "reiouro", "reibranco", "reiasas", "soberano", "pesadelo"]   # coroa ou chifre: sem gorro
const CAMINHOS := {"caminho_ouro": [31, Color8(255, 214, 120)], "caminho_essencia": [32, Color8(196, 130, 255)], "caminho_ossos": [33, Color8(240, 226, 200)], "caminho_estrelas": [34, Color8(160, 196, 255)]}
var toques_versao := 0


func tem(id: String) -> bool:
	if id == "vel4" and passe_pago() and temporada_ativa():
		return true   # conforto da trilha paga do Passe, enquanto a temporada durar
	return comprado(id)


func comprado(id: String) -> bool:
	return prog.get("compras", {}).has(id) or teste_da_loja() and compras_teste().has(id)


# O modo de teste do dono compra de mentira, e o que ele "compra" fica separado do que é dele de verdade
func compras_teste() -> Dictionary:
	var c = prog.get("compras_teste", {})
	return c if c is Dictionary else {}


func teste_da_loja() -> bool:
	return liga(prog.get("teste_compras", false)) and (OS.is_debug_build() or liga(prog.get("admin", false)))


# Lê um liga/desliga do progresso; qualquer coisa estragada conta como desligado
func liga(v) -> bool:
	return v is bool and v or (v is int or v is float) and v == 1


func item_loja(id: String) -> Dictionary:
	for it in LOJA_ITENS:
		if it["id"] == id:
			return it
	return {}


func cor_aura() -> Color:
	var a := str(prog.get("aura", ""))
	if a == "coroa" and tem("apoiador"):
		return Color8(255, 70, 50)
	if a != "" and a != "coroa" and tem(a):
		return item_loja(a)["cor"]
	return Color(0, 0, 0, 0)


# As auras (26/12/2026). Até então a aura só trocava a cor de um brilho fraco atrás dele, e quase não se via: pouco para o que a loja vende.
# Agora cada uma tem um círculo que gira no chão, peças em pé em volta (as de trás passam por trás dele) e coisas que voam. A arte é uma imagem de
# 384 x 256 por aura (assets/auras): o círculo em 0,0 com 256; a peça em pé em 256,0 com 128; as que voam em 256,128 e 320,128 com 64.
# pe = [quantas, altura]; voo = [como, quantas, tamanho]; gira = voltas do círculo. Medidas em partes da altura do Kravenox.
const AURAS := {
	"gelo": {"pe": [7, 0.27], "voo": ["cai", 9, 0.105], "gira": 0.22},
	"ouro": {"pe": [8, 0.23], "voo": ["sobe", 8, 0.100], "gira": 0.30},
	"vazio": {"pe": [6, 0.34], "voo": ["orbita", 7, 0.100], "gira": -1.10},
	"cisma": {"pe": [7, 0.27], "voo": ["orbita", 8, 0.115], "gira": 0.26},
	"aurora": {"pe": [8, 0.58], "voo": ["sobe", 7, 0.085], "gira": 0.20},
	"magma": {"pe": [7, 0.26], "voo": ["sobe", 9, 0.100], "gira": 0.14},
	"estrelas": {"pe": [5, 0.25], "voo": ["orbita", 9, 0.095], "gira": 0.24},
	"tinta": {"pe": [6, 0.25], "voo": ["sobe", 8, 0.095], "gira": -0.20},
	"runas": {"pe": [6, 0.28], "voo": ["orbita", 7, 0.105], "gira": 0.30},
	"sol": {"pe": [9, 0.25], "voo": ["sobe", 8, 0.095], "gira": 0.34},
	"fonte": {"pe": [6, 0.29], "voo": ["sobe", 9, 0.090], "gira": 0.12},
	"eclipse": {"pe": [7, 0.30], "voo": ["orbita", 6, 0.110], "gira": -0.30},
	"marca": {"pe": [8, 0.24], "voo": ["orbita", 7, 0.105], "gira": 0.24},
	"manha": {"pe": [8, 0.46], "voo": ["cai", 9, 0.105], "gira": 0.18},
	"corte": {"pe": [8, 0.23], "voo": ["orbita", 7, 0.100], "gira": 0.24},
	"coroa": {"pe": [9, 0.25], "voo": ["sobe", 8, 0.095], "gira": -0.24},
}
const AURA_CHATA := 0.36   # quanto o círculo achata, visto de quem olha de frente


func aura_atual() -> String:
	var a := str(prog.get("aura", ""))
	if a == "coroa":
		return "coroa" if tem("apoiador") else ""
	return a.trim_prefix("aura_") if a != "" and tem(a) else ""


# Chamar duas vezes: antes do Kravenox (frente = false) e depois dele (frente = true). base = os pés; alto = a altura dele.
func desenhar_aura(id: String, base: Vector2, alto: float, frente: bool, forca := 1.0, so_circulo := false) -> void:
	var d: Dictionary = AURAS.get(id, {})
	if d.is_empty():
		return
	var t := arte_aos_poucos("res://assets/auras/%s.png" % id)
	if t == null:
		return
	var raio := alto * 0.50
	if not frente:
		brilho_suave(base - Vector2(0, alto * 0.40), alto * 0.66, cor_da_aura(id), 0.75 * forca)
		var g: float = tempo * float(d["gira"])
		var lado := raio * 2.32
		draw_set_transform_matrix(base_tr * Transform2D(Vector2(cos(g), sin(g) * AURA_CHATA), Vector2(-sin(g), cos(g) * AURA_CHATA), base))
		draw_texture_rect_region(t, Rect2(-lado / 2, -lado / 2, lado, lado), Rect2(0, 0, 256, 256), Color(1, 1, 1, forca * (0.88 + 0.12 * sin(tempo * 2.2))))
		soltar_giro()
	if so_circulo:
		return
	var n := int(d["pe"][0])
	var anda: float = tempo * 0.22 * signf(float(d["gira"]))
	for i in n:
		var a := TAU * i / n + anda
		if (sin(a) >= 0.0) != frente:
			continue
		var p := base + Vector2(cos(a), sin(a) * AURA_CHATA) * raio * 0.94
		var h: float = alto * float(d["pe"][1]) * (0.84 + 0.16 * sin(a)) * (1.0 + 0.05 * sin(tempo * 2.6 + i * 1.9))
		draw_texture_rect_region(t, Rect2(p.x - h / 2, p.y - h * 0.95, h, h), Rect2(256, 0, 128, 128), Color(1, 1, 1, forca * (0.90 if frente else 0.80)))
	var voo: Array = d["voo"]
	for i in int(voo[1]):
		var sorte := fposmod(i * 0.618034, 1.0)
		var p := Vector2.ZERO
		var claro := 1.0
		var giro := 0.0
		if voo[0] == "orbita":
			var a := TAU * i / int(voo[1]) - tempo * (0.55 + 0.25 * sorte)
			if (sin(a) >= 0.0) != frente:
				continue
			p = base + Vector2(cos(a) * raio * 0.98, sin(a) * raio * AURA_CHATA - alto * (0.24 + 0.52 * sorte) + sin(tempo * 1.7 + i * 2.0) * alto * 0.03)
			claro = 0.95 if frente else 0.70
			giro = 0.25 * sin(tempo * 1.3 + i)
		else:
			var f := fposmod(tempo * (0.24 + 0.12 * sorte) + sorte, 1.0)
			var a := i * 2.39996 + 0.35 * sin(tempo * 0.7 + i)
			if (sin(a) >= 0.0) != frente:
				continue
			p = base + Vector2(cos(a) * raio * 0.92, sin(a) * raio * AURA_CHATA - alto * 1.02 * ((1.0 - f) if voo[0] == "cai" else f))
			claro = minf(1.0, sin(PI * f) * 1.7)
			giro = (tempo * 1.1 + i) if voo[0] == "cai" else 0.18 * sin(tempo * 2.0 + i)
		var l: float = alto * float(voo[2]) * (0.80 + 0.40 * sorte)
		girar(p, giro)
		draw_texture_rect_region(t, Rect2(-l / 2, -l / 2, l, l), Rect2(320 if i % 3 == 2 else 256, 128, 64, 64), Color(1, 1, 1, claro * forca))
		soltar_giro()


func cor_da_aura(id: String) -> Color:
	return Color8(255, 70, 50) if id == "coroa" else item_loja("aura_" + id).get("cor", OURO)


# As molduras: a borda esculpida (176 x 176, com o quadro no miolo de 149). id = "" quando nenhuma está em uso
func moldura_atual() -> String:
	var m := str(prog.get("moldura", ""))
	if m == "ouro":
		return "ouro" if tem("apoiador") else ""
	return m.trim_prefix("moldura_") if m != "" and tem(m) and item_loja(m).get("tipo", "") == "moldura" else ""


func desenhar_moldura(id: String, r: Rect2, claro := 1.0) -> void:
	var t := arte_aos_poucos("res://assets/molduras/%s.png" % id)
	if t == null:
		return
	var l := r.size * (176.0 / 149.0)
	draw_texture_rect(t, Rect2(r.get_center() - l / 2, l), false, Color(1, 1, 1, claro))


func cor_moldura() -> Color:
	var m := str(prog.get("moldura", ""))
	if m == "ouro" and tem("apoiador"):
		return OURO
	if m != "" and m != "ouro" and tem(m) and item_loja(m).get("tipo", "") == "moldura":
		return item_loja(m)["cor"]
	return Color(0, 0, 0, 0)


func eco_estelar() -> bool:
	return tem("apoiador") and bool(prog.get("eco_estelar", false))


func skin_atual() -> String:
	var s := str(prog.get("skin", ""))
	return s if s != "" and tem("skin_" + s) else ""


var tex_skins := {}


func textura_skin(sk: String, nome: String) -> Texture2D:
	var chave := sk + "/" + nome
	if not tex_skins.has(chave):
		var t: Texture2D = load("res://assets/skins/%s/%s.png" % [sk, nome])
		var img := t.get_image()
		if img.is_compressed():
			img.decompress()
		img.generate_mipmaps()
		tex_skins[chave] = ImageTexture.create_from_image(img)
	return tex_skins[chave]


func usando(it: Dictionary) -> bool:
	match it["tipo"]:
		"skin":
			return str(prog.get("skin", "")) == it["skin"]
		"pacote":
			return str(prog.get("aura", "")) == "coroa"
		"aura":
			return str(prog.get("aura", "")) == it["id"]
		"moldura":
			return str(prog.get("moldura", "")) == it["id"]
		"mascote":
			return str(prog.get("mascote", "")) == it["id"]
		"caminho":
			return str(prog.get("caminho", "")) == it["id"]
		"traje":
			return traje_de(it["quem"]) == it["traje"]
	return true


# Liga ou desliga um item que já é da pessoa
func usar_item(it: Dictionary, liga: bool) -> void:
	match it["tipo"]:
		"pacote":
			if it["id"] == "apoiador":
				prog["aura"] = "coroa" if liga else ""
				prog["moldura"] = "ouro" if liga else ""
				prog["eco_estelar"] = liga
				prog["skin"] = "rubra" if liga else ""
			elif liga:
				for x in it.get("itens", []):
					usar_item(item_loja(x), true)
		"skin":
			prog["skin"] = it["skin"] if liga else ""
			prog["perfil_env"] = {}
		"aura", "moldura", "mascote", "caminho":
			prog[it["tipo"]] = it["id"] if liga else ""
		"traje":
			var tj: Dictionary = prog["trajes"] if prog.get("trajes") is Dictionary else {}
			tj[it["quem"]] = it["traje"] if liga else ""
			prog["trajes"] = tj


# ---- trajes, mascotes e caminhos (25/12): só enfeite, nada muda na luta
var enfeites_ := {}
var tex_enfeite := {}
var passo3d := 0.0
var passo3d_p := Vector2.INF
var masc_p := Vector2.INF


func enfeites() -> Dictionary:
	if enfeites_.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://dados/enfeites.json"))
		enfeites_ = d if d is Dictionary else {"skins": {}, "trajes": {}}
	return enfeites_


func tex_de(caminho: String) -> Texture2D:
	if not tex_enfeite.has(caminho):
		var arte := load(caminho) as Texture2D if ResourceLoader.exists(caminho) else null
		if arte == null:
			return null   # arte faltando: quem chama desenha de outro jeito
		if caminho.begins_with("res://assets/auras/") or caminho.begins_with("res://assets/molduras/") or caminho.begins_with("res://assets/ecos/"):
			tex_enfeite[caminho] = arte   # estas já vêm com os tamanhos menores prontos: a aba da loja abre sem engasgo
			return arte
		var img := arte.get_image()
		if img.is_compressed():
			img.decompress()
		img.generate_mipmaps()
		tex_enfeite[caminho] = ImageTexture.create_from_image(img)
	return tex_enfeite[caminho]


# Auras e molduras: no máximo uma arte nova por quadro, para a aba da loja que mostra muitas abrir sem engasgo (null = ainda não chegou).
var arte_quadro := -1
func arte_aos_poucos(caminho: String) -> Texture2D:
	if not tex_enfeite.has(caminho):
		if arte_quadro == Engine.get_process_frames():
			return null
		arte_quadro = Engine.get_process_frames()
	return tex_de(caminho)


# De quem são os passos na luta: cada skin esculpida tem os seus, e sem skin valem os do Kravenox original (25/12: até então, quem
# não tinha skin ainda via o boneco antigo, em pontos). "" = usa o desenho antigo.
func tira_da_skin(sk: String) -> String:
	var nome := sk if sk in SKINS_3D else "original"
	return nome if enfeites()["skins"].has(nome) else ""


# Um dos nove quadros da skin esculpida andando (8 = parado). u = pontos da tela por unidade da escultura
func passo_da_skin(sk: String, base: Vector2, u: float, quadro: int, virar: bool, mod := Color.WHITE) -> void:
	var q: Array = enfeites()["skins"].get(sk, {}).get("anda", [])
	if q.size() < 4:
		return
	var t := tex_de("res://assets/skins/%s/anda.png" % sk)
	if t == null:
		return
	var w := t.get_width() / 9.0
	var r := Rect2(q[0], q[1], q[2], q[3])
	r = Rect2(r.position * u / 100.0, r.size * u / 100.0)
	girar(base, 0.0, Vector2(-1.0 if virar else 1.0, 1.0))
	draw_texture_rect_region(t, r, Rect2(w * clampi(quadro, 0, 8), 0, w, t.get_height()), mod)
	soltar_giro()


# A corrida de quem luta ao lado do Kravenox, na forma ou no traje em uso: [nome da tira, [x, y, larg., alt., passo]]. O passo
# é quanto o corpo anda por quadro, em centésimos da unidade da escultura.
func tira_da_familia(id: String, n: int) -> Array:
	var tj := traje_de(id)
	var nome := "%s-%s" % [id, tj] if tj != "" else "%s-%d" % [id, n - 1]
	return [nome, enfeites().get("corre", {}).get(nome, [])]


func passo_da_familia(id: String, n: int, base: Vector2, u: float, quadro: int, virar: bool, mod := Color.WHITE) -> bool:
	var tira := tira_da_familia(id, n)
	var q: Array = tira[1]
	if q.size() < 5:
		return false
	var t := tex_de("res://assets/irmaos/corre/%s.png" % tira[0])
	if t == null:
		return false
	var w := t.get_width() / 9.0
	girar(base, 0.0, Vector2(-1.0 if virar else 1.0, 1.0))
	draw_texture_rect_region(t, Rect2(q[0] * u / 100.0, q[1] * u / 100.0, q[2] * u / 100.0, q[3] * u / 100.0), Rect2(w * clampi(quadro, 0, 8), 0, w, t.get_height()), mod)
	soltar_giro()
	return true


func mascote_atual() -> String:
	var m := str(prog.get("mascote", ""))
	return m if m != "" and item_loja(m).get("tipo", "") == "mascote" and tem(m) else ""


func desenhar_mascote(id: String, p: Vector2, lado: float) -> void:
	var it := item_loja(id)
	if it.is_empty():
		return
	brilho_suave(p, lado * 0.9, it["cor"], 0.55 + 0.12 * sin(tempo * 2.1))
	var bate := Vector2.ONE   # quem voa bate as asas; o resto só flutua
	if id == "mascote_corvo":
		bate = Vector2(1.0 - 0.04 * sin(tempo * 8.0), 1.0 + 0.10 * sin(tempo * 8.0))
	elif id == "mascote_livrovazio":
		bate = Vector2(1.0 - 0.09 * sin(tempo * 6.0), 1.0 + 0.12 * sin(tempo * 6.0))
	girar(p, 0.05 * sin(tempo * 1.3), bate)
	draw_texture_rect(tex_de("res://assets/mascotes/%s.png" % id.trim_prefix("mascote_")), Rect2(-lado / 2, -lado / 2, lado, lado), false)
	soltar_giro()


func caminho_atual() -> String:
	var c := str(prog.get("caminho", ""))
	return c if CAMINHOS.has(c) and tem(c) else ""


func traje_de(quem: String) -> String:
	var d = prog.get("trajes", {})
	var t := str(d.get(quem, "")) if d is Dictionary else ""
	return t if t != "" and tem("traje_%s_%s" % [quem, t]) else ""


func desenhar_traje(nome: String, base: Vector2, u: float, mod := Color.WHITE, vira := false, pequena := false, giro := 0.0) -> void:
	var q: Array = enfeites()["trajes"].get(nome, [])
	if q.size() < 4:
		return
	girar(base, giro, Vector2(-1 if vira else 1, 1))
	draw_texture_rect(tex_de("res://assets/trajes/%s%s.png" % [nome, "-p" if pequena else ""]), Rect2(q[0] * u / 100.0, q[1] * u / 100.0, q[2] * u / 100.0, q[3] * u / 100.0), false, mod)
	soltar_giro()


# A figura da família na luta e no início: com o traje escolhido ou na forma que conquistou
func figura_da_familia(id: String, n: int, base: Vector2, u: float, mod := Color.WHITE, vira := false, pequena := false, giro := 0.0) -> void:
	var tj := traje_de(id)
	if tj != "":
		desenhar_traje("%s-%s" % [id, tj], base, u, mod, vira, pequena, giro)
	else:
		figura_irmao(id, n, base, u, mod, vira, pequena, giro)


var rol_loja := 0.0


func bau_loja_pronto() -> bool:
	return prog.get("bau_loja", "") != hoje()


# Baú do Dia da loja: grátis, uma vez por dia.
func abrir_bau_loja() -> void:
	if not bau_loja_pronto():
		popup = {"titulo": "BAÚ DO DIA", "texto": "Já aberto hoje. Volte amanhã para outro!"}
		return
	prog["bau_loja"] = hoje()
	var w := mundo_de(int(prog["liberado"]))
	var sorte := randf()
	var visuais := LOJA_ITENS.filter(func(it): return it["tipo"] in ["aura", "moldura"] and not it.get("exclusivo", false) and not tem(it["id"]))   # as do Passe e dos eventos não saem aqui
	if sorte < 0.05 and not visuais.is_empty():
		var it: Dictionary = visuais.pick_random()
		var c: Dictionary = prog.get("compras", {})
		c[it["id"]] = "bau"
		prog["compras"] = c
		salvar()
		som("chefe")
		popup = {"titulo": "BAÚ DO DIA: RARO!", "texto": tx("Você ganhou %s! Use na Loja.") % tx(it["nome"]), "item": it["id"]}
	elif sorte < 0.15:
		ganhar(3 * (6 + w), "BAÚ DO DIA: MONTE GRANDE!")
	elif sorte < 0.40:
		prog["furia_presente"] = int(prog.get("furia_presente", 0)) + 1
		salvar()
		som("nivel")
		popup = {"titulo": "BAÚ DO DIA", "texto": "Fúria pela metade na próxima partida!"}
	else:
		ganhar(6 + w, "BAÚ DO DIA")


func icone_moldura(c: Vector2, lado: float, cor: Color, id := "", poder := "garras") -> void:
	var m := Vector2(lado, lado)
	brilho_suave(c, lado * 0.8, cor, 0.9)
	draw_texture_rect(textura_laje(false), Rect2(c - m / 2, m), false)
	if id != "" and arte_aos_poucos("res://assets/molduras/%s.png" % id) != null:
		icone(poder, c + Vector2(0, -lado * 0.02), lado / 96.0)
		desenhar_moldura(id, Rect2(c - m / 2, m).grow(1))
	else:
		caixa(Rect2(c - m / 2 + Vector2(1, 1), m - Vector2(2, 2)), Color(0, 0, 0, 0), 5, 3, cor, false)


# ============================================================ a loja (refeita em 25/12)
# O Rone: "tem que acertar a loja, valores, passes... colocar novidades de skin". Era uma lista comprida com miniaturas
# escuras. Agora tem vitrine, cartas com a arte grande e a ficha de cada item, com o Kravenox andando como na luta.
# Um lugar só diz o que aparece e onde (blocos_loja): o desenho e o toque leem dali.
const ABAS_LOJA := [["vitrine", "Vitrine"], ["skins", "Skins"], ["familia", "Família"], ["mascotes", "Mascotes"], ["mais", "Mais"]]
const TOPO_LOJA := 168.0
const SKINS_DO_BAU := ["gelo", "ouro", "sombrio", "brasa"]   # também saem de graça nos baús das fases
const SKIN_PADRAO := {"id": "", "nome": "Kravenox", "preco": "", "tipo": "skin", "skin": "", "cor": Color8(255, 60, 44), "desc": "como ele acordou"}
var vende: bool = COMPRAS_LIGADAS
var aba_loja := "vitrine"
var ficha := {}        # o item aberto em tela cheia: {"id", "t"}
var cache_loja := {}


func aba_da_tela() -> String:
	return "skins" if tela == "colecao" else aba_loja


func topo_da_loja() -> float:
	return TOPO_MUNDOS + 2.0 if tela == "colecao" else TOPO_LOJA


func rol_da_loja() -> float:
	return rol_de("colecao") if tela == "colecao" else rol_loja


# Dinheiro de verdade: só com a loja do celular respondendo. No teste do dono, a compra é de mentira.
func compras_ligadas() -> bool:
	return teste_da_loja() or vende and cobranca != null and cobranca.existe()


func a_venda(it: Dictionary) -> bool:
	return preco_tabela(it) != "" and (str(it["preco"]).begins_with("R$") or voltou(it["id"]))


# Três meses depois do fim de uma temporada, o que era da trilha paga volta avulso à loja, e a skin da trilha grátis passa a sair
# nos baús, de graça. Assim ninguém fica sem, e a loja tem novidade todo mês sem precisar de versão nova.
const VOLTA_DIAS := 90
const AVULSO := {"skin": "R$ 6,90", "traje": "R$ 4,90", "mascote": "R$ 3,90", "aura": "R$ 2,90", "moldura": "R$ 1,90"}
var do_passe := {}   # id do item -> [temporada, trilha]


func veio_do_passe(id: String) -> Array:
	if do_passe.is_empty():
		for t in TEMPORADAS.size():
			for tr in ["gratis", "pago"]:
				for n in TEMPORADAS[t][tr]:
					if TEMPORADAS[t][tr][n].has("item"):
						do_passe[TEMPORADAS[t][tr][n]["item"]] = [t + 1, tr]
	return do_passe.get(id, [])


func temporada_passou(id: String) -> bool:
	return not veio_do_passe(id).is_empty() and int(veio_do_passe(id)[0]) <= temporada_idx()


func dia_da_volta(id: String) -> String:
	var v := veio_do_passe(id)
	return "" if v.is_empty() else Time.get_date_string_from_unix_time((PASSE_INICIO_DIA + int(v[0]) * PASSE_DIAS + VOLTA_DIAS) * 86400)


func voltou(id: String) -> bool:
	return dia_da_volta(id) != "" and hoje() >= dia_da_volta(id)


# O preço da nossa tabela; "" = não se vende nem vai se vender
func preco_tabela(it: Dictionary) -> String:
	if str(it.get("preco", "")).begins_with("R$"):
		return it["preco"]
	var v := veio_do_passe(str(it.get("id", "")))
	if v.is_empty() or v[1] == "gratis":
		return ""
	return "R$ 9,90" if it.get("raro", false) else str(AVULSO.get(it["tipo"], ""))


func skins_do_bau() -> Array:
	veio_do_passe("")
	return SKINS_DO_BAU + do_passe.keys().filter(func(id): return do_passe[id][1] == "gratis" and id.begins_with("skin_") and voltou(id)).map(func(id): return id.trim_prefix("skin_"))


func data_curta(d: String) -> String:
	var p := d.split("-")
	if p.size() < 3:
		return d
	return "%d/%d" % [int(p[2]), int(p[1])] if idioma == "pt" else "%s %d" % [["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][clampi(int(p[1]) - 1, 0, 11)], int(p[2])]


# No site, o que é pago aparece como "Em breve"; no app das lojas, só com a compra ligada (a Apple recusa o que não funciona)
func mostra_venda() -> bool:
	return compras_ligadas() or pago_visivel


# Dá para ganhar jogando: skins nos baús das fases, auras e molduras no Baú do Dia
func de_graca(it: Dictionary) -> bool:
	return it["tipo"] == "skin" and it["skin"] in skins_do_bau() or it["tipo"] in ["aura", "moldura"] and not it.get("exclusivo", false)


func e_meu(it: Dictionary) -> bool:
	return it["id"] == "" or tem(it["id"])


func lancado(it: Dictionary) -> bool:
	return hoje() >= str(it.get("desde", ""))


func novo_na_loja(it: Dictionary) -> bool:
	var d := str(it.get("desde", dia_da_volta(it["id"]) if a_venda(it) else ""))
	return d != "" and lancado(it) and Time.get_unix_time_from_datetime_string(hoje()) - Time.get_unix_time_from_datetime_string(d) < 30 * 86400


func visivel_na_loja(it: Dictionary) -> bool:
	if e_meu(it):
		return true
	if int(it.get("temp", 0)) > temporada_idx() + 1 or not lancado(it):
		return false
	return not a_venda(it) and it["preco"] != "Pacote" or mostra_venda() or de_graca(it)


func da_loja(tipos: Array, filtro := Callable()) -> Array:
	return LOJA_ITENS.filter(func(it): return it["tipo"] in tipos and visivel_na_loja(it) and (not filtro.is_valid() or filtro.call(it)))


# O preço que a loja do celular informou, na moeda da pessoa; sem ela, o da nossa tabela
var precos_loja := {}


func preco_de(id: String, tabela: String) -> String:
	return str(precos_loja.get(produto_de(id), tabela))


# O que o botão de um item diz: [texto, cor, aceso]
func estado_item(it: Dictionary) -> Array:
	if e_meu(it):
		if it["tipo"] == "conforto":
			return ["Ativo", VERDE, true]
		if it["tipo"] == "pacote" and it["id"] != "apoiador":
			return ["É seu", VERDE, true]
		return ["Em uso" if usando(it) else "Usar", VERDE, not usando(it)]
	if a_venda(it) and compras_ligadas():
		return [preco_de(it["id"], preco_tabela(it)), OURO, true]
	if de_graca(it):
		return ["Nos baús" if it["tipo"] == "skin" else "Baú do Dia", CINZA, true]
	if a_venda(it):
		return ["Em breve", CINZA, true]
	if temporada_passou(it["id"]):
		return [tx("Volta %s") % data_curta(dia_da_volta(it["id"])), CINZA, true]
	return [it["preco"], CINZA, true]


func destaques() -> Array:
	var l := da_loja(["skin"], func(it): return it.get("raro", false) and a_venda(it))
	l.sort_custom(func(a, b): return (0 if tem(a["id"]) else 1) > (0 if tem(b["id"]) else 1) if tem(a["id"]) != tem(b["id"]) else str(a.get("desde", "")) > str(b.get("desde", "")))
	return l.slice(0, 4).map(func(it): return it["id"])


func destaque_atual(ids: Array) -> String:
	return ids[int(tempo / 5.0) % ids.size()]


func blocos_loja() -> Array:
	var q := Engine.get_process_frames()
	var aba := aba_da_tela()
	if cache_loja.get("q", -1) == q and cache_loja.get("aba", "") == aba:
		return cache_loja["l"]
	var l := []
	var y := 10.0
	var larg := LARG - 28.0
	match aba:
		"vitrine":
			var d := destaques()
			if not d.is_empty():
				l.append({"t": "destaque", "r": Rect2(14, y, larg, 244), "ids": d})
				y += 256
			if temporada_ativa() and aparece("passe"):
				l.append({"t": "passe", "r": Rect2(14, y, larg, 126)})
				y += 138
			l.append({"t": "bau", "r": Rect2(14, y, larg, 62)})
			y += 76
			for it in da_loja(["pacote"], func(x): return not tem(x["id"]) or x["id"] == "apoiador"):
				l.append({"t": "pacote", "r": Rect2(14, y, larg, 146), "it": it})
				y += 158
			y = grade(l, y, "Acabou de chegar", da_loja(["mascote", "caminho", "traje", "skin"], func(it): return a_venda(it) and novo_na_loja(it) and not it["id"] in d))
		"skins":
			var padrao := [SKIN_PADRAO]
			y = grade(l, y, "" if tela == "colecao" else "Lendárias", (padrao if tela == "colecao" else []) + da_loja(["skin"], func(it): return it.get("raro", false) and (it["preco"] != "Passe" or a_venda(it))))
			y = grade(l, y, "Esculpidas", ([] if tela == "colecao" else padrao) + da_loja(["skin"], func(it): return it["skin"] in SKINS_DO_BAU))
			y = grade(l, y, "De temporadas passadas", da_loja(["skin"], func(it): return it["preco"] == "Passe" and a_venda(it) and not it.get("raro", false)))
			y = grade(l, y, "Do Passe do Cisma", da_loja(["skin"], func(it): return it["preco"] == "Passe" and not a_venda(it)))
			y = grade(l, y, "De conquista, evento e festa", da_loja(["skin"], func(it): return it["preco"] in ["Conquista", "Evento", "Festa", "Beta"]))
		"familia":
			y = grade(l, y, "Trajes", da_loja(["traje"]), 210.0)
			l.append({"t": "nota", "r": Rect2(24, y, larg - 20, 62), "txt": "As dez formas de cada um se ganham jogando. O traje muda só a aparência, na luta e na tela inicial."})
			y += 70
			l.append({"t": "irmaos", "r": Rect2(LARG / 2 - 130, y, 260, 46)})
			y += 58
		"mascotes":
			y = grade(l, y, "Eles seguem o Kravenox", da_loja(["mascote"]))
			l.append({"t": "nota", "r": Rect2(24, y, larg - 20, 44), "txt": "Todos saíram das páginas do livro. São só companhia: não lutam."})
			y += 56
		"mais":
			y = grade(l, y, "Caminhos", da_loja(["caminho"]))
			y = grade(l, y, "Auras", da_loja(["aura"]), 168.0)
			y = grade(l, y, "Molduras dos poderes", da_loja(["moldura"]), 168.0)
			y = grade(l, y, "Conforto", da_loja(["conforto"]), 168.0)
			if compras_ligadas():
				l.append({"t": "restaurar", "r": Rect2(LARG / 2 - 130, y, 260, 46)})
				y += 58
			if teste_da_loja():
				l.append({"t": "limpar_teste", "r": Rect2(LARG / 2 - 130, y, 260, 46)})
				y += 58
	cache_loja = {"q": q, "aba": aba, "l": l, "alt": y}
	return l


func grade(l: Array, y: float, titulo: String, itens: Array, alto := 190.0) -> float:
	if itens.is_empty():
		return y
	if titulo != "":
		l.append({"t": "titulo", "r": Rect2(14, y, LARG - 28, 26), "txt": titulo})
		y += 34
	var w := (LARG - 28 - 16) / 3.0
	for i in itens.size():
		l.append({"t": "carta", "r": Rect2(14 + (i % 3) * (w + 8), y + floorf(i / 3.0) * (alto + 8), w, alto), "it": itens[i]})
	return y + ceilf(itens.size() / 3.0) * (alto + 8) + 10


func rol_loja_max() -> float:
	if not ficha.is_empty():
		return 0.0
	blocos_loja()
	return maxf(0.0, topo_da_loja() + float(cache_loja["alt"]) + 6 - (ALT - 84))


func colecao_max() -> float:
	return rol_loja_max()


func ret_aba_loja(i: int) -> Rect2:
	var w := (LARG - 20.0) / ABAS_LOJA.size()
	return Rect2(10 + i * w, 122, w - 4, 38)


func clique_loja(p: Vector2) -> void:
	if not ficha.is_empty():
		clique_ficha(p)
		return
	if tela == "loja":
		for i in ABAS_LOJA.size():
			if ret_aba_loja(i).grow(3).has_point(p):
				aba_loja = ABAS_LOJA[i][0]
				rol_loja = 0.0
				som("toque")
				return
	if p.y < topo_da_loja() or p.y > ALT - 84:
		return
	var q := p + Vector2(0, rol_da_loja() - topo_da_loja())
	for b in blocos_loja():
		if not (b["r"] as Rect2).has_point(q):
			continue
		match b["t"]:
			"destaque":
				abrir_ficha(destaque_atual(b["ids"]))
			"passe":
				ir_para("passe")
			"bau":
				abrir_bau_loja()
			"irmaos":
				ir_para("irmaos")
			"pacote":
				abrir_ficha(b["it"]["id"])
			"carta":
				var it: Dictionary = b["it"]
				if e_meu(it) and it["tipo"] != "conforto":
					usar_item(it, not usando(it) or it["tipo"] == "skin")   # a skin troca; o resto liga e desliga
					som("gema")
					salvar()
				else:
					abrir_ficha(it["id"])
			"restaurar":
				restaurar_compras()
			"limpar_teste":
				prog["compras_teste"] = {}
				salvar()
				popup = {"titulo": "TESTE DA LOJA", "texto": "As compras de mentira foram apagadas."}
		return


# ---- desenho
func desenhar_loja_apoiador() -> void:
	if not ficha.is_empty():
		desenhar_ficha()
		desenhar_popup()
		return
	desenhar_fundo(0.74)
	if tela == "loja":
		rol_loja = clampf(rol_loja, 0.0, rol_loja_max())
	var topo := topo_da_loja()
	var desce := topo - rol_da_loja()
	for b in blocos_loja():
		var r: Rect2 = b["r"]
		r.position.y += desce
		if r.end.y < topo - 14 or r.position.y > ALT - 76:
			continue   # fora da tela: não gasta desenho
		match b["t"]:
			"destaque":
				desenhar_destaque(r, b["ids"])
			"passe":
				desenhar_bloco_passe(r)
			"bau":
				desenhar_bau_loja(r)
			"pacote":
				desenhar_pacote(r, b["it"])
			"carta":
				desenhar_carta(r, b["it"])
			"titulo":
				escrever_esq(b["txt"], r.position + Vector2(4, 20), 17, OURO, fonte_titulo)
				var wt := fonte_titulo.get_string_size(tx(b["txt"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
				draw_line(r.position + Vector2(wt + 16, 14), Vector2(r.end.x - 4, r.position.y + 14), Color(OURO, 0.28), 1.5)
			"nota":
				texto_quebrado(b["txt"], r.position, r.size.x, 14, Color8(206, 198, 216), 4, true)
			"irmaos":
				botao_ic(r, "Ver a família", ROXO, "irmaos")
			"restaurar":
				botao(r, "Restaurar compras", CINZA)
			"limpar_teste":
				botao(r, "Apagar compras de teste", VERMELHO)
	# topo fixo, por cima da lista que rola
	draw_rect(Rect2(0, TELA.position.y, LARG, topo - 5 - TELA.position.y), Color8(16, 12, 22))
	degrade(Rect2(0, topo - 5, LARG, 14), Color8(16, 12, 22), Color(0.06, 0.05, 0.09, 0.0))
	if tela == "colecao":
		var l := lista_skins()
		cabecalho("SKINS", tx("%d de %d skins · toque para usar") % [l.filter(func(s): return s == "" or tem("skin_" + s)).size(), l.size()])
	else:
		cabecalho("LOJA", "Só visual e conforto: nada aqui deixa o Kravenox mais forte.")
		for i in ABAS_LOJA.size():
			var ra := ret_aba_loja(i)
			var ativa: bool = ABAS_LOJA[i][0] == aba_loja
			placa9("cartao_ouro" if ativa else "cartao", ra, 14, Color.WHITE if ativa else Color(0.78, 0.76, 0.84))
			escrever_caber(ABAS_LOJA[i][1], ra.get_center(), 15, OURO if ativa else Color8(214, 206, 224), ra.size.x - 10)
	seta_de_mais()
	if teste_da_loja():
		escrever("teste do dono: as compras são de mentira", Vector2(LARG / 2, ALT - 92), 12, Color8(255, 200, 120), true)
	desenhar_abas()
	desenhar_popup()


func desenhar_colecao() -> void:
	desenhar_loja_apoiador()


func clique_colecao(p: Vector2) -> void:
	clique_loja(p)


# A arte de um item, centrada em c, dentro de um quadrado de lado "lado"
func arte_do_item(it: Dictionary, c: Vector2, lado: float) -> void:
	match it["tipo"]:
		"skin":
			desenhar_arte_skin(it["skin"], c + Vector2(0, lado * 0.49), lado * 0.93, true)
		"traje":
			var q: Array = enfeites()["trajes"].get("%s-%s" % [it["quem"], it["traje"]], [0, -640, 500, 640])
			var u := lado * 0.98 / (-float(q[1]) / 100.0)
			desenhar_traje("%s-%s" % [it["quem"], it["traje"]], c + Vector2(0, lado * 0.49), u, Color.WHITE, false, lado < 150)
		"mascote":
			desenhar_mascote(it["id"], c + Vector2(0, sin(tempo * 1.8 + c.x * 0.03) * lado * 0.03), lado * 0.88)
		"caminho":
			draw_texture_rect_region(tex_do_caminho(it["id"]), Rect2(c - Vector2(lado, lado) * 0.60, Vector2(lado, lado) * 1.20), Rect2(0, 0, 320, 320))
		"aura":
			var id_a: String = str(it["id"]).trim_prefix("aura_")
			var pe_a := c + Vector2(0, lado * 0.36)
			desenhar_aura(id_a, pe_a, lado * 0.80, false)
			desenhar_arte_skin("", pe_a, lado * 0.76, true)
			desenhar_aura(id_a, pe_a, lado * 0.80, true)
		"moldura":
			icone_moldura(c, lado * 0.62, it["cor"], str(it["id"]).trim_prefix("moldura_"))
			icone_ui("garras", c, lado * 0.40)
		"conforto":
			brilho_suave(c, lado * 0.6, OURO, 0.8)
			icone_ui("tempo2", c - Vector2(0, lado * 0.10), lado * 0.56)
			escrever("4×", c + Vector2(0, lado * 0.34), int(lado * 0.24), OURO, true, fonte_titulo)
		"eco":
			desenhar_eco("estelar", c, lado * 0.9)
		"pacote":
			var m := miolo_do_pacote(it)
			arte_do_item(m[0], c, lado)


func tex_do_caminho(id: String) -> Texture2D:
	return tex_de("res://assets/lajes/mundo-%02d.png" % int(CAMINHOS[id][0]))


# O que vem em cada pacote, para mostrar
func miolo_do_pacote(it: Dictionary) -> Array:
	var l: Array = it.get("itens", []).map(func(x): return item_loja(x))
	if it["id"] == "apoiador":
		l += [{"id": "coroa", "nome": "Aura Coroa Rubra", "tipo": "aura", "cor": Color8(255, 70, 50)}, {"id": "ouro", "nome": "Moldura dourada", "tipo": "moldura", "cor": OURO}, {"id": "eco", "nome": "Eco Estelar", "tipo": "eco", "cor": BRANCO}]
	return l


func preco_num(p: String) -> float:
	return float(p.trim_prefix("R$ ").replace(".", "").replace(",", ".")) if p.begins_with("R$") else 0.0


# Quanto se economiza num pacote, em relação às mesmas coisas compradas uma a uma (0 = alguma só existe no pacote)
func desconto_do_pacote(it: Dictionary) -> int:
	var soma := 0.0
	for x in it.get("itens", []):
		var v := preco_num(preco_tabela(item_loja(x)))
		if v <= 0:
			return 0
		soma += v
	return int(round((1.0 - preco_num(it["preco"]) / soma) * 100.0)) if soma > 0 else 0


func nome_curto(it: Dictionary) -> String:
	var n := tx(it["nome"])
	if it["tipo"] == "skin" and it["id"] != "":
		n = n.replace("Kravenox, o ", "").replace("Kravenox, the ", "").replace("Kravenox, ", "").replace("Kravenox ", "").trim_prefix("de ").trim_prefix("do ").trim_prefix("da ").replace(" Kravenox", "")
	elif it["tipo"] == "aura":
		n = n.trim_prefix("Aura ").trim_prefix("do ").trim_prefix("da ").trim_prefix("de ").trim_prefix("das ").replace(" Aura", "")
	elif it["tipo"] == "moldura":
		n = n.trim_prefix("Moldura ").trim_prefix("do ").trim_prefix("da ").trim_prefix("de ").trim_prefix("das ").replace(" Frame", "")
	if idioma == "en":
		n = n.trim_prefix("of the ").trim_prefix("of ")
	return n.substr(0, 1).to_upper() + n.substr(1)


func etiqueta_nova(p: Vector2, t := "NOVO") -> void:
	var w := fonte.get_string_size(tx(t), HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + 14
	draw_colored_polygon(PackedVector2Array([p, p + Vector2(w, 0), p + Vector2(w - 5, 9), p + Vector2(w, 18), p + Vector2(0, 18)]), Color8(196, 34, 40))
	escrever_esq(t, p + Vector2(6, 13), 11, BRANCO)


func botao_da_carta(r: Rect2, est: Array, tam := 14) -> void:
	match est[1]:
		OURO:
			placa9("botao_ouro", r, 14)
		VERDE:
			placa9("botao_verde", r, 14, Color.WHITE if est[2] else Color(0.62, 0.72, 0.66))
		_:
			placa9("botao_cinza", r, 14, Color(0.80, 0.78, 0.86))
	escrever_caber(est[0], r.get_center() + Vector2(0, -1), tam, BRANCO if est[1] != CINZA else Color8(222, 214, 232), r.size.x - 12)


func desenhar_carta(r: Rect2, it: Dictionary) -> void:
	var cor: Color = it["cor"]
	var uso := e_meu(it) and usando(it) if it["id"] != "" else skin_atual() == ""
	var raro: bool = it.get("raro", false)
	caixa(r, Color(0.075, 0.055, 0.105, 0.97), 10, 2 if uso or raro else 1, OURO if uso else (Color(cor.lerp(OURO, 0.45), 0.9) if raro else Color(cor, 0.42)), true, 4)
	var ra := Rect2(r.position + Vector2(5, 5), Vector2(r.size.x - 10, r.size.y - 66))
	degrade(ra, Color(cor, 0.02), Color(cor, 0.30 if raro else 0.20))
	brilho_suave(ra.get_center() + Vector2(0, 6), r.size.x * 0.44, cor, 0.55 if raro else 0.38)
	arte_do_item(it, ra.get_center() + Vector2(0, 2), ra.size.y - 6)
	degrade(Rect2(ra.position.x, ra.end.y - 16, ra.size.x, 16), Color(0.075, 0.055, 0.105, 0.0), Color(0.075, 0.055, 0.105, 0.9))
	escrever_caber(nome_curto(it), Vector2(r.get_center().x, r.end.y - 48), 14, Color8(255, 236, 200) if raro else BRANCO, r.size.x - 12)
	botao_da_carta(Rect2(r.position.x + 10, r.end.y - 35, r.size.x - 20, 27), ["Em uso", VERDE, false] if uso and it["id"] == "" else estado_item(it))
	if novo_na_loja(it) and not e_meu(it):
		etiqueta_nova(r.position + Vector2(-2, 8), "DE VOLTA" if voltou(it["id"]) else "NOVO")


func desenhar_destaque(r: Rect2, ids: Array) -> void:
	var it := item_loja(destaque_atual(ids))
	var f := fmod(tempo, 5.0)
	var a := clampf(minf(f, 5.0 - f) * 4.0, 0.0, 1.0) if ids.size() > 1 else 1.0
	var cor: Color = it["cor"]
	cobrir(arte_mundo(int(it.get("mundo", 1))), r, Color(0.78, 0.76, 0.84))
	var esc := Color(0.035, 0.02, 0.06)
	draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([Color(esc, 0.94), Color(esc, 0.12), Color(esc, 0.40), Color(esc, 0.97)]))
	var c := Vector2(r.end.x - 116, r.end.y - 14)
	brilho_suave(c - Vector2(0, 104), 160, cor, 0.95 * a)
	sombra_chao(c, 78)
	desenhar_arte_skin(it["skin"], c + Vector2(26 * (1 - a), 0), 200, true)
	if a < 1:
		draw_rect(Rect2(r.position + Vector2(r.size.x * 0.46, 0), Vector2(r.size.x * 0.54, r.size.y)), Color(esc, 0.75 * (1 - a)))
	var x := r.position.x + 20
	escrever_esq(tx("LENDÁRIA") + (" · " + tx("NOVA") if novo_na_loja(it) else ""), Vector2(x, r.position.y + 34), 12, Color(cor.lightened(0.35), a), fonte_titulo)
	var ln := linhas_do_texto(tx(it["nome"]), 176, 26)
	for k in ln.size():
		draw_string_outline(fonte_titulo, Vector2(x, r.position.y + 68 + k * 30), ln[k], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 6, Color(0, 0, 0, 0.8 * a))
		draw_string(fonte_titulo, Vector2(x, r.position.y + 68 + k * 30), ln[k], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(1.0, 0.94, 0.80, a))
	texto_quebrado(it["desc"], Vector2(x, r.position.y + 78 + (ln.size() - 1) * 30), 206, 14, Color(0.90, 0.86, 0.94, a), 4)
	botao_da_carta(Rect2(x - 4, r.end.y - 54, 150, 40), estado_item(it), 18)
	if ids.size() > 1:
		for k in ids.size():
			draw_circle(Vector2(x + 164 + k * 14, r.end.y - 34), 3.6 if ids[k] == it["id"] else 2.6, OURO if ids[k] == it["id"] else Color(1, 1, 1, 0.4), true, -1.0, true)
	caixa(r.grow(1), Color(0, 0, 0, 0), 5, 3, OURO, false)


# As coisas mais bonitas da temporada, para a vitrine do Passe
func premios_da_vitrine() -> Array:
	var d := temporada_def()
	var l := []
	for tr in ["pago", "gratis"]:
		if tr == "pago" and not temporada_tem_pago():
			continue
		for n in d[tr]:
			var id := str(d[tr][n].get("item", ""))
			if id != "" and item_loja(id)["tipo"] in ["skin", "traje", "mascote"]:
				l.append(item_loja(id))
	return l.slice(0, 6)


func desenhar_bloco_passe(r: Rect2) -> void:
	caixa(r, Color8(36, 20, 54), 12, 2, Color8(190, 120, 255), true, 4)
	brilho_suave(r.position + Vector2(44, 40), 60, ROXO, 0.8)
	icone_ui("passe", r.position + Vector2(42, 36), 52)
	escrever_esq("Passe do Cisma", r.position + Vector2(80, 32), 19, OURO, fonte_titulo)
	escrever_esq(encurtar(tx(temporada_def()["nome"]), fonte, 13, 240), r.position + Vector2(80, 52), 13, Color8(214, 200, 236))
	var l := premios_da_vitrine()
	var w := minf(66.0, (r.size.x - 150) / maxf(1, l.size()))
	for i in l.size():
		arte_do_item(l[i], Vector2(r.position.x + 34 + i * w, r.end.y - 34), 62)
	var est := ["É seu", VERDE, true] if passe_pago() else (([preco_de(id_do_passe(), PASSE_PRECO), OURO, true] if compras_ligadas() else ["Ver", OURO, true]))
	botao_da_carta(Rect2(r.end.x - 118, r.end.y - 50, 106, 38), est, 17)
	if passe_tem_premio():
		selo(r.position + Vector2(r.size.x - 8, 6), 22)


func desenhar_pacote(r: Rect2, it: Dictionary) -> void:
	var cor: Color = it["cor"]
	caixa(r, Color(cor.darkened(0.86), 0.98), 12, 2, Color(cor, 0.85), true, 4)
	degrade(Rect2(r.position + Vector2(6, r.size.y * 0.42), Vector2(r.size.x - 12, r.size.y * 0.58 - 6)), Color(cor, 0.0), Color(cor, 0.20))
	escrever_esq(it["nome"], r.position + Vector2(18, 30), 18, Color8(255, 232, 186), fonte_titulo)
	texto_quebrado(it["desc"], r.position + Vector2(18, 37), r.size.x - 104, 13, Color8(214, 206, 224), 2)
	var m := miolo_do_pacote(it)
	for i in m.size():
		arte_do_item(m[i], Vector2(r.position.x + 48 + i * minf(74.0, 280.0 / m.size()), r.end.y - 42), 70)
	var ds := desconto_do_pacote(it)
	if ds > 0 and not tem(it["id"]):
		var cs := r.position + Vector2(r.size.x - 40, 34)
		draw_circle(cs, 25, Color8(196, 34, 40), true, -1.0, true)
		draw_arc(cs, 25, 0, TAU, 36, Color8(255, 214, 128), 2, true)
		escrever("-%d%%" % ds, cs, 15, BRANCO, true)
	botao_da_carta(Rect2(r.end.x - 130, r.end.y - 50, 118, 38), estado_item(it), 17)


func desenhar_bau_loja(r: Rect2) -> void:
	var pronto := bau_loja_pronto()
	caixa(r, Color8(40, 30, 16) if pronto else Color(0.06, 0.05, 0.08, 0.93), 10, 2 if pronto else 1, OURO if pronto else PEDRA_BORDA, true, 4)
	var c := r.position + Vector2(38, 31)
	if pronto:
		brilho_suave(c, 44, OURO, 1.0 + 0.3 * sin(tempo * 4))
	icone_ui("baus", c - Vector2(0, absf(sin(tempo * 3)) * 3 if pronto else 0.0), 46, Color.WHITE if pronto else Color(0.55, 0.52, 0.6))
	escrever_esq("Baú do Dia · grátis", r.position + Vector2(76, 26), 16, OURO, fonte_titulo)
	escrever_esq("Toque para abrir!" if pronto else "Aberto hoje · volte amanhã", r.position + Vector2(76, 48), 13, BRANCO if pronto else CINZA)
	if not skins_faltando().is_empty():
		escrever_esq(tx("Baús das fases: %d%% de skin") % chance_skin(), r.position + Vector2(r.size.x - 12 - fonte.get_string_size(tx("Baús das fases: %d%% de skin") % chance_skin(), HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x, 48), 12, Color8(255, 220, 150))
	if pronto:
		selo(r.position + Vector2(r.size.x - 10, 8), 22)


# ---- a ficha: um item em tela cheia
const TIPO_DO_ITEM := {"skin": "SKIN", "traje": "TRAJE", "mascote": "MASCOTE", "caminho": "CAMINHO", "aura": "AURA", "moldura": "MOLDURA", "conforto": "CONFORTO", "pacote": "PACOTE"}


func abrir_ficha(id: String) -> void:
	ficha = {"id": id, "t": 0.0}
	som("gema")


func ret_ficha(qual: String) -> Rect2:
	if qual == "voltar":
		return Rect2(6, 6, 68, 62)
	return Rect2(44, ALT - 88, LARG - 88, 62)


func clique_ficha(p: Vector2) -> void:
	if ret_ficha("voltar").has_point(p):
		ficha = {}
		som("toque")
		return
	if not ret_ficha("agir").grow(4).has_point(p) or float(ficha["t"]) < 0.25:
		return
	var it := item_loja(ficha["id"])
	if e_meu(it):
		if it["tipo"] == "conforto" or it["tipo"] == "pacote" and it["id"] != "apoiador":
			return
		usar_item(it, not usando(it))
		som("gema")
		salvar()
	elif a_venda(it) and compras_ligadas():
		comprar(it["id"])
	elif it["preco"] == "Passe" and not a_venda(it) and not de_graca(it) and not temporada_passou(it["id"]):
		ir_para("passe")
	else:
		var t := "A venda começa quando o jogo chegar às lojas da Apple e do Google."
		if temporada_passou(it["id"]) and not a_venda(it):
			t = como_volta(it)
		elif de_graca(it):
			t = tx("Sai no baú que abre no fim de cada fase dos capítulos. Chance agora: %d%%. Cada baú sem skin aumenta a chance.") % chance_skin() if it["tipo"] == "skin" else tx("Pode sair no Baú do Dia, na Vitrine: é grátis e abre uma vez por dia.")
		elif it.get("exclusivo", false):
			t = str(it.get("como", "Exclusiva dos beta testers: abre com o código de presente (Ajustes → Código de presente)."))
		popup = {"titulo": tx(it["nome"]).to_upper(), "texto": t}


func como_volta(it: Dictionary) -> String:
	return tx("Volta nos baús, de graça, em %s." if veio_do_passe(it["id"])[1] == "gratis" else "Volta à loja em %s.") % data_curta(dia_da_volta(it["id"]))


# O Kravenox como aparece na luta, com uma skin qualquer
func boneco_na_luta(sk: String, base: Vector2, virar: bool, andado: float) -> void:
	if tira_da_skin(sk) != "":
		passo_da_skin(tira_da_skin(sk), base, 12.0, int(fmod(andado / 4.0, 8.0)), virar)
		return
	var nome := "kravenox-passo-%d" % (int(andado / 14.0) % 4)
	var t: Texture2D = tex[nome] if sk == "" else textura_skin(sk, nome)
	var s := t.get_size() * 68.0 / t.get_height()
	girar(base, 0.0, Vector2(-1.0 if virar else 1.0, 1.0))
	draw_texture_rect(t, Rect2(-s.x / 2, -s.y, s.x, s.y), false)
	soltar_giro()


func previa_na_luta(it: Dictionary, r: Rect2) -> void:
	caixa(r, Color(0.05, 0.035, 0.08, 0.86), 10, 1, Color(OURO, 0.35), true, 4)
	escrever_esq("Na luta", r.position + Vector2(12, 18), 12, Color8(222, 190, 130), fonte_titulo)
	var cam: Texture2D = tex_do_caminho(it["id"]) if it["tipo"] == "caminho" else (tex_do_caminho(caminho_atual()) if caminho_atual() != "" else tex_de("res://assets/lajes/mundo-%02d.png" % clampi(mundo_de(cap_atual()), 1, 19)))
	var n := 6
	var w := (r.size.x - 20) / n
	var u := w / 239.0
	var yc := r.end.y - w * 0.62
	for i in n:
		var c := Vector2(r.position.x + 10 + w * (i + 0.5), yc)
		draw_texture_rect_region(cam, Rect2(c - Vector2(160, 160) * u, Vector2(320, 320) * u), Rect2((i * 7 % 3) * 320, 0, 320, 320))
		if it["tipo"] == "moldura" and i % 2 == 1:
			icone(["garras", "raio", "espinhos"][i / 2], c + Vector2(0, -4), 0.8)
			desenhar_moldura(str(it["id"]).trim_prefix("moldura_"), Rect2(c - Vector2(w, w) * 0.49, Vector2(w, w) * 0.98))
	var vao := r.size.x - 90
	var g := fmod(tempo * 62.0, vao * 2)
	var vira := g > vao
	var p := Vector2(r.position.x + 45 + (vao * 2 - g if vira else g), yc - 6)
	if it["tipo"] == "traje":
		sombra_chao(p + Vector2(0, 28), 24, 0.5)
		desenhar_traje("%s-%s" % [it["quem"], it["traje"]], p + Vector2(0, 22 + 2 * sin(tempo * 2.6)), 11.6, Color.WHITE, vira, true, (-0.05 if vira else 0.05))
		return
	sombra_chao(p + Vector2(0, 30), 30)
	brilho_suave(p + Vector2(0, -4), 48, it["cor"] if it["tipo"] == "aura" else cor_forma(), 0.55)
	var au: String = str(it["id"]).trim_prefix("aura_") if it["tipo"] == "aura" else aura_atual()
	if au != "":
		desenhar_aura(au, p + Vector2(0, 27), 78, false)
	boneco_na_luta(it["skin"] if it["tipo"] == "skin" else skin_atual(), p + Vector2(0, 30), vira, g)
	if au != "":
		desenhar_aura(au, p + Vector2(0, 27), 78, true)
	if it["tipo"] == "mascote":
		desenhar_mascote(it["id"], p + Vector2(41 if vira else -41, -48 + sin(tempo * 2.3) * 5), 47)


func desenhar_ficha() -> void:
	ficha["t"] = float(ficha["t"]) + get_process_delta_time()
	var it := item_loja(ficha["id"])
	if it.is_empty():
		ficha = {}
		return
	var t: float = ficha["t"]
	var cor: Color = it["cor"]
	var raro: bool = it.get("raro", false)
	cobrir(fundo_do_mundo(int(it.get("mundo", clampi(mundo_de(cap_atual()), 1, 19)))), TELA, Color(0.60, 0.57, 0.66))
	draw_texture_rect(vinheta, TELA, false)
	degrade(Rect2(TELA.position.x, ALT * 0.50, TELA.size.x, ALT * 0.20), Color(0.035, 0.02, 0.06, 0.0), Color(0.035, 0.02, 0.06, 0.92))
	draw_rect(Rect2(TELA.position.x, ALT * 0.70, TELA.size.x, TELA.end.y - ALT * 0.70), Color(0.035, 0.02, 0.06, 0.92))
	sombra_do_topo(170)
	var base := Vector2(LARG / 2, ALT * 0.592)
	var alto := minf(ALT * 0.385, 400.0)
	var entra := 1.0 - pow(1.0 - clampf(t * 3.2, 0, 1), 3)
	if raro:
		# raios de luz girando devagar: só as lendárias
		var cr := base - Vector2(0, alto * 0.52)
		for k in 12:
			var g := tempo * 0.22 + k * TAU / 12
			draw_polygon(PackedVector2Array([cr, cr + Vector2.from_angle(g - 0.10) * 330, cr + Vector2.from_angle(g + 0.10) * 330]), PackedColorArray([Color(cor, 0.30 * entra), Color(cor, 0), Color(cor, 0)]))
	brilho_suave(base - Vector2(0, alto * 0.5), alto * 0.72, cor, 0.85 * entra)
	brasas(base, 16)
	match it["tipo"]:
		"skin", "aura":
			pedestal(base + Vector2(0, 10), alto * 0.92)
			var id_a: String = str(it["id"]).trim_prefix("aura_") if it["tipo"] == "aura" else ""
			if id_a != "":
				desenhar_aura(id_a, base + Vector2(0, -8), alto * 0.92, false, entra)
			desenhar_arte_skin(it["skin"] if it["tipo"] == "skin" else skin_atual(), base + Vector2(0, -8 - 2.5 * sin(tempo * 1.4) + 20 * (1 - entra)), alto * (0.94 + 0.06 * entra) * (0.92 if id_a != "" else 1.0), true)
			if id_a != "":
				desenhar_aura(id_a, base + Vector2(0, -8), alto * 0.92, true, entra)
		"traje":
			pedestal(base + Vector2(0, 10), alto * 0.92)
			desenhar_traje("%s-%s" % [it["quem"], it["traje"]], base + Vector2(0, -6), alto * 1.02 / 6.33)
		"mascote":
			desenhar_mascote(it["id"], base - Vector2(0, alto * 0.50 + sin(tempo * 1.6) * 7), alto * 0.78)
		"caminho":
			var lado := alto * 0.44
			for k in 4:
				var pc := base + Vector2((k % 2 - 0.5) * lado, -alto * 0.72 + (k / 2) * lado)
				draw_texture_rect_region(tex_do_caminho(it["id"]), Rect2(pc - Vector2(lado, lado) * 0.669, Vector2(lado, lado) * 1.339), Rect2((k % 3) * 320, 0, 320, 320))
			for k in 4:
				icone(["garras", "raio", "escudo", "esmagamento"][k], base + Vector2((k % 2 - 0.5) * lado, -alto * 0.74 + (k / 2) * lado), lado / 78.0)
		"moldura":
			for k in 4:
				icone_moldura(base + Vector2((k % 2 - 0.5) * alto * 0.47, -alto * 0.73 + (k / 2) * alto * 0.47), alto * 0.39, cor, str(it["id"]).trim_prefix("moldura_"), ["garras", "raio", "escudo", "esmagamento"][k])
		"pacote":
			var m := miolo_do_pacote(it)
			for k in m.size():
				var col := mini(m.size(), 3 if m.size() > 4 else 2)
				var na_fila := mini(col, m.size() - (k / col) * col)
				var pp := base + Vector2((k % col - (na_fila - 1) / 2.0) * (142.0 if col == 3 else 190.0), -alto * (0.76 if m.size() > 2 else 0.5) + (k / col) * alto * 0.56)
				arte_do_item(m[k], pp, alto * (0.46 if m.size() > 2 else 0.8))
				escrever_caber(tx(m[k]["nome"]), pp + Vector2(0, alto * 0.27), 13, Color8(240, 226, 204), 134 if col == 3 else 184)
		_:
			arte_do_item(it, base - Vector2(0, alto * 0.48), alto * 0.62)
	# cabeça: voltar, tipo e nome
	icone_ui("voltar", ret_ficha("voltar").get_center(), 40)
	escrever_caber(tx("SKIN LENDÁRIA") if raro and it["tipo"] == "skin" else tx(TIPO_DO_ITEM.get(it["tipo"], "")), Vector2(LARG / 2, 34), 13, cor.lightened(0.4), 280, true, fonte_titulo)
	escrever_caber(tx(it["nome"]), Vector2(LARG / 2, 66), 28, Color8(255, 240, 208), LARG - 60, true, fonte_titulo)
	if novo_na_loja(it) and not e_meu(it):
		etiqueta_nova(Vector2(LARG - (96 if voltou(it["id"]) else 66), 22), "DE VOLTA" if voltou(it["id"]) else "NOVO")
	var y := ALT * 0.632
	if not it["tipo"] in ["conforto", "pacote"]:
		previa_na_luta(it, Rect2(14, y, LARG - 28, 124))
		y += 134
	else:
		y += 26
	var desc := tx(it["desc"])
	var alt_d := texto_quebrado(desc.substr(0, 1).to_upper() + desc.substr(1), Vector2(34, y), LARG - 68, 16, Color8(236, 228, 240), 3, true)
	var y2 := y + alt_d + 18
	var ds := desconto_do_pacote(it) if it["tipo"] == "pacote" else 0
	if ds > 0 and not tem(it["id"]):
		escrever(tx("%d%% a menos do que comprando um por um") % ds, Vector2(LARG / 2, y2 + 4), 14, Color8(255, 220, 150), false)
	elif it["tipo"] == "traje" and not irmao_livre(irmao_def(it["quem"])):
		escrever_caber(tx("Dá para usar quando %s chegar: capítulo %d") % [tx(irmao_def(it["quem"])["nome"]), int(irmao_def(it["quem"])["cap"])], Vector2(LARG / 2, y2 + 4), 14, Color8(255, 220, 150), LARG - 50, false)
	elif it.has("como") and not e_meu(it) and y2 + 14 < ret_ficha("agir").position.y:
		escrever_caber(como_volta(it) if temporada_passou(it["id"]) and not voltou(it["id"]) else tx("Veio no Passe do Cisma, temporada %d.") % int(veio_do_passe(it["id"])[0]) if a_venda(it) and voltou(it["id"]) else str(it["como"]), Vector2(LARG / 2, y2 + 4), 14, Color8(255, 220, 150), LARG - 50, false)
	var est := estado_item(it)
	if e_meu(it) and it["tipo"] in ["skin", "aura", "moldura", "mascote", "caminho", "traje"] and usando(it):
		est = ["Tirar", CINZA, true]
	elif not e_meu(it) and est[1] == OURO:
		est = [tx("Comprar · %s") % est[0], OURO, true]
	elif not e_meu(it) and it["preco"] == "Passe" and not a_venda(it) and not temporada_passou(it["id"]):
		est = ["Ver o Passe", ROXO, true]
	var rb := ret_ficha("agir")
	if est[1] == ROXO:
		botao_ic(rb, est[0], ROXO, "passe")
	else:
		botao_da_carta(rb, est, 23)
	escrever("Só visual e conforto: não muda a força de ninguém.", Vector2(LARG / 2, ALT - 14), 11, Color(0.75, 0.70, 0.80, 0.8), false)


# ============================================================ comprar (25/12)
# Quem fala com a Google Play e a App Store é scripts/cobranca.gd. Aqui: pedir, entregar o que foi pago e avisar.
var cobranca: Node = null
var comprando := ""


func produto_de(id: String) -> String:
	return "kx_" + id


# Tudo o que tem preço, para a loja do celular e para lojas/produtos: id -> [nome, preço]
func produtos() -> Dictionary:
	var d := {}
	for it in LOJA_ITENS:
		if preco_tabela(it) != "":   # também o que ainda vai voltar: a loja precisa conhecer todos
			d[it["id"]] = [it["nome"], preco_tabela(it)]
	for t in TEMPORADAS.size():
		d["passe_t%d" % (t + 1)] = ["Passe do Cisma, temporada %d" % (t + 1), PASSE_PRECO]
		d["passe_l_t%d" % (t + 1)] = ["Passe Lendário, temporada %d" % (t + 1), PASSE_LENDARIO_PRECO]
	return d


func id_do_passe(lendario := false) -> String:
	return ("passe_l_t%d" if lendario else "passe_t%d") % (temporada_idx() + 1)


# O que a pessoa recebe ao pagar um produto
func conteudo_de(id: String) -> Array:
	if id.begins_with("passe_l_t"):
		var t := int(id.trim_prefix("passe_l_t"))
		return [id, "passe_t%d" % t] + (TEMPORADAS[t - 1].get("lendario", []) if t >= 1 and t <= TEMPORADAS.size() else [])
	return [id] + item_loja(id).get("itens", [])


func abrir_cobranca(balcao: Object) -> void:
	if cobranca == null:
		cobranca = (load("res://scripts/cobranca.gd") as GDScript).new()
		add_child(cobranca)
		cobranca.precos_chegaram.connect(func(d: Dictionary): precos_loja = d)
		cobranca.comprou.connect(func(p: String): entregar(p.trim_prefix("kx_")))
		cobranca.restaurou.connect(_restaurou)
		cobranca.parou.connect(_parou_de_comprar)
	cobranca.ligar(balcao, produtos().keys().map(func(id): return produto_de(id)))


func comprar(id: String) -> void:
	if comprando != "" or not compras_ligadas() or not produtos().has(id):
		return
	if teste_da_loja():
		popup = {"titulo": "COMPRA DE TESTE", "texto": tx("%s por %s. Quem compra de verdade vê aqui a janela da loja do celular. Neste teste nada é cobrado.") % [tx(produtos()[id][0]), produtos()[id][1]], "acao": ["Comprar", "teste:" + id]}
		return
	comprando = id
	cobranca.comprar(produto_de(id))


func entregar(id: String) -> void:
	comprando = ""
	if not produtos().has(id):
		return
	var de_teste := teste_da_loja()
	var cp: Dictionary = compras_teste() if de_teste else prog.get("compras", {})
	var novo := not cp.has(id)
	for x in conteudo_de(id):
		if not cp.has(x):
			cp[x] = "loja"
	prog["compras_teste" if de_teste else "compras"] = cp
	if not novo:
		salvar()
		return
	var it := item_loja(id)
	ficha = {}
	som("chefe")
	tremer(0.4, 200)
	if id.begins_with("passe"):
		if tela != "passe":
			ir_para("passe")
		popup = {"titulo": "TRILHA PAGA LIBERADA", "texto": "Obrigado por apoiar o jogo! Os prêmios dos níveis que você já alcançou estão esperando: é só tocar neles."}
	elif not it.is_empty():
		usar_item(it, true)
		if it["tipo"] == "skin":
			skin_ganha = it["skin"]
			skin_ganha_t = 4.5
		else:
			popup = {"titulo": "É SEU!", "texto": tx("%s já está em uso. Obrigado por apoiar o jogo!") % tx(it["nome"]), "item": it["id"]}
	salvar()
	subir_save(true, true)


func _parou_de_comprar(_produto: String, motivo: String) -> void:
	comprando = ""
	var t: String = {"pendente": "O pagamento ainda está sendo confirmado. Assim que a loja avisar, o item aparece aqui.",
		"sem_internet": "Sem internet: tente de novo depois. Nada foi cobrado."}.get(motivo, "A compra não foi concluída. Nada foi cobrado.")
	if motivo != "cancelou":
		popup = {"titulo": "COMPRA", "texto": t}


func restaurar_compras() -> void:
	if teste_da_loja():
		popup = {"titulo": "RESTAURAR COMPRAS", "texto": "No app, este botão devolve tudo o que a pessoa já comprou, em qualquer celular com a mesma conta da loja."}
	elif cobranca != null:
		cobranca.restaurar()


func _restaurou(l: Array) -> void:
	var cp: Dictionary = prog.get("compras", {})
	var n := 0
	for p in l:
		var id := str(p).trim_prefix("kx_")
		if not produtos().has(id):
			continue
		if not cp.has(id):
			n += 1
		for x in conteudo_de(id):
			if not cp.has(x):
				cp[x] = "loja"
	prog["compras"] = cp
	salvar()
	popup = {"titulo": "RESTAURAR COMPRAS", "texto": tx("%d compras de volta.") % n if n > 0 else tx("Está tudo certo: não havia compra para devolver.")}


# ============================================================ levar o progresso para outro celular (9/11)
# Sem servidor e sem internet: o progresso vira um código de texto (JSON
# comprimido em base64). Num celular: Ajustes → Copiar progresso. No outro:
# Ajustes → Colar progresso. O código troca o progresso do celular que recebe.
const PREFIXO_COD := "KRX1-"


func codigo_progresso() -> String:
	var d := prog.duplicate(true)
	d.erase("partida")
	var bytes := JSON.stringify(d).to_utf8_buffer()
	return PREFIXO_COD + str(bytes.size()) + "-" + Marshalls.raw_to_base64(bytes.compress(FileAccess.COMPRESSION_DEFLATE))


func ler_codigo(c: String) -> Dictionary:
	c = c.strip_edges().replace(" ", "").replace("\n", "").replace("\r", "")
	var i0 := c.find(PREFIXO_COD)
	if i0 < 0:
		return {}
	var resto := c.substr(i0 + PREFIXO_COD.length())
	var i := resto.find("-")
	if i < 0:
		return {}
	var tam := int(resto.substr(0, i))
	if tam <= 0 or tam > 2000000:
		return {}
	var b := Marshalls.base64_to_raw(resto.substr(i + 1)).decompress(tam, FileAccess.COMPRESSION_DEFLATE)
	var d = JSON.parse_string(b.get_string_from_utf8())
	if d is Dictionary and d.has("liberado") and d.has("feitos"):
		return d
	return {}


func copiar_progresso() -> void:
	salvar()
	var c := codigo_progresso()
	if not OS.has_feature("web"):
		DisplayServer.clipboard_set(c)
	await formulario("Código do progresso", "", [{"rotulo": "", "longo": true, "inicial": c}],
		[{"id": "fechar", "texto": "Fechar"}, {"id": "copiar", "texto": "Copiar", "cheio": true, "copiar": true, "copiado": "Copiado!"}],
		["Copie o código e mande para o outro celular (WhatsApp, Notas, e-mail).", "Lá, em Ajustes, toque em Colar progresso."], true)


func colar_progresso() -> void:
	if aviso_do_teste():
		return
	var c := await perguntar("Cole aqui o código do outro celular:", "", true)
	if c.strip_edges() == "":
		return
	var curto := c.strip_edges().to_upper().replace(" ", "").replace("-", "")
	if RECUPERACOES.has(curto.sha256_text()):
		aplicar_recuperacao(curto.sha256_text())   # código curto de recuperação colado aqui também vale
		return
	var d := ler_codigo(c)
	if d.is_empty():
		popup = {"titulo": "CÓDIGO INVÁLIDO", "texto": "Esse código não funcionou. Copie de novo o código inteiro (começa com KRX1-)."}
		return
	if not await confirmar("Trocar o progresso?", "O código é de um jogo no capítulo %d, com %d fragmentos. Ele vai trocar o progresso deste celular." % [int(d["liberado"]), int(d.get("fragmentos", 0))], "Trocar tudo"):
		return
	var manter := {"conta": prog.get("conta", ""), "token": prog.get("token", ""), "id_jogador": prog.get("id_jogador", ""), "admin": prog.get("admin", false)}
	apagar_saves()   # o código colado troca o progresso deste celular
	var novo: Dictionary = d.duplicate(true)
	for k in manter:
		if str(manter[k]) != "":
			novo[k] = manter[k]
	gravar_save(JSON.stringify(novo))
	carregar_progresso()
	subir_save(true, true)
	cap_sel = 0
	cache_menu = {}
	som("nivel")
	popup = {"titulo": "PROGRESSO CARREGADO", "texto": "Pronto! Este celular agora está no capítulo %d, com %d fragmentos." % [int(prog["liberado"]), int(prog["fragmentos"])]}


# ============================================================ tutorial curto (9/11)
# Só no capítulo 1 de quem está começando: uma mãozinha mostra as primeiras
# ações (arrastar um poder, começar a onda, fundir). Não trava nada.
func passo_tutorial() -> int:
	if prog.get("tutorial", false) or capitulo != 1 or tipo_partida != "capitulo" or int(prog["liberado"]) > 1:
		return -1
	if estado != "loja" or not escolha.is_empty() or not arrasto.is_empty():
		return -1
	if quadros.all(func(q): return q == null):
		return 0
	if onda == 0:
		return 1
	if onda == 1:
		return 2
	return -1


func mao(p: Vector2, toque: float) -> void:
	# a mão aponta para p (a ponta do dedo); quando "toca", encolhe um pouco e solta um anel
	if toque > 0:
		draw_arc(p, 10 + 24 * toque, 0, TAU, 32, Color(1, 0.94, 0.8, 0.9 * (1.0 - toque)), 3.5, true)
	var lado := 50.0 * (1.0 - 0.12 * clampf(1.0 - absf(toque - 0.15) / 0.15, 0, 1))
	icone_ui("mao", p + Vector2(0.156, 0.437) * lado, lado)


func desenhar_tutorial() -> void:
	var passo := passo_tutorial()
	if passo < 0:
		return
	var b := botoes()
	var t := fmod(tempo, 1.8) / 1.8
	match passo:
		0, 2:
			# arrastar da loja até um quadro (no passo 2: até um poder igual, para fundir)
			var de := -1
			var para := -1
			for i in 3:
				if loja[i] != null and essencia >= preco(loja[i]):
					for k in ANEL.size():
						if passo == 2 and quadros[k] != null and quadros[k]["id"] == loja[i] and int(quadros[k]["nv"]) == 1:
							de = i
							para = k
							break
					if de >= 0:
						break
					if passo == 0 and de < 0:
						de = i
						para = 0
			if passo == 2:
				desenhar_dica_tutorial("Dica: solte um poder igual em cima de outro do mesmo nível. Eles se fundem e ficam mais fortes!")
			else:
				desenhar_dica_tutorial("Arraste um poder da loja até um quadro")
			if de < 0 or para < 0:
				return
			var a: Vector2 = b["loja%d" % de].get_center()
			var z: Vector2 = ret_quadro(para).get_center()
			var f := clampf((t - 0.15) / 0.6, 0, 1)
			var p := a.lerp(z, f * f * (3 - 2 * f))
			if t > 0.15 and t < 0.8:
				icone(loja[de], p + Vector2(0, -30), 0.6)
			mao(p, (t - 0.8) / 0.2 if t > 0.8 else 0.0)
		1:
			desenhar_dica_tutorial("Agora toque em Iniciar onda")
			mao(b["onda"].get_center() + Vector2(30, 6), t)


func desenhar_dica_tutorial(texto: String) -> void:
	var alt_d := altura_texto(texto, LARG - 80, 15)
	var r := Rect2(20, LOJA_Y - 34 - alt_d - 12, LARG - 40, alt_d + 18)
	caixa(r, Color(0.08, 0.06, 0.12, 0.92), 10, 2, OURO, true, 4)
	texto_quebrado(texto, r.position + Vector2(20, 8), r.size.x - 40, 15, BRANCO, 3, true)


# ============================================================ idiomas (10/11)
# Todo texto passa por tx() na hora de desenhar. O dicionário (dados/en.json)
# vai do português para o inglês; textos com números ("Fase %d de %d") viram
# moldes. Os trechos do livro têm tradução em dados/trechos-en.json.
var idioma := "pt"
var EN := {}
var en_maiusc := {}
var en_moldes := []   # [RegEx, molde em inglês, tipos dos buracos]
var cache_tx := {}
var faltam_tx := {}


func carregar_idioma() -> void:
	var f := FileAccess.open("res://dados/en.json", FileAccess.READ)
	if f == null:
		return
	var d = JSON.parse_string(f.get_as_text())
	if not (d is Dictionary):
		return
	EN = d
	var lista := []
	for k in EN:
		en_maiusc[String(k).to_upper()] = String(EN[k]).to_upper()
		if "%" in k:
			lista.append(k)
	# os moldes com mais texto fixo vêm primeiro (mais específicos)
	lista.sort_custom(func(a, b): return molde_fixo(a) > molde_fixo(b))
	for k in lista:
		var tipos := []
		var rx := "^"
		var i := 0
		while i < k.length():
			var c: String = k[i]
			if c == "%" and i + 1 < k.length():
				var resto: String = k.substr(i + 1, 3)
				if resto.begins_with("%"):
					rx += "%"
					i += 2
					continue
				if resto.begins_with("02d"):
					rx += "(-?[0-9.,:]+)"
					tipos.append("d")
					i += 4
					continue
				if resto.begins_with("d"):
					rx += "(-?[0-9.,:]+)"
					tipos.append("d")
					i += 2
					continue
				if resto.begins_with("s"):
					rx += "(.*?)"
					tipos.append("s")
					i += 2
					continue
			rx += ("\\" + c) if c in "\\^$.|?*+()[]{}" else c
			i += 1
		rx += "$"
		var re := RegEx.new()
		if re.compile(rx) == OK:
			en_moldes.append([re, EN[k], tipos])


func molde_fixo(k: String) -> int:
	return k.replace("%d", "").replace("%s", "").replace("%02d", "").length()


# 23/12: "+1 fragmentos" vira "+1 fragmento", nas duas línguas.
const SINGULAR := {"fragmentos": "fragmento", "estrelas": "estrela", "dias": "dia", "golpes": "golpe", "membros": "membro", "jogadores": "jogador",
	"pontos": "ponto", "ondas": "onda", "salas": "sala", "monstros": "monstro", "espantados": "espantado", "pts": "pt", "PTS": "PT", "vitórias": "vitória",
	"shards": "shard", "stars": "star", "days": "day", "hits": "hit", "members": "member", "players": "player", "points": "point", "waves": "wave",
	"rooms": "room", "monsters": "monster", "wins": "win"}
var re_singular: RegEx = null
var cache_sing := {}


func singular(s: String) -> String:
	if cache_sing.has(s):
		return cache_sing[s]
	if re_singular == null:
		re_singular = RegEx.new()
		re_singular.compile("(?<![0-9.,/])1 (" + "|".join(PackedStringArray(SINGULAR.keys())) + ")(?![A-Za-zÀ-ú])")
	var r := s
	for m in re_singular.search_all(s):
		r = r.replace(m.get_string(0), "1 " + SINGULAR[m.get_string(1)]) if r.count("1 " + m.get_string(1)) == 1 else r
	if cache_sing.size() > 600:
		cache_sing.clear()
	cache_sing[s] = r
	return r


func tx(s: String) -> String:
	if s == "":
		return s
	if idioma == "pt":
		return singular(s) if "1 " in s else s
	if cache_tx.has(s):
		return cache_tx[s]
	var r := traduzir(s)
	if "1 " in r:
		r = singular(r)
	if cache_tx.size() > 4000:
		cache_tx.clear()
	cache_tx[s] = r
	return r


func traduzir(s: String) -> String:
	if EN.has(s):
		return EN[s]
	if en_maiusc.has(s):
		return en_maiusc[s]
	for e in en_moldes:
		var m: RegExMatch = e[0].search(s)
		if m != null:
			var vals := []
			for g in range(1, m.get_group_count() + 1):
				var v := m.get_string(g)
				vals.append(traduzir(v) if e[2][g - 1] == "s" else v)
			return preencher(e[1], vals, s == s.to_upper())
	if " · " in s:
		var partes := s.split(" · ")
		var saida := []
		for p in partes:
			saida.append(traduzir(p))
		return " · ".join(saida)
	if OS.is_debug_build() and s.length() > 1 and faltam_tx.size() < 3000:
		faltam_tx[s] = true   # para os testes acharem textos sem tradução
	return s


func preencher(molde: String, vals: Array, maiusc: bool) -> String:
	var out := ""
	var i := 0
	var n := 0
	while i < molde.length():
		var c: String = molde[i]
		if c == "%" and i + 1 < molde.length():
			if molde[i + 1] == "%":
				out += "%"
				i += 2
				continue
			var pulo := 4 if molde.substr(i + 1, 3) == "02d" else 2
			if n < vals.size():
				out += str(vals[n])
			n += 1
			i += pulo
			continue
		out += c
		i += 1
	return out.to_upper() if maiusc and out.to_upper() != out and molde.to_upper() == molde else out


func idioma_padrao() -> String:
	return "pt" if OS.get_locale_language() == "pt" else "en"


func trocar_idioma() -> void:
	idioma = "en" if idioma == "pt" else "pt"
	prog["idioma"] = idioma
	cache_tx.clear()
	salvar()


# ============================================================ telas de leitura (22/12): ajuda, créditos, privacidade e licenças
const TEXTOS := {
	"ajuda": ["COMO JOGAR", [
		["O caminho", "O Kravenox anda sozinho pelo caminho de quadros. Quando pisa num quadro com um poder, o poder dispara nos monstros."],
		["A loja", "Entre as ondas, arraste um poder da loja até um quadro. A essência roxa paga tudo: ela vem dos monstros e do fim de cada onda. Trocar renova os três poderes, e cada troca seguida custa 1 a mais."],
		["Fundir", "Solte um poder em cima de outro igual, do mesmo nível. Os dois viram um só, um nível acima. O máximo é o nível 5."],
		["Combinações", "Alguns poderes, lado a lado, acendem uma corrente de luz e ganham um efeito a mais. O Grimório guarda as que você já descobriu."],
		["Poderes lendários", "Um poder no nível 5, com o parceiro certo no caminho, vira lendário na onda seguinte."],
		["Quadros especiais", "Rachadura de fogo: o poder dali dá +50% de dano. Altar: cura 3 de vida a cada passo. Pedra maldita: não aceita poder, mas dá 1 de essência a cada passo, até 10 por fase. Quadro ×2: o Kravenox passa duas vezes por volta."],
		["Fúria", "A barra enche enquanto ele luta. Cheia, toque nela: acerta a tela toda e cura um pouco."],
		["Fases e estrelas", "Cada capítulo tem 4 fases, com um chefe na última, e uma fase bônus para defender a torre. São 3 estrelas: vencer o chefe, terminar o chefe com metade da vida e defender a torre."],
		["Raiva do Cisma", "Perdeu? Cada derrota seguida no mesmo capítulo dá +8% de dano na próxima tentativa, até 40%. Vencer zera a raiva."],
		["Ficar mais forte", "Os fragmentos vermelhos compram Melhorias e obras no Acampamento, que valem para sempre. Perder também dá fragmentos. Com todas as melhorias no máximo, abre a Maestria, que não tem fim."],
		["Sem internet", "O jogo inteiro funciona sem internet. Só a área Online precisa dela."],
	]],
	"creditos": ["CRÉDITOS", [
		["Kravenox: Quadros do Cisma", "História, mundo e personagens: Rone, do livro Kravenox. O Kravenox nasceu num caderno de infância."],
		["Jogo", "Programação, ícones e molduras feitos para este jogo, com ajuda de inteligência artificial. Pinturas dos mundos feitas com o Gemini, a partir das cenas do livro."],
		["Músicas", "Composições originais do universo Kravenox, tocadas com os instrumentos do banco MuseScore General (S. Christian Collins, Frank Wen, Versilian Studios e outros; licença MIT, partes em domínio público)."],
		["Letras", "Cinzel, de Natanael Gama. Alegreya Sans, de Juan Pablo del Peral (Huerta Tipográfica). As duas com a licença SIL Open Font 1.1."],
		["Beta testers", "Obrigado a quem jogou antes de todo mundo, achou os erros e mandou ideias."],
		["Motor", "Feito com o Godot Engine, © 2014-presente os contribuidores do Godot, © 2007-2014 Juan Linietsky e Ariel Manzur. Licença MIT. Abaixo, o texto da licença e os outros programas livres que vêm com ele."],
	]],
	"privacidade": ["PRIVACIDADE", [
		["Sem conta", "O jogo funciona sem cadastro. O seu progresso fica guardado só neste aparelho e nada é enviado."],
		["Com conta (opcional)", "O servidor guarda o nome de usuário, a senha embaralhada (não dá para ler), um número aleatório do aparelho, o progresso, o perfil e os recordes. Serve para o ranking e para você não perder o progresso."],
		["O que não fazemos", "Sem anúncios, sem rastreadores e sem venda de dados. Não pedimos e-mail, telefone, localização, contatos nem fotos."],
		["Apagar tudo", "Em Online, toque em Excluir conta e confirme: isso apaga do servidor a conta, o perfil, o progresso guardado e o lugar no ranking."],
		["Crianças", "Dá para jogar sem conta e sem enviar nenhum dado. Menores de 13 anos só devem criar conta com a ajuda de um responsável."],
	]],
}
const LINK_PRIVACIDADE := "https://the3dig.github.io/kravenox-jogar/privacidade.html"
var leitura := ""
var leitura_volta := "ajustes"
var leitura_linhas := []    # [y, texto, tamanho, cor, é título]
var leitura_alt := 0.0


func abrir_leitura(id: String) -> void:
	leitura = id
	leitura_volta = tela if tela != "leitura" else leitura_volta
	leitura_linhas = []
	var y := 6.0
	for par in TEXTOS[id][1]:
		leitura_linhas.append([y + 18, tx(par[0]), 17, Color8(250, 214, 140), true])
		y += 28
		y = linhas_de_leitura(tx(par[1]), y, 16, Color8(232, 224, 238)) + 16
	if id == "creditos":
		y = linhas_de_leitura(Engine.get_license_text(), y, 12, Color8(170, 162, 182)) + 10
		for c in Engine.get_copyright_info():
			var donos := []
			for pt in c["parts"]:
				donos.append("© " + ", ".join(pt["copyright"]) + " (" + str(pt["license"]) + ")")
			y = linhas_de_leitura(str(c["name"]) + ": " + "; ".join(donos), y, 11, Color8(150, 142, 162)) + 3
		var lic := Engine.get_license_info()
		for k in lic:
			leitura_linhas.append([y + 18, str(k), 13, Color8(200, 170, 120), true])
			y = linhas_de_leitura(str(lic[k]), y + 24, 10, Color8(130, 122, 142)) + 8
	leitura_alt = y
	rol["leitura"] = 0.0
	ir_para("leitura")


func linhas_de_leitura(t: String, y: float, tam: int, cor: Color) -> float:
	for par in t.split("\n"):
		var atual := ""
		for w in par.split(" "):
			var tenta := (atual + " " + w) if atual != "" else w
			if atual != "" and fonte.get_string_size(tenta, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > LARG - 64:
				leitura_linhas.append([y + tam, atual, tam, cor, false])
				y += tam * 1.32
				atual = w
			else:
				atual = tenta
		leitura_linhas.append([y + tam, atual, tam, cor, false])
		y += tam * 1.32
	return y


func desenhar_leitura() -> void:
	desenhar_fundo(0.68)
	var topo := TOPO_MUNDOS + 4
	placa9("cartao", Rect2(10, topo, LARG - 20, ALT - 92 - topo), 17)
	var y0 := topo + 12 - rol_de("leitura")
	for l in leitura_linhas:
		var y: float = y0 + l[0]
		if y < TOPO_MUNDOS or y > ALT - 98:
			continue
		if l[4]:
			escrever_esq(l[1], Vector2(30, y), l[2], l[3], fonte_titulo)
		elif l[1] != "":
			draw_string(fonte, Vector2(32, y), l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, l[2], l[3])
	seta_de_mais()
	cabecalho(TEXTOS[leitura][0])
	if leitura == "privacidade":
		botao(Rect2(LARG / 2 - 130, ALT - 150, 260, 46), "Ler a política completa", AZUL, true, true)
	desenhar_abas()


# ============================================================ mais jogos nossos (12/11)
const JOGOS_NOSSOS := [
	{"nome": "Cratera do Cisma", "desc": "O primeiro jogo do Kravenox, na Cratera do Cisma.", "url": "https://the3dig.github.io/kravenox-jogar/", "img": "cratera"},
	{"nome": "Reino Quebrado (RPG)", "desc": "O RPG da história do livro, capítulo por capítulo.", "url": "https://the3dig.github.io/kravenox-jogar/rpg/", "img": "rpg"},
	{"nome": "Kravenox Plataforma", "desc": "Jogo de plataforma em 3D: corra, pule e lute pelas fases.", "url": "https://the3dig.github.io/kravenox-jogar/plataforma/", "img": "plataforma"},
	{"nome": "Reino Quebrado Online", "desc": "O MMO em 3D: escolha um herói do livro e explore o reino.", "url": "https://the3dig.github.io/kravenox-jogar/mmo/", "img": "mmo"},
]
var tex_jogos := {}


func abrir_link(url: String) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval("(function(u){var w=window.open(u,'_blank');if(!w){location.href=u;}})(%s)" % JSON.stringify(url))
	else:
		OS.shell_open(url)


func ret_jogo(i: int) -> Rect2:
	return Rect2(12, TOPO_MUNDOS + 22 + i * 138, LARG - 24, 130)


# Cada jogo com o cartaz dele, feito com a imagem do próprio jogo (ferramentas/loja/cartazes_modos.py --jogos=todos)
func desenhar_jogos() -> void:
	desenhar_fundo(0.7)
	cabecalho("MAIS JOGOS", "Outros jogos do universo Kravenox. Todos grátis.")
	for i in JOGOS_NOSSOS.size():
		var jg: Dictionary = JOGOS_NOSSOS[i]
		var r := ret_jogo(i)
		if not tex_jogos.has(jg["img"]):
			tex_jogos[jg["img"]] = load("res://assets/jogos/cartaz-%s.jpg" % jg["img"])
		caixa(r, Color(0.06, 0.05, 0.08, 0.95), 12, 1, Color(OURO, 0.75), true, 6)
		var ri := r.grow(-5)
		cobrir(tex_jogos[jg["img"]], ri)
		draw_polygon(PackedVector2Array([ri.position, ri.position + Vector2(ri.size.x * 0.66, 0), Vector2(ri.position.x + ri.size.x * 0.66, ri.end.y), Vector2(ri.position.x, ri.end.y)]),
			PackedColorArray([Color(0.03, 0.02, 0.05, 0.86), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.86)]))
		var tn := 18
		while tn > 13 and fonte_titulo.get_string_size(tx(jg["nome"]), HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x > 246:
			tn -= 1
		escrever_esq(jg["nome"], ri.position + Vector2(13, 26), tn, Color8(255, 222, 150), fonte_titulo)
		texto_quebrado(jg["desc"], ri.position + Vector2(13, 32), ri.size.x * 0.52, 13, Color8(236, 230, 242), 3)
		botao(Rect2(ri.position.x + 12, ri.end.y - 44, 104, 38), "Jogar", VERMELHO, true, true)
	desenhar_abas()


# ============================================================ prêmio de beta tester (12/11)
# Sem servidor: um código de presente (Ajustes → Código de presente) abre o
# Baú do Beta Tester: a skin exclusiva Pioneiro, 1 skin da loja à escolha,
# o selo "Beta Tester" e 100 fragmentos. Vale uma vez por aparelho.
# Um código por pessoa. Aqui fica só a impressão digital (sha256 do código
# sem hífen, em maiúsculas), para os códigos não aparecerem no repositório
# público. Gerar novos com godot/ferramentas/codigo_beta.py.
const CODIGOS_BETA := {
	"a5de82764bb9a9bb904927d790a6ec48910a4f3747b5e25f53727d89604898e7": "Ludivicky",   # 14/11: o primeiro código do Ludivicky vazou num grupo e foi desligado
}
const SKINS_BETA := ["gelo", "ouro", "sombrio", "brasa"]
# 16/11: códigos de RECUPERAÇÃO (Ajustes → Código de presente) para quem
# perdeu o progresso. Como no beta, aqui fica só o hash do código. O progresso
# é SOMADO ao do aparelho (fica o maior de cada coisa), nunca trocado, e os
# fragmentos só entram uma vez. Gerado com ferramentas/codigo_recuperacao.py.
const RECUPERACOES := {
	"d0c68843386d3f4db24c974c4ed978c18c1cb88730b654415590ac3838bfa712": {"nome": "Ludivicky", "liberado": 40, "fragmentos": 300,
		"melhorias": {"critico":  5, "defesa":  5, "essencia":  9, "forca":  6, "passo":  5, "sorte":  2, "vida":  9}, "obras": {"vigia": 1},
		"skins": ["gelo", "ouro", "sombrio", "brasa", "pioneiro"], "skin": "pioneiro", "beta": true},
}



func ret_skin_beta(i: int) -> Rect2:
	return Rect2(24 + (i % 2) * 222, 430 + (i / 2) * 140, 210, 128)


func pedir_codigo() -> void:
	var c := ""
	c = await perguntar("Digite o código de presente:", "", true)
	c = c.strip_edges().to_upper().replace(" ", "").replace("-", "")
	if c == "":
		return
	if c.sha256_text() == CODIGO_TESTE:
		ligar_teste()
		return
	if aviso_do_teste():
		return
	if RECUPERACOES.has(c.sha256_text()):
		aplicar_recuperacao(c.sha256_text())
		return
	var nome_beta: String = CODIGOS_BETA.get(c.sha256_text(), "")
	if nome_beta == "":
		popup = {"titulo": "CÓDIGO DE PRESENTE", "texto": tx("Esse código não existe nesta versão do jogo (%s). Confira as letras; se o código for novo, feche o jogo, abra de novo para atualizar e tente outra vez.") % VERSAO}
		som("dano")
		return
	if prog.get("beta", "") == "pronto":
		popup = {"titulo": "CÓDIGO DE PRESENTE", "texto": "O Baú do Beta Tester já foi aberto neste aparelho. Obrigado por testar!"}
		return
	prog["beta"] = "escolher"
	prog["beta_nome"] = nome_beta
	var cp: Dictionary = prog.get("compras", {})
	cp["skin_pioneiro"] = "beta"
	prog["compras"] = cp
	if prog.get("beta_frag", false) == false:
		prog["beta_frag"] = true
		prog["fragmentos"] = int(prog["fragmentos"]) + 100
	salvar()
	som("chefe")
	tremer(0.4, 200)
	ir_para("beta")


func clique_beta(p: Vector2) -> void:
	for i in SKINS_BETA.size():
		if ret_skin_beta(i).has_point(p):
			var sk: String = SKINS_BETA[i]
			var cp: Dictionary = prog.get("compras", {})
			cp["skin_" + sk] = "beta"
			prog["compras"] = cp
			prog["skin"] = sk
			prog["beta"] = "pronto"
			salvar()
			som("nivel")
			ir_para("loja")
			popup = {"titulo": (tx("OBRIGADO, %s!") % str(prog.get("beta_nome", "")).to_upper()) if str(prog.get("beta_nome", "")) != "" else "OBRIGADO, BETA TESTER!", "texto": tx("Você ganhou a skin %s e a Pioneiro. Troque quando quiser aqui na Loja.") % tx(item_loja("skin_" + sk)["nome"])}
			return


func desenhar_beta() -> void:
	desenhar_fundo(0.6)
	brilho_suave(Vector2(LARG / 2, 190), 200, Color8(90, 255, 160), 0.6 + 0.2 * sin(tempo * 2))
	escrever("BAÚ DO BETA TESTER", Vector2(LARG / 2, 50), 24, OURO, true, fonte_titulo)
	if str(prog.get("beta_nome", "")) != "":
		escrever(tx("Para %s") % prog["beta_nome"], Vector2(LARG / 2, 84), 18, Color8(170, 255, 200), true)
	var c := Vector2(LARG / 2 - 90, 185)
	brilho_suave(c, 70, OURO, 1.0 + 0.3 * sin(tempo * 4))
	icone_ui("baus", c - Vector2(0, absf(sin(tempo * 3)) * 4), 124)
	brilho_suave(Vector2(LARG / 2 + 90, 190), 70, Color8(90, 255, 160), 1.0)
	desenhar_arte_skin("pioneiro", Vector2(LARG / 2 + 90, 256 - sin(tempo * 1.4) * 2), 156, true)
	var linhas := ["Skin exclusiva: Kravenox Pioneiro", "Selo de Beta Tester", "100 fragmentos", "1 skin da loja à sua escolha"]
	for i in linhas.size():
		escrever("+ " + tx(linhas[i]), Vector2(LARG / 2, 290 + i * 26), 16, Color8(170, 255, 200) if i < 3 else OURO, true)
	escrever("Escolha a sua skin de presente:", Vector2(LARG / 2, 410), 17, BRANCO, true, fonte_titulo)
	for i in SKINS_BETA.size():
		var r := ret_skin_beta(i)
		var it := item_loja("skin_" + SKINS_BETA[i])
		caixa(r, Color(0.06, 0.05, 0.08, 0.95), 12, 2, Color(it["cor"], 0.9), true, 6)
		brilho_suave(r.position + Vector2(r.size.x / 2, 52), 50, it["cor"], 0.7 + 0.2 * sin(tempo * 3 + i))
		desenhar_arte_skin(SKINS_BETA[i], r.position + Vector2(r.size.x / 2, 90), 80, true)
		escrever(it["nome"], r.position + Vector2(r.size.x / 2, 104), 15, it["cor"].lightened(0.3), true)


# ============================================================ Duelo ao vivo (12/11)
# O ÚNICO modo que usa internet. Dois jogadores entram numa sala (código de 4
# letras) no servidor da Cloudflare (servidor-duelo/), começam juntos contra a
# mesma horda (mesma semente), cada um com o seu nível, e veem a torre e a onda
# do outro ao vivo. A cada 12 monstros espantados vão 2 monstros para o outro.
# Quem tiver a torre de pé por mais tempo vence.
const SERVIDOR_DUELO := "wss://kravenox-duelo.kravenox.workers.dev"
const LETRAS_SALA := "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
var ws: WebSocketPeer = null
var duelo := {}          # {"codigo", "fase", "nomes", "voce", "op", "msg", "conta"}
var servidor_duelo := SERVIDOR_DUELO


func nome_duelo() -> String:
	return str(prog.get("nome_duelo", ""))


func pedir_nome_duelo() -> bool:
	if conta() != "":
		prog["nome_duelo"] = conta()
		return true
	if nome_duelo() != "":
		return true
	var n: String = await perguntar("Seu nome no online (os outros jogadores vão ver):")
	n = n.strip_edges().substr(0, 16)
	if n == "":
		return false
	prog["nome_duelo"] = n
	salvar()
	return true


func conectar_duelo(codigo: String) -> void:
	sair_duelo()
	if "SUBDOMINIO" in servidor_duelo:
		duelo = {"fase": "erro", "msg": "O servidor do duelo ainda não está no ar."}
		return
	ws = WebSocketPeer.new()
	var url := "%s/sala/%s?nome=%s" % [servidor_duelo, codigo, nome_duelo().uri_encode()]
	if ws.connect_to_url(url) != OK:
		ws = null
		duelo = {"fase": "erro", "msg": "Sem internet: o Duelo ao vivo precisa de internet."}
		return
	duelo = {"codigo": codigo, "fase": "conectando", "nomes": [], "voce": 0, "op": {}, "msg": "", "t_conexao": 0.0}


func criar_sala() -> void:
	if not await pedir_nome_duelo():
		return
	var c := ""
	for _i in 4:
		c += LETRAS_SALA[randi() % LETRAS_SALA.length()]
	conectar_duelo(c)


func entrar_sala() -> void:
	if not await pedir_nome_duelo():
		return
	var c := ""
	c = await perguntar("Código da sala (4 letras):", "", true)
	c = c.strip_edges().to_upper().replace(" ", "")
	if c.length() != 4:
		if c != "":
			popup = {"titulo": "DUELO AO VIVO", "texto": "O código da sala tem 4 letras."}
		return
	conectar_duelo(c)


func sair_duelo() -> void:
	if ws != null:
		ws.close()
	ws = null
	duelo = {}


func enviar_duelo(m: Dictionary) -> void:
	if ws != null and ws.get_ready_state() == WebSocketPeer.STATE_OPEN:
		ws.send_text(JSON.stringify(m))


func nome_op() -> String:
	var nomes: Array = duelo.get("nomes", [])
	var v := int(duelo.get("voce", 0))
	return str(nomes[1 - v]) if nomes.size() > 1 else tx("o outro")


func atualizar_duelo(dt: float) -> void:
	if ws == null:
		return
	ws.poll()
	var st := ws.get_ready_state()
	if st == WebSocketPeer.STATE_CONNECTING:
		duelo["t_conexao"] = float(duelo.get("t_conexao", 0.0)) + dt
		if duelo["t_conexao"] > 10.0:
			sair_duelo()
			duelo = {"fase": "erro", "msg": "Não deu para conectar. Confira a internet e tente de novo."}
		return
	if st == WebSocketPeer.STATE_CLOSED:
		var jogando: bool = tela == "especial" and esp.get("id", "") == "duelo" and esp.get("fim", "") == ""
		ws = null
		if jogando:
			duelo["fase"] = "fim"
			terminar_modo(false)
			esp["motivo"] = "conexao"
		elif duelo.get("fase", "") != "erro":
			duelo = {"fase": "erro", "msg": "A conexão caiu. Confira a internet e tente de novo."}
		return
	while ws.get_available_packet_count() > 0:
		var m = JSON.parse_string(ws.get_packet().get_string_from_utf8())
		if m is Dictionary:
			mensagem_duelo(m)


func mensagem_duelo(m: Dictionary) -> void:
	match str(m.get("t", "")):
		"sala":
			var fs: Dictionary = no_formato(m, {"nomes": [""], "voce": 0})
			m["nomes"] = fs["nomes"]
			duelo["nomes"] = fs["nomes"]
			duelo["voce"] = fs["voce"]
			if duelo.get("fase", "") in ["conectando", "esperando", "dois"]:
				duelo["fase"] = "dois" if Array(m["nomes"]).size() == 2 else "esperando"
				if duelo["fase"] == "dois":
					som("gema")
		"erro":
			var msg := str(m.get("msg", ""))
			sair_duelo()
			duelo = {"fase": "erro", "msg": "Essa sala já está cheia." if msg == "sala cheia" else msg}
		"comecar":
			duelo["fase"] = "contagem"
			duelo["conta"] = 3.0
			duelo["semente"] = int(m["semente"])
			duelo["op"] = {"torre": 100, "onda": 1, "mortes": 0}
			som("chefe")
		"op":
			duelo["op"] = m
		"ataque":
			if tela == "especial" and esp.get("id", "") == "duelo" and esp["fim"] == "":
				for _i in int(m.get("n", 1)):
					var mx := nasce(["larva", "verme"][randi() % 2], borda(["cima", "baixo", "esq", "dir"].pick_random()), 0.8 * pow(1.16, int(esp["onda"]) - 1))
					mx["extra"] = true   # veio do outro: não segura a onda nem conta para mandar de volta
				aviso(tx("%s mandou monstros!") % nome_op(), 2.0)
				tremer(0.2, 60)
		"caiu":
			if tela == "especial" and esp.get("id", "") == "duelo" and esp["fim"] == "":
				esp["motivo"] = "op_caiu"
				terminar_modo(true)
		"saiu":
			if tela == "especial" and esp.get("id", "") == "duelo" and esp["fim"] == "":
				esp["motivo"] = "op_saiu"
				terminar_modo(true)
			else:
				duelo["fase"] = "esperando"
				duelo["nomes"] = [nome_duelo()]


# Na tela da sala: a contagem 3, 2, 1 e a largada.
func atualizar_sala(dt: float) -> void:
	if duelo.get("fase", "") == "contagem":
		duelo["conta"] -= dt
		if duelo["conta"] <= 0:
			duelo["fase"] = "jogando"
			comecar_modo("duelo")


func ret_duelo(n: int) -> Rect2:
	return [Rect2(90, 380, 300, 58), Rect2(90, 452, 300, 58), Rect2(90, 560, 300, 58), Rect2(90, 632, 300, 50)][n]


func clique_duelo(p: Vector2) -> void:
	var fase := str(duelo.get("fase", ""))
	if fase == "" or fase == "erro":
		if ret_duelo(0).has_point(p):
			criar_sala()
		elif ret_duelo(1).has_point(p):
			entrar_sala()
		return
	if fase == "dois" and ret_duelo(2).has_point(p):
		enviar_duelo({"t": "pronto"})
		duelo["fase"] = "pronto"
		som("gema")
	elif ret_duelo(3).has_point(p):
		sair_duelo()


# 23/12: as telas do Duelo e da Ordem eram só texto e botões. Agora têm cena:
# os dois Kravenox frente a frente, e o clã diante do Gigante.
func figura_skin(sk: String, base: Vector2, alto: float, virar := false) -> void:
	var t: Texture2D = tex["kravenox"] if sk == "" else textura_skin(sk, "kravenox")
	girar(base, 0.0, Vector2(-1.0 if virar else 1.0, 1.0))
	draw_texture_rect(t, ret_da_skin(t, Vector2.ZERO, alto), false)
	soltar_giro()


func cena_do_duelo(topo: float) -> void:
	var base := ALT - 126.0
	var h := minf(base - topo - 16.0, 236.0)
	if h < 80:
		return
	var ar := sin(tempo * 1.7) * 2.5
	var sk := skin_atual()
	for lado in [[0.27, sk, false, Color8(255, 60, 44), ar], [0.73, "magma" if sk == "gelo" else "gelo", true, Color8(70, 150, 255), -ar]]:
		var p := Vector2(LARG * lado[0], base)
		brilho_suave(p + Vector2(0, -h * 0.52), h * 0.78, lado[3], 0.75)
		pedestal(p + Vector2(0, 2), h * 0.86)
		figura_skin(lado[1], p + Vector2(0, -h * 0.05), h + lado[4], lado[2])
	letreiro("×", Vector2(LARG / 2, base - h * 0.48), int(clampf(h * 0.30, 30, 62)), 100)


func cena_da_ordem(topo: float) -> void:
	var base := ALT - 122.0
	var h := minf(base - topo, 340.0)
	var g := Vector2(LARG / 2, base - h * 0.06)
	brilho_suave(g + Vector2(0, -h * 0.55), h * 0.85, ROXO, 0.9 + 0.15 * sin(tempo * 1.6))
	contorno("gigante", g, h * 1.02, false, Color(0.72, 0.48, 1.0, 0.7))
	desenhar_arte("gigante", g, h * 1.02, false)
	var nu := g + Vector2(0, -h * 0.485)   # o núcleo aceso, no peito
	brilho_suave(nu, h * 0.20, Color8(190, 120, 255), 1.3 + 0.2 * sin(tempo * 3.0))
	for q in [[0.050, Color8(150, 80, 230, 170)], [0.034, Color8(214, 170, 255, 220)], [0.018, Color.WHITE]]:
		draw_circle(nu, h * float(q[0]) * (1.0 + 0.06 * sin(tempo * 5.0)), q[1])
	degrade(Rect2(0, base - h * 0.42, LARG, h * 0.42 + 8), Color(0.06, 0.03, 0.10, 0.0), Color(0.06, 0.03, 0.10, 0.94))
	var alto := h * 0.40
	var cla := ["magma", "gelo", skin_atual(), "galaxia", "ouro"]
	for k in [0, 4, 1, 3, 2]:
		var p := Vector2(LARG / 2 + (k - 2) * 88.0, base + 4 - absf(k - 2) * 9.0)
		sombra_chao(p, alto * 0.30)
		figura_skin(cla[k], p, alto * (1.14 if k == 2 else 0.94) + sin(tempo * 1.8 + k) * 1.5, k > 2)


func desenhar_duelo() -> void:
	desenhar_fundo(0.65)
	cena_do_duelo(560.0 if str(duelo.get("fase", "")) in ["", "erro"] else 700.0)
	cabecalho("DUELO AO VIVO", "Só este modo usa internet. O resto do jogo funciona sem ela.")
	brilho_suave(Vector2(LARG / 2, 240), 160, VERMELHO, 0.5 + 0.1 * sin(tempo * 2))
	texto_quebrado("Os dois enfrentam a mesma horda ao mesmo tempo, cada um com o seu nível. A cada 12 monstros espantados, 2 vão para o outro. Quem segurar a torre por mais tempo vence.", Vector2(40, 160), LARG - 80, 15, BRANCO, 4, true)
	var fase := str(duelo.get("fase", ""))
	match fase:
		"", "erro":
			if fase == "erro":
				texto_quebrado(str(duelo["msg"]), Vector2(40, 290), LARG - 80, 15, Color8(255, 150, 140), 3, true)
			botao(ret_duelo(0), "Criar sala", VERMELHO, true, true)
			botao(ret_duelo(1), "Entrar com código", AZUL, true, false)
			if nome_duelo() != "":
				escrever(tx("Seu nome: %s") % nome_duelo(), Vector2(LARG / 2, 540), 14, CINZA, false)
		"conectando":
			escrever("Conectando…", Vector2(LARG / 2, 400), 20, BRANCO, true)
			botao(ret_duelo(3), "Sair", CINZA, true, false)
		_:
			escrever("CÓDIGO DA SALA", Vector2(LARG / 2, 300), 14, CINZA, true, fonte_titulo)
			escrever(str(duelo.get("codigo", "")), Vector2(LARG / 2, 350), 56, OURO, true, fonte_titulo)
			var nomes: Array = duelo.get("nomes", [])
			if nomes.size() < 2:
				escrever("Mande o código para o seu amigo e espere ele entrar…", Vector2(LARG / 2, 420), 15, BRANCO, true)
				escrever(".".repeat(1 + int(tempo * 2) % 3), Vector2(LARG / 2, 450), 22, OURO, false)
			else:
				escrever("%s  ×  %s" % [nomes[0], nomes[1]], Vector2(LARG / 2, 430), 22, BRANCO, true, fonte_titulo)
			match fase:
				"dois":
					botao(ret_duelo(2), "PRONTO!", VERMELHO, true, true)
				"pronto":
					escrever(tx("Esperando %s ficar pronto…") % nome_op(), Vector2(LARG / 2, 590), 16, OURO, true)
				"contagem":
					escrever(str(int(ceilf(duelo["conta"]))), Vector2(LARG / 2, 590), 64, VERMELHO, true, fonte_titulo)
			botao(ret_duelo(3), "Sair da sala", CINZA, true, false)
	desenhar_abas()
	desenhar_popup()


# ============================================================ baú de cada fase (13/11)
# No fim de cada fase dos capítulos: 1 ou 2 fragmentos e uma chance de skin
# que começa em 1% e sobe 1% a cada baú sem skin; em 100% a skin é garantida.
# A skin vem entre as da loja que a pessoa ainda não tem e já fica em uso.
var skin_ganha := ""
var skin_ganha_t := 0.0


func chance_skin() -> int:
	return clampi(int(prog.get("chance_skin", 1)), 1, 100)


func skins_faltando() -> Array:
	return skins_do_bau().filter(func(sk): return not tem("skin_" + sk))


func bau_de_fase() -> void:
	if tipo_partida != "capitulo" or em_risco:
		return
	var frag := 1 + (1 if randf() < 0.3 else 0)
	if pesadelo_ativo():
		frag *= 2   # Pesadelo: fragmentos em dobro também no baú
	prog["fragmentos"] = int(prog["fragmentos"]) + frag
	premio_fim += 0
	var faltam := skins_faltando()
	var ch := chance_skin()
	if not faltam.is_empty() and (randi() % 100 < ch or ch >= 100):
		var sk: String = faltam.pick_random()
		var cp: Dictionary = prog.get("compras", {})
		cp["skin_" + sk] = "bau"
		prog["compras"] = cp
		prog["skin"] = sk
		prog["chance_skin"] = 1
		skin_ganha = sk
		skin_ganha_t = 4.5
		som("chefe")
		tremer(0.4, 200)
	else:
		if not faltam.is_empty():
			prog["chance_skin"] = mini(100, ch + (2 if pesadelo_ativo() else 1))   # no Pesadelo sobe 2% por baú
		texto_voa(Vector2(LARG / 2, 150), tx("Baú da fase: +%d fragmentos") % frag, OURO, 16)
	salvar()


func desenhar_skin_ganha() -> void:
	if skin_ganha_t <= 0 or skin_ganha == "":
		return
	skin_ganha_t -= get_process_delta_time()
	var a := clampf(skin_ganha_t * 3, 0, 1) * clampf((4.5 - skin_ganha_t) * 5, 0, 1)
	var it := item_loja("skin_" + skin_ganha)
	if it.is_empty():
		return
	var r := Rect2(44, ALT / 2 - 230, LARG - 88, 330)
	var c := r.get_center() + Vector2(0, -8)
	draw_rect(TELA, Color(0, 0, 0, 0.5 * a))
	for k in 12:
		var g := tempo * 0.4 + k * TAU / 12
		draw_polygon(PackedVector2Array([c, c + Vector2.from_angle(g - 0.11) * 330, c + Vector2.from_angle(g + 0.11) * 330]), PackedColorArray([Color(it["cor"], 0.34 * a), Color(it["cor"], 0), Color(it["cor"], 0)]))
	placa9("painel", r, 24, Color(1, 1, 1, a))
	placa9("fita", Rect2(LARG / 2 - 150, r.position.y - 24, 300, 52), 18, Color(1, 1, 1, a))
	letreiro("SKIN NOVA!", Vector2(LARG / 2, r.position.y + 1), 22, 250, Color(1, 0.95, 0.8, a), Color(0.84, 0.59, 0.28, a))
	brilho_suave(c, 130, it["cor"], 1.1 * a)
	var t: Texture2D = textura_skin(skin_ganha, "kravenox")
	var alto := 190.0 + sin(tempo * 2.4) * 4
	draw_texture_rect(t, ret_da_skin(t, Vector2(LARG / 2, r.position.y + 232), alto), false, Color(1, 1, 1, a))
	escrever_caber(tx(it["nome"]), Vector2(LARG / 2, r.end.y - 72), 22, Color(OURO, a), r.size.x - 40, true, fonte_titulo)
	escrever_caber("Já está em uso. Troque em Skins ou na Loja.", Vector2(LARG / 2, r.end.y - 40), 14, Color(0.86, 0.82, 0.9, a), r.size.x - 40, false)


# ============================================================ online: ranking semanal e Ordem (13/11)
# Usa o mesmo servidor da Cloudflare do Duelo. Só esta área usa internet; se
# estiver sem internet, os recordes e os golpes ficam guardados e vão depois.
const CATS_RANKING := [["poder", "Poder", "poder"], ["abismo", "Abismo", "dano"], ["colosso", "Colosso", "dano"], ["duelo", "Duelo", "vitórias"]]
var rank := {"cat": "poder", "dados": {}, "carregando": false, "erro": ""}
var ordem_dados := {}
var ordem_estado := {"carregando": false, "erro": ""}


func online_disponivel() -> bool:
	return not "SUBDOMINIO" in servidor_duelo


func url_api() -> String:
	return servidor_duelo.replace("wss://", "https://").replace("ws://", "http://") + "/api"


func id_jogador() -> String:
	if str(prog.get("id_jogador", "")) == "":
		var c := ""
		for _i in 20:
			c += "abcdefghijklmnopqrstuvwxyz0123456789"[randi() % 36]
		prog["id_jogador"] = c
		salvar()
	return prog["id_jogador"]


func nome_online() -> String:
	if conta() != "":
		return conta()
	return nome_duelo() if nome_duelo() != "" else "Jogador"


func chamar_api(metodo: String, caminho: String, corpo := {}) -> Dictionary:
	if em_teste() and metodo == "POST" and (caminho in ["/recorde", "/perfil", "/save/guardar", "/save/carregar", "/conta/excluir"] or caminho.begins_with("/ordem/")):
		return {"erro": "No personagem de teste nada vai para a internet."}
	var h := HTTPRequest.new()
	h.timeout = 8.0
	add_child(h)
	var post := metodo == "POST"
	var err := h.request(url_api() + caminho, ["Content-Type: application/json"], HTTPClient.METHOD_POST if post else HTTPClient.METHOD_GET, JSON.stringify(corpo) if post else "")
	if err != OK:
		h.queue_free()
		return {"erro": "sem internet"}
	var r = await h.request_completed
	h.queue_free()
	if r[0] != HTTPRequest.RESULT_SUCCESS or int(r[1]) >= 500:   # servidor fora do ar: o recorde fica na fila e vai depois
		return {"erro": "sem internet"}
	var d = JSON.parse_string(PackedByteArray(r[3]).get_string_from_utf8())
	if not (d is Dictionary):
		return {"erro": "resposta inválida"}
	if d.has("erro"):
		d["erro"] = str(d["erro"]).left(300)
	return d


# 26/12: o que vem da internet entra no formato esperado. O campo que falta ou veio de outro tipo vira o valor do modelo, e uma
# resposta torta não quebra a tela.
const FORMATO_RANKING := {"semana": "", "cat": "", "top": [{"pos": 0, "nome": "", "valor": 0, "skin": "", "eu": false}], "minha_pos": 0, "total": 0,
	"campeoes": [{"pos": 0, "nome": "", "valor": 0, "eu": false}]}
const FORMATO_ORDEM := {"codigo": "", "nome": "", "semana": "", "gigante_vida": 1, "gigante_golpes": 0, "derrubado": false,
	"membros": [{"nome": "", "golpes": 0, "eu": false}]}
const FORMATO_PERFIL := {"nome": "", "titulo": "", "skin": "", "poder": 0, "abismo": 0, "capitulos": 0, "pesadelo": 0, "skins": 0}
const FORMATO_SUGESTOES := {"lista": [{"nome": "", "texto": "", "t": 0}]}


func no_formato(v, modelo):
	match typeof(modelo):
		TYPE_DICTIONARY:
			var d: Dictionary = v if v is Dictionary else {}
			var r := {}
			for k in modelo:
				r[k] = no_formato(d.get(k), modelo[k])
			return r
		TYPE_ARRAY:
			var l := []
			if v is Array:
				for x in v:
					if typeof(x) == typeof(modelo[0]):
						l.append(no_formato(x, modelo[0]))
			return l
		TYPE_INT:
			return int(clampf(float(v), -9e15, 9e15)) if (v is float or v is int) and not is_nan(float(v)) else modelo
		TYPE_BOOL:
			return v if v is bool else modelo
		TYPE_STRING:
			return (v as String).left(600) if v is String else modelo
	return v


func enviar_online(item: Dictionary) -> void:
	if not online_disponivel() or robo:
		return
	var r: Dictionary
	if item["tipo"] == "recorde":
		r = await chamar_api("POST", "/recorde", {"id": id_jogador(), "nome": nome_online(), "cat": item["cat"], "valor": item["valor"], "skin": skin_atual()})
	else:
		r = await chamar_api("POST", "/ordem/%s/dano" % item["codigo"], {"id": id_jogador(), "dano": item["golpes"]})
		if not r.has("erro") and tela == "ordem":
			ordem_dados = no_formato(r, FORMATO_ORDEM)
	if str(r.get("erro", "")) == "sem internet":
		var pend: Array = prog.get("pendentes_online", [])
		if pend.size() < 50:
			pend.append(item)
		prog["pendentes_online"] = pend
		salvar()


func reenviar_pendentes() -> void:
	var pend: Array = prog.get("pendentes_online", [])
	if pend.is_empty():
		return
	prog["pendentes_online"] = []
	salvar()
	for item in pend:
		enviar_online(item)


func enviar_recorde(cat: String, valor: int) -> void:
	if valor > 0:
		enviar_online({"tipo": "recorde", "cat": cat, "valor": valor})


# Golpes no Gigante da Ordem: o dano do Colosso dividido pelo dano básico (o nível não pesa demais).
func golpes_colosso(dano: float) -> int:
	return int(dano / (14.0 * (1.0 + cresce_esp()) * mult_dano()))


# ------------------------------------------------------------ telas
func carregar_ranking() -> void:
	rank["carregando"] = true
	rank["erro"] = ""
	var cat: String = rank["cat"]   # se a pessoa trocar de aba enquanto espera, esta resposta é jogada fora
	reenviar_pendentes()
	if rank["cat"] == "poder" and online_disponivel():
		# manda o poder de agora antes de buscar, para a pessoa já aparecer
		await chamar_api("POST", "/recorde", {"id": id_jogador(), "nome": nome_online(), "cat": "poder", "valor": poder(), "skin": skin_atual()})
		prog["poder_env"] = {"v": poder(), "t": agora()}
	var r := await chamar_api("GET", "/ranking?cat=%s&id=%s" % [cat, id_jogador()])
	if rank["cat"] != cat:
		return
	rank["carregando"] = false
	if r.has("erro"):
		rank["erro"] = "Sem internet: o ranking precisa de internet." if r["erro"] == "sem internet" else str(r["erro"])
		return
	r = no_formato(r, FORMATO_RANKING)
	rank["dados"] = r
	for c in r["campeoes"]:
		if c["eu"] and int(c["pos"]) == 1:
			prog["titulo"] = tx("Soberano da Semana") + " (" + tx(nome_cat(rank["cat"])) + ")"
			prog["soberano"] = true
			salvar()


func nome_cat(cat: String) -> String:
	for c in CATS_RANKING:
		if c[0] == cat:
			return c[1]
	return cat


func carregar_ordem() -> void:
	var cod := str(prog.get("ordem", ""))
	if cod == "":
		return
	ordem_estado["carregando"] = true
	ordem_estado["erro"] = ""
	reenviar_pendentes()
	var r := await chamar_api("GET", "/ordem/%s?id=%s" % [cod, id_jogador()])
	ordem_estado["carregando"] = false
	if r.has("erro"):
		if r["erro"] == "Ordem não encontrada":
			prog.erase("ordem")
			salvar()
		ordem_estado["erro"] = "Sem internet: a Ordem precisa de internet." if r["erro"] == "sem internet" else str(r["erro"])
		return
	ordem_dados = no_formato(r, FORMATO_ORDEM)


func criar_ordem() -> void:
	if not await pedir_nome_duelo():
		return
	var n: String = await perguntar("Nome da sua Ordem:", "Ordem do Cisma")
	n = n.strip_edges()
	if n == "":
		return
	ordem_estado["carregando"] = true
	var r := await chamar_api("POST", "/ordem/criar", {"id": id_jogador(), "nome": nome_online(), "ordem": n})
	ordem_estado["carregando"] = false
	if r.has("erro"):
		ordem_estado["erro"] = "Sem internet: a Ordem precisa de internet." if r["erro"] == "sem internet" else str(r["erro"])
		return
	prog["ordem"] = str(r.get("codigo", ""))
	salvar()
	ordem_dados = no_formato(r, FORMATO_ORDEM)
	som("nivel")


func entrar_ordem() -> void:
	if not await pedir_nome_duelo():
		return
	var c := ""
	c = await perguntar("Código da Ordem (5 letras):", "", true)
	c = c.strip_edges().to_upper().replace(" ", "")
	if c.length() != 5:
		if c != "":
			popup = {"titulo": "ORDEM", "texto": "O código da Ordem tem 5 letras."}
		return
	ordem_estado["carregando"] = true
	var r := await chamar_api("POST", "/ordem/%s/entrar" % c, {"id": id_jogador(), "nome": nome_online()})
	ordem_estado["carregando"] = false
	if r.has("erro"):
		ordem_estado["erro"] = "Sem internet: a Ordem precisa de internet." if r["erro"] == "sem internet" else str(r["erro"])
		return
	prog["ordem"] = c
	salvar()
	ordem_dados = no_formato(r, FORMATO_ORDEM)
	som("nivel")


func sair_da_ordem() -> void:
	var cod := str(prog.get("ordem", ""))
	prog.erase("ordem")
	salvar()
	ordem_dados = {}
	if cod != "":
		chamar_api("POST", "/ordem/%s/sair" % cod, {"id": id_jogador()})


func pegar_premio_ordem() -> void:
	var sem := str(ordem_dados.get("semana", ""))
	if not ordem_dados.get("derrubado", false) or prog.get("ordem_premio", "") == sem:
		return
	prog["ordem_premio"] = sem
	prog["chance_skin"] = mini(100, chance_skin() + 5)
	ganhar(30 + 2 * mundo_de(int(prog["liberado"])), "GIGANTE DERRUBADO!")
	popup["extra"] = tx("+5% de chance de skin no baú das fases")


func ret_online(n: int) -> Rect2:
	return Rect2(24, 200 + n * 130, LARG - 48, 116)


func desenhar_online() -> void:
	desenhar_fundo(0.65)
	cabecalho("ONLINE", "Só esta área usa internet. O resto do jogo funciona sem ela.")
	if conta() != "":
		escrever(tx("Conta: %s") % conta() + "  ·  " + tx("toque para entrar de novo"), Vector2(LARG / 2, 166), 14, OURO, false)
	else:
		botao(Rect2(LARG / 2 - 120, 150, 240, 34), "Criar conta ou entrar", OURO, true, true)
	var itens := [["ranking", "Ranking semanal", "Os melhores da semana em Poder, Abismo, Colosso e Duelo. Toda segunda recomeça; o 1º vira Soberano da Semana."],
		["ordem", "Ordem", "O seu clã. Toda semana, derrubem juntos o Gigante do Vazio: cada partida no Colosso conta. Prêmio para todos."],
		["duelo", "Duelo ao vivo", "Você contra um amigo, ao mesmo tempo, contra a mesma horda."]]
	for i in itens.size():
		var r := ret_online(i)
		caixa(r, Color(0.06, 0.05, 0.08, 0.93), 12, 1, Color(OURO, 0.7), true, 6)
		draw_texture_rect(ui("botao_redondo"), Rect2(r.position + Vector2(12, 22), Vector2(72, 72)), false)
		icone_modo(itens[i][0], r.position + Vector2(48, 58), true)
		escrever_esq(itens[i][1], r.position + Vector2(92, 36), 18, OURO, fonte_titulo)
		texto_quebrado(itens[i][2], r.position + Vector2(92, 46), r.size.x - 142, 13, Color8(220, 210, 230), 4)
		icone_ui("seta", Vector2(r.end.x - 26 + sin(tempo * 3 + i) * 1.5, r.get_center().y), 26, Color(1, 1, 1, 0.9))
	if conta() != "":
		botao_ic(ret_sugestao(), "Enviar sugestão", AZUL, "missoes", true)
		if bool(prog.get("admin", false)):
			botao(ret_ver_sugestoes(), "Ver sugestões", OURO, true, false)
		botao(ret_excluir(), "Excluir conta", CINZA, true, false)
	desenhar_abas()
	desenhar_popup()


func ret_sugestao() -> Rect2:
	return Rect2(24, ALT - 224, LARG / 2 - 30, 42) if bool(prog.get("admin", false)) else Rect2(LARG / 2 - 120, ALT - 224, 240, 42)


func ret_ver_sugestoes() -> Rect2:
	return Rect2(LARG / 2 + 6, ALT - 224, LARG / 2 - 30, 42)


func ret_excluir() -> Rect2:
	return Rect2(LARG / 2 - 90, ALT - 166, 180, 34)


func clique_online(p: Vector2) -> void:
	if conta() != "" and ret_excluir().has_point(p):
		if await confirmar("Excluir conta", "Isso apaga do servidor a sua conta, o perfil, o progresso guardado nela e o seu lugar no ranking. O progresso deste celular continua.", "Excluir"):
			excluir_conta()
		return
	if conta() != "" and ret_sugestao().has_point(p):
		enviar_sugestao()
		return
	if conta() != "" and bool(prog.get("admin", false)) and ret_ver_sugestoes().has_point(p):
		ir_para("sugestoes")
		carregar_sugestoes()
		return
	if p.y > 150 and p.y < 184:
		abrir_conta()   # com conta: serve para entrar de novo (ou em outra conta)
		return
	for i in 3:
		if ret_online(i).has_point(p):
			som("gema")
			match i:
				0:
					ir_para("ranking")
					carregar_ranking()
				1:
					ir_para("ordem")
					carregar_ordem()
				2:
					ir_para("duelo")
			return


# Quantos nomes cabem entre as abas e o rodapé (o servidor manda até 20).
func linhas_ranking(top: Array) -> int:
	return mini(top.size(), int((ALT - 218 - 192) / 36))


func desenhar_ranking() -> void:
	desenhar_fundo(0.7)
	cabecalho("RANKING SEMANAL", "Toda segunda-feira recomeça. O 1º lugar vira Soberano da Semana.")
	for i in CATS_RANKING.size():
		var r := aba_ranking(i)
		botao(r, CATS_RANKING[i][1], OURO, true, rank["cat"] == CATS_RANKING[i][0])
	var d: Dictionary = rank["dados"]
	if rank["carregando"]:
		escrever("Carregando…", Vector2(LARG / 2, 300), 18, BRANCO, true)
	elif rank["erro"] != "":
		texto_quebrado(rank["erro"], Vector2(40, 280), LARG - 80, 16, Color8(255, 150, 140), 3, true)
	elif not d.is_empty():
		var unidade: String = CATS_RANKING[CATS_RANKING.map(func(c): return c[0]).find(rank["cat"])][2]
		escrever(tx("Semana %s · %d jogadores") % [str(d.get("semana", "")).substr(6), int(d.get("total", 0))], Vector2(LARG / 2, 176), 13, CINZA, false)
		var top: Array = d.get("top", [])
		if top.is_empty():
			escrever("Ninguém jogou esta semana ainda. Seja o primeiro!", Vector2(LARG / 2, 260), 15, BRANCO, true)
		for k in linhas_ranking(top):
			var l: Dictionary = top[k]
			var y := 192 + k * 36
			var eu: bool = l.get("eu", false)
			caixa(Rect2(16, y, LARG - 32, 32), Color8(50, 36, 20) if eu else Color(0.06, 0.05, 0.08, 0.9), 6, 1, OURO if eu else Color(PEDRA_BORDA, 0.8))
			var cor_pos: Color = [OURO, Color8(200, 200, 215), Color8(205, 130, 70)][int(l["pos"]) - 1] if int(l["pos"]) in [1, 2, 3] else CINZA
			escrever_esq(lugar(int(l["pos"])), Vector2(28, y + 22), 16, cor_pos, fonte_titulo)
			var sk_l := str(l.get("skin", ""))
			var tk_l: Texture2D = skin_mini(sk_l) if sk_l != "" and item_loja("skin_" + sk_l).size() > 0 else tex["kravenox"]
			if tk_l != null:
				draw_texture_rect(tk_l, ret_da_skin(tk_l, Vector2(84, y + 30), 28), false)
			escrever_esq(str(l["nome"]), Vector2(104, y + 22), 16, BRANCO)
			var v := "%s %s" % [num_curto(int(l["valor"])), tx(unidade)]
			var wv := fonte.get_string_size(v, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
			escrever_esq(v, Vector2(LARG - 28 - wv, y + 22), 15, OURO)
		var minha := int(d.get("minha_pos", 0))
		if conta() == "":
			pass
		else:
			escrever(tx("Sua posição: %dº") % minha if minha > 0 else tx("Você ainda não jogou esta categoria nesta semana"), Vector2(LARG / 2, ALT - 178), 15, OURO if minha > 0 else CINZA, true)
		var camp: Array = d.get("campeoes", [])
		if not camp.is_empty():
			var nomes := []
			for c in camp:
				nomes.append("%s %s" % [lugar(int(c["pos"])), c["nome"]])
			escrever(tx("Semana passada: ") + "  ".join(nomes), Vector2(LARG / 2, ALT - 154), 13, Color8(200, 170, 255), false)
	if conta() == "" and not rank["carregando"]:
		escrever("Crie uma conta para aparecer no ranking", Vector2(LARG / 2, ALT - 206), 15, BRANCO, true)
		botao(Rect2(LARG / 2 - 120, ALT - 190, 240, 44), "Criar conta ou entrar", OURO, true, true)
	botao(Rect2(LARG / 2 - 70, ALT - 134, 140, 40), "Atualizar", AZUL, true, false)
	if conta() != "" and not rank["dados"].is_empty() and perfil_aberto.is_empty():
		escrever("Toque num nome para ver o perfil", Vector2(LARG / 2, ALT - 202), 13, Color8(200, 170, 255), false)
	desenhar_perfil()
	desenhar_abas()


func clique_ranking(p: Vector2) -> void:
	if not perfil_aberto.is_empty():
		perfil_aberto = {}
		return
	var top_r: Array = rank["dados"].get("top", []) if rank["dados"] is Dictionary else []
	for k in linhas_ranking(top_r):
		if Rect2(16, 192 + k * 36, LARG - 32, 32).has_point(p):
			som("gema")
			abrir_perfil(str(top_r[k]["nome"]))
			return
	for i in CATS_RANKING.size():
		if aba_ranking(i).has_point(p):
			rank["cat"] = CATS_RANKING[i][0]
			rank["dados"] = {}
			carregar_ranking()
			return
	if conta() == "" and Rect2(LARG / 2 - 120, ALT - 190, 240, 44).has_point(p):
		abrir_conta()
		return
	if Rect2(LARG / 2 - 70, ALT - 134, 140, 40).has_point(p):
		carregar_ranking()


func desenhar_ordem() -> void:
	desenhar_fundo(0.68)
	cabecalho("ORDEM", "O seu clã: juntem golpes contra o Gigante da semana.")
	var d := ordem_dados
	if str(prog.get("ordem", "")) == "":
		cena_da_ordem(478.0)
		texto_quebrado("Uma Ordem é o seu clã. Toda semana nasce um Gigante do Vazio para a Ordem inteira: cada partida no Colosso conta golpes. Derrubando, todos ganham fragmentos e mais chance de skin.", Vector2(36, 140), LARG - 72, 15, BRANCO, 6, true)
		botao(Rect2(90, 330, 300, 58), "Criar uma Ordem", VERMELHO, true, true)
		botao(Rect2(90, 402, 300, 58), "Entrar com código", AZUL, true, false)
	elif ordem_estado["carregando"] and d.is_empty():
		escrever("Carregando…", Vector2(LARG / 2, 300), 18, BRANCO, true)
	elif d.is_empty():
		texto_quebrado(str(ordem_estado["erro"]), Vector2(40, 280), LARG - 80, 16, Color8(255, 150, 140), 3, true)
		botao(Rect2(LARG / 2 - 70, 380, 140, 40), "Tentar de novo", AZUL, true, false)
	else:
		escrever(str(d["nome"]), Vector2(LARG / 2, 140), 24, OURO, true, fonte_titulo)
		escrever(tx("Código para convidar: %s") % str(d["codigo"]), Vector2(LARG / 2, 172), 16, BRANCO, true)
		# o Gigante da semana
		var vida := maxf(1.0, float(d["gigante_vida"]))
		var feito := float(d["gigante_golpes"])
		var rg := Rect2(14, 192, LARG - 28, 122)
		caixa(rg, Color(0.06, 0.05, 0.08, 0.95), 12, 1, Color(OURO, 0.75), true, 6)
		cobrir(cartaz_do_modo("colosso"), rg.grow(-5), Color.WHITE if not d["derrubado"] else Color(0.42, 0.42, 0.46))
		escrever_esq("GIGANTE DO VAZIO", rg.position + Vector2(18, 40), 18, Color8(255, 222, 150), fonte_titulo)
		var falta := maxi(0, int(vida - feito))
		texto_quebrado(tx("GIGANTE DERRUBADO!") if d["derrubado"] else tx("faltam %s golpes para cair") % num_grande(falta), rg.position + Vector2(18, 50), 176, 14, OURO if d["derrubado"] else Color8(236, 230, 242), 3)
		var barra := Rect2(24, 322, LARG - 48, 24)
		barra_cheia(barra, clampf(1.0 - feito / vida, 0, 1), Color8(190, 130, 255), Color8(84, 36, 150))
		escrever("%s / %s" % [num_grande(falta), num_grande(vida)], barra.get_center(), 14, BRANCO, true)
		var membros: Array = d["membros"]
		var cabem := int((ALT - 214 - 366) / 30)
		for k in mini(membros.size(), cabem):
			var m: Dictionary = membros[k]
			var y := 366 + k * 30
			placa9("barra", Rect2(24, y - 1, LARG - 48, 28), 9, Color.WHITE if m.get("eu", false) else Color(0.75, 0.73, 0.80))
			escrever_esq(("➤ " if m.get("eu", false) else "") + str(m["nome"]), Vector2(40, y + 18), 15, OURO if m.get("eu", false) else BRANCO)
			var g := tx("%d golpes") % int(m["golpes"])
			escrever_esq(g, Vector2(LARG - 40 - fonte.get_string_size(g, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x, y + 18), 14, Color8(206, 198, 216))
		if membros.size() > cabem:
			escrever(tx("+ %d membros") % (membros.size() - cabem), Vector2(LARG / 2, ALT - 208), 13, CINZA, false)
		if d["derrubado"] and prog.get("ordem_premio", "") != str(d["semana"]):
			botao(Rect2(90, ALT - 198, 300, 50), "Pegar a recompensa!", OURO, true, true)
		else:
			botao(Rect2(90, ALT - 198, 300, 50), "Lutar no Colosso", VERMELHO, true, true)
		botao(Rect2(LARG / 2 - 90, ALT - 136, 180, 36), "Sair da Ordem", CINZA, true, false)
	desenhar_abas()
	desenhar_popup()


func clique_ordem(p: Vector2) -> void:
	if str(prog.get("ordem", "")) == "":
		if Rect2(90, 330, 300, 58).has_point(p):
			criar_ordem()
		elif Rect2(90, 402, 300, 58).has_point(p):
			entrar_ordem()
		return
	if ordem_dados.is_empty():
		if Rect2(LARG / 2 - 70, 380, 140, 40).has_point(p):
			carregar_ordem()
		return
	if Rect2(90, ALT - 198, 300, 50).has_point(p):
		if ordem_dados["derrubado"] and prog.get("ordem_premio", "") != str(ordem_dados["semana"]):
			pegar_premio_ordem()
		elif int(prog["liberado"]) >= 10:
			comecar_modo("colosso")
		else:
			popup = {"titulo": "ORDEM", "texto": "O Colosso abre no capítulo 10. Até lá, ajude a Ordem avançando nos capítulos."}
	elif Rect2(LARG / 2 - 90, ALT - 136, 180, 36).has_point(p):
		if await confirmar("Sair da Ordem", "Para voltar, você vai precisar do código de convite: %s." % str(prog.get("ordem", "")), "Sair"):
			sair_da_ordem()



# ============================================================ Abismo: trilha de 5 em 5 e recorde ao vivo (14/11)
func desenhar_trilha_abismo() -> void:
	var y := 60.0
	var x0 := 70.0
	var x1 := LARG - 70.0
	var atual := onda if estado == "onda" else onda + 1
	var bloco := ((atual - 1) / 5) * 5
	draw_line(Vector2(x0, y), Vector2(x1, y), Color(0, 0, 0, 0.7), 5)
	var feito := clampf((atual - bloco - 1) / 4.0, 0, 1)
	if feito > 0:
		draw_line(Vector2(x0, y), Vector2(x0 + (x1 - x0) * feito, y), SANGUE, 3)
	for k in range(1, 6):
		var n := bloco + k
		var p := Vector2(x0 + (x1 - x0) * (k - 1) / 4.0, y)
		var feita := n < atual
		var e_atual := n == atual
		if k == 5:
			# a cada 5 ondas, um chefe
			var r := 10.0
			if e_atual:
				brilho_suave(p, 26, ROXO, 1.4)
			var d := PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0)])
			draw_colored_polygon(d, PEDRA_ESC)
			var d2 := d.duplicate()
			d2.append(d[0])
			draw_polyline(d2, SANGUE if feita else ROXO, 2, true)
		else:
			if e_atual:
				brilho_suave(p, 20, VERMELHO, 1.5)
			draw_circle(p, 8.5, TINTA)
			draw_circle(p, 7, VERMELHO if e_atual else (SANGUE if feita else PEDRA_CLARA))
		escrever(str(n), p + Vector2(0, 19), 11, BRANCO if e_atual else CINZA, true)


func recorde_abismo_ao_vivo() -> int:
	return maxi(int(prog.get("abismo_rec", 0)), maxi(0, onda - 1) if estado == "onda" else onda)


# Botão Recomeçar (15/11): entre as ondas, larga a partida e começa do zero.
# No Abismo conta como fim de partida (recorde e fragmentos do que já fez).
var reiniciar_ate := -1.0


func pode_reiniciar() -> bool:
	# o Desafio do Dia não recomeça: é uma tentativa por dia
	return tela == "jogo" and estado in ["loja", "onda"] and not em_risco and tipo_partida in ["capitulo", "abismo"]


func reiniciar_partida() -> void:
	reiniciar_ate = -1.0
	var tp := tipo_partida
	if tp == "abismo":
		fim_abismo()
	limpar_partida()
	match tp:
		"abismo":
			comecar_abismo()
		"desafio":
			comecar_desafio()
		_:
			comecar_capitulo(capitulo)
	aviso("Partida recomeçada", 2.0)


func pontos_esp_ao_vivo() -> int:
	if esp.get("id", "") == "colosso":
		return int(esp.get("dano", 0.0))
	return int(esp.get("pontos", 0))


func formato_rec_esp(id: String, v: int) -> String:
	if id == "refugio":
		return "%d:%02d" % [v / 60, v % 60]
	return str(v)


# ------------------------------------------------------------ recorde de dano do Abismo (15/11)
# Pedido do Rone: em vez de "quantas ondas aguentou", o recorde é o dano total
# da partida, um número grande que sobe a cada golpe. A onda continua no alto.
var dano_partida := 0.0


func recorde_dano_ao_vivo() -> int:
	return maxi(int(prog.get("abismo_dano", 0)), int(dano_partida))


func num_grande(v) -> String:
	var t := str(int(v))
	var sep := "," if idioma == "en" else "."
	var r := ""
	while t.length() > 3:
		r = sep + t.substr(t.length() - 3) + r
		t = t.substr(0, t.length() - 3)
	return t + r


# Lugar no ranking: "2º" em português, "#2" em inglês.
func lugar(n: int) -> String:
	return "#%d" % n if idioma == "en" else "%dº" % n


# Número com uma ou duas casas, com a vírgula ou o ponto da língua.
func num_dec(v: float, casas := 1) -> String:
	return String.num(v, casas).replace(".", "." if idioma == "en" else ",")


func num_curto(v: int) -> String:
	var dec := "." if idioma == "en" else ","
	if v >= 1000000000:
		return String.num(v / 1e9, 1).replace(".", dec) + (" bi" if idioma != "en" else "B")
	if v >= 1000000:
		return String.num(v / 1e6, 1).replace(".", dec) + (" mi" if idioma != "en" else "M")
	if v >= 10000:
		return String.num(v / 1e3, 0) + (" mil" if idioma != "en" else "K")
	return num_grande(v)


func desenhar_dano_abismo() -> void:
	var r := Rect2(16, 132, LARG - 160, 26)
	var novo := dano_partida > 0 and int(dano_partida) >= int(prog.get("abismo_dano", 0)) and int(prog.get("abismo_dano", 0)) > 0
	caixa(r, Color(0.07, 0.04, 0.05, 0.9), 8, 1, Color(OURO if novo else VERMELHO, 0.7))
	var wd := fonte_titulo.get_string_size(tx("DANO"), HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	escrever_esq(tx("DANO"), r.position + Vector2(12, 18), 12, Color8(255, 150, 120), fonte_titulo)
	escrever_esq(num_grande(dano_partida), r.position + Vector2(22 + wd, 19), 16, OURO if novo else BRANCO)


# ------------------------------------------------------------ ranking de poder (15/11)
# O PODER do Kravenox (melhorias + capítulos vencidos) vai para o ranking
# quando muda, ou a cada 6 h jogando (o ranking é por semana).
func checar_poder() -> void:
	if robo or not online_disponivel():
		return
	var pe: Dictionary = prog.get("poder_env", {})
	var v := poder()
	var faz := absf(agora() - float(pe.get("t", 0.0)))
	if faz < 120.0:
		return   # no máximo um envio a cada 2 minutos
	if int(pe.get("v", -1)) == v and faz < 6 * 3600:
		enviar_perfil()
		return
	prog["poder_env"] = {"v": v, "t": agora()}
	enviar_recorde("poder", v)
	enviar_perfil()


func aba_ranking(i: int) -> Rect2:
	var w := (LARG - 32 - 6 * (CATS_RANKING.size() - 1)) / CATS_RANKING.size()
	return Rect2(16 + i * (w + 6), 118, w, 40)


# ------------------------------------------------------------ conta (15/11)
# Usuário e senha para o ranking mostrar quem é quem (antes ficava todo mundo
# "Jogador") e para juntar o mesmo jogador em dois celulares. A senha vai só
# para o servidor, que guarda um hash; no aparelho fica só o nome da conta.
# O jogo continua todo offline: a conta só serve para a parte online.


func conta() -> String:
	return str(prog.get("conta", ""))


var conta_pedida := false


func numero_do_save(k: String) -> float:
	var v = prog.get(k, 0)
	return float(v) if v is float or v is int else 0.0


# 22/12: na primeiríssima vez o jogador vai direto jogar (na abertura há o botão
# "Já tenho conta"); o pedido aparece depois do segundo capítulo. 23/12: espera as
# outras janelas fecharem e não insiste a cada abertura: volta depois de 3 dias ou
# de 4 capítulos novos. Quem já entrou neste celular não vê nada.
func talvez_pedir_conta() -> void:
	if conta_pedida or tela != "inicio" or not popup.is_empty() or skin_ganha_t > 0.0 or (conta() == "" and prog["feitos"].size() < 2):
		return
	conta_pedida = true
	if robo or not online_disponivel() or DisplayServer.get_name() == "headless":
		return
	if conta() != "" and str(prog.get("token", "")) != "":
		baixar_save(false)   # se este celular perdeu o progresso, volta o da conta
	elif conta() != "":
		abrir_conta(true)    # conta antiga, de antes do progresso na nuvem: entra de novo
	elif agora() - numero_do_save("conta_em") > 3 * 86400 or prog["feitos"].size() >= int(numero_do_save("conta_cap")) + 4:
		prog["conta_em"] = agora()
		prog["conta_cap"] = prog["feitos"].size()
		salvar()
		abrir_conta(true)


func abrir_conta(entrada := false) -> void:
	var nota := "Primeira vez? Escolha um usuário e uma senha e toque em Criar conta. No outro celular, use os mesmos e toque em Entrar."
	var itens := []
	if entrada:
		nota = "Já tem conta? Use o mesmo usuário e a mesma senha e toque em Entrar."
		itens = ["Trocou de celular? O progresso volta inteiro.", "O seu nome aparece no ranking da semana.", "É grátis: só um usuário e uma senha."]
	var r := await formulario("Guarde o seu progresso" if entrada else "Conta Kravenox", nota,
		[{"rotulo": "Usuário", "senha": false, "auto": "username", "max": 16}, {"rotulo": "Senha", "senha": true, "auto": "current-password", "max": 64}],
		[{"id": "entrar", "texto": "Entrar"}, {"id": "criar", "texto": "Criar conta", "cheio": true},
			{"id": "cancelar", "texto": "Agora não" if entrada else "Cancelar", "linha": true}], itens)
	if str(r["acao"]) in ["criar", "entrar"] and r["valores"].size() >= 2:
		enviar_conta(str(r["acao"]), str(r["valores"][0]).strip_edges(), str(r["valores"][1]))


func enviar_conta(acao: String, usuario: String, senha: String) -> void:
	popup = {"titulo": "CONTA", "texto": "Conectando…"}
	var r := await chamar_api("POST", "/conta/" + acao, {"usuario": usuario, "senha": senha, "id": id_jogador()})
	if r.has("erro"):
		popup = {"titulo": "CONTA", "texto": "Sem internet: a conta precisa de internet." if r["erro"] == "sem internet" else str(r["erro"])}
		som("dano")
		return
	prog["conta"] = str(r.get("nome", usuario))
	prog["nome_duelo"] = prog["conta"]
	if acao == "entrar" and str(r.get("id", "")) != "":
		prog["id_jogador"] = str(r["id"])   # o mesmo jogador nos dois celulares
	prog["token"] = str(r.get("token", ""))
	prog["admin"] = bool(r.get("admin", false))
	prog["perfil_env"] = {}
	prog["poder_env"] = {}
	salvar()
	som("nivel")
	popup = {"titulo": "CONTA", "texto": (tx("Conta criada! Bem-vindo, %s.") if acao == "criar" else tx("Bem-vindo de volta, %s!")) % prog["conta"]}
	if acao == "entrar":
		await baixar_save(true)   # traz o progresso guardado na conta, se for maior
	subir_save(true)
	if tela == "ranking":
		carregar_ranking()


# A janela de texto do site (conta, códigos, sugestão), com a cara das janelas do jogo.
# 23/12: vale para tudo; antes os códigos usavam a caixa cinza do navegador, que
# o navegador de dentro do WhatsApp e do Instagram às vezes nem abre.
const JS_JANELA := """
window.kxJanela = function (dados, cb) {
  var d = JSON.parse(dados);
  var velho = document.getElementById('kx-janela'); if (velho) velho.remove();
  function el(tag, css, texto, pai) {
    var e = document.createElement(tag); e.style.cssText = css;
    if (texto) e.textContent = texto;
    if (pai) pai.appendChild(e);
    return e;
  }
  var corte = 'clip-path:polygon(14px 0,calc(100% - 14px) 0,100% 14px,100% calc(100% - 14px),calc(100% - 14px) 100%,14px 100%,0 calc(100% - 14px),0 14px);';
  var f = el('div', 'position:fixed;inset:0;background:rgba(6,3,12,.8);display:flex;align-items:center;justify-content:center;z-index:9999;padding:12px;box-sizing:border-box;font-family:system-ui,-apple-system,sans-serif;-webkit-user-select:none;user-select:none');
  f.id = 'kx-janela';
  var fora = el('div', corte + 'background:linear-gradient(#f3d28c,#8a5a22 50%,#dba756);padding:2px;width:min(390px,94vw);max-height:96%;display:flex;box-sizing:border-box', '', f);
  var c = el('div', corte + 'background:radial-gradient(130% 80% at 50% 0,#35254f,#171021 72%);padding:20px 20px 14px;width:100%;box-sizing:border-box;color:#eee6f2;overflow:auto', '', fora);
  if (d.titulo) el('div', 'font-family:Georgia,Times,serif;font-weight:bold;font-size:22px;letter-spacing:.02em;text-align:center;margin:0 0 14px;color:#ffe0a0;text-shadow:0 2px 0 #4a2a0c', d.titulo, c);
  (d.itens || []).forEach(function (t, k) {
    var l = el('div', 'display:flex;gap:10px;align-items:flex-start;margin:0 0 9px;font-size:15px;line-height:1.35', '', c);
    if (d.passos) el('span', 'flex:none;width:22px;height:22px;border-radius:50%;background:linear-gradient(#f2c56c,#a7681f);color:#2a1505;font-weight:bold;font-size:14px;line-height:22px;text-align:center', String(k + 1), l);
    else el('span', 'flex:none;width:20px;height:20px;border-radius:50%;background:#2f8a50;color:#fff;font-size:13px;line-height:20px;text-align:center', '\u2713', l);
    el('span', '', t, l);
  });
  if (d.texto) el('div', 'font-size:16px;line-height:1.4;margin:0 0 12px', d.texto, c);
  var entradas = [];
  function responder(acao) {
    var v = entradas.map(function (i) { return i.value; });
    f.remove();
    cb(JSON.stringify({acao: acao, valores: v}));
  }
  var principal = (d.botoes.filter(function (b) { return b.cheio; })[0] || d.botoes[0]).id;
  (d.campos || []).forEach(function (cp) {
    if (cp.rotulo) el('div', 'font-size:14px;color:#d9c7a0;margin:4px 0 4px', cp.rotulo, c);
    var i = el(cp.longo ? 'textarea' : 'input', 'width:100%;box-sizing:border-box;margin:0 0 10px;padding:12px;font-size:17px;border-radius:8px;border:1px solid #8a6d3b;background:#100b18;color:#fff;outline:none;resize:none;-webkit-user-select:text;user-select:text;font-family:inherit', '', c);
    if (cp.longo) { i.rows = 5; i.readOnly = true; i.style.fontSize = '13px'; i.style.wordBreak = 'break-all'; }
    else {
      i.type = cp.senha ? 'password' : 'text';
      i.autocapitalize = cp.auto ? 'none' : 'sentences'; i.setAttribute('autocorrect', 'off'); i.spellcheck = false;
      i.autocomplete = cp.auto || 'off';
      if (cp.max) i.maxLength = cp.max;
    }
    i.value = cp.inicial || '';
    i.onfocus = function () { i.style.borderColor = '#ffe0a0'; };
    i.onblur = function () { i.style.borderColor = '#8a6d3b'; };
    i.onkeydown = function (ev) {
      ev.stopPropagation();
      if (ev.key !== 'Enter' || cp.longo) return;
      var k = entradas.indexOf(i);
      if (k < entradas.length - 1) entradas[k + 1].focus(); else if (entradas.length === 1) responder(principal); else i.blur();
    };
    entradas.push(i);
  });
  if (d.nota) el('div', 'font-size:13px;line-height:1.4;color:#b8acc8;margin:0 0 12px', d.nota, c);
  var linha = el('div', 'display:flex;gap:10px;margin:2px 0 0', '', c);
  d.botoes.forEach(function (b) {
    var estilo = 'flex:1;min-height:48px;padding:10px 6px;font-size:17px;font-weight:bold;border-radius:9px;font-family:inherit;';
    if (b.cheio) estilo += 'border:1px solid #ffe2a0;background:linear-gradient(#f2c56c,#a7681f);color:#2a1505';
    else if (b.perigo) estilo += 'border:1px solid #ff9a90;background:linear-gradient(#cf3338,#74101a);color:#fff';
    else if (b.linha) estilo = 'display:block;width:100%;min-height:42px;margin-top:6px;border:0;background:none;color:#b8acc8;font-size:16px;font-family:inherit';
    else estilo += 'border:1px solid #8a6d3b;background:linear-gradient(#41315c,#231a33);color:#f3d596';
    var bt = el('button', estilo, b.texto, b.linha ? c : linha);
    bt.onclick = function () {
      if (b.instalar && window.kxInstala) {
        var ev = window.kxInstala; window.kxInstala = null; ev.prompt();
        ev.userChoice.then(function (r) { responder(r.outcome === 'accepted' ? 'instalou' : 'nao'); }, function () { responder('nao'); });
        return;
      }
      if (b.copiar) {
        var i = entradas[0]; i.focus(); i.select();
        try { i.setSelectionRange(0, i.value.length); } catch (x) {}
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (x) {}
        if (navigator.clipboard) navigator.clipboard.writeText(i.value).catch(function () {});
        bt.textContent = b.copiado;
        return;
      }
      responder(b.id);
    };
  });
  document.body.appendChild(f);
  if (entradas.length && !d.campos[0].longo && !d.itens.length) setTimeout(function () { entradas[0].focus(); }, 60);
};
"""


# ============================================================ 15/11: para quem já está avançado
# Skins de conquista e do evento da semana, coleção de skins, rastro da skin,
# perfil no ranking, sugestões para o Rone e aviso de "passaram você".
# Tudo só visual ou social: nada deixa o Kravenox mais forte.

# ------------------------------------------------------------ evento da semana
# Gira sozinho toda segunda-feira (pela data do aparelho, funciona offline).
# A meta conta o que a pessoa fizer naquela semana; o prêmio é uma skin que só
# sai no evento (quem já tem ganha fragmentos em dobro).
const EVENTOS := [
	{"id": "thornox", "nome": "Semana do Thornox", "desc": "Derrote %s chefes", "total": "chefes", "meta": 25, "skin": "musgo", "cor": Color8(180, 230, 100)},
	{"id": "caca", "nome": "Semana da Caçada", "desc": "Derrote %s monstros", "total": "mortes", "meta": 2500, "skin": "prata", "cor": Color8(230, 235, 250)},
	{"id": "abismo", "nome": "Semana do Abismo", "desc": "Some %s de dano no Abismo", "total": "dano_abismo", "meta": 3000000, "skin": "estelar", "cor": Color8(150, 170, 255)},
	{"id": "forja", "nome": "Semana da Forja", "desc": "Faça %s fusões de poderes", "total": "fusoes", "meta": 60, "skin": "forja", "cor": Color8(255, 140, 40)},
]
const PREMIO_EVENTO := 40
var dano_evento := 0.0


func semana_idx() -> int:
	return int(floor((dia_hoje() + 3.0) / 7.0))   # muda na segunda-feira


func evento_atual() -> Dictionary:
	return EVENTOS[semana_idx() % EVENTOS.size()]


func total_de(id: String) -> int:
	return int(prog.get("total", {}).get(id, 0))


func estado_evento() -> Dictionary:
	var e = prog.get("evento", {})
	if not (e is Dictionary) or int(e.get("semana", -1)) != semana_idx():
		e = {"semana": semana_idx(), "base": total_de(evento_atual()["total"]), "feito": false, "visto": false}
		prog["evento"] = e
	return e


func progresso_evento() -> int:
	var ev := evento_atual()
	return clampi(total_de(ev["total"]) - int(estado_evento()["base"]), 0, int(ev["meta"]))


func evento_cumprido_sem_ver() -> bool:
	var e := estado_evento()
	return bool(e["feito"]) and not bool(e.get("visto", false))


func dias_evento() -> int:
	return 7 - ((dia_hoje() + 3) % 7)


func desenhar_evento() -> void:
	desenhar_fundo(0.7)
	cabecalho("EVENTO DA SEMANA", "Muda toda segunda-feira e funciona sem internet.")
	var ev := evento_atual()
	var e := estado_evento()
	if bool(e["feito"]):
		e["visto"] = true
	var meta := int(ev["meta"])
	var pr := progresso_evento()
	var sobra := ALT - ALT_BASE
	letreiro(tx(ev["nome"]).to_upper(), Vector2(LARG / 2, 150), 26, 420)
	escrever_caber(tx(ev["desc"]) % num_grande(meta), Vector2(LARG / 2, 186), 18, BRANCO, 420)
	var r := Rect2(40, 210, LARG - 80, 34)
	barra_cheia(r, float(pr) / meta, Color8(236, 176, 84), Color8(128, 74, 22))
	escrever("%s / %s" % [num_grande(pr), num_grande(meta)], r.get_center() + Vector2(0, -1), 16, BRANCO, true)
	var it := item_loja("skin_" + str(ev["skin"]))
	var base := Vector2(LARG / 2, 478 + sobra * 0.4)
	pedestal(base + Vector2(0, 12), 220)
	brilho_suave(base + Vector2(0, -90), 140, ev["cor"], 0.8)
	desenhar_arte_skin(str(ev["skin"]), base + Vector2(0, -10 - sin(tempo * 1.4) * 3), 190, true)
	escrever_caber(tx("Prêmio: %s") % tx(it["nome"]), Vector2(LARG / 2, base.y + 62), 19, OURO, 440, true, fonte_titulo)
	escrever(tx("+%d fragmentos (em dobro se já tiver a skin)") % PREMIO_EVENTO, Vector2(LARG / 2, base.y + 88), 14, Color8(206, 198, 216), false)
	if bool(e["feito"]):
		escrever("EVENTO CUMPRIDO!", Vector2(LARG / 2, base.y + 128), 22, VERDE, true, fonte_titulo)
	else:
		escrever(tx("Termina em %d dias") % dias_evento() if dias_evento() > 1 else tx("Termina hoje à meia-noite de domingo"), Vector2(LARG / 2, base.y + 128), 17, BRANCO, true)
	var prox: Dictionary = EVENTOS[(semana_idx() + 1) % EVENTOS.size()]
	escrever(tx("Semana que vem: %s") % tx(prox["nome"]), Vector2(LARG / 2, base.y + 160), 14, Color8(200, 170, 255), false)
	desenhar_abas()
	desenhar_popup()


# o Kravenox numa skin (ou apagado, se ainda não tem)
# 23/12: nas listas a arte de cada skin é uma miniatura, feita uma por quadro. As 22
# grandes de uma vez travavam a tela por um instante e ocupavam uns 30 MB.
var mini_skins := {}
var mini_quadro := -1


const MINI_SKIN := 300.0


# Onde desenhar a skin, com os pés em base e o corpo com a altura dada (a coroa e as asas passam disso)
func ret_da_skin(t: Texture2D, base: Vector2, alto: float) -> Rect2:
	var s := t.get_size() * alto / (600.0 if t.get_height() > 400 else MINI_SKIN)
	return Rect2(base - Vector2(s.x / 2, s.y), s)


# O rosto e os ombros, para retratos: o pedaço da arte de sempre (480 x 600), mesmo quando a skin é maior
func busto_da_skin(t: Texture2D, r := Rect2(0, 0, 480, 441)) -> Rect2:
	return Rect2((t.get_width() - 480.0) / 2.0 + r.position.x, maxf(0.0, t.get_height() - 600.0 + r.position.y), r.size.x, r.size.y)


func skin_mini(sk: String) -> Texture2D:
	if mini_skins.has(sk):
		return mini_skins[sk]
	var q := Engine.get_process_frames()
	if mini_quadro == q:
		t_parado = 0.0   # segue desenhando até todas chegarem
		return null
	mini_quadro = q
	var t: Texture2D = load("res://assets/skins/%s/kravenox.png" % sk)
	var img := t.get_image()
	if img.is_compressed():
		img.decompress()
	img.resize(roundi(img.get_width() * MINI_SKIN / 600.0), roundi(img.get_height() * MINI_SKIN / 600.0), Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps()
	mini_skins[sk] = ImageTexture.create_from_image(img)
	return mini_skins[sk]


func desenhar_arte_skin(sk: String, base: Vector2, alto: float, aceso: bool) -> void:
	var t: Texture2D = tex["kravenox"]
	if sk != "" and aceso:   # a skin que a pessoa não tem é só a sombra: não precisa da arte
		t = skin_mini(sk) if alto <= 132 else textura_skin(sk, "kravenox")
		if t == null:
			t = tex["kravenox"]
			draw_texture_rect(t, ret_da_skin(t, base, alto), false, Color(0.05, 0.03, 0.08, 0.9))
			return
	var r := ret_da_skin(t, base, alto)
	if aceso:
		draw_texture_rect(t, r, false)
	else:
		draw_texture_rect(t, r, false, Color(0.05, 0.03, 0.08, 0.9))
		escrever("?", r.get_center(), int(alto * 0.3), Color(1, 1, 1, 0.5), true, fonte_titulo)


# ------------------------------------------------------------ conquistas de skin
func dar_skin(sk: String) -> void:
	var cp: Dictionary = prog.get("compras", {})
	cp["skin_" + sk] = "conquista"
	prog["compras"] = cp
	prog["skin"] = sk
	skin_ganha = sk
	skin_ganha_t = 4.5
	som("chefe")


func checar_conquistas_skin() -> void:
	if robo:
		return
	var mudou := false
	if dano_evento >= 1.0:
		contar_total("dano_abismo", int(dano_evento))
		dano_evento -= float(int(dano_evento))
		mudou = true
	var conq := [["lenda", prog["feitos"].size() >= TOTAL_CAPITULOS],
		["pesadelo", prog.get("feitos_p", {}).size() >= TOTAL_CAPITULOS],
		["abissal", int(prog.get("abismo_dano", 0)) >= 5000000],
		["soberano", bool(prog.get("soberano", false))]]
	for c in conq:
		if c[1] and not prog.get("compras", {}).has("skin_" + c[0]):
			dar_skin(c[0])
			var it := item_loja("skin_" + c[0])
			skin_ganha_t = 0.0   # o aviso já mostra a skin
			avisar({"titulo": "SKIN NOVA!", "texto": tx("Você ganhou o %s: %s.") % [tx(it["nome"]), tx(it["desc"])], "item": it["id"]})
			mudou = true
	var e := estado_evento()
	var ev := evento_atual()
	if not bool(e["feito"]) and progresso_evento() >= int(ev["meta"]):
		e["feito"] = true
		contar_total("eventos")
		var it2 := item_loja("skin_" + str(ev["skin"]))
		var tinha: bool = prog.get("compras", {}).has(it2["id"])
		var frag := PREMIO_EVENTO * (2 if tinha else 1)
		prog["fragmentos"] = int(prog["fragmentos"]) + frag
		if not tinha:
			dar_skin(str(ev["skin"]))
		avisar({"titulo": "EVENTO CUMPRIDO!", "texto": "+%d fragmentos" % frag, "valor": frag, "extra": tx(ev["nome"])})
		if not tinha:
			skin_ganha_t = 0.0
			avisar({"titulo": "SKIN NOVA!", "texto": tx("Você ganhou o %s: %s.") % [tx(it2["nome"]), tx(it2["desc"])], "item": it2["id"]})
		mudou = true
	if mudou:
		salvar()


# ------------------------------------------------------------ coleção de skins
func lista_skins() -> Array:
	var l := [""]
	var temp := temporada_idx() + 1
	for it in LOJA_ITENS:
		if it["tipo"] == "skin" and (int(it.get("temp", 0)) <= temp or tem(it["id"])):
			l.append(it["skin"])
	return l


# rastro da cor da skin quando o Kravenox anda
func desenhar_rastro_skin(k: Vector2) -> void:
	var sk := skin_atual()
	if sk == "" or not k_andando:
		return
	var cor: Color = item_loja("skin_" + sk)["cor"]
	for j in 7:
		var f := fmod(tempo * 1.8 + j / 7.0, 1.0)
		var pos := k + Vector2(-k_dir * (8 + f * 40), 24 - f * 16 + sin(j * 1.7 + tempo * 3) * 4)
		draw_circle(pos, 4.0 * (1.0 - f) + 0.8, Color(cor, 0.75 * (1.0 - f)))


# ------------------------------------------------------------ perfil (online)
var perfil_aberto := {}


func meu_perfil() -> Dictionary:
	var skins := 0
	for sk in lista_skins():
		if sk != "" and tem("skin_" + sk):
			skins += 1
	return {"poder": poder(), "skin": skin_atual(), "titulo": str(prog.get("titulo", "")),
		"abismo": int(prog.get("abismo_dano", 0)), "capitulos": prog["feitos"].size(),
		"pesadelo": prog.get("feitos_p", {}).size(), "skins": skins}


func enviar_perfil() -> void:
	if conta() == "" or robo or not online_disponivel():
		return
	var pf := meu_perfil()
	var env: Dictionary = prog.get("perfil_env", {})
	if env.get("p", {}) == pf and absf(agora() - float(env.get("t", 0.0))) < 6 * 3600:
		return
	prog["perfil_env"] = {"p": pf, "t": agora()}
	var corpo := pf.duplicate()
	corpo["id"] = id_jogador()
	var r := await chamar_api("POST", "/perfil", corpo)
	if r.has("erro"):
		prog["perfil_env"] = {}


func abrir_perfil(nome: String) -> void:
	perfil_aberto = {"nome": nome, "carregando": true}
	var r := await chamar_api("GET", "/perfil?nome=%s" % nome.uri_encode())
	if str(perfil_aberto.get("nome", "")) != nome:
		return
	if r.has("erro"):
		perfil_aberto = {"nome": nome, "erro": "Sem internet." if r["erro"] == "sem internet" else str(r["erro"])}
	else:
		perfil_aberto = no_formato(r, FORMATO_PERFIL)
		if perfil_aberto["nome"] == "":
			perfil_aberto["nome"] = nome


func desenhar_perfil() -> void:
	if perfil_aberto.is_empty():
		return
	draw_rect(TELA, Color(0, 0, 0, 0.65))
	var r := Rect2(30, 170, LARG - 60, 430)
	var sk := str(perfil_aberto.get("skin", ""))
	var cor: Color = item_loja("skin_" + sk)["cor"] if sk != "" and item_loja("skin_" + sk).size() > 0 else VERMELHO
	caixa(r, Color8(20, 16, 28), 14, 2, cor, true, 10)
	escrever(str(perfil_aberto["nome"]).to_upper(), Vector2(LARG / 2, r.position.y + 38), 24, OURO, true, fonte_titulo)
	if perfil_aberto.get("carregando", false):
		escrever("Carregando…", r.get_center(), 18, BRANCO, true)
		return
	if perfil_aberto.has("erro"):
		texto_quebrado(str(perfil_aberto["erro"]), Vector2(r.position.x + 20, r.position.y + 90), r.size.x - 40, 16, Color8(255, 150, 140), 4, true)
		return
	var titulo := str(perfil_aberto.get("titulo", ""))
	if titulo != "":
		escrever(titulo, Vector2(LARG / 2, r.position.y + 64), 14, Color8(220, 170, 255), false)
	var base := Vector2(LARG / 2, r.position.y + 230)
	brilho_suave(base + Vector2(0, -70), 110, cor, 0.7)
	sombra_chao(base, 50)
	desenhar_arte_skin(sk if item_loja("skin_" + sk).size() > 0 else "", base, 140, true)
	var linhas := [["Poder", num_grande(int(perfil_aberto.get("poder", 0)))],
		["Recorde do Abismo", num_grande(int(perfil_aberto.get("abismo", 0))) + " " + tx("de dano")],
		["Capítulos", "%d / %d" % [int(perfil_aberto.get("capitulos", 0)), TOTAL_CAPITULOS]],
		["Pesadelo", "%d / %d" % [int(perfil_aberto.get("pesadelo", 0)), TOTAL_CAPITULOS]],
		["Skins", "%d / %d" % [int(perfil_aberto.get("skins", 0)), lista_skins().size() - 1]]]
	for i in linhas.size():
		var y := r.position.y + 270 + i * 28
		escrever_esq(tx(linhas[i][0]), Vector2(r.position.x + 24, y), 15, CINZA)
		var v: String = linhas[i][1]
		var wv := fonte.get_string_size(v, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		escrever_esq(v, Vector2(r.end.x - 24 - wv, y), 16, BRANCO)
	escrever("toque para fechar", Vector2(LARG / 2, r.end.y - 22), 13, CINZA, false)


# ------------------------------------------------------------ sugestões (online)
var sugestoes := {}


func enviar_sugestao() -> void:
	var t: String = await perguntar("Sua sugestão, ideia ou problema (o Rone vai ler):")
	t = t.strip_edges().substr(0, 500)
	if t == "":
		return
	popup = {"titulo": "SUGESTÃO", "texto": "Enviando…"}
	var r := await chamar_api("POST", "/sugestao", {"id": id_jogador(), "texto": t})
	if r.has("erro"):
		popup = {"titulo": "SUGESTÃO", "texto": "Sem internet: tente de novo depois." if r["erro"] == "sem internet" else str(r["erro"])}
	else:
		som("nivel")
		popup = {"titulo": "SUGESTÃO", "texto": "Recebida! Obrigado por ajudar a melhorar o jogo."}


func carregar_sugestoes() -> void:
	sugestoes = {"carregando": true}
	var r := await chamar_api("POST", "/sugestoes", {"id": id_jogador(), "token": str(prog.get("token", ""))})
	sugestoes = r if r.has("erro") else no_formato(r, FORMATO_SUGESTOES)


func desenhar_sugestoes() -> void:
	desenhar_fundo(0.7)
	cabecalho("SUGESTÕES")
	if sugestoes.get("carregando", false):
		escrever("Carregando…", Vector2(LARG / 2, 300), 18, BRANCO, true)
	elif sugestoes.has("erro"):
		texto_quebrado(str(sugestoes["erro"]), Vector2(40, 200), LARG - 80, 16, Color8(255, 150, 140), 4, true)
	else:
		var lista: Array = sugestoes.get("lista", [])
		if lista.is_empty():
			escrever("Nenhuma sugestão ainda.", Vector2(LARG / 2, 300), 16, BRANCO, true)
		var y := 120.0
		for s in lista:
			if y > ALT - 150:
				break
			var data := Time.get_datetime_string_from_unix_time(int(float(s.get("t", 0)) / 1000.0)).substr(0, 10)
			escrever_esq("%s · %s" % [str(s.get("nome", "")), data], Vector2(24, y + 16), 14, OURO, fonte_titulo)
			var h := texto_quebrado(str(s.get("texto", "")), Vector2(24, y + 24), LARG - 48, 14, BRANCO, 5)
			y += 34 + h
	desenhar_abas()


# ------------------------------------------------------------ "te passaram no ranking"
var ultrapassagem_vista := false


func verificar_ultrapassagem() -> void:
	if conta() == "" or robo or not online_disponivel():
		return
	for cat in ["poder", "abismo"]:
		var r := await chamar_api("GET", "/ranking?cat=%s&id=%s" % [cat, id_jogador()])
		if r.has("erro"):
			return
		r = no_formato(r, FORMATO_RANKING)
		var pos := int(r.get("minha_pos", 0))
		var rp: Dictionary = prog.get("rank_pos", {})
		var ant: Dictionary = rp.get(cat, {})
		var top: Array = r.get("top", [])
		if pos > 1 and str(ant.get("s", "")) == str(r.get("semana", "")) and int(ant.get("p", 0)) > 0 and pos > int(ant.get("p", 0)) and top.size() >= pos - 1 and popup.is_empty() and tela != "jogo":
			popup = {"titulo": "PASSARAM VOCÊ!", "texto": tx("%s passou você no ranking de %s. Agora você está em %dº. Bora recuperar?") % [str(top[pos - 2]["nome"]), tx(nome_cat(cat)), pos]}
		rp[cat] = {"s": str(r.get("semana", "")), "p": pos}
		prog["rank_pos"] = rp
	salvar()


# grava o save nos três lugares (um de cada vez: se cair no meio de um,
# os outros continuam inteiros)
func gravar_save(texto: String) -> void:
	for caminho in [ARQUIVO, ARQUIVO_COPIA]:
		var f := FileAccess.open(caminho, FileAccess.WRITE)
		if f:
			f.store_string(texto)
			f.close()   # fecha na hora: no navegador é aí que o arquivo vai para o armazenamento do aparelho
	if OS.has_feature("web"):
		JavaScriptBridge.eval("try{localStorage.setItem('kx_progresso',%s)}catch(e){}" % JSON.stringify(texto))


func apagar_saves() -> void:
	for caminho in [ARQUIVO, ARQUIVO_COPIA]:
		if FileAccess.file_exists(caminho):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(caminho))
	if OS.has_feature("web"):
		JavaScriptBridge.eval("try{localStorage.removeItem('kx_progresso')}catch(e){}")


# ------------------------------------------------------------ progresso salvo na conta (16/11)
# Com conta, o jogo guarda uma cópia do progresso no servidor (no máximo uma
# vez a cada 2 minutos e meio, e sempre que o app vai para segundo plano). Se o celular
# perder o save, ou em outro celular, ao entrar na conta o progresso volta.
# O servidor nunca troca um save grande por um bem menor (celular zerado).
var ultimo_up := 0.0
var subindo := false


func save_para_nuvem() -> Dictionary:
	var d := prog.duplicate(true)
	for k in ["token", "admin", "teste_compras"]:
		d.erase(k)
	return d


func subir_save(agora_mesmo := false, forcar := false) -> void:
	if robo or subindo or conta() == "" or str(prog.get("token", "")) == "" or not online_disponivel():
		return
	if not agora_mesmo and agora() - ultimo_up < 150.0:
		return
	subindo = true
	ultimo_up = agora()
	var d := save_para_nuvem()
	var r := await chamar_api("POST", "/save/guardar", {"id": id_jogador(), "token": str(prog["token"]),
		"save": JSON.stringify(d), "tamanho": tamanho_save(d), "forcar": forcar})
	subindo = false
	if r.get("menor", false):
		baixar_save(false)   # a conta tem bem mais progresso que este celular: traz de volta
	elif str(r.get("erro", "")) == "token":
		prog["token"] = ""   # conta antiga: pede para entrar de novo na próxima vez


func baixar_save(depois_de_entrar: bool) -> void:
	if robo or conta() == "" or str(prog.get("token", "")) == "":
		return
	var r := await chamar_api("POST", "/save/carregar", {"id": id_jogador(), "token": str(prog["token"])})
	if r.has("erro") or not (r.get("save", null) is String):
		return
	var d = JSON.parse_string(r["save"])
	if not (d is Dictionary):
		return
	# conferir ANTES de comparar: uma cópia estragada na nuvem parecia "maior", entrava no lugar da boa e o jogo voltava ao capítulo 1
	consertar_save(d)
	d["liberado"] = clampi(int(d.get("liberado", 1)), 1, TOTAL_CAPITULOS)
	if tamanho_save(d) <= tamanho_save(prog):
		return
	# o que foi comprado neste celular não se perde, e o progresso de antes fica guardado à parte
	var cp: Dictionary = d.get("compras", {})
	for k in prog.get("compras", {}):
		if not cp.has(k):
			cp[k] = prog["compras"][k]
	d["compras"] = cp
	var antes := FileAccess.open("user://antes-da-nuvem.json", FileAccess.WRITE)
	if antes:
		antes.store_string(JSON.stringify(prog))
		antes.close()
	for k in ["conta", "token", "id_jogador", "admin"]:
		if prog.has(k):
			d[k] = prog[k]
	gravar_save(JSON.stringify(d))
	carregar_progresso()
	cap_sel = 0
	som("nivel")
	if tela != "jogo":
		popup = {"titulo": "PROGRESSO RECUPERADO", "texto": tx("O progresso guardado na sua conta voltou: capítulo %d, %d fragmentos.") % [int(prog["liberado"]), int(prog["fragmentos"])]}


func aplicar_recuperacao(h: String) -> void:
	var r: Dictionary = RECUPERACOES[h]
	var lib := int(r["liberado"])
	prog["liberado"] = maxi(int(prog["liberado"]), lib)
	for c in range(1, lib):
		prog["feitos"][str(c)] = true
	for k in r["melhorias"]:
		prog["melhorias"][k] = maxi(nivel_melhoria(k), int(r["melhorias"][k]))
	var ob = prog.get("obras", {})
	if not (ob is Dictionary):
		ob = {}
	for k in r["obras"]:
		ob[k] = maxi(int(ob.get(k, 0)), int(r["obras"][k]))
	prog["obras"] = ob
	var cp: Dictionary = prog.get("compras", {})
	for sk in r["skins"]:
		if not cp.has("skin_" + sk):
			cp["skin_" + sk] = "recuperado"
	prog["compras"] = cp
	if str(prog.get("skin", "")) == "":
		prog["skin"] = r["skin"]
	if r.get("beta", false):
		prog["beta"] = "pronto"
		prog["beta_frag"] = true
		prog["beta_nome"] = r["nome"]
	var usados: Dictionary = prog.get("recuperacoes", {})
	if not usados.has(h.substr(0, 12)):
		usados[h.substr(0, 12)] = true
		prog["fragmentos"] = int(prog["fragmentos"]) + int(r["fragmentos"])
	prog["recuperacoes"] = usados
	cap_sel = 0
	salvar()
	subir_save(true, true)
	som("nivel")
	tremer(0.4, 200)
	popup = {"titulo": "PROGRESSO DE VOLTA!", "texto": tx("Bem-vindo de volta, %s! Capítulo %d liberado, skins devolvidas e +%d fragmentos.") % [str(r["nome"]), lib, int(r["fragmentos"])]}


# ============================================================ festa de fim de ano (22/12)
# De 20/12 a 6/1, todo ano: neve na tela inicial, gorro no Kravenox, presente do
# dia em dobro e uma skin para quem abrir o presente em 3 dias da festa.
const FESTA_DIAS := 3


func festa() -> bool:
	var d := Time.get_date_dict_from_system()
	return d["month"] == 12 and d["day"] >= 20 or d["month"] == 1 and d["day"] <= 6


func festa_ano() -> String:
	var d := Time.get_date_dict_from_system()
	return str(int(d["year"]) if d["month"] == 12 else int(d["year"]) - 1)


func dias_de_festa() -> int:
	var f = prog.get("festa", {})
	return int(f.get(festa_ano(), 0)) if f is Dictionary else 0


# Chamado quando o presente do dia é aberto.
func contar_festa() -> void:
	if not festa():
		return
	var f: Dictionary = prog.get("festa", {}) if prog.get("festa", {}) is Dictionary else {}
	f[festa_ano()] = dias_de_festa() + 1
	prog["festa"] = f
	var n := dias_de_festa()
	if tem("skin_natal"):
		popup["extra"] = "Festa de fim de ano: presente em dobro!"
	elif n >= FESTA_DIAS:
		dar_skin("natal")
		popup["extra"] = "Você ganhou a skin Kravenox Natalino!"
	else:
		popup["extra"] = tx("Presente em dobro! Skin de Natal: dia %d de %d") % [n, FESTA_DIAS]
	salvar()


func neve() -> void:
	for k in 46:
		var v := 0.035 + 0.05 * fmod(k * 0.618, 1.0)
		var f := fmod(tempo * v + k * 0.137, 1.0)
		var tam := 1.2 + 2.6 * fmod(k * 0.33, 1.0)
		var p := Vector2(TELA.position.x + TELA.size.x * fmod(k * 0.7548, 1.0) + sin(tempo * 0.7 + k * 2.1) * 18, lerpf(TELA.position.y - 8, ALT - 80, f))
		draw_circle(p, tam, Color(0.92, 0.96, 1.0, 0.25 + 0.5 * fmod(k * 0.41, 1.0)))


# O gorro na cabeça do Kravenox de frente (base = pé dele, alto = altura do desenho).
func gorro(base: Vector2, alto: float) -> void:
	var t := ui("gorro")
	var s := Vector2(alto * 0.46, alto * 0.46 * t.get_height() / t.get_width())
	girar(base + Vector2(alto * 0.02, -alto * 0.885), 0.06 + sin(tempo * 1.4) * 0.02)
	draw_texture_rect(t, Rect2(Vector2(-s.x * 0.5, -s.y * 0.80), s), false)
	soltar_giro()


# ============================================================ Passe do Cisma (17/11)
# Temporada de 30 dias com 20 níveis. Sobe de nível jogando: capítulos
# vencidos, chefes, monstros, missões, desafio do dia, modos, evento da semana
# e dano no Abismo (conta só o que for feito durante a temporada).
# Trilha grátis: fragmentos e uma skin no fim. Trilha paga: só visual e
# conforto (skins, auras, moldura, títulos, 4× e Vigília de 24 h na
# temporada). Nada de fragmentos ou força a mais: sem "pagar para ganhar".
# A compra ainda não está ligada (como na Loja do Apoiador); o modo de teste
# da loja libera a trilha paga para testar.
const PASSE_INICIO_DIA := 20774   # 17/11/2026, em dias desde 1/1/1970
const PASSE_DIAS := 30
const PASSE_NIVEIS := 20
const PASSE_XP_NIVEL := 300
const PASSE_PRECO := "R$ 14,90"
const PASSE_LENDARIO_PRECO := "R$ 24,90"   # o Passe, a skin lendária e o mascote (ou caminho) da temporada
const PASSE_XP := {"vitorias": 25.0, "chefes": 5.0, "mortes": 0.1, "missoes": 20.0, "desafios": 40.0,
	"modos": 15.0, "eventos": 200.0, "dano_abismo": 0.00005}
const TEMPORADAS := [
	{"nome": "Temporada 1 · O Despertar do Cisma",
		"gratis": {1: {"frag": 10}, 2: {"frag": 10}, 3: {"frag": 12}, 4: {"frag": 12}, 5: {"frag": 40},
			6: {"frag": 14}, 7: {"frag": 14}, 8: {"frag": 16}, 9: {"frag": 16}, 10: {"frag": 50},
			11: {"frag": 18}, 12: {"frag": 18}, 13: {"frag": 20}, 14: {"frag": 20}, 15: {"frag": 60},
			16: {"frag": 22}, 17: {"frag": 22}, 18: {"frag": 24}, 19: {"frag": 24}, 20: {"item": "skin_cisma"}},
		"pago": {1: {"conforto": true}, 3: {"item": "aura_cisma"}, 5: {"item": "skin_rubro"}, 8: {"item": "moldura_cisma"},
			10: {"titulo": "Desperto do Cisma (T1)"}, 12: {"item": "skin_obsidiana"}, 15: {"item": "aura_aurora"},
			18: {"titulo": "Lorde do Cisma (T1)"}, 20: {"item": "skin_aurora"}}},
	{"nome": "Temporada 2 · O Eco das Estrelas", "lendario": ["skin_espinhos", "mascote_mundinho"],
		"gratis": {1: {"frag": 10}, 2: {"frag": 10}, 3: {"frag": 12}, 4: {"frag": 12}, 5: {"frag": 40},
			6: {"frag": 14}, 7: {"frag": 14}, 8: {"frag": 16}, 9: {"frag": 16}, 10: {"frag": 50},
			11: {"frag": 18}, 12: {"frag": 18}, 13: {"frag": 20}, 14: {"frag": 20}, 15: {"frag": 60, "item": "mascote_estrela"},
			16: {"frag": 22}, 17: {"frag": 22}, 18: {"frag": 24}, 19: {"frag": 24}, 20: {"item": "skin_eclipse"}},
		"pago": {1: {"conforto": true}, 3: {"item": "aura_magma"}, 5: {"item": "skin_magma"}, 8: {"item": "moldura_estrelas"},
			10: {"titulo": "Viajante das Estrelas (T2)"}, 12: {"item": "skin_essencia"}, 15: {"item": "aura_estrelas"},
			18: {"titulo": "Eco do Infinito (T2)"}, 20: {"item": "skin_galaxia"}}},
	# começa em 16/1/2027
	{"nome": "Temporada 3 · A Biblioteca do Fim", "lendario": ["skin_ossos", "caminho_ossos"],
		"gratis": {1: {"frag": 10}, 2: {"frag": 10}, 3: {"frag": 12}, 4: {"frag": 12}, 5: {"frag": 40},
			6: {"frag": 14}, 7: {"frag": 14}, 8: {"frag": 16}, 9: {"frag": 16}, 10: {"frag": 50},
			11: {"frag": 18}, 12: {"frag": 18}, 13: {"frag": 20}, 14: {"frag": 20}, 15: {"frag": 60},
			16: {"frag": 22}, 17: {"frag": 22}, 18: {"frag": 24}, 19: {"frag": 24}, 20: {"item": "skin_pergaminho"}},
		"pago": {1: {"conforto": true}, 3: {"item": "aura_tinta"}, 5: {"item": "skin_tinta"}, 8: {"item": "moldura_vitral"},
			10: {"titulo": "Leitor do Fim (T3)"}, 12: {"item": "skin_runas"}, 14: {"item": "mascote_livrovazio"}, 15: {"item": "aura_runas"},
			18: {"titulo": "Guardião das Palavras (T3)"}, 20: {"item": "skin_vitral"}}},
	# começa em 15/2/2027. Os Reis do começo do Livro II, na pele do Kravenox, e o Thornox da Coroa de Ossos
	{"nome": "Temporada 4 · A Corte dos Reis", "lendario": ["skin_silencio", "caminho_estrelas"],
		"gratis": {1: {"frag": 10}, 2: {"frag": 10}, 3: {"frag": 12}, 4: {"frag": 12}, 5: {"frag": 40},
			6: {"frag": 14}, 7: {"frag": 14}, 8: {"frag": 16}, 9: {"frag": 16}, 10: {"frag": 50},
			11: {"frag": 18}, 12: {"frag": 18}, 13: {"frag": 20}, 14: {"frag": 20}, 15: {"frag": 60},
			16: {"frag": 22}, 17: {"frag": 22}, 18: {"frag": 24}, 19: {"frag": 24}, 20: {"item": "skin_marmore"}},
		"pago": {1: {"conforto": true}, 3: {"item": "aura_corte"}, 5: {"item": "skin_reiouro"}, 8: {"item": "moldura_corte"},
			10: {"titulo": "Nobre da Corte (T4)"}, 12: {"item": "skin_reibranco"}, 14: {"item": "traje_thornox_ossos"}, 17: {"item": "mascote_corvo"},
			18: {"titulo": "Herdeiro dos Reis (T4)"}, 20: {"item": "skin_reiasas"}}},
]
var rol_passe := 0.0


func dia_hoje() -> int:
	return int(floor((agora() + int(Time.get_time_zone_from_system().get("bias", 0)) * 60.0) / 86400.0))


func temporada_idx() -> int:
	return int(floor(float(dia_hoje() - PASSE_INICIO_DIA) / PASSE_DIAS))


func temporada_ativa() -> bool:
	return temporada_idx() >= 0


# As temporadas escritas, em ordem. Quando acabam (e a próxima ainda não foi
# feita), o passe continua só com a trilha grátis, para nunca ficar vazio.
func temporada_def() -> Dictionary:
	var t := temporada_idx()
	if t < TEMPORADAS.size():
		return TEMPORADAS[maxi(0, t)]
	var g := {}
	for n in range(1, PASSE_NIVEIS + 1):
		g[n] = {"frag": (40 + n) if n % 5 == 0 else 10 + n / 2}
	return {"nome": "Temporada %d · Entre Mundos" % (t + 1), "gratis": g, "pago": {}}


func temporada_tem_pago() -> bool:
	return mostra_pago() and not temporada_def()["pago"].is_empty()


func dias_temporada() -> int:
	return PASSE_DIAS - posmod(dia_hoje() - PASSE_INICIO_DIA, PASSE_DIAS)


func passe_pago() -> bool:
	if not temporada_ativa():
		return false
	var id := "passe_t%d" % (temporada_idx() + 1)
	return comprado(id)


func estado_passe() -> Dictionary:
	var e = prog.get("passe", {})
	if not (e is Dictionary) or int(e.get("t", -99)) != temporada_idx():
		var base := {}
		for k in PASSE_XP:
			base[k] = total_de(k)
		e = {"t": temporada_idx(), "base": base, "g": [], "p": []}
		prog["passe"] = e
	return e


func xp_passe() -> int:
	var e := estado_passe()
	var xp := 0.0
	for k in PASSE_XP:
		xp += maxf(0.0, float(total_de(k) - int(e["base"].get(k, 0)))) * PASSE_XP[k]
	return int(xp)


func nivel_passe() -> int:
	return mini(PASSE_NIVEIS, xp_passe() / PASSE_XP_NIVEL)


func premio_passe(trilha: String, n: int) -> Dictionary:
	if not temporada_ativa():
		return {}
	return temporada_def()[trilha].get(n, {})


func passe_pego(trilha: String, n: int) -> bool:
	return n in Array(estado_passe()["g" if trilha == "gratis" else "p"])


func passe_pode_pegar(trilha: String, n: int) -> bool:
	return temporada_ativa() and not premio_passe(trilha, n).is_empty() and n <= nivel_passe() \
		and not passe_pego(trilha, n) and (trilha == "gratis" or passe_pago())


func passe_tem_premio() -> bool:
	if not temporada_ativa():
		return false
	for n in range(1, nivel_passe() + 1):
		if passe_pode_pegar("gratis", n) or passe_pode_pegar("pago", n):
			return true
	return false


func texto_premio(pr: Dictionary) -> String:
	if pr.has("frag") and not pr.has("item"):
		return "+%d" % int(pr["frag"])
	if pr.has("item"):
		var it := item_loja(pr["item"])
		if pr.has("frag"):
			return "+%d · %s" % [int(pr["frag"]), tx(it["nome"])]
		if it["tipo"] != "skin":
			return tx(it["nome"])
		var curto := nome_curto(it)
		return curto + " skin" if idioma == "en" else "Skin " + curto
	if pr.has("titulo"):
		return tx(str(pr["titulo"])).get_slice(" (", 0)
	if pr.has("conforto"):
		return tx("Velocidade 4×")
	return ""


func pegar_passe(trilha: String, n: int) -> void:
	var pr := premio_passe(trilha, n)
	var e := estado_passe()
	e["g" if trilha == "gratis" else "p"].append(n)
	var texto := ""
	if pr.has("frag"):
		prog["fragmentos"] = int(prog["fragmentos"]) + int(pr["frag"])
		texto = tx("+%d fragmentos") % int(pr["frag"])
	if pr.has("item"):
		var it := item_loja(pr["item"])
		var cp: Dictionary = prog.get("compras", {})
		cp[it["id"]] = "passe"
		prog["compras"] = cp
		usar_item(it, true)
		if it["tipo"] == "skin":
			skin_ganha = it["skin"]
			skin_ganha_t = 4.5
		texto = (texto + ". " if texto != "" else "") + tx("%s: %s.") % [tx(it["nome"]), tx(it["desc"])]
	elif pr.has("titulo"):
		prog["titulo"] = str(pr["titulo"])
		texto = tx("Novo título: %s") % str(pr["titulo"])
	elif pr.has("conforto"):
		texto = tx("Velocidade 4× liberada até o fim da temporada.")
	prog["perfil_env"] = {}
	salvar()
	som("nivel")
	if not (pr.has("item") and item_loja(pr["item"])["tipo"] == "skin"):
		popup = {"titulo": tx("PASSE · NÍVEL %d") % n, "texto": texto, "ic": "trofeu" if pr.has("titulo") else ("tempo2" if pr.has("conforto") else "passe")}
		if pr.has("item"):
			popup["item"] = pr["item"]
		elif pr.has("frag"):
			popup["valor"] = int(pr["frag"])


func rol_passe_max() -> float:
	return maxf(0.0, PASSE_NIVEIS * 70.0 - (ALT - 96 - 312))


func ret_passe(trilha: String, n: int) -> Rect2:
	var y := 312 + (n - 1) * 70.0 - rol_passe
	if not temporada_tem_pago():
		return Rect2(84, y, LARG - 100, 62) if trilha == "gratis" else Rect2(-900, y, 1, 1)
	return Rect2(16, y, 196, 62) if trilha == "gratis" else Rect2(LARG - 212, y, 196, 62)


func desenhar_premio_passe(r: Rect2, pr: Dictionary, trilha: String, n: int) -> void:
	var pego := passe_pego(trilha, n)
	var pode := passe_pode_pegar(trilha, n)
	var travado := trilha == "pago" and not passe_pago()
	var cor := OURO if trilha == "pago" else Color8(170, 200, 255)
	if pr.is_empty():
		return   # nível sem prêmio nesta trilha: nada de caixa vazia
	caixa(r, Color8(44, 32, 18) if pode else Color(0.06, 0.05, 0.08, 0.93), 10, 2 if pode else 1, cor if pode else Color(cor, 0.35), true, 4)
	var c := r.position + Vector2(36, r.size.y / 2)
	if pr.has("frag") and not pr.has("item"):
		icone_ui("fragmento", c, 34, Color.WHITE if n <= nivel_passe() else Color(0.6, 0.55, 0.62))
	elif pr.has("item"):
		arte_do_item(item_loja(pr["item"]), c, 54)
	elif pr.has("titulo"):
		icone_ui("coroa", c, 36)
	elif pr.has("conforto"):
		icone_ui("tempo2", c, 34)
	var a := 0.45 if (travado or (n > nivel_passe() and not pego)) else 1.0
	var tp := tx(texto_premio(pr))
	var tam_p := 14
	while tam_p > 11 and fonte.get_string_size(tp, HORIZONTAL_ALIGNMENT_LEFT, -1, tam_p).x > r.size.x - 74:
		tam_p -= 1
	escrever_esq(encurtar(tp, fonte, tam_p, r.size.x - 74), r.position + Vector2(66, 28), tam_p, Color(BRANCO, a))
	var estado_txt := tx("pego") if pego else (tx("Pegar!") if pode else (tx("trilha paga") if travado else tx("nível %d") % n))
	escrever_esq(estado_txt, r.position + Vector2(66, 48), 12, VERDE if pego else (OURO if pode else CINZA))
	if travado and not pego:
		icone_ui("cadeado", r.end - Vector2(17, 18), 18, Color(0.75, 0.73, 0.8))


func desenhar_passe() -> void:
	desenhar_fundo(0.7)
	rol_passe = clampf(rol_passe, 0.0, rol_passe_max())
	if not temporada_ativa():
		cabecalho("PASSE DO CISMA")
		escrever("A próxima temporada chega em breve!", Vector2(LARG / 2, 300), 18, BRANCO, true)
		desenhar_abas()
		desenhar_popup()
		return
	var tp := temporada_def()
	var nv := nivel_passe()
	var xp := xp_passe()
	var tem_pago := temporada_tem_pago()
	# lista (desenhada antes do topo, que fica por cima ao rolar)
	for n in range(1, PASSE_NIVEIS + 1):
		var rg := ret_passe("gratis", n)
		if rg.end.y < 300 or rg.position.y > ALT - 90:
			continue
		var cn := Vector2(LARG / 2 if tem_pago else 46.0, rg.get_center().y)
		var feito := n <= nv
		if n < PASSE_NIVEIS:
			draw_line(cn, cn + Vector2(0, 70), OURO if n < nv else Color8(60, 52, 72), 4)
		medalha(cn, 44, "medalha_atual" if feito else "medalha_trancado")
		escrever(str(n), cn, 16, Color8(70, 34, 10) if feito else Color8(190, 180, 200), not feito, fonte_titulo)
		desenhar_premio_passe(rg, premio_passe("gratis", n), "gratis", n)
		if tem_pago:
			desenhar_premio_passe(ret_passe("pago", n), premio_passe("pago", n), "pago", n)
	draw_rect(Rect2(0, TELA.position.y, LARG, 304 - TELA.position.y), Color8(14, 9, 20))
	draw_texture_rect(ui("borda_topo"), Rect2(0, 301, LARG, 8), false)
	seta_de_mais()
	cabecalho("PASSE DO CISMA", tx(tp["nome"]) + "  ·  " + tx("termina em %d dias") % dias_temporada())
	var fr := 1.0 if nv >= PASSE_NIVEIS else float(xp % PASSE_XP_NIVEL) / PASSE_XP_NIVEL
	icone_ui("passe", Vector2(56, 156), 62)
	letreiro(tx("NÍVEL %d") % nv if nv < PASSE_NIVEIS else tx("NÍVEL MÁXIMO!"), Vector2(270, 138), 24, 320)
	var r := Rect2(100, 156, LARG - 124, 30)
	barra_cheia(r, fr, Color8(255, 214, 120), Color8(150, 90, 30))
	escrever("%d / %d XP" % [xp % PASSE_XP_NIVEL if nv < PASSE_NIVEIS else PASSE_XP_NIVEL, PASSE_XP_NIVEL], r.get_center() + Vector2(0, -1), 14, BRANCO, true)
	escrever_caber("XP: capítulos, chefes, missões, desafio, modos, evento e Abismo", Vector2(LARG / 2, 206), 13, Color8(206, 198, 216), LARG - 30, false)
	var bp := Rect2(40, 226, LARG - 80, 46)
	if not temporada_tem_pago():
		escrever_caber("Esta temporada é toda grátis.", bp.get_center(), 17, OURO, 380)
	elif passe_pago():
		placa9("cartao_ouro", bp, 17)
		escrever("TRILHA PAGA LIBERADA", bp.get_center(), 16, OURO, true, fonte_titulo)
	else:
		for k in 2:
			var rp := ret_comprar_passe(k == 1)
			placa9("botao_roxo" if k == 1 else "botao_ouro", rp, 14)
			icone_ui("coroa" if k == 1 else "passe", rp.position + Vector2(28, rp.size.y / 2), 36)
			var preco_k := preco_de(id_do_passe(k == 1), PASSE_LENDARIO_PRECO if k == 1 else PASSE_PRECO) if compras_ligadas() else tx("Em breve")
			escrever_caber("Passe Lendário" if k == 1 else "Trilha paga", Vector2(rp.position.x + 122, rp.position.y + 17), 15, BRANCO, rp.size.x - 62)
			escrever_caber(preco_k, Vector2(rp.position.x + 122, rp.position.y + 37), 16, Color8(255, 236, 170), rp.size.x - 62, true, fonte_titulo)
	if tem_pago:
		escrever_esq(tx("GRÁTIS"), Vector2(20, 296), 13, Color8(170, 200, 255), fonte_titulo)
		var wp := fonte_titulo.get_string_size(tx("PAGA"), HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		escrever_esq(tx("PAGA"), Vector2(LARG - 20 - wp, 296), 13, OURO, fonte_titulo)
	desenhar_abas()
	desenhar_popup()


func ret_comprar_passe(lendario: bool) -> Rect2:
	return Rect2(LARG / 2 + 5 if lendario else 14.0, 222, LARG / 2 - 19, 54)


# O que vem em cada um, antes de pagar
func conhecer_passe(lendario: bool) -> void:
	var l := []
	var skins := 0
	for n in temporada_def()["pago"]:
		if item_loja(str(temporada_def()["pago"][n].get("item", ""))).get("tipo", "") == "skin":
			skins += 1
	if lendario:
		var ex: Array = temporada_def().get("lendario", []).map(func(id): return tx(item_loja(id)["nome"]))
		l.append(["coroa", tx("%s já na hora, para sempre.") % (" + ".join(PackedStringArray(ex))), tx("SÓ NO LENDÁRIO")])
	l.append(["colecao", tx("%d skins e mais: auras, moldura, títulos e outros enfeites, um a cada poucos níveis. Avulsas, só três meses depois da temporada.") % skins, tx("A TRILHA PAGA")])
	l.append(["tempo2", tx("Liberada até o fim da temporada. Tudo o que você pegar no Passe é seu para sempre."), tx("VELOCIDADE 4×")])
	l.append(["certo", tx("Fragmentos e melhorias ficam na trilha grátis, iguais para todo mundo."), tx("NÃO DÁ VANTAGEM")])
	popup = {"titulo": "PASSE LENDÁRIO" if lendario else "PASSE DO CISMA", "texto": "", "lista": l}
	if compras_ligadas():
		popup["acao"] = [preco_de(id_do_passe(lendario), PASSE_LENDARIO_PRECO if lendario else PASSE_PRECO), "passe_l" if lendario else "passe"]


func clique_passe(p: Vector2) -> void:
	if not temporada_ativa():
		return
	for k in 2:
		if ret_comprar_passe(k == 1).has_point(p) and temporada_tem_pago() and not passe_pago():
			conhecer_passe(k == 1)
			return
	if p.y < 304 or p.y > ALT - 90:
		return
	for n in range(1, PASSE_NIVEIS + 1):
		for trilha in ["gratis", "pago"]:
			if ret_passe(trilha, n).has_point(p):
				var pr := premio_passe(trilha, n)
				if pr.is_empty():
					return
				if passe_pode_pegar(trilha, n):
					pegar_passe(trilha, n)
				elif trilha == "pago" and not passe_pago():
					popup = {"titulo": "TRILHA PAGA", "texto": tx("Este prêmio é da trilha paga: %s") % texto_premio(pr)}
					if pr.has("item"):
						popup["item"] = pr["item"]
				elif n > nivel_passe():
					popup = {"titulo": tx("NÍVEL %d") % n, "texto": tx("Chegue ao nível %d do passe para pegar: %s") % [n, texto_premio(pr)], "ic": "passe"}
					if pr.has("item"):
						popup["item"] = pr["item"]
				return


# ------------------------------------------------------------ pronto para as lojas (20/11)
# Enquanto a compra não estiver ligada (App Store / Google Play / Pix), os
# preços aparecem como "Em breve": a Apple recusa app que mostra preço de algo
# que não dá para comprar. Quando ligar, troque para true.
const COMPRAS_LIGADAS := false


# A trilha paga do Passe: no site aparece como "Em breve"; no app das lojas só
# aparece quando a compra estiver ligada.
var pago_visivel: bool = COMPRAS_LIGADAS or OS.has_feature("web") or OS.has_feature("editor")


func mostra_pago() -> bool:
	return pago_visivel or teste_da_loja()


# A Apple e o Google exigem que quem cria conta consiga excluí-la pelo app.
func excluir_conta() -> void:
	if str(prog.get("token", "")) == "":
		popup = {"titulo": "EXCLUIR CONTA", "texto": "Entre de novo na conta (toque em Conta, acima) e depois toque em Excluir conta."}
		return
	popup = {"titulo": "EXCLUIR CONTA", "texto": "Excluindo…"}
	if str(prog.get("ordem", "")) != "":   # o nome também sai da lista da Ordem
		await chamar_api("POST", "/ordem/%s/sair" % prog["ordem"], {"id": id_jogador()})
		prog.erase("ordem")
	var r := await chamar_api("POST", "/conta/excluir", {"id": id_jogador(), "token": str(prog["token"])})
	if r.has("erro"):
		popup = {"titulo": "EXCLUIR CONTA", "texto": "Sem internet: tente de novo depois." if r["erro"] == "sem internet" else str(r["erro"])}
		return
	for k in ["conta", "token", "admin", "perfil_env", "poder_env", "rank_pos"]:
		prog.erase(k)
	prog["nome_duelo"] = ""
	prog["id_jogador"] = ""   # um número novo na próxima vez que usar o online
	salvar()
	popup = {"titulo": "CONTA EXCLUÍDA", "texto": "Sua conta foi apagada do servidor. O progresso deste celular continua aqui."}


# ------------------------------------------------------------ caixas de texto (23/11)
# Uma janela só para tudo que precisa do teclado. No site ela é da página (assim o
# teclado do celular abre e a senha pode ser guardada); no app é desenhada pelo jogo.
signal formulario_respondido(r: Dictionary)
var janela_aberta := false
var cb_janela = null


func perguntar(texto: String, inicial := "", cola := false) -> String:
	var r := await formulario("", texto, [{"rotulo": "", "senha": false, "inicial": inicial, "cola": cola}],
		[{"id": "cancelar", "texto": "Cancelar"}, {"id": "ok", "texto": "OK", "cheio": true}])
	return str(r["valores"][0]) if r["acao"] == "ok" and not r["valores"].is_empty() else ""


# Pergunta com dois botões; devolve true se a pessoa confirmar. (Antes era "toque de
# novo para confirmar", e muita gente nem percebia.)
func confirmar(titulo: String, texto: String, sim: String) -> bool:
	var r := await formulario(titulo, texto, [], [{"id": "nao", "texto": "Cancelar"}, {"id": "sim", "texto": sim, "perigo": true}])
	return str(r["acao"]) == "sim"


# ------------------------------------------------------------ instalar como aplicativo (só no site, 23/12)
# No Android o Chrome instala com um toque e o progresso é o mesmo. No iPhone é pelo
# botão Compartilhar, e o ícone novo começa do zero (o Safari guarda separado): por
# isso ali a janela fala da conta antes.
var instala := ""   # "" (não dá, ou já é aplicativo), "sim" (Chrome) ou "iphone"; visto ao abrir Ajustes ou o início


func ver_instalar() -> void:
	instala = str(JavaScriptBridge.eval("window.kxComoInstalar ? window.kxComoInstalar() : ''", true)) if OS.has_feature("web") else ""


func instalar_jogo() -> void:
	if instala == "sim":
		var r := await formulario("Instalar no celular", "", [], [{"id": "instalar", "texto": "Instalar", "cheio": true, "instalar": true}, {"id": "nao", "texto": "Agora não", "linha": true}],
			["Tela cheia, sem a barra do navegador.", "Abre pelo ícone, como um aplicativo.", "O seu progresso continua igual."])
		if r["acao"] == "instalou":
			popup = {"titulo": "INSTALADO", "texto": "Pronto! Agora é só abrir pelo ícone do Kravenox."}
		ver_instalar()
		return
	var passos := ["Toque em Compartilhar, o quadrado com a seta. Se não aparecer, está nos três pontinhos.", "Escolha Adicionar à Tela de Início.", "Abra pelo ícone novo: tela cheia, como um aplicativo."]
	if conta() != "":
		await formulario("Instalar no celular", tx("No ícone novo, toque em Já tenho conta e entre com %s para continuar de onde parou.") % conta(), [], [{"id": "ok", "texto": "Certo", "cheio": true}], passos, true)
	elif estreia():
		await formulario("Instalar no celular", "", [], [{"id": "ok", "texto": "Certo", "cheio": true}], passos, true)
	else:
		var r2 := await formulario("Instalar no celular", "O ícone novo começa do zero. Crie uma conta antes, para levar o seu progresso.", [], [{"id": "ok", "texto": "Certo"}, {"id": "conta", "texto": "Criar conta", "cheio": true}], passos, true)
		if r2["acao"] == "conta":
			abrir_conta()


# Uma vez só, e longe do pedido de conta: depois do capítulo 4, para quem não perde nada ao instalar.
func talvez_sugerir_instalar() -> void:
	if robo or tela != "inicio" or not popup.is_empty() or janela_aberta or prog.get("instalar_visto", false) or prog["feitos"].size() < 4:
		return
	ver_instalar()
	if instala == "sim" or instala == "iphone" and conta() != "":
		prog["instalar_visto"] = true
		salvar()
		instalar_jogo()


func _resposta_janela(args: Array) -> void:
	var d = JSON.parse_string(str(args[0]))
	if d is Dictionary and d.get("valores", null) is Array:
		formulario_respondido.emit({"acao": str(d.get("acao", "")), "valores": d["valores"]})


func estilo_caixa(fundo: Color, borda: Color, raio := 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = fundo
	sb.border_color = borda
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(raio)
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func tem_formulario() -> bool:
	return get_children().any(func(n): return n is CanvasLayer and not n.is_queued_for_deletion())


# Uma moldura do kit desenhada dentro de um controle (as janelas de texto do app).
func placa_no(no: Control, nome: String, m: float, r: Rect2, mod := Color.WHITE) -> void:
	var t := ui(nome)
	var e := 1.0 / 3.0
	no.draw_set_transform(r.position, 0.0, Vector2(e, e))
	RenderingServer.canvas_item_add_nine_patch(no.get_canvas_item(), Rect2(Vector2.ZERO, r.size / e), Rect2(Vector2.ZERO, t.get_size()), t.get_rid(),
		Vector2(m, m) * 3.0, Vector2(m, m) * 3.0, RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, mod)
	no.draw_set_transform(Vector2.ZERO)


func rotulo_janela(t: String, tam: int, cor: Color, larg := 0.0) -> Label:
	var l := Label.new()
	l.text = tx(t)
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	if larg > 0.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(larg, 0)
	return l


func botao_janela(bt: Dictionary, ao_tocar: Callable) -> Button:
	var b := Button.new()
	var cheio := bool(bt.get("cheio", false))
	var discreto := bool(bt.get("linha", false))
	var perigo := bool(bt.get("perigo", false))
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 40 if discreto else 52)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for e in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
		b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	b.set_meta("texto", tx(str(bt["texto"])))
	b.draw.connect(func() -> void:
		var ap := b.get_draw_mode() in [BaseButton.DRAW_PRESSED, BaseButton.DRAW_HOVER_PRESSED]
		var rb := Rect2(Vector2.ZERO, b.size)
		if not discreto:
			placa_no(b, "botao_vermelho" if perigo else ("botao_ouro" if cheio else "botao_escuro"), 14, rb.grow(-1.5) if ap else rb, Color(0.8, 0.8, 0.8) if ap else Color.WHITE)
		var t := str(b.get_meta("texto"))
		var tam := 19 if not discreto else 17
		while tam > 11 and fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > b.size.x - 16:
			tam -= 1
		var p := Vector2((b.size.x - fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x) / 2, b.size.y / 2 + tam * 0.36)
		if not discreto:
			b.draw_string_outline(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 6, TINTA)
		b.draw_string(fonte, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, BRANCO if cheio or perigo else (Color8(200, 190, 215) if discreto else OURO)))
	b.pressed.connect(func() -> void:
		if bool(bt.get("copiar", false)):
			b.set_meta("texto", tx(str(bt["copiado"])))
			b.queue_redraw()
		ao_tocar.call(str(bt["id"])))
	return b


# Monta a janela: título, vantagens, campos, nota e botões. Devolve {acao, valores}.
func formulario(titulo: String, nota: String, campos: Array, botoes: Array, itens := [], passos := false) -> Dictionary:
	if janela_aberta:
		return {"acao": "cancelar", "valores": []}
	janela_aberta = true
	var r: Dictionary
	if OS.has_feature("web"):
		if cb_janela == null:
			cb_janela = JavaScriptBridge.create_callback(_resposta_janela)
			JavaScriptBridge.eval(JS_JANELA, true)
		var em_cima := titulo == "" or campos.is_empty()
		var d := {"titulo": tx(titulo), "texto": tx(nota) if em_cima else "", "nota": "" if em_cima else tx(nota),
			"itens": itens.map(func(t): return tx(t)), "passos": passos, "campos": [], "botoes": []}
		for cp in campos:
			var c2: Dictionary = cp.duplicate()
			c2["rotulo"] = tx(str(cp.get("rotulo", "")))
			d["campos"].append(c2)
		for bt in botoes:
			var b2: Dictionary = bt.duplicate()
			b2["texto"] = tx(str(bt["texto"]))
			b2["copiado"] = tx(str(bt.get("copiado", "")))
			d["botoes"].append(b2)
		JavaScriptBridge.get_interface("window").kxJanela(JSON.stringify(d), cb_janela)
		r = await formulario_respondido
		janela_aberta = false
		return r
	var camada := montar_janela(titulo, nota, campos, botoes, itens, passos)
	r = await formulario_respondido
	DisplayServer.virtual_keyboard_hide()
	camada.queue_free()
	janela_aberta = false
	return r


func montar_janela(titulo: String, nota: String, campos: Array, botoes: Array, itens: Array, passos := false) -> CanvasLayer:
	var camada := CanvasLayer.new()
	camada.layer = 50
	camada.name = "Formulario"
	camada.offset = pos_tela
	camada.scale = scale
	add_child(camada)
	var tema := Theme.new()
	tema.default_font = fonte
	tema.default_font_size = 18
	var fundo_j := ColorRect.new()
	fundo_j.color = Color(0.02, 0.01, 0.04, 0.78)
	fundo_j.position = TELA.position
	fundo_j.size = TELA.size
	fundo_j.mouse_filter = Control.MOUSE_FILTER_STOP
	camada.add_child(fundo_j)
	var larg := LARG - 48.0
	var dentro := larg - 48.0
	var painel := PanelContainer.new()
	painel.theme = tema
	var margem := StyleBoxEmpty.new()
	margem.content_margin_left = 24
	margem.content_margin_right = 24
	margem.content_margin_top = 40 if titulo != "" else 26
	margem.content_margin_bottom = 18
	painel.add_theme_stylebox_override("panel", margem)
	painel.position = Vector2(24, 130)
	painel.custom_minimum_size = Vector2(larg, 0)
	painel.draw.connect(func() -> void:
		placa_no(painel, "painel", 24, Rect2(Vector2.ZERO, painel.size))
		if titulo != "":
			var ft := Rect2(painel.size.x / 2 - 180, -22, 360, 48)
			placa_no(painel, "fita", 18, ft)
			var t := tx(titulo)
			var tam := 21
			while tam > 12 and fonte_titulo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > 300:
				tam -= 1
			var p := Vector2((painel.size.x - fonte_titulo.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x) / 2, 2 + tam * 0.36)
			painel.draw_string_outline(fonte_titulo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 6, TINTA)
			painel.draw_string(fonte_titulo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color8(255, 226, 160)))
	camada.add_child(painel)
	if campos.is_empty():   # sem teclado, a janela fica no meio da tela
		painel.resized.connect(func() -> void: painel.position.y = (ALT - painel.size.y) / 2)
	var caixa_v := VBoxContainer.new()
	caixa_v.add_theme_constant_override("separation", 18 if campos.is_empty() else 9)
	painel.add_child(caixa_v)
	for t in itens:
		var lh := HBoxContainer.new()
		lh.add_theme_constant_override("separation", 10)
		if passos:
			var num := rotulo_janela(str(caixa_v.get_child_count() + 1), 19, OURO)
			num.add_theme_font_override("font", fonte_titulo)
			num.custom_minimum_size = Vector2(24, 24)
			num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			num.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			lh.add_child(num)
		else:
			var ic := TextureRect.new()
			ic.texture = ui("ic_certo")
			ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			ic.custom_minimum_size = Vector2(24, 24)
			ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			lh.add_child(ic)
		lh.add_child(rotulo_janela(t, 16, Color8(238, 230, 220), dentro - 34))
		caixa_v.add_child(lh)
	if (titulo == "" or campos.is_empty()) and nota != "":
		caixa_v.add_child(rotulo_janela(nota, 18, BRANCO, dentro))
		nota = ""
	var entradas := []
	for cp in campos:
		if str(cp.get("rotulo", "")) != "":
			caixa_v.add_child(rotulo_janela(str(cp["rotulo"]), 16, Color8(217, 199, 160)))
		var le := LineEdit.new()
		le.secret = bool(cp.get("senha", false))
		le.text = str(cp.get("inicial", ""))
		le.editable = not bool(cp.get("longo", false))
		le.max_length = int(cp.get("max", 0))
		le.custom_minimum_size = Vector2(0, 48)
		le.add_theme_font_size_override("font_size", 20)
		le.add_theme_stylebox_override("normal", estilo_caixa(Color8(14, 10, 20), Color8(140, 110, 60), 8))
		le.add_theme_stylebox_override("read_only", estilo_caixa(Color8(14, 10, 20), Color8(140, 110, 60), 8))
		le.add_theme_stylebox_override("focus", estilo_caixa(Color(0, 0, 0, 0), Color8(255, 224, 160), 8))
		le.add_theme_color_override("font_color", BRANCO)
		le.add_theme_color_override("font_uneditable_color", CINZA)
		le.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_PASSWORD if le.secret else LineEdit.KEYBOARD_TYPE_DEFAULT
		entradas.append(le)
		if bool(cp.get("cola", false)):
			# 23/12: no app não existe o "Colar" do sistema dentro do jogo; este botão traz o que foi copiado
			var lc := HBoxContainer.new()
			lc.add_theme_constant_override("separation", 8)
			le.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			lc.add_child(le)
			var bc := botao_janela({"id": "colar", "texto": "Colar"}, func(_id) -> void: le.text = DisplayServer.clipboard_get().strip_edges())
			bc.size_flags_horizontal = Control.SIZE_FILL
			bc.custom_minimum_size = Vector2(96, 48)
			lc.add_child(bc)
			caixa_v.add_child(lc)
		else:
			caixa_v.add_child(le)
	if nota != "":
		caixa_v.add_child(rotulo_janela(nota, 15, Color8(200, 190, 215), dentro))
	var resposta := func(acao: String) -> void:
		if acao == "copiar":
			DisplayServer.clipboard_set(entradas[0].text)
			return
		formulario_respondido.emit({"acao": acao, "valores": entradas.map(func(x): return x.text)})
	var linha := HBoxContainer.new()
	linha.add_theme_constant_override("separation", 10)
	caixa_v.add_child(linha)
	var principal := str(botoes[-1]["id"])
	for bt in botoes:
		(caixa_v if bool(bt.get("linha", false)) else linha).add_child(botao_janela(bt, resposta))
		if bool(bt.get("cheio", false)):
			principal = str(bt["id"])
	if not entradas.is_empty() and entradas[0].editable:
		for k in entradas.size():
			var campo: LineEdit = entradas[k]
			campo.text_submitted.connect(func(_t) -> void:
				if k < entradas.size() - 1:
					entradas[k + 1].grab_focus()
				elif entradas.size() == 1:
					resposta.call(principal)
				else:
					campo.release_focus()
					DisplayServer.virtual_keyboard_hide())
		if itens.is_empty():
			entradas[0].grab_focus.call_deferred()   # com as vantagens na tela, o teclado espera o toque
	return camada


# ------------------------------------------------------------ fundos dos mundos (6/12)
# Imagens em assets/fundos/mundo-NN.jpg (originais em pedidos-de-arte/originais).
# Aparecem na batalha e na tela inicial; mundo sem imagem usa a Cratera.
var tex_fundos := {}


func textura_fundo() -> Texture2D:
	return fundo_do_mundo(mapa_da_tela())


func fundo_do_mundo(w: int) -> Texture2D:
	if w <= 1:
		return fundo
	if not tex_fundos.has(w):
		# 22/12: guarda só os 2 últimos mundos (cada pintura ocupa uns 6 MB na
		# memória de vídeo; guardando todos, o Safari do iPhone reiniciava o jogo)
		while tex_fundos.size() >= 2:
			tex_fundos.erase(tex_fundos.keys()[0])
		var cam := "res://assets/fundos/mundo-%02d.jpg" % w
		tex_fundos[w] = load(cam) if ResourceLoader.exists(cam) else fundo
	return tex_fundos[w]


# De qual capítulo é o cenário da tela que está aberta.
func cap_do_fundo() -> int:
	match tela:
		"jogo":
			return capitulo
		"abertura":
			return 1
		"especial":
			return int(FUNDO_DO_MODO.get(str(esp.get("id", "")), 0)) * CAPS_POR_MUNDO + 1
	return cap_atual()


const FUNDO_DO_MODO := {"horda": 7, "duelo": 7, "cacada": 1, "refugio": 0, "colosso": 0}   # mundo - 1


# ============================================================ os irmãos (24/12)
# Pedido do Rone: "tente aproveitar essas imagens pro seu jogo também, quem sabe criar um módulo sobre
# esses personagens, um bônus pra quem conquista algo, ou mapas novos"; e "pode juntar os jogos, quem
# manda é o livro". Cada irmão se junta depois do capítulo em que se junta no livro, anda atrás do
# Kravenox na luta, usa um poder, fala frases do livro e muda de forma dez vezes, sempre por conquista
# (nada disto é vendido). E cada um tem um mapa só dele.
# As figuras saem dos modelos 3D de kravenox-jogar/kit-kravenox/herois (ferramentas/figuras_irmaos.py).
const IRMAOS := [
	{"id": "thornox", "nome": "Thornox", "cap": 6, "w": 22, "cor": Color8(255, 196, 70), "u": 11.6, "espera": 9.0,
		"poder": "Lança de Luz", "ic": "raio", "desc": "A cada 9 segundos, uma lança de luz atinge o monstro mais forte.",
		"mapa": "A Primeira Cidade", "musica": "auren", "chefe": "devorador", "caminho": "muralha", "fauna": ["sentinela", "sentinela", "soldado", "verme", "esfera"],
		"regra": "Só elites atacam a cidade, e o Devorador vem duas vezes.", "aura": "aura_sol",
		"formas": ["Guardião da Luz", "Thornox Coroado", "Luz Renascida", "Thornox Eterno", "Coroa do Sol", "Aurora", "Guarda das Pedras", "Asas da Aurora", "Muralha de Luz", "Sol da Primeira Cidade"],
		"txt": ["O irmão mais velho. Passou séculos esperando o Kravenox acordar.", "A tiara voltou, e a runa da testa acendeu.", "A luz que ele guardava começa a vazar.", "Nem o tempo nem o Cisma o derrubaram.",
			"A coroa escolheu quem protege, não quem manda.", "Atrás dele, o amanhecer.", "As pedras da ponte agora andam com ele.", "Os espinhos viraram asas.", "Enquanto ele estiver de pé, a cidade fica de pé.", "O sol que a Primeira Cidade nunca esqueceu."],
		"ganho10": "A Lança de Luz alcança todos os monstros",
		"falas": {"inicio": ["Eu vou pela frente.", "Então eu vou com você.", "Nós enfrentaremos juntos."], "chefe": ["Não tente vencê-lo sozinho.", "Ele chegou.", "Isso é uma armadilha."],
			"perigo": ["Segure em mim!", "Você não precisa enfrentar isso sozinho."], "vitoria": ["Você está ficando melhor!", "Convencido.", "Essa foi boa."], "salva": "Não vou deixar você sozinho."}},
	{"id": "lyra", "nome": "Lyra", "cap": 10, "w": 20, "cor": Color8(120, 210, 255), "u": 10.6, "espera": 10.0,
		"poder": "Barreira de Memórias", "ic": "escudo", "desc": "A cada 10 segundos, as lembranças viram escudo em volta do Kravenox.",
		"mapa": "A Árvore Branca", "musica": "memoria", "chefe": "coisa", "caminho": "árvore", "fauna": ["raiz", "raiz", "eco", "esfera", "larva"],
		"regra": "Vem uma multidão de monstros fracos, e cada volta no caminho cura.", "aura": "aura_fonte",
		"formas": ["Guardiã da Memória", "Voz da Fonte", "Barreira de Memórias", "Memória Viva", "Eco da Vida", "Memória Coletiva", "Mil Memórias", "Asas da Fonte", "Coro da Fonte", "A Primeira Memória"],
		"txt": ["A filha esquecida, presa em raízes negras dentro da Fonte.", "A Fonte fala, e ela responde.", "As raízes que a prendiam agora a defendem.", "Ela lembra do que os irmãos esqueceram.",
			"Cada lembrança se espalha como um anel na água.", "As páginas de um povo inteiro flutuam com ela.", "Mil vidas, mil luzes, nenhuma apagada.", "As raízes viraram asas.", "Todas as vozes da Fonte cantam juntas.", "A Árvore Branca guarda tudo o que foi vivido."],
		"ganho10": "A barreira também devolve um pouco de vida",
		"falas": {"inicio": ["Juntos.", "Você ainda corre muito rápido.", "Eu também não confio em você."], "chefe": ["Ele está acordando.", "Eles não param!", "Isso não é um ser."],
			"perigo": ["Você também não está bem.", "Não consigo segurar por muito tempo!"], "vitoria": ["Conseguimos.", "Eu sabia.", "Conviver com vocês tem efeitos colaterais."], "salva": "Eu não vou deixar você."}},
	{"id": "seraphyne", "nome": "Seraphyne", "cap": 18, "w": 21, "cor": Color8(186, 120, 255), "u": 11.2, "espera": 11.0,
		"poder": "Mãos do Vazio", "ic": "abismo", "desc": "A cada 11 segundos, o Vazio puxa e atordoa os monstros que estão juntos.",
		"mapa": "O Eclipse", "musica": "seraphyne", "chefe": "reivazio", "caminho": "eclipse", "fauna": ["eco", "eco", "fragmento", "sentinela", "servo"],
		"regra": "O eclipse apaga dois poderes de cada vez, mas os monstros deixam mais essência.", "aura": "aura_eclipse",
		"formas": ["Mãos do Vazio", "Espelho do Vazio", "Fronteira", "Seraphyne do Ciclo", "Correntes do Vazio", "Silêncio", "Mil Reflexos", "Asas de Cristal", "Fome do Vazio", "A Última Filha"],
		"txt": ["A mulher de armadura negra, com uma pequena escuridão na palma.", "O Vazio devolve o olhar de quem olha para ele.", "Ninguém atravessa o limite que ela põe.", "Três lâminas, uma para cada irmão.",
			"O que ela prende não se solta.", "Não é uma explosão: é um silêncio.", "Em cada caco, o inimigo vê a si mesmo.", "Asas feitas do que o Vazio não quis.", "A fome do Vazio agora obedece a ela.", "Criada para tomar o lugar dos irmãos, escolheu ser irmã."],
		"ganho10": "As Mãos do Vazio alcançam todos os monstros",
		"falas": {"inicio": ["Agora começa a parte difícil.", "Vocês são completamente insanos.", "Eu não gosto de água."], "chefe": ["Temos um problema maior.", "Estamos sendo seguidos.", "Você está despertando rápido demais."],
			"perigo": ["Ainda não.", "Você ainda acha que pode escolher seus inimigos?"], "vitoria": ["Talvez. Mas não hoje.", "Finalmente uma boa escolha.", "Vocês fizeram uma bagunça."], "salva": "Não dessa vez."}},
	{"id": "erya", "nome": "Erya", "cap": 50, "w": 23, "cor": Color8(96, 236, 166), "u": 11.8, "espera": 12.0,
		"poder": "Mil Possibilidades", "ic": "dado", "desc": "A cada 12 segundos, o próximo poder do caminho dispara duas vezes.",
		"mapa": "As Mil Portas", "musica": "escolha", "chefe": "caos", "caminho": "marca", "fauna": ["fragmento", "fragmento", "esfera", "servo", "eco"],
		"regra": "Os monstros saem de quatro portas em volta do caminho, mas cada bênção que você escolhe vale por duas.", "aura": "aura_marca",
		"formas": ["Quinta Marca", "Escolha Livre", "E se Fosse Você?", "Erya Renascida", "Consequência", "Outro Caminho", "Mil Possibilidades", "Asas do Talvez", "Página em Branco", "A Escolha que Faltava"],
		"txt": ["A criança de olhos brancos que esperava debaixo da cidade.", "O livro se abre, e as frases aparecem sozinhas.", "Quatro marcas em volta. No centro delas, a quinta.", "Nem tudo o que nasce precisa ser destruído.",
			"Toda escolha deixa um caminho para trás.", "Quando uma porta se fecha, ela já abriu a outra.", "Em cada porta, um Kravenox que escolheu diferente.", "Asas feitas das páginas que ninguém escreveu.", "Uma página nova, em branco, sem nenhuma frase.", "A árvore que ninguém plantou, com todas as portas abertas."],
		"ganho10": "Os dois próximos poderes disparam em dobro",
		"falas": {"inicio": ["Você demorou.", "Eu estava esperando.", "Eu lembro."], "chefe": ["A consequência.", "Eles encontraram vocês.", "Eu disse que eram cinco."],
			"perigo": ["Então não escolham!", "Isso não deveria ser possível."], "vitoria": ["É esse o ponto.", "Escolher não vencer.", "Eu também."], "salva": "Algumas coisas precisam ser protegidas."}},
	{"id": "mae", "nome": "Mãe", "cheio": "A Mãe", "com": "a Mãe", "cap": 55, "w": 24, "cor": Color8(255, 178, 152), "u": 11.2, "espera": 12.0,
		"poder": "Voltem, os Dois", "ic": "espada", "desc": "A cada 12 segundos, corta tudo em volta e devolve um pouco de vida.",
		"mapa": "O Entre", "musica": "despedida", "chefe": "primeiro", "caminho": "corrente", "fauna": ["sentinela", "larva", "servo", "verme", "soldado"],
		"regra": "Quem morre no Entre volta uma vez, mais fraco, e deixa essência de novo.", "aura": "aura_manha",
		"formas": ["Lâmina de Auren", "Guardiã do Entre", "Correntes Brancas", "Mãe do Recomeço", "Promessa", "De Pé", "Estilhaços de Auren", "Asas de Mãe", "Por Meus Filhos", "A Primeira Mãe"],
		"txt": ["Olhos cansados, um sorriso triste e a lâmina antiga na mão.", "Passou milênios presa no Entre. Agora ela o guarda.", "As correntes que a prendiam ficaram brancas.", "Livre, ela recomeça ao lado dos filhos.",
			"Uma promessa: voltem, os dois.", "Quando todos caíram, só ela permaneceu de pé.", "Cada estilhaço da lâmina ainda corta.", "Asas que abraçam mais do que voam.", "Na mão estendida, uma luz para cada filho.", "A primeira consciência que a Essência criou."],
		"ganho10": "A lâmina alcança todos os monstros",
		"falas": {"inicio": ["Venha.", "Você ficou muito parecido com seu pai.", "Você precisa lembrar."], "chefe": ["Ele chegou.", "Eles querem você."],
			"perigo": ["Não tenha medo de quem você é.", "Você precisa lembrar."], "vitoria": ["Finalmente.", "Para casa.", "Você cresceu."], "salva": "Ainda não."}},
]
# Quanto os mapas pegam leve com quem acabou de chegar (a força cheia vem uns 18 capítulos depois).
const FOLGA_MAPA := {"thornox": 0.42, "lyra": 0.80, "seraphyne": 0.85, "erya": 1.12, "mae": 1.0}
# O que falta para cada forma nova (da 2 à 10): m = vencer o mapa, v = capítulos vencidos com ele, p = vezes que
# o poder foi usado, c = chefes derrotados, s = capítulos no Pesadelo.
const PASSOS_IRMAO := [["m", 1], ["v", 3], ["p", 100], ["c", 10], ["v", 12], ["p", 500], ["c", 30], ["s", 8], ["v", 50]]
const GANHO_FORMA := {3: "Quem fere o Kravenox leva 15% de volta", 6: "Uma vez por partida, segura o golpe que ia derrubar o Kravenox", 8: "O poder volta 20% mais rápido"}
var irmao_mapa := ""       # de quem é o mapa desta partida
var irmao_sel := ""        # quem está aberto na tela dos irmãos
var irmao_janela := false
var irmao_ver := 0         # forma que está sendo olhada (1 a 10); 0 = a atual
var irmao_p := Vector2.ZERO
var irmao_t := 0.0         # tempo até o próximo poder
var irmao_luz := 0.0       # brilho de quando usa o poder
var irmao_salvou := false
var irmao_premio := ""     # a aura que saiu na primeira vitória do mapa
var irmao_avisou := false  # já falou que a vida está baixa nesta fase
var irmao_txt := ""
var irmao_txt_t := 0.0
var irmao_dir := 1
var eclipse_t := 0.0
var dobra_n := 0            # quantos dos próximos poderes disparam em dobro (Erya)
var dobra_forca := 1.0
var dobra_fila := []        # [quadro, quanto falta] dos disparos repetidos
var repete_forca := 1.0
var trocas_caos := []       # os pares de quadros que o Caos trocou nesta onda
var porta_t := [0.0, 0.0, 0.0, 0.0]   # brilho de cada porta das Mil Portas quando sai alguém
var tex_irmaos := {}
var ret_irmaos: Dictionary = {}


func irmao_def(id: String) -> Dictionary:
	for h in IRMAOS:
		if h["id"] == id:
			return h
	return {}


func irmao_livre(h: Dictionary) -> bool:
	return not h.is_empty() and int(prog["liberado"]) > int(h["cap"])


# Quem está com o Kravenox agora ({} = ninguém).
func irmao_atual() -> Dictionary:
	var h := irmao_def(str(prog.get("irmao", "")))
	return h if irmao_livre(h) else {}


func conta_irmao(id: String, chave: String) -> int:
	var d = prog.get("irmaos", {}).get(id, {})
	var v = d.get(chave, 0) if d is Dictionary else 0
	return int(v) if v is float or v is int else 0


func forma_irmao(id: String) -> int:
	return clampi(conta_irmao(id, "f"), 1, 10)


# Quanto já fez e quanto falta para a forma n (2 a 10).
func passo_irmao(id: String, n: int) -> Vector2i:
	var p: Array = PASSOS_IRMAO[n - 2]
	return Vector2i(mini(conta_irmao(id, p[0]), int(p[1])), int(p[1]))


func texto_passo(h: Dictionary, n: int) -> String:
	var p: Array = PASSOS_IRMAO[n - 2]
	match p[0]:
		"m":
			return tx("Vença o mapa: %s") % tx(h["mapa"])
		"p":
			return tx("Use o poder %d vezes") % int(p[1])
		"c":
			return tx("Derrote %d chefes com %s") % [int(p[1]), tx(h.get("com", h["nome"]))]
		"s":
			return tx("Vença %d capítulos no Pesadelo com %s") % [int(p[1]), tx(h.get("com", h["nome"]))]
	return tx("Vença %d capítulos com %s") % [int(p[1]), tx(h.get("com", h["nome"]))]


# Soma uma conquista para um irmão e vê se ele muda de forma.
func soma_irmao(id: String, chave: String, n := 1) -> void:
	if robo or id == "":
		return
	var todos: Dictionary = prog.get("irmaos", {})
	var d = todos.get(id, {})
	if not d is Dictionary:
		d = {}
	d[chave] = conta_irmao(id, chave) + n
	todos[id] = d
	prog["irmaos"] = todos
	var f := forma_irmao(id)
	while f < 10 and passo_irmao(id, f + 1).x >= passo_irmao(id, f + 1).y:
		f += 1
		d["f"] = f
		var fila_a: Array = prog.get("irmaos_aviso", [])
		fila_a.append([id, f])
		prog["irmaos_aviso"] = fila_a
		if tela == "jogo":
			aviso(tx("%s mudou de forma: %s!") % [tx(irmao_def(id).get("cheio", irmao_def(id)["nome"])), tx(irmao_def(id)["formas"][f - 1])], 3.5)
			som("nivel")


# Quem acabou de se juntar ao grupo já vai junto, se ainda não houver ninguém.
func irmaos_que_chegaram(antes: int) -> void:
	if robo:
		return
	for h in IRMAOS:
		if antes <= int(h["cap"]) and int(prog["liberado"]) > int(h["cap"]):
			if irmao_atual().is_empty():
				prog["irmao"] = h["id"]
			var fila_a: Array = prog.get("irmaos_aviso", [])
			fila_a.append([h["id"], 1])
			prog["irmaos_aviso"] = fila_a


# Quem já estava longe quando os irmãos entraram no jogo ganha todos de uma vez. As janelas
# deles esperam a pessoa abrir a tela dos irmãos, para não empilhar avisos na inicial.
func preparar_irmaos() -> void:
	if robo:
		return
	if prog.get("irmaos_ini", false) == true:
		# 24/12 (b): a Erya e a Mãe entraram depois; quem já passou dos capítulos delas as recebe agora
		if prog.get("irmaos_ini2", false) != true:
			prog["irmaos_ini2"] = true
			for h in IRMAOS:
				if h["id"] in ["erya", "mae"] and irmao_livre(h):
					var fila_a: Array = prog.get("irmaos_aviso", [])
					fila_a.append([h["id"], 1, true])
					prog["irmaos_aviso"] = fila_a
		return
	prog["irmaos_ini"] = true
	prog["irmaos_ini2"] = true
	if int(prog["liberado"]) > int(IRMAOS[0]["cap"]):
		irmaos_que_chegaram(0)
		for a in prog.get("irmaos_aviso", []):
			if a is Array:
				a.append(true)
		var vistas: Dictionary = prog.get("novidades", {})
		vistas["irmaos"] = true
		prog["novidades"] = vistas


# Na tela inicial e na dos irmãos: mostra quem chegou ou mudou de forma, um por vez.
func mostrar_aviso_irmao(na_inicial := false) -> void:
	if robo or not popup.is_empty():
		return
	var fila_a: Array = prog.get("irmaos_aviso", [])
	if fila_a.is_empty() or (na_inicial and fila_a[0] is Array and fila_a[0].size() > 2):
		return
	var a = fila_a.pop_front()
	prog["irmaos_aviso"] = fila_a
	salvar()
	if not a is Array or a.size() < 2:
		return
	var h := irmao_def(str(a[0]))
	if h.is_empty():
		return
	var n := clampi(int(a[1]), 1, 10)
	popup = {"titulo": tx("%s SE JUNTOU A VOCÊ!") % tx(h.get("cheio", h["nome"])).to_upper() if n == 1 else tx("%s MUDOU DE FORMA!") % tx(h.get("cheio", h["nome"])).to_upper(),
		"texto": h["txt"][n - 1], "irmao": h["id"], "forma_i": n}
	som("nivel")


# ---- figuras
func tex_irmao(id: String, n: int, pequena := false) -> Texture2D:
	var nome := "%s-%d%s" % [id, n - 1, "-p" if pequena else ""]
	var t: Texture2D = tex_irmaos.get(nome, null)
	if t == null:
		# as miniaturas ficam (as 50 somam uns 8 MB); das grandes, só as 7 usadas por último. Sai sempre a que está
		# parada há mais tempo: soltar uma que está na tela deixa um quadrado branco no lugar
		if not pequena:
			var grandes := tex_irmaos.keys().filter(func(k): return not k.ends_with("-p"))
			while grandes.size() >= 7:
				tex_irmaos.erase(grandes.pop_front())
		t = load("res://assets/irmaos/%s.png" % nome)
	else:
		tex_irmaos.erase(nome)   # volta para o fim da fila
	tex_irmaos[nome] = t
	return t


# 24/12: a tela Família usa 16 imagens de uma vez, e carregar todas ao abrir dava um tranco de uns 100 ms. Agora elas
# entram uma por vez enquanto o jogador está nos menus: os rostos das abas, as dez da vez, as outras e, na própria
# tela, a figura grande de cada aba.
var familia_pronta := ""
func adiantar_familia() -> void:
	if not tela in ["inicio", "irmaos"] or familia_pronta == tela or t_tela < 0.7 or Engine.get_process_frames() % 3 != 0 or not irmao_livre(IRMAOS[0]):
		return
	var ids := IRMAOS.map(func(x): return x["id"])
	var ordem := ids.map(func(id): return [id, forma_irmao(id), true])
	var primeiro: String = irmao_aberto()["id"]
	ids.erase(primeiro)
	for id in [primeiro] + ids:
		for n in range(1, 11):
			ordem.append([id, n, true])
	if tela == "irmaos":
		for id in [primeiro] + ids:
			ordem.append([id, forma_irmao(id), false])
	for p in ordem:
		if not tex_irmaos.has("%s-%d%s" % [p[0], p[1] - 1, "-p" if p[2] else ""]):
			tex_irmao(p[0], p[1], p[2])
			return
	familia_pronta = tela


# x, y, largura e altura em centésimos de unidade da escultura, com os pés em (0, 0); o corpo tem uns 590.
func medida_irmao(id: String, n: int) -> Rect2:
	if ret_irmaos.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://dados/irmaos.json"))
		ret_irmaos = d if d is Dictionary else {}
	var v: Array = ret_irmaos.get(id, [])
	return Rect2(v[n - 1][0], v[n - 1][1], v[n - 1][2], v[n - 1][3]) if v.size() >= n else Rect2(-200, -590, 400, 600)


# u = pontos da tela por unidade da escultura
func figura_irmao(id: String, n: int, base: Vector2, u: float, mod := Color.WHITE, vira := false, pequena := false, giro := 0.0) -> void:
	var m := medida_irmao(id, n)
	var r := Rect2(m.position * u / 100.0, m.size * u / 100.0)
	if vira or giro != 0.0:
		girar(base, giro, Vector2(-1 if vira else 1, 1))
		draw_texture_rect(tex_irmao(id, n, pequena), r, false, mod)
		soltar_giro()
	else:
		draw_texture_rect(tex_irmao(id, n, pequena), Rect2(base + r.position, r.size), false, mod)


# ---- na luta
# 24/12: o Rone achou o andar do irmão estranho, "sai muito da trilha", e perguntou se ele não podia "fazer um outro
# caminho". Antes um elástico puxava a figura para o lado do Kravenox, e ela deslizava por fora dos quadros. Agora ele
# pisa na trilha como o Kravenox, mas do outro lado da volta: cada um cuida de um lado, e um não tampa o outro.
var irmao_rota := 0.0       # em que ponto da trilha ele está
var irmao_desvio := 0.0     # quantos quadros à frente do Kravenox
var irmao_no_anel := false  # já chegou ao quadro dele
var irmao_ritmo := 0.0      # 0 parado, 1 andando
var irmao_quadro := 0.0     # em que quadro da corrida ele está (0 a 8)


# O outro lado da trilha: a distância em quadros que deixa os dois mais longe um do outro na volta inteira. Em caminho que
# cruza, a meia volta exata poria os dois no mesmo quadro.
func outro_lado() -> float:
	var n := ROTA.size()
	var melhor := n / 2.0
	var nota := -1.0
	for d in range(ceili(n * 0.25), floori(n * 0.75) + 1):
		var perto := 1e9
		for p in n:
			perto = minf(perto, centro_quadro(ROTA[p]).distance_to(centro_quadro(ROTA[(p + d) % n])))
		var v := perto - absf(d - n / 2.0) * 0.5
		if v > nota:
			nota = v
			melhor = d
	return melhor


func comecar_irmao() -> void:
	irmao_p = k_vis + Vector2(-46, 6)
	irmao_dir = 1
	irmao_desvio = outro_lado()
	irmao_no_anel = false
	irmao_ritmo = 0.0
	irmao_t = 5.0
	irmao_luz = 0.0
	irmao_salvou = false
	irmao_avisou = false
	irmao_txt_t = 0.0
	eclipse_t = 9.0
	dobra_n = 0
	dobra_fila = []
	trocas_caos = []
	fala_irmao("inicio")


func fala_irmao(quando: String) -> void:
	var h := irmao_atual()
	if h.is_empty() or robo:
		return
	var f = h["falas"].get(quando, "")
	irmao_txt = str(f) if f is String else str(f.pick_random())
	irmao_txt_t = 2.8


func mover_irmao(dt: float) -> void:
	irmao_txt_t = maxf(0.0, irmao_txt_t - dt)
	irmao_luz = maxf(0.0, irmao_luz - dt)
	if irmao_atual().is_empty():
		return
	var n := float(ROTA.size())
	var antes := irmao_p
	if estado == "onda" and irmao_no_anel:
		if k_no_anel:
			# no mesmo passo do Kravenox; aperta ou segura um pouco para voltar ao outro lado quando ele corre ou pula
			var falta := fposmod(k_pos + irmao_desvio - irmao_rota + n / 2.0, n) - n / 2.0
			irmao_rota = fposmod(irmao_rota + k_vel * clampf(1.0 + falta * 0.4, 0.45, 2.0) * dt, n)
			irmao_p = ponto_da_rota(irmao_rota)
	else:
		# a pé, como o Kravenox: do meio para o quadro dele quando a onda começa, e de volta para o meio quando acaba
		if estado != "onda":
			irmao_no_anel = false
			irmao_rota = fposmod(floorf(k_pos) + irmao_desvio, n)
		var alvo := ponto_da_rota(irmao_rota) if estado == "onda" else CENTRO + Vector2(-46, -12)
		var d := alvo - irmao_p
		var passo_px := k_vel * PASSO_GRADE * dt * clampf(d.length() / 45.0, 0.35, 1.0)
		if d.length() <= passo_px:
			irmao_p = alvo
			irmao_no_anel = estado == "onda"
		else:
			irmao_p += d.normalized() * passo_px
	var foi := irmao_p - antes
	irmao_ritmo = move_toward(irmao_ritmo, 1.0 if foi.length() > 0.02 else 0.0, dt * 5.0)
	# as pernas andam pelo tanto que o corpo andou: o pé não escorrega, em qualquer velocidade
	var h := irmao_atual()
	var tira: Array = tira_da_familia(h["id"], forma_irmao(h["id"]))[1]
	if tira.size() >= 5 and foi.length() > 0.0:
		irmao_quadro = fmod(irmao_quadro + minf(foi.length(), 30.0) / maxf(0.5, tira[4] * float(h["u"]) / 100.0), 8.0)
	if absf(foi.x) > 0.02 and absf(foi.x) > absf(foi.y) * 0.4:
		irmao_dir = 1 if foi.x > 0 else -1
	elif estado != "onda" and irmao_ritmo <= 0.0:
		irmao_dir = 1


func atualizar_irmao(dt: float) -> void:
	if tipo_partida == "irmaos":
		regra_do_mapa(dt)
	repetir_poderes(dt)
	var h := irmao_atual()
	if h.is_empty():
		return
	if hp < hp_max * 0.3 and not irmao_avisou and hp > 0:
		irmao_avisou = true
		fala_irmao("perigo")
	if monstros.is_empty():
		return
	irmao_t -= dt
	if irmao_t <= 0:
		irmao_t = float(h["espera"]) * (0.8 if forma_irmao(h["id"]) >= 8 else 1.0)
		poder_irmao(h)


func poder_irmao(h: Dictionary) -> void:
	var f := forma_irmao(h["id"])
	var k := 1.0 + 0.06 * (f - 1)
	var mao := irmao_p + Vector2(0, -34)
	var forte := k * (1.0 + 0.1 * nivel_melhoria("forca")) * bonus_maestria()
	match h["id"]:
		"thornox":
			var alvo = null
			for m in monstros:
				if m["hp"] > 0 and m["pos"].x > -20 and m["pos"].x < LARG + 20 and m["pos"].y > 70 and (alvo == null or m["hp"] > alvo["hp"]):
					alvo = m
			if alvo == null:
				irmao_t = 0.6
				return
			var dano := (24.0 + 3.4 * capitulo) * forte
			for m in monstros.duplicate():
				if m == alvo or (f >= 10 and m["hp"] > 0):
					efeitos.append({"t": "lanca", "a": mao, "b": m["pos"], "vida": 0.42, "max": 0.42, "cor": h["cor"]})
					ferir(m, dano if m == alvo else dano * 0.4, false)
		"lyra":
			elo_irmao(h)
			var g := hp_max * 0.030 * k
			escudo = maxf(escudo, minf(escudo + g, hp_max * 0.16))
			if f >= 10:
				hp = minf(hp_max, hp + hp_max * 0.01)
			for j in 2:
				efeitos.append({"t": "anel", "p": k_vis, "r0": 14, "r1": 52 + j * 18, "vida": 0.55 + j * 0.15, "max": 0.55 + j * 0.15, "cor": h["cor"]})
			texto_voa(k_vis + Vector2(0, -62), "+%d" % int(g), h["cor"], 16)
		"seraphyne":
			# o ponto com mais monstros em volta
			var raio := 600.0 if f >= 10 else 118.0
			var meio: Vector2 = Vector2.ZERO
			var mais := 0
			for m in monstros:
				if m["hp"] <= 0 or m["pos"].x < 0 or m["pos"].x > LARG or m["pos"].y < 90:
					continue
				var n := 0
				for o in monstros:
					if o["hp"] > 0 and o["pos"].distance_to(m["pos"]) < raio:
						n += 1
				if n > mais:
					mais = n
					meio = m["pos"]
			if mais == 0:
				irmao_t = 0.6
				return
			efeitos.append({"t": "vazio", "p": meio, "r": minf(raio, 150.0), "vida": 0.8, "max": 0.8, "cor": h["cor"]})
			for m in monstros.duplicate():
				if m["hp"] > 0 and m["pos"].distance_to(meio) < raio:
					if not m["chefe"]:
						m["pos"] = m["pos"].lerp(meio, 0.35)
					m["tonto"] = maxf(m["tonto"], 0.35 if m["chefe"] else 1.1)
					ferir(m, (11.0 + 1.6 * capitulo) * forte, false)
		"erya":
			elo_irmao(h)
			dobra_n = 2 if f >= 10 else 1
			dobra_forca = k
			efeitos.append({"t": "quinta", "p": k_vis, "vida": 0.85, "max": 0.85, "cor": h["cor"]})
		"mae":
			var raio := 600.0 if f >= 10 else 128.0
			var perto := monstros.filter(func(m): return m["hp"] > 0 and m["pos"].distance_to(k_vis) < raio)
			if perto.is_empty():
				irmao_t = 0.5
				return
			elo_irmao(h)
			efeitos.append({"t": "giro", "p": k_vis, "r": minf(raio, 170.0), "vida": 0.5, "max": 0.5, "cor": h["cor"]})
			for m in perto:
				if not m["chefe"]:
					m["pos"] += (m["pos"] - k_vis).normalized() * 14.0
				ferir(m, (12.0 + 1.8 * capitulo) * forte, false)
			if hp < hp_max:
				var cura := hp_max * 0.022 * k
				hp = minf(hp_max, hp + cura)
				texto_voa(k_vis + Vector2(0, -62), "+%d" % int(cura), h["cor"], 16)
	irmao_luz = 0.7
	som({"lyra": "fonte", "erya": "fonte", "mae": "corte"}.get(h["id"], "raio"))
	soma_irmao(h["id"], "p")


func elo_irmao(h: Dictionary) -> void:
	efeitos.append({"t": "elo", "a": irmao_p + Vector2(0, -34), "vida": 0.55, "max": 0.55, "cor": h["cor"]})


# A Erya: o poder em que o Kravenox pisou dispara de novo logo depois, na outra possibilidade.
func dobrar_poder(i: int) -> void:
	if dobra_n <= 0 or quadros[i] == null or apagados.has(i) or quadros[i]["id"] in ["passo", "corrida"]:
		return
	dobra_n -= 1
	dobra_fila.append([i, 0.18])


func repetir_poderes(dt: float) -> void:
	if dobra_fila.is_empty():
		return
	for d in dobra_fila:
		d[1] -= dt
		if d[1] <= 0 and quadros[d[0]] != null:
			repete_forca = dobra_forca
			ativar(d[0], true)
			repete_forca = 1.0
			texto_voa(centro_quadro(d[0]) + Vector2(0, -20), "2x", Color8(150, 255, 200), 20)
	dobra_fila = dobra_fila.filter(func(d): return d[1] > 0)


# O Caos troca dois poderes de lugar; no fim da onda, cada um volta para o seu.
func trocar_quadros(a: int, b: int) -> void:
	var q = quadros[a]
	quadros[a] = quadros[b]
	quadros[b] = q
	brilho[a] = 0.5
	brilho[b] = 0.5
	efeitos.append({"t": "troca", "a": centro_quadro(a), "b": centro_quadro(b), "vida": 0.8, "max": 0.8})
	for i in [a, b]:
		texto_voa(centro_quadro(i), "trocou", Color8(255, 210, 150), 14)


func desfazer_caos() -> void:
	if trocas_caos.is_empty():
		return
	trocas_caos.reverse()
	for t in trocas_caos:
		var q = quadros[t[0]]
		quadros[t[0]] = quadros[t[1]]
		quadros[t[1]] = q
		anel(centro_quadro(t[0]), 10, 46, 0.4, Color8(255, 210, 150))
		anel(centro_quadro(t[1]), 10, 46, 0.4, Color8(255, 210, 150))
	trocas_caos = []


func no_mapa(id: String) -> bool:
	return tipo_partida == "irmaos" and irmao_mapa == id


# As Mil Portas: uma porta em cada canto vazio do caminho em cruz.
func lugar_da_porta(i: int) -> Vector2:
	return Vector2(OX + (0.5 if i % 2 == 0 else 4.5) * PASSO_GRADE + TAM / 2, OY + (0.0 if i < 2 else 4.0) * PASSO_GRADE + TAM / 2)


func sair_da_porta() -> Vector2:
	var i := randi() % 4
	porta_t[i] = 1.0
	return lugar_da_porta(i) + Vector2(randf_range(-10, 10), 8)


func desenhar_portas() -> void:
	if tela != "jogo" or not no_mapa("erya"):
		return
	var t: Texture2D = tex_irmaos_porta()
	var a := PASSO_GRADE * 1.42
	var s := Vector2(a * t.get_width() / t.get_height(), a)
	for i in 4:
		porta_t[i] = maxf(0.0, porta_t[i] - get_process_delta_time() * 1.6)
		var c := lugar_da_porta(i) + Vector2(0, TAM * 0.52)
		sombra_chao(c, s.x * 0.36, 0.6)
		brilho_suave(c - Vector2(0, a * 0.46), a * 0.62, Color8(255, 214, 130), 0.55 + 0.12 * sin(tempo * 1.7 + i) + 1.1 * porta_t[i])
		draw_texture_rect(t, Rect2(c - Vector2(s.x / 2, a), s), false)


var tex_porta: Texture2D = null


func tex_irmaos_porta() -> Texture2D:
	if tex_porta == null:
		tex_porta = load("res://assets/irmaos/porta.png")
	return tex_porta


func pedra_da_marca(c: Vector2, r: float, cor: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r * 1.4), c + Vector2(r, 0), c + Vector2(0, r * 1.4), c + Vector2(-r, 0)]), cor)
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r * 1.4), c + Vector2(r * 0.35, 0), c + Vector2(0, r * 1.4), c + Vector2(-r, 0)]), Color(cor.lightened(0.5), cor.a * 0.6))


func ganho_forma(h: Dictionary, n: int) -> String:
	if n == 10:
		return h["ganho10"]
	return GANHO_FORMA.get(n, "O poder fica 6% mais forte")


# Forma 3: quem fere o Kravenox leva um pouco de volta.
func devolve_irmao() -> float:
	var h := irmao_atual()
	return 0.15 if not h.is_empty() and forma_irmao(h["id"]) >= 3 else 0.0


# Forma 6: uma vez por partida, o golpe que ia derrubar o Kravenox não derruba.
func irmao_segura() -> bool:
	var h := irmao_atual()
	if h.is_empty() or irmao_salvou or forma_irmao(h["id"]) < 6:
		return false
	irmao_salvou = true
	hp = maxf(1.0, hp_max * 0.15)
	irmao_txt = str(h["falas"]["salva"])
	irmao_txt_t = 3.2
	irmao_luz = 1.2
	for m in monstros:
		m["tonto"] = maxf(m["tonto"], 1.4)
	for j in 3:
		efeitos.append({"t": "anel", "p": k_vis, "r0": 20, "r1": 120 + j * 70, "vida": 0.7 + j * 0.15, "max": 0.7 + j * 0.15, "cor": h["cor"]})
	som("nivel")
	tremer(0.6, 120)
	return true


func desenhar_irmao_luta() -> void:
	var h := irmao_atual()
	var n := forma_irmao(h["id"])
	# 24/12: davam pulinhos sem mexer as pernas e o Rone preferiu que deslizassem. 25/12: com o Kravenox correndo em 3D, "está
	# estupendo, menos o Thornox que fica deslizando". Agora cada um corre com as próprias pernas, no passo do Kravenox.
	var pe := irmao_p + Vector2(0, 28)
	var u := float(h["u"]) * (1.0 + 0.12 * sin(minf(1.0, irmao_luz / 0.7) * PI))
	sombra_chao(pe, 24, 0.5)
	brilho_suave(irmao_p + Vector2(0, -6), 44, h["cor"], 0.45 + 1.6 * irmao_luz)
	if not passo_da_familia(h["id"], n, pe, u, int(irmao_quadro) if irmao_ritmo > 0.15 else 8, irmao_dir < 0):
		figura_da_familia(h["id"], n, pe, u, Color.WHITE, irmao_dir < 0, true)
	# quanto falta para o poder: um arco fino em volta dos pés
	if estado == "onda":
		var cheio := clampf(1.0 - irmao_t / float(h["espera"]), 0.0, 1.0)
		draw_arc(irmao_p + Vector2(0, 30), 17, PI * 0.12, PI * 0.12 + PI * 0.76 * cheio, 14, Color(h["cor"], 0.9), 2.5, true)


# O balão com a frase do livro.
func desenhar_fala_irmao() -> void:
	if irmao_txt_t <= 0 or irmao_txt == "" or irmao_atual().is_empty():
		return
	var h := irmao_atual()
	var t := tx(irmao_txt)
	var a := clampf(minf(irmao_txt_t * 3.0, (3.2 - irmao_txt_t) * 5.0 + 0.2), 0.0, 1.0)
	var larg := minf(196.0, fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 4)
	var alt := altura_texto(irmao_txt, larg + 2, 14)
	var c := irmao_p + Vector2(0, -78 - alt / 2)
	c.x = clampf(c.x, larg / 2 + 18, LARG - larg / 2 - 18)
	c.y = maxf(c.y, 150 + alt / 2)
	var r := Rect2(c - Vector2(larg / 2 + 10, alt / 2 + 7), Vector2(larg + 20, alt + 14))
	var bico := clampf(irmao_p.x, r.position.x + 14, r.end.x - 14)
	draw_colored_polygon(PackedVector2Array([Vector2(bico - 7, r.end.y - 1), Vector2(bico + 7, r.end.y - 1), Vector2(bico, r.end.y + 9)]), Color(0.06, 0.04, 0.09, 0.94 * a))
	caixa(r, Color(0.06, 0.04, 0.09, 0.94 * a), 9, 1, Color(h["cor"], 0.85 * a))
	texto_quebrado(irmao_txt, r.position + Vector2(9, 4), larg + 2, 14, Color(0.97, 0.94, 0.99, a), 3, true)


# ---- os mapas dos irmãos
func comecar_irmaos(id: String) -> void:
	var h := irmao_def(id)
	if not irmao_livre(h):
		return
	irmao_mapa = id
	modo = "normal"
	tipo_partida = "irmaos"
	capitulo = clampi(int(prog["liberado"]) - 1, int(h["cap"]) + 1, TOTAL_CAPITULOS)
	tela = "jogo"
	novo_jogo()
	if str(partida_guardada().get("mapa", "")) == id:
		retomar_partida()


func fauna_irmao(cap: int) -> Array:
	var v: Array = irmao_def(irmao_mapa)["fauna"].filter(func(t): return cap >= int(MONSTRO_DESDE[t]))
	return v if not v.is_empty() else ["larva"]


# Cada mapa tem a sua regra (ver "regra" em IRMAOS).
func regra_do_mapa(dt: float) -> void:
	if irmao_mapa != "seraphyne" or estado != "onda":
		return
	eclipse_t -= dt
	if eclipse_t > 0:
		return
	eclipse_t = 12.0
	var cheios := []
	for i in quadros.size():
		if quadros[i] != null and not apagados.has(i):
			cheios.append(i)
	cheios.shuffle()
	for i in cheios.slice(0, 2 if cheios.size() > 4 else 1):
		apagados[i] = 4.5
		anel(centro_quadro(i), 8, 46, 0.4, Color8(150, 70, 255))


# Uma volta inteira no caminho.
func volta_completa() -> void:
	if tipo_partida == "irmaos" and irmao_mapa == "lyra" and hp > 0 and hp < hp_max:
		var c := hp_max * 0.05
		hp = minf(hp_max, hp + c)
		texto_voa(k_vis + Vector2(0, -58), "+%d" % int(c), VERDE, 16)


func fim_irmaos(venceu: bool) -> void:
	var h := irmao_def(irmao_mapa)
	if venceu:
		var primeira := conta_irmao(irmao_mapa, "m") == 0
		soma_irmao(irmao_mapa, "m")
		var hoje_ja: Dictionary = prog.get("irmaos_dia", {})
		irmao_premio = h["aura"] if primeira else ""
		if primeira:
			premio_fim = 40 + 3 * mundo_de(capitulo)
			var cp: Dictionary = prog.get("compras", {})
			cp[h["aura"]] = "mapa"
			prog["compras"] = cp
			if str(prog.get("aura", "")) == "":
				prog["aura"] = h["aura"]
		elif str(hoje_ja.get(irmao_mapa, "")) != hoje():
			premio_fim = 10 + 2 * mundo_de(capitulo)
		else:
			premio_fim = 2
		hoje_ja[irmao_mapa] = hoje()
		prog["irmaos_dia"] = hoje_ja
		irmao_venceu()
	else:
		irmao_premio = ""
		premio_fim = maxi(0, onda - 1)
	prog["fragmentos"] = int(prog["fragmentos"]) + premio_fim
	limpar_partida()
	salvar()


# Conta a vitória para quem está junto.
func irmao_venceu() -> void:
	var a := irmao_atual()
	if a.is_empty():
		return
	soma_irmao(a["id"], "v")
	if pesadelo_ativo():
		soma_irmao(a["id"], "s")
	fala_irmao("vitoria")


# ---- a tela
func ret_irmao(i: int) -> Rect2:
	return Rect2(8 + i * 93.4, TOPO_MUNDOS + 2, 90, 80)


func ret_botao_irmao(k: int) -> Rect2:
	return Rect2(12 + k * 232, ALT - 142, 224, 50)


func ret_forma_irmao(i: int) -> Rect2:
	return Rect2(12 + (i % 5) * 92, ALT - 270 + (i / 5) * 61, 88, 58)


func irmao_aberto() -> Dictionary:
	var h := irmao_def(irmao_sel)
	if h.is_empty():
		h = irmao_atual()
	return h if not h.is_empty() else IRMAOS[0]


func irmaos_com_novidade() -> bool:
	return not (prog.get("irmaos_aviso", []) as Array).is_empty() or IRMAOS.any(func(h): return irmao_livre(h) and conta_irmao(h["id"], "m") == 0)


func desenhar_irmaos() -> void:
	mostrar_aviso_irmao()
	var h := irmao_aberto()
	var livre := irmao_livre(h)
	var f := forma_irmao(h["id"])
	var n := clampi(irmao_ver, 1, 10) if irmao_ver > 0 else f
	var tem_f := livre and n <= f
	pintar_fundo()
	draw_rect(TELA, Color(0.03, 0.02, 0.06, 0.10 if livre else 0.55))
	desenhar_clima(int(h["w"]), Rect2(0, TOPO_MUNDOS + 60, LARG, ALT - 380 - TOPO_MUNDOS), 1.0 if livre else 0.4)
	degrade(Rect2(TELA.position.x, ALT - 460, TELA.size.x, 130), Color(0.03, 0.02, 0.05, 0.0), Color(0.03, 0.02, 0.05, 0.90))
	draw_rect(Rect2(TELA.position.x, ALT - 330, TELA.size.x, 330), Color(0.03, 0.02, 0.05, 0.90))
	# a figura, do tamanho que cabe entre as abas e o nome
	var chao := ALT - 392.0
	var livre_alto := chao - (TOPO_MUNDOS + 96.0)
	var med := medida_irmao(h["id"], n)
	var u := minf(livre_alto / maxf(6.7, -med.position.y / 100.0 + 0.1), 430.0 / maxf(6.0, med.size.x / 100.0))
	var base := Vector2(LARG / 2, chao - 6 - 2.0 * sin(tempo * 1.4))
	sombra_chao(Vector2(LARG / 2, chao), 74, 0.6)
	brilho_suave(base + Vector2(0, -u * 3.0), u * 4.6, h["cor"], 0.8 + 0.15 * sin(tempo * 1.7) if tem_f else 0.35)
	figura_irmao(h["id"], n, base, u, Color.WHITE if tem_f else Color(0.05, 0.03, 0.09, 0.96))
	# quem são
	for i in IRMAOS.size():
		var g: Dictionary = IRMAOS[i]
		var r := ret_irmao(i)
		var ok := irmao_livre(g)
		var este: bool = g["id"] == h["id"]
		var junto: bool = ok and str(prog.get("irmao", "")) == g["id"]
		caixa(r, Color(0.07, 0.05, 0.10, 0.94), 10, 2 if este else 1, OURO if este else Color(PEDRA_BORDA, 0.8), true, 4)
		brilho_suave(r.position + Vector2(45, 26), 30, g["cor"], 0.9 if ok else 0.25)
		rosto_irmao(g["id"], forma_irmao(g["id"]), Rect2(r.position + Vector2(21, 3), Vector2(48, 46)), Color.WHITE if ok else Color(0.06, 0.04, 0.10))
		if not ok:
			icone_ui("cadeado", r.position + Vector2(45, 27), 24, Color(0.75, 0.73, 0.8))
		escrever_caber(g["nome"], r.position + Vector2(45, 56), 13, BRANCO if ok else CINZA, 82, true, fonte_titulo)
		escrever_caber((tx("com você") if junto else tx("Forma %d") % forma_irmao(g["id"])) if ok else tx("capítulo %d") % (int(g["cap"]) + 1), r.position + Vector2(45, 70), 12, VERDE if junto else Color8(200, 190, 214) if ok else CINZA, 82)
	# nome da forma, história e o que ela dá
	var y := ALT - 366.0
	letreiro(tx(h["formas"][n - 1]) if livre else tx(h.get("cheio", h["nome"])).to_upper(), Vector2(LARG / 2, y), 27, 440, Color(h["cor"]).lightened(0.65), Color(h["cor"]))
	if not livre:
		texto_quebrado(tx("Junta-se ao Kravenox depois do capítulo %d: %s") % [int(h["cap"]), tx(CAPITULOS[int(h["cap"]) - 1])], Vector2(30, y + 24), LARG - 60, 16, Color8(230, 222, 236), 3, true)
	else:
		escrever_caber(h["txt"][n - 1], Vector2(LARG / 2, y + 28), 15, Color8(232, 224, 238), LARG - 30, false)
		if n == f + 1 or (n > f and irmao_ver > 0):
			var ps := passo_irmao(h["id"], n)
			var rb := Rect2(40, y + 42, LARG - 80, 24)
			if n == f + 1:
				barra_cheia(rb, clampf(float(ps.x) / float(ps.y), 0, 1), Color(h["cor"]).lightened(0.1), Color(h["cor"]).darkened(0.45))
				escrever_caber("%s  ·  %d/%d" % [texto_passo(h, n), ps.x, ps.y], rb.get_center(), 14, BRANCO, rb.size.x - 16)
			else:
				escrever_caber(texto_passo(h, n), rb.get_center(), 14, CINZA, rb.size.x - 16)
		elif n == f and f < 10:
			var ps2 := passo_irmao(h["id"], f + 1)
			var rb2 := Rect2(40, y + 42, LARG - 80, 24)
			barra_cheia(rb2, clampf(float(ps2.x) / float(ps2.y), 0, 1), Color(h["cor"]).lightened(0.1), Color(h["cor"]).darkened(0.45))
			escrever_caber("%s  ·  %d/%d" % [texto_passo(h, f + 1), ps2.x, ps2.y], rb2.get_center(), 14, BRANCO, rb2.size.x - 16)
		# o poder dele, ou o que esta forma acrescenta
		if n == f:
			escrever_caber(tx(h["poder"]) + ": " + tx(h["desc"]), Vector2(LARG / 2, ALT - 286), 14, Color(h["cor"]).lightened(0.45), LARG - 24)
		else:
			escrever_caber(ganho_forma(h, n) if n > 1 else h["desc"], Vector2(LARG / 2, ALT - 286 if n > f else y + 54), 14, Color(h["cor"]).lightened(0.45), LARG - 40)
		# as dez formas
		for i in 10:
			var rf := ret_forma_irmao(i)
			var ab := i + 1 <= f
			caixa(rf, Color(0.08, 0.06, 0.11, 0.95), 8, 2 if i + 1 == n else 1, OURO if i + 1 == n else Color(PEDRA_BORDA, 0.75), true)
			if ab:
				brilho_suave(rf.get_center(), 32, h["cor"], 0.55)
			mini_irmao(h["id"], i + 1, rf.grow(-3), Color.WHITE if ab else Color(0.02, 0.01, 0.04, 0.9))
			if not ab:
				icone_ui("cadeado", rf.position + Vector2(rf.size.x - 13, 13), 16, Color(0.7, 0.68, 0.76))
		# levar junto e o mapa
		var com: bool = str(prog.get("irmao", "")) == h["id"]
		botao_ic(ret_botao_irmao(0), "Está com você" if com else "Levar comigo", VERDE if com else CINZA, "certo" if com else "irmaos", com)
		botao_ic(ret_botao_irmao(1), h["mapa"], ROXO, "mundos", conta_irmao(h["id"], "m") == 0)
		if conta_irmao(h["id"], "m") == 0:
			selo(ret_botao_irmao(1).position + Vector2(ret_botao_irmao(1).size.x - 5, 4), 20)
	cabecalho("FAMÍLIA", "Eles lutam ao seu lado e mudam de forma por conquista.")
	desenhar_abas()
	desenhar_janela_irmao()
	desenhar_popup()


# Só o rosto, para as abas do alto.
func rosto_irmao(id: String, n: int, r: Rect2, mod := Color.WHITE) -> void:
	var m := medida_irmao(id, n)
	var t := tex_irmao(id, n, true)
	var e := t.get_width() / m.size.x   # pontos da imagem por centésimo de unidade
	var topo := {"thornox": -560.0, "lyra": -580.0, "seraphyne": -590.0, "erya": -515.0, "mae": -590.0}.get(id, -580.0) as float
	var cresce: Vector2 = {"erya": Vector2(0.80, 0.94), "mae": Vector2(0.92, 1.05)}.get(id, Vector2(0.88, 1.04))   # tamanho da 1ª e da 10ª forma
	var lado := 250.0
	var o := Rect2((Vector2(-lado / 2, topo * lerpf(cresce.x, cresce.y, (n - 1) / 9.0) - 8.0) - m.position) * e, Vector2(lado, lado * r.size.y / r.size.x) * e)
	draw_texture_rect_region(t, r, o.intersection(Rect2(Vector2.ZERO, t.get_size())), mod)


func mini_irmao(id: String, n: int, r: Rect2, mod := Color.WHITE) -> void:
	var t := tex_irmao(id, n, true)
	var e := minf(r.size.x / t.get_width(), r.size.y / t.get_height())
	var s := Vector2(t.get_size()) * e
	draw_texture_rect(t, Rect2(Vector2(r.get_center().x - s.x / 2, r.end.y - s.y), s), false, mod)


func ret_janela_irmao() -> Rect2:
	return Rect2(28, ALT / 2 - 190, LARG - 56, 372)


# Antes de entrar no mapa: a pintura, a regra e o prêmio.
func desenhar_janela_irmao() -> void:
	if not irmao_janela:
		return
	var h := irmao_aberto()
	var r := ret_janela_irmao()
	var nova := conta_irmao(h["id"], "m") == 0
	draw_rect(TELA, Color(0, 0, 0, 0.66))
	placa9("painel", r, 24)
	var q := Rect2(r.position + Vector2(18, 34), Vector2(r.size.x - 36, 138))
	cobrir(textura_fundo(), q, Color.WHITE, 0.16)
	caixa(q, Color(0, 0, 0, 0), 4, 2, OURO, false)
	placa9("fita", Rect2(LARG / 2 - 172, r.position.y - 22, 344, 46), 18)
	escrever_caber(h["mapa"], Vector2(LARG / 2, r.position.y), 19, Color8(255, 226, 160), 290, true, fonte_titulo)
	texto_quebrado(h["regra"], Vector2(r.position.x + 28, q.end.y + 10), r.size.x - 56, 16, Color8(240, 232, 244), 3, true)
	var pr := tx("Na primeira vitória: %d fragmentos, a forma nova e a %s.") % [40 + 3 * mundo_de(clampi(int(prog["liberado"]) - 1, int(h["cap"]) + 1, TOTAL_CAPITULOS)), tx(item_loja(h["aura"]).get("nome", ""))] if nova else tx("Uma vez por dia, o prêmio é maior.")
	texto_quebrado(pr, Vector2(r.position.x + 28, q.end.y + 62), r.size.x - 56, 15, Color8(255, 206, 130), 3, true)
	botao(Rect2(LARG / 2 - 110, r.end.y - 68, 220, 52), "ENTRAR", VERMELHO, true, true)
	icone_ui("fechar", Vector2(r.end.x - 24, r.position.y + 22), 30)


func clique_irmaos(p: Vector2) -> bool:
	if irmao_janela:
		var j := ret_janela_irmao()
		if Rect2(LARG / 2 - 110, j.end.y - 68, 220, 52).has_point(p):
			irmao_janela = false
			som("gema")
			comecar_irmaos(irmao_aberto()["id"])
		elif not j.has_point(p) or Rect2(j.end.x - 54, j.position.y - 6, 54, 56).has_point(p):
			irmao_janela = false
		return true
	for i in IRMAOS.size():
		if ret_irmao(i).has_point(p):
			irmao_sel = IRMAOS[i]["id"]
			irmao_ver = 0
			som("toque")
			return true
	var h := irmao_aberto()
	if not irmao_livre(h):
		return false
	for i in 10:
		if ret_forma_irmao(i).has_point(p):
			irmao_ver = i + 1
			som("toque")
			return true
	if ret_botao_irmao(0).has_point(p):
		prog["irmao"] = "" if str(prog.get("irmao", "")) == h["id"] else h["id"]
		salvar()
		som("nivel" if prog["irmao"] != "" else "toque")
		return true
	if ret_botao_irmao(1).has_point(p):
		irmao_janela = true
		som("toque")
		return true
	return false
