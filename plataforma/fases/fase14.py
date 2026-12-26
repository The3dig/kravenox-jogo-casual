# Fase 14 · Primeira Cidade (livro, cap. 27 a 30): o portão no fim do Reino, o oceano negro e a Serpente, a cidade vazia com comida quente, ruas que se movem, os três sinos, o Pai na torre, e o primeiro Devorador.
from obra import *
o = Obra(14, 'Primeira Cidade', 336, 60, '27 a 30', z=12)
o.poe(0, 0, 1, 59); o.x = 2; o.fundo = 13
o.chao(20, 'inicio@3.5 moeda@7x3 encontro:serpente@16', 'arco@3/h=7 coluna@8/h=5/quebrada=1 torre@12/w=3.2/h=8'); x0 = o.x
# o oceano: a barca anda sozinha
o.fosso(26, 'moeda@4,2.6x3 moeda@10,3.6x3 moeda@16,2.8x3 moeda@22,3.6x3 servo@9,6 servo@19,7').lousa(6.4, .2, 4.2, 0, .8).lousa(19.6, .2, 4.2, 0, .8); o.pedra(12, 1, 2, 1)
o.chao(14, 'ponto@2.4 soldado@8 cristal@12', 'arco@5/h=6 torre@11/w=3/h=8'); o.sobe(2).chao(22, 'encontro:arkan@11 moeda@4x3 moeda@17x3', 'casa@4/w=4.4/h=3.4 poco@8 estatua@15/h=3 casa@19/w=4.4/h=3.6')
# as ruas se movem
o.chao(5, '', 'coluna@3/h=6').aviso(2, 0); o.fosso(24, 'moeda@4,2x3 moeda@9,3.6x3 moeda@15,2.6x3 moeda@20.6,3x3 fragmento@12,6').lousa(3.6, .2, 0, 1.6, 1.0).lousa(9.2, 1.4, 2.2, 0, .9).lousa(15.2, 1.2, 0, 1.8, 1.1).lousa(20.6, .8, 1.8, 0, 1.0)
o.sobe(1).chao(12, 'ponto@2.4 arauto@8 cristal:1@10.6', 'arco@4/h=6 coluna@9/h=6')
# o corredor das pinturas
o.chao(22, 'encontro:menina@12 moeda@5x3 moeda@17x3', 'estandarte@3/h=3.6 coluna@6/h=7 estandarte@9/h=3.6 coluna@15/h=7 estandarte@18/h=3.6 coluna@20.6/h=7', t=9)
# o sino: subir a torre antes que a cidade se feche
o.chamine(12, 28, 'moeda@2.6,3.8 moeda@9.4,6.4 moeda@2.6,9 moeda@9.4,11.8 moeda@6,14.8 moeda@2.6,18 moeda@9.4,20.6 moeda@4,23.4 moeda@8.4,26').tab((9.4, 2.6), (2.6, 5.2), (9.4, 7.8), (2.6, 10.4), (6, 13.0), (9.6, 15.6), (2.8, 17.0), (9.4, 19.6), (3, 22.2), (8.8, 24.8)); o.sobefuga(1, 27, 2.5, 'O segundo sino tocou. Suba!', 3.4); o.e('memoria', o.x0 + 1.6, o.z0 + 12.4, n=1)
o.chao(24, 'ponto@2.4 encontro:pai@14 cristal@20', 'estatua@5/h=4 coluna@9/h=8 trono@17/h=5 coluna@21/h=8', t=12)
# a guerra nas ruas: desce pelas muralhas
o.chao(4, '', 'coluna@2/h=6'); o.desce(4).chao(10, 'moeda@4x3', 'entulho@3 torre@7/w=3/h=7').pedras(1, 8, 11, .9); o.desce(3).chao(8, 'soldado@5', 'estandarte@4/h=3').pedras(0, 7, 11, 1.0); o.pontas(5, 'moeda@2.5,2.8x3~'); o.chao(23, 'moeda@4x3 ovo:lamina@21', 'coluna@4/h=6 estatua@12/h=4 coluna@19/h=6').cerco(2, 17, 'servo*3, soldado*2 servo*2, arauto fragmento*2').tab((8, 2.6), (14, 2.6), (11, 5.0))
o.fosso(16, 'moeda@4,3.4x3 moeda@8,5.2x3 moeda@12,3.4x3 servo@8,8').lajes(1, 0, 3).tab((6.4, 1.6), (9.8, 3.2)).lajes(12, .6, 3); o.chao(9, 'soldado@5 cristal@7.6', 'torre@5/w=3/h=8')
o.poe(o.x0 + 3, o.z - 6, o.x0 + 8, o.z - 4, '.'); o.e('memoria', o.x0 + 4.4, o.z - 6, n=2); o.e('moeda', o.x0 + 6.4, o.z - 4.8, n=2); o.buraco(5, 6, 'moeda@2.5,4 moeda@2.5,2'); o.rachada(-1, 3); o.chao(12, 'ponto@3 moeda@6x3 memoria:3@9.4,8.6 cristal@10.6', 'torre@6/w=3.4/h=11').tab((8.6, 2.6), (4, 5.0), (9, 7.4))
o.arena(30, 'devorador', 16, plats=(('tabua', 5, 2.6), ('tabua', 15, 4.8), ('tabua', 25, 2.6), ('tabua', 9.6, 7.4), ('tabua', 20.4, 7.4)), d='coluna@3/h=8 arco@10/h=8 arco@20/h=8 coluna@27/h=8')
o.saida(14, 'moeda@4x3', 'entulho@4 torre@8/w=3.4/h=8/falha=.4')
o.enfeita([(3, 'coluna/h=6'), (2, 'estandarte/h=3'), (2, 'entulho'), (1, 'estatua/h=2.6')], (3.6, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
