# Confere as regras de 23/12: preço da troca, Fonte que seca, tetos por fase, renda, conta forte e artes novas.
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		print("FALHOU: ", nome, " · ", extra)
func toque(p: Vector2) -> void: j.clique(p)
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.ligar_som(false); j.conta_pedida = true; seed(3)
	var zera := func(cap: int, nivel: float) -> void:
		j.popup = {}; j.modo = "normal"; j.prog["liberado"] = 76; j.prog.erase("partida"); j.prog["melhorias"] = {}; j.prog["fragmentos"] = 0; j.prog["tutorial"] = true
		for c in range(1, 76): j.prog["feitos"][str(c)] = true
		for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(round(float(m["max"]) * nivel))
		j.comecar_capitulo(cap); j.pagina = {}; j.escolha = {}
	# ---- preço da troca
	zera.call(5, 0.0); j.essencia = 500; j.trocas_gratis = 1
	var b: Dictionary = j.botoes(); var gastos := []
	for k in 6:
		var a: int = j.essencia; toque(b["trocar"].get_center()); gastos.append(a - j.essencia)
	ve("troca: grátis e depois 2, 3, 4, 5, 6", gastos == [0, 2, 3, 4, 5, 6], gastos)
	ve("custo seguinte 7", j.custo_troca() == 7, j.custo_troca())
	j.essencia = 6; var antes: int = j.essencia; toque(b["trocar"].get_center()); ve("sem cristal não troca", j.essencia == antes and j.trocas_pagas == 5)
	# fechar e reabrir no meio da loja
	j.essencia = 100; j.quadros[0] = {"id": "garras", "nv": 1}; j.salvar_partida(); var pagas: int = j.trocas_pagas
	j.comecar_capitulo(5); j.pagina = {}
	ve("reabrir mantém o preço da troca", j.trocas_pagas == pagas and j.custo_troca() == 7, [j.trocas_pagas, j.trocas_gratis])
	var velha: Dictionary = j.prog.get("partida", {}).duplicate(true); velha.erase("pagas"); velha["trocas"] = 0
	j.prog["partida"] = velha; j.comecar_capitulo(5); ve("partida guardada da versão antiga abre", j.custo_troca() == 2, j.custo_troca())
	j.descanso_entre_ondas(); ve("fase nova volta ao começo", j.trocas_pagas == 0 and j.trocas_gratis == j.trocas_por_onda())
	# ---- fonte
	zera.call(8, 0.0)
	for i in j.ANEL.size(): j.terreno[i] = ""
	j.quadros[2] = {"id": "fonte", "nv": 3}; j.quadros[0] = {"id": "garras", "nv": 1}; j.escolha = {}; j.iniciar_onda(); j.fila = []; j.monstros = []
	var veio := []
	for k in 8:
		var a: int = j.essencia; j.ativar(2); veio.append(j.essencia - a)
	ve("fonte nível 3 rende 5 vezes e seca", veio == [3, 3, 3, 3, 3, 0, 0, 0], veio); ve("aparece seca", j.fonte_seca(2))
	j.estado = "loja"; ve("na loja não aparece seca", not j.fonte_seca(2)); j.escolha = {}; j.iniciar_onda(); j.fila = []; j.monstros = []
	var a2: int = j.essencia; j.ativar(2); ve("na fase seguinte a fonte volta", j.essencia - a2 == 3)
	j.quadros[2] = {"id": "fonte", "nv": 5, "lend": true}; j.rendeu = {}; j.hp = 10.0; a2 = j.essencia
	for k in 7: j.ativar(2)
	ve("fonte lendária: 70 no máximo e continua curando", j.essencia - a2 == 70 and j.hp >= 10 + 7 * 8, [j.essencia - a2, j.hp])
	# ---- pedra maldita
	j.quadros[2] = null; j.terreno[2] = "maldita"; j.rendeu = {}; a2 = j.essencia
	for k in 25: j.ativar(2)
	ve("pedra maldita: até 10 por fase", j.essencia - a2 == 10, j.essencia - a2)
	# ---- renda e conta forte
	for par in [[1, 1.0], [6, 1.0], [16, 0.72], [30, 0.72], [56, 0.90], [76, 0.90]]:
		zera.call(par[0], 0.0); ve("renda do capítulo %d" % par[0], absf(j.renda_monstros() - par[1]) < 0.001, j.renda_monstros())
	zera.call(1, 0.0); ve("conta nova: monstros normais", j.acompanha() == Vector2.ONE, j.acompanha())
	zera.call(20, 0.3); ve("abaixo do esperado: normais", j.acompanha() == Vector2.ONE, j.acompanha())
	zera.call(20, 1.0); var f: Vector2 = j.acompanha(); ve("conta forte: monstros mais duros, menos que a vantagem", f.x > 1.1 and f.x < 1.7 and f.y > 1.1 and f.y < 1.8, f)
	zera.call(50, 1.0); ve("do capítulo 35 em diante, igual", j.acompanha().is_equal_approx(Vector2.ONE), j.acompanha())
	j.prog["melhorias"]["maestria"] = 40; ve("Maestria vale inteira", j.acompanha().is_equal_approx(Vector2.ONE), j.acompanha())
	zera.call(10, 1.0); j.modo = "pesadelo"; ve("Pesadelo não muda", j.acompanha() == Vector2.ONE, j.acompanha()); j.modo = "normal"
	j.comecar_abismo(); j.escolha = {}; ve("Abismo não muda", j.acompanha() == Vector2.ONE and j.renda_monstros() == 1.0)
	# nenhum cristal se perde no arredondamento
	zera.call(20, 0.0); j.quadros[0] = {"id": "garras", "nv": 1}; j.escolha = {}; j.iniciar_onda(); j.fila = []; j.monstros = []; a2 = j.essencia; var soma := 0
	for k in 100:
		j.criar_monstro("larva", Vector2(100, 100)); var m: Dictionary = j.monstros[-1]; m["traco"] = ""; soma += int(m["premio"]) + j.nb("ganancia"); m["hp"] = 1.0; j.ferir(m, 9999.0)
	ve("100 larvas pagam 72% do que valiam", absf((j.essencia - a2) - soma * 0.72) <= 1.0, [j.essencia - a2, soma])
	# ---- Raiva do Cisma
	zera.call(9, 0.0); j.prog.erase("raiva"); j.raiva_n = 0; var d0: float = j.mult_dano(); var serie := []
	for k in 7:
		j.comecar_capitulo(9); j.escolha = {}; j.onda = 2; serie.append(j.raiva_n); j.estado = "derrota"; j.fim_capitulo(false)
	ve("raiva sobe 1 por derrota, até 5", serie == [0, 1, 2, 3, 4, 5, 5], serie)
	j.comecar_capitulo(9); ve("+40% de dano no máximo", absf(j.mult_dano() / d0 - 1.4) < 0.001, j.mult_dano() / d0)
	j.comecar_capitulo(10); ve("outro capítulo não tem raiva", j.raiva_n == 0)
	j.modo = "pesadelo"; j.comecar_capitulo(9); ve("pesadelo conta separado", j.raiva_n == 0); j.modo = "normal"
	j.comecar_abismo(); ve("Abismo sem raiva", j.raiva_n == 0); j.comecar_modo("horda"); ve("modos sem raiva", j.raiva_n == 0)
	j.tipo_partida = "capitulo"; j.comecar_capitulo(9); j.onda = 4; j.estado = "vitoria"; j.fim_capitulo(true); j.comecar_capitulo(9); ve("vencer zera", j.raiva_n == 0, j.prog.get("raiva"))
	for lixo in [7, "x", [], {"cap": 3}, {"cap": "normal9", "n": "muito"}, {"cap": "normal9", "n": 999}, {"cap": "normal9", "n": -4}, null]:
		j.prog["raiva"] = lixo; j.comecar_capitulo(9); ve("raiva estragada: %s" % str(lixo), j.raiva_n >= 0 and j.raiva_n <= 5, j.raiva_n)
	j.prog.erase("raiva")
	# ---- artes
	var nomes := {}
	for t in j.MONSTROS: nomes[j.MONSTROS[t]["img"]] = true
	for n in ["gigante", "punho"]: nomes[n] = true
	for n in nomes:
		j.carregar(n); var im: Image = j.tex[n].get_image(); var br: Image = j.tex_branca[n].get_image()
		ve("arte %s" % n, im.get_height() >= 300 and im.get_pixel(0, 0).a < 0.2 and br.get_height() >= 200, [im.get_size(), im.get_pixel(0, 0).a, br.get_size()])
		var c := br.get_pixel(br.get_width() / 2, br.get_height() / 2); ve("silhueta de %s é branca" % n, c.a < 0.1 or (c.r > 0.97 and c.g > 0.97 and c.b > 0.97), c)
	print("REGRAS: %d certos, %d errados" % [ok, ruim]); quit()
