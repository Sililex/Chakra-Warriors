"""Kiri cevre kayalari: 2 kattan buyuk sisirilmis igne yerine gercek boyda igne kumesi (desen ve agaclar bozulmasin). sehir_kiri.py sonunda calisir; tekrar calismasi zararsiz.
Sis Halici parselinin (plan/parseller/p03) icinde kalan kaya / cati agaci / agac cikarilir."""
import json, math, random
P = 'D:/Naruto 3D Game/godot/data/world/sehir/kiri.json'; p = json.load(open(P, encoding='utf8')); R = random.Random(77); CX, CZ = 32040., 7080.; BOY = dict(a=50.8, b=81.8, c=35.8)
ic = lambda x, z: 29620 < x + CX < 30990 and 6200 < z + CZ < 7440; yeni = []
for e in p['kaya']:
    ad, x, z, yaw, s = e[:5]; sy = e[5] if len(e) > 5 else s
    if ic(x, z): continue
    if 'karst' not in ad or s <= 2.: yeni.append(e); continue
    H = min(BOY[ad[-1]] * sy, 185.); r = 8.5 * s; n = max(3, min(8, int(s * 1.35))); yer = []
    for j in range(n):
        for _ in range(20):
            a = R.uniform(0, math.tau); m = 0 if j == 0 else r * R.uniform(.45, 1.); X, Z = x + math.sin(a) * m, z + math.cos(a) * m
            if all(math.hypot(X - q[0], Z - q[1]) > 15 for q in yer) and not ic(X, Z) and (j == 0 or math.hypot(X, Z) > min(math.hypot(x, z) - 4, 1010)): break
        else: continue
        yer.append((X, Z)); h = H * (1 if j == 0 else R.uniform(.3, .75)); k = 'b' if h > 75 else R.choice('ab') if h > 45 else 'c'; b = max(.7, min(2., h / BOY[k])); yeni.append(['rock_needle_karst_' + k, round(X, 1), round(Z, 1), round(R.uniform(0, 6.28), 2), round(b * R.uniform(.85, 1.1), 2), round(b, 2)])
n0 = len(p['kaya']), len(p['dam']), len(p['agac']); p['kaya'] = yeni; p['dam'] = [e for e in p['dam'] if len(e) < 7]; p['agac'] = [e for e in p['agac'] if not ic(e[1], e[2])]
json.dump(p, open(P, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('kiri kaya / cati agaci / agac', n0, '->', len(p['kaya']), len(p['dam']), len(p['agac']))
