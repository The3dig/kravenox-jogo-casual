# O botão voltar do Android chega em dobro: cada toque só pode valer uma vez.
extends SceneTree
var j
var lento := false
func toque() -> void:
	for k in 8:            # um toque novo, bem depois do anterior
		await process_frame
	OS.delay_msec(400)
	j._notification(1007)  # NOTIFICATION_WM_GO_BACK_REQUEST, duas vezes
	if lento:              # celular lento: o segundo aviso vem 2 quadros depois, com 1 segundo entre eles
		await process_frame
		OS.delay_msec(500)
		await process_frame
		OS.delay_msec(500)
	j._notification(1007)
func ok(nome: String, v: bool, x = "") -> void:
	print(("OK    " if v else "FALHA ") + nome + "  " + str(x))
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	await process_frame
	j.conta_pedida = true; j.popup = {}
	ok("número do aviso", j.NOTIFICATION_WM_GO_BACK_REQUEST == 1007, j.NOTIFICATION_WM_GO_BACK_REQUEST)
	for modo in ["celular rápido", "celular lento"]:
		lento = modo == "celular lento"
		print("--- ", modo)
		j.popup = {}; j.pausado = false; j.prog["cena_ate"] = 0; j.comecar_capitulo(1); j.pagina = {}; j.cena = {}; j.abrir_cena(1)
		await toque(); ok("na conversa do livro: fecha só a conversa", j.tela == "jogo" and j.cena.is_empty() and not j.pausado, [j.tela, j.pausado])
		await toque(); ok("na luta: abre a pausa", j.tela == "jogo" and j.pausado, j.tela)
		await toque(); ok("na pausa: sai da luta", j.tela != "jogo", j.tela)
		j.popup = {}; j.ir_para("mundos")
		await toque(); ok("no mapa: volta para o início", j.tela == "inicio" and j.popup.is_empty(), [j.tela, j.popup.get("titulo", "")])
		await toque(); ok("no início: pergunta se quer sair", j.popup.get("titulo", "") == "SAIR", j.popup.get("titulo", ""))
		j.sair_ate = -1.0
	quit()
