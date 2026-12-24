# Robô esperto: joga como uma pessoa que já entendeu o jogo (troca a loja até achar peça igual, funde tudo).
# -- --robo --semente=N --caps=5,10 --melhorias=normal|max|zero [--pesadelo=1] [--irmao=lyra --forma=5] [--mapa=lyra]
extends SceneTree
var j
var caps := []
var ic := 0
var foi := false
var hpmin := 1.0
var trocas := 0
var forca_chefe := ""
var tq := 0.0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func nivel(cap: int) -> Dictionary:
	var m := {}
	for x in j.MELHORIAS:
		var mx := int(x["max"])
		m[x["id"]] = mx if arg("melhorias", "normal") == "max" else (0 if arg("melhorias", "normal") == "zero" else mini(mx, int(round(mx * minf(1.0, (cap - 1) / 34.0)))))
	return m
func _initialize() -> void:
	for c in arg("caps", "5,10").split(","):
		caps.append(int(c))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
func comeca() -> void:
	seed(int(arg("semente", "1")) * 1000 + caps[ic])
	j.prog["melhorias"] = nivel(caps[ic]); j.prog["liberado"] = 76
	for c in range(1, caps[ic]): j.prog["feitos"][str(c)] = true
	if arg("pesadelo", "") != "": j.modo = "pesadelo"
	j.prog["irmao"] = arg("irmao", ""); j.prog["irmaos"] = {arg("irmao", "x"): {"f": int(arg("forma", "1"))}}   # 24/12: quem vai junto
	if arg("mapa", "") != "": j.prog["liberado"] = caps[ic] + 1; j.comecar_irmaos(arg("mapa", ""))   # o mapa de um irmão, com a força do capítulo pedido
	else: j.comecar_capitulo(caps[ic])
	hpmin = 1.0; trocas = 0; tq = 0.0
func melhor_escolha() -> void:
	var ops: Array = j.escolha["opcoes"]; var k := 0
	for q in ops.size():
		if not ops[q].get("sombria", false): k = q; break
	j.escolher(k)
func funde() -> bool:
	for a in j.ANEL.size():
		for b in range(a + 1, j.ANEL.size()):
			var x = j.quadros[a]; var y = j.quadros[b]
			if x != null and y != null and x["id"] == y["id"] and x["nv"] == y["nv"] and x["nv"] < j.NIVEL_MAX and not x.get("lend", false) and not y.get("lend", false):
				if j.colocar(a, {"id": y["id"], "nv": y["nv"]}): j.quadros[b] = null; return true
	return false
func compras() -> void:
	var b: Dictionary = j.botoes()
	for volta in 400:
		while funde(): pass
		var fez := false
		for i in 3:
			if j.loja[i] == null or j.essencia < j.preco(j.loja[i]): continue
			var id: String = j.loja[i]; var alvo := -1; var ids := {}; var vazio := -1; var fontes := 0
			for k in j.ANEL.size():
				var q = j.quadros[k]
				if q == null:
					if vazio < 0 and j.terreno[k] != "maldita": vazio = k
					continue
				ids[q["id"]] = true
				if q["id"] == "fonte": fontes += 1
				if q["id"] == id and q["nv"] == 1: alvo = k
			if alvo < 0 and vazio >= 0:
				var livres: int = range(j.ANEL.size()).filter(func(k): return j.quadros[k] == null and j.terreno[k] != "maldita").size()
				if (ids.has(id) or ids.size() < 5) and (livres > 1 or ids.has(id)) and not (id in ["passo", "corrida"] and ids.has(id)): alvo = vazio
			if alvo >= 0:
				j.clique(b["loja%d" % i].get_center()); j.clique(j.ret_quadro(alvo).get_center()); j.selec = []; fez = true
		if fez: continue
		var custo: int = j.custo_troca() if j.has_method("custo_troca") else (0 if j.trocas_gratis > 0 else 2)
		if j.essencia - custo >= 10:
			j.clique(b["trocar"].get_center()); trocas += 1
			continue
		break
func _process(_d: float) -> bool:
	if not foi:
		foi = true; j.set_process(false); j.robo = true; comeca(); return false
	for _i in 4000:
		if j.estado == "onda":
			hpmin = minf(hpmin, j.hp / j.hp_max); tq += 1.0 / 60.0
			if j.furia >= 100.0: j.soltar_furia()
		if not j.escolha.is_empty(): melhor_escolha(); continue
		if j.estado in ["vitoria", "derrota"]:
			print("ESP %d %s %d %.2f %d %.0f %s" % [j.capitulo, "V" if j.estado == "vitoria" else "D", j.onda, hpmin, trocas, tq, forca_chefe])
			ic += 1
			if ic >= caps.size(): quit(); return false
			comeca(); continue
		if j.estado == "loja":
			compras()
			if j.onda == j.FASES - 1:
				var nv := []
				for q in j.quadros:
					if q != null: nv.append(int(q["nv"]) + (5 if q.get("lend", false) else 0))
				nv.sort(); nv.reverse(); forca_chefe = "%d" % nv.reduce(func(s, x): return s + pow(2, mini(x, 5) - 1) * (2 if x > 5 else 1), 0)
			j.clique(j.botoes()["onda"].get_center())
			if j.estado == "loja": print("ESP travou"); quit(); return false
			continue
		j.atualizar(1.0 / 60.0)
	return false
