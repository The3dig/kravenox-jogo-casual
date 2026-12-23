import numpy as np
from orquestra import SR, filtra, sos, prateleira
n = lambda s: int(SR * s)
def volume(x):
    k = filtra(x, prateleira(1500, 4.0), sos('highpass', 60)); b = n(.1); p = np.convolve(k ** 2, np.ones(b) / b, 'same'); return 10 * np.log10(p.max() + 1e-12)
