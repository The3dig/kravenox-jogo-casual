# Abre o jogo numa data qualquer (com o programa faketime) e confere tudo que depende do relógio.
extends SceneTree
var j
var ruim := 0
func ve(n: String, c: bool, x = "") -> void:
	if not c: ruim += 1; print("FALHOU ", n, " ", x)
func dia_de(s: String) -> int: return int(Time.get_unix_time_from_datetime_string(s + "T00:00:00") / 86400)
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = "pt"; j.ligar_som(false); j.conta_pedida = true; j.ultrapassagem_vista = true
	j.prog["liberado"] = 30; j.prog["notas_vistas"] = "9999"
	for c in range(1, 30): j.prog["feitos"][str(c)] = true
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv
	var h: String = j.hoje(); var dt := Time.get_datetime_dict_from_system()
	ve("ontem é o dia anterior", dia_de(j.ontem()) == dia_de(h) - 1, [j.ontem(), h])
	ve("dia_hoje bate com a data local", j.dia_hoje() == dia_de(h), [j.dia_hoje(), dia_de(h)])
	var sem: int = 7 if dt["weekday"] == 0 else dt["weekday"]   # segunda = 1 ... domingo = 7
	ve("dias do evento", j.dias_evento() == 8 - sem, [j.dias_evento(), sem])
	ve("dias da temporada", j.dias_temporada() >= 1 and j.dias_temporada() <= j.PASSE_DIAS, j.dias_temporada())
	var f: bool = dt["month"] == 12 and dt["day"] >= 20 or dt["month"] == 1 and dt["day"] <= 6
	ve("festa", j.festa() == f)
	# presente: seguido soma, com falha volta duas casas
	for caso in [[j.ontem(), 3, 4], ["2020-01-01", 5, 4], [j.ontem(), 7, 1]]:
		j.popup = {}; j.prog["presente"] = caso[0]; j.prog["seq"] = caso[1]; j.tela = "inicio"; j.t_tela = 9.0
		j.clique_menu(j.botoes_menu()["presente"].get_center()); ve("sequência do presente", int(j.prog["seq"]) == caso[2], [caso, j.prog["seq"]])
		ve("um por dia", not j.presente_disponivel())
	# missões, desafio, baú do dia
	var m: Array = j.missoes_hoje(); ve("três missões", m.size() == 3); j.popup = {}
	j.prog["bau_loja"] = j.ontem(); ve("baú do dia", j.bau_loja_pronto()); j.prog["desafio_dia"] = j.ontem(); ve("desafio novo", not j.desafio_feito_hoje())
	for t in ["inicio", "evento", "passe", "missoes", "loja", "colecao", "conquistas", "kravenox", "ajustes", "modos", "pactos"]:
		j.popup = {}; j.ir_para(t); j.t_tela = 9.0
		for k in 3: await process_frame
	print("RELOGIO %s %02d:%02d · evento %s (%d d) · %s (%d d) · festa %s · erros %d" % [h, dt["hour"], dt["minute"], j.evento_atual()["id"], j.dias_evento(), j.temporada_def()["nome"] if j.temporada_ativa() else "sem temporada", j.dias_temporada(), j.festa(), ruim]); quit()
