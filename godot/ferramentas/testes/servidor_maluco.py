# Servidor que responde de tudo: certo, vazio, quebrado, trocado, lento, erro 500. Para testar o jogo com a internet ruim.
#   python3 servidor_maluco.py 8797 [semente]
import json, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1); CONTA = {}
def certo(rota):
    if 'ranking' in rota: return {'semana': '2026-S52', 'cat': 'poder', 'top': [{'pos': k + 1, 'nome': 'Jogador%d' % k, 'valor': 10 ** (k % 9), 'skin': R.choice(['', 'gelo', 'xx', 'ouro']), 'eu': k == 3} for k in range(R.choice([0, 1, 20]))], 'minha_pos': R.choice([0, 1, 4]), 'total': 40, 'campeoes': [{'pos': 1, 'nome': 'Zé', 'valor': 5, 'eu': R.random() < .5}]}
    if '/ordem/' in rota: return {'codigo': 'ABCDE', 'nome': 'Ordem', 'semana': '2026-S52', 'membros': [{'nome': 'Ana', 'golpes': 10, 'eu': True}], 'gigante_vida': 2000, 'gigante_golpes': 1999, 'derrubado': R.random() < .5, 'passada': None}
    if 'perfil' in rota: return {'nome': 'Ana', 'poder': 5000, 'abismo': 10 ** 7, 'capitulos': 70, 'pesadelo': 3, 'skins': 12, 'skin': 'gelo', 'titulo': 'Rei'}
    if 'save/carregar' in rota: return {'save': json.dumps({'liberado': R.choice([1, 40, 999, 'x', None]), 'feitos': R.choice([{}, [], 7, {'1': True}]), 'fragmentos': R.choice([10, -5, 1e18, 'z']), 'melhorias': R.choice([{}, {'vida': 'muito'}, {'vida': 9999}])}), 'tamanho': 10 ** 6, 't': 1}
    if 'sugestoes' in rota: return {'lista': [{'nome': 'Ana', 't': 1790000000000, 'texto': 'x ' * 200}]}
    if 'conta/' in rota: return {'ok': True, 'nome': 'Ana', 'id': 'abc', 'token': 't', 'admin': R.random() < .3}
    return {'ok': True}
LIXO = [None, '', 'texto', -1, 0, 1e18, [], {}, [1, 2], {'a': 1}, True, 'é' * 300]
def mexe(v, p=.35):
    if R.random() < p * .5: return R.choice(LIXO)
    if isinstance(v, dict): return {k: mexe(x, p) for k, x in v.items() if R.random() > p * .4}
    if isinstance(v, list): return [mexe(x, p) for x in v]
    return v
class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_POST(s): s.rfile.read(int(s.headers.get('Content-Length') or 0)); s.do_GET()
    def do_GET(s):
        q = R.random(); cod = 200; v = certo(s.path); corpo = None
        if q < .30: pass
        elif q < .74: v = mexe(v)
        elif q < .80: corpo = b''
        elif q < .85: corpo = b'<html>502 Bad Gateway</html>'; cod = 502
        elif q < .89: corpo = b'{"top":['
        elif q < .92: corpo = b'[]'
        elif q < .95: v = {'erro': R.choice(['token', 'sem internet', 'Ordem não encontrada', 'x' * 400, None, 5])}
        elif q < .98: time.sleep(R.uniform(.2, 1.5))
        else: s.connection.close(); return
        b = corpo if corpo is not None else json.dumps(v).encode()
        try: s.send_response(cod); s.send_header('Content-Type', 'application/json'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
        except Exception: pass
ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H).serve_forever()
