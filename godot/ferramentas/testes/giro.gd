# Muda o tamanho da tela no meio de cada luta e modo, confere posições e tira fotos. -- --saida=P --cenas=cap5,horda,cacada
extends SceneTree
var j
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func joga(seg: float) -> void:
	var fim := Time.get_ticks_msec() + int(seg * 1000)
	while Time.get_ticks_msec() < fim:
		j.hp = maxf(j.hp, j.hp_max * 0.5)
		if j.tela == "especial":
			j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.5)
			j.escolha = {}
		await process_frame
func confere(cena: String, tam: Vector2i) -> void:
	var fora := 0
	for m in j.monstros:
		var p: Vector2 = m["pos"]
		if is_nan(p.x) or not j.TELA.grow(140).has_point(p):
			fora += 1
	var k: Vector2 = j.k_vis
	var dentro: bool = Rect2(0, 100, j.LARG, j.ALT - 100).has_point(k)
	print("%s %s em %s · ALT %d · monstros %d (fora %d) · herói %s" % ["OK   " if fora == 0 and dentro else "FALHA", cena, tam, int(j.ALT), j.monstros.size(), fora, k])
func _initialize() -> void:
	root.size = Vector2i(480, 820)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 5:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	j.idioma = arg("idioma", "pt")
	j.prog["liberado"] = 60
	j.prog["cenas"] = false
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = int(m["max"]) / 2
	for c in arg("cenas", "cap5,horda").split(","):
		root.size = Vector2i(480, 820)
		await joga(0.3)
		j.popup = {}
		if c.begins_with("cap"):
			j.comecar_capitulo(int(c.substr(3)))
			j.cena = {}
			j.pagina = {}
			j.escolha = {}
			var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo"]
			for k in j.ANEL.size():
				if j.terreno[k] != "maldita" and k % 4 != 3:
					j.quadros[k] = {"id": ids[k % 6], "nv": 2}
			j.onda = 4
			j.iniciar_onda()
		else:
			j.tela = "inicio"
			j.comecar_modo(c)
		await joga(2.5)
		for t in [Vector2i(480, 1040), Vector2i(1000, 480), Vector2i(480, 820)]:
			root.size = t
			await joga(1.6)
			confere(c, t)
			if arg("saida", "") != "":
				root.get_texture().get_image().save_png("%s/%s_%dx%d.png" % [arg("saida", ""), c, t.x, t.y])
	quit()
