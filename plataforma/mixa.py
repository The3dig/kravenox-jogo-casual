# python3 mixa.py SAIDA.mp4 MUSICA pasta1:ini:fim pasta2:ini:fim ... : junta os quadros filmados (30 por segundo), com os sons do jogo e a música
import sys, json, os, glob, subprocess, wave, tempfile; import numpy as np
S, MUS, PS = sys.argv[1], sys.argv[2], sys.argv[3:]; R = 44100; AQ = os.path.dirname(os.path.abspath(__file__)); SONS = AQ + '/../godot/sons/'; tmp = tempfile.mkdtemp(); n = 0; ev = []; C = {}
for p in PS:
    d, a, b = p.split(':'); a, b = float(a), float(b); fs = sorted(glob.glob(d + '/*.jpg'))[int(a * 30):int(b * 30)]; t0 = n / 30
    for f in fs: os.symlink(os.path.abspath(f), f'{tmp}/{n:05d}.jpg'); n += 1
    ev += [(q, t0 + t - a, v, k) for q, t, v, k in json.load(open(d + '/som.json')) if a <= t < b]
def le(q):
    if q not in C: w = wave.open(SONS + q + '.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; x = x.reshape(-1, w.getnchannels()).mean(1); C[q] = x if w.getframerate() == R else np.interp(np.arange(0, len(x) * R / w.getframerate()) * w.getframerate() / R, np.arange(len(x)), x)
    return C[q]
T = int(n / 30 * R); y = np.zeros(T + R * 3, np.float32)
for q, t, v, k in ev: x = le(q); x = np.interp(np.arange(0, len(x) / k) * k, np.arange(len(x)), x); i = int(t * R); y[i:i + len(x)] += x[:max(0, len(y) - i)] * v * .8
m = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', MUS, '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'], capture_output=True).stdout, np.float32); m = np.tile(m, T // len(m) + 2)[:len(y)] * .5; m[-R * 4:] *= np.linspace(1, 0, R * 4); y = np.tanh((y + m) * 1.1)[:T]; y[-R:] *= np.linspace(1, 0, R)
w = wave.open(tmp + '/s.wav', 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y * 30000).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', tmp + '/%05d.jpg', '-i', tmp + '/s.wav', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', S], check=True); print(S, n, 'quadros', round(n / 30, 1), 's', round(os.path.getsize(S) / 1048576, 1), 'MB', len(ev), 'sons')
