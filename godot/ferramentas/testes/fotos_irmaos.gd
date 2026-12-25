# fotos do módulo dos irmãos. -- --saida=PASTA --cenas=tela:lyra:3,inicio:thornox:10,mapa:lyra:5,trava:lyra,popup:lyra:4,janela:lyra
extends SceneTree
var j
var i := 0
var espera := 0
var lista := []
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	lista = Array(arg("cenas", "tela:lyra:3").split(","))
	seed(7)
	root.size = Vector2i(int(arg("larg", "480")), int(arg("alt", "1040")))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func ajusta(id: String, n: int, lib := 40) -> void:
	j.prog["liberado"] = lib
	for c in range(1, lib):
		j.prog["feitos"][str(c)] = true
	j.prog["irmao"] = id
	j.prog["irmaos"] = {"lyra": {"f": 4, "m": 1, "v": 5, "p": 60}, "seraphyne": {"f": 2, "m": 1, "v": 1}, "thornox": {"f": 6, "m": 1, "v": 9, "p": 120, "c": 14}}
	j.prog["irmaos"][id]["f"] = n
	j.prog["irmaos_ini"] = true
	j.prog["irmaos_aviso"] = []
	j.prog["notas_vistas"] = j.NOTAS_VERSAO
	j.idioma = arg("idioma", "pt")
	j.cache_tx.clear()
func _process(_d: float) -> bool:
	espera += 1
	if espera < 12:
		return false
	if espera == 12:
		if i >= lista.size():
			quit()
			return true
		j.popup = {}
		j.prog.erase("partida")
		j.irmao_janela = false
		var c: Array = lista[i].split(":")
		var id: String = c[1] if c.size() > 1 else "lyra"
		var n := int(c[2]) if c.size() > 2 else 1
		ajusta(id, n, 8 if c[0] == "trava" else 40)
		match c[0]:
			"tela", "trava":
				j.irmao_sel = id
				j.irmao_ver = int(c[3]) if c.size() > 3 else 0
				j.ir_para("irmaos")
			"janela":
				j.irmao_sel = id
				j.ir_para("irmaos")
				j.prog["irmaos"][id]["m"] = 0
				j.irmao_janela = true
			"popup":
				j.irmao_sel = id
				j.ir_para("irmaos")
				j.prog["irmaos_aviso"] = [[id, n]]
			"fim":
				j.comecar_irmaos(id)
				j.prog["irmaos"][id]["m"] = 0
				j.onda = 4
				j.fim_capitulo(true)
				j.estado = "vitoria"
				j.t_fim = 2.0
			"modos":
				j.ir_para("modos")
			"notas":
				j.prog["notas_vistas"] = "2026-12-23m"
				j.prog["irmaos_ini"] = false
				j.ir_para("inicio")
			"inicio":
				j.ir_para("inicio")
				j.popup = {}
			"mapa", "luta":
				if c[0] == "mapa":
					j.comecar_irmaos(id)
				else:
					j.comecar_capitulo(int(c[3])); j.cena = {}
				j.essencia = 200
				var q: int = j.quadros.size()
				var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "escudo"]
				for k in 6:
					j.quadros[(k * 3 + 1) % q] = {"id": ids[k], "nv": 2 + k % 4}
				j.msg_t = 0
				j.iniciar_onda()
				for _k in int(arg("passos", "330")):
					j.hp = j.hp_max * 0.8
					j.atualizar(1.0 / 60.0)
					if j.estado != "onda":
						j.iniciar_onda()
				if c.size() > 4 or c[0] == "mapa":
					j.poder_irmao(j.irmao_atual())
					for _k in 6:
						j.atualizar(1.0 / 60.0)
				j.fala_irmao("chefe")
				j.popup = {}
		return false
	if espera == (40 if lista[i].begins_with("popup") or lista[i].begins_with("notas") else 17):
		root.get_texture().get_image().save_png(arg("saida", "/tmp") + "/%02d.png" % (i + int(arg("de", "0"))))
		i += 1
		espera = 11
	return false
