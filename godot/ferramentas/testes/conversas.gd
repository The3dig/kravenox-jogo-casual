# Confere as conversas do livro (25/12): as 76 cabem na tela em português e em inglês, todo mundo tem rosto e nome, abrem uma
# vez só, dá para pular, rever nas Crônicas e desligar, e progresso estragado não derruba nada.
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		if ruim < 40: print("FALHOU: ", nome, " · ", extra)
func toca(p: Vector2) -> void:
	var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true; ev.position = j.get_global_transform_with_canvas() * p
	j._unhandled_input(ev)
func zera(lib: int) -> void:
	j.popup = {}; j.modo = "normal"; j.robo = false; j.cena = {}; j.pagina = {}; j.idioma = "pt"
	for k in ["partida", "irmaos_aviso", "raiva"]: j.prog.erase(k)
	j.prog["liberado"] = lib; j.prog["feitos"] = {}; j.prog["cena_ate"] = 0; j.prog["cenas"] = true; j.prog["paginas"] = {}; j.prog["tutorial"] = true
	for c in range(1, lib): j.prog["feitos"][str(c)] = true
func passa_ate_o_fim() -> int:
	var n := 0
	while not j.cena.is_empty() and n < 60:
		j.andar_cena(0.5); j.passar_cena(); n += 1
	return n
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.ligar_som(false); j.conta_pedida = true; seed(5)
	# ---- os textos: 76 capítulos, dois idiomas, três alturas de tela
	var gente := {}; var usadas := {}
	for c in range(1, 77):
		var f: Array = j.falas_da_cena(c); ve("capítulo %d tem de 4 a 8 falas" % c, f.size() >= 4 and f.size() <= 8, f.size())
		var en: Array = j.cenas_livro_en.get("falas", {}).get(str(c), []); ve("capítulo %d em inglês" % c, en.size() == f.size() and en.all(func(x): return str(x).strip_edges() != ""), [en.size(), f.size()])
		for x in f: gente[x[0]] = true; ve("fala inteira cap. %d" % c, x.size() == 2 and str(x[1]).length() > 1 and not "[" in str(x[1]) and not "|" in str(x[1]), x)
	for alt in [820.0, 900.0, 1040.0]:
		for id in ["pt", "en"]:
			for c in range(1, 77):
				j.abrir_cena(c, true); j.idioma = id
				for i in j.cena["falas"].size():
					var y: float = alt * 0.765; var tam := 25; var l: Array = j.linhas_do_texto(j.texto_cena(i), j.LARG - 76, tam)
					while tam > 17 and l.size() > int((alt - 58.0 - (y + 72.0)) / (tam * 1.3)) + 1: tam -= 1; l = j.linhas_do_texto(j.texto_cena(i), j.LARG - 76, tam)
					ve("cabe cap. %d fala %d %s %d" % [c, i + 1, id, int(alt)], tam >= 19 and l.size() <= int((alt - 58.0 - (y + 72.0)) / (tam * 1.3)) + 1, [tam, l.size()])
					for t in l: ve("linha cabe cap. %d" % c, j.fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x <= j.LARG - 60, t)
	j.idioma = "pt"
	# ---- quem fala: rosto, medida e nome nos dois idiomas
	for q in gente:
		if q in ["n", "Uma Voz"]: continue
		ve("tem rosto: " + q, j.CENA_GENTE.has(q), q)
		if not j.CENA_GENTE.has(q): continue
		var g: Array = j.CENA_GENTE[q]; j.adiantar_figura_cena(q); usadas[g[1]] = true
		if g[0] in ["arte", "solta"]: ve("figura: " + q, j.arte_cena(g[1]) != null and j.arte_cena(g[1]).get_width() > 150, g)
		if g[0] == "arte": var r: Rect2 = j.medida_gente(g[1]); ve("medida: " + q, j.ret_gente.has(g[1]) and r.size.x > 120 and r.position.y < -350 and r.end.y > -140 and absf(r.get_center().x) < 90, r)
		j.idioma = "en"; var n: String = j.nome_cena(q); j.idioma = "pt"; ve("nome em inglês: " + q, n != "" and (n != j.CENA_NOME.get(q, q) or q in ["K", "T", "L", "S", "E", "A", "Lira", "Arkan", "Liora", "Aveline", "Azul"]), n)
	for m in j.CENA_MUDA:
		usadas[m[2]] = true; ve("mudança de aparência: " + m[2], j.CENA_GENTE.has(m[0]) and j.arte_cena(m[2]).get_width() > 150 and j.ret_gente.has(m[2]))
		j.abrir_cena(int(m[1]), true); ve(m[2] + " a partir do cap. %d" % m[1], j.gente_cena(m[0])[1] == m[2]); j.abrir_cena(int(m[1]) - 1, true); ve(m[2] + " antes não", j.gente_cena(m[0])[1] != m[2]); j.cena = {}
	for f in DirAccess.get_files_at("res://assets/cenas"): if f.ends_with(".png.import"): ve("figura usada: " + f, usadas.has(f.trim_suffix(".png.import")), f)
	# ---- abre uma vez, na ordem certa, e volta para a luta
	for c in [1, 2, 5, 6, 21, 37, 60, 76]:
		zera(c); j.comecar_capitulo(c); var mundo_novo: bool = (c - 1) % 4 == 0
		ve("cap. %d começa pela página do mundo ou pela conversa" % c, (not j.pagina.is_empty()) == mundo_novo and j.cena.is_empty() == mundo_novo, [j.pagina.is_empty(), j.cena.is_empty()])
		if mundo_novo: j.pagina["t"] = 99.0; j.virar_pagina()
		ve("cap. %d abre a conversa" % c, not j.cena.is_empty() and int(j.cena["cap"]) == c and j.pagina.is_empty())
		var falas: int = j.cena["falas"].size()
		var n := passa_ate_o_fim(); ve("cap. %d termina em %d toques" % [c, falas * 2], n <= falas * 2 + 1 and j.cena.is_empty(), n); ve("cap. %d volta para a loja" % c, j.tela == "jogo" and j.estado == "loja" and j.msg != "")
		ve("cap. %d marcou como vista" % c, int(j.prog["cena_ate"]) == c); j.comecar_capitulo(c); ve("cap. %d não repete" % c, j.cena.is_empty() and j.pagina.is_empty())
	# ---- toque de verdade na tela, Pular, voltar do celular
	zera(6); j.comecar_capitulo(6); j.andar_cena(0.1); toca(Vector2(200, 700)); ve("toque que sobrou não passa", float(j.cena["t"]) < 1.0 and int(j.cena["i"]) == 0)
	j.andar_cena(0.4); toca(Vector2(200, 700)); ve("primeiro toque mostra a frase inteira", float(j.cena["t"]) > 50.0 and int(j.cena["i"]) == 0); toca(Vector2(200, 700)); ve("segundo toque passa", int(j.cena["i"]) == 1)
	toca(j.ret_pular_cena().get_center()); ve("Pular fecha", j.cena.is_empty() and int(j.prog["cena_ate"]) == 6); j.quadros[0] = {"id": "garras", "nv": 1}; j.iniciar_onda(); ve("a luta começa depois", j.estado == "onda")
	zera(7); j.comecar_capitulo(7); j.voltou_em = -9999; j.voltou_quadro = -99; j.voltar_do_aparelho(); ve("voltar do celular fecha a conversa e não sai da luta", j.cena.is_empty() and j.tela == "jogo" and not j.pausado)
	# ---- quem pula três seguidas fica sabendo, uma vez só, que dá para desligar
	j.cenas_puladas = 0; j.prog.erase("cena_dica"); var avisos := []
	for c in [10, 11, 12, 14, 15, 16]: zera(c); j.comecar_capitulo(c); j.andar_cena(0.5); toca(j.ret_pular_cena().get_center()); avisos.append("Ajustes" in j.msg)
	ve("aviso de desligar só na terceira", avisos == [false, false, true, false, false, false], avisos); j.prog.erase("cena_dica"); j.cenas_puladas = 2; zera(18); j.comecar_capitulo(18); passa_ate_o_fim(); ve("quem lê até o fim zera a conta", j.cenas_puladas == 0 and not "Ajustes" in j.msg)
	# ---- quando não abre
	zera(10); j.prog["cenas"] = false; j.comecar_capitulo(10); ve("desligada não abre", j.cena.is_empty()); j.prog["cenas"] = true
	zera(10); j.modo = "pesadelo"; j.comecar_capitulo(5); ve("Pesadelo não abre", j.cena.is_empty()); zera(10); j.comecar_capitulo(4); ve("capítulo já vencido não abre", j.cena.is_empty()); zera(10); j.robo = true; j.comecar_capitulo(10); ve("robô não abre", j.cena.is_empty()); j.robo = false
	zera(10); j.prog["cena_ate"] = 30; j.comecar_capitulo(10); ve("quem já viu não vê de novo", j.cena.is_empty())
	zera(12); j.comecar_capitulo(12); passa_ate_o_fim(); j.quadros[0] = {"id": "garras", "nv": 1}; j.onda = 4; j.salvar_partida(); j.prog["cena_ate"] = 0; j.comecar_capitulo(12); ve("partida retomada não abre", j.onda == 4 and j.cena.is_empty(), j.onda)
	# ---- Crônicas e Ajustes
	zera(20); j.ir_para("cronicas"); j.popup = {}; j.cron_cap = 9; j.prog["cena_ate"] = 3; j.clique_menu(j.botoes_menu()["cr_cena"].get_center()); ve("Crônicas: rever", not j.cena.is_empty() and int(j.cena["cap"]) == 9 and j.cena["rever"]); passa_ate_o_fim(); ve("rever não muda o que já foi visto", int(j.prog["cena_ate"]) == 3 and j.tela == "cronicas")
	j.ir_para("ajustes"); j.popup = {}; j.clique_menu(j.botoes_menu()["cenas"].get_center()); ve("Ajustes desliga", not j.cenas_ligadas()); j.clique_menu(j.botoes_menu()["cenas"].get_center()); ve("Ajustes liga", j.cenas_ligadas())
	var b: Dictionary = j.botoes_menu(); var linhas := ["musica", "efeitos", "vibracao", "cenas", "idioma", "conta_aj"]
	for i in linhas.size() - 1: ve("Ajustes: %s não encosta em %s" % [linhas[i], linhas[i + 1]], b[linhas[i]].end.y <= b[linhas[i + 1]].position.y, [b[linhas[i]], b[linhas[i + 1]]])
	ve("Crônicas: botões separados", b["cr_rpg"].end.y <= b["cr_cena"].position.y and not b["cr_cena"].intersects(b["cr_ant"]) and not b["cr_cena"].intersects(b["cr_prox"]), [b["cr_rpg"], b["cr_cena"]])
	ve("o convite acha o RPG", j.JOGOS_NOSSOS.any(func(g): return str(g["url"]).ends_with("/rpg/")))
	# ---- progresso estragado e arquivo faltando
	for v in [null, "abc", -5, 1e12, [], {}, true, "7"]:
		zera(8); j.prog["cena_ate"] = v; j.comecar_capitulo(8); passa_ate_o_fim(); ve("cena_ate estragado: %s" % str(v), j.tela == "jogo" and j.cena.is_empty())
	for v in [null, "abc", 0, [], {}]: zera(8); j.prog["cenas"] = v; j.cenas_ligadas(); j.comecar_capitulo(8); passa_ate_o_fim(); ve("cenas estragado: %s" % str(v), j.cena.is_empty())
	zera(8); j.cenas_livro = {"-": []}; j.comecar_capitulo(8); ve("sem o arquivo das falas, o jogo segue", j.cena.is_empty() and j.tela == "jogo"); j.cenas_livro = {}
	j.abrir_cena(3, true); passa_ate_o_fim(); ve("as figuras saem da memória no fim", j.tex_cena.is_empty())
	print("%d certos, %d errados" % [ok, ruim]); quit(1 if ruim else 0)
