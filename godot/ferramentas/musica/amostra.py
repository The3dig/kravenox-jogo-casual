# amostra.py SAIDA.mp4 : vídeo curto com o antes e o agora dos sons, nos volumes do jogo
import sys, subprocess, os, numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SR = 44100; J = '/home/user/kravenox-jogo-casual/'; V = J + 'versoes-antigas/'; W = '/home/user/ferr/som2/'; T = '/tmp/kxd/amostra/'; os.makedirs(T, exist_ok=True)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], check=True, stdout=subprocess.PIPE).stdout, np.float32).reshape(-1, 2).astype(np.float64)
EF, MU = 10 ** (-7.9 / 20), 10 ** (-6.9 / 20)      # volumes do jogo: efeitos 90%, música 80%
ve = lambda n: V + 'sons-2026-12-22/%s.wav' % n; no = lambda n: J + 'godot/sons/%s.wav' % n
def bate(lista, seg):
    x = np.zeros((int(seg * SR), 2))
    for t, f in lista:
        s = le(f) * EF; a = int(t * SR); m = min(len(s), len(x) - a); x[a:a + m] += s[:m]
    return x
def trecho(f, ini, seg):
    x = le(f)[int(ini * SR):int((ini + seg) * SR)] * MU; k = int(.35 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; return x
mv = lambda n: V + 'musicas-2026-12-22/%s.ogg' % n; mn = lambda n: W + 'ogg/%s.ogg' % n
P = [('ANTES', 'Pegar o item da loja', 7, lambda: bate([(.2 + i * .55, ve('gema')) for i in range(3)], 2.6)),
     ('AGORA', 'Encaixar o item', 7, lambda: bate([(.2, no('colocar')), (1.2, no('colocar'))], 2.7)),
     ('AGORA', 'Fundir dois iguais', 7, lambda: bate([(.2, no('fusao'))], 2.2)),
     ('ANTES', 'Passar pelo Cristal, em 4x', 7, lambda: bate([(.15 + i * .36, ve('gema')) for i in range(7)], 3.2)),
     ('AGORA', 'Passar pelo Cristal, em 4x', 7, lambda: bate([(.15 + i * 1.0, no('cura')) for i in range(3)], 3.4)),
     ('ANTES', 'Garras', 9, lambda: bate([(.2 + i * .5, ve('corte')) for i in range(3)], 2.1)),
     ('AGORA', 'Garras', 9, lambda: bate([(.2 + i * .5, no('corte%d' % (i + 1))) for i in range(3)], 2.3)),
     ('AGORA', 'Raio e monstro caindo', 9, lambda: bate([(.2, no('raio1')), (.5, no('acerto1')), (1.3, no('raio2')), (1.55, no('acerto3'))], 2.9)),
     ('AGORA', 'Subir de nível', 9, lambda: bate([(.2, no('nivel'))], 3.0)),
     ('AGORA', 'Chefe chegando', 12, lambda: bate([(.2, no('chefe'))], 4.2)),
     ('ANTES', 'Música da abertura', 1, lambda: trecho(mv('reino'), 0, 7)), ('AGORA', 'Música da abertura', 1, lambda: trecho(mn('reino'), 0, 12)),
     ('ANTES', 'Além das Montanhas', 7, lambda: trecho(mv('alem'), 0, 7)), ('AGORA', 'Além das Montanhas', 7, lambda: trecho(mn('alem'), 47.4, 12)),
     ('AGORA', 'O último mundo', 19, lambda: trecho(mn('vale'), 17.4, 12)), ('AGORA', 'Batalha', 15, lambda: trecho(mn('batalha'), 0, 11)), ('AGORA', 'Chefe', 17, lambda: trecho(mn('chefe'), 0, 11))]
ft = lambda n, t: ImageFont.truetype(J + 'godot/fontes/' + n, t); som, quadros = [], []
for i, (q, nome, mundo, f) in enumerate(P):
    x = f(); som.append(x)
    bg = Image.open(J + 'godot/assets/fundos/mundo-%02d.jpg' % mundo).convert('RGB') if os.path.exists(J + 'godot/assets/fundos/mundo-%02d.jpg' % mundo) else Image.open(J + 'godot/assets/arte/cratera.png').convert('RGB')
    e = max(720 / bg.width, 1280 / bg.height); bg = bg.resize((int(bg.width * e) + 1, int(bg.height * e) + 1)); bg = bg.crop(((bg.width - 720) // 2, (bg.height - 1280) // 2, (bg.width - 720) // 2 + 720, (bg.height - 1280) // 2 + 1280)).filter(ImageFilter.GaussianBlur(2))
    bg = Image.blend(bg, Image.new('RGB', bg.size, (10, 5, 16)), .52 if q == 'AGORA' else .74); d = ImageDraw.Draw(bg); cor = (255, 206, 110) if q == 'AGORA' else (170, 160, 182)
    d.rounded_rectangle((210, 470, 510, 560), 18, fill=(28, 16, 40), outline=cor, width=3); d.text((360, 514), q, font=ft('cinzel.ttf', 50), fill=cor, anchor='mm')
    pal, lin = nome.split(), ['']
    for p in pal: lin = lin[:-1] + [(lin[-1] + ' ' + p).strip()] if len(lin[-1] + p) < 20 else lin + [p]
    for k, l in enumerate(lin): d.text((360, 640 + k * 62), l, font=ft('alegreya-sans-bold.ttf', 54), fill=(255, 246, 232), anchor='mm', stroke_width=3, stroke_fill=(10, 4, 16))
    d.text((360, 90), 'KRAVENOX', font=ft('cinzel.ttf', 44), fill=(214, 90, 70), anchor='mm'); d.text((360, 140), 'sons novos', font=ft('alegreya-sans-bold.ttf', 32), fill=(214, 200, 224), anchor='mm')
    for k in range(len(P)): d.rounded_rectangle((40 + k * 640 / len(P), 1190, 40 + (k + .8) * 640 / len(P), 1198), 4, fill=(255, 206, 110) if k <= i else (90, 76, 104))
    bg.save(T + '%02d.png' % i); quadros.append(len(x) / SR)
y = np.concatenate(som) * 3.0; y = np.tanh(y * 1.02) if np.abs(y).max() > .98 else y
wavfile.write(T + 's.wav', SR, (np.clip(y, -1, 1) * 32767).astype(np.int16)); open(T + 'l.txt', 'w').write(''.join("file '%02d.png'\nduration %.4f\n" % (i, s) for i, s in enumerate(quadros)) + "file '%02d.png'\n" % (len(P) - 1))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', T + 'l.txt', '-i', T + 's.wav', '-vf', 'fps=12,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[1]], check=True)
print('%.1f s, %d KB, pico %.2f' % (len(y) / SR, os.path.getsize(sys.argv[1]) // 1024, np.abs(y).max()))
