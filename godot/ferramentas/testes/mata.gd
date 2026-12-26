# Mata o app em momentos ao acaso enquanto alguém joga do zero, abre de novo e confere: nada some, nada dobra, a luta volta de onde estava.
#   godot --headless --path godot --fixed-fps 30 -s ferramentas/testes/mata.gd -- --semente=1 --seg=9000 --ate=30 [--real=50]
extends "res://ferramentas/testes/primeira.gd"
var mortos := 0
var erros := 0
var prox := 6.0
var esperado := {}
var t_real := 0
var onde_morreu := {}
func resumo() -> Dictionary:
	var p: Dictionary = j.prog
	return {"liberado": int(p["liberado"]), "frag": int(p["fragmentos"]) + int(p.get("pote", 0)), "melhorias": JSON.stringify(p["melhorias"]), "feitos": p["feitos"].size(), "estrelas": j.total_estrelas(),
		"compras": p.get("compras", {}).size(), "conquistas": p.get("conquistas", {}).size(), "baus": int(p.get("baus_est", 0)), "obras": JSON.stringify(p.get("obras", {})), "cenas": j.cena_vista(), "tutorial": bool(p.get("tutorial", false)), "cine": int(p.get("cine", 0))}
func luta_agora() -> Dictionary:
	var q := []
	for x in j.quadros:
		q.append("-" if x == null else "%s%d" % [x["id"], int(x["nv"])])
	return {"cap": j.capitulo, "onda": j.onda, "essencia": j.essencia, "hp": int(round(j.hp)), "quadros": ",".join(q), "bonus": j.bonus_pendente, "bencaos": str(j.bencaos), "escolha": str(j.escolha.get("titulo", ""))}
func _process(d: float) -> bool:
	if t_real == 0:
		t_real = Time.get_ticks_msec()
	if Time.get_ticks_msec() - t_real > int(arg("real", "50")) * 1000 and t < fim:
		fim = t
		print("MATA fim · %d fechamentos · %d erros · capítulo %d · onde: %s" % [mortos, erros, int(j.prog["liberado"]), str(onde_morreu)])
	if not esperado.is_empty() and j.tela == "jogo" and j.estado == "loja" and j.cena.is_empty() and j.pagina.is_empty():
		var a := luta_agora()
		for k in esperado:
			if str(a[k]) != str(esperado[k]):
				erros += 1
				print("ERRO ao voltar para a luta: %s era %s e voltou %s (cap %d onda %d)" % [k, str(esperado[k]), str(a[k]), a["cap"], a["onda"]])
		esperado = {}
	elif t > prox and t > 1.0 and j.tela != "abertura":
		mata()
		prox = t + randf_range(3.0, 30.0)
	return super(d)
func mata() -> void:
	mortos += 1
	var antes := resumo()
	var c := onde().get_slice(" cap", 0) + (" risco" if j.em_risco else "")
	onde_morreu[c] = int(onde_morreu.get(c, 0)) + 1
	esperado = luta_agora() if j.tela == "jogo" and j.estado == "loja" and not j.em_risco and j.tipo_partida == "capitulo" and j.cena.is_empty() and (j.onda > 0 or not j.quadros.all(func(q): return q == null)) else {}
	root.remove_child(j)
	j.free()
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	j.idioma = arg("idioma", "pt")
	j.conta_pedida = true
	var depois := resumo()
	for k in antes:
		if str(antes[k]) != str(depois[k]):
			erros += 1
			print("ERRO ao reabrir (%s): %s era %s e virou %s" % [c, k, str(antes[k]).left(80), str(depois[k]).left(80)])
