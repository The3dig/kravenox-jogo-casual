# Os quadros das Crônicas e os cartazes da lista de mundos (25/12): a própria tela das Crônicas, sem os textos, fotografada
# capítulo por capítulo. O Kravenox e a família aparecem na forma que costumam ter naquela altura da história.
#   godot --path . --resolution 1080x2340 -s ferramentas/loja/quadros.gd -- --saida=PASTA [--caps=1,2,3]
# Depois: python3 ferramentas/loja/quadros.py PASTA
extends SceneTree
var j
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + n + "="): return a.substr(n.length() + 3)
	return p
func _initialize() -> void:
	root.size = Vector2i(int(arg("larg", "1080")), int(arg("larg", "1080")) * 13 / 6); seed(7); DirAccess.make_dir_recursive_absolute(arg("saida", "/tmp")); j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	for _i in 6: await process_frame
	j.idioma = "pt"; j.ligar_som(false); j.conta_pedida = true; j.popup = {}; j.prog["skin"] = ""; j.prog["liberado"] = 76; j.prog["tutorial"] = true; j.cron_limpa = true
	for c in range(1, 77): j.prog["feitos"][str(c)] = true
	var medida := {}
	for c in Array(arg("caps", ",".join(range(1, 77).map(func(x): return str(x)))).split(",")).map(func(x): return int(x)):
		var alvo := clampi(int((c - 1) / 11.0), 0, 6)
		for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = 0
		while j.forma_atual() < alvo:
			for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(j.prog["melhorias"][m["id"]]) + 1
		j.prog["irmaos"] = {}
		for h in j.IRMAOS: j.prog["irmaos"][h["id"]] = {"f": clampi(1 + int((c - int(h["cap"])) / 12.0), 1, 6), "m": 1, "v": 5, "c": 0, "p": 0, "s": 0}
		j.ir_para("cronicas"); j.popup = {}; j.cron_cap = c; j.tempo = 3.0
		for _i in 14: await process_frame
		j.cron_t = 9.0; j.t_tela = 9.0; j.popup = {}; await process_frame; await process_frame; await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%02d.jpg" % [arg("saida", "/tmp"), c], 0.95)
		# onde ficou a imagem: o pé e a altura das figuras, na conta da tela
		var linhas: Array = j.linhas_do_texto("“" + j.trecho(c) + "”", j.LARG - 52, 18); var tam := 18
		while tam > 14 and linhas.size() > 5: tam -= 1; linhas = j.linhas_do_texto("“" + j.trecho(c) + "”", j.LARG - 52, tam)
		var chao: float = j.y_cronica("ver") - 14.0 - linhas.size() * tam * 1.32 - 36.0 + 14.0
		medida[str(c)] = [chao, minf((chao - j.TOPO_MUNDOS - 2.0) / 1.10, 432.0), j.TELA.position.y, j.TELA.size.y, j.cron_ordem]
	var f := FileAccess.open(arg("saida", "/tmp") + "/medida.json", FileAccess.WRITE); f.store_string(JSON.stringify(medida)); f.close(); print("fotos: ", medida.size()); quit()
