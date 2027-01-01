"""Dunya yukseklik haritasindan (salt okur) bir sehrin 1800x1800 m tabani: taban(ad) -> X, Z, H (900x900, 2 m), sehir kaydi."""
import json, numpy as np, scipy.ndimage as nd
KOK = 'D:/Naruto 3D Game/'; W = KOK + 'godot/data/world/'


def taban(ad, n=900, rs=2.):
    w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; v = next(k for k in w['villages'] if k['id'] == ad)
    H = np.fromfile(W + 'height.bin', '<f4').reshape(q['h'], q['w']); g = (np.arange(n) + .5) * rs - n * rs / 2; X, Z = np.meshgrid(g, g)
    return X, Z, nd.map_coordinates(H, [(Z - v['y'] + q['y1']) / q['res'] - .5, (X + v['x'] - q['x0']) / q['res'] - .5], order=1, mode='nearest').astype(float), v
