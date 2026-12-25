# Modos em ação e telas de leitura. -- --saida=P --idioma=pt [--telas=a,b]
extends SceneTree
var j
var S := ""
var telas := ["horda", "horda_fim", "colosso", "refugio", "cacada", "cacada_hab", "abismo", "desafio", "risco", "duelo_lobby", "duelo_sala", "cronicas", "como_jogar", "creditos", "privacidade", "perfil", "jogos", "beta", "furia", "arrasto", "janela_modo", "fim_colosso", "abismo_fim", "forma", "compra", "vitoria_cedo", "forma9", "passe_t", "passe_t2", "skins_t", "skin_nova_t", "luta_vitral", "aviso_temp", "loja_t"]
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="): return a.substr(nome.length() + 3)
	return padrao
func anda(seg: float) -> void:
	for q in int(seg * 60):
		j.hp = maxf(j.hp, j.hp_max * 0.6)
		if j.tela == "especial": j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.7); j.atualizar_esp(1.0 / 60.0)
		else: j.atualizar(1.0 / 60.0)
func monta() -> void:
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 4 != 3: j.quadros[k] = {"id": ids[k % 8], "nv": 1 + k % 4}
func _initialize() -> void:
	S = arg("saida", "/tmp"); seed(7)
	if arg("telas", "") != "": telas = Array(arg("telas", "").split(","))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	for n in telas.size():
		var t: String = telas[n]
		j.idioma = arg("idioma", "pt"); j.cache_tx = {}; j.ligar_som(false); j.conta_pedida = true; j.ultrapassagem_vista = true; j.popup = {}; j.pausado = false; j.skin_ganha_t = 0.0; j.escolha = {}; j.perfil_aberto = {}
		j.prog["liberado"] = 40; j.prog["fragmentos"] = 320; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); j.prog["conta"] = "Rone"; j.prog["token"] = "x"; j.prog["nome_duelo"] = "Rone"; j.prog["modo_nv"] = {"horda": 3, "colosso": 3, "refugio": 2, "cacada": 2}
		for c in range(1, 40): j.prog["feitos"][str(c)] = true
		for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"]) / 2
		var nv := {}
		for x in j.NOVIDADES: nv[x["id"]] = true
		j.prog["novidades"] = nv; j.prog.erase("partida")
		match t:
			"horda": j.comecar_modo("horda"); anda(14.0)
			"horda_fim": j.comecar_modo("horda"); anda(3.0); j.esp["pontos"] = 10; j.esp["premio"] = 22; j.esp["fim"] = "venceu"; j.esp["abriu"] = true
			"colosso": j.comecar_modo("colosso"); anda(11.0)
			"fim_colosso": j.comecar_modo("colosso"); anda(2.0); j.esp["pontos"] = 128450; j.esp["premio"] = 14; j.esp["fim"] = "perdeu"; j.esp["matou"] = true; j.esp["golpes_ordem"] = 42; j.esp["recorde"] = true
			"refugio": j.comecar_modo("refugio"); anda(12.0)
			"cacada": j.comecar_modo("cacada"); anda(6.0)
			"cacada_hab": j.comecar_modo("cacada"); anda(2.0); j.escolha = {"tipo": "hab", "titulo": "NOVA HABILIDADE", "texto": "Sala 2 vencida!", "opcoes": [j.HABS[0], j.HABS[5], j.HABS[8]]}
			"abismo": j.comecar_abismo(); monta(); j.escolha = {}; j.onda = 6; j.iniciar_onda(); anda(7.0)
			"abismo_fim": j.comecar_abismo(); j.onda = 9; j.dano_partida = 734500; j.abismo_novo_rec = true; j.estado = "derrota"; j.premio_fim = 12; j.t_fim = 5.0
			"desafio": j.comecar_desafio(); monta(); j.escolha = {}; j.onda = 2; j.iniciar_onda(); anda(5.0)
			"risco": j.comecar_capitulo(12); j.cena = {}; monta(); j.escolha = {}; j.onda = 4; j.em_risco = true; j.risco_n = 1; j.iniciar_onda(); anda(5.0)
			"duelo_lobby": j.ir_para("duelo")
			"duelo_sala": j.ir_para("duelo"); j.duelo = {"fase": "dois", "sala": "KX7Q", "nomes": ["Rone", "Kai"], "op": {}, "eu": 0}
			"cronicas": j.cron_cap = 14; j.ir_para("cronicas")
			"como_jogar": j.ir_para("ajustes"); j.t_tela = 9.0; j.clique_menu(j.botoes_menu()["ajuda"].get_center())
			"creditos": j.ir_para("ajustes"); j.t_tela = 9.0; j.clique_menu(j.botoes_menu()["creditos"].get_center())
			"privacidade": j.ir_para("ajustes"); j.t_tela = 9.0; j.clique_menu(j.botoes_menu()["privacidade"].get_center())
			"perfil": j.ir_para("ranking"); j.rank = {"cat": "poder", "carregando": false, "erro": "", "dados": {"semana": "2026-S52", "total": 1, "top": [{"pos": 1, "nome": "Rone", "valor": 2980, "skin": "gelo"}]}}; j.perfil_aberto = {"nome": "Rone", "poder": 2980, "abismo": 734500, "capitulos": 39, "pesadelo": 4, "skins": 6, "skin": "gelo", "titulo": "Soberano da Semana"}
			"forma", "forma9": j.ir_para("melhorias"); j.popup = {"titulo": "NOVA FORMA!", "texto": "A aura e a Fúria do Kravenox mudaram.", "forma": 3 if t == "forma" else 9, "t": 3.0}
			"compra": j.ir_para("melhorias"); j.t_tela = 9.0; j.clique_menu(j.botoes_menu()["melhoria2"].get_center()); j.popup = {}; j.compra["t"] = 0.22
			"derrota_r": j.comecar_capitulo(20); j.cena = {}; j.pagina = {}; j.escolha = {}; j.prog["fragmentos"] = 2; j.onda = 4; j.prog["raiva"] = {"cap": "normal20", "n": 2}; j.estado = "derrota"; j.premio_fim = 3; j.t_fim = 5.0; j.bonus_res = ""; j.msg_t = 0.0
			"derrota_m": j.comecar_capitulo(20); j.cena = {}; j.pagina = {}; j.escolha = {}; j.prog["fragmentos"] = 400; j.onda = 4; j.prog["raiva"] = {"cap": "normal20", "n": 5}; j.estado = "derrota"; j.premio_fim = 3; j.t_fim = 5.0; j.bonus_res = ""; j.msg_t = 0.0
			"loja_troca": j.comecar_capitulo(14); j.cena = {}; j.pagina = {}; j.escolha = {}; monta(); j.trocas_gratis = 0; j.trocas_pagas = 4; j.essencia = 63; j.msg_t = 0.0
			"notas_n": j.prog["notas_vistas"] = arg("vista", "2026-12-23f"); j.ir_para("inicio"); j.t_tela = 9.0; j.checar_novidades(); j.popup["t"] = 3.0; print("NOTAS ", j.popup.get("titulo", "nenhum"))
			"ficha_coisa", "ficha_reivazio", "ficha_devorador":
				var tp := t.substr(6)
				for q in j.MONSTROS: j.prog["vistos"][q] = true
				j.prog["abates"] = {tp: 37}
				j.ir_para("bestiario"); j.t_tela = 9.0; j.popup = {"titulo": j.MONSTROS[tp]["nome"].to_upper(), "texto": j.DESC_MONSTROS[tp], "bicho": tp, "abates": 37, "caca": j.nivel_caca(tp), "meta": 50, "t": 3.0}
			"vitoria_cedo": j.prog["melhorias"] = {}; j.comecar_capitulo(2); j.cena = {}; j.onda = 4; j.estado = "vitoria"; j.premio_fim = 9; j.t_fim = 5.0; j.bonus_res = ""
			"passe_t", "passe_t2": j.ir_para("passe"); j.rol_passe = 0.0 if t == "passe_t" else 9999.0; print("TEMPORADA ", j.temporada_def()["nome"], " · ", j.dias_temporada(), " dias · skins na coleção ", j.lista_skins().size(), " · itens na loja ", j.itens_loja().size())
			"aviso_temp": j.prog["temp_vista"] = 1; j.ir_para("inicio"); j.popup["t"] = 3.0; print("AVISO ", j.popup.get("titulo", "nenhum"))
			"loja_t": j.ir_para("loja"); j.rol_loja = 99999.0
			"skins_t":
				j.prog["compras"] = {}
				for sk in ["pergaminho", "tinta", "runas", "vitral", "magma"]: j.prog["compras"]["skin_" + sk] = "passe"
				j.prog["skin"] = "vitral"; j.ir_para("colecao")
			"skin_nova_t": j.ir_para("passe"); j.dar_skin("vitral"); j.skin_ganha_t = 3.0
			"luta_vitral": j.prog["skin"] = "vitral"; j.comecar_capitulo(54); j.cena = {}; j.pagina = {}; monta(); j.escolha = {}; j.onda = 3; j.iniciar_onda(); anda(6.0)
			"jogos": j.ir_para("jogos")
			"beta": j.ir_para("beta")
			"furia": j.comecar_capitulo(18); j.cena = {}; monta(); j.escolha = {}; j.pagina = {}; j.onda = 2; j.iniciar_onda(); anda(6.0); j.furia = 100.0; j.soltar_furia(); anda(0.35)
			"arrasto": j.comecar_capitulo(18); j.cena = {}; j.pagina = {}; monta(); j.escolha = {}; j.essencia = 90; j.comecar_arrasto(j.botoes()["loja1"].get_center()); j.arrasto["p"] = j.ret_quadro(5).get_center(); j.arrasto["moveu"] = true
			"vender": j.comecar_capitulo(18); j.cena = {}; j.pagina = {}; monta(); j.escolha = {}; j.t_tela = 9.0; j.clique_jogo(j.botoes()["vender"].get_center())
			"janela_modo": j.ir_para("modos"); j.modo_aberto = "refugio"
		if t != "cronicas": j.pagina = {}
		j.t_tela = 5.0
		for k in (2 if t == "compra" else (34 if t == "skins_t" else 6)): await process_frame
		root.get_texture().get_image().save_png("%s/%02d_%s.png" % [S, n, t]); print("foto ", t, " tela ", j.tela)
	quit()
