# Fotografa cada chefe e cada monstro dentro da luta. -- --saida=P [--quais=coisa,devorador,...,menores,colosso,bestiario,ficha_thornox] [--cap=76]
extends SceneTree
var j
var S := ""
const CAP := {"larvamae": 1, "coisa": 7, "semrosto": 17, "reivazio": 34, "caos": 43, "devorador": 45, "primeiro": 46, "thornox": 12}
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="): return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	S = arg("saida", "/tmp"); seed(7)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	for t in arg("quais", "larvamae,coisa,semrosto,reivazio,caos,devorador,primeiro,menores,colosso,bestiario").split(","):
		seed(11)
		j.idioma = arg("idioma", "pt"); j.cache_tx = {}; j.ligar_som(false); j.conta_pedida = true; j.popup = {}; j.pausado = false; j.skin_ganha_t = 0.0; j.escolha = {}; j.pagina = {}
		j.prog["liberado"] = 76; j.prog["fragmentos"] = 320; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano()
		for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"]) / 2
		var nv := {}
		for x in j.NOVIDADES: nv[x["id"]] = true
		j.prog["novidades"] = nv; j.prog.erase("partida")
		for q in j.MONSTROS: j.prog["vistos"][q] = true
		if t == "colosso":
			j.comecar_modo("colosso")
			for q in 60 * 9: j.hp = j.hp_max; j.atualizar_esp(1.0 / 60.0)
			if arg("furia", "") != "": j.esp["boss"]["hp"] = j.esp["boss"]["hp_max"] * 0.3
			for q in 600:
				var ok := false
				for a in j.esp["ataques"]:
					if a.get("fonte", "") == "punho" and a["t"] > 0.08 and a["t"] < 0.2: ok = arg("punho", "1") == "1"
				if arg("punho", "1") == "0" and j.esp["ataques"].all(func(a): return a.get("fonte", "") != "punho" or a["t"] > 0.6): ok = true
				if ok: break
				j.hp = j.hp_max; j.atualizar_esp(1.0 / 60.0)
		elif t == "bestiario":
			j.ir_para("bestiario"); j.t_tela = 9.0
		elif t.begins_with("ficha_"):
			j.ir_para("bestiario"); j.t_tela = 9.0; j.rol["bestiario"] = maxf(0.0, (j.ORDEM_BESTIARIO.find(t.substr(6)) / 2 - 2) * 154.0); await process_frame; j.clique_menu(j.ret_bicho(j.ORDEM_BESTIARIO.find(t.substr(6))).get_center())
		else:
			j.comecar_capitulo(int(arg("cap", str(CAP.get(t, 40))))); j.cena = {}; j.pagina = {}; j.escolha = {}
			var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
			for k in j.ANEL.size():
				if j.terreno[k] != "maldita" and k % 3 != 2: j.quadros[k] = {"id": ids[k % 8], "nv": 1 + k % 3}
			j.onda = j.FASES - 1; j.iniciar_onda(); j.fila = []; j.monstros = []
			if t in ["menores", "comuns"]:
				var ps := [Vector2(75, 200), Vector2(190, 185), Vector2(300, 190), Vector2(405, 215), Vector2(70, 330), Vector2(415, 340)]
				var ms := ["raiz", "eco", "fragmento", "soldado", "servo", "sentinela"] if t == "menores" else ["larva", "esfera", "verme", "sentinela", "larva", "verme"]
				for k in ms.size(): j.criar_monstro(ms[k], ps[k])
			else:
				j.criar_monstro(t, Vector2(240, 262))
				for k in 3: j.criar_monstro(["larva", "esfera", "verme"][k], Vector2(70 + k * 165, 420))
			j.msg_t = 0.0
			for q in 26:
				if q == 8 and arg("poder", "") != "": j.poder_do_chefe(j.monstros[0])
				j.hp = j.hp_max; j.atualizar(1.0 / 60.0)
			j.msg_t = 0.0
		j.queue_redraw(); await process_frame; await process_frame; await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [S, t])
	quit()
