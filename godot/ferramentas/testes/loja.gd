# Confere a loja (25/12): catálogo, traduções, arte, telas, compra de mentira e de verdade (com um balcão de teste), restaurar,
# lançamentos por data, o Passe das temporadas e que nada à venda muda a força. E a história em sequência.
#   godot --headless --path godot -s ferramentas/testes/loja.gd
extends SceneTree
var j
var ok := 0
var ruim := 0
class Balcao extends RefCounted:
	signal precos_chegaram(precos: Dictionary)
	signal comprou(produto: String)
	signal restaurou(produtos: Array)
	signal parou(produto: String, motivo: String)
	var jeito := "paga"; var tem := []; var lista := []
	func abrir(p: Array) -> void:
		lista = p; var d := {}
		for x in p: d[x] = "$ %d.99" % (x.length() % 9)
		precos_chegaram.emit(d)
	func comprar(p: String) -> void:
		if jeito == "paga": tem.append(p); comprou.emit(p)
		else: parou.emit(p, jeito)
	func restaurar() -> void: restaurou.emit(tem)
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		if ruim < 45: print("FALHOU: ", nome, " · ", extra)
func toca(p: Vector2) -> void: j.clique_menu(p)
func em(dia: String) -> void: j.adiantado = Time.get_unix_time_from_datetime_string(dia + "T12:00:00") - Time.get_unix_time_from_system()
func limpa() -> void:
	j.popup = {}; j.ficha = {}; j.cena = {}; j.skin_ganha_t = 0.0; j.comprando = ""; j.idioma = "pt"; j.cache_tx.clear(); j.adiantado = 0.0; j.vende = false; j.pago_visivel = true; j.cobranca = null
	for k in ["skin", "aura", "moldura", "mascote", "caminho", "trajes", "eco_estelar", "teste_compras", "compras_teste", "passe", "serie_cap"]: j.prog.erase(k)
	j.prog["compras"] = {}; j.prog["liberado"] = 60; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); j.prog["convite_historia"] = true; j.prog["tutorial"] = true; j.prog["admin"] = false
	for c in range(1, 60): j.prog["feitos"][str(c)] = true
# tudo que decide a luta: vida, dano, defesa, crítico, preço, renda...
func forca() -> String:
	seed(3); j.robo = true; j.comecar_capitulo(20); j.robo = false; j.cena = {}; j.pagina = {}
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for i in j.ANEL.size(): j.quadros[i] = {"id": ids[i % 8], "nv": 2} if j.terreno[i] != "maldita" else null
	j.onda = 1; seed(4); j.iniciar_onda(); var s := ""
	for q in 900: j.atualizar(1.0 / 60.0)
	s = "%s|%.3f|%.3f|%d|%d|%.3f|%d" % [j.poder(), j.hp, j.hp_max, j.essencia, j.monstros.size(), j.k_vel, int(j.prog["fragmentos"])]
	j.estado = "loja"; j.tela = "inicio"; return s
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.ligar_som(false); j.conta_pedida = true; limpa()
	# ---- o catálogo
	var ids := {}
	for it in j.LOJA_ITENS:
		var id: String = it["id"]; ve("id repetido", not ids.has(id), id); ids[id] = true
		for k in ["nome", "preco", "tipo", "cor", "desc"]: ve("falta " + k, it.has(k), id)
		ve("nome de produto aceito pelas lojas", RegEx.create_from_string("^[a-z][a-z0-9_]{2,40}$").search(j.produto_de(id)) != null, id)
		if j.preco_tabela(it) != "": ve("preço bem escrito", RegEx.create_from_string("^R\\$ [0-9]{1,2},90$").search(j.preco_tabela(it)) != null, [it["id"], j.preco_tabela(it)])
		if not j.a_venda(it): ve("o que não se compra diz como ganhar", it.has("como") or id == "skin_pioneiro", id)
		if it.has("desde"): ve("data bem escrita", RegEx.create_from_string("^20[0-9]{2}-[01][0-9]-[0-3][0-9]$").search(it["desde"]) != null, it["desde"])
		if it.has("mundo"): ve("mundo existe", it["mundo"] >= 1 and it["mundo"] <= 24, id)
		match it["tipo"]:
			"skin":
				var t = load("res://assets/skins/%s/kravenox.png" % it["skin"]); ve("arte da skin", t != null and t.get_height() >= 600, id)
				if it["skin"] in j.SKINS_3D: ve("passos em 3D", ResourceLoader.exists("res://assets/skins/%s/anda.png" % it["skin"]) and j.enfeites()["skins"].has(it["skin"]), id)
				else: ve("passos em pontos", ResourceLoader.exists("res://assets/skins/%s/kravenox-passo-3.png" % it["skin"]), id)
			"traje":
				var n: String = "%s-%s" % [it["quem"], it["traje"]]; ve("arte do traje", ResourceLoader.exists("res://assets/trajes/%s.png" % n) and ResourceLoader.exists("res://assets/trajes/%s-p.png" % n) and j.enfeites()["trajes"].has(n), id); ve("nome do traje", id == "traje_%s_%s" % [it["quem"], it["traje"]] and not j.irmao_def(it["quem"]).is_empty(), id)
			"mascote": ve("arte do mascote", ResourceLoader.exists("res://assets/mascotes/%s.png" % id.trim_prefix("mascote_")), id)
			"caminho": ve("arte do caminho", j.CAMINHOS.has(id) and ResourceLoader.exists("res://assets/lajes/mundo-%02d.png" % j.CAMINHOS[id][0]), id)
			"pacote": for x in it["itens"]: ve("o pacote tem coisas que existem", not j.item_loja(x).is_empty(), [id, x])
			"aura", "moldura", "conforto": pass
			_: ve("tipo conhecido", false, it["tipo"])
	ve("cada passo em 3D tem dono", j.SKINS_3D.all(func(s): return ids.has("skin_" + s)))
	j.idioma = "en"; j.cache_tx.clear()
	for it in j.LOJA_ITENS:
		for k in ["nome", "desc", "como"]: if it.has(k): ve("inglês", j.tx(it[k]) != it[k] or it[k] == "Kravenox", it[k])
	for t in j.TEMPORADAS:
		ve("temporada em inglês", j.tx(t["nome"]) != t["nome"], t["nome"])
		for tr in ["gratis", "pago"]: for n in t[tr]: if t[tr][n].has("titulo"): ve("título em inglês", j.tx(t[tr][n]["titulo"]) != t[tr][n]["titulo"], t[tr][n])
	# ---- nada à venda muda a força
	limpa(); var base := forca(); ve("a medida se repete", forca() == base, base)
	for it in j.LOJA_ITENS:
		if it["tipo"] == "conforto": continue
		limpa(); j.prog["compras"][it["id"]] = "loja"; for x in it.get("itens", []): j.prog["compras"][x] = "loja"
		j.usar_item(it, true); var f := forca(); ve("não muda a força", f == base, [it["id"], base, f])
	# ---- desconto dos pacotes: conta certa e nunca ao contrário
	for it in j.LOJA_ITENS: if it["tipo"] == "pacote": ve("pacote vale a pena", it["id"] == "apoiador" or j.desconto_do_pacote(it) >= 15 and j.desconto_do_pacote(it) <= 60, [it["id"], j.desconto_do_pacote(it)])
	for t in range(1, j.TEMPORADAS.size()):
		var soma: float = j.preco_num(j.PASSE_PRECO); for x in j.TEMPORADAS[t]["lendario"]: ve("o que vem no Lendário existe e se vende", j.a_venda(j.item_loja(x)), x); soma += j.preco_num(j.preco_tabela(j.item_loja(x)))
		ve("o Lendário vale a pena", soma > j.preco_num(j.PASSE_LENDARIO_PRECO) + 2, soma)
	# ---- as telas: três alturas, dois idiomas, com e sem compra, em cada mês
	for alt in [820.0, 930.0, 1040.0]:
		for lingua in ["pt", "en"]:
			for dia in ["2026-12-25", "2027-01-20", "2027-02-20", "2027-03-20", "2027-07-01"]:
				for caso in ["teste", "site", "app"]:
					limpa(); j.ALT = alt; j.idioma = lingua; j.cache_tx.clear(); em(dia); j.pago_visivel = caso != "app"
					if caso == "teste": j.prog["admin"] = true; j.prog["teste_compras"] = true
					for aba in j.ABAS_LOJA:
						j.ir_para("loja"); j.popup = {}; j.aba_loja = aba[0]; j.cache_loja = {}
						var l: Array = j.blocos_loja(); var antes := Rect2()
						for b in l:
							var r: Rect2 = b["r"]; ve("dentro da tela", r.position.x >= 0 and r.end.x <= 480, [aba[0], b["t"]])
							ve("um não cobre o outro", not r.grow(-1).intersects(antes) , [aba[0], b["t"], r, antes]); antes = r
							if b["t"] == "carta":
								ve("nome cabe na carta", j.fonte.get_string_size(j.nome_curto(b["it"]), 0, -1, 10).x <= r.size.x - 12, j.nome_curto(b["it"]))
								var es: Array = j.estado_item(b["it"]) if b["it"]["id"] != "" else ["Em uso"]; ve("botão tem texto", str(es[0]) != "", b["it"]["id"])
								if caso == "app": ve("no app sem a compra ligada nada pago aparece", not j.a_venda(b["it"]) or j.de_graca(b["it"]), b["it"]["id"])
								if b["it"].has("desde"): ve("só aparece depois da data", dia >= b["it"]["desde"], [dia, b["it"]["id"]])
						if caso == "app": ve("no app sem a compra não há preço nem pacote", l.all(func(b): return not b["t"] in ["pacote", "destaque", "restaurar"]), aba[0])
						ve("rola até o fim", j.rol_loja_max() >= 0.0 and (l.is_empty() or j.topo_da_loja() + l[-1]["r"].end.y - j.rol_loja_max() <= alt - 80), [aba[0], alt])
	j.ALT = 1040.0
	# ---- os lançamentos chegam sozinhos
	limpa(); em("2027-01-15"); ve("antes do dia não aparece", not j.visivel_na_loja(j.item_loja("skin_ossos"))); em("2027-01-16"); ve("no dia aparece", j.visivel_na_loja(j.item_loja("skin_ossos")) and j.novo_na_loja(j.item_loja("skin_ossos"))); ve("e vira o destaque", j.destaques()[0] == "skin_ossos", j.destaques())
	em("2027-03-20"); ve("depois de um mês deixa de ser novo", not j.novo_na_loja(j.item_loja("skin_ossos")))
	# ---- o que foi do Passe volta sozinho, três meses depois: o pago, avulso; o grátis, nos baús
	for caso in [["skin_rubro", "2027-03-17", "R$ 6,90"], ["aura_aurora", "2027-03-17", "R$ 2,90"], ["skin_galaxia", "2027-04-16", "R$ 6,90"], ["mascote_livrovazio", "2027-05-16", "R$ 3,90"], ["skin_reiasas", "2027-06-15", "R$ 9,90"], ["traje_thornox_ossos", "2027-06-15", "R$ 4,90"]]:
		limpa(); j.vende = true; j.abrir_cobranca(Balcao.new()); j.cobranca = j.cobranca; var it: Dictionary = j.item_loja(caso[0]); var dia: String = caso[1]; ve("o dia da volta", j.dia_da_volta(caso[0]) == dia, [caso, j.dia_da_volta(caso[0])])
		em(Time.get_date_string_from_unix_time(int(Time.get_unix_time_from_datetime_string(dia)) - 86400)); ve("na véspera ainda não", not j.a_venda(it) and str(j.estado_item(it)[0]) == "Volta " + j.data_curta(dia), j.estado_item(it)); j.abrir_ficha(caso[0]); j.ficha["t"] = 1.0; toca(j.ret_ficha("agir").get_center()); ve("a ficha diz quando volta", j.data_curta(dia) in str(j.popup.get("texto", "")) and j.tela != "passe", j.popup); j.popup = {}
		em(dia); ve("no dia volta, com preço", j.a_venda(it) and j.preco_tabela(it) == caso[2] and j.novo_na_loja(it) and j.visivel_na_loja(it), [caso, j.estado_item(it)]); j.precos_loja = {}; ve("e o botão mostra o preço", str(j.estado_item(it)[0]) == caso[2], j.estado_item(it))
	limpa(); em("2027-03-16"); ve("a grátis ainda não sai no baú", j.skins_do_bau().size() == 4, j.skins_do_bau()); em("2027-03-17"); ve("a grátis passa a sair no baú", "cisma" in j.skins_do_bau() and j.skins_do_bau().size() == 5 and j.de_graca(j.item_loja("skin_cisma")) and not j.a_venda(j.item_loja("skin_cisma")), j.skins_do_bau()); em("2027-07-01"); ve("todas as grátis, no fim", j.skins_do_bau().size() == 8, j.skins_do_bau())
	for t in j.TEMPORADAS.size():
		var soma_t := 0.0
		for n in j.TEMPORADAS[t]["pago"]: if j.TEMPORADAS[t]["pago"][n].has("item"): soma_t += j.preco_num(j.preco_tabela(j.item_loja(j.TEMPORADAS[t]["pago"][n]["item"])))
		ve("o Passe segue sendo o melhor negócio", soma_t > j.preco_num(j.PASSE_PRECO) * 1.5, [t + 1, soma_t])
	# ---- comprar de mentira, no teste do dono
	limpa(); j.prog["teste_compras"] = true; ve("só o dono liga o teste", OS.is_debug_build() or not j.teste_da_loja()); j.prog["admin"] = true
	for id in j.produtos():
		if id.begins_with("passe"): continue
		j.popup = {}; j.comprar(id); ve("pede confirmação no teste", str(j.popup.get("acao", ["", ""])[1]) == "teste:" + id, id); j.popup = {}; j.acao_popup("teste:" + id)
		for x in j.conteudo_de(id): ve("ganhou no teste", j.tem(x), [id, x])
		ve("não mistura com o que é de verdade", j.prog["compras"].is_empty(), id)
	j.prog["teste_compras"] = false; ve("desligou, some", not j.tem("skin_espinhos") and j.skin_atual() == "" and j.mascote_atual() == "" and j.caminho_atual() == "" and j.traje_de("thornox") == "")
	# ---- comprar de verdade, com o balcão de teste
	limpa(); var b1 := Balcao.new(); j.vende = true; j.abrir_cobranca(b1); ve("manda a lista toda", b1.lista.size() == j.produtos().size() and "kx_skin_espinhos" in b1.lista and "kx_passe_l_t3" in b1.lista, b1.lista.size())
	ve("mostra o preço da loja do celular", str(j.estado_item(j.item_loja("skin_espinhos"))[0]).begins_with("$ "), j.estado_item(j.item_loja("skin_espinhos")))
	for id in j.produtos():
		j.popup = {}; j.comprar(id)
		for x in j.conteudo_de(id): ve("pagou, recebeu", j.prog["compras"].has(x), [id, x])
		ve("pronto para a próxima", j.comprando == "", id)
	var guardado: int = j.prog["compras"].size(); j.entregar("skin_espinhos"); ve("o aviso repetido não repete nada", j.prog["compras"].size() == guardado); j.entregar("nao_existe"); ve("produto desconhecido não faz nada", j.prog["compras"].size() == guardado)
	limpa(); j.vende = true; j.abrir_cobranca(b1); j.restaurar_compras(); ve("restaurar devolve tudo", j.prog["compras"].size() == guardado, [j.prog["compras"].size(), guardado]); j.popup = {}; j.restaurar_compras(); ve("restaurar de novo avisa que está certo", not j.popup.is_empty())
	for jeito in ["cancelou", "pendente", "sem_internet", "erro", "outra coisa"]:
		limpa(); var b2 := Balcao.new(); b2.jeito = jeito; j.vende = true; j.abrir_cobranca(b2); j.comprar("skin_futuro"); ve("não pagou, não recebeu", j.prog["compras"].is_empty() and j.comprando == "", jeito); ve("avisa, menos quando a pessoa desistiu", j.popup.is_empty() == (jeito == "cancelou"), jeito)
	limpa(); j.comprar("skin_futuro"); ve("sem loja nenhuma, nada acontece", j.prog["compras"].is_empty() and j.comprando == "" and j.popup.is_empty())
	# ---- os toques: cada carta de cada aba, a ficha, voltar
	limpa(); j.prog["admin"] = true; j.prog["teste_compras"] = true
	for aba in j.ABAS_LOJA:
		j.ir_para("loja"); j.popup = {}; j.ficha = {}; j.cache_loja = {}; toca(j.ret_aba_loja(j.ABAS_LOJA.find(aba)).get_center()); ve("troca de aba", j.aba_loja == aba[0], aba)
		j.cache_loja = {}; var l2: Array = j.blocos_loja().duplicate()
		for b in l2:
			if not b["t"] in ["carta", "pacote", "destaque"]: continue
			j.ir_para("loja"); j.popup = {}; j.ficha = {}; j.cache_loja = {}; j.rol_loja = clampf(b["r"].get_center().y - 200, 0, j.rol_loja_max()); var p: Vector2 = b["r"].get_center() + Vector2(0, j.topo_da_loja() - j.rol_loja)
			if p.y > j.ALT - 86: continue
			toca(p); var meu: bool = b["t"] == "carta" and j.e_meu(b["it"]) and b["it"]["tipo"] != "conforto"; ve("abre a ficha", j.ficha.is_empty() == meu, [aba[0], b["t"], b.get("it", {}).get("id", "")])
			if not j.ficha.is_empty(): j.ficha["t"] = 1.0; j.voltou_em = -9999; j.voltou_quadro = -99; j.voltar_do_aparelho(); ve("o voltar do aparelho fecha a ficha", j.ficha.is_empty() and j.tela == "loja")
	j.ir_para("loja"); j.abrir_ficha("mascote_chama"); j.ficha["t"] = 1.0; toca(j.ret_ficha("agir").get_center()); ve("comprar pela ficha", j.popup.has("acao")); j.popup["ra"] = Rect2(100, 100, 100, 50); toca(Vector2(150, 120)); ve("comprou e já usa", j.mascote_atual() == "mascote_chama"); j.popup = {}
	j.abrir_ficha("mascote_chama"); j.ficha["t"] = 1.0; toca(j.ret_ficha("agir").get_center()); ve("tirar", j.mascote_atual() == ""); toca(j.ret_ficha("voltar").get_center()); ve("a seta fecha", j.ficha.is_empty())
	# ---- o Passe, em cada temporada
	for caso in [["2026-12-28", 2], ["2027-01-20", 3], ["2027-02-20", 4]]:
		for lend in [false, true]:
			limpa(); em(caso[0]); var b3 := Balcao.new(); j.vende = true; j.abrir_cobranca(b3); ve("temporada do dia", j.temporada_idx() + 1 == caso[1], caso); j.ir_para("passe"); j.popup = {}; ve("ainda não é dono", not j.passe_pago() and j.temporada_tem_pago())
			toca(j.ret_comprar_passe(lend).get_center()); ve("explica antes de cobrar", j.popup.has("acao") and j.popup["lista"].size() == (4 if lend else 3), j.popup); j.popup["ra"] = Rect2(100, 100, 100, 50); toca(Vector2(150, 120)); ve("liberou", j.passe_pago(), caso); ve("4x junto", j.tem("vel4"))
			for x in j.temporada_def()["lendario"]: ve("o extra só vem no Lendário", j.prog["compras"].has(x) == lend, x)
			j.popup = {}; j.estado_passe(); var tot: Dictionary = j.prog.get("total", {}); tot["vitorias"] = int(tot.get("vitorias", 0)) + 2000; j.prog["total"] = tot
			for tr in ["gratis", "pago"]:
				for n in j.temporada_def()[tr]:
					ve("dá para pegar", j.passe_pode_pegar(tr, n), [tr, n]); j.popup = {}; j.skin_ganha_t = 0.0; j.pegar_passe(tr, n); ve("não pega duas vezes", not j.passe_pode_pegar(tr, n))
					var it: String = str(j.temporada_def()[tr][n].get("item", "")); if it != "": ve("ficou com o prêmio", j.tem(it), it); ve("o nível escrito no item é o do Passe", ("nível %d da trilha %s" % [n, "grátis" if tr == "gratis" else "paga"]) in str(j.item_loja(it)["como"]) and ("temporada %d" % caso[1]) in str(j.item_loja(it)["como"]), it)
	# ---- a história em sequência
	limpa(); j.prog["liberado"] = 6; j.prog["feitos"] = {"1": true, "2": true, "3": true, "4": true, "5": true}
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv; j.prog["irmaos_ini"] = true; j.prog["irmaos_ini2"] = true; j.prog["irmaos_aviso"] = []; j.prog.erase("convite_historia"); j.prog["cena_ate"] = 0; j.popup = {}; j.ir_para("inicio"); ve("convida quem já jogou", str(j.popup.get("acao", ["", ""])[1]) == "historia", j.popup); j.popup["ra"] = Rect2(100, 100, 100, 50); toca(Vector2(150, 120)); ve("começa do primeiro", j.em_serie() and j.cena["cap"] == 1, j.cena.get("cap"))
	var caps := [1]; var n_ := 0
	while not j.cena.is_empty() and n_ < 400:
		j.andar_cena(0.6); j.passar_cena(); n_ += 1
		if not j.cena.is_empty() and j.cena["cap"] != caps[-1]: caps.append(j.cena["cap"])
	ve("passa pelos cinco, em ordem", caps == [1, 2, 3, 4, 5], caps); ve("no fim avisa e zera", not j.popup.is_empty() and j.serie_parada() == 0, j.popup); ve("não marca como vista jogando", int(j.prog["cena_ate"]) == 0)
	j.popup = {}; j.ir_para("inicio"); ve("convida uma vez só", str(j.popup.get("acao", ["", ""])[1]) != "historia"); j.popup = {}
	j.assistir_historia(3); j.andar_cena(2.0); var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true; ev.position = j.get_global_transform_with_canvas() * j.ret_pular_cena().get_center(); j._unhandled_input(ev); ve("próxima", j.cena["cap"] == 4); ev.position = j.get_global_transform_with_canvas() * j.ret_sair_serie().get_center(); j._unhandled_input(ev); ve("sair guarda o lugar", j.cena.is_empty() and j.serie_parada() == 4, j.serie_parada())
	j.ir_para("cronicas"); j.popup = {}; toca(j.botoes_menu()["cr_serie"].get_center()); ve("continua de onde parou", j.em_serie() and j.cena["cap"] == 4); j.cena = {}
	for alt in [820.0, 900.0, 1040.0]: j.ALT = alt; j.cache_menu = {}; var bm: Dictionary = j.botoes_menu(); ve("botões das Crônicas sem se cobrir", not bm["cr_serie"].intersects(bm["cr_rpg"]) and not bm["cr_rpg"].intersects(bm["cr_cena"]) and bm["cr_cena"].end.y < j.y_cronica("fita") and bm["cr_serie"].position.y > j.y_cronica("fita") + j.QUADRO.y, [alt, bm["cr_serie"], bm["cr_rpg"], bm["cr_cena"]])
	j.ALT = 1040.0; j.cache_menu = {}
	# ---- progresso estragado não derruba nada
	for v in [null, 5, "x", [], {"a": []}, true, -3, "skin_nao_existe", {"thornox": 7}, {"thornox": "ossos"}]:
		for k in ["skin", "aura", "moldura", "mascote", "caminho", "trajes", "compras_teste", "serie_cap", "convite_historia", "teste_compras"]:
			limpa(); j.prog[k] = v; j.prog["admin"] = true; j.ir_para("loja"); j.popup = {}; j.cache_loja = {}; j.blocos_loja(); j.mascote_atual(); j.caminho_atual(); j.traje_de("thornox"); j.serie_parada(); j.faixa_lajes(); j.prog["teste_compras"] = true; j.comprar("mascote_chama"); j.acao_popup("teste:mascote_chama"); ve("segue de pé", true)
	print("%d certos, %d errados" % [ok, ruim]); quit(1 if ruim > 0 else 0)
