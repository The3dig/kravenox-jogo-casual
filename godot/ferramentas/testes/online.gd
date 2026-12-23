# Testa conta, nuvem, ranking, perfil, Ordem e Duelo contra o servidor local.
# -- --servidor-duelo=ws://127.0.0.1:8799 --papel=conta|duelo1|duelo2 --usuario=x --sala=ABCD
extends SceneTree
var j
var t0 := 0
var quadro := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func ok(nome: String, v: bool, extra = "") -> void:
	print(("OK    " if v else "FALHA ") + nome + "  " + str(extra))
func espera(seg: float) -> void:
	await create_timer(seg, true, false, true).timeout
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	t0 = Time.get_ticks_msec()
	await process_frame
	await process_frame
	j.conta_pedida = true
	j.ligar_som(false)
	if arg("papel", "conta") == "conta":
		await conta()
	else:
		await duelo(arg("papel", "") == "duelo1")
	quit()
func conta() -> void:
	var u := arg("usuario", "zz1")
	# aparelho 1: tem progresso e cria a conta
	j.prog["liberado"] = 22
	for c in range(1, 22):
		j.prog["feitos"][str(c)] = true
	j.prog["fragmentos"] = 777
	j.dar_skin("ouro")
	j.popup = {}
	print("compras ", j.prog.get("compras", {}))
	j.prog["modo_nv"] = {"horda": 4}
	j.prog["melhorias"]["vida"] = 6
	j.prog["melhorias"]["maestria"] = 3
	j.salvar()
	await j.enviar_conta("criar", u, "senha123")
	ok("criar conta", j.conta() == u and str(j.prog["token"]) != "", j.popup.get("texto", ""))
	await espera(1.0)
	await j.enviar_conta("criar", u, "outra456")
	ok("usuário repetido é recusado", "existe" in str(j.popup.get("texto", "")).to_lower() or "uso" in str(j.popup.get("texto", "")).to_lower(), j.popup.get("texto", ""))
	j.enviar_recorde("abismo", 123456)
	j.enviar_recorde("colosso", 5000)
	await espera(0.8)
	for cat in ["poder", "abismo", "colosso", "duelo"]:
		j.rank["cat"] = cat
		await j.carregar_ranking()
		var d: Dictionary = j.rank.get("dados", {})
		ok("ranking " + cat, j.rank["erro"] == "", "%d no top" % Array(d.get("top", [])).size())
	j.tela = "ranking"
	j.queue_redraw()
	await espera(0.3)
	await j.enviar_perfil()
	await j.abrir_perfil(u)
	ok("perfil", str(j.perfil_aberto.get("nome", "")) == u and int(j.perfil_aberto.get("capitulos", 0)) == 21, j.perfil_aberto)
	await espera(0.3)
	j.perfil_aberto = {}
	# aparelho 2: zerado, entra na mesma conta
	j.apagar_saves()
	j.prog = {}
	j.carregar_progresso()
	ok("aparelho 2 começa zerado", int(j.prog["liberado"]) == 1 and j.conta() == "", j.prog["liberado"])
	await j.enviar_conta("entrar", u, "errada99")
	ok("senha errada é recusada", j.conta() == "", j.popup.get("texto", ""))
	await j.enviar_conta("entrar", u, "senha123")
	await espera(0.5)
	ok("progresso voltou", int(j.prog["liberado"]) == 22 and int(j.prog["fragmentos"]) == 777 and j.tem("skin_ouro") and int(j.prog.get("modo_nv", {}).get("horda", 0)) == 4 and int(j.prog["melhorias"]["vida"]) == 6, "cap %d, %d frag, compras %s, modos %s" % [int(j.prog["liberado"]), int(j.prog["fragmentos"]), j.prog.get("compras", {}), j.prog.get("modo_nv", {})])
	ok("Maestria volta com a conta", j.maestria() == 3, j.maestria())
	# troca rápida de aba no ranking: fica a lista da última aba
	for volta in 4:
		j.rank["cat"] = "abismo"; j.rank["dados"] = {}
		j.carregar_ranking()
		j.rank["cat"] = "colosso"; j.rank["dados"] = {}
		await j.carregar_ranking()
		await espera(0.4)
		ok("aba do ranking certa", str(j.rank["dados"].get("cat", "")) == "colosso", j.rank["dados"].get("cat", ""))
	# celular zerado com a conta ligada não apaga o save grande
	var tk = j.prog["token"]
	var idj = j.prog["id_jogador"]
	j.prog["liberado"] = 1
	j.prog["feitos"] = {}
	j.prog["fragmentos"] = 0
	j.prog["compras"] = {}
	j.prog["melhorias"] = {}
	j.prog["modo_nv"] = {}
	j.ultimo_up = -999.0
	await j.subir_save(true)
	await espera(1.0)
	ok("save menor não apaga o da conta", int(j.prog["liberado"]) == 22 and int(j.prog["fragmentos"]) == 777, "cap %d" % int(j.prog["liberado"]))
	# Ordem
	j.prog["token"] = tk
	j.prog["id_jogador"] = idj
	var r: Dictionary = await j.chamar_api("POST", "/ordem/criar", {"id": j.id_jogador(), "nome": j.nome_online(), "ordem": "Ordem Teste"})
	ok("criar Ordem", str(r.get("codigo", "")).length() == 5, str(r).substr(0, 90))
	var r2: Dictionary = await j.chamar_api("POST", "/ordem/%s/dano" % r.get("codigo", "x"), {"id": j.id_jogador(), "dano": 50})
	ok("golpe no Gigante da Ordem", not r2.has("erro"), str(r2).substr(0, 90))
	await j.excluir_conta()
	await j.excluir_conta()
	await espera(0.6)
	ok("excluir conta", j.conta() == "", j.popup.get("texto", ""))
func duelo(primeiro: bool) -> void:
	j.prog["liberado"] = 20
	j.prog["nome_duelo"] = "Um" if primeiro else "Dois"
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = m["max"] if primeiro else 0
	j.ir_para("duelo")
	if not primeiro:
		await espera(1.0)
	j.conectar_duelo(arg("sala", "TEST"))
	var lim := Time.get_ticks_msec() + 9000
	while str(j.duelo.get("fase", "")) != "dois" and Time.get_ticks_msec() < lim:
		await process_frame
	ok("sala com dois", str(j.duelo.get("fase", "")) == "dois", j.duelo.get("nomes", []))
	await espera(0.5)
	j.enviar_duelo({"t": "pronto"})
	j.duelo["fase"] = "pronto"
	lim = Time.get_ticks_msec() + 9000
	while j.tela != "especial" and Time.get_ticks_msec() < lim:
		await process_frame
	ok("largada", j.tela == "especial" and j.esp.get("id", "") == "duelo", "semente %s" % j.duelo.get("semente", 0))
	var viu_op := false
	var ataques := 0
	lim = Time.get_ticks_msec() + 24000
	while j.esp.get("fim", "") == "" and Time.get_ticks_msec() < lim:
		if int(j.duelo.get("op", {}).get("onda", 0)) > 1 or int(j.duelo.get("op", {}).get("mortes", 0)) > 0:
			viu_op = true
		for m in j.monstros:
			if m.get("extra", false):
				ataques += 1
				break
		if not primeiro and Time.get_ticks_msec() > lim - 12000:
			j.torre_hp = 0.0   # o segundo perde a torre
		await process_frame
	ok("viu o outro jogando", viu_op, j.duelo.get("op", {}))
	ok("fim certo", str(j.esp.get("fim", "")) == ("venceu" if primeiro else "perdeu"), "%s · motivo %s · onda %s · recebeu monstros: %s" % [j.esp.get("fim", ""), j.esp.get("motivo", ""), j.esp.get("onda", 0), ataques > 0])
	await espera(1.0)
