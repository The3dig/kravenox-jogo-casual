# Fotos das formas do Kravenox. -- --saida=P --idioma=pt --nivel=60 --skin=ouro --telas=inicio,kravenox,formas,janela,nova,luta,titulo
extends SceneTree
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="): return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	var S := arg("saida", "/tmp"); seed(7); var nv := int(arg("nivel", "60")); var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx = {}; j.ligar_som(false); j.conta_pedida = true; j.ultrapassagem_vista = true
	j.prog = {"liberado": 30, "feitos": {}, "fragmentos": 320, "melhorias": {}, "vistos": {}, "bonus": {}, "notas_vistas": j.NOTAS_VERSAO, "festa_vista": j.festa_ano(), "cine": j.CINE, "conta": "Rone", "token": "x", "tutorial": true, "skin": arg("skin", "")}
	if arg("skin", "") != "": j.prog["compras"] = {"skin_" + arg("skin", ""): "bau"}
	for c in range(1, 30): j.prog["feitos"][str(c)] = true
	var nov := {}
	for x in j.NOVIDADES: nov[x["id"]] = true
	j.prog["novidades"] = nov
	var falta := nv - 1
	for m in j.MELHORIAS:
		var q := mini(falta, int(m["max"])); j.prog["melhorias"][m["id"]] = q; falta -= q
	j.lento = {}; j.cache_menu = {}; print("nível ", j.nivel_kravenox(), " forma ", j.forma_atual())
	for t in arg("telas", "inicio,kravenox,formas,janela,luta").split(","):
		j.popup = {}
		match t:
			"formas": j.ir_para("formas")
			"janela": j.ir_para("formas"); j.t_tela = 5.0; j.clique_menu(j.ret_forma(int(arg("ver", "9"))).get_center())
			"nova": j.ir_para("inicio"); j.popup = {"titulo": "NOVA FORMA!", "texto": "O corpo, a aura e a Fúria do Kravenox mudaram.", "forma": j.forma_atual()}
			"luta":
				j.comecar_capitulo(30); j.cena = {}; j.pagina = {}; var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
				for k in j.ANEL.size():
					if j.terreno[k] != "maldita" and k % 4 != 3: j.quadros[k] = {"id": ids[k % 8], "nv": 1 + k % 4}
				j.escolha = {}; j.iniciar_onda()
				for q in 60 * 5: j.hp = j.hp_max; j.atualizar(1.0 / 60.0)
			"titulo": j.ir_para("abertura"); j.t_tela = 5.0
			_: j.ir_para(t)
		j.t_tela = 5.0; j.tempo = 0.4
		for k in 5: await process_frame
		j.t_tela = 5.0; await process_frame
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-%02d.png" % [S, t, nv])
	print("FOTOS prontas"); quit()
