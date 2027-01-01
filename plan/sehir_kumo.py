"""KUMOGAKURE (refs/koyler/kumogakure.png): kaya ignesi yerlesimi (kumo_plan.json) + resimdeki kase binalar.
Her yapiya yeni model adi 'm' ve olcegi 'ms' yazar (a = islevi), tepelere agac 'agac', kapilar sehir/kumo.json (KP.temel)."""
import json, math, random
K = 'D:/Naruto 3D Game/godot/data/world/'; R = random.Random(27); P = json.load(open(K + 'kumo_plan.json', encoding='utf8')); O = json.load(open(K + 'sehir/kumo_olcu.json'))
CAP = {a: max(f[1] - f[0], f[2] + f[3]) for a, f in O['FP'].items()}   # duvar capi
ESK = dict(kumo_house_wood=9.5, kumo_house_dome=9.5, kumo_house_cup=9.5, kumo_house_cyl_a=13.5, kumo_house_cyl_b=14.5, kumo_house_cyl_c=15.5, kumo_house_cyl_d=15.5, kumo_inn=14, kumo_eatery=12, kumo_pharmacy=11, kumo_weapon_shop=11, kumo_tailor=11, kumo_library=12, kumo_gamble=13, kumo_police=13, kumo_mission_office=13, kumo_player_home=13)
KUC, BUY = ['ku_yuvar', 'ku_etekli', 'ku_yuvar'], ['ku_kase_a', 'ku_kase_b', 'ku_ikili', 'ku_kuleli', 'ku_yayvan', 'ku_kase_a', 'ku_kase_b']
OZ = dict(kumo_inn='ku_ikili', kumo_eatery='ku_etekli', kumo_pharmacy='ku_yuvar', kumo_weapon_shop='ku_etekli', kumo_tailor='ku_yuvar', kumo_library='ku_yayvan', kumo_gamble='ku_kase_a', kumo_police='ku_kuleli', kumo_mission_office='ku_yayvan', kumo_player_home='ku_ikili', kumo_hospital='ku_yayvan', kumo_academy='ku_yayvan')
ESK.update(kumo_hospital=30, kumo_academy=30); ND = {n['id']: n for n in P['needles']}
for b in P['b']:
    b.pop('m', None); b.pop('ms', None); a = b['a']
    if a not in ESK: continue
    m = OZ.get(a) or R.choice(KUC if ESK[a] < 10 else BUY); cap = CAP[m] * 1.0; b['m'] = m; b['ms'] = round(min(1.7 if a in ('kumo_hospital', 'kumo_academy') else 1.15, max(.82, ESK[a] * 1.08 * b['s'] / cap)), 3)
YAP = [(b['x'], b['z'], (CAP[b['m']] * b['ms'] * .5 + 1.5) if 'm' in b else 5. if 'lamp' in b['a'] or 'bench' in b['a'] or 'planter' in b['a'] else 12.) for b in P['b']]
A = []
for n in P['needles']:   # tepe kenarinda agac kumeleri, govdede omuz agaclari
    sh = n.get('sh') or [1] * 24
    for i in range(int(n['r'] * .55)):
        a = R.uniform(0, 2 * math.pi); r = n['r'] * sh[int(a / (2 * math.pi) * len(sh)) % len(sh)] * R.uniform(.62, .9); x, z = n['x'] + r * math.cos(a), n['z'] + r * math.sin(a)
        if all(math.hypot(x - p, z - q) > s + 2 for p, q, s in YAP) and all(math.hypot(x - L[e][0], z - L[e][2]) > 6 for L in P['links'] for e in ('p0', 'p1')): A.append([R.choice(['flora_broadleaf_a', 'flora_broadleaf_b', 'flora_broadleaf_c', 'flora_pine_jp_a']), round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.55, .95), 2), n['h']])
P['agac'] = A; json.dump(P, open(K + 'kumo_plan.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
yer = lambda a: next(([b.get('m', a), b['x'], b['z'], round(math.radians(b['r'] + 180), 3)] for b in P['b'] if b['a'] == a), None)
oda = {k: yer(a) for k, a in dict(pharmacy='kumo_pharmacy', weapon_shop='kumo_weapon_shop', scrolls='kumo_library', tailor='kumo_tailor', teahouse='kumo_eatery', inn='kumo_inn', home_player='kumo_player_home', gamble='kumo_gamble').items()}
mk = [[k, ND[i]['x'], ND[i]['z'], 30, 30] for k, i in (('ana', 'center'), ('pazar', 'market'))]
json.dump(dict(kage=yer('kumo_raikage_tower'), oda=oda, meydan=mk), open(K + 'sehir/kumo.json', 'w')); print('yeni bina', sum('m' in b for b in P['b']), 'agac', len(A), oda)
