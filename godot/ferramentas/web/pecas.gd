# Fotografa as peças da tela de título, com fundo transparente, para a tela de carregamento
# do site ser igual à do jogo. Depois: python3 pecas.py PASTA
# xvfb-run -s "-screen 0 1000x2200x24" godot --path . --resolution 960x2080 -s ferramentas/web/pecas.gd -- --saida=PASTA
extends SceneTree
func _initialize() -> void:
	var S := "/tmp"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--saida="): S = a.substr(8)
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	j.set_script(load("res://ferramentas/web/pecas_no.gd")); root.add_child(j); root.transparent_bg = true
	await process_frame; await process_frame
	j.ligar_som(false); j.prog["skin"] = ""; j.prog["liberado"] = 1
	for q in [["fundo", "pt"], ["logo", "pt"], ["logo", "en"], ["figura", "pt"], ["barra", "pt"]]:
		j.peca = q[0]; j.idioma = q[1]; j.tempo = 0.0
		for k in 3: j.tempo = 0.0; await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s-%s.png" % [S, q[0], q[1]])
	print("PECAS prontas · ALT ", j.ALT, " · tela ", root.size, " · escala ", j.scale, " · pos ", j.pos_tela); quit()
