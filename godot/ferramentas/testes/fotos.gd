# Tira foto de todas as telas. -- --saida=PASTA [--idioma=pt] [--larg=480 --alt=1040] [--telas=a,b,c]
extends SceneTree
var j
var i := 0
var espera := 0
var telas := ["abertura", "inicio", "melhorias", "acampamento", "modos", "mundos", "ajustes", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "grimorio", "cronicas", "ecos", "colecao", "missoes", "loja", "jogos", "online", "ranking", "ordem", "duelo", "pactos", "evento", "passe", "sugestoes",
	"*jogo", "*onda", "*escolha", "*vitoria", "*derrota", "*abismo", "*horda", "*cacada", "*refugio", "*colosso", "*popup"]
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	if arg("telas", "") != "":
		telas = Array(arg("telas", "").split(","))
	seed(7)
	root.size = Vector2i(int(arg("larg", "480")), int(arg("alt", "820")))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func preparar(t: String) -> void:
	j.popup = {}
	j.prog.erase("partida")
	match t:
		"*jogo":
			j.comecar_capitulo(22); j.cena = {}
			j.essencia = 200
			for k in [0, 1, 2, 4, 6]:
				j.quadros[k] = {"id": ["garras", "espinhos", "raio", "cristal", "esmagamento"][[0, 1, 2, 4, 6].find(k)], "nv": 1 + k % 5}
			j.msg_t = 0
		"*onda":
			j.iniciar_onda()
			for _k in 700:
				j.hp = j.hp_max
				j.atualizar(1.0 / 60.0)
				if j.estado != "onda":
					j.iniciar_onda()
			j.furia = 60.0
		"*escolha":
			j.comecar_capitulo(22); j.cena = {}
			j.onda = 1
			j.abrir_bencaos()
		"*vitoria":
			j.comecar_capitulo(22); j.cena = {}
			j.estado = "vitoria"
			j.bonus_res = "ok"
			j.premio_bonus = 9
			j.premio_fim = 24
		"*derrota":
			j.comecar_capitulo(22); j.cena = {}
			j.onda = 3
			j.estado = "derrota"
		"*abismo":
			j.comecar_abismo()
			j.onda = 7
			j.dano_partida = 1234567.0
			j.msg_t = 0
		"*horda", "*cacada", "*refugio", "*colosso":
			j.comecar_modo(t.substr(1))
			for _k in 500:
				j.hp = j.hp_max
				if not j.escolha.is_empty():
					j.escolher(0)
				j.atualizar_esp(1.0 / 60.0)
			j.msg_t = 0
		"*popup":
			j.ir_para("inicio")
			j.ganhar(35, "PRESENTE · DIA 3 DE 7")
		_:
			j.tela = t
			j.t_tela = 5.0
			if t == "ranking":
				j.rank = {"cat": "poder", "carregando": false, "erro": "", "dados": {"semana": "2026-S52", "total": 3, "minha_pos": 2,
					"top": [{"pos": 1, "nome": "Ludi", "valor": 1980, "skin": "musgo"}, {"pos": 2, "nome": "Rone", "valor": 989, "skin": "ouro", "eu": true}, {"pos": 3, "nome": "Kai", "valor": 640, "skin": "gelo"}], "campeoes": []}}
func _process(_d: float) -> bool:
	espera += 1
	if espera < (6 if i > 0 else 12):
		return false
	espera = 0
	if i == 0:
		j.idioma = arg("idioma", "pt")
		j.cache_tx.clear()
		j.ligar_som(false)
		j.conta_pedida = true
		j.ultrapassagem_vista = true
		j.prog["liberado"] = 34
		for c in range(1, 34):
			j.prog["feitos"][str(c)] = true
		j.prog["fragmentos"] = 128
		j.prog["conta"] = "Rone"
		j.prog["compras"] = {"skin_ouro": "bau", "skin_gelo": "bau", "skin_musgo": "conquista"}
		for m in j.MELHORIAS:
			j.prog["melhorias"][m["id"]] = int(m["max"]) / 3
		var nv := {}
		for n in j.NOVIDADES:
			nv[n["id"]] = true
		j.prog["novidades"] = nv
		for t in j.ORDEM_BESTIARIO:
			j.prog["vistos"][t] = true
	else:
		var nome: String = telas[i - 1].replace("*", "z_")
		root.get_texture().get_image().save_png("%s/%02d_%s.png" % [arg("saida", "/tmp"), i - 1, nome])
	if i >= telas.size():
		quit()
		return false
	preparar(telas[i])
	i += 1
	return false
