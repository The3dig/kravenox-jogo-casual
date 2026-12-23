# Textos do código que não estão no dicionário de inglês.
import re,json
s=open('/home/user/kravenox-jogo-casual/godot/scripts/jogo.gd').read()
en=json.load(open('/home/user/kravenox-jogo-casual/godot/dados/en.json')); up={k.upper() for k in en}
s=re.sub(r'(?m)^\s*#.*$','',s); s=re.sub(r'const JS_CONTA := """.*?"""','',s,flags=re.S); s=re.sub(r'""".*?"""','',s,flags=re.S)
out=[]
for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"',s):
    t=m.group(1).replace('\\"','"').replace('\\n','\n')
    if t in en or t.upper() in up or len(t)<3: continue
    if not re.search(r'[A-Za-zÀ-ú]{3}',t): continue
    if re.match(r'^[a-z0-9_./:%-]+$',t): continue           # ids, caminhos
    if re.search(r'res://|https?:|window\.|localStorage|ROBO|navigator|function|\.png|\.json|%[0-9]*x',t): continue
    ln=s[:m.start()].count('\n'); 
    if t not in out: out.append(t)
print(len(out)); 
for t in out: print(json.dumps(t,ensure_ascii=False))
