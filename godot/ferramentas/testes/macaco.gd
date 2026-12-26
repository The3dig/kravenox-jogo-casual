# Macaco: toques, arrastos e botões ao acaso em todas as telas.
# Uso: godot --headless --path godot -s macaco.gd -- --semente=1 --acoes=20000 --perfil=meio --idioma=pt [--servidor-duelo=ws://127.0.0.1:8799]
extends SceneTree
var j
var rng := RandomNumberGenerator.new()
var acoes := 20000
var feitas := 0
var perfil := "meio"
var idioma := "pt"
var visitas := {}
var estados := {}
var arr := {}
var parado := 0
var ult_chave := ""
var travas := []
var t0 := 0
var trocas := 0

func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao

func _initialize() -> void:
	rng.seed = int(arg("semente", "1"))
	seed(int(arg("semente", "1")))
	acoes = int(arg("acoes", "20000"))
	perfil = arg("perfil", "meio")
	idioma = arg("idioma", "pt")
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	t0 = Time.get_ticks_msec()

func montar_perfil() -> void:
	j.idioma = idioma
	j.cache_tx.clear()
	j.ligar_som(false)
	j.efeitos_ligados = false
	match perfil:
		"novo":
			pass
		"meio":
			j.prog["liberado"] = 24
			for c in range(1, 24):
				j.prog["feitos"][str(c)] = true
			j.prog["liberado_p"] = 6
			j.prog["fragmentos"] = 400
			for m in j.MELHORIAS:
				j.prog["melhorias"][m["id"]] = int(m["max"]) / 3
		"teste":
			j.prog["liberado"] = 9
			for c in range(1, 9): j.prog["feitos"][str(c)] = true
			j.prog["fragmentos"] = 73; j.prog["conta"] = "zzmacaco1"; j.prog["token"] = "t"
			j.ligar_teste()
		"fim":
			j.prog["liberado"] = 76
			for c in range(1, 77):
				j.prog["feitos"][str(c)] = true
			j.prog["liberado_p"] = 76
			j.prog["feitos_p"] = {}
			for c in range(1, 60):
				j.prog["feitos_p"][str(c)] = true
			j.prog["fragmentos"] = 99999
			j.prog["teste_compras"] = true
			for m in j.MELHORIAS:
				j.prog["melhorias"][m["id"]] = int(m["max"])
	if arg("conta", "") != "":
		j.prog["conta"] = arg("conta", "")

# Como se o progresso chegasse da conta, de um código ou da recuperação, no meio de qualquer tela.
func troca_de_progresso() -> void:
	if perfil == "teste":      # o personagem no máximo do dono: se o macaco apagou, liga de novo
		if not j.em_teste(): j.ligar_teste(); trocas += 1
		return
	var d := {"liberado": 1, "feitos": {}, "fragmentos": rng.randi() % 3000, "melhorias": {}, "vistos": {}, "bonus": {}, "tutorial": true}
	var ate: int = [0, 1, 3, 5, 20, 40, 76][rng.randi() % 7]
	for c in range(1, ate + 1): d["feitos"][str(c)] = true
	d["liberado"] = clampi(ate + 1, 1, 76)
	if rng.randf() < 0.4:
		d["feitos_p"] = {}
		for c in range(1, ate / 2 + 1): d["feitos_p"][str(c)] = true
	var nivel := rng.randf()
	for m in j.MELHORIAS: d["melhorias"][m["id"]] = int(int(m["max"]) * nivel) if rng.randf() < 0.7 else int(m["max"])
	if rng.randf() < 0.3: d["melhorias"]["maestria"] = rng.randi() % 60
	if rng.randf() < 0.5:
		d["compras"] = {}
		for it in j.LOJA_ITENS: if rng.randf() < 0.4: d["compras"][it["id"]] = "bau"
	if rng.randf() < 0.3: d["ordem"] = "ABCDE"
	if rng.randf() < 0.3: d["eco"] = ["rubro", "verde", "nenhum"][rng.randi() % 3]; d["baus"] = {"1": true, "2": true}
	if rng.randf() < 0.2: d[["compras", "melhorias", "partida", "missoes", "evento", "paginas", "novidades"][rng.randi() % 7]] = [null, 5, "x", [], {"a": []}][rng.randi() % 5]
	if rng.randf() < 0.3: d["conta"] = "zzmacaco1"; d["token"] = "t"
	# 25/12: a loja nova, com coisas compradas, em uso e às vezes estragadas; o dono em modo de teste
	if rng.randf() < 0.5: d["admin"] = true; d["teste_compras"] = rng.randf() < 0.7
	for k in ["mascote", "caminho", "aura", "moldura"]:
		var li: Array = j.LOJA_ITENS.filter(func(it): return it["tipo"] == k)
		if rng.randf() < 0.5: d[k] = li[rng.randi() % li.size()]["id"]
	if rng.randf() < 0.5: d["skin"] = j.SKINS_3D[rng.randi() % j.SKINS_3D.size()]
	if rng.randf() < 0.5: d["trajes"] = {"thornox": ["ossos", "ausencia", ""][rng.randi() % 3], "lyra": "ouro"}
	if rng.randf() < 0.25: d[["mascote", "caminho", "trajes", "compras_teste", "serie_cap", "convite_historia", "teste_compras", "skin"][rng.randi() % 8]] = [null, 5, "x", [], {"a": 1}, false, -3, 999][rng.randi() % 8]
	if rng.randf() < 0.3: d[["cena_ate", "cenas", "cena_dica"][rng.randi() % 3]] = [null, 5, "x", [], {"a": 1}, false, -3, 999][rng.randi() % 8]
	# 24/12: os irmãos, em formas variadas e às vezes com dados estragados
	if rng.randf() < 0.7:
		d["irmao"] = ["lyra", "thornox", "seraphyne", "erya", "mae", "", "ninguem"][rng.randi() % 7]; d["irmaos"] = {}
		for id in ["lyra", "thornox", "seraphyne", "erya", "mae"]: if rng.randf() < 0.7: d["irmaos"][id] = {"f": rng.randi_range(1, 10), "v": rng.randi() % 60, "p": rng.randi() % 600, "c": rng.randi() % 40, "m": rng.randi() % 2, "s": rng.randi() % 9}
		if rng.randf() < 0.15: d[["irmaos", "irmao", "irmaos_aviso", "irmaos_dia"][rng.randi() % 4]] = [null, 5, "x", [], {"lyra": 3}, [["lyra", 99], 7]][rng.randi() % 6]
	for k in ["user://progresso.json", "user://progresso-copia.json"]:
		if FileAccess.file_exists(k): DirAccess.remove_absolute(k)
	j.apagar_saves()
	j.gravar_save(JSON.stringify(d))
	j.carregar_progresso()
	if rng.randf() < 0.7: j.cap_sel = 0
	trocas += 1


func toque(p: Vector2, solta := true) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = j.get_global_transform_with_canvas() * p   # no modo sem janela o jogo fica deslocado para o lado
	e.pressed = true
	j._unhandled_input(e)
	if solta:
		var e2 := InputEventMouseButton.new()
		e2.button_index = MOUSE_BUTTON_LEFT
		e2.position = j.get_global_transform_with_canvas() * p
		e2.pressed = false
		j._unhandled_input(e2)

func mover(p: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = j.get_global_transform_with_canvas() * p   # no modo sem janela o jogo fica deslocado para o lado
	e.button_mask = MOUSE_BUTTON_MASK_LEFT
	j._unhandled_input(e)

func achar(n: Node, tipo: String) -> Array:
	var r := []
	for c in n.get_children():
		if c.is_class(tipo):
			r.append(c)
		r += achar(c, tipo)
	return r

func ponto_de_botao() -> Vector2:
	var b: Dictionary = {}
	if not j.ficha.is_empty() and rng.randf() < 0.85:   # a ficha de um item da loja: compra, usa, tira ou volta
		return j.ret_ficha("agir" if rng.randf() < 0.6 else "voltar").get_center()
	if j.popup.has("ra") and rng.randf() < 0.5:         # janela com dois botões: aceita
		return (j.popup["ra"] as Rect2).get_center()
	if j.tela in ["loja", "colecao"] and rng.randf() < 0.7:
		if j.tela == "loja" and rng.randf() < 0.15: return j.ret_aba_loja(rng.randi() % j.ABAS_LOJA.size()).get_center()
		return Vector2(rng.randf_range(10, 470), rng.randf_range(j.topo_da_loja(), j.ALT - 90))
	if j.tela == "passe" and rng.randf() < 0.3: return j.ret_comprar_passe(rng.randf() < 0.5).get_center()
	if not j.cena.is_empty() and rng.randf() < 0.8:     # a conversa do livro: passa as falas ou pula
		return j.ret_pular_cena().get_center() if rng.randf() < 0.1 else Vector2(rng.randf_range(0, 480), rng.randf_range(120, j.ALT))
	if j.pausado:
		var n := rng.randi() % 5
		return j.ret_pausa(n).get_center() if n < 3 else j.ret_volume_pausa(n - 3).get_center() + Vector2(rng.randf_range(-100, 100), 0)
	if rng.randf() < 0.10 and not (j.tela in ["jogo", "especial"]):
		return Vector2(rng.randf_range(0, 480), rng.randf_range(j.ALT - 82, j.ALT))
	if j.tela == "jogo":
		b = j.botoes()
		if rng.randf() < 0.4:
			var k := rng.randi() % maxi(1, j.ANEL.size())
			return j.ret_quadro(k).get_center()
	elif j.tela == "especial":
		b = j.botoes()
		if rng.randf() < 0.5:
			return Vector2(rng.randf_range(0, 480), rng.randf_range(100, 820))
	else:
		b = j.botoes_menu()
		if rng.randf() < 0.3:
			return Vector2(rng.randf_range(0, 480), rng.randf_range(j.ALT - 82, j.ALT))   # abas
	var ch: Array = b.keys()
	var r: Rect2 = b[ch[rng.randi() % ch.size()]]
	return r.get_center() + Vector2(rng.randf_range(-r.size.x, r.size.x), rng.randf_range(-r.size.y, r.size.y)) * 0.4

func _process(_d: float) -> bool:
	if feitas == 0:
		montar_perfil()
	feitas += 1
	var chave := "%s/%s/%s" % [j.tela, j.estado if j.tela == "jogo" else "", j.esp.get("id", "") if j.tela == "especial" else ""]
	if not j.cena.is_empty(): chave += "conversa em série" if j.em_serie() else "conversa"
	if not j.ficha.is_empty(): chave += "ficha:" + str(j.item_loja(j.ficha["id"]).get("tipo", "?"))
	visitas[chave] = int(visitas.get(chave, 0)) + 1
	# caixas de texto abertas: preenche e aperta um botão
	var les := achar(j, "LineEdit")
	if not les.is_empty():
		if rng.randf() < 0.3:
			for le in les:
				le.text = ["", "abc", "Zé_12", "KRX1-12-xx", "AAAA", "ABCDE", "a".repeat(300), "'; drop", "çãé漢字", "zzmacaco%d" % (rng.randi() % 50)][rng.randi() % 10]
			var bts := achar(j, "Button")
			if not bts.is_empty():
				bts[rng.randi() % bts.size()].pressed.emit()
		return fim()
	# um arrasto em andamento
	if not arr.is_empty():
		arr["n"] -= 1
		arr["p"] += arr["v"]
		mover(arr["p"])
		if arr["n"] <= 0:
			var e2 := InputEventMouseButton.new()
			e2.button_index = MOUSE_BUTTON_LEFT
			e2.position = j.get_global_transform_with_canvas() * arr["p"]
			e2.pressed = false
			j._unhandled_input(e2)
			arr = {}
		return fim()
	var s := rng.randf()
	if s < 0.55:
		toque(ponto_de_botao())
	elif s < 0.70:
		toque(Vector2(rng.randf_range(-10, 490), rng.randf_range(-10, j.ALT + 10)))
	elif s < 0.715:
		if j.tela != "inicio" and j.tela != "abertura":
			j.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	elif s < 0.72:
		j.medidas([820.0, 900.0, 1040.0, 981.0][rng.randi() % 4])
	elif s < 0.87:
		var a := ponto_de_botao()
		var b := Vector2(rng.randf_range(0, 480), rng.randf_range(0, 820))
		var n := rng.randi_range(2, 12)
		toque(a, false)
		arr = {"p": a, "v": (b - a) / n, "n": n}
	elif s < 0.875:
		j.notification(MainLoop.NOTIFICATION_APPLICATION_FOCUS_OUT)
	elif s < 0.90:
		# vira o dia
		for k in ["presente", "bau_loja", "desafio_dia", "desafio_tentado"]:
			j.prog[k] = "2000-01-01"
		j.prog["missoes"] = {"dia": "2000-01-01"}
	elif s < 0.93 and j.tela in ["jogo", "especial"]:
		for m in j.monstros:
			m["hp"] = 0.5
	elif s < 0.935 and j.tela in ["jogo", "especial"]:
		j.hp = 1.0
	elif s < 0.938:
		j.carregar_progresso()
	elif s < 0.95 and not (j.tela in ["jogo", "especial"]):
		var ts := ["inicio", "melhorias", "acampamento", "modos", "mundos", "ajustes", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "grimorio", "cronicas", "ecos", "colecao", "missoes", "loja", "jogos", "online", "ranking", "ordem", "duelo", "pactos", "evento", "passe", "sugestoes"]
		j.ir_para(ts[rng.randi() % ts.size()])
	elif s < 0.955:
		j.trocar_idioma()
	elif s < 0.9575:
		troca_de_progresso()
	elif s < 0.962 and not (j.tela in ["jogo", "especial"]):
		var md := rng.randi() % 12
		if md < 4: j.comecar_modo(["horda", "colosso", "refugio", "cacada"][md])
		elif md == 4: j.comecar_abismo()
		elif md == 5: j.comecar_desafio()
		elif md >= 7: j.comecar_irmaos(["lyra", "thornox", "seraphyne", "erya", "mae"][md - 7])
		else: j.comecar_capitulo(1 + rng.randi() % 76)
	# acelera o jogo: vários passos por quadro
	if j.pausado:
		pass
	elif j.tela == "jogo":
		for _i in 25:
			j.atualizar(1.0 / 60.0)
	elif j.tela == "especial":
		for _i in 25:
			j.atualizar_esp(1.0 / 60.0)
	elif j.tela == "abertura":
		j.t_tela += 0.5
	elif j.tela == "cine":
		for _i in 6: if j.tela == "cine": j.atualizar_cine(1.0 / 60.0)
	# travou? (onda sem fim)
	var ck := "%s|%s|%s|%s|%d" % [j.tela, j.estado, j.onda, j.capitulo, j.mortes]
	if j.tela == "jogo" and j.estado == "onda" and ck == ult_chave:
		parado += 1
		if parado == 4000:
			travas.append("onda parada: cap %d onda %d monstros %d fila %d hp %d tipo %s" % [j.capitulo, j.onda, j.monstros.size(), j.fila.size(), int(j.hp), j.tipo_partida])
	else:
		parado = 0
	ult_chave = ck
	return fim()

func fim() -> bool:
	if feitas >= acoes:
		var seg := (Time.get_ticks_msec() - t0) / 1000.0
		print("MACACO fim: %d ações em %.0f s · telas %d · trocas de progresso %d · travas %s" % [feitas, seg, visitas.size(), trocas, str(travas)])
		var ks := visitas.keys()
		ks.sort()
		print("VISITAS ", ", ".join(ks.map(func(k): return "%s=%d" % [k, visitas[k]])))
		if arg("faltam", "") != "":
			var fa := FileAccess.open(arg("faltam", ""), FileAccess.WRITE)
			for k in j.faltam_tx:
				fa.store_line(str(k).replace("\n", " // "))   # FALTAM
			fa.close()
		quit()
	return false
