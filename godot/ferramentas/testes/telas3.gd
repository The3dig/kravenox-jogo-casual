# Todas as telas em 3 momentos. -- --saida=P --fase=meio|fim --idioma=pt
extends SceneTree
var j
var i := -1
var esp := 0
var S := ""
var telas := ["inicio", "melhorias", "acampamento", "modos", "mundos", "ajustes", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "grimorio", "ecos", "colecao", "missoes", "loja", "jogos", "online", "ranking", "ordem", "pactos", "evento", "passe", "vigilia", "presente", "baus", "monstro", "conquista_nova", "pausa", "encruzilhada", "derrota", "derrota_sem", "vitoria", "skin", "novo", "notas", "conta", "conta2", "codigo", "perguntar", "pagina", "pagina2", "fim_livro1", "fim_livro2", "maestria", "maestria_tranc", "duas_linhas", "c_apagar", "c_trocar", "c_excluir", "c_ordem"]
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	S = arg("saida", "/tmp"); seed(5)
	if arg("telas", "") != "": telas = Array(arg("telas", "").split(","))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
func base() -> void:
	var fim := arg("fase", "meio") == "fim"
	var c1 := 76 if fim else 27
	j.idioma = arg("idioma", "pt"); j.ligar_som(false); j.conta_pedida = true; j.ultrapassagem_vista = true; j.popup = {}; j.pausado = false; j.skin_ganha_t = 0.0
	j.prog["liberado"] = c1
	var ft := {}; var est := {}
	for c in range(1, c1 + (1 if fim else 0)): ft[str(c)] = true; est[str(c)] = [7, 3, 5, 7, 1][c % 5]
	j.prog["feitos"] = ft; j.prog["estrelas"] = est; j.prog["fragmentos"] = 2450 if fim else 186; j.prog["conta"] = "Rone"; j.prog["token"] = "x"
	var ms := {}
	for m in j.MELHORIAS: ms[m["id"]] = int(m["max"]) if fim else int(m["max"]) / 3
	j.prog["melhorias"] = ms
	var ob := {}
	for o in j.CONSTRUCOES: ob[o["id"]] = int(o["max"]) if fim and o.has("max") else 1
	j.prog["obras"] = ob
	var nv := {}
	for n in j.NOVIDADES: nv[n["id"]] = true
	j.prog["paginas"] = {"m1": true, "m2": true, "m3": true, "m4": true, "m5": true, "m6": true, "m7": true}; j.prog["novidades"] = nv; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano()
	for t in j.ORDEM_BESTIARIO: j.prog["vistos"][t] = true
	j.prog["compras"] = {"skin_ouro": "bau", "skin_gelo": "bau", "skin_musgo": "conquista", "aura_gelo": "bau"}
	if fim:
		for it in j.LOJA_ITENS: j.prog["compras"][it["id"]] = "bau"
	j.prog["total"] = {"mortes": 41250 if fim else 3120, "chefes": 210 if fim else 34, "fusoes": 900 if fim else 88, "modos": 44 if fim else 5, "furias": 120 if fim else 14, "eventos": 3 if fim else 0}
	j.prog["abismo_dano"] = 8123456 if fim else 412000
	j.prog["abismo"] = 41 if fim else 12
	j.prog["modo_nv"] = {"horda": 9 if fim else 3, "colosso": 5 if fim else 2, "refugio": 6 if fim else 1, "cacada": 7 if fim else 2}
	var bs := {}
	for w in range(1, 20 if fim else 7): bs[str(w)] = true
	j.prog["baus"] = bs
	j.prog.erase("partida")
func _process(_d: float) -> bool:
	esp += 1
	if esp < int(arg("espera", "9")): return false
	esp = 0
	if i >= 0: root.get_texture().get_image().save_png("%s/%02d_%s.png" % [S, i, telas[i]])
	i += 1
	if i >= telas.size(): quit(); return false
	if j.tem_formulario(): j.formulario_respondido.emit({"acao": "cancelar", "valores": ["", ""]})
	base(); j.pagina = {}
	var t: String = telas[i]
	match t:
		"ranking":
			j.ir_para("ranking")
			j.rank = {"cat": "poder", "carregando": false, "erro": "", "dados": {"semana": "2026-S52", "total": 12, "minha_pos": 2, "top": [{"pos": 1, "nome": "Sombra7", "valor": 2980, "skin": "musgo"}, {"pos": 2, "nome": "Rone", "valor": 2489, "skin": "ouro", "eu": true}, {"pos": 3, "nome": "Kai", "valor": 1640, "skin": "gelo"}, {"pos": 4, "nome": "Bia", "valor": 1200, "skin": ""}, {"pos": 5, "nome": "Teo_Vazio", "valor": 1010, "skin": "magma"}], "campeoes": [{"pos": 1, "nome": "Bia"}, {"pos": 2, "nome": "Kai"}]}}
		"ordem":
			j.prog["ordem"] = "K7QXB"; j.ir_para("ordem")
			j.ordem_dados = {"nome": "Espinhos do Sul", "codigo": "K7QXB", "gigante_vida": 1200, "gigante_golpes": 740, "derrubado": false, "semana": "2026-S52", "membros": [{"nome": "Rone", "golpes": 310, "eu": true}, {"nome": "Bia", "golpes": 280}, {"nome": "Kai", "golpes": 150}]}
			j.ordem_estado = {"carregando": false, "erro": ""}
		"vigilia": j.ir_para("inicio"); j.prog["coleta_fora"] = Time.get_unix_time_from_system() - 7 * 3600; j.clique_menu(j.botoes_menu()["fora"].get_center())
		"presente": j.ir_para("inicio"); j.clique_menu(j.botoes_menu()["presente"].get_center())
		"baus": j.ir_para("inicio"); j.clique_menu(j.botoes_menu()["baus"].get_center())
		"monstro": j.ir_para("bestiario"); j.clique_menu(j.ret_bicho(4).get_center())
		"conquista_nova": j.ir_para("conquistas"); j.clique_menu(j.ret_conquista(0).get_center())
		"pausa": j.comecar_capitulo(26); j.cena = {}; j.abrir_pausa()
		"encruzilhada":
			j.comecar_capitulo(26); j.cena = {}; j.onda = 2
			j.estado = "loja"; j.oferecer_escolha()
		"derrota": j.comecar_capitulo(26); j.cena = {}; j.onda = 3; j.estado = "derrota"; j.premio_fim = 9; j.t_fim = 5.0
		"derrota_sem": j.comecar_capitulo(26); j.cena = {}; j.onda = 3; j.estado = "derrota"; j.premio_fim = 9; j.t_fim = 5.0; j.prog["fragmentos"] = 3
		"vitoria": j.comecar_capitulo(26); j.cena = {}; j.onda = 4; j.estado = "vitoria"; j.premio_fim = 21; j.t_fim = 5.0; j.nova_cronica = true; j.bonus_res = "ok"; j.premio_bonus = 5; j.prog["estrelas"]["26"] = 7; j.estrelas_novas = 0
		"skin": j.comecar_capitulo(26); j.cena = {}; j.onda = 4; j.estado = "vitoria"; j.premio_fim = 21; j.t_fim = 5.0; j.skin_ganha = "gelo"; j.skin_ganha_t = 3.5
		"novo": j.prog["novidades"] = {"bencaos": true}; j.ir_para("inicio")
		"notas": j.prog["notas_vistas"] = ""; j.ir_para("inicio")
		"conta": j.ir_para("inicio"); j.prog["conta"] = ""; j.abrir_conta(true)
		"conta2": j.ir_para("online"); j.abrir_conta()
		"codigo": j.ir_para("ajustes"); j.copiar_progresso()
		"perguntar": j.ir_para("ajustes"); j.colar_progresso()
		"pagina": j.prog["feitos"] = {}; j.prog["paginas"] = {}; j.comecar_capitulo(1); j.cena = {}; j.pagina["t"] = 2.2
		"pagina2": j.prog["feitos"].erase("25"); j.prog["paginas"] = {}; j.comecar_capitulo(25); j.cena = {}; j.pagina["t"] = 20.0
		"fim_livro1": j.comecar_capitulo(35); j.cena = {}; j.prog["paginas"] = {}; j.prog["feitos"].erase("35"); j.fim_capitulo(true); j.estado = "vitoria"; j.pagina["t"] = 20.0
		"fim_livro2": j.comecar_capitulo(76); j.cena = {}; j.prog["paginas"] = {}; j.prog["feitos"].erase("76"); j.fim_capitulo(true); j.estado = "vitoria"; j.pagina["t"] = 20.0
		"maestria":
			for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"])
			j.prog["melhorias"]["maestria"] = 7; j.prog["fragmentos"] = 800; j.cache_menu = {}; j.ir_para("melhorias")
		"maestria_tranc":
			for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(int(m["max"]) * 0.7)
			j.cache_menu = {}; j.ir_para("melhorias")
		"c_apagar": j.ir_para("ajustes"); j.apagar_progresso()
		"c_trocar": j.ir_para("ajustes"); j.confirmar("Trocar o progresso?", "O código é de um jogo no capítulo %d, com %d fragmentos. Ele vai trocar o progresso deste celular." % [12, 340], "Trocar tudo")
		"c_excluir": j.ir_para("online"); j.clique_online(j.ret_excluir().get_center())
		"c_ordem": j.prog["ordem"] = "K7QXB"; j.ir_para("ordem"); j.ordem_dados = {"nome": "Espinhos do Sul", "codigo": "K7QXB", "gigante_vida": 1200, "gigante_golpes": 740, "derrubado": false, "semana": "2026-S52", "membros": [{"nome": "Rone", "golpes": 310, "eu": true}]}; j.ordem_estado = {"carregando": false, "erro": ""}; j.clique_ordem(Rect2(150, j.ALT - 136, 180, 36).get_center())
		"duas_linhas": j.prog["melhorias"].erase("maestria"); j.cache_menu = {}; j.ir_para("formas")
		_: j.ir_para(t); j.t_tela = 5.0
	j.t_tela = 5.0
	if not j.popup.is_empty(): j.popup["t"] = 3.0
	return false
