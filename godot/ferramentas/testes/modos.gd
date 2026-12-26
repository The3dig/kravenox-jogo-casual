# Robôs simples para os modos. -- --modo=horda --caps=5,20,40,60,76 --vezes=3
extends SceneTree
var j
var fila := []
var t := 0.0
var alvo := Vector2.ZERO
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	j.set_process(false)
	for c in arg("caps", "5,20,40,60,76").split(","):
		for n in arg("niveis", "1").split(","):   # nivel=
			for v in int(arg("vezes", "3")):
				fila.append([int(c), v, int(n)])
func comecar(c: int, v: int) -> void:
	seed(c * 100 + v)
	j.prog["liberado"] = c
	for k in range(1, c):
		j.prog["feitos"][str(k)] = true
	for m in j.MELHORIAS:
		# melhorias típicas de quem chegou ali (as do robô de campanha)
		j.prog["melhorias"][m["id"]] = mini(int(m["max"]), int(round(float(m["max"]) * minf(1.0, c / 60.0))))
	j.efeitos_ligados = false
	j.prog["modo_nv"] = {arg("modo", "horda"): fila[0][2]}
	j.modo_nivel = {}
	j.comecar_modo(arg("modo", "horda"))
	t = 0.0
func _process(_d: float) -> bool:
	if fila.is_empty():
		quit()
		return false
	comecar(fila[0][0], fila[0][1])
	var dt := 1.0 / 60.0
	var n := 0
	while str(j.esp["fim"]) == "" and n < 60 * 600:
		n += 1
		if not j.escolha.is_empty():
			j.escolher(randi() % j.escolha["opcoes"].size())
		pensar(dt)
		j.atualizar_esp(dt)
	print("MODO %s cap %d nv %d: %s · pontos %s · tempo %d s · vida %d%% · torre %d%% · prêmio %d" % [j.esp["id"], fila[0][0], fila[0][2], j.esp["fim"], str(j.esp["pontos"]), n / 60, int(100 * j.hp / j.hp_max), int(100 * j.torre_hp / maxf(1, j.torre_max)), int(j.esp["premio"])])
	fila.pop_front()
	return false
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
			for m in j.monstros:
				# quem vai saltar: sai de lado, com o atraso de quem reage (0,2 s depois do aviso)
				if float(m.get("prep", 0.0)) > 0.0 and float(m["prep"]) < 0.35 or float(m.get("arr", 0.0)) > 0.0:
					var lado: Vector2 = m["dir_b"].orthogonal()
					fuga += lado * (60.0 if lado.dot(j.k_vis - m["pos"]) >= 0.0 else -60.0)
			fuga += (j.SALA.get_center() - j.k_vis) * 0.12 if fuga != Vector2.ZERO else Vector2.ZERO
			var de: Vector2 = j.k_vis + Vector2(0, -20)   # de onde sai o golpe, no jogo
			var alvo_c = null
			for m in j.monstros:
				if not j.tapado(de, m["pos"]) and (alvo_c == null or m["pos"].distance_to(de) < alvo_c["pos"].distance_to(de)): alvo_c = m
			var limpo := alvo_c != null
			if alvo_c == null: alvo_c = perto(j.k_vis)
			# ninguém corre para sempre: a cada 2,5 s ele para meio segundo para atacar (sem isto o robô girava em roda sem nunca bater)
			if fuga.length() > 6 and fmod(t, 3.0) < 2.5:
				andar(fuga.normalized())
			elif alvo_c != null and not limpo:
				andar((alvo_c["pos"] - j.k_vis).normalized().rotated(0.9 if int(t) % 4 < 2 else -0.9))   # dá a volta na coluna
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
