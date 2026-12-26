# Passa por tudo que usa internet com o servidor_maluco.py respondendo qualquer coisa. Não pode dar erro de script nem estragar o progresso.
#   python3 ferramentas/testes/servidor_maluco.py 8797 & godot --headless --path godot -s ferramentas/testes/internet_ruim.gd -- --servidor-duelo=ws://127.0.0.1:8797 [--voltas=60] [--semente=1]
extends SceneTree
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	seed(int(arg("semente", "1")))
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 6:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	j.prog["liberado"] = 30
	for c in range(1, 30):
		j.prog["feitos"][str(c)] = true
	j.prog["fragmentos"] = 777
	j.prog["conta"] = "Ana"
	j.prog["nome_duelo"] = "Ana"
	j.prog["token"] = "t"
	j.prog["ordem"] = "ABCDE"
	var t0 := Time.get_ticks_msec()
	var voltas := 0
	var ruins := 0
	while voltas < int(arg("voltas", "80")) and Time.get_ticks_msec() - t0 < 45000:
		voltas += 1
		j.popup = {}
		j.perfil_aberto = {}
		match randi() % 9:
			0:
				j.ir_para("ranking")
				j.rank["cat"] = ["poder", "abismo", "colosso", "duelo"].pick_random()
				j.carregar_ranking()
			1:
				j.prog["ordem"] = "ABCDE"
				j.ir_para("ordem")
				j.carregar_ordem()
			2:
				j.ir_para("ranking")
				j.abrir_perfil("Ana")
			3:
				j.ir_para("sugestoes")
				j.carregar_sugestoes()
			4:
				j.prog["token"] = "t"
				j.subir_save(true)
			5:
				j.prog["token"] = "t"
				j.baixar_save(false)
			6:
				j.ir_para("inicio")
				j.verificar_ultrapassagem()
			7:
				j.enviar_recorde("abismo", 1000 + randi() % 9999)
				j.reenviar_pendentes()
			8:
				j.ir_para("online")
		for _i in 10 + randi() % 14:
			j.queue_redraw()
			await process_frame
		if not j.prog["feitos"] is Dictionary or int(j.prog["liberado"]) < 30 or int(j.prog["fragmentos"]) < 0 or not j.prog["melhorias"] is Dictionary:
			ruins += 1
			print("PROGRESSO ESTRAGADO na volta %d: %s" % [voltas, str(j.prog).left(300)])
			break
	print("INTERNET RUIM fim: %d voltas, progresso estragado %d, cap %d, frag %s" % [voltas, ruins, int(j.prog["liberado"]), str(j.prog["fragmentos"])])
	quit()
