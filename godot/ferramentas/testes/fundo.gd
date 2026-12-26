# Abismo e lutas em ondas muito altas com o personagem no máximo: tempo por quadro, monstros, números na tela e foto. -- --saida=P --ondas=40,80,120,200 [--idioma=pt]
extends SceneTree
var j
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	root.size = Vector2i(480, 1039)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 6:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	j.idioma = arg("idioma", "pt")
	var d: Dictionary = j.progresso_maximo(j.prog.duplicate(true))
	for k in d:
		j.prog[k] = d[k]
	j.prog.erase("partida")
	for o in arg("ondas", "40,120").split(","):
		seed(int(o))
		j.popup = {}
		j.comecar_abismo()
		j.cena = {}
		j.pagina = {}
		j.escolha = {}
		var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
		for k in j.ANEL.size():
			if j.terreno[k] != "maldita":
				j.quadros[k] = {"id": ids[k % 8], "nv": 5}
		j.onda = int(o) - 1
		j.vel_jogo = 4
		j.essencia = 98765
		j.iniciar_onda()
		var pior := 0.0
		var soma := 0.0
		var n := 0
		var maxm := 0
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 6500 and j.estado == "onda":
			j.hp = maxf(j.hp, j.hp_max * 0.4)
			var a := Time.get_ticks_usec()
			for _k in 4:
				if j.estado == "onda":
					j.atualizar(1.0 / 60.0)
			var c := (Time.get_ticks_usec() - a) / 1000.0
			pior = maxf(pior, c)
			soma += c
			n += 1
			maxm = maxi(maxm, j.monstros.size())
			await process_frame
			if n == 70 and arg("saida", "") != "":
				root.get_texture().get_image().save_png("%s/onda%s.png" % [arg("saida", ""), o])
		print("FUNDO onda %s: %s · até %d monstros · 4 passos em %.2f ms (pior %.1f) · vida do monstro %s · dano da partida %s · vida %d" % [o, j.estado, maxm, soma / maxi(1, n), pior, str(j.monstros[0]["hp_max"]) if not j.monstros.is_empty() else "-", str(j.dano_partida), int(j.hp_max)])
	quit()
