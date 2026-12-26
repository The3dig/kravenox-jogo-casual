# ajusta os .import: mipmaps nas peças do kit e nas artes; fundos em WebP com perdas
import glob,re,sys
import os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
def muda(f,pares):
    s=open(f).read(); o=s
    for k,v in pares.items(): s=re.sub(r'^'+re.escape(k)+r'=.*$',k+'='+v,s,flags=re.M)
    if s!=o: open(f,'w').write(s); return 1
    return 0
n=0
for f in glob.glob(P+'assets/ui/*.import'): n+=muda(f,{'mipmaps/generate':'true','compress/mode':'0','process/fix_alpha_border':'true'})
for f in glob.glob(P+'assets/fundos/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.82','mipmaps/generate':'false'})
for f in glob.glob(P+'assets/skins/*/kravenox.png.import')+[P+'assets/arte/kravenox.png.import']: n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.82' if 'skins' in f else '0.9'})
for f in glob.glob(P+'assets/mundos/*.import')+glob.glob(P+'assets/jogos/*.import')+glob.glob(P+'assets/modos/*.import')+[P+'assets/arte/cratera.png.import']: n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.88'})
# 23/12: as peças grandes do kit em WebP com perdas bem leves (o pacote do site caiu mais de 1 MB)
PESADAS='logo logo_en pedestal comecar laje laje_vazia assoalho aba_ativa abas portal portal_aberto piso gorro parede lateral tapete coluna porta porta_caida barra botao_ouro botao_vermelho botao_verde botao_azul botao_roxo botao_cinza botao_escuro cartao cartao_ouro cartao_roxo cartao_sangue painel fita borda_topo'.split()
for x in PESADAS:
    f=P+'assets/ui/%s.png.import'%x
    if os.path.exists(f): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.93'})
for f in glob.glob(P+'assets/ui/fx_*.import')+[P+'assets/ui/ic_%s.png.import'%x for x in ('garras','espinhos','raio','esmagamento','rasgo','cristal','passo','corrida','escudo','fonte')]: n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.9'})      # os símbolos em 3D e os golpes: sem perda pesariam o triplo
# 23/12: criaturas esculpidas em 3D: WebP com perdas bem leves (a arte tem muito detalhe e ficaria pesada)
for x in 'coisa devorador reivazio caos primeiro larvamae semrosto gigante punho larva sentinela esfera verme raiz eco fragmento soldado servo thornox thornox-2 thornox-3 thornox-4'.split():
    f=P+'assets/arte/%s.png.import'%x
    if os.path.exists(f): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.86','mipmaps/generate':'false'})
for w in (20,21,22,23,24): n+=muda(P+'assets/fundos/mundo-%d.jpg.import'%w,{'compress/lossy_quality':'0.74'})
# 24/12: as lajes de cada mundo e o clima
for f in glob.glob(P+'assets/lajes/mundo-*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.8','mipmaps/generate':'false'})
# 24/12: as figuras dos irmãos (a pequena, da luta, com mipmaps)
# 26/12: auras e molduras da loja
for f in glob.glob(P+'assets/auras/*.import')+glob.glob(P+'assets/molduras/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.82','mipmaps/generate':'true'})
# 26/12: ícones da interface e Ecos esculpidos; salas dos modos (os chãos grandes sem os tamanhos menores)
for f in glob.glob(P+'assets/ui/ic_*.import')+glob.glob(P+'assets/ecos/*.import')+[P+'assets/ui/gorro.png.import']: n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.88','mipmaps/generate':'true'})
for f in glob.glob(P+'assets/salas/*.import')+glob.glob(P+'assets/camp/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.84','mipmaps/generate':'false' if os.path.basename(f).split('.')[0] in ('horda','clareira','masmorra','cripta','templo','quarto','campo','ceu','camp') else 'true'})
# 25/12: passos das skins esculpidas, trajes e mascotes da loja
for f in glob.glob(P+'assets/skins/*/anda.png.import')+glob.glob(P+'assets/trajes/*.import')+glob.glob(P+'assets/mascotes/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.72' if 'anda' in f else '0.8','mipmaps/generate':'false'})
for f in glob.glob(P+'assets/irmaos/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.78' if f.endswith('-p.png.import') else '0.72','mipmaps/generate':'true' if f.endswith('-p.png.import') else 'false','process/fix_alpha_border':'true'})
# 25/12: a corrida da família, a tira das Crônicas e os cartazes dos mundos
for f in glob.glob(P+'assets/irmaos/corre/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.6','mipmaps/generate':'false'})
for f in glob.glob(P+'assets/cronicas/*.import')+glob.glob(P+'assets/mundos/cartaz-*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.8','mipmaps/generate':'false'})
# 25/12: quem conversa com o Kravenox antes de cada capítulo
for f in glob.glob(P+'assets/cenas/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.74','mipmaps/generate':'false'})
# 23/12: as formas do Kravenox
for f in glob.glob(P+'assets/formas/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.76','mipmaps/generate':'false'})
# 23/12: imagens da abertura animada
for f in glob.glob(P+'assets/cine/*.import'): n+=muda(f,{'compress/mode':'1','compress/lossy_quality':'0.86','mipmaps/generate':'false'})
print(n,'imports ajustados')
