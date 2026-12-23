# confere_musica.py NOVA.wav|ogg ANTIGA.ogg ... (pares) : brilho, equilíbrio, terça maior x menor e emenda do laço
import sys, subprocess, numpy as np
from scipy import signal
import orquestra as o
SR = 44100
def le(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], check=True, stdout=subprocess.PIPE).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def analisa(x):
    m = x.mean(1); f, t, S = signal.spectrogram(m, SR, nperseg=16384, noverlap=8192); p = S.mean(1); c = (p[f > 60] * f[f > 60]).sum() / p[f > 60].sum()
    b = [10 * np.log10(p[(f >= a) & (f < z)].mean() + 1e-15) for a, z in ((40, 120), (120, 300), (300, 800), (800, 2000), (2000, 5000), (5000, 12000))]; b = np.array(b) - np.mean(b[1:4])
    cr = np.zeros(12)
    for i, fr in enumerate(f):
        if 80 < fr < 1500: cr[int(round(69 + 12 * np.log2(fr / 440))) % 12] += p[i] / fr
    return c, b, cr / cr.max()
N = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
for i in range(1, len(sys.argv) - 1, 2) if __name__ == "__main__" else []:
    for rot, f in (('antes', sys.argv[i + 1]), ('agora', sys.argv[i])):
        x = le(f); c, b, cr = analisa(x); k = int(np.argmax(cr)); e = x[-2205:].mean(1); s = x[:2205].mean(1)
        print('%-6s %-34s %5.1fs %6.1f LUFS  brilho %4.0f Hz  bandas %s  mais forte %-2s terça menor %.2f maior %.2f  emenda: salto %.3f, energia %.1f/%.1f dB' % (rot, f.split('/')[-1], len(x) / SR, o.lufs(x), c, np.round(b).astype(int), N[k], cr[(k + 3) % 12], cr[(k + 4) % 12], abs(x[-1].mean() - x[0].mean()), 10 * np.log10(np.mean(e ** 2) + 1e-12), 10 * np.log10(np.mean(s ** 2) + 1e-12)))
