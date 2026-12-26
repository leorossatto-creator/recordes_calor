"""Testes de robustez da versão 0.2.

Uso: python 7_testes.py PASTA PASTA_DADOS

Lê    as saídas dos programas 2 a 5
Grava PASTA_DADOS/testes_de_robustez.csv, uma linha por número: teste, caso, medida, valor

1 bases       os 64% e as razões no ERA5-Land sem ajuste, sem o último dia de nenhum mês, no BR-DWGD e nas estações
2 blocos      a faixa do acaso com os anos embaralhados em blocos de 1, 2, 3 e 5, em ordem circular
3 pesos       cada município com o mesmo peso, pela população e pela área
4 quando/onde o painel e as estações nos mesmos dias: por ano, por mês, por estação e por região
5 explicação  quanto da diferença entre municípios vem do aquecimento e do aquecimento dividido pela variabilidade
6 meses       a parte dos recordes de cada mês que vem de um só ano
7 margem      por quanto o recorde anterior foi superado e há quanto tempo ele valia, com 40 sorteios para comparar
8 modelos     contagem, variabilidade e anos de El Niño forte"""
import sys, pathlib
import numpy as np, pandas as pd, shapely
from functools import reduce
from numba import njit, prange
from scipy import stats
from shapely.geometry import Polygon
from comum import *
from projecao import contorno, ESCALA

P, D = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); z = np.load(P / 'mensal.npz'); am, ax = z['am'], z['ax']; r = np.load(P / 'recordes.npz'); LIN = []
nd = am.shape[1] and np.load(P / 'TA.npy', mmap_mode='r').shape[1]; dia = np.datetime64('1970-01-01') + np.arange(nd); ano = dia.astype('datetime64[Y]').astype(int) + 1970; mes = dia.astype('datetime64[M]').astype(int) % 12
MES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']; h10 = H[46:].sum()


def poe(teste, caso, **k):
    for m, v in k.items(): LIN.append((teste, caso, m, float(v)))
    print(teste, '|', caso, '|', ' '.join(f'{m}={v:.3g}' for m, v in k.items()), flush=True)


freq = lambda x: recorde(x).reshape(len(x), x.shape[1], -1).mean((0, 2)); rz = lambda x, a, b: razao(freq(x), a, b); ultima = lambda x: 100 * (x.argmax(1) >= x.shape[1] - 10).mean(); r2 = lambda y, x: np.corrcoef(x, y)[0, 1] ** 2

# 1
def base(caso, x, a, b, m=None): poe('bases', caso, dia_mais_quente_na_ultima_decada_pct=ultima(x[V].max(2)), esperado_pct=1000 / x.shape[1], razao_mensal=rz(x[V], a, b), razao_absoluta=rz(x[V].max(2), a, b), **({'razao_da_media': rz(m[V], a, b)} if m is not None else {}))


T = np.load(P / 'TO.npy'); _, orig, _ = mensal(T, ano - 1970, mes, NY); T = np.load(P / 'TA.npy'); T[:, np.r_[mes[1:] != mes[:-1], True]] = np.nan; sm, sx, _ = mensal(T, ano - 1970, mes, NY); del T
k = ano <= 2023; bm, bx, _ = mensal(np.load(P / 'BR.npy', mmap_mode='r')[:, :k.sum()].copy(), ano[k] - 1970, mes[k], 54)
base('painel, 1970-2025', ax, 2016, 2025, am); base('ERA5-Land sem ajuste, 1970-2025', orig, 2016, 2025); base('sem o último dia de nenhum mês, 1970-2025', sx, 2016, 2025, sm); base('BR-DWGD, 1970-2023', bx, 2014, 2023, bm); base('painel, 1970-2023', ax[:, :54], 2014, 2023, am[:, :54])

# 2
@njit(parallel=True)
def sorteia(A, S):
    n, Y = A.shape; K = len(S); f = np.zeros((K, Y)); u = np.zeros(K)
    for p in prange(K):
        for i in range(n):
            m = -1e9; w = 0
            for y in range(Y):
                v = A[i, S[p, y]]
                if v > m: m = v; f[p, y] += 1; w = y
            if w >= Y - 10: u[p] += 1
    return f / n, u / n


rg = np.random.default_rng(20261226); serie = np.moveaxis(ax[V], 2, 1).reshape(-1, NY).astype('f4'); absol = ax[V].max(2).astype('f4'); ob = rz(ax[V], 2016, 2025), ultima(ax[V].max(2)) / 100
for L in (1, 2, 3, 5):
    S = np.empty((2000, NY), int)
    for i in range(2000): s = np.roll(np.arange(NY), rg.integers(NY)); b = [s[j:j + L] for j in range(0, NY, L)]; rg.shuffle(b); S[i] = np.concatenate(b)
    q = razao(sorteia(serie, S)[0], 2016, 2025); u = sorteia(absol, S)[1]
    poe('blocos', f'{L} ano(s)', razao_mensal_p2_5=np.quantile(q, .025), razao_mensal_p97_5=np.quantile(q, .975), razao_mensal_maior=q.max(), sorteios_iguais_ou_maiores=(q >= ob[0]).sum(), ultima_decada_p2_5_pct=100 * np.quantile(u, .025), ultima_decada_p97_5_pct=100 * np.quantile(u, .975), ultima_decada_sorteios_iguais_ou_maiores=(u >= ob[1]).sum())

# 3
def area(p): a = [shapely.make_valid(Polygon(q)) for q in contorno(p) if len(q) >= 4]; return reduce(lambda x, y: x.symmetric_difference(y), a).area / ESCALA ** 2 / 1e6 if a else 0.


c10, f10 = [r[q][:, 46:].sum((1, 2)) for q in 'hf']; dm = am[:, P2].mean(1) - am[:, P1].mean(1); hoje = ax.max(2).argmax(1) >= 46
for n, w in (('município', np.ones(NM)), ('população', POP * 1.), ('área', np.array([area(p) for p in M['pn']]))):
    w = w[V] / w[V].sum(); poe('pesos', n, dia_mais_quente_na_ultima_decada_pct=100 * (w * hoje[V]).sum(), razao_calor=(w * c10[V]).sum() / 12 / h10, razao_frio=(w * f10[V]).sum() / 12 / h10, mudanca_media_maximas_C=(w * dm[V].mean(1)).sum(), mudanca_setembro_C=(w * dm[V][:, 8]).sum())

# 4
s = np.load(P / 'estacoes.npz'); E, X, mun = s['e'], s['p'], s['mun']; ne = len(E); mx = np.full((2, ne, 55, 12), np.nan)
for y in range(55):
    for m in range(12):
        d = np.flatnonzero((ano == 1970 + y) & (mes == m)); k = np.isfinite(E[:, d]) & np.isfinite(X[:, d]); o = k.sum(1) >= 20
        for q, A in enumerate((E, X)): mx[q, o, y, m] = np.nanmax(np.where(k, A[:, d], np.nan), 1)[o]


def conta(x, a, b):                                   # recordes e esperados, [estação, mês], com as falhas da estação
    n = np.zeros((ne, 12)); m = np.full((ne, 12), -1e9); R, X_ = n.copy(), n.copy()
    for y in range(55):
        v = np.nan_to_num(x[:, y], nan=-1e9); k = np.isfinite(x[:, y]); n += k
        if a <= 1970 + y <= b: R += k & (v > m); X_ += np.where(k, 1 / np.maximum(n, 1), 0)
        m = np.where(k, np.maximum(m, v), m)
    return R, X_


(Re, Ex), (Rp, _) = conta(mx[0], 2015, 2024), conta(mx[1], 2015, 2024); anual = np.array([[conta(mx[q], y, y)[0].sum() / conta(mx[q], y, y)[1].sum() for y in range(1980, 2025)] for q in (0, 1)]); cor = lambda a, b: np.corrcoef(a, b)[0, 1]; t = lambda R, a: R.sum(a) / Ex.sum(a)
poe('quando', 'ano a ano, 1980-2024', correlacao=cor(*anual)); poe('quando', 'mês a mês, 2015-2024', correlacao=cor(t(Re, 0), t(Rp, 0)))
uf = UF[mun]; reg = REG[mun]; poe('onde', 'estação a estação, 2015-2024', correlacao=cor(t(Re, 1), t(Rp, 1)), correlacao_sem_AM=cor(t(Re, 1)[uf != 'AM'], t(Rp, 1)[uf != 'AM']), n=ne)
for g, k in [('Amazonas', uf == 'AM')] + [(g, reg == g) for g in ('N', 'NE', 'CO', 'SE', 'S')]: poe('onde', g if g == 'Amazonas' else 'região ' + g, razao_estacao=t(Re, 1)[k].mean(), razao_painel=t(Rp, 1)[k].mean(), n=k.sum())
for m in range(12): poe('quando', MES[m], razao_estacao=t(Re, 0)[m], razao_painel=t(Rp, 0)[m])
ye, yp = ano[np.nanargmax(E, 1)], ano[np.nanargmax(X, 1)]; poe('onde', 'ano do dia mais quente', igual_pct=100 * (ye == yp).mean(), estacao_em_2015_2024_pct=100 * (ye >= 2015).mean(), painel_em_2015_2024_pct=100 * (yp >= 2015).mean())

# 5 e 6
A = ax[V].astype('f8'); n10 = r['h'][V][:, 46:].sum(1).astype(float); dT = A[:, P2].mean(1) - A[:, P1].mean(1); sg = variabilidade(A); ref = A[:, P1].std(1, ddof=1)
for n, x in (('aquecimento', dT), ('variabilidade', sg), ('aquecimento dividido pela variabilidade de 1970-89', dT / ref), ('aquecimento dividido pela variabilidade em torno da tendência', dT / sg)):
    poe('explicação', n, R2_entre_municipios=r2(n10.sum(1), x.mean(1)), spearman_entre_municipios=stats.spearmanr(n10.sum(1), x.mean(1))[0], R2_municipio_mes=r2(n10.ravel(), x.ravel()))
pa = r['h'][V][:, 46:].mean(0)
for m in range(12): j = pa[:, m].argmax(); poe('meses', MES[m], razao=pa[:, m].sum() / h10, ano_com_mais_recordes=2016 + j, parte_desse_ano_pct=100 * pa[j, m] / pa[:, m].sum(), razao_sem_esse_ano=(pa[:, m].sum() - pa[j, m]) / (h10 - H[46 + j]), mudanca_maxima_do_mes_C=dT[:, m].mean(), variabilidade_C=sg[:, m].mean())

# 7
def margem(x):                                        # recordes desde 1980: ano, margem e idade do recorde superado
    m = x[:, 0].copy(); w = np.zeros(m.shape, int); o = []
    for y in range(1, x.shape[1]):
        q = x[:, y] > m
        if y >= 10: o.append(np.column_stack([np.full(q.sum(), 1970 + y), (x[:, y] - m)[q], (y - w)[q]]))
        w = np.where(q, y, w); m = np.where(q, x[:, y], m)
    return np.vstack(o)


F = margem(A); med = lambda q: dict(recordes=len(q), mediana_C=np.median(q[:, 1]), acima_de_1C_pct=100 * (q[:, 1] > 1).mean(), acima_de_2C_pct=100 * (q[:, 1] > 2).mean(), idade_mediana_anos=np.median(q[:, 2]))
for a, b in ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2015), (2016, 2025)): poe('margem', f'{a}-{b}', **med(F[(F[:, 0] >= a) & (F[:, 0] <= b)]))
rg = np.random.default_rng(7); o = [med(q[q[:, 0] >= 2016]) for q in (margem(A[:, rg.permutation(NY)]) for _ in range(40))]; poe('margem', '2016-2025, média de 40 sorteios', **{k: np.mean([v[k] for v in o]) for k in o[0]})

# 8
p = np.load(P / 'projecoes.npz'); H81 = 1 / np.arange(1, 82); f3 = lambda v: np.quantile(v, [.5, .1, .9]); fo = freq(ax[V])
for a, b in ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2016, 2025), (2031, 2040), (2041, 2050)):
    s = slice(a - 1970, b - 1969); q = {'esperado': 12 * H81[s].sum()}
    if b <= 2025: q['observado'] = 12 * fo[s].sum()
    for c, n in enumerate(('leve', 'medio', 'grave')): v = f3(12 * p['freq'][c][:, s].sum(1)); q.update({n + '_mediana': v[0], n + '_p10': v[1], n + '_p90': v[2]})
    poe('modelos, recordes mensais por município em dez anos', f'{a}-{b}', **q)
q = p['freq'][:, :, 46:56].sum(2) / h10; poe('modelos', '36 simulações em 2016-2025', maior_razao=q.max(), segunda_maior=np.sort(q.ravel())[-2], observado=ob[0]); v, w = f3(p['sigma']), f3(p['dT'])
poe('modelos', 'variabilidade da máxima do mês, C', painel=sg.mean(), mediana=v[0], p10=v[1], p90=v[2]); poe('modelos', 'mudança da máxima do mês de 1970-89 para 2006-25, C', painel=dT.mean(), mediana=w[0], p10=w[1], p90=w[2])


def sem(fora): k = [i for i in range(NY) if 1970 + i not in fora]; j = [n for n, i in enumerate(k) if i >= 46]; return freq(A[:, k])[j].sum() / (1 / np.arange(1, len(k) + 1))[j].sum()


NINO = (1972, 1973, 1982, 1983, 1997, 1998, 2015, 2016, 2023, 2024); poe('El Niño', 'razão observada em 2016-2025', todos_os_anos=ob[0], sem_2015_16_e_2023_24=sem(NINO[-4:]), sem_os_cinco_eventos_mais_fortes=sem(NINO))
pd.DataFrame(LIN, columns=['teste', 'caso', 'medida', 'valor']).to_csv(D / 'testes_de_robustez.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig', float_format='%.4g')
