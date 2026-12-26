# Quanto a Horda aperta: monstros vivos por onda, vida e torre no fim. -- --caps=8,20 --niveis=1,3 --vezes=2 [--modo=horda|cacada|refugio]
extends "res://ferramentas/testes/modos.gd"
func _process(_d: float) -> bool:
	if fila.is_empty(): quit(); return false
	comecar(fila[0][0], fila[0][1]); var dt := 1.0 / 60.0; var n := 0; var soma := {}; var cont := {}; var pico := 0; var menor := 1.0; var maior_seq := 0
	while str(j.esp["fim"]) == "" and n < 60 * 420:
		n += 1
		if not j.escolha.is_empty(): j.escolher(randi() % j.escolha["opcoes"].size())
		pensar(dt); j.atualizar_esp(dt); var w := int(j.esp.get("onda", 0)) + int(j.esp.get("sala", 0)); menor = minf(menor, j.hp / j.hp_max); maior_seq = maxi(maior_seq, int(j.esp.get("seq", 0)))
		if not j.monstros.is_empty(): soma[w] = int(soma.get(w, 0)) + j.monstros.size(); cont[w] = int(cont.get(w, 0)) + 1; pico = maxi(pico, j.monstros.size())
	print("PRESSAO %s cap %d nv %d: %s em %d s · vida no fim %d%% (menor %d%%) · torre %d%% · pico %d · seguidos %d · vivos por onda %s" % [j.esp["id"], fila[0][0], fila[0][2], j.esp["fim"], n / 60, int(100 * j.hp / j.hp_max), int(100 * menor), int(100 * j.torre_hp / maxf(1.0, j.torre_max)), pico, maior_seq, str(soma.keys().map(func(k): return soma[k] / cont[k]))])
	fila.pop_front(); return false
