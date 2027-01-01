"""KIRIGAKURE (2026-12-19, refs/koyler/kirigakure.png): kemerli dev Mizukage binasi ortada, iki yaninda inen tas yollar, onunde tas doseli buyuk meydan.
Sehir bu binanin cevresinde halka halka (tas teras yollari) buyur; evler ayri ayri duran yuvarlak kuleler, aralarinda iri agaclar; icerde ve cevrede sivri kayalar.
Cikti: sehir/kiri.json + kiri_yol.json (Game._plan_yol)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sehir_ortak import *
OL_ = json.load(open(KOK + 'godot/data/world/sehir/kiri_olcu.json')); FP, YUK, DAM = OL_['FP'], OL_['YUK'], OL_['DAM']; FP['ki_rampa'] = [-6.6, 6.6, 93., 0.]
for k in ('a', 'b', 'c'): FP['igne_' + k] = [-11, 11, 11, 11]
RY = 780
MAH = [('merkez', 0, 40), ('merkez', 0, -170), ('merkez', 190, -40), ('merkez', -190, -40)] + [('yuksek', 330 * math.sin(a), 330 * math.cos(a)) for a in (.3, 1.6, 2.5, 4.0, 5.2)] + [('ev', 380 * math.sin(a), 380 * math.cos(a)) for a in (.95, 2.05, 3.2, 4.6, 5.8)] + [(('yuksek', 'ev', 'bahce')[i % 3], 600 * math.sin(i * .57 + .2), 600 * math.cos(i * .57 + .2)) for i in range(11)]
OL = dict(merkez=(6500, 4.2, 'lane'), yuksek=(9500, 4.2, 'lane'), ev=(8000, 4.2, 'lane'), bahce=(16000, 2.4, 'path'))
EV = dict(merkez=['ki_kule_a', 'ki_kule_c', 'ki_koseli', 'ki_alcak_a', 'ki_kule_b', 'ki_alcak_b'], yuksek=['ki_kule_a', 'ki_kule_b', 'ki_kule_d', 'ki_kule_e', 'ki_kule_c', 'ki_alcak_a'], ev=['ki_alcak_a', 'ki_alcak_b', 'ki_kucuk', 'ki_koseli', 'ki_kule_e', 'ki_kule_d'], bahce=['ki_kucuk', 'ki_alcak_b', 'ki_kule_b', 'ki_alcak_a'])
ARA = dict(merkez=(4., 9., 3, 12., 2., .2), yuksek=(5., 12., 3, 14., 2.5, .22), ev=(4., 10., 3, 13., 2.2, .2), bahce=(10., 22., 3, 26., 4., .35))
S = Sehir('kiri', RY, FP, MAH, OL, EV, ARA, 412, dalga=20., RK=dict(zemin=(120, 130, 112), yol=(150, 148, 142), merkez=(200, 180, 160), yuksek=(170, 165, 170), ev=(190, 170, 140), bahce=(160, 175, 150), dis=(90, 100, 95))); R = S.R
MZ = -40.   # Mizukage binasinin on yuzu
S.sabit('ki_mizukage', 0, MZ, 0, 4, fp=[-37, 37, 72, 0], yaz=False, on=2)
for s in (-1, 1): S.sabit('ki_rampa', s * 30., MZ - 36, -s * 1.9, 1.5)
# ---- icerdeki sivri kayalar (resimde evlerin arkasindan yukselir)
S.daire(578, -39, 56, 'arena'); S.daire(-510, 422, 30, 'talim'); S.daire(331, 315, 14, 'gozcu')
IG = [(-420, -250, 3), (455, -300, 3), (-560, 190, 2), (520, 290, 2), (-230, 560, 3), (270, 600, 2), (70, -330, 3), (-150, -350, 2), (-300, -590, 2), (690, -190, 3), (-690, -70, 3), (350, 70, 1), (-330, 60, 1), (190, -520, 3), (-60, -620, 3)]; KAY = []; TEP = []; BOY = dict(a=51, b=82, c=36); GEN = dict(a=11, b=13, c=10)
def kaya(x, z, en, boy):   # genis kaya kulesi + tepesinde ve omuzunda agaclar
    k = 'abc'[int(R.random() * 3)]; s = en / GEN[k]; sy = boy / BOY[k]; KAY.append(['rock_needle_karst_' + k, round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(s, 2), round(sy, 2)])
    for i in range(3): a = R.uniform(0, 6.28); d = en * R.uniform(.05, .2); TEP.append([R.choice(['flora_broadleaf_a', 'flora_broadleaf_b', 'flora_broadleaf_c']), round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1), round(a, 2), round(R.uniform(.8, 1.2), 2), round(boy * R.uniform(.88, .95), 1), 1])
for x, z, n in IG:
    S.daire(x, z, 17 + 8 * n, 'kaya'); a0 = R.uniform(0, 6)
    for i in range(n + 1): a = a0 + i * 2 * pi / max(n, 1); d = 0 if i == 0 else R.uniform(15, 22); kaya(x + d * math.sin(a), z + d * math.cos(a), R.uniform(20, 26) if i == 0 else R.uniform(11, 16), R.uniform(75, 125) if i == 0 else R.uniform(28, 60))
for i in range(96):   # sehrin disindaki kaya dizisi: sisin icinden kademe kademe
    a = i * 2 * pi / 96 + R.uniform(-.03, .03); t = i % 3; d = (R.uniform(800, 880), R.uniform(930, 1040), R.uniform(1120, 1350))[t]
    if abs(((a + pi) % (2 * pi)) - pi) < .12: continue   # guney kapisi acik
    kaya(d * math.sin(a), d * math.cos(a), (R.uniform(22, 34), R.uniform(34, 52), R.uniform(55, 85))[t], (R.uniform(60, 110), R.uniform(110, 180), R.uniform(180, 290))[t])
# ---- omurga: guney caddesi, halka teraslar, isinlar
hal = lambda r, a0, a1, w, f, cz=-20.: [((r + w * math.sin(3 * a + f)) * math.sin(a), cz + (r + w * math.sin(3 * a + f)) * math.cos(a)) for a in np.arange(a0, a1 + .01, .12)]
S.yol([(0, 70), (4, 130), (-6, 220), (10, 330), (-4, 450), (6, 580), (0, 700), (0, 800)], 8.1, 'street')
for r, w, f in ((135, 5, .4), (262, 12, 1.3), (405, 18, 2.2), (560, 22, .7), (700, 16, 1.9)): S.yol(hal(r, 0, 2 * pi, w, f), 4.2 if r != 262 else 6.5, 'lane')
for a, r0, r1 in ((.75, 60, 720), (1.5, 135, 700), (2.3, 135, 720), (3.14, 135, 700), (3.95, 135, 720), (4.75, 135, 700), (5.5, 60, 720), (.38, 405, 700), (1.9, 405, 700), (2.75, 405, 700), (4.35, 405, 700), (5.9, 405, 700), (5.1, 405, 560), (1.12, 262, 560)):
    S.yol([(math.sin(a + .06 * math.sin(r / 80)) * r, -20 + math.cos(a + .06 * math.sin(r / 80)) * r) for r in range(r0, r1 + 1, 40)], 4.2, 'lane')
S.meydan('ana', 0, 32, 58, 50); S.meydan('pazar', 4, 262, 26, 20); S.meydan('liman', 0, 640, 30, 22)
for ad, a, r in (('m1', 1.5, 262), ('m2', 4.75, 262), ('m3', 3.14, 405), ('m4', .75, 405), ('m5', 5.5, 405), ('m6', 2.3, 560), ('m7', 3.95, 560)): S.meydan(ad, math.sin(a) * r, -20 + math.cos(a) * r, 18, 15)
for i in range(16):   # koru: sehrin icinde iri agac kumeleri
    a, r = i * .393 + .2, (200, 335, 480, 630)[i % 4]; x, z = r * math.sin(a), -20 + r * math.cos(a)
    if S.mes(x, z) < -3: S.daire(x, z, 20 + 5 * (i % 3), 'koru')
S.adalar()
for room, nm, x, z in (('academy', 'ki_akademi', -150, 60), ('hospital', 'ki_hastane', 140, 60), ('home_player', 'ki_alcak_b', 60, 150), ('inn', 'ki_alcak_a', -40, 190), ('teahouse', 'ki_alcak_b', 40, 220), ('bbq', 'ki_kucuk', -30, 240), ('ramen', 'ki_kucuk', 30, 250), ('pharmacy', 'ki_kucuk', 120, 110), ('weapon_shop', 'ki_alcak_b', -60, 270),
                       ('tailor', 'ki_kucuk', 60, 290), ('gamble', 'ki_alcak_a', -90, 320), ('scrolls', 'ki_alcak_a', -120, -20), ('library', 'ki_alcak_a', 130, -30), ('secret_hq', 'ki_kule_e', 160, -140), ('contract_hall', 'ki_kule_e', -150, -130)): S.oda(room, nm, x, z)
for ad in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7'): S.kule(ad, R.choice(['ki_kule_a', 'ki_kule_c']))
for x, z, ya, nm in ((62, 88, -2.5, 'ki_kule_c'), (-60, 92, 2.6, 'ki_kule_a'), (-72, 18, 1.57, 'ki_alcak_b'), (74, 12, -1.57, 'ki_kule_b')): S.dene(nm, x, z, ya, pay=.3)   # resmin onundeki yapilar
S.evler(); S.arka(dict(merkez=.4, yuksek=.3, ev=.35, bahce=.06), 4000, 9.)
# ---- esya
for ad, dx, dz in (('ana', -30, 24), ('pazar', 0, 0), ('liman', 8, 0), ('m3', 0, 0), ('m6', 0, 0)): S.koy(ad, 'ki_kosk', dx, dz)
TZ = ['kiri_stall_fish', 'kiri_stall_fruit', 'kiri_stall_tools']
for j in range(5): S.koy('pazar', TZ[j % 3], -14 + j * 7, -15, 0); S.koy('pazar', TZ[(j + 1) % 3], -14 + j * 7, 15, pi)
for j in range(4): S.koy('liman', TZ[j % 3], -18 + j * 7, -15, 0)
for ad in ('m1', 'm2', 'm4', 'm5', 'm7'): S.koy(ad, 'kiri_planter', 0, 0); S.halka(ad, 'kiri_bench', 4.2, 3, R.uniform(0, 2)); S.koy(ad, TZ[R.randrange(3)], 9, -6, .4)
S.halka('ana', 'kiri_planter', 40, 10, .3); S.halka('ana', 'kiri_bench', 34, 8, .5, True)
for p, hw, t in S.YOL:   # sokak lambasi: genis yolda 30 m'de bir
    if hw < 4: continue
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for i, u in enumerate(np.arange(14, cum[-1] - 8, 30.)):
        c = np.array([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])]); d = np.array([np.interp(u + 1, cum, p[:, 0]), np.interp(u + 1, cum, p[:, 1])]) - c; n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6) * (1 if i % 2 else -1); q = c + n * (hw - .4)
        if S.mes(*(c + n * (hw + 1.5))) < 0: S.ESY.append(['kiri_lamp', round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(-n[0], -n[1]), 3)])
AG = ['flora_broadleaf_a', 'flora_broadleaf_b', 'flora_broadleaf_c']
S.koru(dict(koru=AG), 11.)
S.avlu_agac(dict(merkez=AG, yuksek=AG, ev=AG, bahce=AG + ['flora_pine_jp_a']), dict(merkez=.6, yuksek=.7, ev=.6, bahce=.8), 1500, 3.)
for x, z, r, tur in S.KOR:
    if tur != 'kaya': continue
    for _ in range(10):
        a, d = R.uniform(0, 6.28), r * R.uniform(.75, 1.05); q = (round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1))
        if S.mes(*q) < -2: S.AGAC.append([R.choice(AG + ['flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c']), *q, round(a, 2), round(R.uniform(.6, 1.), 2)])
S.avlu_esya(dict(merkez=['kiri_planter', 'kiri_bench'], yuksek=['kiri_planter', 'kiri_water_tank'], ev=['kiri_planter', 'kiri_bench', 'kiri_net_rack'], bahce=['kiri_planter']), dict(merkez=.2, yuksek=.12, ev=.2, bahce=.1), 220, 3.)
DA = []   # kule damindaki agaclar: [ad, x, z, aci, olcek, yukseklik]
for nm, x, z, ya in [q[:4] for q in S.YAPI] + [q[:4] for q in S.ODA.values()]:
    if nm not in DAM: continue
    cy, r, h = DAM[nm]; cx, cz = x - math.sin(ya) * cy, z - math.cos(ya) * cy
    for i in range(4 if r > 4.5 else 3): a = i * 2 * pi / (4 if r > 4.5 else 3) + R.uniform(-.3, .3); DA.append([R.choice(AG), round(cx + r * .55 * math.sin(a), 2), round(cz + r * .55 * math.cos(a), 2), round(a, 2), round(R.uniform(.3, .42), 2), h])
for q in S.AGAC:
    if 'broadleaf' in q[0]: q[4] = round(q[4] * 1.55, 2)
S.yaz(kaya=KAY, dam=DA + TEP, kage=['ki_mizukage', 0, MZ, 0])
f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]
json.dump(dict(cadde={}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 10), z + b * k * math.cos(i * pi / 10)) for i in range(21)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 30 else (.25, .5, .78))]), open(KOK + 'godot/data/world/kiri_yol.json', 'w'), separators=(',', ':'))

exec(open('D:/Naruto 3D Game/plan/kiri_kaya.py', encoding='utf8').read())   # sisirilmis kaya yerine igne kumesi
