# Balanço: joga a campanha com o robô e mede tentativas, tempo e vida que sobra por capítulo.
# -- --robo --semente=N [--ate=76] [--desde=1] [--modo=pesadelo]
extends SceneTree
var j
var tent := {}
var tempo_cap := 0.0
var linhas := []
var ult := ""
var ate := 76
func arg(nome: String, padrao: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + nome + "="):
			return a.substr(nome.length() + 3)
	return padrao
func _initialize() -> void:
	seed(int(arg("semente", "1")))
	ate = int(arg("ate", "76"))
	j = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	root.add_child(j)
	seed(int(arg("semente", "1")))
	j.set_process(false)
var hpmin := 1.0
func _process(_d: float) -> bool:
	for _i in 3000:
		var est: String = j.estado
		if est == "onda":
			tempo_cap += 1.0 / 60.0
			hpmin = minf(hpmin, j.hp / j.hp_max)
		if est in ["vitoria", "derrota"]:
			var c: int = j.capitulo
			tent[c] = int(tent.get(c, 0)) + 1
			var ch := "%d %s %d %.0f %.2f %d %d" % [c, "V" if est == "vitoria" else "D", tent[c], tempo_cap, hpmin, j.onda, int(j.prog["fragmentos"])]
			print("BAL ", ch)
			tempo_cap = 0.0
			hpmin = 1.0
			if est == "vitoria" and c >= ate:
				print("BAL FIM")
				quit()
				return false
		if not j.passo_robo():
			print("BAL FIM cap ", j.capitulo)
			quit()
			return false
		j.atualizar(1.0 / 60.0)
	return false
