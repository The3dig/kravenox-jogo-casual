# Fotos da abertura animada. -- --saida=P --idioma=pt --tempos=0.8,2.5,...
extends SceneTree
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="): return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	var S := arg("saida", "/tmp"); seed(7)
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx = {}; j.ligar_som(false); j.prog["cine"] = 0
	j.comecar_cine()
	for k in 40: j.cine["t"] = 1.0; await process_frame     # carrega as artes e as letras
	for x in arg("tempos", "0.8,1.2,2.0,2.8,3.2,3.6,4.2,5.5,5.68,6.4,6.95,7.6,8.2,8.9,9.45,10.2,11.1,12.0,12.55,12.8,13.3,14.4,15.1,15.7,16.0,17.5").split(","):
		j.cine["t"] = float(x); j.cine["i"] = 99; j.tempo = float(x); j.tremor = 0.0
		await process_frame; j.cine["t"] = float(x)
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%05d.png" % [S, int(float(x) * 1000)])
	print("FOTOS prontas"); quit()
