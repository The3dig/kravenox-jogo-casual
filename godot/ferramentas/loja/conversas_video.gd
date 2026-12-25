# Grava conversas do livro para o vídeo (25/12). Quadros em 1080 x 1920, a 30 por segundo:
#   godot --path . --resolution 1080x1920 -s ferramentas/loja/conversas_video.gd -- --saida=PASTA --clipe=21:2-6 [--forma=3 --nv=4 --idioma=en]
# Cada clipe é capítulo:primeira-última fala (contando do zero). Os quadros vão para PASTA/cap21/0001.jpg...
extends SceneTree
var j
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + n + "="): return a.substr(n.length() + 3)
	return p
func _initialize() -> void:
	root.size = Vector2i(1080, 1920); seed(5); j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx.clear(); j.conta_pedida = true; j.popup = {}; j.prog["liberado"] = 76; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); j.prog["irmaos"] = {}; j.prog["irmaos_aviso"] = []; j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true
	var nv := {}
	for n in j.NOVIDADES: nv[n["id"]] = true
	j.prog["novidades"] = nv
	for h in j.IRMAOS: j.prog["irmaos"][h["id"]] = {"f": int(arg("forma", "3")), "m": 1, "v": 0, "c": 0, "p": 0, "s": 0}
	for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(arg("nv", "4"))
	for item in arg("clipe", "21:2-6").split(","):
		var v: PackedStringArray = item.split(":"); var a := int(v[1].split("-")[0]); var b := int(v[1].split("-")[-1]); var pasta := "%s/cap%s" % [arg("saida", "/tmp"), v[0]]; DirAccess.make_dir_recursive_absolute(pasta); var q := 0
		j.tela = "jogo"; j.t_tela = 9.0; j.capitulo = int(v[0]); j.abrir_cena(int(v[0]), true); j.cena["rever"] = false; j.set_process(false)
		for k in a:
			j.cena["i"] = k; j.cena["t"] = 0.0
			for _f in 45: j.andar_cena(1.0 / 30.0)
		if a > 0: j.cena["tt"] = 0.0
		for i in range(a, b + 1):
			j.cena["i"] = i; j.cena["t"] = 0.0; var dura: float = 1.05 + j.texto_cena(i).length() * 0.050
			for _f in int(dura * 30):
				j.andar_cena(1.0 / 30.0); j.tempo += 1.0 / 30.0; j.queue_redraw(); await process_frame; await RenderingServer.frame_post_draw; q += 1; root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [pasta, q], 0.92)
		j.cena = {}; j.set_process(true); print(pasta, " ", q)
	quit()
