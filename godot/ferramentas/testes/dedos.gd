# Dedos de verdade: eventos de toque do celular (e não de mouse), um por cima do outro, toque cancelado, toque sem querer, app indo para o fundo.
#   godot --headless --path godot -s ferramentas/testes/dedos.gd
extends SceneTree
var j
var certos := 0
var falhas := 0
func ve(nome: String, c: bool, extra = "") -> void:
	if c:
		certos += 1
	else:
		falhas += 1
	print(("OK    " if c else "FALHA ") + nome + "  " + str(extra))
func na_janela(p: Vector2) -> Vector2:
	return root.get_final_transform() * (j.get_global_transform_with_canvas() * p)
func toque(i: int, p: Vector2, baixo: bool, cancelado := false) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = na_janela(p)
	e.pressed = baixo
	e.canceled = cancelado
	Input.parse_input_event(e)
	Input.flush_buffered_events()
func arrasta(i: int, p: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = na_janela(p)
	Input.parse_input_event(e)
	Input.flush_buffered_events()
func quadros(n: int) -> void:
	for _i in n:
		await process_frame
func espera(s: float) -> void:
	await create_timer(s, true, false, true).timeout
func limpa() -> void:
	j.popup = {}
	j.fila_avisos.clear()
	j.ficha = {}
	j.skin_ganha = ""
	j.skin_ganha_t = 0.0
func modo(id: String) -> void:
	limpa()
	j.tela = "inicio"
	j.comecar_modo(id)
	await quadros(4)
	j.escolha = {}
	limpa()
	await quadros(2)
func _initialize() -> void:
	root.size = Vector2i(480, 820)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	await quadros(3)
	j.ligar_som(false)
	j.conta_pedida = true
	j.prog["liberado"] = 40
	j.prog["cenas"] = false
	await horda()
	await luta()
	await menus()
	await sem_querer()
	print("DEDOS %d certos, %d falhas" % [certos, falhas])
	quit()
func horda() -> void:
	await modo("horda")
	var g: String = j.GOLPES_HORDA.keys()[0]
	var bt: Vector2 = j.botao_golpe(g).get_center()
	toque(0, Vector2(120, 560), true)
	arrasta(0, Vector2(170, 560))
	await quadros(2)
	ve("Horda: o primeiro dedo anda", j.esp.get("joy_ini") != null and absf(j.esp["joy"].x - 170) < 2, j.esp.get("joy"))
	toque(1, bt, true)
	await quadros(2)
	ve("Horda: o segundo dedo bate enquanto o primeiro anda", j.esp["cd"][g] > 0, j.esp["cd"][g])
	ve("Horda: e o primeiro continua andando", j.esp.get("joy_ini") != null and absf(j.esp["joy"].x - 170) < 2)
	arrasta(1, bt + Vector2(30, 0))
	ve("Horda: mexer o segundo não muda o rumo", absf(j.esp["joy"].x - 170) < 2)
	toque(1, bt, false)
	await quadros(2)
	ve("Horda: soltar o segundo não para o primeiro", j.esp.get("joy_ini") != null)
	toque(0, Vector2(170, 560), false)
	await quadros(2)
	ve("Horda: soltar o primeiro para", j.esp.get("joy_ini") == null)
	# ao contrário: o primeiro dedo segura o golpe e o segundo anda (e no iPhone o número do dedo pode ser negativo)
	j.esp["cd"][g] = 0.0
	toque(0, bt, true)
	await quadros(2)
	ve("Horda: o primeiro dedo bate", j.esp["cd"][g] > 0)
	toque(-734, Vector2(300, 500), true)
	arrasta(-734, Vector2(250, 500))
	await quadros(2)
	ve("Horda: com o primeiro no golpe, o segundo anda", j.esp.get("joy_ini") != null and absf(j.esp["joy"].x - 250) < 2, j.esp.get("joy"))
	toque(0, bt, false)
	await quadros(2)
	ve("Horda: soltar o golpe não para quem anda", j.esp.get("joy_ini") != null)
	toque(-734, Vector2(250, 500), false)
	await quadros(2)
	ve("Horda: soltar o segundo para", j.esp.get("joy_ini") == null)
	# virar para o outro lado depois de arrastar longe: o controle veio junto, e a resposta é na hora
	j.escolha = {}
	toque(0, Vector2(120, 560), true)
	arrasta(0, Vector2(330, 560))
	await quadros(12)
	var x0: float = j.k_vis.x
	arrasta(0, Vector2(250, 560))
	await quadros(12)
	print("      estado: escolha %s fim '%s' pausado %s" % [j.escolha.is_empty(), j.esp["fim"], j.pausado])
	ve("Horda: o controle vem com o dedo, e virar responde na hora", j.k_vis.x < x0 or j.rumo_do_dedo().x < -0.5, [x0, j.k_vis.x, j.rumo_do_dedo()])
	toque(0, Vector2(250, 560), false)
	await quadros(2)
	# app para o fundo com o dedo na tela
	toque(0, Vector2(120, 560), true)
	toque(1, Vector2(330, 560), true)
	j.notification(j.NOTIFICATION_APPLICATION_PAUSED)
	ve("fundo: ninguém anda sozinho", j.esp.get("joy_ini") == null and j.outros.is_empty() and j.pausado)
	toque(0, Vector2(120, 560), false)
	toque(1, Vector2(330, 560), false)
	await quadros(2)
	ve("fundo: soltar depois não mexe em nada", j.pausado and j.tela == "especial")
	j.pausado = false
func luta() -> void:
	limpa()
	j.comecar_capitulo(3)
	j.cena = {}
	j.pagina = {}
	j.escolha = {}
	j.essencia = 500
	await quadros(3)
	limpa()
	var b: Dictionary = j.botoes()
	var alvo := -1
	for i in j.ANEL.size():
		if j.quadros[i] == null and j.terreno[i] != "maldita":
			alvo = i
			break
	var id = j.loja[0]
	var v0: int = j.vel_jogo
	toque(0, b["loja0"].get_center(), true)
	arrasta(0, b["loja0"].get_center() + Vector2(10, -60))
	await quadros(2)
	ve("luta: o primeiro dedo carrega o poder", not j.arrasto.is_empty() and j.arrasto["moveu"])
	toque(1, b["vel"].get_center(), true)
	toque(1, b["vel"].get_center(), false)
	await quadros(2)
	ve("luta: o segundo aperta a velocidade", j.vel_jogo != v0)
	toque(1, b["loja1"].get_center(), true)
	toque(1, b["loja1"].get_center(), false)
	await quadros(2)
	ve("luta: e não derruba o poder carregado", not j.arrasto.is_empty() and j.arrasto["i"] == 0)
	arrasta(0, j.ret_quadro(alvo).get_center())
	toque(0, j.ret_quadro(alvo).get_center(), false)
	await quadros(2)
	ve("luta: soltar no quadro coloca", j.quadros[alvo] != null and j.quadros[alvo]["id"] == id, j.quadros[alvo])
	# toque cancelado no meio do arrasto: nada acontece
	var q: Array = j.quadros.duplicate(true)
	toque(0, b["loja1"].get_center(), true)
	arrasta(0, j.ret_quadro((alvo + 3) % j.ANEL.size()).get_center())
	toque(0, j.ret_quadro((alvo + 3) % j.ANEL.size()).get_center(), false, true)
	await quadros(2)
	ve("luta: arrasto cancelado pelo celular não coloca nada", j.arrasto.is_empty() and str(q) == str(j.quadros))
func menus() -> void:
	limpa()
	j.ir_para("ajustes")
	await espera(0.4)
	limpa()
	var b: Dictionary = j.botoes_menu()
	var c1: Vector2 = b["cenas"].get_center()
	var c2: Vector2 = b["vibracao"].get_center()
	var a1: bool = j.cenas_ligadas()
	var a2: bool = j.vibracao_ligada
	toque(0, c1, true)
	toque(1, c2, true)
	toque(0, c1, false)
	toque(1, c2, false)
	await quadros(2)
	ve("menu: dois toques rápidos com duas mãos valem os dois", j.cenas_ligadas() != a1 and j.vibracao_ligada != a2, [j.cenas_ligadas(), j.vibracao_ligada])
	a1 = j.cenas_ligadas()
	toque(0, c1, true)
	toque(1, c1 + Vector2(12, 4), true)
	toque(1, c1 + Vector2(12, 4), false)
	toque(0, c1, false)
	await quadros(2)
	ve("menu: o mesmo polegar em dois pontos vale um", j.cenas_ligadas() != a1)
	a1 = j.cenas_ligadas()
	toque(0, c1, true)
	toque(0, c1, false, true)
	await quadros(2)
	ve("menu: toque cancelado não clica", j.cenas_ligadas() == a1)
	toque(0, c1, true)
	j.popup = {"titulo": "TESTE", "texto": "apareceu debaixo do dedo"}
	await quadros(1)
	toque(0, c1, false)
	await quadros(2)
	ve("menu: a janela que abre debaixo do dedo não fecha sozinha", not j.popup.is_empty())
	toque(0, c1, true)
	toque(0, c1, false)
	ve("menu: nem com um toque no mesmo instante", not j.popup.is_empty(), j.popup.get("t"))
	await espera(0.5)
	toque(0, c1, true)
	toque(0, c1, false)
	await quadros(2)
	ve("menu: depois de aparecer, um toque fecha", j.popup.is_empty())
	ve("menu: e o botão de baixo não foi junto", j.cenas_ligadas() == a1)
	toque(0, c1, true)
	toque(0, c1, false)
	await quadros(2)
	ve("menu: um toque comum continua valendo", j.cenas_ligadas() != a1)
func sem_querer() -> void:
	await modo("horda")
	j.abrir_habs()
	var c: Vector2 = j.botoes()["esc1"].get_center()
	toque(0, c, true)
	toque(0, c, false)
	await quadros(2)
	ve("cartas: um toque no instante em que abrem não escolhe", not j.escolha.is_empty())
	await espera(0.6)
	var n: int = j.esp["habs"].size()
	toque(0, Vector2(20, 300), true)
	toque(1, c, true)
	await quadros(2)
	ve("cartas: depois o toque escolhe, mesmo com outro dedo na tela", j.escolha.is_empty() and j.esp["habs"].size() == n + 1)
	toque(1, c, false)
	toque(0, c, false)
	j.terminar_modo(false)
	await quadros(3)
	limpa()
	c = j.botoes()["denovo"].get_center()
	toque(0, c, true)
	toque(0, c, false)
	await quadros(2)
	ve("fim: um toque no instante em que acaba não recomeça", j.tela == "especial" and j.esp["fim"] != "")
	await espera(0.9)
	toque(0, c, true)
	toque(0, c, false)
	await quadros(2)
	ve("fim: depois o botão vale", j.esp["fim"] == "", j.esp["fim"])
