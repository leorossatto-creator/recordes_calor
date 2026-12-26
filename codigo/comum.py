"""Constantes e funções usadas pelos programas 2 a 7."""
import json, pathlib
import numpy as np
from numba import njit, prange

AQUI = pathlib.Path(__file__).parent
Y0, Y1 = 1970, 2025                                   # série observada
ANOS = np.arange(Y0, Y1 + 1); NY = len(ANOS)
H = 1 / np.arange(1, NY + 1)                          # chance de recorde no ano n de uma série sem tendência
P1, P2 = slice(0, 20), slice(36, 56)                  # 1970-89 e 2006-25
FN = 2605459                                          # Fernando de Noronha: fora da grade
# municípios sem linha própria na base (criados depois da malha dela, ou sem célula de terra): código -> município de onde vem a série
ORIGEM = {1504752: 1506807, 4212650: 4209409, 4220000: 4207007, 4314548: 4302105, 5006275: 5000203, 5101837: 5106240,
          2919926: 2929206, 4202453: 4213500}
REGIAO = {**dict.fromkeys(('AC', 'AM', 'AP', 'PA', 'RO', 'RR', 'TO'), 'N'), **dict.fromkeys(('AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'), 'NE'),
          **dict.fromkeys(('DF', 'GO', 'MS', 'MT'), 'CO'), **dict.fromkeys(('ES', 'MG', 'RJ', 'SP'), 'SE'), **dict.fromkeys(('PR', 'RS', 'SC'), 'S')}
MODELOS = ['GFDL-ESM4', 'MPI-ESM1-2-HR', 'MRI-ESM2-0', 'MIROC6', 'ACCESS-ESM1-5', 'CNRM-ESM2-1', 'GISS-E2-1-G', 'CMCC-ESM2', 'NorESM2-LM', 'BCC-CSM2-MR', 'FGOALS-g3', 'ACCESS-CM2']
CENARIOS = ['ssp126', 'ssp245', 'ssp585']

M = json.loads((AQUI / 'malha.json').read_text(encoding='utf-8'))      # código, nome, população, contorno e sede de cada município
COD = np.array(M['cod']); NOME = M['nome']; POP = np.array(M['pop']); NM = len(COD)
UF = np.empty(NM, object)
for u in M['ufs']: UF[u['a']:u['b']] = u['s']
REG = np.array([REGIAO[u] for u in UF]); V = np.flatnonzero(COD != FN)  # os 5.570 municípios do estudo


def recorde(a, sinal=1):
    """a [série, ano, ...]. Verdadeiro onde o valor supera o de todos os anos anteriores; sinal=-1 para recordes de frio."""
    b = a * sinal; m = np.maximum.accumulate(b, 1); r = np.ones(b.shape, bool); r[:, 1:] = b[:, 1:] > m[:, :-1]; return r


def razao(freq, a, b, h=H):
    """Recordes de a até b divididos pelo esperado num clima estável; freq [..., ano] é a parte das séries com recorde."""
    s = slice(a - Y0, b - Y0 + 1); return freq[..., s].sum(-1) / h[s].sum()


def variabilidade(x):
    """Desvio-padrão em torno da tendência linear, [município, mês]; x [município, ano, mês]."""
    n = x.shape[1]; t = np.arange(n) - (n - 1) / 2; b = np.einsum('iym,y->im', x, t) / (t ** 2).sum()
    return (x - x.mean(1, keepdims=True) - b[:, None] * t[None, :, None]).std(1, ddof=2)


def meses(n):
    """Mês de cada dia do ano de um modelo, nos calendários de 360, 365 e 366 dias."""
    return np.repeat(np.arange(12), 30) if n == 360 else (np.datetime64('%d-01-01' % (2001 if n == 365 else 2000)) + np.arange(n)).astype('datetime64[M]').astype(int) % 12


def ano_modelo(P, m, x, y):
    """Maior máxima e média das máximas de cada mês num ano de um modelo, em centésimos de °C, [município, mês]."""
    a = np.load(P / 'nex' / f'{m}_{x}_{y}.npy'); k = meses(len(a)); return np.stack([a[k == q].max(0) for q in range(12)], 1), np.stack([a[k == q].mean(0) for q in range(12)], 1)


@njit(parallel=True)
def mensal(X, ano, mes, ny):
    """Média, máximo e mínimo de cada mês, sem os dias ausentes. X [município, dia]; ano a partir de 0."""
    n = X.shape[0]; S = np.zeros((n, ny, 12)); N = np.zeros((n, ny, 12)); A = np.full((n, ny, 12), -999., np.float32); B = np.full((n, ny, 12), 999., np.float32)
    for i in prange(n):
        for k in range(len(ano)):
            v = X[i, k]
            if np.isnan(v): continue
            y = ano[k]; m = mes[k]; S[i, y, m] += v; N[i, y, m] += 1
            if v > A[i, y, m]: A[i, y, m] = v
            if v < B[i, y, m]: B[i, y, m] = v
    return S / N, A, B
