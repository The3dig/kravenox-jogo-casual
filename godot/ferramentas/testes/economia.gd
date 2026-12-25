# Quanto cristal (essência) entra, de onde vem e quanto sobra em cada fase.
# -- --robo --semente=N --caps=1,5,10 --melhorias=0|meio|max  (precisa da cópia do projeto com anota())
extends SceneTree
var j
var caps := []
var ic := 0
var linhas := {}
var onda_ant := -1
var ini := 0
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func nivel(cap: int) -> Dictionary:
	# "normal": o que um robô tem ao chegar naquele capítulo (soma cresce com o capítulo)
	var tipo := arg("melhorias", "normal")
	var m := {}
	for x in j.MELHORIAS:
		var mx := int(x["max"])
		var v := 0
		if tipo == "max":
			v = mx
		elif tipo == "normal":
			v = mini(mx, int(round(mx * minf(1.0, (cap - 1) / 34.0))))
		elif tipo == "meio":
			v = mx / 2
		m[x["id"]] = v
	return m
func _initialize() -> void:
	seed(int(arg("semente", "1")))
	for c in arg("caps", "1,5,10,20").split(","):
		caps.append(int(c))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	seed(int(arg("semente", "1")))
	j.set_process(false)
func comeca() -> void:
	j.prog["melhorias"] = nivel(caps[ic])
	j.prog["liberado"] = 76
	for c in range(1, caps[ic]):
		j.prog["feitos"][str(c)] = true
	j.eco_conta = {}
	j.comecar_capitulo(caps[ic]); j.cena = {}
	onda_ant = -1
	ini = j.essencia
	print("ECO cap %d começa com %d de cristal · melhorias %s" % [caps[ic], ini, str(j.prog["melhorias"].values())])
var foi := false
func _process(_d: float) -> bool:
	if j == null:
		print("ECO: a cena não abriu")
		quit(1)
		return true
	if not foi:
		foi = true
		j.set_process(false)
		comeca()
		return false
	for _i in 4000:
		var antes: String = j.estado
		if antes in ["vitoria", "derrota"]:
			print("ECO cap %d %s na fase %d · vida %d/%d · sobrou %d · %s" % [j.capitulo, antes, j.onda, int(j.hp), int(j.hp_max), j.essencia, str(j.eco_conta)])
			ic += 1
			if ic >= caps.size():
				quit()
				return false
			comeca()
			continue
		if not j.passo_robo():
			quit()
			return false
		if antes == "loja" and j.estado == "onda":
			print("ECO   cap %d fase %d: entrou na luta com %d sobrando · %s" % [j.capitulo, j.onda, j.essencia, str(j.eco_conta)])
			j.eco_conta = {}
		j.atualizar(1.0 / 60.0)
	return false
