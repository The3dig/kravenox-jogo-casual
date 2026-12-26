# Fase 8 · A Fonte (livro, cap. 12 e 13): os três irmãos juntos. Três caminhos (Essência por cima, Renascimento no meio, Vazio por baixo) e a Mãe, que não é morta: é libertada.
from obra import *
o = Obra(8, 'A Fonte', 288, 44, '12 e 13', z=14)
o.poe(0, 0, 1, 43); o.x = 2
o.chao(20, 'inicio@3.5 moeda@8x3 fragmento@14,3 cristal@17', 'arvorec@7/h=9 cristalzao@15/h=2.6'); o.fosso(8, 'moeda@4,2.6x3~').tab((4, .6)); o.sobe(1).chao(14, 'soldado@7 moeda@4x2 memoria:1@11,6.4', 'arco@4/h=6 arvorec@10.5/h=7').tab((8, 2.6), (11, 5.0)); o.desce(1)
o.chao(12, 'ponto@2.4 encontro:caminhos@8', 'arco@4/h=7 arco@10/h=7')
# os três caminhos
xs = o.x; W = 66; o._base(W, t=0); o.x0 = xs; o.z0 = 0; o.poe(xs, 0, xs + W - 1, 2); o.plano.append((xs, xs + W, 3)); P = lambda a, b, z0, z1: o.poe(xs + a, z0, xs + b, z1)
P(11, 21, 10, 13); P(36, 45, 10, 13); P(55, 57, 10, 13); o.lousa(5.4, 13.6, 2.6, 0, .9); o.tab((8.6, 16.4), (4.2, 18.8), (8, 21.4), (3.8, 23.8))
o.veus((24, 14.4), (28.4, 15.4), (32.8, 14.2), (48, 14.6), (52.4, 13.8))      # o branco
P(8, 17, 24, 25); o.lousa(20.6, 26, 0, 1.6, 1.0); o.lousa(25, 26.4, 0, 1.6, .8); P(28, 35, 25, 26); o.lajes(37, 26.6, 5); P(43, 46, 26, 27); o.lousa(50, 26, 2.4, 0, .9); P(54, 59, 24, 25)      # o dourado
o.escuro(xs, xs + W - 9, 0, 9.8, .94)      # o negro
o.coisas('moeda@13,15.2x3 moeda@28.4,17x3 moeda@40,15.2x3 moeda@50,16x3 eco@19,17 servo@40,18 cristal@38,14 fragmento@30,18.5 moeda@12,27.4x4 moeda@20.6,28.4 moeda@25,28.8 moeda@31,28.2x4 servo@32,30 moeda@39.5,28.4x4 cristal:1@44.6,28 servo@50,30 memoria:2@57.6,26 moeda@55.5,27.2x2 raiz@8,3 moeda@12,4.2x3 verme@16,3 raiz@23,3 moeda@27,4.2x3 soldado@31,3 moeda@38,4.2x3 verme@42,3 soldado@50,3 ovo:cristal@35,3 raiz@46,3')
P(60, 65, 3, 9); o.poe(xs + 60, 3, xs + 65, 5, '.'); o.rachada(60, 3, 3); o.coisas('memoria:3@63.4,3 moeda@62,4.2x2'); P(57, 57, 10, 13); o.poe(xs + 58, 10, xs + 65, 13, '.'); o.tab((55.8, 5.6)) if 0 else None
o.poe(xs + 47, 10, xs + 54, 13, '.'); o.tab((49, 5.6), (52.6, 8.0), (49.4, 10.6)); o.poe(xs + 58, 10, xs + 65, 13)
o.dec('arvorec@16,14/h=9 cristalzao@40,14/h=3 arvorec@13,26/h=7 arvorec@31,27/h=6 cristalzao@57,26/h=2.6 raizona@6,3/l=3 raizona@20,3/l=3 raizona@34,3/l=3 raizona@48,3/l=3 coluna@27,3/h=5 coluna@40,3/h=5 arco@62,14/h=6')
o.z = 14; o.chao(26, 'ponto@2.4 cristal@22 moeda@24x2', 'arvorec@6/h=9 arco@13/h=7 arvorec@21/h=9').cerco(5, 17, 'fragmento*3, soldado servo*2, soldado*2 fragmento*2').tab((10, 2.6), (17, 2.6))
o.fosso(15, 'moeda@3.4,3x2 moeda@8,4.4x3 moeda@12.6,3x2 servo@8,7').lousa(3, 0, 0, 1.4, .9).lousa(7.6, 1.4, 1.6, 0, .8).lousa(12.4, 0, 0, 1.4, 1.0)
o.sobe(1).chao(9, 'ponto@3 cristal@6.5', 'cristalzao@7.6/h=3')
o.arena(30, 'mae2', 15, plats=(('tabua', 5, 2.6), ('tabua', 15, 4.8), ('tabua', 25, 2.6), ('tabua', 10, 7.8), ('tabua', 20, 7.8)), d='arvorec@15/h=14 cristalzao@3/h=4 cristalzao@27/h=4 arvorec@6/h=8 arvorec@24.6/h=8')
o.saida(15, 'moeda@4x3', 'arvorec@6/h=8 arco@11.6/h=7')
o.enfeita([(3, 'cristalzao/h=2.6'), (2, 'arvorec/h=6'), (2, 'coluna/h=4.4'), (1, 'raizona/l=2')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D), 'caminhos', xs)
