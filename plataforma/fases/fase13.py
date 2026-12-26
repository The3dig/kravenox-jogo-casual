# Fase 13 · O Último Caminho (livro, cap. 23 a 25): a fortaleza desaba, a mãe dentro da árvore de cristal, a porta que reconhece o Vazio, a ponte de raízes mortas e vivas, os Sentinelas escolhidos, e o Primeiro diante da Fonte.
from obra import *
o = Obra(13, 'O Último Caminho', 320, 48, '23 a 25', z=26)
o.poe(0, 0, 1, 47); o.x = 2
# a fortaleza desaba
o.chao(12, 'inicio@3.5 moeda@7x3', 'coluna@2/h=6 estandarte@6/h=3 coluna@10/h=4/quebrada=1', t=10).fuga(9, 58, 5.0, 'Está tudo caindo. Corra!'); o.pontas(4, 'moeda@2,2.8x3~', t=10); o.chao(9, 'moeda@5x3', 'coluna@3/h=6/quebrada=1 entulho@7', t=10).pedras(2, 6, 9.6, 1.1); o.fosso(9, 'moeda@4.5,2x4', t=10).lajes(0, 0, 9)
o.desce(2).chao(8, 'soldado@5', 'entulho@3', t=10); o.pontas(3, 'moeda@1.5,2.6x2', t=10); o.chao(8, 'moeda@4x3', 'coluna@4/h=6/quebrada=1', t=10).pedras(1, 6, 9.6, 1.0); o.fosso(12, 'moeda@6,3x5', t=11).lajes(0, 0, 4).lajes(6.6, .8, 5); o.chao(6, 'cristal@3', 'entulho@4', t=10)
# para baixo: a câmara da árvore de cristal
o.chao(6, 'ponto@3', 'arco@3/h=5', t=9); o.buraco(6, 12, 'moeda@1.5,10 moeda@4.5,7 moeda@1.5,4').tab((4.5, 6.4), (1.5, 3.2)); o.chao(26, 'encontro:mae@14 moeda@4x3 cristal@23', 'cristalzao@4/h=3 arvorec@14/h=11 cristalzao@20/h=4 cristalzao@24/h=2.6', t=15)
o.chao(9, 'encontro:porta@5 ponto@2.4', 'arco@7/h=6', t=8)
# a ponte de raízes: as mortas quebram, as vivas acendem de perto
o.chao(4, '', 'raizona@2/l=3', t=14).aviso(2, 0); o.fosso(17, 'moeda@2.4,1.6x2 moeda@8,2.4x3 moeda@14,1.8x3 fragmento@9,5', t=16).lajes(0, 0, 5).veus((7, .4), (9.6, 1.2)).lajes(11.4, .4, 5); o.chao(5, 'sentinela@3', 'raizona@2/l=3', t=16)
o.fosso(20, 'moeda@3,3x2 moeda@8,5x2 moeda@13,3x2 moeda@17.6,2.2x2 servo@10,8 memoria:1@8.4,9.8', t=16).veus((2.6, 1.4), (6.8, 3.6), (12, 1.8), (16.6, .8), (4.2, 6.0), (8.4, 8.4)).lajes(8, .2, 3)
o.chao(24, 'ponto@2.4 encontro:escolhidos@7', 'raizona@4/l=4 cristalzao@21/h=4', t=16).cerco(9, 13, 'sentinela*3, sentinela*2 fragmento*2, soldado*2 sentinela*2').tab((13, 2.6), (18, 4.6))
# as raízes morrendo: sobe pelo que ainda vive
o.chamine(11, 13, 'moeda@2.4,4.6 moeda@8.6,7.2 moeda@2.4,9.8 fragmento@5.5,8').veus((8.6, 2.6), (2.4, 5.0), (8.6, 7.6), (2.4, 10.2)); o.chao(10, 'soldado@5 ovo:cristal@8.6', 'raizona@4/l=4', t=9); o.fosso(14, 'moeda@3,2.4x2 moeda@7,3.4x2 moeda@11,2.4x2', t=13).lajes(0, 0, 3).veus((5.4, 1.0)).lajes(7.6, 0, 3).veus((12, .8))
o.chao(9, 'sentinela@5 cristal:1@7.6 moeda@3', 'raizona@4/l=3', t=10); o.pontas(8, 'moeda@4,3.4x3', t=10).veus((4, 1.6)); o.chao(9, 'sentinela@4 sentinela@7', 'cristalzao@3/h=3', t=10); o.buraco(6, 8, 'moeda@3,6 moeda@3,3'); o.poe(o.x0 - 8, o.z, o.x0 - 1, o.z + 2, '.'); o.rachada(-1, 3); o.e('memoria', o.x0 - 6, o.z, n=2); o.e('moeda', o.x0 - 3.4, o.z + 1.2, n=2)
o.chao(13, 'ponto@3 memoria:3@10,6.6 moeda@5x3 cristal@11.6', 'arco@6/h=8 raizona@10/l=3', t=12).tab((6.6, 2.6), (9.8, 5.2))
o.arena(30, 'primeiro', 15, cx=15, plats=(('tabua', 4, 2.6), ('tabua', 10, 4.6), ('tabua', 20, 4.6), ('tabua', 26, 2.6), ('tabua', 5, 7.2), ('tabua', 25, 7.2)), d='arvorec@15/h=13 cristalzao@3/h=4 cristalzao@27/h=4')
o.saida(14, 'moeda@4x3', 'arvorec@7/h=7')
o.enfeita([(3, 'raizona/l=2'), (3, 'cristalzao/h=2.4'), (2, 'coluna/h=4/quebrada=1'), (1, 'entulho')], (3.4, 6.4)); o.tampa().fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
