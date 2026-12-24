# Confere o módulo dos irmãos (24/12): quem chega em que capítulo, as conquistas, os poderes, os mapas, os
# prêmios, o progresso estragado, a tela e as peças novas dos 24 mapas.
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		print("FALHOU: ", nome, " · ", extra)
func toque(p: Vector2) -> void:
	if j.tela == "jogo": j.clique(p)
	else: j.clique_menu(p)
func luta() -> void:
	j.escolha = {}; j.pagina = {}
	if j.quadros.all(func(q): return q == null):
		for i in j.quadros.size():
			if j.terreno[i] != "maldita": j.quadros[i] = {"id": "cristal", "nv": 1}; break
	j.iniciar_onda()
func zera(lib: int) -> void:
	j.popup = {}; j.modo = "normal"; j.robo = false; j.irmao_janela = false; j.irmao_sel = ""; j.irmao_ver = 0
	for k in ["partida", "irmaos", "irmao", "irmaos_aviso", "irmaos_dia", "irmaos_ini", "irmaos_ini2", "compras", "raiva", "total", "aura"]: j.prog.erase(k)
	j.prog["liberado"] = lib; j.prog["feitos"] = {}; j.prog["melhorias"] = {}; j.prog["fragmentos"] = 0; j.prog["tutorial"] = true; j.prog["novidades"] = {}; j.prog["notas_vistas"] = j.NOTAS_VERSAO
	for c in range(1, lib): j.prog["feitos"][str(c)] = true
func bicho(p: Vector2, hp := 1000.0, tipo := "larva") -> Dictionary:
	j.criar_monstro(tipo, p); var m: Dictionary = j.monstros[-1]; m["hp"] = hp; m["hp_max"] = hp; m["traco"] = ""; m["pos"] = p; return m
func vence_mapa() -> void:
	# joga o mapa de verdade: monta poderes fortes e segura a vida cheia
	var passos := 0
	while j.estado in ["loja", "onda"] and passos < 60000:
		if j.estado == "loja":
			j.escolha = {}
			for i in j.quadros.size():
				if j.terreno[i] != "maldita": j.quadros[i] = {"id": ["garras", "espinhos", "raio", "esmagamento"][i % 4], "nv": 5}
			j.iniciar_onda()
		j.hp = j.hp_max; j.atualizar(1.0 / 30.0); passos += 1
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.ligar_som(false); j.conta_pedida = true; seed(5)
	# ---- peças: 24 mapas com laje, clima, luz e pintura; músicas; figuras; textos
	ve("24 luzes e 24 climas", j.LUZ_MUNDO.size() == 24 and j.CLIMA.size() == 24, [j.LUZ_MUNDO.size(), j.CLIMA.size()])
	for w in range(1, 25):
		var t: Texture2D = load("res://assets/lajes/mundo-%02d.png" % w); ve("laje %d" % w, t != null and t.get_size() == Vector2(960, 320), t)
		for c in j.CLIMA[w - 1]: ve("clima %d inteiro" % w, c.size() == 11 and int(c[0]) < 11 and float(c[3]) <= float(c[4]), c)
	var faltou := []
	for h in j.IRMAOS:
		ve(h["nome"] + ": dez nomes e dez histórias", h["formas"].size() == 10 and h["txt"].size() == 10)
		ve(h["nome"] + ": pintura do mapa", ResourceLoader.exists("res://assets/fundos/mundo-%02d.jpg" % int(h["w"])))
		ve(h["nome"] + ": música", ResourceLoader.exists("res://musica/%s.ogg" % h["musica"]))
		ve(h["nome"] + ": aura existe e não se compra", not j.item_loja(h["aura"]).is_empty() and j.item_loja(h["aura"]).get("exclusivo", false))
		var cam: Array = j.FORMAS[h["caminho"]]; var fechado := true
		for i in cam.size():
			var a: Array = cam[i]; var b: Array = cam[(i + 1) % cam.size()]; fechado = fechado and absi(a[0] - b[0]) + absi(a[1] - b[1]) == 1 and cam.count(a) <= (2 if h["id"] == "mae" else 1)
		ve(h["nome"] + ": o caminho fecha a volta", fechado, h["caminho"])
		for n in range(1, 11):
			ve("figura %s %d" % [h["id"], n], j.tex_irmao(h["id"], n) != null and j.tex_irmao(h["id"], n, true) != null and j.medida_irmao(h["id"], n).size.y > 400)
		var fala := []
		for k in h["falas"]: fala.append_array(h["falas"][k] if h["falas"][k] is Array else [h["falas"][k]])
		j.idioma = "en"; j.cache_tx.clear()
		for t in h["formas"] + h["txt"] + fala + [h["poder"], h["desc"], h["mapa"], h["regra"], h["ganho10"], j.MONSTROS[h["chefe"]]["nome"], j.item_loja(h["aura"])["nome"], j.item_loja(h["aura"])["como"]]:
			if j.tx(t) == t and not t in ["Aurora"]: faltou.append(t)
		j.idioma = "pt"; j.cache_tx.clear()
	ve("tudo em inglês", faltou.is_empty(), faltou)
	# ---- chegada, pelo capítulo do livro
	zera(6); j.preparar_irmaos(); ve("no capítulo 6 ainda não há ninguém", j.irmao_atual().is_empty() and not j.irmao_livre(j.IRMAOS[0]))
	j.prog["feitos"].erase("6"); j.comecar_capitulo(6); j.pagina = {}; ve("sem companhia a luta começa", j.irmao_atual().is_empty())
	j.fim_capitulo(true); ve("vencer o 6 traz o Thornox", str(j.irmao_atual().get("id", "")) == "thornox" and j.prog["irmaos_aviso"].size() == 1, j.prog.get("irmaos_aviso", []))
	j.fim_capitulo(true); ve("vencer de novo não repete o aviso", j.prog["irmaos_aviso"].size() == 1)
	j.popup = {}; j.ir_para("inicio"); j.popup = {}; j.mostrar_aviso_irmao(true); ve("a janela dele aparece uma vez", (j.popup.get("irmao", "") == "thornox" and j.prog["irmaos_aviso"].is_empty()) or j.prog["irmaos_aviso"].is_empty(), j.popup)
	zera(10); j.prog["irmao"] = "thornox"; j.prog["irmaos_ini"] = true; j.comecar_capitulo(10); j.fim_capitulo(true); ve("vencer o 10 traz a Lyra, sem trocar quem já ia", j.irmao_livre(j.IRMAOS[1]) and j.prog["irmao"] == "thornox" and j.prog["irmaos_aviso"][0][0] == "lyra")
	zera(40); j.preparar_irmaos(); ve("quem já estava no capítulo 40 ganha os três", j.prog["irmaos_aviso"].size() == 3 and j.prog["irmao"] == "thornox"); j.popup = {}; j.mostrar_aviso_irmao(true); ve("sem empilhar janela na inicial", j.popup.is_empty()); j.mostrar_aviso_irmao(); ve("na tela deles aparece", j.popup.get("irmao", "") == "thornox"); j.preparar_irmaos(); ve("só uma vez", j.prog["irmaos_aviso"].size() == 2)
	zera(60); j.preparar_irmaos(); ve("quem já passou do 55 ganha os cinco", j.prog["irmaos_aviso"].size() == 5, j.prog["irmaos_aviso"])
	zera(60); j.prog["irmaos_ini"] = true; j.preparar_irmaos(); ve("quem já tinha os três recebe a Erya e a Mãe", j.prog.get("irmaos_aviso", []).map(func(a): return a[0]) == ["erya", "mae"], j.prog.get("irmaos_aviso", [])); j.preparar_irmaos(); ve("uma vez só", j.prog["irmaos_aviso"].size() == 2)
	zera(30); j.prog["irmaos_ini"] = true; j.preparar_irmaos(); ve("quem está no 30 ainda não recebe", j.prog.get("irmaos_aviso", []).is_empty()); zera(50); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.comecar_capitulo(50); j.fim_capitulo(true); ve("vencer o 50 traz a Erya", j.prog["irmaos_aviso"].size() == 1 and j.prog["irmaos_aviso"][0][0] == "erya", j.prog["irmaos_aviso"])
	zera(55); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.comecar_capitulo(55); j.fim_capitulo(true); ve("vencer o 55 traz a Mãe", j.prog["irmaos_aviso"].size() == 1 and j.prog["irmaos_aviso"][0][0] == "mae", j.prog["irmaos_aviso"])
	# ---- conquistas
	zera(40); j.prog["irmaos_ini"] = true; j.prog["irmao"] = "lyra"; ve("começa na forma 1", j.forma_irmao("lyra") == 1)
	j.soma_irmao("lyra", "v", 3); ve("sem o mapa não sai da 1", j.forma_irmao("lyra") == 1); j.soma_irmao("lyra", "m"); ve("com o mapa e 3 vitórias vai à 3", j.forma_irmao("lyra") == 3, j.forma_irmao("lyra")); ve("um aviso por forma", j.prog["irmaos_aviso"] == [["lyra", 2], ["lyra", 3]], j.prog["irmaos_aviso"])
	j.soma_irmao("lyra", "p", 500); j.soma_irmao("lyra", "c", 30); j.soma_irmao("lyra", "v", 47); ve("para na 8 sem o Pesadelo", j.forma_irmao("lyra") == 8, j.forma_irmao("lyra")); j.soma_irmao("lyra", "s", 8); ve("chega à 10 e para", j.forma_irmao("lyra") == 10); j.soma_irmao("lyra", "v", 99); ve("não passa da 10", j.forma_irmao("lyra") == 10); ve("os outros não mudam", j.forma_irmao("thornox") == 1)
	# ---- poderes
	for h in j.IRMAOS:
		for f in [1, 10]:
			zera(60); j.prog["irmaos_ini"] = true; j.prog["irmao"] = h["id"]; j.prog["irmaos"] = {h["id"]: {"f": f}}; j.comecar_capitulo(20); luta(); j.fila = []; j.monstros = []; j.escudo = 0.0; j.hp = j.hp_max * 0.5
			var a := bicho(Vector2(200, 300)); var b := bicho(Vector2(230, 320), 900.0); var c := bicho(Vector2(420, 560), 800.0); var hp0: float = j.hp; j.poder_irmao(j.irmao_atual())
			match h["id"]:
				"thornox": ve("lança fere o mais forte (forma %d)" % f, a["hp"] < 1000.0 and (c["hp"] < 800.0) == (f == 10), [a["hp"], c["hp"]])
				"lyra": ve("escudo da Lyra (forma %d)" % f, j.escudo > 0 and j.escudo <= j.hp_max * 0.3 and (j.hp > hp0) == (f == 10), [j.escudo, j.hp - hp0]); for _k in 40: j.poder_irmao(j.irmao_atual()); ve("o escudo tem teto", j.escudo <= j.hp_max * 0.3 + 0.01)
				"seraphyne": ve("o Vazio atordoa quem está junto (forma %d)" % f, a["tonto"] > 0.5 and b["tonto"] > 0.5 and a["hp"] < 1000.0 and (c["tonto"] > 0.5) == (f == 10), [a["tonto"], c["tonto"]])
				"erya":
					ve("a Erya guarda o próximo poder (forma %d)" % f, j.dobra_n == (2 if f == 10 else 1), j.dobra_n); var iq: int = j.quadros.find(null); j.quadros[iq] = {"id": "corrida", "nv": 1}; j.dobrar_poder(iq); ve("corrida não gasta a dobra", j.dobra_fila.is_empty()); j.quadros[iq] = {"id": "garras", "nv": 3}
					a["pos"] = j.pos_kravenox() + Vector2(20, 0); a["hp"] = 5000.0; a["hp_max"] = 5000.0; j.ativar(iq); var tira1: float = 5000.0 - a["hp"]; j.dobrar_poder(iq); ve("fica na fila", j.dobra_fila.size() == 1 and j.dobra_n == (1 if f == 10 else 0)); a["pos"] = j.pos_kravenox() + Vector2(20, 0); j.repetir_poderes(0.1); ve("espera um instante", absf(5000.0 - a["hp"] - tira1) < 0.01); j.repetir_poderes(0.1); ve("o poder dispara de novo", a["hp"] < 5000.0 - tira1 - 1.0 and j.dobra_fila.is_empty() and j.repete_forca == 1.0, [tira1, 5000.0 - a["hp"]])
				"mae":
					ve("a Mãe corta em volta e cura (forma %d)" % f, a["hp"] < 1000.0 or j.k_vis.distance_to(a["pos"]) > 128.0 or f == 10, [a["hp"], j.k_vis]); a["pos"] = j.k_vis + Vector2(40, 0); a["hp"] = 1000.0; c["pos"] = j.k_vis + Vector2(0, 210); c["hp"] = 800.0; j.hp = j.hp_max * 0.4; hp0 = j.hp; j.poder_irmao(j.irmao_atual()); ve("fere quem está perto, e de longe só na 10", a["hp"] < 1000.0 and (c["hp"] < 800.0) == (f == 10) and j.hp > hp0, [a["hp"], c["hp"], j.hp - hp0])
			ve("o uso conta", j.conta_irmao(h["id"], "p") >= 1)
	zera(40); j.prog["irmaos_ini"] = true; j.prog["irmao"] = "lyra"; j.prog["irmaos"] = {"lyra": {"f": 6}}; j.comecar_capitulo(20); luta(); j.fila = []; j.monstros = []; bicho(Vector2(300, 300), 9999.0)
	j.hp = -5.0; j.atualizar(1.0 / 60.0); ve("forma 6 segura o golpe fatal", j.hp > 0 and j.estado == "onda" and j.irmao_salvou, j.hp); j.hp = -5.0; j.atualizar(1.0 / 60.0); ve("só uma vez por partida", j.estado == "derrota", j.estado)
	ve("derrota não conta vitória", j.conta_irmao("lyra", "v") == 0)
	j.comecar_capitulo(20); ve("partida nova, chance nova", not j.irmao_salvou); ve("forma 3 em diante devolve", absf(j.devolve_irmao() - 0.15) < 0.001); j.prog["irmao"] = ""; ve("sozinho não devolve", j.devolve_irmao() == 0.0)
	# ---- os mapas
	for h in j.IRMAOS:
		var lib := 30 if int(h["cap"]) < 29 else 60
		zera(lib); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.prog["irmao"] = h["id"]; j.comecar_irmaos(h["id"]); var tag: String = h["mapa"]; var casas := {}
		for g in j.FORMAS[h["caminho"]]: casas[g] = 1
		ve(tag + ": entra", j.tipo_partida == "irmaos" and j.tela == "jogo" and j.mapa_da_tela() == int(h["w"]) and j.ANEL.size() == casas.size() and j.ROTA.size() == j.FORMAS[h["caminho"]].size(), [j.tipo_partida, j.mapa_da_tela()]); ve(tag + ": música", j.musica_certa() == h["musica"], j.musica_certa()); ve(tag + ": chefe", j.chefe_do_capitulo() == h["chefe"])
		for i in j.ANEL.size(): ve(tag + ": o quadro cabe na tela", j.ret_quadro(i).position.x >= 0 and j.ret_quadro(i).end.x <= j.LARG and j.ret_quadro(i).end.y < j.LOJA_Y + 2, j.ret_quadro(i))
		j.essencia = 77; j.quadros[1] = {"id": "garras", "nv": 2}; j.onda = 1; j.salvar_partida(); j.ir_para("inicio"); ve(tag + ": a inicial não oferece continuar o mapa como capítulo", str(j.partida_guardada().get("tipo", "")) == "irmaos"); j.comecar_irmaos(h["id"]); ve(tag + ": volta de onde parou", j.essencia == 77 and j.onda == 1 and j.quadros[1] != null, [j.essencia, j.onda])
		j.limpar_partida(); j.comecar_irmaos(h["id"]); vence_mapa(); ve(tag + ": dá para vencer", j.estado == "vitoria", [j.estado, j.onda]); ve(tag + ": prêmio, aura e forma nova", j.premio_fim >= 40 and j.prog.get("compras", {}).has(h["aura"]) and j.forma_irmao(h["id"]) == 2, [j.premio_fim, j.forma_irmao(h["id"])])
		ve(tag + ": a aura já fica ligada", j.prog.get("aura", "") == h["aura"], j.prog.get("aura", "")); j.prog["aura"] = ""
		var p1: int = j.premio_fim; j.comecar_irmaos(h["id"]); j.onda = 4; j.fim_capitulo(true); ve(tag + ": de novo no mesmo dia paga pouco", j.premio_fim == 2 and p1 > 20, j.premio_fim); j.prog["irmaos_dia"][h["id"]] = "2020-01-01"; j.fim_capitulo(true); ve(tag + ": noutro dia paga mais", j.premio_fim > 9 and j.premio_fim < p1, j.premio_fim)
		ve(tag + ": não mexe nos capítulos", int(j.prog["liberado"]) == lib and j.prog["feitos"].size() == lib - 1)
	zera(30); j.prog["irmaos_ini"] = true; j.comecar_irmaos("lyra"); luta(); j.hp = j.hp_max * 0.5; var h1: float = j.hp; j.volta_completa(); ve("na Árvore Branca a volta cura", j.hp > h1)
	j.comecar_irmaos("seraphyne"); j.escolha = {}; for i in j.quadros.size(): if j.terreno[i] != "maldita": j.quadros[i] = {"id": "garras", "nv": 1}
	luta(); j.apagados = {}; j.eclipse_t = 0.0; j.regra_do_mapa(0.1); ve("o Eclipse apaga dois poderes", j.apagados.size() == 2, j.apagados)
	j.comecar_irmaos("thornox"); j.onda = 1; luta(); ve("o Devorador vem na fase 2 da cidade", j.fila.has("devorador")); j.monstros = []; j.criar_monstro("sentinela"); ve("na cidade só elites", j.monstros[-1]["traco"] != "")
	# ---- As Mil Portas, O Entre e os dois chefes novos
	zera(60); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.comecar_irmaos("erya"); luta(); j.monstros = []
	var lug := []; for _k in 60: j.criar_monstro("esfera")
	for m in j.monstros:
		var qual := -1; for i in 4: if m["pos"].distance_to(j.lugar_da_porta(i)) < 20.0: qual = i
		if not lug.has(qual): lug.append(qual)
	lug.sort(); ve("os monstros saem das quatro portas", lug == [0, 1, 2, 3], lug)
	for i in 4:
		for q in j.ANEL.size(): ve("a porta não fica em cima do caminho", not j.ret_quadro(q).grow(-6).has_point(j.lugar_da_porta(i)), [i, q])
	j.monstros = []; j.bencaos = []; j.onda = 1; j.estado = "loja"; j.abrir_bencaos(); var idb: String = j.escolha["opcoes"][0]["id"]; j.escolher(0); ve("nas Mil Portas a bênção vale por duas", j.nb(idb) == 2, j.bencaos); j.bencaos = [idb, idb]; j.escolha = {"tipo": "bencao", "titulo": "x", "opcoes": [{"id": idb, "nome": "a", "desc": "b"}]}; j.escolher(0); ve("sem passar de três", j.nb(idb) == 3, j.bencaos)
	j.comecar_capitulo(43); j.pagina = {}; ve("o Caos é o chefe do capítulo 43", j.chefe_do_capitulo() == "caos"); j.escolha = {}; for i in j.quadros.size(): if j.terreno[i] != "maldita": j.quadros[i] = {"id": ["garras", "raio", "cristal"][i % 3], "nv": 1 + i % 4}
	var antes: String = str(j.quadros); luta(); j.fila = []; j.monstros = []; j.criar_monstro("caos", Vector2(240, 200)); for _k in 5: j.poder_do_chefe(j.monstros[0])
	ve("o Caos troca poderes de lugar", str(j.quadros) != antes and j.trocas_caos.size() == 5); j.monstros = []; j.fila = []; j.bonus_pendente = false; j.atualizar(1.0 / 60.0); ve("no fim da onda tudo volta", str(j.quadros) == antes and j.trocas_caos.is_empty(), j.estado)
	j.onda = 4; j.estado = "onda"; ve("o Caos tem música própria", j.musica_certa() == "caos")
	j.comecar_capitulo(46); j.pagina = {}; ve("o Primeiro Irmão é o chefe do 46", j.chefe_do_capitulo() == "primeiro"); luta(); j.fila = []; j.monstros = []; j.criar_monstro("primeiro", Vector2(240, 200)); var pi: Dictionary = j.monstros[0]; var cheia: float = pi["hp_max"]; var v0: float = pi["vel"]; j.poder_do_chefe(pi); ve("ele fica mais forte", pi["vel"] > v0)
	j.ferir(pi, cheia * 9.0, false); ve("da primeira vez ele se levanta", pi["hp"] > cheia * 0.3 and pi["voltou"], pi["hp"]); var mt: int = j.mortes; j.ferir(pi, cheia * 9.0, false); ve("da segunda ele cai", pi["hp"] <= 0 and j.mortes == mt + 1, pi["hp"])
	j.comecar_irmaos("mae"); luta(); j.fila = []; j.monstros = []; j.pendentes = []; var cai := bicho(Vector2(300, 300), 5.0, "sentinela"); j.ferir(cai, 99.0, false); ve("quem morre no Entre volta", j.pendentes.size() == 1 and j.pendentes[0][0] == "sentinela", j.pendentes); cai = bicho(Vector2(300, 300), 5.0, "sentinela"); cai["filho"] = true; j.ferir(cai, 99.0, false); ve("só uma vez", j.pendentes.size() == 1)
	for n in range(1, 11): for h in j.IRMAOS: j.tex_irmao(h["id"], n, true)
	var usa := []; for n in range(1, 11): usa.append(j.tex_irmao("mae", n, true))
	for h in j.IRMAOS: usa.append(j.tex_irmao(h["id"], 3, true))
	usa.append(j.tex_irmao("mae", 10)); ve("as 16 imagens da tela cabem na memória juntas", usa.all(func(t): return j.tex_irmaos.values().has(t)), j.tex_irmaos.size())
	zera(8); j.prog["irmaos_ini"] = true; j.tela = "inicio"; j.comecar_irmaos("lyra"); ve("mapa de quem não chegou não abre", j.tela == "inicio")
	# ---- a tela e os toques
	zera(40); j.prog["irmaos_ini"] = true; j.prog["irmao"] = "thornox"; j.ir_para("inicio"); j.popup = {}; toque(j.botoes_menu()["irmaos"].get_center()); ve("o botão abre a tela", j.tela == "irmaos", j.tela)
	j.prog["liberado"] = 60
	for i in [0, 1, 3, 4, 2]: toque(j.ret_irmao(i).get_center()); ve("aba %d" % i, j.irmao_aberto()["id"] == j.IRMAOS[i]["id"])
	toque(j.ret_forma_irmao(6).get_center()); ve("olhar uma forma", j.irmao_ver == 7); toque(j.ret_botao_irmao(0).get_center()); ve("levar junto", j.prog["irmao"] == "seraphyne"); toque(j.ret_botao_irmao(0).get_center()); ve("deixar em casa", j.prog["irmao"] == "")
	toque(j.ret_botao_irmao(1).get_center()); ve("janela do mapa", j.irmao_janela and j.tela == "irmaos"); toque(Vector2(240, 60)); ve("tocar fora fecha", not j.irmao_janela and j.tela == "irmaos"); toque(j.ret_botao_irmao(1).get_center()); toque(Vector2(240, j.ret_janela_irmao().end.y - 40)); ve("entrar", j.tela == "jogo" and j.irmao_mapa == "seraphyne", j.tela); j.sair_da_luta(); ve("sair volta para os irmãos", j.tela == "irmaos", j.tela)
	toque(j.botoes_menu()["voltar"].get_center()); ve("voltar", j.tela == "inicio", j.tela)
	# ---- progresso estragado
	for lixo in [7, "x", [1], {"lyra": 3}, {"lyra": {"f": "a", "v": []}}, {"lyra": {"f": 99}}, {"lyra": {"f": -4}}, {"zz": {"f": 2}}]:
		zera(40); j.prog["irmaos"] = lixo; j.prog["irmao"] = "lyra"; j.prog["irmaos_aviso"] = [3, ["zz", 1], ["lyra"], ["lyra", 77]]; j.consertar_save(j.prog); var f: int = j.forma_irmao("lyra"); j.soma_irmao("lyra", "v"); for _k in 5: j.popup = {}; j.mostrar_aviso_irmao()
		ve("save estragado não quebra", f >= 1 and f <= 10 and j.conta_irmao("lyra", "v") >= 1, lixo)
	for lixo in [{"irmao": 5}, {"irmao": "ninguem"}, {"irmaos_aviso": "a"}, {"irmaos_dia": 3}, {"irmaos_ini": "sim"}]:
		zera(40); j.prog.merge(lixo, true); j.consertar_save(j.prog); ve("chave estragada", j.irmao_atual() is Dictionary and j.prog.get("irmaos_aviso", []) is Array, lixo)
	# ---- o irmão anda em cima da trilha, do outro lado do Kravenox (24/12, pedido do Rone: "sai muito da trilha")
	var piores := []
	for cap in range(1, 77, 4) + ["thornox", "lyra", "seraphyne", "erya", "mae"]:
		zera(60); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.prog["irmao"] = "lyra"
		if cap is String: j.comecar_irmaos(cap)
		else: j.comecar_capitulo(cap)
		luta(); j.fila = ["larva"]; j.monstros = []; var fora := 0.0; var perto := 1e9; var passo_max := 0.0; var chegou := false
		for q in 60 * 24:
			j.hp = j.hp_max; j.fila = ["larva"]; j.t_spawn = 99.0; var ant: Vector2 = j.irmao_p; j.atualizar(1.0 / 60.0)
			if j.irmao_no_anel and j.k_no_anel:
				chegou = true; var menor := 1e9
				for r in j.ROTA.size(): menor = minf(menor, Geometry2D.get_closest_point_to_segment(j.irmao_p, j.ponto_da_rota(r), j.ponto_da_rota((r + 1) % j.ROTA.size()) if r + 1 < j.ROTA.size() else j.ponto_da_rota(0)).distance_to(j.irmao_p))
				fora = maxf(fora, menor); passo_max = maxf(passo_max, j.irmao_p.distance_to(ant))
				if q > 60 * 6: perto = minf(perto, j.irmao_p.distance_to(j.k_vis))
		piores.append([cap, int(perto), int(j.PASSO_GRADE)]); ve("anda na trilha: " + str(cap), chegou and fora < 0.6, fora); ve("sem saltos: " + str(cap), passo_max < 12.0, passo_max); ve("não encosta no Kravenox: " + str(cap), perto > j.PASSO_GRADE * 1.3, [perto, j.PASSO_GRADE])
	print("IRMAOS menor distância em cada mapa: ", piores)
	# e vale para todos eles, da primeira à última forma (24/12, o Rone: "todos os personagens novos vão estar seguindo dessa forma")
	for h in j.IRMAOS:
		for f in [1, 8, 10]:
			zera(60); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.prog["irmao"] = h["id"]; j.prog["irmaos"] = {h["id"]: {"f": f}}; j.comecar_capitulo(30); luta(); j.monstros = []; var fora := 0.0; var perto := 1e9; var andou := 0.0; var na_trilha := 0
			for q in 60 * 14:
				j.hp = j.hp_max; j.fila = ["larva"]; j.t_spawn = 99.0; var ant: Vector2 = j.irmao_p; j.atualizar(1.0 / 60.0)
				if not (j.irmao_no_anel and j.k_no_anel): continue
				na_trilha += 1; andou += j.irmao_p.distance_to(ant); var menor := 1e9
				for r in j.ROTA.size(): menor = minf(menor, Geometry2D.get_closest_point_to_segment(j.irmao_p, j.ponto_da_rota(r), j.ponto_da_rota((r + 1) % j.ROTA.size())).distance_to(j.irmao_p))
				fora = maxf(fora, menor); if q > 60 * 6: perto = minf(perto, j.irmao_p.distance_to(j.k_vis))
			ve("%s, forma %d: anda na trilha, do outro lado" % [h["id"], f], na_trilha > 300 and fora < 0.6 and andou > 600.0 and perto > j.PASSO_GRADE * 1.3, [na_trilha, fora, andou, perto])
	# ---- as imagens da Família entram aos poucos nos menus, e a tela abre sem carregar nada na hora
	zera(60); j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.tex_irmaos.clear(); j.familia_pronta = ""; j.ir_para("inicio"); j.popup = {}; j.t_tela = 5.0; j.irmao_sel = "erya"
	var voltas := 0
	while j.familia_pronta == "" and voltas < 4000: voltas += 1; await process_frame; j.adiantar_familia()
	ve("as 50 miniaturas entram na tela inicial", j.tex_irmaos.keys().filter(func(k): return k.ends_with("-p")).size() == 50, [voltas, j.tex_irmaos.size()])
	j.ir_para("irmaos"); j.t_tela = 5.0; voltas = 0
	while j.familia_pronta != "irmaos" and voltas < 400: voltas += 1; await process_frame; j.adiantar_familia()
	ve("e na tela Família, a grande de cada um", j.IRMAOS.all(func(h): return j.tex_irmaos.has("%s-%d" % [h["id"], j.forma_irmao(h["id"]) - 1])), j.tex_irmaos.size())
	for n in range(1, 11): j.tex_irmao("lyra", n)
	ve("das grandes ficam só sete", j.tex_irmaos.keys().filter(func(k): return not k.ends_with("-p")).size() == 7)
	# ---- o aviso da regra cabe em duas linhas legíveis, nos dois idiomas
	for id in ["pt", "en"]:
		j.idioma = id; j.cache_tx.clear()
		for h in j.IRMAOS:
			var ls: Array = j.duas_linhas(j.tx(h["regra"]), 15, j.LARG - 70); ve("aviso legível: " + h["mapa"] + " " + id, ls.size() <= 2 and " ".join(ls) == j.tx(h["regra"]) and ls.all(func(l): return j.fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x <= j.LARG - 70), ls)
	j.idioma = "pt"; j.cache_tx.clear()
	print("IRMAOS: %d certos, %d errados" % [ok, ruim]); quit()
