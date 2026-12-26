"""Pesos entre cada município e as células de 0,25° dos modelos, pela área.

Uso: python pesos.py PASTA        grava PASTA/pesos.npz

O município é coberto por pontos a cada 0,05°, com peso pelo cosseno da latitude. Os menores, sem nenhum ponto dentro, usam a célula da sede."""
import sys, pathlib
import numpy as np, shapely
from shapely.geometry import Polygon
from functools import reduce
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from comum import *
from projecao import contorno, para_mapa

lon, lat = np.meshgrid(np.arange(-74, -34.5, .05) + .025, np.arange(-34, 5.5, .05) + .025); px, py = para_mapa(lon, lat)
glat, glon = np.arange(-33.875, 5.5, .25), np.arange(-73.875, -34.5, .25); m, c, w = [], [], []; um = 0
for k in V:
    p = contorno(M['pn'][k]); q = np.vstack(p); I = np.flatnonzero((px >= q[:, 0].min()) & (px <= q[:, 0].max()) & (py >= q[:, 1].min()) & (py <= q[:, 1].max())); an = [shapely.make_valid(Polygon(r)) for r in p if len(r) >= 4]
    if len(I) and an: I = I[shapely.contains_xy(reduce(lambda a, b: a.symmetric_difference(b), an), px.flat[I], py.flat[I])]
    x, y = (lon.flat[I], lat.flat[I]) if len(I) else (np.array([M['sede'][k][0]]), np.array([M['sede'][k][1]])); um += len(I) == 0
    i = np.clip(np.round((y - glat[0]) / .25).astype(int), 0, len(glat) - 1); j = np.clip(np.round((x - glon[0]) / .25).astype(int), 0, len(glon) - 1)
    u, inv = np.unique(i * len(glon) + j, return_inverse=True); s = np.bincount(inv, np.cos(np.radians(y))); m += [k] * len(u); c += list(u); w += list(s / s.sum())
np.savez(pathlib.Path(sys.argv[1]) / 'pesos.npz', m=np.array(m), c=np.array(c), w=np.array(w), glat=glat, glon=glon, MU=COD); print(len(V), 'municípios,', len(m), 'pares,', um, 'pela sede')
