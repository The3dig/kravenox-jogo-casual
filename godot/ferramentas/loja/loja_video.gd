# Filma a loja e as skins na luta (25/12). Quadros em 1080 x 1920, a 30 por segundo:
#   godot --path . --resolution 1080x1920 -s ferramentas/loja/loja_video.gd -- --saida=PASTA --parte=loja
#   ... --parte=ficha --itens=skin_espinhos,mascote_chama       ... --parte=luta --tenho=skin_prata+caminho_essencia,skin_gelo --cap=33 --dura=2.6
# Os quadros vão para PASTA/0001.jpg... Os preços aparecem por um balcão de mentira: nada é comprado.
extends SceneTree
var j
var q := 0
var placa: Label
var sub: Label
class Balcao extends RefCounted:
	signal precos_chegaram(precos: Dictionary)
	signal comprou(produto: String)
	signal restaurou(produtos: Array)
	signal parou(produto: String, motivo: String)
	func abrir(_p: Array) -> void: pass
	func comprar(_p: String) -> void: pass
	func restaurar() -> void: pass
func arg(n: String, p: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + n + "="): return a.substr(n.length() + 3)
	return p
func grava(n := 1) -> void:
	for _i in n:
		await process_frame; await RenderingServer.frame_post_draw; q += 1; root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [arg("saida", "/tmp"), q], 0.92)
func letreiro(tam: int, y: float, c: Color, camada: CanvasLayer) -> Label:
	var l := Label.new(); l.add_theme_font_override("font", j.fonte_titulo if tam > 20 else j.fonte); l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_outline_color", Color(0.03, 0.01, 0.05)); l.add_theme_constant_override("outline_size", 5)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.position = Vector2(0, y); l.size = Vector2(480, 40); camada.add_child(l); return l
func borda(y: float, alt: float, de: float, ate: float, camada: CanvasLayer) -> void:   # escurece em cima (esconde a barra de vida cortada) e embaixo (o nome)
	var g := Gradient.new(); g.set_color(0, Color(0.03, 0.02, 0.05, de)); g.set_color(1, Color(0.03, 0.02, 0.05, ate)); var tx := GradientTexture2D.new(); tx.gradient = g; tx.fill_to = Vector2(0, 1); var r := TextureRect.new(); r.texture = tx; r.stretch_mode = TextureRect.STRETCH_SCALE; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.position = Vector2(0, y); r.size = Vector2(480, alt); camada.add_child(r)
func rola(de: float, ate: float, n: int) -> void:
	for k in n: j.rol_loja = lerpf(de, ate, smoothstep(0.0, 1.0, (k + 1.0) / n)); await grava()
func _initialize() -> void:
	root.size = Vector2i(1080, 1920); seed(7); DirAccess.make_dir_recursive_absolute(arg("saida", "/tmp")); j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j); await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx.clear(); j.ligar_som(false); j.conta_pedida = true; j.popup = {}; j.prog["liberado"] = 76; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); j.prog["tutorial"] = true; j.prog["convite_historia"] = true; j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.prog["irmaos_aviso"] = []; j.prog["fragmentos"] = 540; j.prog["bau_dia"] = j.hoje()
	for c in range(1, 60): j.prog["feitos"][str(c)] = true
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv
	j.prog["irmaos"] = {}
	for h in j.IRMAOS: j.prog["irmaos"][h["id"]] = {"f": 4, "m": 1, "v": 5, "c": 0, "p": 0, "s": 0}
	for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = 4
	if arg("dia", "") != "": j.adiantado = Time.get_unix_time_from_datetime_string(arg("dia", "") + "T12:00:00") - Time.get_unix_time_from_system()
	j.vende = true; j.abrir_cobranca(Balcao.new()); j.pago_visivel = true
	match arg("parte", "loja"):
		"loja":
			j.ir_para("loja"); j.popup = {}; j.t_tela = 9.0; await grava(36); await rola(0, j.rol_loja_max(), 80); await grava(14)
			for aba in ["skins", "familia", "mascotes"]: j.aba_loja = aba; j.rol_loja = 0.0; j.cache_loja = {}; await grava(24); await rola(0, minf(j.rol_loja_max(), 520.0), 56 if j.rol_loja_max() > 40 else 18); await grava(12)
		"ficha":
			for id in arg("itens", "skin_espinhos").split(","): j.ir_para("loja"); j.popup = {}; j.abrir_ficha(id); await grava(int(float(arg("dura", "2.4")) * 30))
		"luta":
			var cam := CanvasLayer.new(); root.add_child(cam); borda(0, 80, 1.0, 1.0, cam); borda(80, 130, 1.0, 0.0, cam); borda(600, 100, 0.0, 0.9, cam); borda(700, 160, 0.9, 1.0, cam); placa = letreiro(27, 716, Color8(255, 214, 120), cam); sub = letreiro(17, 752, Color8(236, 228, 240), cam); var z := float(arg("zoom", "1.7")); var foco := Vector2.ZERO
			for conj in arg("tenho", "").split(","):
				j.prog["compras"] = {}; j.prog["skin"] = ""; j.prog["mascote"] = ""; j.prog["caminho"] = ""; j.prog["trajes"] = {}; j.prog["irmao"] = "ninguem"; var nomes := []; var sozinho := true
				for x in conj.split("+"):
					var it: Dictionary = j.item_loja(x); j.prog["compras"][x] = "loja"; j.usar_item(it, true); nomes.append(j.tx(it["nome"]))
					if it["tipo"] == "traje": j.prog["irmao"] = it["quem"]; sozinho = false
				j.popup = {}; placa.text = nomes[0]; sub.text = "" if nomes.size() < 2 else "com " + " e ".join(nomes.slice(1)) if j.idioma == "pt" else "with " + " and ".join(nomes.slice(1))
				seed(9); j.comecar_capitulo(int(arg("cap", "33"))); j.cena = {}; j.pagina = {}; j.escolha = {}; j.set_process(false); var ids := ["garras", "espinhos", "raio", "cristal", "fonte", "rasgo", "escudo"]   # sem o Esmagamento, que cobre a skin
				for i in j.ANEL.size():
					if j.terreno[i] != "maldita" and i % 3 != 2: j.quadros[i] = {"id": ids[i % 7], "nv": 1 + i % 3}
				j.onda = 1; j.iniciar_onda(); j.t_tela = 9.0
				for _k in 40: j.atualizar(1.0 / 30.0)
				var quem := func() -> Vector2: return j.pos_kravenox() if sozinho else j.irmao_p   # com traje, a câmera segue quem está de roupa nova
				foco = quem.call()
				for _k in int(float(arg("dura", "2.6")) * 30):
					j.hp = j.hp_max; j.msg_t = 0.0; j.popup = {}; j.escolha = {}; j.atualizar(1.0 / 30.0); j.msg_t = 0.0; j.irmao_txt_t = 0.0; j.tempo += 1.0 / 30.0; foco = foco.lerp(quem.call(), 0.12)
					var tela := Vector2(480, j.ALT); var c := Vector2(clampf(foco.x, tela.x / z / 2, tela.x - tela.x / z / 2), clampf(foco.y, tela.y / z / 2, tela.y - tela.y / z / 2)); j.scale = Vector2(z, z); j.position = tela / 2 - c * z; j.queue_redraw(); await grava()
				j.scale = Vector2.ONE; j.position = Vector2.ZERO; j.set_process(true)
	print(arg("parte", ""), " ", q, " quadros"); quit()
