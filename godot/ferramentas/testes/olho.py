# olho.py DESTINO : cópia do projeto com um "olho" em cima de tudo o que é escrito. A cada quadro ele confere: texto fora da tela, texto que passa da caixa
# onde está e texto em cima de texto. Qualquer teste (macaco, telas3, ronda...) rodado na cópia imprime as linhas OLHO.
#   python3 ferramentas/testes/olho.py /tmp/olho && godot --headless --path /tmp/olho -s ferramentas/testes/macaco.gd -- --semente=1 --acoes=3000
import os, re, sys
O = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'; D = sys.argv[1].rstrip('/') + '/'; os.makedirs(D + 'scripts', exist_ok=True)
for x in os.listdir(O):
    if x in ('scripts', 'build'): continue
    if not os.path.lexists(D + x): os.symlink(O + x, D + x)
for x in os.listdir(O + 'scripts'):
    if x != 'jogo.gd' and not os.path.lexists(D + 'scripts/' + x): os.symlink(O + 'scripts/' + x, D + 'scripts/' + x)
s = open(O + 'scripts/jogo.gd').read(); n = 0
def f(m): global n; n += 1; return m[1] + 'ol_txt(' + m[2] + ')\n' + m[0]
s = re.sub(r'(?m)^(\t+)draw_string\((.*)\)$', f, s)
s = re.sub(r'(?m)^(\t+)(draw_rect\(TELA,.*)$', r'\1ol_l += 1\n\1\2', s)
for a in ('func cabecalho(titulo: String, nota := "") -> void:\n', 'func desenhar_abas() -> void:\n'): assert s.count(a) == 1, a; s = s.replace(a, a + '\tol_l += 1\n')
for a, r in (('func placa9(', 'r'), ('func caixa(', 'r')):
    m = re.search(r'(?m)^' + re.escape(a) + r'(.*)$', s); assert m, a; nome = re.search(r'(\w+): Rect2', m[0])[1]; s = s[:m.end()] + f'\n\tol_c.append([{nome}, ol_l])' + s[m.end():]
for a in ('func botao(', 'func botao_ic(', 'func botao_icone('):
    m = re.search(r'(?m)^' + re.escape(a) + r'(.*)$', s); assert m, a; nome = re.search(r'(\w+): Rect2', m[0])[1]; s = s[:m.end()] + f'\n\tol_b.append([{nome}, ol_l])' + s[m.end():]
# nas lutas: o que é do mundo (dano voando, fala por cima da cabeça) fica fora da conferência; o painel (alto, loja, avisos) entra nela
for a in ('func desenhar_mundo() -> void:\n', 'func desenhar_efeitos() -> void:\n', 'func desenhar_colosso() -> void:\n', 'func desenhar_colosso_frente() -> void:\n'): assert s.count(a) == 1, a; s = s.replace(a, a + '\tol_mundo = true\n')
for a in ('func desenhar_topo() -> void:\n', 'func desenhar_topo_esp() -> void:\n'): assert s.count(a) == 1, a; s = s.replace(a, a + '\tol_mundo = false\n')
for a in ('func desenhar_escolha() -> void:\n', 'func desenhar_fim() -> void:\n', 'func desenhar_fim_esp() -> void:\n', 'func desenhar_pausa() -> void:\n', 'func desenhar_pagina() -> void:\n'): assert s.count(a) == 1, a; s = s.replace(a, a + '\tol_l += 1\n')
m = re.search(r'(?m)^func _draw\(\) -> void:$', s); assert m; s = s[:m.start()] + 'func _draw() -> void:\n\tol_t = []\n\tol_b = []\n\tol_c = []\n\tol_l = 0\n\tol_mundo = false\n\tol_desenha()\n\tol_confere()\n\n\nfunc ol_desenha() -> void:' + s[m.end():]
s += '''

# ---- o olho
var ol_t := []
var ol_c := []
var ol_b := []
var ol_l := 0
var ol_visto := {}
var ol_mundo := false
var ol_dura := {}      # nas lutas, só conta o que ficou assim por meio segundo
var ol_agora := {}


func ol_txt(f: Font, p: Vector2, t: String, _al: int, _w: float, tam: int, cor: Color) -> void:
	if cor.a < 0.45 or t.strip_edges().length() < 2 or ol_mundo:
		return
	var r := Rect2(p.x, p.y - tam * 0.72, f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x, tam * 0.86)
	for x in ol_t:
		if x[1] == t and x[0].position.distance_to(r.position) < 6.0:
			return
	ol_t.append([r, t, ol_l])


func ol_diz(tipo: String, t: String, r: Rect2, extra := "") -> void:
	var mole := RegEx.create_from_string("[0-9.,]+").sub(t, "#", true)
	var chave := "%s|%s|%s|%s" % [tipo, tela, mole, idioma]
	if ol_visto.has(chave):
		return
	if tela == "jogo" or tela == "especial":
		ol_agora[chave] = int(ol_dura.get(chave, 0)) + 1
		if ol_agora[chave] < 30:
			return
	ol_visto[chave] = true
	print("OLHO %s · tela %s%s · %s · ALT %d · «%s» %s %s" % [tipo, tela, (" [" + str(popup.get("titulo", "")) + "]") if not popup.is_empty() else "", idioma, int(ALT), t, str(r).replace("[P: ", "").replace(", S: ", " ").replace("]", ""), extra])


var ol_n := 0


func ol_confere() -> void:
	ol_n += 1
	if ol_n in [1, 100, 1000, 5000]:
		print("OLHO-VIVO %d quadros, %d textos neste, %d caixas" % [ol_n, ol_t.size(), ol_c.size()])
	if tela == "cine" or not cine.is_empty() or base_tr != Transform2D.IDENTITY:
		return
	if not popup.is_empty() and float(popup.get("t", 0.0)) < 0.4:
		return
	ol_agora = {}
	for i in ol_b.size():
		var r: Rect2 = ol_b[i][0]
		if r.position.x < 0.0 or r.end.x > LARG or r.end.y > ALT + 1.0 and rol_max() < 1.0:
			ol_diz("BOTÃO FORA", str(r), r)
		for k in range(i + 1, ol_b.size()):
			if ol_b[k][1] == ol_b[i][1] and r.grow(-2).intersects(ol_b[k][0]) and r.position.distance_to(ol_b[k][0].position) > 2.0:
				ol_diz("BOTÃO EM CIMA DE BOTÃO", str(r), r, str(ol_b[k][0]))
	for i in ol_t.size():
		var a: Array = ol_t[i]
		var r: Rect2 = a[0]
		if r.end.y < 0 or r.position.y > ALT:
			continue
		if (r.position.x < 1.0 or r.end.x > LARG - 1.0) and r.size.x < LARG:
			ol_diz("FORA DA TELA", a[1], r)
		# a menor caixa em volta do meio do texto
		var melhor := Rect2()
		for c in ol_c:
			if c[1] == a[2] and c[0].has_point(r.get_center()) and (melhor.size.x == 0 or c[0].get_area() < melhor.get_area()):
				melhor = c[0]
		if melhor.size.x > 0:
			if r.position.x < melhor.position.x + 1.0 or r.end.x > melhor.end.x - 1.0:
				ol_diz("PASSA DO LADO", a[1], r, "caixa " + str(melhor))
			elif r.end.y > melhor.end.y + 1.5 and r.position.y < melhor.end.y:
				ol_diz("PASSA EMBAIXO", a[1], r, "caixa " + str(melhor))
		for k in range(i + 1, ol_t.size()):
			var b: Array = ol_t[k]
			if b[2] != a[2]:
				continue
			var x := r.intersection(b[0])
			if x.size.x > 3.0 and x.size.y > 3.0 and x.get_area() > 0.10 * minf(r.get_area(), b[0].get_area()):
				ol_diz("UM EM CIMA DO OUTRO", a[1] + "» x «" + b[1], r, str(b[0]))
	ol_dura = ol_agora
'''
open(D + 'scripts/jogo.gd', 'w').write(s); print(n, 'textos vigiados em', D)
