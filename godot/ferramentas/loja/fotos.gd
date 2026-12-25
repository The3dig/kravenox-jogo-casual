# Fotos em alta do jogo para as imagens das lojas (1080 x 2250).
# xvfb-run -a -s "-screen 0 1200x2400x24" godot --path godot --resolution 1080x2250 -s ferramentas/loja/fotos.gd -- --saida=PASTA --idioma=pt
extends SceneTree
var j
var i := -1
var esp := 0
var t := 0.0
var alvo := Vector2.ZERO
var cenas := ["batalha", "furia", "irmaos", "chefe", "horda", "colosso", "cacada", "refugio", "kravenox", "duelo", "historia", "mundos"]
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	root.size = Vector2i(1080, 2250)
	if arg("cenas", "") != "":
		cenas = Array(arg("cenas", "").split(","))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func base() -> void:
	j.idioma = arg("idioma", "pt")
	j.ligar_som(false)
	j.conta_pedida = true
	j.popup = {}
	j.duelo = {}
	j.prog["liberado"] = 61
	var est := {}
	for c in range(1, 61):
		j.prog["feitos"][str(c)] = true
		est[str(c)] = 7
	j.prog["estrelas"] = est
	j.prog["fragmentos"] = 1240
	j.prog["notas_vistas"] = j.NOTAS_VERSAO
	j.prog["festa_vista"] = j.festa_ano()
	j.prog.erase("partida")
	var nov := {}
	for n in j.NOVIDADES:
		nov[n["id"]] = true
	j.prog["novidades"] = nov
	j.prog["irmaos_ini"] = true   # 24/12: cada foto de luta leva um irmão, na forma final
	j.prog["irmaos_ini2"] = true
	j.prog["irmaos_aviso"] = []
	j.prog["irmaos"] = {"thornox": {"f": 10, "m": 1, "v": 50}, "lyra": {"f": 10, "m": 1, "v": 50}, "seraphyne": {"f": 10, "m": 1, "v": 50}, "erya": {"f": 10, "m": 1, "v": 50}, "mae": {"f": 10, "m": 1, "v": 50}}
	j.prog["irmao"] = "lyra"
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = int(m["max"]) * 2 / 3
	j.prog["modo_nv"] = {"horda": 6, "cacada": 4, "colosso": 3, "refugio": 5}
func luta(cap: int, seg: float, semente: int, nivel := 2, furia := false) -> void:
	seed(semente)
	j.comecar_capitulo(cap); j.cena = {}
	j.pagina = {}
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 7 != 6:
			j.quadros[k] = {"id": ids[k % 8], "nv": nivel + k % 3}
	j.onda = 3
	j.escolha = {}
	j.iniciar_onda()
	var n := int(seg * 60)
	for q in n:
		j.hp = maxf(j.hp, j.hp_max * 0.7)
		for m in j.monstros:
			if m["chefe"]:
				m["hp"] = maxf(m["hp"], m["hp_max"] * 0.58)
		if furia and q == n - 7:
			j.furia = 100.0
			j.soltar_furia()
			j.fx_furia["t"] = 0.3
		if j.estado == "onda":
			j.atualizar(1.0 / 60.0)
	for m in j.monstros:
		m["flash"] = 0.0   # sem o clarão branco dos golpes na foto
	j.t_tela = 5.0
	j.msg_t = 0.0
	if not furia:
		j.furia = 82.0
func modo(id: String, seg: float, semente: int) -> void:
	seed(semente)
	j.modo_nivel = {}
	j.comecar_modo(id)
	var n := int(seg * 60)
	for q in n:
		j.hp = maxf(j.hp, j.hp_max * 0.75)
		j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.7)
		if not j.escolha.is_empty():
			j.escolher(randi() % j.escolha["opcoes"].size())
		# Horda e Duelo: para na hora em que a tela está cheia de monstros
		if id in ["horda", "duelo"] and q > 1500 and j.monstros.size() >= 13 and j.monstros.filter(func(m): return m["pos"].distance_to(j.CENTRO) < 210).size() >= 8:
			break
		if id == "cacada" and q > 900 and j.monstros.size() >= 6:
			break
		if j.esp.get("fim", "") == "":
			if id == "duelo":
				j.esp["id"] = "horda"
			pensar(1.0 / 60.0)
			if id == "duelo":
				j.esp["id"] = "duelo"
			j.atualizar_esp(1.0 / 60.0)
	for m in j.monstros:
		m["flash"] = 0.0
	j.k_flash = 0.0
	j.t_tela = 5.0
	j.msg_t = 0.0
func perto(p: Vector2):
	var m = null
	var d := 1e9
	for x in j.monstros:
		if x["pos"].distance_to(p) < d:
			d = x["pos"].distance_to(p)
			m = x
	return m
func andar(dir: Vector2) -> void:
	j.esp["joy_ini"] = Vector2(240, 600)
	j.esp["joy"] = Vector2(240, 600) + dir.limit_length(1.0) * 50
func pensar(dt: float) -> void:
	t += dt
	match str(j.esp["id"]):
		"horda":
			var m = perto(j.CENTRO)
			if m != null:
				var d: Vector2 = m["pos"] - j.k_vis
				andar(d.normalized() if d.length() > 60 else Vector2.ZERO)
				if d.length() < 110:
					for g in j.GOLPES_HORDA:
						if j.esp["cd"][g] <= 0:
							j.usar_golpe(g)
			else:
				andar(Vector2.ZERO)
		"cacada":
			if j.esp.get("porta", false):
				andar((Vector2(240, j.SALA.position.y + 30) - j.k_vis).normalized())
				return
			var fuga := Vector2.ZERO
			for m in j.monstros:
				var d: Vector2 = j.k_vis - m["pos"]
				if d.length() < 95:
					fuga += d.normalized() * (95 - d.length())
			for x in j.tiros_m:
				var d: Vector2 = j.k_vis - x["p"]
				if d.length() < 60:
					fuga += x["v"].orthogonal().normalized() * 40
			fuga += (j.SALA.get_center() - j.k_vis) * 0.12 if fuga != Vector2.ZERO else Vector2.ZERO
			if fuga.length() > 6:
				andar(fuga.normalized())
			else:
				j.esp["joy_ini"] = null
		"colosso":
			# foge da zona vermelha mais próxima de bater
			var melhor: float = j.k_vis.x
			var ruim := 1e9
			for k in 23:
				var x := 40.0 + k * 18.0
				var p := absf(x - j.k_vis.x) * 0.02 + absf(x - 240) * 0.004
				for a in j.esp["ataques"]:
					if a["t"] <= 0:
						continue
					match a["tipo"]:
						"circ":
							if absf(x - a["x"]) < a["r"] + 22: p += 30.0 / (0.2 + a["t"])
						"col":
							if absf(x - a["x"]) < a["w"] / 2 + 20: p += 30.0 / (0.2 + a["t"])
						"lin":
							if absf(x - a["x"]) > a["w"] / 2 - 20: p += 30.0 / (0.2 + a["t"])
				if p < ruim:
					ruim = p
					melhor = x
			j.esp["alvo_x"] = melhor
		"refugio":
			if int(t * 4) != int((t - dt) * 4):
				var plano := ["espinhos", "fonte", "espinhos", "cristal", "raio", "espinhos"]
				for i in j.REF_SLOTS.size():
					if j.esp["slots"][i] == null:
						j.esp["sel"] = plano[i]
						if j.essencia >= j.custo_ref(plano[i], 0):
							j.clique_refugio(j.REF_SLOTS[i])
						return
				if j.esp["porta"] < j.esp["porta_max"] * 0.35 and j.essencia >= j.custo_porta():
					j.clique_refugio(Vector2(10 + 4 * 93 + 40, j.ALT - 50))
					return
				var i := randi() % 6
				if int(j.esp["slots"][i]["nv"]) < j.NIVEL_MAX and j.essencia >= j.custo_ref(j.esp["slots"][i]["id"], int(j.esp["slots"][i]["nv"])):
					j.clique_refugio(j.REF_SLOTS[i])
func _process(_d: float) -> bool:
	esp += 1
	if i >= 0:
		# a cena fica congelada no instante montado; só o desenho se repete
		j.set_process(false)
		if cenas[i] == "furia":
			j.fx_furia = {"t": 0.42, "nome": str(j.FORMAS_KX[j.forma_atual()][1]), "cor": j.cor_forma()}
		j.queue_redraw()
	if esp < 8:
		return false
	esp = 0
	if i >= 0:
		root.get_texture().get_image().save_png("%s/%s.png" % [arg("saida", "/tmp"), cenas[i]])
	i += 1
	if i >= cenas.size():
		quit()
		return false
	j.set_process(true)
	base()
	j.prog["irmao"] = {"furia": "thornox", "chefe": "seraphyne"}.get(cenas[i], "lyra")
	match cenas[i]:
		"batalha": luta(60, 9.0, 60 * 31, 3)
		"furia": luta(int(arg("capf", "68")), float(arg("segf", "6.0")), 68 * 31, 3, true)
		"chefe":
			luta(int(arg("capc", "34")), float(arg("segc", "10")), int(arg("capc", "34")) * 31, 2)
			# o chefe inteiro na foto, sem ninguém na frente
			var lugar := Vector2(322, 274)
			j.k_flash = 0.0
			j.combo = 0
			j.monstros = j.monstros.filter(func(m): return m["chefe"] or m["pos"].distance_to(lugar) > 105)
			for m in j.monstros:
				if m["chefe"]:
					m["pos"] = lugar
		"horda": modo("horda", 120.0, 5)
		"colosso": modo("colosso", 17.0, 7)
		"cacada": modo("cacada", 90.0, 9)
		"refugio": modo("refugio", 50.0, 11)
		"irmaos":
			j.irmao_sel = "mae"
			j.ir_para("irmaos")
		"kravenox": j.ir_para("kravenox")
		"mundos": j.ir_para("mundos")
		"historia":
			# a conversa do capítulo 20 na fala "monstros também podem salvar pessoas", com as figuras já no lugar
			for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = 2   # forma baixa: os cristais das altas tapam o garoto
			j.comecar_capitulo(20); j.pagina = {}; j.escolha = {}; j.abrir_cena(20, true); j.cena["rever"] = false
			for k in 4:
				j.cena["i"] = k; j.cena["t"] = 0.0
				for _f in 60: j.andar_cena(1.0 / 30.0)
			j.cena["t"] = 99.0
		"duelo":
			j.duelo = {"codigo": "K7QX", "fase": "jogando", "nomes": ["Rone", "Luna"], "voce": 0, "op": {"torre": 46, "onda": 5, "mortes": 71}, "msg": "", "conta": 0.0, "semente": 77}
			modo("duelo", 120.0, 13)
			j.duelo["op"] = {"torre": 46, "onda": 5, "mortes": 71}
	j.t_tela = 5.0   # sem isto a foto sai no meio da transição, escura
	return false
