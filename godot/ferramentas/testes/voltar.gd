# O botão voltar do Android chega em dobro: cada toque só pode valer uma vez.
extends SceneTree
var j
func toque() -> void:
	j.voltou_em = -9999   # um toque novo
	j._notification(1007)  # NOTIFICATION_WM_GO_BACK_REQUEST, duas vezes seguidas
	j._notification(1007)
func ok(nome: String, v: bool, x = "") -> void:
	print(("OK    " if v else "FALHA ") + nome + "  " + str(x))
func _initialize() -> void:
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	await process_frame
	j.conta_pedida = true; j.popup = {}
	ok("número do aviso", j.NOTIFICATION_WM_GO_BACK_REQUEST == 1007, j.NOTIFICATION_WM_GO_BACK_REQUEST)
	j.comecar_capitulo(1); toque(); ok("na luta: abre a pausa", j.tela == "jogo" and j.pausado, j.tela)
	toque(); ok("na pausa: sai da luta", j.tela != "jogo", j.tela)
	j.popup = {}; j.ir_para("mundos"); toque(); ok("no mapa: volta para o início", j.tela == "inicio" and j.popup.is_empty(), [j.tela, j.popup.get("titulo", "")])
	toque(); ok("no início: pergunta se quer sair", j.popup.get("titulo", "") == "SAIR", j.popup.get("titulo", ""))
	quit()
