# Custo por quadro (processamento + comandos de desenho), numa luta cheia e em telas de menu. Roda sem janela.
extends SceneTree
var j
func _initialize() -> void:
	seed(3)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	for k in 200: await process_frame   # a abertura
	print("INTERFACE pronta: ", j.fila_ui.is_empty(), " · ", j.tex_ui.size(), " imagens")
	j.conta_pedida = true; j.ultrapassagem_vista = true; j.prog["liberado"] = 40; j.prog["notas_vistas"] = "9999"
	for c in range(1, 40): j.prog["feitos"][str(c)] = true
	for t in j.ORDEM_BESTIARIO: j.prog["vistos"][t] = true
	for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"]) - 1
	for caso in ["luta", "inicio", "kravenox", "bestiario", "conquistas", "melhorias", "formas", "colecao", "loja", "pagina"]:
		j.popup = {}; j.pagina = {}
		if caso == "luta":
			j.comecar_capitulo(39); j.cena = {}; j.pagina = {}
			for k in 70: await process_frame   # montando os quadros
			var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
			for k in j.ANEL.size(): j.quadros[k] = {"id": ids[k % 8], "nv": 2}
			j.onda = 3; j.escolha = {}; j.iniciar_onda()
			for q in 500: j.hp = j.hp_max; j.atualizar(1.0 / 60.0)
		elif caso == "pagina":
			j.prog["feitos"].erase("1"); j.prog["paginas"] = {}; j.comecar_capitulo(1); j.cena = {}; j.pagina["t"] = 9.0
		else: j.ir_para(caso)
		var s := 0.0
		for k in 50:
			await process_frame
			if k >= 10: s += Performance.get_monitor(Performance.TIME_PROCESS)
		print("CUSTO %s: %.2f ms por quadro" % [caso, s / 40.0 * 1000.0])
	quit()
