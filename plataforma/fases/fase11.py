# Fase 11 · Ponte dos Céus (livro, cap. 20 e 21): Valdora cai, um garoto com espada de madeira, a torre, o vento que levanta quem plana, os servos do Primeiro e a ponte que rui bloco por bloco.
from obra import *
o = Obra(11, 'Ponte dos Céus', 320, 56, '20 e 21', z=16)
o.poe(0, 0, 1, 55); o.x = 2; o.fundo = 13
o.chao(24, 'inicio@3.5 moeda@7x3 encontro:garoto@13 sentinela@20', 'casa@5/w=4.4/h=3/luz=0 cerca@9/l=3 casa@18/w=4.6/h=3.4/luz=0 entulho@22')
# a torre antiga
o.chao(16, 'ponto@2.4 moeda@6,3.8 moeda@10,6 moeda@6,8.4 memoria:1@3.4,11.2 servo@9,9', 'torre@8/w=7/h=14').tab((5.6, 2.6), (10.4, 5.0), (5.6, 7.4), (3.4, 10.2), (10.4, 9.8)); o.sobe(12); o.chao(12, 'cristal@3 ponto@9', 'arco@6/h=6').selo(6, .1, 1).porta(11, 1, 4)
# planar: o vento levanta
o.chao(5).aviso(1, 0); o.fosso(14, 'moeda@4,1 moeda@7,3 moeda@10,5').vento(3, 8, 0, 50, 0, 8.5); o.pedra(12, 6, 2, 1) if 0 else None
o.sobe(5).chao(9, 'servo@5,4 moeda@4x2', 'coluna@3/h=5 estandarte@7/h=3'); o.fosso(18, 'moeda@4,2 moeda@9,1 moeda@14,2 servo@9,7').vento(1, 7, 0, 55, 0, 7.5).vento(11, 6, 0, 55, 0, 7.5).pedra(8.4, 0, 2, 2)
# rajadas de lado sobre pedras finas
o.chao(8, 'ponto@2.4 cristal@6', 'arco@4/h=6').aviso(3, 1); xv = o.x; o.fosso(30, 'moeda@3.5,1.8x2 moeda@9.5,2.4x2 moeda@15.5,1.8x2 moeda@21.5,2.8x2 moeda@27,2x2 servo@8,6 servo@20,7').pedra(2, 0, 3, 2).pedra(8, 0, 3, 2).pedra(14, 0, 3, 2).pedra(20, 1, 3, 2).pedra(26, 0, 3, 2); o.vento(0, 30, 0, 55, -4.6, 0, 4.4)
o.chao(10, 'soldado@6 ovo:centelha@8.6', 'torre@5/w=3/h=8')
# a subida pelas nuvens
o.fosso(16, 'moeda@4,5 moeda@8,9 moeda@12,13 memoria:2@14.4,17.2 servo@8,14').vento(2, 5, 0, 55, 0, 9).vento(9, 4, 0, 55, 0, 9).tab((7.8, 7), (14.4, 16)); o.sobe(9).chao(10, 'ponto@2.4 servo@6,4 cristal:1@8', 'coluna@4/h=5 arco@7/h=5')
o.desce(4).chao(8, 'soldado@4 moeda@3x3', 'estandarte@5/h=3'); o.desce(5).chao(7, 'cristal@4', 'coluna@4/h=5'); 
# a ponte rui atrás deles
o.chao(4, '', 'arco@2/h=7').fuga(1, 70, 5.2, 'A ponte está caindo. Corra!'); o.fosso(12, 'moeda@6,1.6x7 servo@8,5').lajes(0, 0, 12); o.fosso(9, 'moeda@4.5,2.6x5~').lajes(1.5, 0, 6); o.chao(3, 'cristal@1.5', 'coluna@1.6/h=5'); o.fosso(13, 'moeda@6,3x6 servo@6,6').lajes(0, 0, 4).lajes(6.4, 1, 6); o.fosso(12, 'moeda@6,2.4x5 memoria:3@6,6.4').vento(4.5, 3, 0, 55, 0, 8).lajes(0, 0, 4).lajes(8, 0, 4); o.chao(3, 'moeda@1.5x2', 'coluna@1.6/h=5'); o.fosso(9, 'moeda@4.5,2x5').lajes(0, 0, 9)
o.chao(9, 'ponto@3 cristal@6.4', 'arco@5/h=7')
o.arena(30, 'servao', 15, plats=(('tabua', 5, 2.6), ('tabua', 15, 4.8), ('tabua', 25, 2.6), ('tabua', 10, 7.6), ('tabua', 20, 7.6)), d='coluna@3/h=6/quebrada=1 arco@10/h=6 arco@20/h=6 coluna@27/h=6/quebrada=1')
o.saida(14, 'moeda@4x3', 'torre@8/w=4/h=9')
o.enfeita([(3, 'coluna/h=4/quebrada=1'), (3, 'entulho'), (2, 'estandarte/h=2.6')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
