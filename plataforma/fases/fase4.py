# Fase 4 · Templo da Primeira Raiz (livro, cap. 5): a porta que só abre para a ruptura, o túnel de cristais com vozes, a sala dos dois irmãos, Thornox, a Raiz Negra e o templo desabando.
from obra import *
o = Obra(4, 'Templo da Primeira Raiz', 304, 38, 5, z=24)
o.poe(0, 0, 1, 37); o.x = 2
# a encosta: um selo e a porta
o.chao(18, 'inicio@3.5 moeda@6.4x3', 'arvore@2.4/h=7 estandarte@8.6/h=3 coluna@13.4/h=5 coluna@16.8/h=5').selo(11.4, .2, 1).porta(15, 1, 4).aviso(7, 0)
o.chao(9, 'raiz@5 cristal@2', 'coluna@2/h=4.6 raizona@6/l=3', t=6)
# o túnel desce entre lâminas que balançam
o.desce(2).chao(15, 'moeda@3.6x2 moeda@11x2', 'arco@3.6/h=5.4 arco@11/h=5.4', t=7).pend((3.8, 6.2), (7.6, 6.2), (11.4, 6.2), l=4.6); o.desce(2).chao(12, 'soldado@7 memoria:1@11,3.6', 'coluna@3/h=5 cranio@8.6', t=8); o.tab((8.4, 2.4))
o.buraco(5, 7, 'moeda@2.5,6 moeda@2.5,4'); o.chao(12, 'ponto@2.4 raiz@7 raiz@10', 'coluna@5/h=4.4/quebrada=1 entulho@9', t=6, cume=o.z + 13)
# a sala dos selos: um lá no alto, outro do outro lado do fosso
o.chao(8, 'moeda@4,3x2', 'coluna@1.4/h=8 estandarte@5/h=3', t=14, cume=o.z + 20).tab((3.4, 2.6), (6.6, 5.0), (2.6, 7.4), (6.2, 9.6)).selo(1.2, 7.9, 2)
o.fosso(9, 'fragmento@4.5,4 moeda@4.6,5x3~').lousa(2.6, 0, 0, 1.4, 1.0).lousa(6.6, 1.6, 0, 1.6, .8)
o.chao(9, 'soldado@4 cristal:1@7.6', 'coluna@4/h=8 coluna@7.4/h=8').tab((2.6, 2.6), (5.6, 5.0)).selo(5.6, 5.5, 2); o.chao(6, 'ovo:lamina@3', 'arco@3/h=5.2', t=6).porta(0, 2, 3)
# a sala redonda: a estátua dos dois irmãos e Thornox
o.sobe(1).chao(24, 'ponto@2.4 encontro:thornox@14 moeda@6x3', 'coluna@4/h=7 coluna@8/h=7 estatua@11.6/h=3.4 coluna@16.4/h=7 coluna@20.4/h=7', t=12)
o.pontas(4, 'moeda@2,2.6x3~', t=12); o.chao(20, 'cristal@2 moeda@9,3.4x3', 'coluna@4/h=7 cranio@10 coluna@16/h=7', t=12).cerco(1, 18, 'raiz*2 fragmento*2, soldado raiz*2, soldado*2 fragmento').tab((6, 2.6), (13, 2.6))
# os corredores de cristal: lajes, lâminas e a memória atrás da parede
o.fosso(16, 'moeda@4,2x4 moeda@12,2.4x3 fragmento@8,4.6', t=10).lajes(1, 0, 6).pedra(7.5, 0, 2, 3).lajes(10, 0, 5).pend((4, 8.6), (12.4, 8.6), l=6.0, a=.8, v=1.7)
o.chao(10, 'soldado@6 ponto@2', 'coluna@4/h=6', t=10); o.sobe(2).chao(8, 'raiz@4 estaca@5,6', 'raizona@4/l=3', t=8); o.sobe(2).chao(9, 'raiz@3 raiz@6 ovo:centelha@7.6', 'cristalzao@4.6/h=3.4', t=8)
o.buraco(5, 7, 'moeda@2.5,5 moeda@2.5,3'); o.poe(o.x0 - 7, o.z, o.x0 - 1, o.z + 2, '.'); o.rachada(-1, 3); o.e('memoria', o.x0 - 5, o.z, n=3); o.e('cristal', o.x0 - 2.8, o.z)
o.chao(9, 'ponto@3 cristal@6.4 memoria:2@1.4,3.8', 'coluna@7/h=4.6', t=7); o.tab((4, 2.6))
o.arena(26, 'raiznegra', 13, plats=(('tabua', 4.5, 2.6), ('tabua', 13, 4.8), ('tabua', 21.5, 2.6), ('tabua', 9, 7.0), ('tabua', 17, 7.0)), d='coluna@2/h=9 coluna@8.6/h=9 estatua@13/h=2.6 coluna@17.4/h=9 coluna@24/h=9', cx=16)
# o templo desaba: corra
o.chao(8, 'moeda@4x3', 'coluna@5/h=5'); o.fuga(3, 44, 5.0, 'O templo está caindo. Corra!'); o.pontas(3, 'moeda@1.5,2.4x2~'); o.chao(6, 'moeda@2x3', 'coluna@4/h=5'); o.fosso(10, 'moeda@5,2.2x5~').lajes(1, 0, 3).pedra(4.5, 0, 1, 3).lajes(6, 0, 3); o.chao(4); o.sobe(2).chao(5, 'moeda@2x3'); o.fosso(5, 'moeda@2.5,3x3~'); o.saida(13, 'moeda@3x3', 'arvore@8/h=6')
o.enfeita([(4, 'coluna/h=5'), (3, 'entulho'), (3, 'raizona/l=2'), (2, 'estandarte/h=2.6'), (2, 'cranio'), (1, 'cristalzao/h=2.6')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
