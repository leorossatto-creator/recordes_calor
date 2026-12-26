"""Testes de robustez.

Uso: python 7_testes.py PASTA PASTA_DADOS

Lê    as saídas dos programas 2 a 5 e PASTA/nex
Grava PASTA_DADOS/testes_de_robustez.csv, uma linha por número: teste, caso, medida, valor

1 bases       os 64% e as razões no ERA5-Land sem ajuste, sem o último dia de nenhum mês, no BR-DWGD e nas estações
2 blocos      a faixa do acaso com os anos embaralhados em blocos de 1, 2, 3 e 5, em ordem circular
3 pesos       cada município com o mesmo peso, pela população e pela área
4 quando/onde o painel e as estações nos mesmos dias: por ano, por mês, por estação e por região
5 explicação  quanto da diferença entre municípios vem do aquecimento e do aquecimento dividido pela variabilidade
6 meses       a parte dos recordes de cada mês que vem de um só ano
7 margem      por quanto o recorde anterior foi superado, com 2.000 sorteios para comparar
8 modelos     contagem, anos de El Niño forte e a retirada dos anos com mais recordes em cada série
9 áreas       o resultado nacional sem o Amazonas, sem cada região e sem a Amazônia Legal
10 escala     a concordância com as estações em uma cidade, no estado, na região e no país, e a das estações entre si
11 variação   quanto a máxima do mês varia de um ano para outro nas estações, nas bases e nos modelos, e o que isso muda nos recordes
12 setembro   os recordes de cada mês do ano contra o acaso, com a correção por escolher o maior dos 12 meses"""
import sys, pathlib
import numpy as np, pandas as pd, shapely
from functools import reduce
from numba import njit, prange
from scipy import stats
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from shapely.geometry import Polygon
from comum import *
from projecao import contorno, para_mapa, ESCALA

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


def sorteios(rg, L, K=2000):                          # K ordens dos anos, em blocos de L
    S = np.empty((K, NY), int)
    for i in range(K): s = np.roll(np.arange(NY), rg.integers(NY)); b = [s[j:j + L] for j in range(0, NY, L)]; rg.shuffle(b); S[i] = np.concatenate(b)
    return S


valor_p = lambda sorteado, visto: (1 + (sorteado >= visto).sum()) / (1 + len(sorteado))
for L in (1, 2, 3, 5):
    S = sorteios(rg, L)
    q = razao(sorteia(serie, S)[0], 2016, 2025); u = sorteia(absol, S)[1]
    poe('blocos', f'{L} ano(s)', razao_mensal_p2_5=np.quantile(q, .025), razao_mensal_p97_5=np.quantile(q, .975), razao_mensal_maior=q.max(), sorteios_iguais_ou_maiores=(q >= ob[0]).sum(), valor_p=valor_p(q, ob[0]), ultima_decada_p2_5_pct=100 * np.quantile(u, .025), ultima_decada_p97_5_pct=100 * np.quantile(u, .975), ultima_decada_sorteios_iguais_ou_maiores=(u >= ob[1]).sum())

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
poe('quando', 'ano a ano, 1980-2024', correlacao=cor(*anual)); poe('quando', 'entre os 12 meses do ano, 2015-2024', correlacao=cor(t(Re, 0), t(Rp, 0)))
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


@njit(parallel=True)
def margens(A, S, ini):                               # margens dos recordes em cada sorteio, em centésimos de °C
    K = len(S); h = np.zeros((K, 2000), np.int64)
    for p in prange(K):
        for i in range(len(A)):
            m = A[i, S[p, 0]]
            for y in range(1, A.shape[1]):
                v = A[i, S[p, y]]
                if v > m:
                    if y >= ini: h[p, min(int((v - m) * 100), 1999)] += 1
                    m = v
    return h


F = margem(A)
for a, b in ((1980, 1989), (1990, 1999), (2000, 2009), (2010, 2015), (2016, 2025)):
    q = F[(F[:, 0] >= a) & (F[:, 0] <= b)]; poe('margem', f'{a}-{b}', recordes=len(q), mediana_C=np.median(q[:, 1]), acima_de_1C_pct=100 * (q[:, 1] > 1).mean(), acima_de_2C_pct=100 * (q[:, 1] > 2).mean(), idade_mediana_anos=np.median(q[:, 2]))
o = np.median(q[:, 1]); rg = np.random.default_rng(20261227)
for L in (1, 5):
    c = margens(serie, sorteios(rg, L), 46).cumsum(1); m = (c >= c[:, -1:] / 2).argmax(1) / 100 + .005
    poe('margem', f'2016-2025, 2.000 sorteios em blocos de {L} ano(s)', mediana_C=np.median(m), p2_5_C=np.quantile(m, .025), p97_5_C=np.quantile(m, .975), valor_p=valor_p(m, o))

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


def sem_maiores(f, k): w = f[46:56]; j = np.argsort(w / H[46:])[::-1][k:]; return w[j].sum() / H[46:][j].sum()


for k in range(5): q = np.array([[sem_maiores(p['freq'][c, i], k) for i in range(12)] for c in range(3)]); v = f3(q[1]); poe('modelos', f'2016-2025 sem os {k} anos com mais recordes de cada série', observado=sem_maiores(fo, k), mediana=v[0], p10=v[1], p90=v[2], maior_das_36=q.max())
dois = lambda f: 100 * np.sort(f[46:56])[-2:].sum() / f[46:56].sum(); poe('modelos', 'parte dos recordes de 2016-2025 nos dois anos com mais recordes, pct', observado=dois(fo), mediana=np.median([dois(p['freq'][1, i]) for i in range(12)]))

# 9
cx = [np.vstack(contorno(p)) if p else np.full((1, 2), np.nan) for p in M['pn']]; gx, gy = para_mapa(np.full(200, -44.), np.linspace(-12, 0, 200)); lim = np.interp([c[:, 1].mean() for c in cx], gy[::-1], gx[::-1])
AML = (REG == 'N') | (UF == 'MT') | ((UF == 'MA') & (np.array([c[:, 0].min() for c in cx]) < lim - 3)); AREA = np.array([area(p) for p in M['pn']]); todos = np.isin(np.arange(NM), V)
for n, k in [('país inteiro', todos), ('sem o Amazonas', UF != 'AM'), ('sem a Amazônia Legal', ~AML)] + [(f'sem a região {g}', REG != g) for g in ('N', 'NE', 'CO', 'SE', 'S')] + [('só a Amazônia Legal', AML)]:
    k = k & todos; t_ = {}
    for nome, w in (('municipio', np.ones(NM)), ('populacao', POP * 1.), ('area', AREA)): w = w[k] / w[k].sum(); t_.update({'razao_peso_' + nome: (w * c10[k]).sum() / 12 / h10, 'dia_mais_quente_pct_peso_' + nome: 100 * (w * hoje[k]).sum()})
    poe('áreas', n, n=k.sum(), **t_, razao_setembro=r['h'][k][:, 46:, 8].mean(0).sum() / h10)

# 10
def recordes(x, a, b):                                # recordes e esperados, [estação, ano, mês], com as falhas da estação
    n = np.zeros((ne, 12)); m = np.full((ne, 12), -1e9); R = np.zeros((ne, b - a + 1, 12)); X_ = R.copy()
    for y in range(x.shape[1]):
        v = np.nan_to_num(x[:, y], nan=-1e9); k = np.isfinite(x[:, y]); n += k
        if a <= 1970 + y <= b: R[:, 1970 + y - a] = k & (v > m); X_[:, 1970 + y - a] = np.where(k, 1 / np.maximum(n, 1), 0)
        m = np.where(k, np.maximum(m, v), m)
    return R, X_


def corn(a, b): k = np.isfinite(a) & np.isfinite(b); return cor(a[k], b[k]) if k.sum() >= 20 and a[k].std() > 0 and b[k].std() > 0 else np.nan


np.seterr(invalid='ignore', divide='ignore'); (RE, EE), (RP, _) = recordes(mx[0], 1980, 2024), recordes(mx[1], 1980, 2024); D10 = slice(35, 45)
aa = lambda R, k: np.where(EE[k].sum((0, 2)) > 0, R[k].sum((0, 2)) / EE[k].sum((0, 2)), np.nan); tempo = lambda k: corn(aa(RE, k), aa(RP, k))
sE, sP, sX = [R[:, D10].sum((1, 2)) for R in (RE, RP, EE)]; rE, rP = sE / sX, sP / sX; m_ = lambda R: (R.sum(0) / EE.sum(0))
poe('escala', 'meses seguidos', correlacao_120_meses_2015_2024=cor(m_(RE)[D10].ravel(), m_(RP)[D10].ravel()), correlacao_540_meses_1980_2024=cor(m_(RE).ravel(), m_(RP).ravel()))


def entre(a, b, K=4000):                              # correlação entre lugares, intervalo de 95% (Fisher) e valor-p por permutação
    g = np.random.default_rng(3); c = cor(a, b); e = 1.96 / np.sqrt(len(a) - 3); return dict(correlacao_entre_lugares=c, p2_5=np.tanh(np.arctanh(c) - e), p97_5=np.tanh(np.arctanh(c) + e), valor_p=(1 + sum(abs(cor(a, b[g.permutation(len(b))])) >= abs(c) for _ in range(K))) / (K + 1))


poe('escala', 'uma cidade', n=ne, correlacao_no_tempo_mediana=np.nanmedian([tempo([i]) for i in range(ne)]), **entre(rE, rP), diferenca_mediana_da_razao_pct=100 * np.median(abs(rP / rE - 1)[rE > 0]))
for nome, g in (('estado com três estações ou mais', uf), ('região', reg)):
    G = [np.flatnonzero(g == q) for q in np.unique(g) if (g == q).sum() >= 3]; a, b = [np.array([v[k].sum() / sX[k].sum() for k in G]) for v in (sE, sP)]
    poe('escala', nome, n=len(G), correlacao_no_tempo_mediana=np.median([tempo(k) for k in G]), **entre(a, b), diferenca_mediana_da_razao_pct=100 * np.median(abs(b / a - 1)))
poe('escala', 'país', n=1, correlacao_no_tempo_mediana=tempo(np.arange(ne)), diferenca_mediana_da_razao_pct=100 * abs(sP.sum() / sE.sum() - 1))
C = pd.read_csv(D / 'conferencia_estacoes.csv', sep=';', decimal=',', encoding='utf-8-sig'); lo, la = np.radians(C.longitude.values), np.radians(C.latitude.values)
km = 2 * 6371 * np.arcsin(np.sqrt(np.sin((la[:, None] - la) / 2) ** 2 + np.cos(la[:, None]) * np.cos(la) * np.sin((lo[:, None] - lo) / 2) ** 2)); perto = km.argsort(1)
for k in (1, 2, 3, 5, 8, 12, 20, 30, 50):
    g = perto[:, :k]; a, b = sE[g].sum(1) / sX[g].sum(1), sP[g].sum(1) / sX[g].sum(1); poe('escala', f'{k} estação(ões) mais próxima(s)', raio_mediano_km=np.median(km[np.arange(ne), perto[:, k - 1]]), correlacao_no_tempo_mediana=np.nanmedian([tempo(q) for q in g]), diferenca_mediana_da_razao_pct=100 * np.median(abs(b / a - 1)[a > 0]))
rg = np.random.default_rng(20261229); bloco = fcluster(linkage(squareform(km, checks=False), 'average'), 500, 'distance')      # grupos de estações a cerca de 500 km


def par(x, p, w):                                     # correlação entre os dois lados de cada par, com pesos
    a, b, w = np.r_[x[p[:, 0]], x[p[:, 1]]], np.r_[x[p[:, 1]], x[p[:, 0]]], np.r_[w, w]; m = (w * a).sum() / w.sum(); return (w * (a - m) * (b - m)).sum() / (w * (a - m) ** 2).sum()


def reamostra(x, p, grupo, K=4000):                   # sorteia estações ou blocos com reposição; o par entra com o produto das vezes em que os dois lados saíram
    st = np.unique(p); u = np.unique(grupo[st]); o = []
    for _ in range(K):
        c = np.bincount(rg.integers(0, len(u), len(u)), minlength=len(u)); w = 1. * c[np.searchsorted(u, grupo[p[:, 0]])] * c[np.searchsorted(u, grupo[p[:, 1]])]
        if (w > 0).sum() >= 5: o.append(par(x, p, w))
    return np.nanquantile(o, [.025, .975])


for q in (100, 150, 250):
    pr = np.array([(i, j) for i in range(ne) for j in range(i) if km[i, j] <= q]); um = np.ones(len(pr)); a, b = reamostra(rE, pr, np.arange(ne)), reamostra(rE, pr, bloco)
    poe('escala', f'estações a até {q} km uma da outra', pares=len(pr), estacoes=len(np.unique(pr)), correlacao_estacao_estacao=par(rE, pr, um), p2_5_por_estacao=a[0], p97_5_por_estacao=a[1], p2_5_por_bloco=b[0], p97_5_por_bloco=b[1], correlacao_painel_painel=par(rP, pr, um))
mt = np.zeros((1, 10, 12)); mt[..., ::2] = 1; hv = lambda R, k: (R[:, D10] * k).sum((1, 2)) / (EE[:, D10] * k).sum((1, 2)); sb = lambda R: (lambda c: 2 * c / (1 + c))(cor(hv(R, mt), hv(R, 1 - mt)))
poe('escala', 'repetição da contagem entre meses pares e ímpares', estacao=sb(RE), painel=sb(RP))


def snht(v):                                          # maior estatística do SNHT, sem os cinco anos de cada ponta; v [..., ano]
    n = v.shape[-1]; c = ((v - v.mean(-1, keepdims=True)) / v.std(-1, ddof=1, keepdims=True)).cumsum(-1); i = np.arange(5, n - 4); T = c[..., i - 1] ** 2 / i + (c[..., -1:] - c[..., i - 1]) ** 2 / (n - i); return T.max(-1), T.argmax(-1) + 5


def memoria(v): j = int(snht(v)[1]); e = np.r_[v[:j] - v[:j].mean(), v[j:] - v[j:].mean()]; return cor(e[:-1], e[1:])      # autocorrelação de um ano, sem o degrau


def limite(n, f, K=8000):                             # limite de 5% do SNHT para n anos com autocorrelação f, por simulação
    u = rg.standard_normal((K, n)); x = u.copy(); x[:, 0] /= np.sqrt(1 - f * f)
    for i in range(1, n): x[:, i] += f * x[:, i - 1]
    return np.quantile(snht(x)[0], .95)


mm = np.full((ne, 55, 12), np.nan)
for y in range(55):
    for m in range(12): d = np.flatnonzero((ano == 1970 + y) & (mes == m)); k = np.isfinite(E[:, d]); g = k.sum(1) >= 20; mm[g, y, m] = (np.where(k, E[:, d], 0).sum(1) / np.maximum(k.sum(1), 1))[g]
an = mm - np.nanmean(mm, 1, keepdims=True); cheio = np.isfinite(an).sum(2) >= 6; an = np.where(cheio, np.nansum(an, 2) / np.maximum(np.isfinite(an).sum(2), 1), np.nan)
rf = np.array([[np.nanmean(an[perto[i, 1:4], y]) if np.isfinite(an[perto[i, 1:4], y]).any() else np.nan for y in range(55)] for i in range(ne)]); df = [(lambda d: d[np.isfinite(d)])(an[i] - rf[i]) for i in range(ne)]; T0 = np.array([snht(d)[0] for d in df]); od = T0.argsort(); aE, aP = C.mudanca_estacao_C.values, C.mudanca_painel_C.values
poe('escala', 'quebras nas séries das estações, contra as três vizinhas (SNHT)', acima_de_8_5=(T0 > 8.5).sum(), acima_do_limite_com_a_memoria_de_cada_serie=sum(t_ > limite(len(d), np.clip(memoria(d), 0, .9)) for t_, d in zip(T0, df)), autocorrelacao_mediana=np.median([memoria(d) for d in df]), n=ne)
md = lambda x: np.nanmean(np.nanmean(x[:, 36:55], 1) - np.nanmean(x[:, :20], 1), 1); xE, xP = md(mx[0]), md(mx[1])
for n, k in (('todas as estações', od), ('terço mais homogêneo', od[:36]), ('terço do meio', od[36:72]), ('terço menos homogêneo', od[72:])): 
    for q, a, b in (('mudança da média das máximas', aE, aP), ('mudança da máxima do mês', xE, xP), ('recordes de 2015-2024', rE, rP)): poe('escala', f'{n}, {q}', n=len(k), **entre(a[k], b[k]))
poe('onde', 'ano do dia mais quente, no acaso', igual_pct=100 * np.mean([(ye == rg.permutation(yp)).mean() for _ in range(4000)]))

# 11
def desvio(x):                                        # em torno da tendência linear, com falhas, [estação, mês]
    k = np.isfinite(x); n = k.sum(1); u = np.where(k, np.arange(x.shape[1])[None, :, None] * 1., np.nan); u = u - np.nanmean(u, 1, keepdims=True); e = x - np.nanmean(x, 1, keepdims=True)
    e = e - (np.nansum(u * e, 1) / np.nansum(u ** 2, 1))[:, None] * u; return np.sqrt(np.nansum(e ** 2, 1) / (n - 2))


def maximas(*A, ny=55):
    o = np.full((len(A), ne, ny, 12), np.nan)
    for y in range(ny):
        for m in range(12):
            d = np.flatnonzero((ano == 1970 + y) & (mes == m)); k = np.logical_and.reduce([np.isfinite(a[:, d]) for a in A]); g = k.sum(1) >= 20
            for q, a in enumerate(A): o[q, g, y, m] = np.where(k, a[:, d], -1e9).max(1)[g]
    return o


XM = np.stack([np.stack([ano_modelo(P, m, 'historical' if y < 2015 else 'ssp245', y)[0] for y in range(1970, 2026)], 1) / np.float32(100) for m in MODELOS]); s_ = {}
orig = np.load(P / 'TO.npy', mmap_mode='r')[mun].astype('f4'); br = np.full(E.shape, np.nan, 'f4'); q = np.load(P / 'BR.npy', mmap_mode='r')[mun]; br[:, :q.shape[1]] = q
q = maximas(E, X, orig); s_.update(estacoes=desvio(q[0]).mean(), painel=desvio(q[1]).mean(), era5_land_sem_ajuste=desvio(q[2]).mean()); v = np.array([(desvio(y).mean(), (lambda R: R[0].sum() / R[1].sum())(recordes(y, 2015, 2024))) for y in (np.where(np.isfinite(q[0]), x[mun][:, :55], np.nan) for x in XM)])
poe('variação', 'desvio nas 108 cidades, 1970-2024, C', **s_, modelos_mediana=np.median(v[:, 0]), modelos_menor=v[:, 0].min(), modelos_maior=v[:, 0].max())
poe('variação', 'razão dos recordes nas 108 cidades, 2015-2024', estacoes=sE.sum() / sX.sum(), painel=sP.sum() / sX.sum(), modelos_mediana=np.median(v[:, 1]), modelos_menor=v[:, 1].min(), modelos_maior=v[:, 1].max())


def ajuste(x, g):                                     # curva de aquecimento com falhas, [estação, ano, mês]
    f = np.full(x.shape, np.nan); T = np.vander((np.arange(x.shape[1]) - 27) / 55, g + 1)
    for i in range(len(x)):
        for m in range(12): k = np.isfinite(x[i, :, m]); f[i, :, m] = T @ np.linalg.lstsq(T[k], x[i, k, m], rcond=None)[0]
    return f, x - f


dv = lambda e: np.nanstd(e, 1, keepdims=True); rz10 = lambda x: (lambda R: R[0].sum() / R[1].sum())(recordes(x, 2015, 2024))
for g in (1, 2, 3):
    de, dp = dv(ajuste(mx[0], g)[1]), dv(ajuste(mx[1], g)[1]); w = []
    for x in XM: y = np.where(np.isfinite(mx[0]), x[mun][:, :55], np.nan); f, e = ajuste(y, g); w.append([rz10(y), rz10(f + e * de / dv(e)), rz10(f + e * dp / dv(e))])
    poe('variação', f'razão de 2015-2024 nas 108 cidades, curva de grau {g}', estacoes=rz10(mx[0]), painel=rz10(mx[1]), **{n + c: v for j, n in enumerate(('modelos', 'com_a_variabilidade_das_estacoes', 'com_a_variabilidade_do_painel')) for c, v in zip(('_mediana', '_p10', '_p90'), f3(np.array(w)[:, j]))})
q = maximas(E, X, br, ny=54); poe('variação', 'desvio nas 108 cidades, 1970-2023, C', **{n: desvio(y).mean() for n, y in zip(('estacoes', 'painel', 'br_dwgd'), q)})


def curva(x, g): Q, _ = np.linalg.qr(np.vander((np.arange(NY) - NY / 2) / NY, g + 1)); f = np.einsum('yk,ikm->iym', Q, np.einsum('yk,iym->ikm', Q, x)); return f, x - f


for g in (1, 2, 3):                                   # troca, em cada modelo, a variabilidade, a trajetória do aquecimento ou as duas pelas do painel
    fo, eo = curva(A, g); so = eo.std(1, keepdims=True); w = []
    for x in XM: f, e = curva(x[V].astype('f8'), g); e2 = e * so / e.std(1, keepdims=True); w.append([rz(y, 2016, 2025) for y in (f + e, f + e2, fo + e, fo + e2)] + [rz(fo + eo * e.std(1, keepdims=True) / so, 2016, 2025)])
    w = np.array(w); poe('variação', f'razão de 2016-2025 no cenário médio, curva de grau {g}', observada=ob[0], **{n + c: v for j, n in enumerate(('modelos', 'com_a_variabilidade_do_painel', 'com_a_trajetoria_do_painel', 'com_as_duas', 'painel_com_a_variabilidade_dos_modelos')) for c, v in zip(('_mediana', '_p10', '_p90'), f3(w[:, j]))})

# 12
@njit(parallel=True)
def por_mes(A, S):                                    # A [mês, município, ano]
    K = len(S); o = np.zeros((K, 12))
    for p in prange(K):
        for q in range(12):
            for i in range(A.shape[1]):
                m = -1e9
                for y in range(A.shape[2]):
                    v = A[q, i, S[p, y]]
                    if v > m:
                        m = v
                        if y >= A.shape[2] - 10: o[p, q] += 1
    return o / A.shape[1]


A12 = np.ascontiguousarray(np.moveaxis(ax[V], 2, 0).astype('f4')); o12 = pa.sum(0) / h10; rg = np.random.default_rng(20261228)
for L in (1, 5):
    q = por_mes(A12, sorteios(rg, L)) / h10; mxm = q.max(1)
    for m in range(12): poe('setembro', f'{MES[m]}, sorteio em blocos de {L} ano(s)', razao=o12[m], p97_5=np.quantile(q[:, m], .975), valor_p=valor_p(q[:, m], o12[m]), valor_p_do_maior_dos_12_meses=valor_p(mxm, o12[m]))
poe('setembro', 'razão em cada ano', **{f'ano_{2016 + j}': pa[j, 8] / H[46 + j] for j in range(10)}); w = RE[:, D10, 8].sum(0); x = EE[:, D10, 8].sum(0); j = w.argmax(); poe('setembro', 'nas estações, 2015-2024', razao=w.sum() / x.sum(), ano_com_mais_recordes=2015 + j, razao_sem_esse_ano=(w.sum() - w[j]) / (x.sum() - x[j]))
for g in ('N', 'NE', 'CO', 'SE', 'S'): w = r['h'][V[REG[V] == g]][:, 46:, 8].mean(0); j = w.argmax(); poe('setembro', 'região ' + g, **{f'ano_{2016 + n}': w[n] / H[46 + n] for n in range(10)}, razao=w.sum() / h10, ano_com_mais_recordes=2016 + j, razao_sem_esse_ano=(w.sum() - w[j]) / (h10 - H[46 + j]))
pd.DataFrame(LIN, columns=['teste', 'caso', 'medida', 'valor']).to_csv(D / 'testes_de_robustez.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig', float_format='%.4g')
