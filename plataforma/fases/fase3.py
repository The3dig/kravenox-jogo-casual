# Fase 3 · Floresta Morta (livro, cap. 4): árvores enormes sem folhas, raízes como ossos expostos, larvas maiores que as do Abismo. Uma criança num galho, e o Guardião Branco.
from obra import *
o = Obra(3, 'Floresta Morta', 256, 34, 4, z=8)
o.poe(0, 0, 1, 33); o.x = 2
o.chao(20, 'inicio@3.5 moeda@8x3 larva@11 memoria:1@17,3.0 longa@17', 'arvore@2/h=9/grossa=1.4 tumulo@7 arvore@12/h=8/cristais=4 raizona@17/l=3'); o.tab((13.4, 1.6))
o.pontas(4, 'moeda@2,2.6x3~'); o.chao(9, 'raiz@5.5 cristal@2', 'arvore@4/h=9.5/grossa=1.5/cristais=3'); o.sobe(2).chao(9, 'longa@5 moeda@4x2', 'raizona@6/l=3')
# o brejo: galhos caídos e uma raiz que vai e volta
o.fosso(15, 'eco@5,4.4 moeda@4,3x3 eco@12,5'); o.tab((2.4, .3), (6, 1.2)); o.lousa(10.6, .9, 1.6, 0, .9)
# a criança no galho
o.chao(22, 'ponto@2.2 ovo:lamina@6 encontro:lira@13 cristal@18.4 longa@20.5', 'arvore@4/h=8 arvore@11/h=10.5/grossa=1.8/cristais=6 arvore@17/h=8.5/cristais=3')
# a árvore oca: sobe pelos galhos
o.chao(15, 'verme@4 moeda@3.4,4x2 moeda@9.4,6.2x2 eco@7,8.6 moeda@4,9.4x2 memoria:2@.8,12.4', 'arvore@7.5/h=13/grossa=2.4/cristais=5'); o.tab((3.4, 2.6), (9.4, 4.8), (4, 7.4), (9.8, 9.6), (1.2, 11.4))
o.sobe(11).chao(12, 'raiz@4 longa@9 cristal:1@6.5 moeda@8,1.3x3', 'arvore@3/h=7 arvore@9/h=6.5/cristais=3')
# galhos podres: não dá para parar
o.fosso(18, 'eco@6,3.4 eco@13,4 moeda@5,1.8x4 moeda@13.4,1.6x3'); o.lajes(1, 0, 7); o.pedra(8.5, 0, 2, 3); o.lajes(11, 0, 6)
o.chao(8, 'ponto@2 larva@5', 'arvore@5/h=7'); o.desce(3).chao(6, 'longa@3'); o.desce(4).chao(7, 'verme@3.4 moeda@3x2', 'raizona@4/l=3')
# por baixo das raízes
o.chao(10, 'larva@4 larva@7 estaca@5.5,5', 'cranio@3', t=5, cume=o.z + 11); o.pontas(3, 'moeda@1.5,2.4x2'); o.chao(9, 'verme@4 ovo:cristal@7', 'costelas@5/l=2.6/h=1.6'); o.pontas(3, 'moeda@1.5,2.4x2~'); o.chao(9, 'raiz@4 estaca@7,5')
# a flor de cristal joga ele para cima; atrás da parede rachada, a última memória
o.chamine(6, 8, 'mola@3 moeda@3,4 moeda@3,6 moeda@3,8'); o.chao(11, 'longa@5.4 eco@8.5', 'arvore@4/h=8 arvore@9.4/h=7/cristais=3').nicho(o.z - 8, 7, 3, 'memoria:3@5.2 moeda@3.4x2')
o.desce(1).chao(8, 'ponto@2.4 cristal@5.6', 'tumulo@4')
o.arena(27, 'guardiao', 14, plats=(('tabua', 5, 2.6), ('tabua', 13.5, 5.0), ('tabua', 22, 2.6)), d='arvore@4/h=10/grossa=1.6/cristais=4 arvore@13.5/h=12/grossa=2.0/cristais=5 arvore@23/h=10/grossa=1.6/cristais=3')
o.saida(14, 'moeda@4x3', 'arvore@4/h=9 raizona@8/l=3')
o.enfeita([(5, 'arvore/h=8'), (3, 'raizona/l=2'), (1, 'tumulo'), (1, 'costelas/l=2.0/h=1.2'), (1, 'arvore/h=6/cristais=3')], (3.0, 6)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
