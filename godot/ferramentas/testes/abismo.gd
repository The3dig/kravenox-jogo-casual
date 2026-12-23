# Partidas de Abismo de robô. -- --robo --caps=20,60 --vezes=4
extends SceneTree
var j
var fila := []
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	j.set_process(false)
	for c in arg("caps", "20,60").split(","):
		for v in int(arg("vezes", "4")):
			fila.append([int(c), v])
func _process(_d: float) -> bool:
	if fila.is_empty():
		quit()
		return false
	var c: int = fila[0][0]
	seed(c * 1000 + fila[0][1] * 7 + int(arg("semente", "1")) * 101)
	j.prog["liberado"] = maxi(c, 8)
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = m["max"]
	j.prog.erase("partida")
	j.comecar_abismo()
	var n := 0
	while j.estado != "derrota" and n < 60 * 60 * 90:
		n += 1
		if j.estado == "loja" or not j.escolha.is_empty() or (j.estado == "onda" and j.furia >= 100.0):
			j.passo_robo()
		j.atualizar(1.0 / 60.0)
	print("ABI %d %d %d" % [c, j.onda, int(j.dano_partida)])
	fila.pop_front()
	return false
