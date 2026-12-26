# Joga um modo com o robô de modos.gd e fotografa a cada N segundos, para olhar o modo como quem joga:
#   xvfb-run -a -s "-screen 0 1200x1300x24" $G --path . --resolution 540x960 --fixed-fps 60 -s ferramentas/testes/filme_modos.gd -- --modo=horda --caps=8 --niveis=1 --vezes=1 --cada=4 --max=24 --saida=/tmp/f
extends "res://ferramentas/testes/modos.gd"
var c := 0
func foto(nome: String) -> void:
	j.queue_redraw(); await process_frame; await RenderingServer.frame_post_draw; c += 1; root.get_texture().get_image().save_jpg("%s/%03d-%s.jpg" % [arg("saida", "/tmp"), c, nome], 0.88)
func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(arg("saida", "/tmp")); super._initialize(); filmar()
func _process(_d: float) -> bool: return false
func filmar() -> void:
	for _q in 4: await process_frame
	j.idioma = "pt"; j.conta_pedida = true; j.popup = {}; j.prog["tutorial"] = true; j.prog["notas_vistas"] = j.NOTAS_VERSAO; j.prog["festa_vista"] = j.festa_ano(); var nv := {}
	for x in j.NOVIDADES: nv[x["id"]] = true
	j.prog["novidades"] = nv; comecar(fila[0][0], fila[0][1]); j.popup = {}; j.cena = {}; j.pagina = {}
	var n := 0; var dt := 1.0 / 60.0; var cada := int(float(arg("cada", "4")) * 60); await foto("comeco")
	while str(j.esp["fim"]) == "" and c < int(arg("max", "24")):
		n += 1; j.tempo += dt; j.t_tela += dt
		if not j.escolha.is_empty(): await foto("%ds-escolha" % (n / 60)); j.escolher(randi() % j.escolha["opcoes"].size())
		pensar(dt); j.atualizar_esp(dt)
		if n % cada == 0: await foto("%ds" % (n / 60))
	print("FIM ", j.esp["id"], " ", j.esp["fim"], " em ", n / 60, " s, pontos ", j.esp["pontos"], " vida ", int(100 * j.hp / j.hp_max))
	for _q in 120: j.tempo += dt; j.atualizar_esp(dt); await process_frame
	await foto("resultado"); quit()
