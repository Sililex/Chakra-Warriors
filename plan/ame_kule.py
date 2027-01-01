"""Ame silueti: orta boy kulelerin bir bolumu uzun siluet kulesine (am_kule_e, ayni taban) doner (kullanici hedefi 2026-12-24: sisin ustunde
yuksek tepeler). sehir_ame.py'nin sonunda kendiliginden calisir; tekrar calistirmak zararsiz (secim konuma bagli)."""
import json, math
D = 'D:/Naruto 3D Game/godot/data/world/sehir/'; S = json.load(open(D + 'ame.json', encoding='utf8')); O = json.load(open(D + 'ame_olcu.json')); n = 0; YER = [b for b in S['yapi'] if b[0] == 'am_kule_e']
A, E = O['FP']['am_kule_a'], O['FP']['am_kule_e']; assert E[1] - E[0] <= A[1] - A[0] + .1 and E[2] <= A[2] + .1, (A, E)   # komsu binaya degmesin
for b in sorted((b for b in S['yapi'] if b[0] == 'am_kule_a'), key=lambda b: (b[1] * 7.31 + b[2] * 3.17) % 1.):
    r = math.hypot(b[1], b[2]); ara = 46. if r < 330 else 62.
    if len(YER) >= 58 or any(math.hypot(b[1] - q[1], b[2] - q[2]) < ara for q in YER): continue
    b[0] = 'am_kule_e'; YER.append(b); n += 1
json.dump(S, open(D + 'ame.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print('uzun kule', n, 'toplam', len(YER))
