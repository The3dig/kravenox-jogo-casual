# mede.py PASTA... : brilho (centro do espectro), quanto fica acima de 2,5 kHz, se sobra algum apito agudo e se aparece no alto-falante do celular
import sys, glob, os, numpy as np
from scipy.io import wavfile
from scipy import signal
from efeitos_mede import volume
def linha(f):
    sr, x = wavfile.read(f); x = x.astype(float) / 32768; x = x if x.ndim == 1 else x.mean(1)
    P = np.abs(np.fft.rfft(x, 2 ** int(np.ceil(np.log2(len(x)))))) ** 2; F = np.fft.rfftfreq(2 ** int(np.ceil(np.log2(len(x)))), 1 / sr)
    c = (P * F).sum() / P.sum(); alto = P[F > 2500].sum() / P.sum()
    # apito: pico estreito acima de 1500 Hz que continua tocando depois de 150 ms
    y = x[int(.15 * sr):] if len(x) > .3 * sr else x; p = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2; ff = np.fft.rfftfreq(len(y), 1 / sr); m = ff > 1500; ap = 10 * np.log10(p[m].max() / (p.max() + 1e-20) + 1e-12)
    cel = signal.sosfilt(signal.butter(4, 300, 'highpass', fs=sr, output='sos'), x)
    return c, alto * 100, ap, volume(x), volume(cel), len(x) / sr
for d in sys.argv[1:]:
    print('==', d); print('%-14s %7s %8s %8s %7s %8s %6s' % ('som', 'brilho', '>2,5kHz', 'apito', 'volume', 'celular', 'seg'))
    for f in sorted(glob.glob(d + '/*.wav')): print('%-14s %6.0fHz %7.1f%% %6.0fdB %6.1f %7.1f %6.2f' % ((os.path.basename(f)[:-4],) + linha(f)))
