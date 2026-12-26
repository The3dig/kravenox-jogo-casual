# Fecha e abre: o progresso volta igual, campo por campo? (o progresso das conversas se perdia aqui até 26/12)
#   godot --headless --path godot -s ferramentas/testes/reabrir.gd
extends SceneTree
func igual(v) -> String:
	return JSON.stringify(JSON.parse_string(JSON.stringify(v)), "", true)
func _initialize() -> void:
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 6:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	var falhas := 0
	for caso in ["novo", "maximo", "no meio de uma luta"]:
		if caso == "maximo":
			var d: Dictionary = j.progresso_maximo(j.prog.duplicate(true))   # o personagem no máximo tem quase todos os campos que o jogo usa
			for k in d:
				j.prog[k] = d[k]
		j.prog["cena_ate"] = 12
		j.prog["convite_historia"] = true
		j.prog["cena_dica"] = true
		j.prog["cine"] = 1
		j.prog["pendentes_online"] = [{"rota": "x"}]
		if caso == "no meio de uma luta":
			j.comecar_capitulo(20)
			j.cena = {}
			j.pagina = {}
			j.escolha = {}
			j.quadros[0] = {"id": "garras", "nv": 3}
			j.salvar_partida()
		j.salvar()
		var antes: Dictionary = j.prog.duplicate(true)
		j.carregar_progresso()
		var some := []
		var muda := []
		for k in antes:
			if not j.prog.has(k):
				some.append(k)
			elif igual(antes[k]) != igual(j.prog[k]) and not k in ["ultima_visita", "salvo_em"]:
				muda.append("%s: %s -> %s" % [k, str(antes[k]).left(60), str(j.prog[k]).left(60)])
		falhas += some.size() + muda.size()
		print("REABRIR %s: %d campos · somem %s · mudam %s" % [caso, antes.size(), str(some), str(muda)])
	print("REABRIR fim: %d falhas" % falhas)
	quit()
