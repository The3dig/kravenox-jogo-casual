# instrumenta.py DESTINO : copia o projeto e anota de onde vem cada cristal (para economia.gd)
import re,sys,subprocess,os
O='/home/user/kravenox-jogo-casual/godot/'; D=sys.argv[1].rstrip('/')+'/'
if not os.path.exists(D+'.godot'):
    os.makedirs(D,exist_ok=True)
    for x in os.listdir(O):
        if x not in ('build','ferramentas'): subprocess.run(['cp','-r',O+x,D],check=True)
else:
    for x in ('scripts','cenas','dados'): subprocess.run(['cp','-r',O+x,D],check=True)
p=D+'scripts/jogo.gd'; s=open(p).read()
def tr(ctx,a,r):
    global s
    i=s.index(ctx); j=s.index(a,i); assert j-i<900,(ctx,j-i); m=re.match(r'essencia ([+-])= (.+)',s[j:s.index('\n',j)]); novo=f'essencia {m[1]}= anota("{r}", {m[2]})'; s=s[:j]+novo+s[s.index('\n',j):]
tr('			"maldita":\n				if rende("pedra"','essencia += 1','pedra maldita')
tr('var come := rende("faminto"','essencia += come','raio faminto')
tr('var veio := rende("fonte%d"','essencia += veio','fonte')
tr('var premio: int = (m["premio"] + nb("ganancia"))','essencia += premio','monstros')
tr('			bonus_pendente = true\n			estado = "loja"','essencia += 3 + capitulo / 3','fim de onda')
tr('func descanso_entre_ondas','essencia += premio','fim de onda')
tr('var custo := custo_troca()','essencia -= custo','-trocar')
tr('var v := valor_venda(q)','essencia += v','venda')
tr('if essencia >= custo and colocar(i','essencia -= custo','-comprar')
tr('				"seguir":','essencia += 20','evento')
tr('g = rende("dourado"','essencia += g','eco dourado')
s+='''

var eco_conta := {}
func anota(de: String, v: int) -> int:
	eco_conta[de] = int(eco_conta.get(de, 0)) + v
	if de == "-trocar":
		eco_conta["-n_trocas"] = int(eco_conta.get("-n_trocas", 0)) + 1
	return v
'''
open(p,'w').write(s); print('pronto')
