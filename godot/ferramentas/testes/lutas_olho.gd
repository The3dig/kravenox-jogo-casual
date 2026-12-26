# Joga pedaços de lutas (capítulos, irmãos e modos) com o painel sendo conferido pelo olho. -- --caps=1,5,9 --idioma=pt [--modos=1] [--alt=820]
extends SceneTree
var j
var erros := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func quadros(n: int, passos := 3) -> void:
	for q in n:
		for _k in passos:
			if j.estado == "onda" or j.tela == "especial":
				j.atualizar(1.0 / 60.0)
		j.queue_redraw()
		await process_frame
func _initialize() -> void:
	root.size = Vector2i(480, int(arg("alt", "820")))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	await process_frame
	await process_frame
	j.idioma = arg("idioma", "pt")
	j.ligar_som(false)
	j.conta_pedida = true
	j.prog["liberado"] = 76
	j.prog.erase("partida")
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = int(m["max"]) / 3
	if arg("caps", "") != "":
		for c in arg("caps", "").split(","):
			await capitulo(int(c))
	if arg("modos", "") != "":
		for m in arg("modos", "").split(","):
			await modo(m)
	print("LUTAS fim · avisos %d" % j.ol_visto.size())
	quit()
func capitulo(cap: int) -> void:
	seed(cap * 31)
	j.popup = {}
	j.comecar_capitulo(cap)
	j.cena = {}
	j.pagina = {}
	await quadros(35)
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 5 != 4:
			j.quadros[k] = {"id": ids[k % 8], "nv": 1 + k % 3}
	await quadros(35)
	for o in [1, 3, 6, 9]:
		j.onda = o - 1
		j.escolha = {}
		j.pagina = {}
		if j.estado != "loja":
			j.estado = "loja"
		j.iniciar_onda()
		await quadros(45, 6)
		# chefe com vida para a barra aparecer
		for m in j.monstros:
			if m["chefe"]:
				m["hp"] = maxf(m["hp"], m["hp_max"] * 0.6)
		j.hp = j.hp_max * 0.4
		await quadros(35)
		if o == 3:
			j.pausado = true
			await quadros(35, 0)
			j.pausado = false
		j.monstros.clear()
		j.fila.clear()
		await quadros(35)
	print("LUTAS cap %d ok, estado %s" % [cap, j.estado])
func modo(id: String) -> void:
	j.popup = {}
	j.tela = "inicio"
	j.comecar_modo(id)
	for v in 14:
		await quadros(40, 6)
		if not j.escolha.is_empty():
			await quadros(35, 0)
			j.escolha = {}
		if j.esp.get("fim", "") != "":
			break
		j.hp = maxf(j.hp, j.hp_max * 0.35)
		j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.35)
	if j.esp.get("fim", "") == "":
		j.terminar_modo(true)
	await quadros(60)
	print("LUTAS modo %s fim %s" % [id, j.esp.get("fim", "?")])
