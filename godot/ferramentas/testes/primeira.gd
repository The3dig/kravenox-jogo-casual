# Joga como quem abriu o jogo pela primeira vez, com toques de verdade, e fotografa cada tela, janela ou aviso na primeira vez que aparece.
#   -- --saida=P [--ate=5] [--idioma=pt] [--alt=1039] [--seg=54]
extends SceneTree
var j
var visto := {}
var n := 0
var chave := ""
var desde := 0.0
var t := 0.0
var espera := 0.0
var fim := 54.0
var ate := 5
var diario := []
var cap_visto := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func na_janela(p: Vector2) -> Vector2:
	return root.get_final_transform() * (j.get_global_transform_with_canvas() * p)
func dedo(p: Vector2, baixo: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0
	e.position = na_janela(p)
	e.pressed = baixo
	Input.parse_input_event(e)
	Input.flush_buffered_events()
func toca(p: Vector2) -> void:
	dedo(p, true)
	dedo(p, false)
	espera = 0.35
func arrasta(a: Vector2, z: Vector2) -> void:
	dedo(a, true)
	for f in [0.3, 0.7, 1.0]:
		var e := InputEventScreenDrag.new()
		e.index = 0
		e.position = na_janela(a.lerp(z, f))
		Input.parse_input_event(e)
		Input.flush_buffered_events()
	dedo(z, false)
	espera = 0.25
func onde() -> String:
	var c: String = j.tela
	if c == "jogo":
		c += " " + str(j.estado) + " cap%d" % j.capitulo
		if j.passo_tutorial() >= 0:
			c += " tutorial%d" % j.passo_tutorial()
	if not j.popup.is_empty():
		c += " [" + str(j.popup.get("titulo", "")) + "]"
	if not j.escolha.is_empty():
		c += " {" + str(j.escolha.get("titulo", "")) + "}"
	if not j.cena.is_empty():
		c += " conversa"
	if not j.pagina.is_empty():
		c += " pagina"
	if not j.ficha.is_empty():
		c += " ficha"
	if j.skin_ganha_t > 0.3 and j.skin_ganha != "":
		c += " skin"
	return c
func foto(c: String) -> void:
	n += 1
	var nome := "%02d" % n
	if arg("saida", "") != "":
		root.get_texture().get_image().save_png("%s/%s.png" % [arg("saida", ""), nome])
	diario.append("%s %5.1fs %s" % [nome, t, c])
	print("FOTO " + diario.back())
func _initialize() -> void:
	seed(int(arg("semente", "7")))
	fim = float(arg("seg", "54"))
	ate = int(arg("ate", "5"))
	root.size = Vector2i(480, int(arg("alt", "1039")))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func _process(d: float) -> bool:
	if t == 0.0:
		j.idioma = arg("idioma", "pt")   # só depois do _ready, que lê o idioma do aparelho
		j.conta_pedida = true   # a janela da conta tem teste próprio
	t += d
	espera -= d
	if t > fim or int(j.prog.get("liberado", 1)) > ate:
		print("PRIMEIRA fim · %d fotos · capítulo %d · %s" % [n, int(j.prog.get("liberado", 1)), str(j.prog["melhorias"])])
		quit()
		return false
	# a luta passa mais depressa
	if j.tela == "jogo" and j.estado == "onda" and not j.pausado:
		for _i in 7:
			if j.estado == "onda":
				j.atualizar(1.0 / 60.0)
	if int(j.prog.get("liberado", 1)) != cap_visto:
		cap_visto = int(j.prog.get("liberado", 1))
		if arg("guarda", "") != "":
			var ok := DirAccess.make_dir_recursive_absolute("%s/cap%d" % [arg("guarda", ""), cap_visto])
			for f in DirAccess.get_files_at("user://"):
				if f.ends_with(".json"):
					DirAccess.copy_absolute(ProjectSettings.globalize_path("user://" + f), "%s/cap%d/%s" % [arg("guarda", ""), cap_visto, f])
	var c := onde()
	if c != chave:
		chave = c
		desde = t
	if t - desde > (0.9 if not c.contains("conversa") else 1.6) and not visto.has(c):
		visto[c] = true
		foto(c)
	if espera > 0.0 or t - desde < (1.0 if not visto.has(c) else 0.3):
		return false
	agir()
	return false
func agir() -> void:
	var meio := Vector2(j.LARG / 2, j.ALT / 2)
	if j.tela == "cine":
		if t - desde > 5.0:
			toca(meio)
		return
	if not j.popup.is_empty():
		var ra: Rect2 = j.popup.get("ra", Rect2())
		toca(ra.get_center() if ra.size.x > 0 and visto.size() % 2 == 0 else Vector2(j.LARG / 2, j.ALT - 30))
		return
	if not j.cena.is_empty():
		toca(meio)
		return
	if j.tela == "jogo":
		luta()
		return
	var b: Dictionary = j.botoes_menu()
	match j.tela:
		"abertura":
			toca(meio)
		"inicio":
			toca(b["jogar"].get_center())
		"melhorias":
			for i in j.MELHORIAS.size():
				var m: Dictionary = j.MELHORIAS[i]
				if j.nivel_melhoria(m["id"]) < int(m["max"]) and int(j.prog["fragmentos"]) >= j.custo_melhoria(m):
					toca(b["melhoria%d" % i].get_center())
					return
			toca(b["aba_inicio"].get_center())
		"mundos":
			toca(b["aba_inicio"].get_center())
		_:
			toca(b["voltar"].get_center() if b.has("voltar") else meio)
func luta() -> void:
	var b: Dictionary = j.botoes()
	if not j.pagina.is_empty():
		toca(Vector2(j.LARG / 2, j.ALT / 2))
		return
	if j.estado == "vitoria" or j.estado == "derrota":
		if t - desde < 2.6:
			return
		toca(b["denovo" if j.estado == "vitoria" else "mundos"].get_center())
		return
	if j.estado == "onda":
		if j.furia >= 100.0:
			toca(b["onda"].get_center())
		return
	if not j.escolha.is_empty():
		toca(b["esc0"].get_center())
		return
	for i in 3:
		if j.loja[i] != null and j.essencia >= j.preco(j.loja[i]):
			var alvo := -1
			for k in j.ANEL.size():
				if j.quadros[k] != null and j.quadros[k]["id"] == j.loja[i] and j.quadros[k]["nv"] == 1:
					alvo = k
					break
			if alvo < 0:
				for k in j.ANEL.size():
					if j.quadros[k] == null and j.terreno[k] != "maldita":
						alvo = k
						break
			if alvo >= 0:
				arrasta(b["loja%d" % i].get_center(), j.ret_quadro(alvo).get_center())
				return
	toca(b["onda"].get_center())
