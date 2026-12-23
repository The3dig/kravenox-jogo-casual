# Custo por quadro (processamento + comandos de desenho) numa luta cheia e em telas de menu.
extends SceneTree
var j
var fase := -1
var n := 0
var t0 := 0
var casos := ["luta", "inicio", "kravenox", "mundos", "loja"]
func _initialize() -> void:
	seed(3)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func _process(_d: float) -> bool:
	if n == 0:
		if fase >= 0:
			print("CUSTO %s: %.2f ms por quadro" % [casos[fase], (Time.get_ticks_usec() - t0) / 400.0 / 1000.0])
		fase += 1
		if fase >= casos.size():
			quit()
			return false
		j.conta_pedida = true
		j.popup = {}
		if casos[fase] == "luta":
			j.prog["liberado"] = 40
			j.comecar_capitulo(39)
			var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
			for k in j.ANEL.size():
				j.quadros[k] = {"id": ids[k % 8], "nv": 2}
			j.onda = 3
			j.escolha = {}
			j.iniciar_onda()
			for q in 500:
				j.hp = j.hp_max
				j.atualizar(1.0 / 60.0)
		else:
			j.ir_para(casos[fase])
			j.popup = {}
			j.t_tela = 5.0
		n = 440
	if n == 400:
		t0 = Time.get_ticks_usec()
	if casos[fase] == "luta":
		j.hp = j.hp_max
		j.estado = "onda"
		for m in j.monstros:
			m["hp"] = m["hp_max"]
	n -= 1
	return false
