# Grava uma cena do jogo para o vídeo de divulgação (ver video.sh). Duas passadas iguais:
# com --quadros=PASTA salva as imagens em 1080 x 1920; com --write-movie, sai o som.
extends SceneTree
var j
var t := 0.0
var alvo := Vector2.ZERO
var quadro := 0
var cena := ""
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	root.size = Vector2i(1080, 1920)
	cena = arg("cena", "batalha")
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func base() -> void:
	j.idioma = arg("idioma", "pt")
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
	j.prog["irmaos_ini"] = true
	j.prog["irmaos_ini2"] = true
	j.prog["irmaos_aviso"] = []
	j.prog["irmaos"] = {"thornox": {"f": 10, "m": 1, "v": 50}, "lyra": {"f": 10, "m": 1, "v": 50}, "seraphyne": {"f": 10, "m": 1, "v": 50}, "erya": {"f": 10, "m": 1, "v": 50}, "mae": {"f": 10, "m": 1, "v": 50}}
	j.prog["irmao"] = "lyra"
	for m in j.MELHORIAS:
		j.prog["melhorias"][m["id"]] = int(m["max"]) * 2 / 3
	j.prog["modo_nv"] = {"horda": 6, "cacada": 4, "colosso": 3, "refugio": 5}
func luta(cap: int, seg: float, semente: int, nivel: int) -> void:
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
	for q in int(seg * 60):
		vivo()
		j.atualizar(1.0 / 60.0)
	j.msg_t = 0.0
# 24/12: os irmãos, os mapas deles e um passeio pelos mundos
func mapa(id: String, seg: float, semente: int, nivel: int) -> void:
	seed(semente)
	j.prog["irmao"] = id
	j.comecar_irmaos(id)
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 6 != 5:
			j.quadros[k] = {"id": ids[k % 8], "nv": nivel + k % 3}
	j.onda = 3
	j.escolha = {}
	j.iniciar_onda()
	for q in int(seg * 60):
		vivo()
		j.atualizar(1.0 / 60.0)
	j.msg_t = 0.0
	j.irmao_t = 0.8
	j.irmao_txt_t = 0.0
# 24/12: a luta contra um chefe, com ele inteiro no meio da cena
func contra(cap: int, chefe: String, lugar: Vector2, quem: String, semente: int) -> void:
	j.prog["irmao"] = quem
	luta(cap, 6.0, semente, 2)
	j.monstros = j.monstros.filter(func(m): return m["chefe"] or m["pos"].distance_to(lugar) > 100)
	for m in j.monstros:
		if m["chefe"]:
			m["pos"] = lugar
			m["hp"] = m["hp_max"] * 0.8
	j.irmao_t = 1.4
	j.irmao_txt_t = 0.0
func passeio(k: int) -> void:
	var m: int = [2, 3, 4, 7, 14, 16, 18, 19][k % 8]
	j.prog["irmao"] = ["lyra", "thornox", "seraphyne"][k % 3]
	luta(m * 4 - 2, 4.5, m * 17, 2)
	j.irmao_t = 0.3
	j.irmao_txt_t = 0.0
func vivo() -> void:
	j.hp = maxf(j.hp, j.hp_max * 0.7)
	for m in j.monstros:
		if m["chefe"]:
			m["hp"] = maxf(m["hp"], m["hp_max"] * 0.5)
func modo(id: String, seg: float, semente: int, cheio: int) -> void:
	seed(semente)
	j.modo_nivel = {}
	j.comecar_modo(id)
	for q in int(seg * 60):
		vivo()
		j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.7)
		if not j.escolha.is_empty():
			j.escolher(randi() % j.escolha["opcoes"].size())
		if cheio > 0 and q > 1300 and j.monstros.size() >= cheio:
			break
		pensar(1.0 / 60.0)
		j.atualizar_esp(1.0 / 60.0)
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
func _process(dt: float) -> bool:
	quadro += 1
	if quadro == 2:
		base()
		j.vol_musica = 0.0
		j.aplicar_volumes()
		match cena:
			"abertura": j.ir_para("abertura")
			"cine":              # a abertura animada, com a trilha dela (19,6 s)
				j.vol_musica = 80
				j.aplicar_volumes()
				# na passada das imagens não há som: a cena segue o relógio da trilha, e aqui cada
				# quadro demora mais que o normal (ela correria na frente)
				j.som_ligado = arg("quadros", "") == ""
				j.comecar_cine()
			"batalha": luta(60, 5.0, 60 * 31, 3)
			"furia": luta(68, 4.6, 68 * 31, 3)
			"chefe":
				# 23/12: o Rei do Vazio, inteiro na cena
				luta(34, 10.0, 34 * 31, 2)
				var lugar := Vector2(322, 280)
				j.monstros = j.monstros.filter(func(m): return m["chefe"] or m["pos"].distance_to(lugar) > 95)
				for m in j.monstros:
					if m["chefe"]:
						m["pos"] = lugar
			"horda": modo("horda", 120.0, 5, 12)
			"colosso": modo("colosso", 15.0, 7, 0)
			"cacada": modo("cacada", 90.0, 9, 6)
			"irmaos":
				j.irmao_sel = "thornox"
				j.irmao_ver = 0
				j.ir_para("irmaos")
			"mapa-lyra": mapa("lyra", 7.0, 11, 2)
			"mapa-seraphyne": mapa("seraphyne", 7.0, 12, 2)
			"mapa-thornox": mapa("thornox", 7.0, 13, 2)
			"familia":
				j.irmao_sel = "erya"
				j.irmao_ver = 0
				j.ir_para("irmaos")
			"mapa-erya": mapa("erya", 7.0, 14, 2)
			"mapa-mae": mapa("mae", 7.0, 15, 2)
			"chefe-caos": contra(43, "caos", Vector2(250, 262), "erya", 21)
			"chefe-primeiro": contra(46, "primeiro", Vector2(240, 250), "mae", 22)
			"mundos": passeio(0)
			"kravenox":
				var cp := {}
				for sk in ["magma", "gelo", "galaxia", "ouro", "essencia", "eclipse", "natal", "aurora"]:
					cp["skin_" + sk] = "bau"
				j.prog["compras"] = cp
				j.ir_para("kravenox")
		j.t_tela = 5.0
	if cena == "irmaos" and quadro > 3:
		j.irmao_sel = ["thornox", "lyra", "seraphyne"][mini(2, (quadro - 4) / 72)]
	if cena == "familia" and quadro > 3:
		j.irmao_sel = ["erya", "mae", "thornox", "lyra", "seraphyne"][mini(4, (quadro - 4) / 40)]
	if cena == "chefe-caos" and quadro in [26, 70, 112]:
		for m in j.monstros:
			if m["chefe"]:
				j.poder_do_chefe(m)
	if cena == "chefe-primeiro" and quadro == 62:
		for m in j.monstros.duplicate():
			if m["chefe"]:
				j.ferir(m, m["hp_max"] * 3.0, false)
	if cena == "mundos" and quadro > 4 and (quadro - 3) % 38 == 0:
		passeio((quadro - 3) / 38)
	if cena.begins_with("mapa") or cena.begins_with("chefe-") or cena == "mundos":
		vivo()
	if quadro > 3 and arg("quadros", "") != "":
		root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [arg("quadros", ""), quadro - 3], 0.93)
	if quadro > 2:
		if cena in ["batalha", "furia", "chefe"]:
			vivo()
			if cena == "furia" and quadro == 32:
				j.furia = 100.0
				j.soltar_furia()
		elif cena in ["horda", "colosso", "cacada"]:
			vivo()
			j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.7)
			pensar(dt)
		elif cena == "kravenox" and quadro % 13 == 0:
			var sk := ["", "magma", "gelo", "galaxia", "ouro", "essencia", "eclipse", "natal", "aurora"]
			j.prog["skin"] = sk[(quadro / 13) % sk.size()]
	if quadro > int(float(arg("seg", "4")) * 30) + 3:
		quit()
	return false
