# Grava uma luta só com monstros que marcham, para ver o andar deles.  godot --path . --resolution 540x1170 -s ferramentas/testes/marcha.gd -- --saida=PASTA
extends SceneTree
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + n + "="): return a.substr(n.length() + 3)
	return p
func _initialize() -> void:
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j); await process_frame; await process_frame
	seed(4); j.idioma = "pt"; j.ligar_som(false); j.conta_pedida = true; j.popup = {}; j.prog["liberado"] = 76; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); j.prog["irmao"] = "ninguem"; j.prog["tutorial"] = true
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv
	for q in j.MONSTROS: j.prog["vistos"][q] = true
	j.comecar_capitulo(18); j.cena = {}; j.pagina = {}; j.escolha = {}; j.set_process(false); j.quadros[0] = {"id": "cristal", "nv": 1}; j.quadros[6] = {"id": "cristal", "nv": 1}; j.onda = 1; j.iniciar_onda(); print("estado ", j.estado); j.fila = []; j.monstros = []; j.msg_t = 0.0; j.t_tela = 9.0
	seed(9)
	for c in [["semrosto", Vector2(400, 235)], ["sentinela", Vector2(20, 260)], ["soldado", Vector2(20, 600)], ["coisa", Vector2(410, 620)]]: j.criar_monstro(c[0], c[1])
	for m in j.monstros: m["traco"] = ""; m["vel"] = float(m["vel"]) * 1.0
	DirAccess.make_dir_recursive_absolute(arg("saida", "/tmp"))
	for q in 165:
		j.hp = j.hp_max; j.msg_t = 0.0; j.atualizar(1.0 / 30.0); j.tempo += 1.0 / 30.0; j.popup = {}; j.escolha = {}; j.queue_redraw(); await process_frame; await RenderingServer.frame_post_draw
		root.get_texture().get_image().get_region(Rect2i(0, 120, 540, 640)).save_jpg("%s/%04d.jpg" % [arg("saida", "/tmp"), q + 1], 0.93)
	quit()
