# Saves estragados, antigos e malucos: o jogo tem que abrir e todas as telas desenhar.
extends SceneTree
var j
var casos := []
var i := 0
var passo := 0
var telas := ["abertura", "inicio", "melhorias", "acampamento", "modos", "mundos", "ajustes", "kravenox", "formas", "irmaos", "conquistas", "bestiario", "grimorio", "cronicas", "ecos", "colecao", "missoes", "loja", "evento", "passe", "pactos", "online"]
func _initialize() -> void:
	seed(5)
	var cheio := {"irmaos": {"lyra": {"f": 4.0, "v": 5.0}, "thornox": {"f": "a"}, "seraphyne": 3, "erya": {"f": 2.0}, "mae": []}, "irmao": "lyra", "irmaos_aviso": [["lyra", 4.0], 7, ["zz", 1]], "liberado": 34.0, "feitos": {"1": true, "2": true, "33": true}, "fragmentos": 55.0, "melhorias": {"vida": 3.0, "forca": 999.0, "lixo": 4.0}, "vistos": {"larva": true}, "bonus": {"1": true}, "total": {"mortes": 10.0}, "compras": {"skin_ouro": "bau"}, "skin": "ouro", "partida": {"capitulo": 5.0, "onda": 2.0, "quadros": []}}
	casos = ["", "{", "[]", "null", "123", "{\"liberado\":\"abc\"}", "{\"liberado\":-5,\"fragmentos\":-99}", "{\"liberado\":9999,\"fragmentos\":1e18}", JSON.stringify(cheio), "{\"liberado\":3,\"skin\":\"naoexiste\",\"aura\":\"xx\",\"moldura\":7,\"eco\":\"zz\",\"modo\":\"outro\",\"idioma\":\"xx\"}", "\u0000\u0001lixo"]
	var ruins := [null, 5, "x", [], {}, true, -1.5, {"a": []}, [1, 2, {}]]
	for k in ["paginas", "conta_em", "conta_cap", "feitos", "feitos_p", "melhorias", "vistos", "bonus", "baus", "compras", "total", "conquistas", "grimorio", "obras", "pactos", "modos", "abates", "estrelas", "partida", "missoes", "passe", "evento", "novidades", "skin", "aura", "titulo", "conta", "token", "presente", "seq", "chance_skin", "coleta_fora", "abismo_dano", "vol_musica", "mudo", "eco", "tutorial", "furia_presente", "beta", "festa", "pendentes_online", "poder_env", "perfil_env", "desafio_dia", "ordem", "cine", "irmaos", "irmao", "irmaos_aviso", "irmaos_dia", "irmaos_ini"]:
		for n in 3:
			var d: Dictionary = cheio.duplicate(true)
			d[k] = ruins[randi() % ruins.size()]
			casos.append(JSON.stringify(d))
	for c in ruins:      # 23/12: a marca da abertura animada, com todo tipo de lixo
		var d: Dictionary = cheio.duplicate(true); d["cine"] = c; d["forma_escondida"] = c; casos.append(JSON.stringify(d))
	for a in OS.get_cmdline_user_args():      # --parte=1/3 : divide os casos, para rodar em paralelo
		if a.begins_with("--parte="):
			var q := a.substr(8).split("/"); var todos := casos; casos = []
			for k in todos.size():
				if k % int(q[1]) == int(q[0]) - 1: casos.append(todos[k])
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func _process(_d: float) -> bool:
	if passo == 0:
		if i >= casos.size():
			print("SAVES fim: ", casos.size(), " casos")
			quit()
			return false
		for c in [j.ARQUIVO, j.ARQUIVO_COPIA]:
			var f := FileAccess.open(c, FileAccess.WRITE)
			f.store_string(casos[i])
			f.close()
		print("CASO ", i, " ", casos[i].substr(0, 60).replace("\n", " ") if i < 11 else casos[i].substr(casos[i].length() - 70))
		j.carregar_progresso()
		j.conta_pedida = true
		j.salvar()
	j.popup = {}
	if passo < telas.size():
		j.tela = telas[passo]
		j.t_tela = 1.0
	elif passo == telas.size():
		j.comecar_capitulo(j.cap_atual())
	passo += 1
	if passo > telas.size() + 2:
		passo = 0
		i += 1
	return false
