# Fotos de lutas em capítulos escolhidos. -- --saida=P --caps=5,18,34 [--alt=820] [--seg=9]
extends SceneTree
var j
var caps := []
var i := -1
var esp := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	root.size = Vector2i(480, int(arg("alt", "820")))
	for c in arg("caps", "5").split(","):
		caps.append(int(c))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func _process(_d: float) -> bool:
	esp += 1
	if esp < 10:
		return false
	esp = 0
	if i >= 0:
		root.get_texture().get_image().save_png("%s/luta_%02d.png" % [arg("saida", "/tmp"), caps[i]])
	i += 1
	if i >= caps.size():
		quit()
		return false
	seed(caps[i] * 31)
	j.idioma = arg("idioma", "pt")
	j.ligar_som(false)
	j.conta_pedida = true
	j.prog["liberado"] = 76
	j.prog.erase("partida")
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = int(m["max"]) / 3
	j.comecar_capitulo(caps[i]); j.cena = {}; j.pagina = {}
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 5 != 4:
			j.quadros[k] = {"id": ids[k % 8], "nv": 1 + k % 3}
	j.onda = 3
	j.escolha = {}
	j.iniciar_onda()
	var n := int(float(arg("seg", "7")) * 60)
	for q in n:
		j.hp = maxf(j.hp, j.hp_max * 0.6)
		for m in j.monstros:
			if m["chefe"]:
				m["hp"] = maxf(m["hp"], m["hp_max"] * 0.55)
				if q == n - 40:
					m["t_poder"] = 0.0
		if j.estado == "onda":
			j.atualizar(1.0 / 60.0)
	j.t_tela = 5.0
	j.msg_t = 0.0
	return false
