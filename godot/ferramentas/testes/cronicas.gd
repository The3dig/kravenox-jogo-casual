# Confere o que entrou em 25/12 à noite: as Crônicas em quadros (76 capítulos, dois idiomas, três alturas, dedo e tira), a família
# correndo com as próprias pernas e o personagem de teste do dono (guarda, não manda nada para a internet e devolve o progresso igual).
#   godot --headless --path . -s ferramentas/testes/cronicas.gd [-- --parte=telas|corrida|teste]
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		if ruim < 40: print("FALHOU: ", nome, " · ", extra)
func dedo(tipo: String, p: Vector2) -> void:
	var g: Vector2 = j.get_global_transform_with_canvas() * p
	if tipo == "move":
		var m := InputEventMouseMotion.new(); m.position = g; m.button_mask = MOUSE_BUTTON_MASK_LEFT; j._unhandled_input(m); return
	var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = tipo == "baixa"; ev.position = g; j._unhandled_input(ev)
func toca(p: Vector2) -> void: dedo("baixa", p); dedo("sobe", p)
func arrasta(a: Vector2, b: Vector2) -> void:
	dedo("baixa", a)
	for k in 6: dedo("move", a.lerp(b, (k + 1) / 6.0))
	dedo("sobe", b)
func zera(lib: int) -> void:
	j.popup = {}; j.modo = "normal"; j.robo = false; j.cena = {}; j.pagina = {}; j.idioma = "pt"; j.cache_tx.clear(); j.prog.erase("partida"); j.prog.erase("teste_max")
	j.prog["liberado"] = lib; j.prog["feitos"] = {}; j.prog["tutorial"] = true; j.prog["convite_historia"] = true
	for c in range(1, lib + (1 if lib == 76 else 0)): j.prog["feitos"][str(c)] = true
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + n + "="): return a.substr(n.length() + 3)
	return p
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.ligar_som(false); j.conta_pedida = true; seed(5); j.apagar_saves(); j.carregar_progresso()
	var parte := arg("parte", "")
	if parte in ["", "telas"]: telas()
	if parte in ["", "corrida"]: corrida()
	if parte in ["", "teste"]: await teste()
	print("CRÔNICAS ", parte, ": ", ok, " certas, ", ruim, " erradas"); quit(1 if ruim > 0 else 0)
func telas() -> void:
	var tq: Texture2D = load("res://assets/cronicas/quadros.jpg"); ve("tira com os 76 quadros", tq.get_width() == 1344 and tq.get_height() == 1120, tq.get_size())
	for w in range(1, 20): j.tex_cartaz.clear(); j.mapa_quadro = -1; var tc: Texture2D = j.cartaz_do_mundo(w, true); j.mapa_quadro = -1; var tt: Texture2D = j.cartaz_do_mundo(w, false); ve("cartaz e paisagem do mundo %d" % w, tc != null and tc.get_width() == 880 and tt != null and tt.get_width() == 480)
	zera(76); j.ir_para("cronicas"); j.popup = {}
	for c in range(1, 77):
		j.cron_cap = c; j.cron_visto = 0; j.montar_elenco(c); ve("elenco cap. %d" % c, j.cron_ordem.size() >= 1 and j.cron_ordem.size() <= 3, j.cron_ordem)
		j.cap_figuras = c
		for q in j.cron_ordem:
			for _n in 3: j.adiantar_figura_cena(q)
			ve("figura pronta %s" % q, not j.adiantar_figura_cena(q)); ve("lugar na tela %s" % q, float(j.cron_elenco[q]["x0"]) > 0.2 and float(j.cron_elenco[q]["x0"]) < 0.8)
		j.cap_figuras = 0; ve("memória das figuras", j.tex_cena.size() <= 3, j.tex_cena.size())
	for alt in [820.0, 900.0, 1040.0]:
		j.ALT = alt; j.cache_menu = {}; var b: Dictionary = j.botoes_menu()
		ve("botões separados %d" % alt, not b["cr_cena"].intersects(b["cr_ant"]) and not b["cr_cena"].intersects(b["cr_prox"]) and not b["cr_serie"].intersects(b["cr_rpg"]) and b["cr_cena"].end.y < j.y_cronica("fita") - 8 and j.y_cronica("fita") + j.QUADRO.y + 8 < b["cr_rpg"].position.y and b["cr_rpg"].end.y <= alt - 82)
		for id in ["pt", "en"]:
			j.idioma = id; j.cache_tx.clear()
			for c in range(1, 77):
				var t := "“" + str(j.trecho(c)) + "”"; ve("trecho %d %s" % [c, id], t.length() > 20); var tam := 18; var l: Array = j.linhas_do_texto(t, j.LARG - 52, tam)
				while tam > 14 and l.size() > 5: tam -= 1; l = j.linhas_do_texto(t, j.LARG - 52, tam)
				ve("texto cabe %d %s" % [c, id], l.size() <= 5, [tam, l.size()]); var tit: float = j.y_cronica("ver") - 14.0 - l.size() * tam * 1.32 - 36.0
				ve("sobra imagem %d %d" % [alt, c], tit - j.TOPO_MUNDOS > (180.0 if alt < 850 else 250.0), tit - j.TOPO_MUNDOS)
				for x in l: ve("linha dentro", j.fonte.get_string_size(x, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x <= j.LARG - 40, x)
	j.ALT = 1040.0; j.cache_menu = {}; j.idioma = "pt"; j.cache_tx.clear()
	# ---- o dedo
	zera(20); j.ir_para("cronicas"); j.popup = {}; j.cron_cap = 9; j.mexer_cronica(0.016, 8, 21)
	arrasta(Vector2(360, 300), Vector2(200, 310)); ve("arrastar para a esquerda: próximo", j.cron_cap == 10 and j.cena.is_empty(), j.cron_cap); arrasta(Vector2(120, 300), Vector2(300, 290)); ve("para a direita: anterior", j.cron_cap == 9, j.cron_cap)
	arrasta(Vector2(200, 300), Vector2(230, 300)); ve("arrasto curto não muda", j.cron_cap == 9); arrasta(Vector2(240, 250), Vector2(300, 420)); ve("arrasto para baixo não muda", j.cron_cap == 9 and j.cena.is_empty())
	toca(j.botoes_menu()["cr_prox"].get_center()); ve("seta próxima", j.cron_cap == 10); toca(j.botoes_menu()["cr_ant"].get_center()); toca(j.botoes_menu()["cr_ant"].get_center()); ve("seta anterior", j.cron_cap == 8)
	for _k in 30: j.mexer_cronica(0.05, 7, 21)
	ve("a tira acompanha", absf(j.cron_fita - 7 * (j.QUADRO.x + j.QUADRO_VAO)) < 1.0, j.cron_fita)
	var y: float = j.y_cronica("fita") + 30.0; var antes: float = j.cron_fita; arrasta(Vector2(400, y), Vector2(150, y)); ve("arrastar a tira só rola", j.cron_cap == 8 and j.cron_fita > antes + 150 and not j.cron_pega, [j.cron_cap, j.cron_fita - antes])
	for _k in 80: j.mexer_cronica(0.05, 7, 21)
	ve("a tira fica dentro", j.cron_fita >= 0 and j.cron_fita <= 20 * (j.QUADRO.x + j.QUADRO_VAO))
	j.cron_fita = 10 * (j.QUADRO.x + j.QUADRO_VAO); j.cron_fita_v = 0.0; toca(j.ret_quadro_cron(11).get_center()); ve("tocar no quadro abre o capítulo", j.cron_cap == 12, j.cron_cap)
	j.cron_fita = 18 * (j.QUADRO.x + j.QUADRO_VAO); toca(j.ret_quadro_cron(19).get_center()); ve("quadro trancado não abre", j.cron_cap == 12 and j.cena.is_empty()); toca(Vector2(240, 320)); ve("tocar na imagem abre a conversa", not j.cena.is_empty() and int(j.cena["cap"]) == 12); j.cena = {}
	toca(j.botoes_menu()["cr_cena"].get_center()); ve("botão abre a conversa", not j.cena.is_empty()); j.cena = {}
	arrasta(Vector2(240, y), Vector2(-900, y)); j.mexer_cronica(0.016, 11, 21); ve("tira não passa do fim", j.cron_fita <= 20 * (j.QUADRO.x + j.QUADRO_VAO)); arrasta(Vector2(240, y), Vector2(3000, y)); j.mexer_cronica(0.016, 11, 21); ve("nem do começo", j.cron_fita >= 0)
	j.ir_para("inicio"); j.popup = {}; ve("sair solta a memória", j.tex_quadros == null and j.tex_cena.is_empty() and j.cron_visto == 0)
	zera(2); j.ir_para("cronicas"); j.popup = {}; ve("um capítulo só: RPG no meio", absf(j.ret_rpg(1).get_center().x - j.LARG / 2) < 1); arrasta(Vector2(360, 300), Vector2(200, 310)); toca(j.botoes_menu()["cr_prox"].get_center()); ve("um capítulo só: não sai do lugar", j.cronicas() == [1]); zera(1); j.ir_para("cronicas"); toca(Vector2(240, 320)); arrasta(Vector2(360, 300), Vector2(200, 310)); ve("nenhum capítulo: nada acontece", j.cena.is_empty())
	zera(5); j.assistir_historia(3); j.prog["feitos"] = {}; j.proxima_da_serie(); ve("progresso apagado com a conversa aberta", j.cena.is_empty() and j.popup.is_empty())
func corrida() -> void:
	var c: Dictionary = j.enfeites().get("corre", {}); var nomes := []
	for h in j.IRMAOS:
		for n in range(1, 11): nomes.append(["%s-%d" % [h["id"], n - 1], h, n])
	for t in j.enfeites()["trajes"]: nomes.append([t, j.irmao_def(str(t).split("-")[0]), 1])
	ve("56 corridas", nomes.size() == 56 and nomes.all(func(x): return c.has(x[0])), nomes.filter(func(x): return not c.has(x[0])).map(func(x): return x[0]))
	for x in nomes:
		if not c.has(x[0]): continue
		var q: Array = c[x[0]]; var t: Texture2D = load("res://assets/irmaos/corre/%s.png" % x[0]); ve("tira %s" % x[0], q.size() == 5 and t != null and t.get_width() % 9 == 0, q)
		if t == null: continue
		ve("pé no chão %s" % x[0], float(q[1]) < -380 and float(q[1]) + float(q[3]) > -6 and float(q[1]) + float(q[3]) < 90, q); ve("proporção %s" % x[0], absf((t.get_width() / 9.0) / t.get_height() - float(q[2]) / float(q[3])) < 0.02); ve("passo %s" % x[0], float(q[4]) > 15 and float(q[4]) < 60, q[4])
		var im := t.get_image(); im.decompress(); var w := t.get_width() / 9; var difere := 0
		for k in range(1, 8):
			var a := im.get_region(Rect2i((k - 1) * w, 0, w, t.get_height())); var b := im.get_region(Rect2i(k * w, 0, w, t.get_height()))
			if a.compute_image_metrics(b, false).get("mean", 0.0) > 0.4: difere += 1
		ve("as pernas mexem %s" % x[0], difere == 7, difere)
	zera(76); j.prog["irmaos"] = {}
	for h in j.IRMAOS:
		j.prog["irmao"] = h["id"]; j.prog["irmaos"][h["id"]] = {"f": 1, "m": 1, "v": 0, "c": 0, "p": 0, "s": 0}; j.comecar_capitulo(22); j.cena = {}; j.pagina = {}; j.popup = {}; j.quadros[1] = {"id": "garras", "nv": 1}; j.iniciar_onda(); var andou := 0.0; var voltas := 0.0; var ant: float = j.irmao_quadro; var pulo := 0.0
		for _q in 60 * 8:
			j.hp = j.hp_max; j.fila = ["larva"]; j.t_spawn = 99.0; var p: Vector2 = j.irmao_p; j.atualizar(1.0 / 60.0); var d: float = j.irmao_p.distance_to(p); var dq := fposmod(j.irmao_quadro - ant, 8.0); ant = j.irmao_quadro; andou += d; voltas += dq
			var passo: float = c["%s-0" % h["id"]][4] * float(h["u"]) / 100.0; pulo = maxf(pulo, absf(dq - fposmod(minf(d, 30.0) / passo, 8.0)))
		ve("%s anda pelas pernas" % h["id"], andou > 300 and voltas > 60 and pulo < 0.01, [andou, voltas, pulo])
		j.estado = "loja"; j.monstros = []
		for _q in 60 * 6: j.mover_irmao(1.0 / 60.0)
		var parado: float = j.irmao_quadro
		for _q in 30: j.mover_irmao(1.0 / 60.0)
		ve("%s para no meio" % h["id"], j.irmao_ritmo <= 0.15 and j.irmao_quadro == parado, j.irmao_ritmo)
	j.ir_para("inicio"); j.popup = {}
func teste() -> void:
	zera(23); j.prog["fragmentos"] = 145; j.prog["melhorias"] = {"vida": 3.0, "forca": 2.0}; j.prog["conta"] = ""; j.prog["admin"] = true; j.prog["irmao"] = "lyra"; j.salvar(); var antes := JSON.stringify(limpa(j.prog)); var velho: Dictionary = j.prog.duplicate(true)
	ve("código do dono só como impressão digital", str(j.CODIGO_TESTE).length() == 64); j.ligar_teste(); ve("ligou", j.em_teste() and j.popup.get("titulo", "") == "PERSONAGEM DE TESTE")
	await process_frame; await process_frame; ve("o aviso do teste não some", j.popup.get("titulo", "") == "PERSONAGEM DE TESTE", j.popup); ve("o do evento espera a vez", j.fila_avisos.size() == 1, j.fila_avisos); j.ir_para("ajustes"); j.fechar_popup(); j._process(0.016); ve("e aparece quando o outro fecha", j.popup.get("titulo", "") == "EVENTO CUMPRIDO!" and j.fila_avisos.is_empty(), j.popup); j.popup = {}
	j.avisar({"titulo": "A", "texto": ""}); j.avisar({"titulo": "B", "texto": ""}); j.avisar({"titulo": "C", "texto": ""})
	for x in ["A", "B", "C"]: ve("fila de avisos %s" % x, j.popup.get("titulo", "") == x, j.popup); j.fechar_popup(); j._process(0.016)
	ve("fila vazia", j.popup.is_empty() and j.fila_avisos.is_empty()); j.popup = {"titulo": "X", "texto": ""}; j.avisar({"titulo": "Y", "texto": ""}); j.depois_de_trocar_progresso(); ve("trocar de progresso limpa a fila", j.fila_avisos.is_empty()); await process_frame; j.popup = {}; j.fila_avisos = []
	ve("tudo aberto", j.cronicas().size() == 76 and j.forma_atual() == j.FORMAS_KX.size() - 1 and int(j.prog["fragmentos"]) >= 99999 and j.maestria() >= 20)
	for n in j.NOVIDADES: ve("liberado %s" % n["id"], j.liberou(n["id"]))
	for h in j.IRMAOS: ve("família %s" % h["id"], j.irmao_livre(h) and j.forma_irmao(h["id"]) == 10)
	for it in j.LOJA_ITENS: ve("tem %s" % it["id"], str(it["id"]) == "" or j.tem(it["id"]))
	for md in ["normal", "pesadelo"]: j.modo = md; ve("capítulos %s" % md, range(1, 77).all(func(x): return j.capitulo_disponivel(x)))
	j.modo = "normal"; ve("ecos", j.ECOS.all(func(x): return j.eco_liberado(x)))
	ve("Passe no fim, com as duas trilhas", j.nivel_passe() == j.PASSE_NIVEIS and j.passe_pago() and j.passe_tem_premio(), j.nivel_passe()); ve("evento da semana cumprido", j.progresso_evento() >= int(j.evento_atual()["meta"]) if j.has_method("progresso_evento") else true); ve("conquistas com o contador cheio", j.CONQUISTAS.filter(func(q): return j.progresso_conquista(q) >= int(q["meta"])).size() >= j.CONQUISTAS.size() - 2); ve("sem fila de avisos da família", j.prog["irmaos_aviso"].is_empty())
	for t in ["inicio", "mundos", "melhorias", "acampamento", "modos", "ajustes", "irmaos", "formas", "conquistas", "bestiario", "grimorio", "cronicas", "ecos", "colecao", "loja", "passe"]: j.ir_para(t); j.popup = {}; ve("abre %s" % t, j.tela == t)
	for x in [["/recorde", {}], ["/perfil", {}], ["/save/guardar", {}], ["/save/carregar", {}], ["/conta/excluir", {}], ["/ordem/ABCDE/dano", {}], ["/ordem/criar", {}]]: var r = await j.chamar_api("POST", x[0], x[1]); ve("nada sai: %s" % x[0], str(r.get("erro", "")).begins_with("No personagem"), r)
	j.prog["fragmentos"] = 5; j.salvar(); j.carregar_progresso(); ve("fechar e abrir continua no teste", j.em_teste() and int(j.prog["fragmentos"]) == 5); j.ligar_teste(); ve("ligar de novo não muda nada", int(j.prog["fragmentos"]) == 5); ve("guardado de verdade", int(j.progresso_antes_do_teste().get("liberado", 0)) == 23)
	ve("colar e código bloqueados", j.aviso_do_teste() and j.popup.get("titulo", "") == "PERSONAGEM DE TESTE"); j.popup = {}
	j.voltar_do_teste(); ve("voltou igual", JSON.stringify(limpa(j.prog)) == antes, [JSON.stringify(limpa(j.prog)).substr(0, 300), antes.substr(0, 300)]); ve("arquivo do teste apagado", not FileAccess.file_exists(j.ARQUIVO_ANTES)); j.popup = {}; j.carregar_progresso(); ve("e continua depois de reabrir", not j.em_teste() and int(j.prog["liberado"]) == 23 and int(j.prog["fragmentos"]) == 145)
	# sem o arquivo guardado: volta ao começo, com a conta, e ela devolve o resto
	j.prog["conta"] = "fulano"; j.prog["token"] = "x"; j.prog["id_jogador"] = "abc"; j.ligar_teste(); j.popup = {}; DirAccess.remove_absolute(ProjectSettings.globalize_path(j.ARQUIVO_ANTES)); j.voltar_do_teste(); ve("sem arquivo: não fica preso no teste e mantém a conta", not j.em_teste() and j.prog.get("conta", "") == "fulano" and j.prog.get("token", "") == "x"); j.popup = {}
	for v in [null, "x", 5, [], {}]: var d := velho.duplicate(true); d["irmaos"] = v; d["compras"] = v; d["estrelas"] = v; d["teste_max"] = v; j.prog = d; j.consertar_save(j.prog); ve("progresso estragado", j.progresso_maximo(j.prog)["feitos"].size() == 76 and not j.em_teste())
	j.apagar_saves(); j.carregar_progresso()
func limpa(d: Dictionary) -> Dictionary:
	var x := d.duplicate(true)
	for k in ["salvo_em", "ultima_visita", "poder_env", "perfil_env"]: x.erase(k)
	var o := {}; var ks := x.keys(); ks.sort()
	for k in ks: o[k] = x[k]
	return JSON.parse_string(JSON.stringify(o))
