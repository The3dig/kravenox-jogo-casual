# Escreve em JSON tudo o que o jogo vende, com nome e descrição nos dois idiomas (quem chama é lojas/produtos.py).
extends SceneTree
func _initialize() -> void:
	var j = (load("res://cenas/principal.tscn") as PackedScene).instantiate(); root.add_child(j)
	await process_frame
	var l := []; var pr: Dictionary = j.produtos()
	for id in pr:
		var it: Dictionary = j.item_loja(id); var d := {"id": j.produto_de(id), "preco": pr[id][1], "tipo": it.get("tipo", "passe"), "desde": it.get("desde", "" if it.is_empty() or str(it["preco"]).begins_with("R$") else j.dia_da_volta(id)), "volta": not it.is_empty() and not str(it["preco"]).begins_with("R$"), "tem": []}
		for x in j.conteudo_de(id):
			if x != id and not j.item_loja(x).is_empty(): d["tem"].append(j.item_loja(x)["nome"])
		if id.begins_with("passe"):
			var t := int(id.get_slice("_t", 1)); d["desde"] = Time.get_date_string_from_unix_time((j.PASSE_INICIO_DIA + (t - 1) * j.PASSE_DIAS) * 86400); d["ate"] = Time.get_date_string_from_unix_time((j.PASSE_INICIO_DIA + t * j.PASSE_DIAS - 1) * 86400); d["temporada"] = j.TEMPORADAS[t - 1]["nome"]
			d["desc"] = "A trilha paga da temporada: skins, auras, moldura, títulos e outros enfeites, e a velocidade 4× enquanto ela durar." if not "_l_" in id else "Tudo da trilha paga da temporada e, na hora, a skin lendária dela e mais um enfeite."
		else: d["desc"] = it["desc"]
		for lingua in ["pt", "en"]: j.idioma = lingua; j.cache_tx.clear(); d["nome_" + lingua] = j.tx(pr[id][0]); d["desc_" + lingua] = j.tx(d["desc"])
		l.append(d)
	print("PRODUTOS ", JSON.stringify(l)); quit()
