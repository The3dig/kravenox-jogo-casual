# Fase 15 · Torre Negra (livro, cap. 31 a 33): a planície da colheita, o acordo com o Carcereiro, três correntes para quebrar, a torre que não tem fim, o núcleo com milhares de rostos, a queda, e o Rei dos Espinhos.
from obra import *
o = Obra(15, 'Torre Negra', 320, 100, '31 a 33', z=10)
o.poe(0, 0, 1, 99); o.x = 2; o.fundo = 13
# a planície negra: atacar as sombras
o.chao(16, 'inicio@3.5 moeda@7x3 raiz@13', 'cranio@3 estandarte@7/h=3 costelas@11/l=4/h=2.4'); o.chao(22, 'moeda@4x3 cristal@20', 'costelas@5/l=4/h=2.6 estandarte@12/h=3 cranio@17').cerco(2, 17, 'soldado*2 servo, arauto servo*2').tab((8, 2.6), (14, 2.6))
o.chao(14, 'ponto@2.4 encontro:acordo@9', 'torre@4/w=3/h=9 torre@12/w=3/h=10')
# a base da torre: o guarda
o.chao(20, 'moeda@4x3 moeda@15x3', 'coluna@2/h=7 estandarte@6/h=3.4 estandarte@14/h=3.4 coluna@18/h=7', t=10).cerco(3, 14, 'carcereiro').tab((6, 2.8), (14, 2.8), (10, 5.2)); o.chao(6, 'cristal@3', '', t=8)
# três correntes, três alturas
x0 = o.x; o.chamine(20, 26, 'moeda@4,3.8 moeda@10,6.2 moeda@16,8.8 moeda@10,11.4 moeda@4,14 moeda@10,16.6 moeda@16,19.2 moeda@10,22 esfera@10,9 servo@10,18'); o.tab((4, 2.6), (10, 5.0), (16.6, 7.6), (10, 10.2), (3.4, 12.8), (10, 15.4), (16.6, 18.0), (10, 20.6), (4, 23.2), (12, 23.8)); o.selo(17.6, 7.7, 1); o.selo(2.4, 12.9, 1); o.selo(17.6, 18.1, 1); o.aviso(1, 0)
o.pend((10, 14.4), (6.6, 20.0), (13.4, 20.0), l=3.0, a=1.0); o.feixe(.2, 9.4, 19.6, 0, 3.2, .9)
o.chao(5, '', t=6).porta(1, 1, 3); o.chao(12, 'ponto@3 carcereiro@9 memoria:1@11,5.6', 'estandarte@4/h=3 coluna@8/h=5', t=9).tab((7, 2.6), (10.6, 4.6))
# o fogo por dentro das paredes
o.pontas(4, 'moeda@2,2.6x3~', t=9); o.chao(7, 'moeda@3.5x2', 'coluna@3.5/h=5', t=9).labareda(3.4, 0, 3.4, 2.8, 1.1); o.fosso(15, 'moeda@4,2.6x3 moeda@11,2.6x3 esfera@7.5,5', t=12).lousa(3.6, 0, 0, 1.4, 1.0).tab((7.6, .8)).lousa(11.6, 0, 0, 1.4, 1.1); o.labareda(5.6, -11, 11.6, 3.2, 1.0); o.labareda(9.6, -11, 11.6, 3.2, 1.0, 1.6)
o.chao(9, 'soldado@5 ovo:maldicao@7.4', 'estandarte@4/h=3', t=9)
# subir enquanto as paredes fecham
o.chamine(11, 20, 'moeda@2.4,4 moeda@8.6,6.6 moeda@2.4,9.2 moeda@8.6,11.8 moeda@5.5,14.4 moeda@8.6,17').tab((8.6, 2.6), (2.4, 5.2), (8.6, 7.8), (2.4, 10.4), (5.5, 13.0), (9, 15.6), (3, 17.6)); o.labareda(5.5, 0, 9, 3.4, 1.0); o.feixe(.1, 12.0, 10.8, 0, 3.0, .8)
# o núcleo
o.chao(24, 'ponto@2.4 encontro:nucleo@13 cristal:1@21 moeda@6x3', 'cristalzao@13/h=9 estandarte@5/h=4 estandarte@20/h=4', t=13)
# a torre cai
o.chao(3).fuga(1, 56, 5.1, 'A torre está caindo. Corra!'); o.fosso(9, 'moeda@4.5,2x4').lajes(0, 0, 9); o.desce(3).chao(7, 'moeda@3.5x3', 'entulho@3').pedras(1, 5, 9, 1.0); o.pontas(3, 'moeda@1.5,2.6x2'); o.desce(3).chao(8, 'soldado@6', 'coluna@4/h=5/quebrada=1').pedras(1, 6, 9, 1.0); o.fosso(12, 'moeda@3,2.4x3 moeda@9,2.6x3').lajes(0, 0, 4).lajes(6.6, .6, 5); o.desce(4).chao(7, 'moeda@3.5x3', 'entulho@4').pedras(1, 5, 9, 1.0); o.fosso(8, 'moeda@4,2x3 memoria:2@4,4.2').lajes(0, 0, 8).tab((4, 2.7))
o.chao(10, 'ponto@4 cristal@7.6 moeda@2', 'cranio@6')
o.desce(3).chao(12, 'sentinela@8 memoria:3@10.6,7.6' if 0 else 'arauto@8 memoria:3@10.4,7.8 moeda@3x3', 'costelas@4/l=4/h=2.6 torre@10/w=3/h=9').tab((4.6, 2.6), (9.6, 4.4), (10, 6.8))
o.arena(29, 'reiespinhos', 15, plats=(('tabua', 5, 2.6), ('tabua', 14.5, 3.4), ('tabua', 24, 2.6), ('tabua', 9.6, 5.8), ('tabua', 19.4, 5.8), ('tabua', 14.5, 8.0)), d='trono@14.5/h=6.5 estandarte@4/h=4 estandarte@25/h=4 cranio@9 cranio@20')
o.saida(14, 'moeda@4x3', 'entulho@4 costelas@8/l=4/h=2.6')
o.enfeita([(3, 'estandarte/h=3'), (3, 'cranio'), (2, 'costelas/l=2.4/h=1.8'), (1, 'coluna/h=5'), (1, 'entulho')], (3.4, 6.6)); o.tampa().fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
