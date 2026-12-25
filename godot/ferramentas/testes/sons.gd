# Confere os sons: arquivos, variações, espera entre iguais, volume que cansa e qual som cada ação toca.
extends SceneTree
var j
var ok := 0
var ruim := 0
func ve(nome: String, cond: bool, extra = "") -> void:
	if cond: ok += 1
	else:
		ruim += 1
		print("FALHOU: ", nome, " · ", extra)
func qual(v) -> String: return v.stream.resource_path.get_file().get_basename() if v.stream != null else ""
func tocados() -> Array: return j.vozes.filter(func(v): return v.playing).map(func(v): return qual(v))
func cala() -> void:
	for v in j.vozes: v.stop()
	j.ultimo_som = {}; j.cansaco = {}
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame; await process_frame
	j.set_process(false); j.conta_pedida = true; j.robo = false; j.vol_efeitos = 90; j.vol_musica = 0; j.mudo = false; j.aplicar_volumes(); seed(4)
	for n in j.EFEITOS:
		ve("som %s carregado" % n, j.efeitos_som.has(n) and j.efeitos_som[n].all(func(s): return s is AudioStream and s.get_length() > 0.1), j.efeitos_som.get(n))
	j.prog["liberado"] = 20; j.prog["melhorias"] = {}; j.prog["tutorial"] = true
	for c in range(1, 20): j.prog["feitos"][str(c)] = true
	j.comecar_capitulo(8); j.cena = {}; j.pagina = {}; j.escolha = {}; j.essencia = 500
	for i in j.ANEL.size():
		j.terreno[i] = ""
		j.quadros[i] = null
	# encaixar, fundir e mover
	cala(); j.loja = ["garras", "garras", "cristal"]; j.selec = ["loja", 0]; j.clique_quadro(0); ve("encaixar toca só a pedra", tocados() == ["colocar"], tocados())
	cala(); j.selec = ["loja", 1]; j.clique_quadro(0); ve("fundir toca só o fundir", tocados() == ["fusao"], tocados())
	cala(); j.selec = ["quadro", 0]; j.clique_quadro(1); ve("mover toca o toque", tocados() == ["toque"], tocados())
	# passar pelos quadros
	j.iniciar_onda(); j.fila = []; j.monstros = []; j.quadros[2] = {"id": "cristal", "nv": 2}; j.quadros[3] = {"id": "fonte", "nv": 1}; j.quadros[4] = {"id": "escudo", "nv": 1}
	cala(); j.hp = j.hp_max; j.ativar(2); ve("cristal com a vida cheia: silêncio", tocados() == [], tocados())
	cala(); j.hp = 20.0; j.ativar(2); ve("cristal curando: sussurro", tocados() == ["cura"], tocados())
	for k in 6: j.hp = 20.0; j.ativar(2)
	ve("cristal não repete em cima", tocados().size() == 1, tocados())
	cala(); j.rendeu = {}; j.ativar(3); ve("fonte: gota", tocados() == ["fonte"], tocados())
	cala(); j.escudo = 0.0; j.ativar(4); ve("escudo: ferro curto", tocados() == ["escudo"], tocados())
	cala(); j.escudo = 999.0; j.ativar(4); ve("escudo cheio: silêncio", tocados() == [], tocados())
	# variações e cansaço
	var vistos := {}; var ant := ""; var repetiu := false
	for k in 40:
		cala_vozes(); j.ultimo_som = {}; j.som("corte"); var t: Array = tocados(); vistos[t[0]] = true; repetiu = repetiu or t[0] == ant; ant = t[0]
	ve("garras: três variações, nunca duas iguais seguidas", vistos.size() == 3 and not repetiu, [vistos.keys(), repetiu])
	cala(); j.som("acerto"); var v0: float = j.vozes[0].volume_db; var v1 := 0.0
	for k in 7: cala_vozes(); j.ultimo_som = {}; j.som("acerto"); v1 = j.vozes[0].volume_db
	ve("repetido fica mais baixo", v1 < v0 - 5.0 and v1 >= v0 - 8.1, [v0, v1])
	cala(); j.vol_efeitos = 0; j.aplicar_volumes(); j.som("chefe"); ve("efeitos em zero: silêncio", tocados() == [], tocados()); j.vol_efeitos = 90; j.aplicar_volumes()
	for n in ["gema", "nivel"]:
		var usa := 0
		for linha in FileAccess.get_file_as_string("res://scripts/jogo.gd").split("\n"): usa += 1 if 'som("%s")' % n in linha else 0
		print("  usos de ", n, ": ", usa)
	print("SONS: %d certos, %d errados" % [ok, ruim]); quit()
func cala_vozes() -> void:
	for v in j.vozes: v.stop()
