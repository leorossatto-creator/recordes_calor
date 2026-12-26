"""Monta o painel e as tabelas de dados, menos as de 4_conferencia.py e 7_testes.py.

Uso: python 6_painel.py PASTA PASTA_DO_REPOSITORIO

Lê    PASTA/mensal.npz, recordes.npz, projecoes.npz; painel/ (página e programa) e malha.json
Grava index.html, uf/*.js e as tabelas de dados/"""
import sys, json, base64, gzip, io, pathlib
import numpy as np, pandas as pd
from comum import *

VERSAO = '1.0'
P, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); W = AQUI / 'painel'; D = O / 'dados'
z, r, p = [dict(np.load(P / f'{k}.npz')) for k in ('mensal', 'recordes', 'projecoes')]
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); i1 = lambda a: np.round(a * 20).clip(-127, 127).astype('i1')
am, ax = np.nan_to_num(z['am']), np.where(z['ax'] < -900, 0, z['ax']); iy = np.where(np.arange(NM) == int(np.flatnonzero(COD == FN)[0]), 0, ax.max(2).argmax(1))
dm, dx = [a[:, P2].mean(1) - a[:, P1].mean(1) for a in (am, ax)]; faixa = lambda a: np.quantile(a, [.5, .1, .9], 0); T3 = lambda a: [round(float(v), 3) for v in faixa(a)]


def lugar(k, todo=True):                              # séries de um conjunto de municípios
    q = dict(n=len(k), h=r['h'][k].sum((0, 2)).tolist(), m=r['m'][k].sum((0, 2)).tolist(), f=r['f'][k].sum((0, 2)).tolist(), a=r['a'][k].sum(0).tolist(), y=np.bincount(iy[k], minlength=NY).tolist(),
             am=dm[k].mean(0).round(2).tolist(), ax=[round(float(v), 2) for v in dx[k].mean(0)])
    w = r['h'][k][:, 46:].mean(0); h = H[46:]; q.update(mr=(w.sum(0) / h.sum()).round(3).tolist())           # razão de cada mês do ano em 2016-25
    if len(k) > 400 or not todo:                      # país e regiões: a mesma sem o ano com mais recordes, qual é ele e a parte dele
        j = w.argmax(0); q.update(ms=((w.sum(0) - w.max(0)) / (h.sum() - h[j])).round(3).tolist(), mj=(2016 + j).tolist(), mt=(w.max(0) / w.sum(0)).round(3).tolist())
    if todo: q.update(b=r['b'][k].sum(0).tolist(), cm=b64(i1(am[k].mean(0) - am[k][:, P1].mean((0, 1)))), cx=b64(i1(ax[k].mean(0) - ax[k][:, P1].mean((0, 1)))), ph=b64(np.round(r['h'][k].mean(0) * 200).astype('u1')),
                      pm=b64(np.round(r['m'][k].mean(0) * 200).astype('u1')), tm=am[k][:, P1].mean((0, 1)).round(2).tolist(), tx=[round(float(v), 2) for v in ax[k][:, P1].mean((0, 1))])
    return q


BB = np.zeros((NM, 4), '<u2')
from projecao import contorno
for k, t in enumerate(M['pn']):
    if t: q = np.vstack(contorno(t)); BB[k] = [*q.min(0), *q.max(0)]
G = {'BR': V, **{u['s']: np.setdiff1d(np.arange(u['a'], u['b']), np.flatnonzero(COD == FN)) for u in M['ufs']}}
A = {k: lugar(v) for k, v in G.items()}
A.update({'R_' + g: lugar(np.intersect1d(np.flatnonzero(REG == g), V), False) for g in ('N', 'NE', 'CO', 'SE', 'S')})      # prefixo: SE é Sergipe e Sudeste
raz = lambda k, f: float(razao(np.array(A['BR'][k]) / len(V) / f, 2016, 2025))
novo = p['novo'][:, :, V].mean(2); aq = np.nanmean(p['aq'][:, :, V], (2, 3))
J = dict(v=VERSAO, nome=NOME, cod=M['cod'], pop=M['pop'], H=M['H'], pn=M['pn'], bb=b64(BB), sd=int(np.flatnonzero(COD == FN)[0]), ufs=M['ufs'],
         rh=b64(r['h'][:, 46:].sum(1).T.astype('u1')), dm=b64(i1(dm.T)), dx=b64(i1(dx.T)), va=b64(np.round(z['vr'].clip(0) * 10).astype('<u2')), da=b64(z['di'].astype('<u2')), ag=A,
         pj=dict(nov_mun=b64(p['novo'].sum(1).astype('u1')), ob=r['nulo_h'][:, 0].round(3).tolist(), nul=r['nulo_h'][:, 1:3].round(2).tolist(), his=[T3(p['h'][1, :, j]) for j in range(5)],
                 fut=[[T3(p['h'][c, :, j]) for j in (5, 6)] for c in range(3)], nov=[T3(novo[c]) for c in range(3)], aq=[T3(aq[c]) for c in range(3)]))

# página
t = lambda n: (W / n).read_text(encoding='utf-8')
h = t('modelo.html').replace('<!--PROJ-->', t('proj.html')).replace('<!--LIMPROJ-->', t('limproj.html')).replace('<section id="sproj" hidden>', '<section id="sproj">')
h = h.replace('/*FONTES*/', t('fontes.css')).replace('/*DADOS*/', json.dumps(J, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('/*CODIGO*/', t('codigo.js').replace('/*PROJCOD*/', t('proj.js')))
(O / 'index.html').write_text(h, encoding='utf-8'); (O / 'uf').mkdir(exist_ok=True)
for u in M['ufs']:                                    # séries mensais de cada município: média do mês e desvio, em 0,1 °C, e os recordes em bits
    k = np.arange(u['a'], u['b']); bm, bx = [np.round(a[k].mean(1) * 10) for a in (am, ax)]; em, ex = np.round(am[k] * 10 - bm[:, None]), np.round(ax[k] * 10 - bx[:, None]); assert max(abs(em).max(), abs(ex).max()) < 128
    q = dict(u=u['s'], bm=b64(bm.astype('<i2')), bx=b64(bx.astype('<i2')), em=b64(em.astype('i1')), ex=b64(ex.astype('i1')), **{'k' + c: b64(np.packbits(r[c][k].reshape(len(k), -1), 1)) for c in 'hmf'})
    (O / 'uf' / f"{u['s']}.js").write_text('RC_UF(' + json.dumps(q, separators=(',', ':')) + ');')

# tabelas
def grava(d, n, casas=None):
    s = d.to_csv(sep=';', decimal=',', index=False, float_format=casas)
    if n.endswith('.gz'): (D / n).write_bytes(gzip.compress(('\ufeff' + s).encode('utf-8'), 9, mtime=0))
    else: (D / n).write_text(s, encoding='utf-8-sig')
    print(n, len(d), 'linhas', round((D / n).stat().st_size / 1e6, 2), 'MB')


D.mkdir(exist_ok=True); ide = dict(cod_ibge=COD[V], municipio=[NOME[k] for k in V], uf=UF[V]); data = np.datetime64('1970-01-01') + z['di'].astype(int)
grava(pd.DataFrame({**ide, 'populacao_2022': POP[V], 'recorde_absoluto_C': [f'{v:.1f}'.replace('.', ',') for v in z['vr'][V]], 'data_recorde_absoluto': data[V].astype(str), 'recordes_mensais_calor_2016_2025': r['h'][V][:, 46:].sum((1, 2)),
      'recordes_media_maximas_2016_2025': r['m'][V][:, 46:].sum((1, 2)), 'recordes_mensais_frio_2016_2025': r['f'][V][:, 46:].sum((1, 2)), 'media_maximas_1970_1989_C': am[V][:, P1].mean((1, 2)), 'media_maximas_2006_2025_C': am[V][:, P2].mean((1, 2)),
      'mudanca_media_maximas_C': dm[V].mean(1), 'mudanca_maxima_do_mes_C': dx[V].mean(1), **{f'modelos_novo_recorde_ate_2050_{n}': p['novo'][c][:, V].sum(0) for c, n in enumerate(('leve', 'medio', 'grave'))}}), 'municipios.csv', '%.2f')
nomes = {'BR': 'Brasil', 'R_N': 'Norte', 'R_NE': 'Nordeste', 'R_CO': 'Centro-Oeste', 'R_SE': 'Sudeste', 'R_S': 'Sul', **{u['s']: u['n'] for u in M['ufs']}}; L = []; Lm = []
for k, n in nomes.items():
    q = A[k]; fr = [(c, q[c]) for c in 'hmfa'] + ([('b', q['b'])] if 'b' in q else [])
    for c, v in fr:
        f = 12 if c in 'hmf' else 1; L += [(n, dict(h='maxima do mes', m='media das maximas do mes', f='menor minima do mes', a='dia mais quente', b='dia mais frio')[c], 'frio' if c in 'fb' else 'calor', int(a), int(v[a - Y0]), round(q['n'] * f * H[a - Y0], 1)) for a in ANOS]
    Lm += [(n, m + 1, q['am'][m], q['ax'][m]) for m in range(12)]
d = pd.DataFrame(L, columns=['lugar', 'medida', 'tipo', 'ano', 'recordes', 'esperado_clima_estavel']); d['razao'] = d.recordes / d.esperado_clima_estavel; grava(d, 'recordes_por_ano.csv', '%.2f')
grava(pd.DataFrame(Lm, columns=['lugar', 'mes', 'mudanca_media_maximas_C', 'mudanca_maxima_do_mes_C']), 'aquecimento_por_mes.csv', '%.2f')
JAN = ('1980-1989', '1990-1999', '2000-2009', '2010-2019', '2016-2025', '2031-2040', '2041-2050'); NC = ('SSP1-2.6', 'SSP2-4.5', 'SSP5-8.5')
grava(pd.DataFrame([(NC[c], m, j, p['h'][c, i, k], p['m'][c, i, k], p['a'][c, i, k]) for c in range(3) for i, m in enumerate(MODELOS) for k, j in enumerate(JAN)], columns=['cenario', 'modelo', 'periodo', 'razao_maxima_do_mes', 'razao_media_das_maximas', 'razao_recorde_absoluto']), 'razao_por_modelo.csv', '%.3f')
grava(pd.DataFrame([(NC[c], m, 100 * novo[c, i], aq[c, i]) for c in range(3) for i, m in enumerate(MODELOS)], columns=['cenario', 'modelo', 'municipios_com_novo_recorde_absoluto_2026_2050_pct', 'mudanca_media_maximas_2006_2025_a_2031_2050_C']), 'projecoes_por_modelo.csv', '%.2f')
cm = [f'{a}-{m:02d}' for a in ANOS for m in range(1, 13)]
for a, n in ((am, 'media_das_maximas_por_mes.csv.gz'), (ax, 'maxima_absoluta_por_mes.csv.gz')): grava(pd.concat([pd.DataFrame(ide), pd.DataFrame(a[V].reshape(len(V), -1), columns=cm)], axis=1), n, '%.1f')
B = A['BR']; print('razão 2016-25: máxima %.2f, média %.2f, frio %.2f, absoluto %.2f' % (raz('h', 12), raz('m', 12), raz('f', 12), raz('a', 1)), '| dia mais quente em 2016-25: %.1f%%' % (100 * sum(B['y'][46:]) / len(V)), '| 2020 e 2023:', B['y'][50], B['y'][53])
