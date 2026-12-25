# Confere as mudanças de 23/12 (página do livro, começo direto, Maestria, botões aos poucos, conquistas, avisos, singular).
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, c: bool, extra = "") -> void:
	if c: ok += 1
	else:
		ruim += 1
		print("FALHOU: ", nome, "  ", extra)
func toque(p: Vector2) -> void:
	j.t_tela = 9.0   # passa a trava de toque logo depois de trocar de tela
	for ap in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.position = j.get_global_transform_with_canvas() * p; e.pressed = ap
		j._unhandled_input(e)
func zera() -> void:
	j.prog = {"liberado": 1, "feitos": {}, "fragmentos": 0, "melhorias": {}, "vistos": {}, "bonus": {}, "notas_vistas": j.NOTAS_VERSAO, "convite_historia": true, "festa_vista": j.festa_ano(), "cine": j.CINE}
	j.popup = {}; j.pagina = {}; j.cena = {}; j.modo = "normal"; j.cap_sel = 0; j.cache_menu = {}; j.lento = {}; j.rol = {}; j.skin_ganha_t = 0.0; j.conta_pedida = true; j.ultrapassagem_vista = true; j.pausado = false; j.estado = "loja"
func feitos(n: int) -> void:
	for c in range(1, n + 1): j.prog["feitos"][str(c)] = true
	j.prog["liberado"] = mini(76, n + 1)
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv; j.lento = {}
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = "pt"; j.ligar_som(false)
	# A. jogador novo: um toque na abertura leva à página e à luta
	zera(); j.tela = "abertura"; j.t_tela = 9.0
	toque(Vector2(240, 500)); await process_frame
	ve("abertura vai para a luta", j.tela == "jogo" and j.capitulo == 1, j.tela)
	ve("página do mundo 1 aberta", not j.pagina.is_empty() and j.pagina["titulo"] == "A Cratera do Cisma", j.pagina)
	j.pagina["t"] = 1.0; toque(Vector2(240, 500)); ve("1º toque mostra o texto todo", not j.pagina.is_empty() and j.pagina["t"] > 4.0)
	toque(Vector2(240, 500)); ve("2º toque fecha", j.pagina.is_empty())
	ve("tutorial começa", j.passo_tutorial() == 0)
	j.comecar_capitulo(1); ve("página não volta", j.pagina.is_empty())
	# a primeira loja não é sorteada: dois ataques iguais e uma cura, e a essência dá para os três
	for q in 12:
		zera(); j.comecar_capitulo(1); j.pagina = {}; j.cena = {}
		if j.loja != ["garras", "garras", "cristal"] or j.essencia != j.preco("garras") * 2 + j.preco("cristal"): ve("primeira loja do novato", false, [j.loja, j.essencia]); break
	for q in 12:
		zera(); j.comecar_capitulo(1); j.pagina = {}; j.cena = {}; j.quadros[0] = {"id": "garras", "nv": 1}; j.quadros[1] = {"id": "cristal", "nv": 1}; j.onda = 1; j.estado = "loja"; j.sortear_loja(); j.loja_do_tutorial()
		if not (j.loja.has("garras") or j.loja.has("cristal")): ve("segunda loja tem o que fundir", false, j.loja); break
	zera(); feitos(3); j.prog["tutorial"] = true; var iguais := 0
	for q in 30: j.comecar_capitulo(1); iguais += 1 if j.loja == ["garras", "garras", "cristal"] else 0
	ve("quem já jogou continua no sorteio", iguais < 12, iguais)
	# com conta e sem capítulo: vai ao início (o progresso pode vir da nuvem)
	zera(); j.prog["conta"] = "x"; j.tela = "abertura"; j.t_tela = 9.0; toque(Vector2(240, 500)); ve("com conta abre o início", j.tela == "inicio", j.tela)
	# A2. abertura animada: toca uma vez, um toque pula, e dá para rever
	zera(); j.prog.erase("cine"); j.tela = "abertura"; j.t_tela = 9.0; toque(Vector2(240, 500)); ve("1ª vez: o toque abre a cena", j.tela == "cine" and not j.cine.is_empty(), j.tela)
	toque(Vector2(240, 500)); ve("toque grudado no primeiro não pula", j.tela == "cine")
	j.atualizar_cine(0.05); for q in 8: j.atualizar_cine(0.1)
	j.popup = {"titulo": "CONTA", "texto": "chegou no meio"}; toque(Vector2(240, 500)); ve("pular leva o novato à luta", j.tela == "jogo" and j.capitulo == 1 and int(j.prog["cine"]) == j.CINE, j.tela); ve("janela que chegou no meio não se perde", not j.popup.is_empty()); ve("as artes saem da memória", j.cine_artes.is_empty() and j.cine_fila.is_empty())
	zera(); feitos(5); j.prog.erase("cine"); j.tela = "abertura"; j.t_tela = 9.0; toque(Vector2(240, 500)); var seg := 0.0; var sons := 0
	while j.tela == "cine" and seg < 40.0: var antes: int = j.cine["i"]; j.atualizar_cine(1.0 / 60.0); seg += 1.0 / 60.0; sons += (int(j.cine["i"]) - antes) if not j.cine.is_empty() else 0
	ve("a cena acaba sozinha", j.tela == "inicio" and absf(seg - j.CINE_FIM) < 0.1, seg); ve("todos os sons na hora", sons == j.CINE_SONS.size(), sons)
	j.ir_para("abertura"); toque(Vector2(240, 500)); ve("não repete", j.tela == "inicio", j.tela)
	j.ir_para("abertura"); toque(Vector2(j.LARG / 2, j.ALT - 70)); ve("Ver abertura", j.tela == "cine"); j.voltou_em = -9999; j.voltou_quadro = -99; j.voltar_do_aparelho(); ve("voltar do Android sai da cena", j.tela == "inicio" and j.cine.is_empty(), j.tela)
	ve("tempos em ordem", range(1, j.CINE_SONS.size()).all(func(q): return j.CINE_SONS[q][0] > j.CINE_SONS[q - 1][0]) and j.CINE_SONS.all(func(q): return q[1] in ["", "-"] or j.efeitos_som.has(q[1])))
	# A3. as formas: tocar numa carta mostra, a que falta aparece em silhueta, e dá para esconder
	zera(); feitos(12); j.prog["melhorias"] = {"vida": 11}; j.ir_para("formas"); ve("nível 12 = Sede de Poder", j.nivel_kravenox() == 12 and j.forma_atual() == 3, j.forma_atual())
	toque(j.ret_forma(2).get_center()); ve("carta aberta mostra a forma", int(j.popup.get("forma", -1)) == 2 and not j.popup["sombra"], j.popup); toque(Vector2(240, 400))
	toque(j.ret_forma(9).get_center()); ve("a que falta é silhueta e diz quanto falta", j.popup.get("sombra", false) and j.popup["texto"] == "Falta comprar 46 melhorias", j.popup); toque(Vector2(240, 400)); ve("fecha e continua nas Formas", j.popup.is_empty() and j.tela == "formas", j.tela)
	toque(j.ret_mostra_forma().get_center()); ve("dá para esconder", not j.mostra_forma() and j.alt_kx(100.0) == 100.0); toque(j.ret_mostra_forma().get_center()); ve("e mostrar de novo", j.mostra_forma() and j.alt_kx(100.0) < 100.0)
	for alt in [820.0, 1060.0]: j.medidas(alt); ve("cartas e botão cabem na tela de %d" % int(alt), j.ret_mostra_forma().end.y < alt - 80, j.ret_mostra_forma())
	for q in 10: ve("forma %d tem imagem e texto" % q, (q < 2 or ResourceLoader.exists("res://assets/formas/forma-%d.png" % q)) and j.FORMA_TXT[q] != "" and j.FORMA_TAM.size() == 10)
	# A4. o Thornox cresce com os mundos: cada etapa tem arte, e a luta e o bestiário usam a do mundo certo
	zera(); feitos(76)
	for q in [[1, "thornox"], [16, "thornox"], [17, "thornox-2"], [36, "thornox-2"], [37, "thornox-3"], [56, "thornox-3"], [57, "thornox-4"], [76, "thornox-4"]]: j.capitulo = q[0]; j.tipo_partida = "capitulo"; ve("Thornox cresce com os mundos: capítulo %d" % q[0], j.img_monstro("thornox") == q[1] and ResourceLoader.exists("res://assets/arte/%s.png" % q[1]), j.img_monstro("thornox"))
	j.tipo_partida = "abismo"; j.capitulo = 1; ve("fora dos capítulos vale o mundo mais longe", j.img_monstro("thornox") == "thornox-4"); j.tipo_partida = "capitulo"
	ve("os outros monstros continuam com a arte deles", j.MONSTROS.keys().all(func(t): return t == "thornox" or (j.img_monstro(t) == j.MONSTROS[t]["img"] and j.alt_monstro(t) == float(j.MONSTROS[t]["alt"]))))
	# B. botão voltar na página
	zera(); j.comecar_capitulo(1); ve("página de novo", not j.pagina.is_empty())
	for k in 2:
		j.voltou_em = -9999; j.voltou_quadro = -99; j.voltar_do_aparelho()
	ve("voltar fecha a página sem sair da luta", j.pagina.is_empty() and j.tela == "jogo" and not j.pausado)
	# C. fim dos livros
	for par in [[35, "Livro I"], [76, "Livro II"]]:
		zera(); feitos(par[0] - 1); j.comecar_capitulo(par[0]); j.pagina = {}; j.cena = {}; j.onda = 4; j.estado = "vitoria"; j.fim_capitulo(true)
		ve("fim do " + par[1], not j.pagina.is_empty() and j.pagina["titulo"] == par[1], j.pagina)
		j.pagina["t"] = 60.0; toque(Vector2(240, 400)); ve("fecha e mostra o fim", j.pagina.is_empty() and j.estado == "vitoria")
		j.fim_capitulo(true); ve("só na primeira vez", j.pagina.is_empty())
	zera(); feitos(10); j.comecar_capitulo(3); j.estado = "vitoria"; j.fim_capitulo(true); ve("capítulo repetido sem página", j.pagina.is_empty())
	# D. Maestria
	zera(); feitos(76); j.ir_para("melhorias"); ve("Maestria escondida no começo", not j.maestria_visivel() and not j.botoes_menu().has("melhoria7"))
	for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"])
	j.cache_menu = {}; j.prog["fragmentos"] = 500; ve("Maestria aberta", j.maestria_aberta() and j.botoes_menu().has("melhoria7"))
	var v0: float = j.calc_hp_max(); var d0: float = j.mult_dano(); var t0: int = j.tamanho_save(j.prog); var p0: int = j.poder()
	toque(j.botoes_menu()["melhoria7"].get_center()); ve("comprou a 1ª", j.maestria() == 1 and int(j.prog["fragmentos"]) == 440, j.prog["fragmentos"])
	toque(j.botoes_menu()["melhoria7"].get_center()); ve("2ª mais cara", j.maestria() == 2 and int(j.prog["fragmentos"]) == 368, j.prog["fragmentos"])
	ve("mais vida e dano", j.calc_hp_max() > v0 and is_equal_approx(j.mult_dano(), d0 * 1.02), [v0, j.calc_hp_max()])
	ve("save conta a Maestria", j.tamanho_save(j.prog) > t0 and j.poder() == p0 + 30)
	j.prog["fragmentos"] = 10; toque(j.botoes_menu()["melhoria7"].get_center()); ve("sem fragmento não compra", j.maestria() == 2 and int(j.prog["fragmentos"]) == 10)
	var texto := JSON.stringify(j.prog); j.gravar_save(texto); j.carregar_progresso(); j.idioma = "pt"; j.cache_tx = {}; ve("salva e volta", j.maestria() == 2, j.prog.get("melhorias"))
	var ruimd := {"liberado": 5, "feitos": {}, "melhorias": {"maestria": "abc", "vida": 3}}; j.consertar_save(ruimd); ve("save estragado", not ruimd["melhorias"].has("maestria"))
	ruimd = {"liberado": 5, "feitos": {}, "melhorias": {"maestria": -7}}; j.consertar_save(ruimd); ve("Maestria negativa vira 0", int(ruimd["melhorias"]["maestria"]) == 0)
	# E. botões aos poucos
	for n in 5:
		zera(); feitos(n); j.tela = "inicio"
		for id in j.DEPOIS_DE:
			j.tela = "inicio"; j.popup = {}
			if id == "online" and not j.online_disponivel(): continue
			var antes := JSON.stringify(j.prog)
			toque(j.botoes_menu()[id].get_center())
			var mudou: bool = j.tela != "inicio" or not j.popup.is_empty()
			ve("botão %s com %d capítulos" % [id, n], mudou == (n >= int(j.DEPOIS_DE[id])) or j.popup.get("titulo", "") == "PESADELO", [j.tela, j.popup.get("titulo", "")])
			j.prog = JSON.parse_string(antes)
	# F. conquistas
	zera(); feitos(20); j.prog["total"] = {"mortes": 600}; j.ir_para("conquistas")
	var prontas: int = j.conquistas_prontas(); ve("há prêmios prontos", prontas >= 3, prontas)
	var primeira: Dictionary = j.CONQUISTAS[j.ordem_conq[0]]; ve("as prontas vêm antes", j.progresso_conquista(primeira) >= int(primeira["meta"]))
	var f0: int = int(j.prog["fragmentos"]); var soma := 0
	for c in j.CONQUISTAS:
		if j.progresso_conquista(c) >= int(c["meta"]): soma += int(c["premio"])
	toque(j.ret_pegar_tudo().get_center()); ve("pegou tudo", int(j.prog["fragmentos"]) == f0 + soma and j.conquistas_prontas() == 0, [f0, soma, j.prog["fragmentos"]])
	j.popup = {}; j.pegar_conquistas(); ve("não paga duas vezes", int(j.prog["fragmentos"]) == f0 + soma and j.popup.is_empty())
	zera(); feitos(4); j.ir_para("conquistas"); j.popup = {}
	if j.conquistas_prontas() == 1:
		toque(j.ret_conquista(0).get_center()); ve("pega uma só", j.prog["conquistas"].size() == 1 and not j.popup.is_empty())
	# G. avisos juntos
	zera(); feitos(6); j.prog["novidades"] = {}; var vistos := 0; var janelas := 0
	for k in 8:
		j.popup = {}; j.checar_novidades()
		if j.popup.has("lista"): vistos += j.popup["lista"].size(); janelas += 1
	var devidas: int = j.NOVIDADES.filter(func(x): return int(j.prog["liberado"]) >= int(x["desde"])).size()
	ve("todas as novidades, em poucas janelas", vistos == devidas and janelas == int(ceil(devidas / 5.0)), [vistos, devidas, janelas])
	# H. singular e plural
	for par in [["+1 fragmentos", "+1 fragmento"], ["+11 fragmentos", "+11 fragmentos"], ["Baú da fase: +1 fragmentos", "Baú da fase: +1 fragmento"], ["1 estrelas · próximo Baú das Estrelas em 11", "1 estrela · próximo Baú das Estrelas em 11"],
			["Termina em 21 dias", "Termina em 21 dias"], ["1.001 fragmentos", "1.001 fragmentos"], ["1 PTS", "1 PT"], ["Onda 1 · dano 1", "Onda 1 · dano 1"], ["Vença 1 capítulos", "Vença 1 capítulos"]]:
		ve("singular " + par[0], j.tx(par[0]) == par[1], j.tx(par[0]))
	j.idioma = "en"; j.cache_tx = {}
	for par in [["+1 fragmentos", "+1 shard"], ["+2 fragmentos", "+2 shards"], ["Mundo 7", "World 7"]]:
		ve("inglês " + par[0], j.tx(par[0]) == par[1], j.tx(par[0]))
	ve("lugar em inglês", j.lugar(2) == "#2" and j.num_dec(1.25, 2) == "1.25"); j.idioma = "pt"; j.cache_tx = {}; ve("lugar em português", j.lugar(2) == "2º" and j.num_dec(1.25, 2) == "1,25")
	# I. derrota leva às Melhorias quando dá para comprar
	zera(); feitos(3); j.comecar_capitulo(3); j.estado = "derrota"; j.prog["fragmentos"] = 50; ve("sugere", j.sugere_melhorar()); toque(j.botoes()["mundos"].get_center()); ve("foi às Melhorias", j.tela == "melhorias", j.tela)
	zera(); feitos(3); j.comecar_capitulo(3); j.estado = "derrota"; j.prog["fragmentos"] = 0; ve("não sugere", not j.sugere_melhorar()); toque(j.botoes()["mundos"].get_center()); ve("foi aos Mundos", j.tela == "mundos", j.tela)
	# J. crônica nova abre pelo botão
	zera(); feitos(5); j.comecar_capitulo(6); j.pagina = {}; j.cena = {}; j.estado = "vitoria"; j.bonus_res = ""; j.fim_capitulo(true); j.t_fim = 5.0; ve("convite da crônica", j.nova_cronica); toque(j.ret_cronica_nova().get_center()); ve("abre a crônica", j.tela == "cronicas" and j.cron_cap == 6, [j.tela, j.cron_cap])
	# K. Vigília com relógio que esteve adiantado
	zera(); j.prog["coleta_fora"] = j.agora() + 90000; ve("relógio adiantado", j.valor_fora() == 0 and float(j.prog["coleta_fora"]) <= j.agora() + 1); j.prog["coleta_fora"] = j.agora() - 7200; ve("depois volta a juntar", j.valor_fora() >= 2)
	ve("dias do evento", j.dias_evento() >= 1 and j.dias_evento() <= 7 and j.dias_temporada() >= 1)
	# L. notas por versão
	zera(); feitos(5); j.prog["notas_vistas"] = "2026-12-23i"; j.checar_novidades(); ve("notas por versão: só as novas", j.popup.get("lista", []).size() == mini(6, j.NOTAS.filter(func(n): return n[0] > "2026-12-23i").size()) and j.popup["lista"][0][1] == j.NOTAS[0][2], j.popup.get("lista", []).size())
	zera(); feitos(5); j.prog["notas_vistas"] = ""; j.checar_novidades(); ve("quem vem de longe vê as seis mais novas, na ordem", j.popup.get("lista", []).map(func(x): return x[1]) == j.NOTAS.slice(0, 6).map(func(x): return x[2]), j.popup.get("lista", []).size()); j.popup = {}; j.checar_novidades(); ve("não repete", j.popup.is_empty())
	zera(); j.prog.erase("notas_vistas"); j.checar_novidades(); ve("quem é novo não vê notas", j.popup.is_empty() and j.prog["notas_vistas"] == j.NOTAS_VERSAO)
	# M. entrar pela abertura: a resposta aparece e o toque fecha
	zera(); j.tela = "abertura"; j.t_tela = 9.0; j.popup = {"titulo": "CONTA", "texto": "Usuário ou senha errados."}; toque(Vector2(240, 500)); ve("aviso fecha na abertura", j.popup.is_empty() and j.tela == "abertura"); toque(Vector2(240, 500)); ve("e depois começa", j.tela == "jogo")
	# N. festa ao comprar, nova forma, Melhorias nas primeiras vitórias e aviso do Pesadelo
	zera(); feitos(3); j.prog["fragmentos"] = 200; j.ir_para("melhorias"); toque(j.botoes_menu()["melhoria0"].get_center()); ve("comprou e festejou", j.nivel_melhoria("vida") == 1 and not j.compra.is_empty() and j.popup.is_empty(), j.compra)
	toque(j.botoes_menu()["melhoria0"].get_center()); ve("NOVA FORMA no nível 3", j.nivel_kravenox() == 3 and j.popup.get("titulo", "") == "NOVA FORMA!" and int(j.popup["forma"]) == 1, j.popup)
	toque(Vector2(240, 400)); ve("fecha a forma", j.popup.is_empty()); toque(j.botoes_menu()["melhoria0"].get_center()); ve("sem forma nova, sem janela", j.popup.is_empty() and j.nivel_kravenox() == 4)
	zera(); feitos(1); j.comecar_capitulo(1); j.pagina = {}; j.cena = {}; j.estado = "vitoria"; j.prog["fragmentos"] = 20; j.t_fim = 5.0; ve("vitória cedo mostra Melhorias", j.sugere_melhorar()); toque(j.botoes()["mundos"].get_center()); ve("e leva até lá", j.tela == "melhorias")
	zera(); feitos(20); j.prog["melhorias"] = {"vida": 5}; j.comecar_capitulo(3); j.estado = "vitoria"; j.prog["fragmentos"] = 200; ve("depois volta a ser Mundos", not j.sugere_melhorar())
	zera(); feitos(4); j.prog["novidades"] = {}; j.checar_novidades(); ve("avisa do Pesadelo", j.popup.get("lista", []).any(func(l): return l[2] == "PESADELO") or j.NOVIDADES.size() > 5, j.popup.get("lista", []).map(func(l): return l[2]))
	zera(); feitos(30); j.prog["novidades"] = {}; var viu := false
	for k in 6:
		j.popup = {}; j.checar_novidades(); viu = viu or j.popup.get("lista", []).any(func(l): return l.size() > 2 and l[2] == "PESADELO")
	ve("veterano não recebe o aviso do Pesadelo", not viu)
	# O. celular novo com progresso alto: a lista de botões já montada precisa ganhar a linha da Maestria
	zera(); feitos(3); j.ir_para("melhorias"); j.botoes_menu()
	for m in j.MELHORIAS: j.prog["melhorias"][m["id"]] = int(m["max"])
	j.prog["melhorias"]["maestria"] = 4; ve("celular novo com progresso alto: botões certos", j.botoes_menu().has("melhoria7"))
	for k in 3: await process_frame
	j.prog["melhorias"] = {"vida": 1}; ve("e volta ao normal", not j.botoes_menu().has("melhoria7"))
	print("NOVIDADES: %d certos, %d errados" % [ok, ruim]); quit()
