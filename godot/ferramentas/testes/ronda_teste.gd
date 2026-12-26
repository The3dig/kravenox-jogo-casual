# A ronda do dono: liga o personagem de teste (tudo no máximo) e fotografa cada tela, no começo, no meio e no fim da rolagem, e lutas do fim do jogo.
#   xvfb-run -a -s "-screen 0 1200x1300x24" $G --path . --resolution 540x960 -s ferramentas/testes/ronda_teste.gd -- --saida=/tmp/r --idioma=pt [--parte=telas|lutas|modos]
extends SceneTree
var j
var S := ""
var n := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="): return a.substr(nome.length() + 3)
	return padrao
func foto(nome: String) -> void:
	for q in 3: await process_frame
	n += 1
	root.get_texture().get_image().save_jpg("%s/%03d-%s.jpg" % [S, n, nome], 0.86)
func limpa() -> void:
	j.popup = {}; j.fila_avisos = []; j.pausado = false; j.skin_ganha_t = 0.0; j.escolha = {}; j.perfil_aberto = {}; j.cena = {}; j.pagina = {}; j.ficha = {}; j.conta_pedida = true; j.ultrapassagem_vista = true
func anda(seg: float) -> void:
	for q in int(seg * 60):
		j.hp = maxf(j.hp, j.hp_max * 0.6)
		if j.tela == "especial": j.torre_hp = maxf(j.torre_hp, j.torre_max * 0.7); j.atualizar_esp(1.0 / 60.0)
		else: j.atualizar(1.0 / 60.0)
func monta(nv: int) -> void:
	var ids := ["garras", "espinhos", "raio", "cristal", "esmagamento", "rasgo", "fonte", "escudo"]
	for k in j.ANEL.size():
		if j.terreno[k] != "maldita" and k % 5 != 4: j.quadros[k] = {"id": ids[k % 8], "nv": clampi(nv - k % 2, 1, j.NIVEL_MAX_PECA if "NIVEL_MAX_PECA" in j else 5)}
func _initialize() -> void:
	S = arg("saida", "/tmp"); seed(11); j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.idioma = arg("idioma", "pt"); j.cache_tx = {}; j.ligar_som(false); limpa(); j.prog["cena_ate"] = 0
	j.prog["conta"] = "Rone"; j.prog["token"] = "x"; j.prog["nome_duelo"] = "Rone"; j.prog["liberado"] = 9; j.prog["fragmentos"] = 73; j.prog["notas_vistas"] = j.NOTAS_VERSAO
	var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv; j.ir_para("inicio"); j.ligar_teste(); print("TESTE LIGADO: ", j.em_teste()); await process_frame; await process_frame; limpa()
	var parte := arg("parte", "telas")
	if parte == "telas":
		for t in arg("telas", "inicio,mundos,melhorias,acampamento,modos,ajustes,kravenox,formas,irmaos,colecao,bestiario,missoes,conquistas,pactos,grimorio,ecos,cronicas,loja,passe,evento,online,ranking,ordem,duelo,jogos,beta,sugestoes").split(","):
			limpa(); j.ir_para(t); j.t_tela = 9.0; limpa(); await foto(t)
			var mx: float = j.rol_max()
			if mx > 40.0:
				var passos: int = clampi(int(ceil(mx / 1300.0)), 1, 6)
				for k in range(1, passos + 1):
					j.rol_vel = 0.0
					if t == "mundos": j.rolagem = mx * k / passos
					elif t == "loja": j.rol_loja = mx * k / passos
					elif t == "passe": j.rol_passe = mx * k / passos
					else: j.rol[t] = mx * k / passos
					await foto("%s-%d" % [t, k])
	elif parte == "janelas":
		for x in ["presente", "missoes", "baus", "evento", "desafio", "abismo", "pactos", "fora", "irmaos", "avatar", "passe", "online"]:
			limpa(); j.ir_para("inicio"); j.t_tela = 9.0; limpa(); j.clique_menu(j.botoes_menu()[x].get_center()); j.t_tela = 9.0
			for q in 30: await process_frame
			await foto("toque-" + x); j.robo = false
		for i in j.MONSTROS.size():
			if i % 3 != 0: continue
			limpa(); j.ir_para("bestiario"); limpa(); j.popup = {"monstro": j.MONSTROS.keys()[i], "t": 3.0, "titulo": j.MONSTROS[j.MONSTROS.keys()[i]]["nome"], "texto": ""}; await foto("bicho-" + j.MONSTROS.keys()[i])
		for id in ["skin_silencio", "traje_thornox_ossos", "mascote_corvo", "caminho_estrelas", "aura_estrelas", "moldura_vitral", "pacote_silencio"]:
			if j.item_loja(id).is_empty(): continue
			limpa(); j.ir_para("loja"); limpa(); j.ficha = {"id": id, "t": 3.0}
			for q in 12: await process_frame
			await foto("ficha-" + id)
	elif parte == "auras":
		for id in j.AURAS:
			limpa(); j.prog["aura"] = "coroa" if id == "coroa" else "aura_" + id; j.prog["moldura"] = ["ouro", "moldura_brasa", "moldura_cisma", "moldura_estrelas", "moldura_vitral", "moldura_corte"][n % 6]; j.modo = "normal"; j.comecar_capitulo(20 + n); limpa(); monta(3); j.onda = 1; j.iniciar_onda(); limpa(); await anda(4.0 + n * 0.3); await foto("luta-" + id)
		for id in arg("quais", "gelo,vazio,aurora,magma,runas,sol,manha,corte").split(","): limpa(); j.prog["aura"] = "aura_" + id; j.ir_para("inicio"); j.t_tela = 9.0; limpa(); await foto("inicio-" + id)
		for id in ["aura_gelo", "aura_eclipse", "aura_fonte", "aura_tinta", "moldura_vitral", "moldura_brasa", "mascote_corvo"]:
			limpa(); j.ir_para("loja"); limpa(); j.ficha = {"id": id, "t": 3.0}
			for q in 14: await process_frame
			await foto("ficha-" + id)
		limpa(); j.ir_para("loja"); j.aba_loja = "mais" if "aba_loja" in j else ""; limpa()
		for q in 40: await process_frame
		await foto("loja-mais")
	elif parte == "vendas":
		for ab in j.ABAS_LOJA:
			limpa(); j.ir_para("loja"); j.aba_loja = ab[0]; j.rol_loja = 0.0; limpa()
			for q in 30: await process_frame
			var mx: float = j.rol_max(); var np: int = clampi(int(ceil(mx / 560.0)), 0, 7)
			for k in np + 1:
				j.rol_vel = 0.0; j.rol_loja = mx * k / maxi(1, np); await foto("loja-%s-%d" % [ab[0], k])
		for so_gratis in [false]:
			limpa(); j.ir_para("passe"); j.t_tela = 9.0; limpa()
			var mx: float = j.rol_max(); var np: int = clampi(int(ceil(mx / 480.0)), 1, 9)
			for k in np + 1:
				limpa(); j.rol_vel = 0.0; j.rol_passe = mx * k / np; await foto("passe-%d" % k)
		for id in ["apoiador", "pacote_silencio", "pacote_familia", "aura_ouro", "aura_aurora", "aura_marca", "aura_corte", "moldura_cisma", "moldura_estrelas", "moldura_corte"]:
			if j.item_loja(id).is_empty(): print("SEM ITEM ", id); continue
			limpa(); j.ir_para("loja"); limpa(); j.ficha = {"id": id, "t": 3.0}
			for q in 14: await process_frame
			await foto("ficha-" + id)
		for m in ["mascote_corvo", "mascote_chama"]:
			limpa(); j.prog["mascote"] = m; j.modo = "normal"; j.comecar_capitulo(30 if m == "mascote_corvo" else 12); limpa(); monta(4); j.onda = 1; j.iniciar_onda(); limpa(); await anda(5.0); await foto("luta-" + m)
			j.ir_para("inicio"); j.t_tela = 9.0; limpa(); await foto("inicio-" + m)
	elif parte == "modojan":
		for x in ["horda", "colosso", "refugio", "cacada"]: limpa(); j.ir_para("modos"); j.t_tela = 9.0; limpa(); j.modo_aberto = x; await foto("janela-" + x)
	elif parte == "camp":
		# o acampamento vazio, no meio e pronto; e o momento de uma compra
		var N := [[0, 0, 0, 0, 0, 0], [1, 0, 1, 0, 0, 0], [2, 1, 1, 2, 0, 1], [3, 2, 2, 1, 3, 2], [3, 3, 3, 3, 3, 3]]
		for q in N.size():
			var ob := {}
			for i in j.CONSTRUCOES.size(): ob[j.CONSTRUCOES[i]["id"]] = N[q][i]
			j.prog["obras"] = ob; j.prog["fragmentos"] = 60 if q < 3 else 900; limpa(); j.ir_para("acampamento"); j.t_tela = 9.0; j.obra_foco = -1; limpa(); await foto("camp-%d" % q)
		j.prog["obras"]["forja"] = 1; j.prog["fragmentos"] = 900; j.clique_menu(j.botoes_menu()["obra2"].get_center())
		for q in 8: await process_frame
		await foto("camp-compra")
	elif parte == "avisos":
		# os avisos: com prêmio, com assunto e com coisa da loja
		var A := [{"titulo": "EVENTO CUMPRIDO!", "texto": "+80 fragmentos", "valor": 80, "extra": "Semana da Caçada", "t": 1.0}, {"titulo": "BAÚ DO DIA", "texto": "Já aberto hoje. Volte amanhã para outro!"}, {"titulo": "DESAFIO DO DIA", "texto": "Você já usou a tentativa de hoje. Um novo desafio chega amanhã!"},
			{"titulo": "PERSONAGEM DE TESTE", "texto": "Tudo aberto e no nível máximo. O seu progresso de verdade está guardado, e nada daqui vai para a conta nem para o ranking. Para voltar: Ajustes, Apagar o personagem de teste."}, {"titulo": "MODOS", "texto": "Vença o capítulo 4 para liberar os modos"}]
		for k in ["skin_lenda", "aura_sol", "moldura_espinhos", "mascote_corvo"]:
			var it: Dictionary = j.item_loja(k)
			if not it.is_empty(): A.append({"titulo": "É SEU!", "texto": "Você ganhou o %s: %s." % [it["nome"], it["desc"]], "item": it["id"]})
		for q in A.size(): limpa(); j.ir_para("inicio"); limpa(); j.popup = A[q]; j.popup["t"] = 1.0; await foto("aviso-%d" % q)
	elif parte == "familia":
		for h in j.IRMAOS: limpa(); j.comecar_irmaos(h["id"]); limpa(); monta(5); j.onda = 3; j.iniciar_onda(); limpa(); await anda(8.0); await foto("mapa-" + h["id"]); j.ir_para("irmaos"); limpa()
	elif parte == "fins":
		for x in [76, -76, 40]: limpa(); j.modo = "pesadelo" if x < 0 else "normal"; j.comecar_capitulo(absi(x)); limpa(); monta(5); j.estado = "vitoria"; j.premio_fim = 24; j.t_fim = 5.0; await foto("venceu%d" % x)
		limpa(); j.modo = "normal"; j.comecar_capitulo(58); limpa(); monta(5); j.onda = 4; j.estado = "derrota"; j.premio_fim = 3; j.t_fim = 5.0; await foto("perdeu"); limpa(); j.comecar_abismo(); limpa(); j.onda = 19; j.dano_partida = 1734500; j.abismo_novo_rec = true; j.estado = "derrota"; j.premio_fim = 32; j.t_fim = 5.0; await foto("abismo-fim")
		for m in ["horda", "colosso", "refugio", "cacada"]: limpa(); j.comecar_modo(m); await anda(2.0); j.esp["pontos"] = 10 if m != "colosso" else 928450; j.esp["premio"] = 44; j.esp["fim"] = "venceu"; j.esp["abriu"] = true; j.esp["recorde"] = true; await foto("fim-" + m)
	elif parte == "lutas":
		for x in arg("caps", "1,8,19,27,36,43,51,58,65,72,76,-40,-76").split(","):
			var c: int = absi(int(x)); limpa(); j.modo = "pesadelo" if int(x) < 0 else "normal"; j.comecar_capitulo(c); limpa(); monta(5); j.onda = 4; j.iniciar_onda(); limpa(); await anda(9.0); await foto("cap%s" % x); j.onda = 99; limpa()
			await anda(4.0); await foto("cap%s-b" % x); j.ir_para("mundos"); limpa()
	else:
		if arg("aura", "") != "": j.prog["aura"] = arg("aura", ""); j.prog["moldura"] = arg("moldura", "moldura_vitral")
		for m in ["horda", "colosso", "refugio", "cacada"]: limpa(); j.comecar_modo(m); await anda(10.0); await foto(m); await anda(9.0); await foto(m + "-b"); j.ir_para("modos")
		limpa(); j.comecar_abismo(); limpa(); monta(5); j.onda = 12; j.iniciar_onda(); limpa(); await anda(9.0); await foto("abismo"); j.ir_para("modos"); limpa(); j.comecar_desafio(); limpa(); monta(5); j.onda = 3; j.iniciar_onda(); limpa(); await anda(7.0); await foto("desafio")
	print("FOTOS ", n); quit()
