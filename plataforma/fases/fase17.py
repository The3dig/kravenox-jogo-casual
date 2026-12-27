# O final · O Novo Reino (livro, cap. 35): ninguém para enfrentar. As florestas sobre as ruínas, o rio, quem sobreviveu, a árvore das quatro marcas e a porta da cidade.
from obra import *
o = Obra(17, 'O Novo Reino', 112, 30, '35', z=6)
o.poe(0, 0, 1, 29); o.x = 2
o.chao(17, 'inicio@4.5', 'arvoref@1.4/h=7 coluna@7.5/h=2.6/quebrada=1 coluna@10/h=4/quebrada=1 arvoref@14/h=6')
o.sobe(1).chao(14, 'encontro:seraphyne@8.5', 'raizona@2.4/l=3 arco@8.6/h=6.4 arvoref@13/h=7')
o.desce(1).chao(3, '', 'raizona@1.6/l=2'); o.desce(1).chao(7, '', '').agua(0, 7, o.z, o.z + 1.1); o.sobe(1).chao(3)
o.chao(17, 'povo:g_garoto@4.4 povo:g_crianca@5.8 povo:g_homem@9.6 povo:g_raizes@11.4 encontro:povo@8', 'casa@6/w=5/h=3.2 lampiao@10.6 cerca@12/l=3 arvoref@16/h=6.5')
o.sobe(1).chao(12, 'encontro:nome@7', 'cristalzao@3/h=2.4 arvoref@6/h=6 cristalzao@10/h=3')
o.sobe(1).chao(13, 'encontro:arvore@7.2', 'raizona@3.6/l=3 arvoref@7.4/h=12 raizona@10.6/l=3')
o.chao(24, 'encontro:cidade@11 povo:g_velha@15 povo:g_lira@16.4', 'torre@4/w=3/h=9 arco@10.5/w=4.4/h=7.6 torre@17/w=3.4/h=11 casa@21/w=5/h=4 estandarte@7.6/h=3 estandarte@13.6/h=3'); o.e('luz', o.x - 9, o.z + 2.2); o.e('saida', o.x - 9, o.z)
o.enfeita([(2, 'raizona/l=2'), (2, 'coluna/h=2.6/quebrada=1'), (1, 'cerca/l=2')], (5, 9)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
