# A história de um jogador novo, do primeiro toque ao capítulo 5, em fotos. -- --saida=P [--idioma=pt]
extends SceneTree
var j
var S := ""
var n := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func foto(nome: String, quadros := 14) -> void:
	for k in quadros: await process_frame
	root.get_texture().get_image().save_png("%s/%02d_%s.png" % [S, n, nome]); n += 1
	print("foto ", nome, " · tela ", j.tela, " · estado ", j.estado, " · popup ", j.popup.get("titulo", ""))
func corre(seg: float, ate: Callable) -> bool:
	for q in int(seg * 60):
		if not j.popup.is_empty(): j.popup = {}
		if j.estado == "onda" and not j.pausado:
			if j.furia >= 100.0: j.soltar_furia()
			j.atualizar(1.0 / 60.0)
		elif j.estado == "loja" and j.tela == "jogo":
			if not j.escolha.is_empty(): j.escolher(0)
			else: j.passo_robo()
			j.atualizar(1.0 / 60.0)
		if ate.call(): return true
	return false
func _initialize() -> void:
	S = arg("saida", "/tmp"); seed(int(arg("semente", "11")))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx.clear(); j.ligar_som(false)
	j.t_tela = 1.0; await foto("abertura_carregando", 3)
	j.t_tela = 6.0; await foto("abertura")
	j.clique_menu(Vector2(240, 500)); await foto("pagina_1_comeco", 40)
	j.pagina["t"] = 4.0; await foto("pagina_1_meio", 4)
	j.virar_pagina(); await foto("pagina_1_inteira", 30); j.virar_pagina(); print("pagina fechada: ", j.pagina.is_empty())
	j.t_tela = 3.0; await foto("cap1_comeco", 20)
	corre(3, func(): return j.quadros.filter(func(q): return q != null).size() >= 1); await foto("cap1_primeiro_poder")
	corre(30, func(): return j.estado == "onda"); for q in 260: j.atualizar(1.0 / 60.0)
	await foto("cap1_onda1", 2)
	corre(120, func(): return j.estado == "loja" and j.onda >= 1); await foto("cap1_loja2", 4)
	corre(300, func(): return j.onda >= 4 and j.estado == "onda" and j.monstros.any(func(m): return m["chefe"])); for q in 200: j.atualizar(1.0 / 60.0)
	await foto("cap1_chefe", 2)
	corre(300, func(): return j.bonus_pendente or j.estado in ["vitoria", "derrota"]); await foto("cap1_bonus_pronto", 4)
	corre(30, func(): return j.estado == "onda"); for q in 240: j.atualizar(1.0 / 60.0)
	await foto("cap1_bonus", 2)
	corre(400, func(): return j.estado in ["vitoria", "derrota"]); await foto("cap1_fim", 90)
	j.clique_jogo(j.botoes()["mundos"].get_center()); await foto("mundos_depois_do_1", 30)
	j.ir_para("inicio"); await foto("inicio_depois_do_1", 30)
	if not j.popup.is_empty():
		j.fechar_popup()
	await foto("inicio_segundo", 60)
	if j.tem_formulario():
		j.formulario_respondido.emit({"acao": "cancelar", "valores": ["", ""]})
	await foto("inicio_sem_conta", 20)
	for c in [2, 3, 4, 5]:
		j.popup = {}; j.comecar_capitulo(c); j.cena = {}
		if not j.pagina.is_empty():
			j.pagina["t"] = 9.0; await foto("pagina_cap%d" % c, 4); j.pagina = {}
		await foto("cap%d_comeco" % c, 24)
		corre(700, func(): return j.estado in ["vitoria", "derrota"] or not j.escolha.is_empty())
		if not j.escolha.is_empty():
			await foto("cap%d_escolha" % c, 20)
		corre(900, func(): return j.estado in ["vitoria", "derrota"]); await foto("cap%d_fim" % c, 90)
		if j.estado == "derrota":
			j.prog["feitos"][str(c)] = true; j.prog["liberado"] = c + 1
		j.ir_para("inicio"); await foto("cap%d_inicio" % c, 30)
	quit()
