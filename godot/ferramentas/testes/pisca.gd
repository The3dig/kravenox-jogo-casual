# Procura piscadas: um quadro diferente do anterior E do seguinte, que são parecidos entre si (arte atrasada, caixa vazia, efeito que falha).
#   -- --saida=P --parte=telas|lutas|modos
extends SceneTree
var j
var q := []          # os 3 últimos quadros, pequenos
var cheios := []     # e em tamanho normal, para guardar
var onde := ""
var achou := 0
var vistos := 0
var pior := {}
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func dif(a: PackedByteArray, b: PackedByteArray) -> Array:
	# a média da tela toda e a maior diferença média de um bloco de 1/12 da tela
	var n := a.size()
	var soma := 0
	var blocos := PackedInt32Array()
	blocos.resize(12)
	for i in range(0, n, 2):
		var d := absi(a[i] - b[i])
		soma += d
		blocos[i * 12 / n] += d
	var m := 0
	for x in blocos:
		m = maxi(m, x)
	return [2.0 * soma / n, 24.0 * m / n]
func olha() -> void:
	var img := root.get_texture().get_image()
	var p := img.duplicate() as Image
	p.resize(60, 113, Image.INTERPOLATE_BILINEAR)
	p.convert(Image.FORMAT_L8)
	q.append(p.get_data())
	cheios.append(img)
	vistos += 1
	if q.size() > 3:
		q.pop_front()
		cheios.pop_front()
	if q.size() < 3:
		return
	var ab := dif(q[0], q[1])
	var bc := dif(q[1], q[2])
	var ac := dif(q[0], q[2])
	var g: float = minf(ab[1], bc[1]) - ac[1]
	if g > 9.0:
		var ch := onde
		if g > float(pior.get(ch, 0.0)) + 2.0:
			pior[ch] = g
			achou += 1
			for k in 3:
				(cheios[k] as Image).save_jpg("%s/%03d_%s_%d.jpg" % [arg("saida", "/tmp"), achou, ch.replace(" ", "-").replace("/", ""), k], 0.85)
			print("PISCA %03d %s · quadro %d · força %.1f (%.1f %.1f %.1f)" % [achou, ch, vistos, g, ab[1], bc[1], ac[1]])
func anda(n: int, nome: String) -> void:
	onde = nome
	for _i in n:
		await RenderingServer.frame_post_draw
		olha()
		if j.tela in ["jogo", "especial"]:
			j.hp = maxf(j.hp, j.hp_max * 0.4)
func limpa() -> void:
	j.popup = {}
	j.fila_avisos.clear()
	j.ficha = {}
	j.cena = {}
	j.pagina = {}
	j.escolha = {}
func _initialize() -> void:
	root.size = Vector2i(480, 900)
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	for _i in 4:
		await process_frame
	j.ligar_som(false)
	j.conta_pedida = true
	j.idioma = "pt"
	var d: Dictionary = j.progresso_maximo(j.prog.duplicate(true))
	for k in d:
		j.prog[k] = d[k]
	j.prog.erase("partida")
	limpa()
	match arg("parte", "telas"):
		"telas":
			for t in ["inicio", "mundos", "melhorias", "acampamento", "modos", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "missoes", "pactos", "grimorio", "cronicas", "ecos", "loja", "jogos", "colecao", "passe", "evento", "ajustes", "online", "inicio"]:
				limpa()
				j.ir_para(t)
				await anda(16, t)
		"lutas":
			for c in [4, 27, 55]:
				limpa()
				j.comecar_capitulo(c)
				limpa()
				await anda(8, "cap%d começo" % c)
				for k in j.ANEL.size():
					if j.terreno[k] != "maldita":
						j.quadros[k] = {"id": ["garras", "raio", "espinhos", "rasgo", "esmagamento", "cristal"][k % 6], "nv": 3}
				j.onda = 3
				j.iniciar_onda()
				await anda(110, "cap%d onda" % c)
				j.furia = 100.0
				j.soltar_furia()
				await anda(30, "cap%d fúria" % c)
				j.monstros.clear()
				j.fila.clear()
				await anda(24, "cap%d fim" % c)
		"modos":
			for m in ["horda", "cacada", "refugio", "colosso"]:
				limpa()
				j.tela = "inicio"
				j.comecar_modo(m)
				limpa()
				await anda(90, m)
				if m == "horda":
					j.usar_golpe("esmagar")
					await anda(20, m + " golpe")
				j.terminar_modo(true)
				await anda(20, m + " fim")
	print("PISCA fim: %d quadros, %d piscadas" % [vistos, achou])
	quit()
