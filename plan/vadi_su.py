# Konoha kapisi onundeki vadi: nehir vadi_oyun.py'de genisletildi ama kiyi esyasi eski dar dereye gore kaldi (2026-12-31 kullanici:
# "suda bisey var, degirmen ucuyor"). Sira: vadi_oyun.py -> vadi_orman.py --yaz -> python plan/vadi_su.py --yaz   (yeniden kosulabilir)
# Agac / cali / cicek kuru kiyiya, saz su cizgisine, buyuk tas sig yere iner; su carkinin tas agzi kiyi yamacina gomulur, kanali suya girer.
import json, math, sys, numpy as np
from scipy.spatial import cKDTree
D = 'godot/data/world/manzara/konoha_kapi'; j = json.load(open(D + '.json', encoding='utf8')); n = j['n']; b = open(D + '.bin', 'rb').read()
H = np.frombuffer(b[:n * n * 4], np.float32).reshape(n, n).copy(); X0, Z0, rs = j['x0'], j['z0'], j['res']; S = np.array(j['su'], float); K = cKDTree(S[:, :2])
def h(x, z):
    u, v = min(max((x - X0) / rs, 0), n - 1.01), min(max((z - Z0) / rs, 0), n - 1.01); a, c = int(u), int(v); u -= a; v -= c
    return float((H[c, a] * (1 - u) + H[c, a + 1] * u) * (1 - v) + (H[c + 1, a] * (1 - u) + H[c + 1, a + 1] * u) * v)
def dik(x, z):   # en yakin su noktasi, disari dogru yon (akisa dik)
    k = int(K.query((x, z))[1]); a, c = S[max(0, k - 2)], S[min(len(S) - 1, k + 2)]; t = np.array([c[0] - a[0], c[1] - a[1]]); t /= np.hypot(*t) + 1e-9
    o = np.array([t[1], -t[0]]); s = (x - S[k][0]) * o[0] + (z - S[k][1]) * o[1]; return S[k], o * (1 if s >= 0 else -1), abs(s)
def bul(x, z, kot):   # merkezden disari yururken yerin ilk kez kot'a ulastigi uzaklik
    s, o, _ = dik(x, z); r = 0.
    while r < 45 and h(s[0] + o[0] * r, s[1] + o[1] * r) < s[2] + kot: r += .25
    return s, o, r
say = {}; KURU = ('flora_sakura', 'willow', 'flora_shrub', 'flora_broadleaf', 'flora_m', 'flora_k', 'tree_', 'gc_flowers', 'gc_grass', 'gc_fern', 'gc_falls', 'bush_')
for i, e in enumerate(j['yer']):
    ad, x, y, z = e[:4]; s, o, d = dik(x, z)
    if d > s[3] / 2 + 4 or math.hypot(x - s[0], z - s[1]) > s[3] / 2 + 8 or h(x, z) > s[2] - .1: continue
    p = (i * 7919 % 100) / 100.
    if ad.startswith(KURU): kot, ek, dz = .45, (1.5 + 3 * p) if ad.startswith(('flora_s', 'willow', 'flora_b', 'flora_m', 'tree_')) else .3 + 2 * p, -.2 if ad.startswith(('flora', 'willow', 'tree')) else -.05
    elif 'reed' in ad: kot, ek, dz = -.35 + .35 * p, 0, -.05
    elif 'granit' in ad and h(x, z) < s[2] - .7: kot, ek, dz = -.5 + .4 * p, 0, -.25
    else: continue
    s, o, r = bul(x, z, kot)
    if r >= 45: continue
    r += ek; e[1], e[3] = round(s[0] + o[0] * r, 2), round(s[1] + o[1] * r, 2); e[2] = round(h(e[1], e[3]) + dz, 2); say[ad] = say.get(ad, 0) + 1
c = [e for e in j['yer'] if e[0] == 'water_wheel'][0]; OL = 1.15
if not j.get('cark'):
    s, o, r = bul(-412, 1208, 1.75); px, pz = s[0] + o[0] * r, s[1] + o[1] * r; su = s[2]; tn = np.array([o[1], -o[0]])   # tas agzin yeri: kiyi sekisinin kenari
    for a in range(n):
        for q in range(n):
            x, z = X0 + q * rs, Z0 + a * rs; f = (px - x) * o[0] + (pz - z) * o[1]; g = abs((x - px) * tn[0] + (z - pz) * tn[1])   # f: agizdan suya dogru
            if abs(x - px) > 20 or abs(z - pz) > 20: continue
            if .6 < f < 14 and g < 4.5: k = min(1, max(0, (4.5 - g) / 2.)); H[a, q] = H[a, q] * (1 - k) + min(H[a, q], su - .75) * k   # carkin altinda su cebi
            elif -6 < f <= .6 and g < 3: H[a, q] = max(H[a, q], su + 1.9)   # agzin arkasi dolu yamac
    m = 3.55 * OL; c[1], c[3] = round(px - o[0] * m, 2), round(pz - o[1] * m, 2); c[2] = round(su - .42, 2); c[4] = round(math.atan2(-o[0], -o[1]), 3); c[5] = OL; j['cark'] = 1
    j['yer'] = [e for e in j['yer'] if e is c or math.hypot(e[1] - c[1], e[3] - c[3]) > (4.5 if e[0].startswith(('gc_', 'reed', 'flora_granit', 'flora_shrub', 'bush')) else 8)]
    print('cark', c, 'agiz', round(px, 1), round(pz, 1), 'yer', [round(h(px - o[0] * t, pz - o[1] * t), 2) for t in (-4, -2, 0, 1, 2, 4, 6, 9)])
kal = [e[0] for e in j['yer'] if e[0].startswith(KURU) and (lambda q: q[2] < q[0][3] / 2 + 3 and math.hypot(e[1] - q[0][0], e[3] - q[0][1]) < q[0][3] / 2 + 6)(dik(e[1], e[3])) and h(e[1], e[3]) < dik(e[1], e[3])[0][2]]
print('tasinan', sum(say.values()), say, 'suda kalan', kal)
if '--yaz' in sys.argv: json.dump(j, open(D + '.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); open(D + '.bin', 'wb').write(H.tobytes() + b[n * n * 4:]); print('YAZILDI')
