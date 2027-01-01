"""Köy ağaçları boy boy (2026-12-23, hedef refs/sokak/konoha_sokak.png: 'different sized trees, some taller than others').
sehir_*.py çıktısından SONRA, agac_mesafe.py'den ÖNCE bir kez: python plan/agac_boy.py konoha kiri ...   (plana 'boylu' yazılır, ikinci kez büyütmez)"""
import json, sys, math, random
S = 'D:/Naruto 3D Game/godot/data/world/sehir/'
for k in sys.argv[1:]:
    p = S + k + '.json'; d = json.load(open(p, encoding='utf8'))
    if d.get('boylu'): print(k, 'zaten boylu'); continue
    say = [0, 0, 0]; son = None
    for t in d['agac']:
        if 'rock' in t[0] or 'kaya' in t[0]: continue
        r = random.Random(int(t[1] * 131 + t[2] * 17)); q = r.random(); q = r.random() if son == (0 if q < .28 else 2 if q > .7 else 1) else q      # yan yana aynı boy seyrek
        i = 0 if q < .28 else 2 if q > .7 else 1; t[4] = round(t[4] * (r.uniform(1.32, 1.7) if i == 0 else r.uniform(.52, .76) if i == 2 else r.uniform(.88, 1.16)), 2); say[i] += 1; son = i
    d['boylu'] = True; json.dump(d, open(p, 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(k, 'uzun %d orta %d kısa %d' % tuple(say))
