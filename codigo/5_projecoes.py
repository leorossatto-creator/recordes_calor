"""Recordes em cada modelo, contados dentro da própria série, de 1970 a 2050.

Uso: python 5_projecoes.py PASTA

Lê    PASTA/nex, de baixar/modelos_nasa.py
Grava PASTA/projecoes.npz   h, m, a [cenário, modelo, período]: razão dos recordes mensais da máxima, da média das máximas e do absoluto;
                            novo [cenário, modelo, município]: novo recorde absoluto em 2026-2050;
                            aq [cenário, modelo, município, mês]: média das máximas de 2031-50 menos a de 2006-25, °C;
                            freq [cenário, modelo, ano]: parte dos municípios-mês com recorde mensal da máxima; sigma, dT [modelo]: variabilidade da
                            máxima do mês em torno da tendência em 1970-2025 e mudança dela de 1970-89 para 2006-25, °C, no SSP2-4.5"""
import sys, pathlib
import numpy as np
from comum import *

P = pathlib.Path(sys.argv[1]); H81 = 1 / np.arange(1, 82)
JAN = ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2016, 2025), (2031, 2040), (2041, 2050))


def meses(n): return np.repeat(np.arange(12), 30) if n == 360 else (np.datetime64('%d-01-01' % (2001 if n == 365 else 2000)) + np.arange(n)).astype('datetime64[M]').astype(int) % 12


def ano_modelo(m, x, y):
    a = np.load(P / 'nex' / f'{m}_{x}_{y}.npy'); k = meses(len(a)); return np.stack([a[k == q].max(0) for q in range(12)], 1), np.stack([a[k == q].mean(0) for q in range(12)], 1)


Q = {k: np.zeros((3, 12, len(JAN))) for k in 'hma'}; novo = np.zeros((3, 12, NM), bool); aq = np.full((3, 12, NM, 12), np.nan, 'f4'); freq = np.zeros((3, 12, 81)); sigma, dT = np.zeros(12), np.zeros(12)
for i, m in enumerate(MODELOS):
    hist = [ano_modelo(m, 'historical', y) for y in range(1970, 2015)]
    for c, x in enumerate(CENARIOS):
        s = hist + [ano_modelo(m, x, y) for y in range(2015, 2051)]; X = np.stack([a for a, _ in s], 1); D = np.stack([b for _, b in s], 1) / 100; A = X[V].max(2)
        for k, r in (('h', recorde(X[V])), ('m', recorde(D[V])), ('a', recorde(A))):
            f = r.reshape(len(V), 81, -1).mean((0, 2)); Q[k][c, i] = [razao(f, *j, h=H81) for j in JAN]
        freq[c, i] = recorde(X[V]).mean((0, 2))
        if x == 'ssp245': w = X[V][:, :56] / 100.; sigma[i], dT[i] = variabilidade(w).mean(), (w[:, P2].mean(1) - w[:, P1].mean(1)).mean()
        novo[c, i, V] = A.argmax(1) >= 56; aq[c, i] = D[:, 61:81].mean(1) - D[:, 36:56].mean(1)
    print(m, Q['h'][:, i, 4:].round(2).tolist(), flush=True)
np.savez(P / 'projecoes.npz', **Q, novo=novo, aq=aq, freq=freq, sigma=sigma, dT=dT)
