"""Confere os recordes e o aquecimento com as estações do INMET e com o BR-DWGD.

Uso: python 4_conferencia.py PASTA PASTA_DADOS

Lê    PASTA/base/CONV_DATABASE.gpkg (estações convencionais, de CONV_DATABASE.zip), TA.npy, TN.npy, BR.npy
Grava PASTA_DADOS/conferencia_estacoes.csv, uma linha por estação, PASTA/conferencia.json, com os totais, e PASTA/estacoes.npz,
      as máximas diárias da estação (e) e do painel (p) nos mesmos dias, com o município (mun), para 7_testes.py

Entram as estações com 40 anos ou mais, desde 1970, com dados em mais de 70% dos dias. Estação e painel são comparados nos
mesmos dias. Um mês vale com 20 dias ou mais, e o recorde é contado contra os anos anteriores em que o mês é válido."""
import sys, json, sqlite3, pathlib, zipfile
import numpy as np, pandas as pd, shapely
from shapely.geometry import Polygon
from functools import reduce
from comum import *
from projecao import contorno, para_mapa

P, D = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); g = P / 'base' / 'CONV_DATABASE.gpkg'
if not g.exists(): zipfile.ZipFile(P / 'base' / 'CONV_DATABASE.zip').extract('CONV_DATABASE.gpkg', P / 'base')
con = sqlite3.connect(g); st = pd.read_sql('select id_station, cd_station, name, x, y, state_alias uf from stations', con); s = pd.read_sql("select id_station, datetime, tas_max, tas_min from series where datetime >= '1970-01-01'", con)
TA, TN, BR = [np.load(P / f'{k}.npy', mmap_mode='r') for k in ('TA', 'TN', 'BR')]; nd = TA.shape[1]
dia = np.datetime64('1970-01-01') + np.arange(nd); ano = dia.astype('datetime64[Y]').astype(int) + 1970; mes = dia.astype('datetime64[M]').astype(int) % 12
j = (pd.to_datetime(s.datetime).to_numpy().astype('datetime64[D]') - dia[0]).astype(int); ok = (j >= 0) & (j < nd); i = s.id_station.map({v: k for k, v in enumerate(st.id_station)}).to_numpy()
EX, EN = [np.full((len(st), nd), np.nan, 'f4') for _ in range(2)]
for E, c in ((EX, 'tas_max'), (EN, 'tas_min')): v = s[c].to_numpy('f8'); E[i[ok], j[ok]] = np.where(v[ok] <= -900, np.nan, v[ok] / 10)

poly = [reduce(lambda a, b: a.symmetric_difference(b), [shapely.make_valid(Polygon(r)) for r in p if len(r) >= 4]) if any(len(r) >= 4 for r in p) else None for p in map(contorno, M['pn'])]
px, py = para_mapa(st.x.to_numpy(), st.y.to_numpy()); mun = np.full(len(st), -1)
for k, q in enumerate(poly):
    if q is not None and COD[k] != FN: mun[shapely.contains_xy(q, px, py)] = k
for e in np.flatnonzero(mun < 0): mun[e] = int(np.argmin([q.distance(shapely.Point(px[e], py[e])) if q is not None and COD[k] != FN else 1e9 for k, q in enumerate(poly)]))
PX, PN = np.asarray(TA[mun]), np.asarray(TN[mun]); PB = np.full(PX.shape, np.nan, 'f4'); PB[:, :BR.shape[1]] = BR[mun]
anos = np.array([sum(np.isfinite(EX[e, ano == y]).mean() > .7 for y in range(1970, 2025)) for e in range(len(st))]); L = np.flatnonzero(anos >= 40)
DM = {(y, m): np.flatnonzero((ano == y) & (mes == m)) for y in range(1970, 2025) for m in range(12)}


def conta(E, X, sinal, a, b):                          # recordes na estação, no painel e esperados, de a até b
    o = np.zeros((len(L), 3))
    for q, e in enumerate(L):
        for m in range(12):
            r = [-1e9, -1e9]; n = 0
            for y in range(1970, 2025):
                d = DM[y, m]; k = np.isfinite(E[e, d]) & np.isfinite(X[e, d])
                if k.sum() < 20: continue
                n += 1; v = [(E[e, d][k] * sinal).max(), (X[e, d][k] * sinal).max()]
                if a <= y <= b: o[q] += [v[0] > r[0], v[1] > r[1], 1 / n]
                r = [max(r[0], v[0]), max(r[1], v[1])]
    return o


def mudanca(E, X, fim=2024):                          # 1970-89 -> 2006-fim, [estação, mês, (estação, painel)]
    o = np.full((len(L), 12, 2), np.nan)
    for q, e in enumerate(L):
        for m in range(12):
            t = []
            for a, b in ((1970, 1989), (2006, fim)):
                k = (ano >= a) & (ano <= b) & (mes == m) & np.isfinite(E[e]) & np.isfinite(X[e]); t.append([E[e, k].mean(), X[e, k].mean()] if k.sum() > 150 else [np.nan] * 2)
            o[q, m] = np.subtract(t[1], t[0])
    return o


np.savez(P / 'estacoes.npz', e=EX[L], p=np.where(np.isfinite(EX[L]), PX[L], np.nan), mun=mun[L])
hq, fr = conta(EX, PX, 1, 2015, 2024), conta(EN, PN, -1, 2015, 2024); mu, mb = mudanca(EX, PX), mudanca(EX, PB, 2023)
rec = [float((np.nanmax(EX[e]) - np.nanmax(np.where(np.isfinite(EX[e]), PX[e], np.nan)))) for e in L]
nb = 2023; f_ = lambda X: mensal(np.asarray(X), ano[ano <= nb] - 1970, mes[ano <= nb], nb - 1969)
rz = lambda x: float(razao(recorde(x[V]).mean((0, 2)), 2014, 2023)); b2, t2 = f_(BR[:, :(ano <= nb).sum()]), f_(TA[:, :(ano <= nb).sum()])
R = dict(estacoes=len(L), calor_2015_2024=dict(estacao=int(hq[:, 0].sum()), painel=int(hq[:, 1].sum()), esperado=round(hq[:, 2].sum(), 1)), frio_2015_2024=dict(estacao=int(fr[:, 0].sum()), painel=int(fr[:, 1].sum()), esperado=round(fr[:, 2].sum(), 1)),
         mudanca_media_das_maximas=dict(estacao=round(float(np.nanmean(mu[..., 0])), 2), painel=round(float(np.nanmean(mu[..., 1])), 2), br_dwgd_ate_2023=round(float(np.nanmean(mb[..., 1])), 2)),
         mudanca_por_mes=dict(estacao=np.nanmean(mu[..., 0], 0).round(2).tolist(), painel=np.nanmean(mu[..., 1], 0).round(2).tolist()), recorde_estacao_menos_painel_mediana=round(float(np.median(rec)), 2),
         razao_2014_2023=dict(br_dwgd=round(rz(b2[1]), 2), painel=round(rz(t2[1]), 2)))
json.dump(R, open(P / 'conferencia.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))
pd.DataFrame(dict(estacao=st.cd_station[L].values, nome=st.name[L].str.title().values, uf=st.uf[L].values, cod_ibge=COD[mun[L]], municipio=[NOME[k] for k in mun[L]], longitude=st.x[L].values, latitude=st.y[L].values, anos_validos=anos[L],
                  recordes_calor_estacao=hq[:, 0].astype(int), recordes_calor_painel=hq[:, 1].astype(int), esperados_calor=hq[:, 2].round(2), recordes_frio_estacao=fr[:, 0].astype(int), recordes_frio_painel=fr[:, 1].astype(int), esperados_frio=fr[:, 2].round(2),
                  mudanca_estacao_C=np.nanmean(mu[..., 0], 1).round(2), mudanca_painel_C=np.nanmean(mu[..., 1], 1).round(2))).to_csv(D / 'conferencia_estacoes.csv', sep=';', decimal=',', index=False, encoding='utf-8-sig')
