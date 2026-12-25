# foto da luta em cada mundo. -- --saida=PASTA --mundos=1,2,3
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
	lista = Array(arg("mundos", "1,2,3,4").split(","))
	seed(7)
	root.size = Vector2i(480, 1040)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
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
		var w := int(lista[i])
		j.comecar_capitulo((w - 1) * 4 + int(arg("cap", "2"))); j.cena = {}
		j.essencia = 200
		var n: int = j.quadros.size()
		var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento"]
		for k in 5:
			j.quadros[(k * 3 + 1) % n] = {"id": ids[k], "nv": 1 + k % 5}
		j.msg_t = 0
		j.iniciar_onda()
		for _k in int(arg("passos", "260")):
			j.hp = j.hp_max
			j.atualizar(1.0 / 60.0)
			if j.estado != "onda":
				j.iniciar_onda()
		j.popup = {}
		return false
	if espera == 16:
		root.get_texture().get_image().save_png(arg("saida", "/tmp") + "/m%02d.png" % int(lista[i]))
		i += 1
		espera = 11
	return false
