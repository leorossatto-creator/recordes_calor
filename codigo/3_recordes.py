"""Conta os recordes e o que o acaso daria.

Uso: python 3_recordes.py PASTA

Lê    PASTA/mensal.npz
Grava PASTA/recordes.npz   h, m, f [município, ano, mês]: recorde mensal da máxima, da média das máximas e da menor mínima;
                           a, b [município, ano]: recorde absoluto de calor e de frio; nulo_* faixa de 95% das razões por período

Os 56 anos são embaralhados 2.000 vezes, com o país inteiro na mesma ordem em cada sorteio, para manter a semelhança entre vizinhos."""
import sys, pathlib
import numpy as np
from numba import njit, prange
from comum import *

P = pathlib.Path(sys.argv[1]); z = np.load(P / 'mensal.npz'); am, ax, tn = z['am'], z['ax'], z['tn']
JAN = ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2016, 2025))


@njit(parallel=True)
def nulo(A, S):                                       # parte das séries com recorde em cada posição de cada sorteio
    n, Y = A.shape; K = len(S); out = np.zeros((K, Y))
    for p in prange(K):
        for i in range(n):
            m = -1e9
            for y in range(Y):
                v = A[i, S[p, y]]
                if v > m: m = v; out[p, y] += 1
    return out / n


def cheio(r): o = np.zeros((NM,) + r.shape[1:], bool); o[V] = r; return o


abs_c, abs_f = ax[V].max(2), tn[V].min(2)
R = dict(h=cheio(recorde(ax[V])), m=cheio(recorde(am[V])), f=cheio(recorde(tn[V], -1)), a=cheio(recorde(abs_c)), b=cheio(recorde(abs_f, -1)))
rg = np.random.default_rng(20261226); S = np.stack([rg.permutation(NY) for _ in range(2000)]); serie = lambda x: np.moveaxis(x[V], 2, 1).reshape(-1, NY).astype('f4')
for k, A in dict(h=serie(ax), m=serie(am), f=-serie(tn), a=abs_c.astype('f4'), b=-abs_f.astype('f4')).items():
    n = nulo(A, S); ob = recorde(A).mean(0); R['nulo_' + k] = np.array([[razao(ob, *j), *np.quantile(razao(n, *j), [.025, .975]), (razao(n, *j) >= razao(ob, *j)).mean()] for j in JAN])
    print(k, ' | '.join(f'{j[0]}-{j[1]} {q[0]:.2f} (acaso {q[1]:.2f} a {q[2]:.2f})' for j, q in zip(JAN, R['nulo_' + k])))
u = abs_c.argmax(1) >= 46; print('recorde absoluto em 2016-25:', round(u.mean(), 4), 'dos municípios')
np.savez(P / 'recordes.npz', **R)
