# Sessão longa: dá voltas por todas as telas, lutas e modos e mede a memória no fim de cada volta. Se crescer sempre, tem vazamento.
#   (com tela virtual, para contar as imagens de verdade) -- [--voltas=7]
extends SceneTree
var j
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func quadros(n: int, passos := 0) -> void:
	for _i in n:
		for _k in passos:
			if j.tela == "especial":
				j.atualizar_esp(1.0 / 60.0)
			elif j.tela == "jogo" and j.estado == "onda":
				j.atualizar(1.0 / 60.0)
			j.hp = maxf(j.hp, j.hp_max * 0.5)
		await process_frame
func _initialize() -> void:
	root.size = Vector2i(480, 900)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 6:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	var d: Dictionary = j.progresso_maximo(j.prog.duplicate(true))
	for k in d:
		j.prog[k] = d[k]
	j.prog.erase("partida")
	var t0 := Time.get_ticks_msec()
	for v in int(arg("voltas", "7")):
		seed(5)
		for t in ["inicio", "mundos", "melhorias", "acampamento", "modos", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "missoes", "pactos", "grimorio", "cronicas", "ecos", "loja", "jogos", "colecao", "passe", "evento", "ajustes", "online", "ranking"]:
			j.popup = {}
			j.fila_avisos.clear()
			j.ir_para(t)
			await quadros(5)
			if t == "loja":
				for r in 6:
					j.rol_por(j.rol_ver() + 300.0)
					await quadros(2)
		for c in [3, 22, 47, 70]:
			j.comecar_capitulo(c)
			await quadros(2)
			j.cena = {}
			j.pagina = {}
			j.escolha = {}
			for k in j.ANEL.size():
				if j.terreno[k] != "maldita":
					j.quadros[k] = {"id": ["garras", "raio", "espinhos", "rasgo", "esmagamento"][k % 5], "nv": 3}
			j.onda = 3
			j.iniciar_onda()
			await quadros(14, 8)
		for m in ["horda", "cacada", "refugio", "colosso"]:
			j.tela = "inicio"
			j.comecar_modo(m)
			j.escolha = {}
			await quadros(12, 8)
		print("VAZA volta %d (%.0f s) · memória %.1f MB · objetos %d · recursos %d · nós %d · imagens %.1f MB · efeitos %d textos %d" % [v + 1, (Time.get_ticks_msec() - t0) / 1000.0, OS.get_static_memory_usage() / 1048576.0,
			Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, j.efeitos.size(), j.textos.size()])
	quit()
