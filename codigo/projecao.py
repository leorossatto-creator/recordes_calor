"""Passagem entre longitude e latitude e as coordenadas do mapa de malha.json (policônica, SIRGAS 2000, meridiano 54° O)."""
import re
import numpy as np

RAIO, E2 = 6378137., .00669438
ESCALA, DX, DY = 2.31115291e-3, 5096.848751893382, 1355.5094683984066      # ajustados às sedes dos municípios; erro mediano de 0,04°


def policonica(lon, lat):
    f = np.radians(lat); f = np.where(abs(f) < 1e-9, 1e-9, f); d = np.radians(lon + 54.)
    m = RAIO * ((1 - E2 / 4 - 3 * E2 ** 2 / 64) * f - (3 * E2 / 8 + 3 * E2 ** 2 / 32) * np.sin(2 * f) + (15 * E2 ** 2 / 256) * np.sin(4 * f))
    n = RAIO / np.sqrt(1 - E2 * np.sin(f) ** 2); e = d * np.sin(f); return n / np.tan(f) * np.sin(e), m + n / np.tan(f) * (1 - np.cos(e))


def para_mapa(lon, lat): x, y = policonica(np.asarray(lon, float), np.asarray(lat, float)); return x * ESCALA + DX, -y * ESCALA + DY


def contorno(p):                                      # texto do traçado SVG -> anéis [ponto, (x, y)]
    o = []
    for s in re.findall(r'M([^MZz]*)', p or ''): n = [int(v) for v in re.findall(r'-?\d+', s)]; o.append(np.cumsum(np.array(n[:len(n) // 2 * 2]).reshape(-1, 2), 0))
    return o
