# O jogo, desenhando só uma peça da tela de título (ver pecas.gd).
extends "res://scripts/jogo.gd"
var peca := ""
func _draw() -> void:
	var base := Vector2(LARG / 2, ALT - 250)
	match peca:
		"fundo":
			desenhar_fundo(0.42)
		"logo":
			logo(Vector2(LARG / 2, 150 + (ALT - ALT_BASE) * 0.25), 430)
		"figura":
			pedestal(base, 250)
			brilho_suave(base + Vector2(0, -130), 170, VERMELHO, 0.55)
			desenhar_arte("kravenox", base + Vector2(0, -26), 270, false)
		"barra":
			barra_cheia(Rect2(LARG / 2 - 160, ALT - 172, 320, 24), 0.0, Color.RED, Color.RED)
