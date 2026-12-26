"""Máxima diária de cada município ao nível do BR-DWGD, e as estatísticas de cada mês.

Uso: python 2_base.py PASTA

Lê    PASTA/base  arquivos de baixar/zenodo.py
Grava PASTA/TA.npy, TN.npy   máxima ajustada e mínima do ERA5-Land, °C, [município, dia], 1970-2025; TO.npy, a máxima sem ajuste; BR.npy, a do BR-DWGD
      PASTA/mensal.npz       am média das máximas do mês, ax maior máxima do mês, tn menor mínima do mês, [município, ano, mês];
                             vr, di valor e dia (a partir de 1970-01-01) do recorde absoluto

1. Nos arquivos de 2024 e 2025, o último dia de cada mês tem uma só hora de dados: máxima e mínima são iguais em todos os
   municípios. Esses 24 dias ficam ausentes.
2. Em cada mês, com os dias de 2009 a 20/03/2024 do próprio mês e dos dois vizinhos, cada faixa da máxima do ERA5-Land
   recebe a diferença entre os quantis das duas bases. É o procedimento do painel das noites quentes. A contagem de recordes
   do mês depende só da ordem dos valores e não muda com o ajuste."""
import sys, pathlib
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
from numba import njit, prange
from comum import *

P = pathlib.Path(sys.argv[1]); B = P / 'base'
dia = np.arange(np.datetime64(f'{Y0}-01-01'), np.datetime64(f'{Y1 + 1}-01-01')); ano = dia.astype('datetime64[Y]').astype(int) + 1970; mes = dia.astype('datetime64[M]').astype(int) % 12
cod = np.load(B / 'era_tmax_cod.npy'); assert (np.load(B / 'era_tmin_cod.npy') == cod).all() and (np.load(B / 'br_tmax_cod.npy') == cod).all()
linha = {int(c): i for i, c in enumerate(cod)}; SRC = np.array([linha[ORIGEM.get(int(c), int(c))] for c in COD])
TQ = (np.arange(100) + .5) / 100


def era(v):
    a = np.load(B / f'era_{v}.npy', mmap_mode='r'); i0 = int((dia[0] - np.datetime64('1950-01-01')).astype(int)); n = a.shape[1] - i0
    o = np.full((NM, len(dia)), np.nan, 'f4'); o[:, :n] = np.asarray(a[:, i0:])[SRC]; j = n
    for y in range(2023, Y1 + 1):
        t = pq.read_table(B / f'era_{v}_{y}.parquet'); nomes = [s for s in t['name'].unique().to_pylist() if s.endswith('mean')]
        p = t.filter(pc.is_in(t['name'], pa.array(nomes))).to_pandas().pivot(index='code_muni', columns='date', values='value').reindex([int(c) for c in cod])
        assert p.shape[1] == (ano == y).sum(); o[:, j:j + p.shape[1]] = p.to_numpy('f4')[SRC]; j += p.shape[1]
    assert j == len(dia); return o - 273.15


@njit(parallel=True)
def aplica(X, QE, DQ, out):
    for i in prange(X.shape[0]): out[i] = X[i] + np.interp(X[i], QE[i], DQ[i])


TX, TN = era('tmax'), era('tmin')
ruim = np.flatnonzero(np.abs(TX[V] - TN[V]).max(0) == 0); print('dias com uma só hora:', len(ruim), dia[ruim[[0, -1]]]); assert len(ruim) == 24
TX[:, ruim] = np.nan; TN[:, ruim] = np.nan
br = np.load(B / 'br_tmax.npy', mmap_mode='r'); i0 = int((dia[0] - np.datetime64('1961-01-01')).astype(int)); BR = np.asarray(br[:, i0:])[SRC]; nb = BR.shape[1]
usa = (dia[:nb] >= np.datetime64('2009-01-01')) & ~np.isnan(TX[V[0], :nb]); TA = np.full(TX.shape, np.nan, 'f4')
for k in range(12):
    w = np.flatnonzero(usa & np.isin(mes[:nb], [(k - 1) % 12, k, (k + 1) % 12]))
    qe, qb = [np.quantile(b[V][:, w], TQ, axis=1, method='hazen').T for b in (TX, BR)]
    c = np.flatnonzero((mes == k) & ~np.isnan(TX[V[0]])); x = TX[V][:, c].astype('f8'); o = np.empty_like(x)
    aplica(x, np.maximum.accumulate(qe + np.arange(100) * 1e-5, 1).astype('f8'), (qb - qe).astype('f8'), o); TA[np.ix_(V, c)] = o
np.save(P / 'TA.npy', TA); np.save(P / 'TO.npy', TX); np.save(P / 'TN.npy', TN); np.save(P / 'BR.npy', BR)
am, ax, _ = mensal(TA, ano - Y0, mes, NY); _, _, tn = mensal(TN, ano - Y0, mes, NY); z = np.nan_to_num(TA, nan=-99)
np.savez(P / 'mensal.npz', am=am, ax=ax, tn=tn, vr=z.max(1), di=z.argmax(1)); print('base gravada', TA.shape, np.isnan(am[V]).sum(), 'meses sem valor')
