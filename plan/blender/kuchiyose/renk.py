"""Ekranda görünmesi istenen renkleri (hex) oyunun ton eğrisinden önceki değere çevirir. Sistem Python'uyla: python renk.py"""
import os, sys, json
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import madde
V = os.path.abspath(os.path.join(B, '..', '..', '..', 'godot', 'data', 'kuchiyose_madde.json'))
v = json.load(open(V, encoding='utf8')); n = 0
for k in v.values():
    for d in k.values():
        for c in d:
            if c.startswith('c_') and isinstance(d[c], str): d[c] = madde.ters(d[c]); n += 1
json.dump(v, open(V, 'w', encoding='utf8'), indent=1, ensure_ascii=False); print('renk', n)
