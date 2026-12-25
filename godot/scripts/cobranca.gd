# A ponte entre o jogo e a loja do celular (Google Play ou App Store), feita em 25/12/2026.
# O jogo só conhece este arquivo: pede para comprar ou restaurar e ouve os sinais. Quem fala com cada loja é o "balcão".
# Enquanto as contas de desenvolvedor não existem não há balcão, e nada é cobrado. Como ligar: lojas/PARA-PUBLICAR.md.
# O balcão é qualquer objeto com abrir(produtos), comprar(produto), restaurar() e estes mesmos quatro sinais.
extends Node

signal precos_chegaram(precos: Dictionary)      # produto -> preço já escrito na moeda da pessoa ("R$ 9,90", "$1.99")
signal comprou(produto: String)                 # pago e confirmado pela loja
signal restaurou(produtos: Array)               # tudo o que esta conta da loja já tinha comprado
signal parou(produto: String, motivo: String)   # "cancelou", "pendente", "sem_internet" ou "erro"

var balcao: Object = null


func existe() -> bool:
	return balcao != null


func ligar(b: Object, produtos: Array) -> void:
	balcao = b
	b.precos_chegaram.connect(func(d: Dictionary): precos_chegaram.emit(d))
	b.comprou.connect(func(p: String): comprou.emit(p))
	b.restaurou.connect(func(l: Array): restaurou.emit(l))
	b.parou.connect(func(p: String, m: String): parou.emit(p, m))
	b.abrir(produtos)


func comprar(produto: String) -> void:
	if balcao == null:
		parou.emit(produto, "erro")
	else:
		balcao.comprar(produto)


func restaurar() -> void:
	if balcao == null:
		restaurou.emit([])
	else:
		balcao.restaurar()
