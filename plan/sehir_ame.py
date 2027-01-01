"""AMEGAKURE (2026-12-19, refs/koyler/amegakure.png): yagmur altinda sik sanayi kuleleri; ortada en yuksek yapi (lider kulesi), cevresinde ayri ayri dikilen
gokdelenler, aralarinda celik gecitler ve kalin borular; agac yok. Disinda baca ormani. Cikti: sehir/ame.json + ame_yol.json."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sehir_ortak import *
OL_ = json.load(open(KOK + 'godot/data/world/sehir/ame_olcu.json')); FP, YUK = OL_['FP'], OL_['YUK']; RY = 640
MAH = [('merkez', 0, 0), ('merkez', 0, 170), ('merkez', 0, -200), ('merkez', 180, -20), ('merkez', -180, -20)] + [(('kule', 'konut', 'sanayi')[i % 3], 370 * math.sin(i * .7), 370 * math.cos(i * .7)) for i in range(9)] + [(('konut', 'sanayi', 'konut', 'kule')[i % 4], 560 * math.sin(i * .57 + .2), 560 * math.cos(i * .57 + .2)) for i in range(11)]
OL = dict(merkez=(5200, 4.2, 'lane'), kule=(6500, 4.2, 'lane'), konut=(5600, 3.4, 'lane'), sanayi=(8500, 4.2, 'lane'))
EV = dict(merkez=['am_kule_b', 'am_kule_a', 'am_kule_c', 'am_kule_d', 'am_ev_c', 'am_ev_a'], kule=['am_kule_a', 'am_kule_b', 'am_ev_c', 'am_kule_c', 'am_ev_a', 'am_ev_b', 'am_kucuk'], konut=['am_ev_a', 'am_ev_b', 'am_ev_c', 'am_kucuk', 'am_kule_c', 'am_ev_a'], sanayi=['am_depo', 'am_kule_c', 'am_ev_b', 'am_depo', 'am_kule_a', 'am_kucuk'])
ARA = dict(merkez=(4., 9., 3, 11., 2., .1), kule=(3.5, 8., 3, 11., 2., .12), konut=(2.5, 6., 4, 9., 1.6, .1), sanayi=(5., 11., 3, 13., 2.6, .15))
S = Sehir('ame', RY, FP, MAH, OL, EV, ARA, 660, dalga=16., RK=dict(zemin=(88, 94, 98), yol=(120, 124, 128), merkez=(150, 160, 170), kule=(140, 150, 150), konut=(160, 160, 150), sanayi=(150, 130, 130), dis=(70, 74, 78), dolu=(100, 110, 112))); R = S.R
for n_, b_ in S.KENDI.items(): YUK.setdefault(n_, b_[4])
MZ = -24.; S.sabit('am_lider', 0, MZ, 0, 3, fp=[-18, 18, 36, 0], yaz=False, on=3)
Y0 = json.loads(os.environ.get('AME_YER', '{}')) or dict(stadium=(462, -31), training=(-408, 338), lookout=(265, 252))
S.daire(*Y0['stadium'], 56, 'arena'); S.daire(*Y0['training'], 28, 'talim'); S.daire(*Y0['lookout'], 12, 'gozcu')
hal = lambda r, w, f: [((r + w * math.sin(3 * a + f)) * math.sin(a), -40 + (r + w * math.sin(3 * a + f)) * math.cos(a)) for a in np.arange(0, 2 * pi + .01, .12)]
for r, w, f in ((95, 3, .4), (200, 10, 1.3), (330, 16, 2.2), (470, 18, .7), (580, 10, 1.9)): S.yol(hal(r, w, f), 4.2 if r != 200 else 6.5, 'lane')
for g in (82.0, 355.8, 181.7):   # kapilar: kuzeyden saat yonunde
    a = math.radians(g); S.yol([(math.sin(a) * r + 9 * math.sin(r / 70) * math.cos(a), -40 * (1 - r / 800) - math.cos(a) * r + 9 * math.sin(r / 70) * math.sin(a)) for r in range(60, 801, 40)], 8.1 if g > 180 and g < 190 else 6.5, 'street')
for a, r0, r1 in ((.75, 95, 600), (2.4, 95, 600), (3.9, 95, 600), (4.7, 95, 600), (5.5, 95, 600), (.35, 330, 600), (1.15, 330, 600), (2., 330, 600), (2.8, 200, 600), (3.5, 330, 600), (4.3, 330, 600), (5.1, 330, 600), (5.9, 200, 600)):
    S.yol([(math.sin(a + .07 * math.sin(r / 70)) * r, -40 + math.cos(a + .07 * math.sin(r / 70)) * r) for r in range(r0, r1 + 1, 35)], 4.2, 'lane')
S.meydan('ana', 0, 22, 40, 32); S.meydan('pazar', 4, 168, 24, 19)
for ad, a, r in (('m1', .75, 200), ('m2', 4.7, 200), ('m3', 2.4, 330), ('m4', 5.5, 330), ('m5', 3.9, 470), ('m6', .35, 470)): S.meydan(ad, math.sin(a) * r, -40 + math.cos(a) * r, 17, 14)
S.adalar()
for room, nm, x, z in (('academy', 'am_akademi', -110, 40), ('hospital', 'am_hastane', 110, 40), ('home_player', 'am_ev_b', 50, 110), ('inn', 'am_ev_a', -40, 120), ('teahouse', 'am_ev_b', 30, 150), ('bbq', 'am_kucuk', -30, 180), ('ramen', 'am_kucuk', 40, 190), ('pharmacy', 'am_kucuk', 90, 90), ('weapon_shop', 'am_ev_b', -50, 210),
                       ('tailor', 'am_kucuk', 50, 230), ('gamble', 'am_depo', -90, 240), ('scrolls', 'am_ev_b', -90, -60), ('library', 'am_ev_c', 100, -60), ('secret_hq', 'am_kule_c', 120, -150), ('contract_hall', 'am_kule_c', -120, -150)): S.oda(room, nm, x, z)
for ad in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6'): S.kule(ad, R.choice(['am_kule_b', 'am_kule_d']))
for x, z, ya, nm in ((48, 66, -2.5, 'am_kule_b'), (-50, 62, 2.5, 'am_depo')): S.dene(nm, x, z, ya, pay=.3)
EV['konut'] += ['ame_house_narrow', 'ame_house_stilt']; EV['sanayi'] += ['ame_shanty_a', 'ame_shanty_b', 'ame_shanty_c', 'ame_house_stilt']; EV['kule'] += ['ame_house_narrow']   # 2026-12-21: koyun kendi evleri
print('kendi cemetery', S.kendi_esya('cemetery', 1, 'yol', 3.))   # evlerden once: 16x12 avlu sonra sigmiyor
S.evler(); S.arka(dict(merkez=.6, kule=.5, konut=.45, sanayi=.3), 6000, 8.6)
# ---- kuleler arasi celik gecit ve boru: iki govdenin arasindan, altindaki her damdan yuksek
Y_ = [q[:4] for q in S.YAPI] + [q[:4] for q in S.ODA.values()]; T = []
for nm, x, z, ya in Y_: f = FP[nm]; m = (f[2] - f[3]) / 2; T.append((x - math.sin(ya) * m, z - math.cos(ya) * m, (f[1] - f[0]) / 2, YUK[nm] * (.62 if 'kule' in nm else .8), nm))
T.append((0, MZ - 17, 13., 70., 'am_lider')); GEC, dolu = [], {}
xy = np.array([(t[0], t[1]) for t in T]); h_ = np.array([t[3] for t in T]); r_ = np.array([t[2] for t in T])
for i in R.sample(range(len(T)), len(T)):
    if len(GEC) >= 240: break
    if h_[i] < 14 or dolu.get(i, 0) > 1: continue
    d = np.hypot(*(xy - xy[i]).T)
    for j in np.argsort(d)[1:14]:
        ara = d[j] - r_[i] - r_[j]
        if j <= i or h_[j] < 14 or not 13 < ara < 44 or dolu.get(int(j), 0) > 1: continue
        u = (xy[j] - xy[i]) / d[j]; y = round(R.uniform(11, min(h_[i], h_[j]) * .92), 1); v = xy - xy[i]; t = v @ u; yan = np.abs(v[:, 0] * -u[1] + v[:, 1] * u[0]); en = (t > 0) & (t < d[j]) & (yan < r_ + 2.5) & (np.arange(len(T)) != i) & (np.arange(len(T)) != j)
        if (h_[en] / .62 + 1 > y).any(): continue
        if any(abs(g[2] - y) < 4 and math.hypot((g[0] + g[3]) / 2 - (xy[i] + xy[j])[0] / 2, (g[1] + g[4]) / 2 - (xy[i] + xy[j])[1] / 2) < 16 for g in GEC): continue
        a, b = xy[i] + u * (r_[i] - 1.2), xy[j] - u * (r_[j] - 1.2); GEC.append([round(float(a[0]), 2), round(float(a[1]), 2), y, round(float(b[0]), 2), round(float(b[1]), 2), y, R.choice(['am_gecit', 'am_gecit', 'am_boru', 'am_boru_g'])]); dolu[i] = dolu.get(i, 0) + 1; dolu[int(j)] = dolu.get(int(j), 0) + 1; break
print('gecit', len(GEC))
# ---- cevre: sisin icinde baca ormani (sehir disi kuleler)
DIS = []
for i in range(150):
    a = i * 2 * pi / 150 + R.uniform(-.02, .02); t = i % 3; d = (R.uniform(665, 730), R.uniform(760, 860), R.uniform(900, 1080))[t]
    if any(abs(math.remainder(a - (pi - math.radians(g)), 2 * pi)) < .09 for g in (82.0, 355.8, 181.7)): continue
    nm = R.choice(['am_kule_a', 'am_kule_b', 'am_kule_d', 'am_kule_c', 'am_depo', 'am_kule_d']); s = R.uniform(1., 1.5); DIS.append([nm, round(d * math.sin(a), 1), round(d * math.cos(a), 1), round(math.atan2(-math.sin(a), -math.cos(a)), 2), round(s, 2), round(s * R.uniform(1., 1.5), 2)])
def kiyidan(x, z):   # golun rihtim cizgisine (plan/parseller/p19_ame_golu.py rih) denk gelen kule iceri ya da disari alinir (2026-12-23)
    a = math.atan2(z, x); r = math.hypot(x, z); q = 694 + 13 * math.sin(3 * a + .6) + 9 * math.sin(5 * a + 2.2) + 5 * math.sin(11 * a + 1.); d = r - q
    if abs(d) < 22: r = q - 24 if d < 4 else q + 26
    return round(r * math.cos(a), 1), round(r * math.sin(a), 1)
for e in DIS: e[1], e[2] = kiyidan(e[1], e[2])
TZ = ['ame_stall_cloth', 'ame_stall_fish', 'ame_stall_tools']
for j in range(4): S.koy('pazar', TZ[j % 3], -11 + j * 7, -14, 0); S.koy('pazar', TZ[(j + 1) % 3], -11 + j * 7, 14, pi)
for ad in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6'): S.halka(ad, 'ame_bench', 4.5, 3, R.uniform(0, 2)); S.koy(ad, 'ame_planter', 0, 0); S.koy(ad, TZ[R.randrange(3)], 8, -6, .4)
S.halka('ana', 'ame_lamp', 30, 10, .3, True); S.halka('ana', 'ame_bench', 24, 6, .5, True)
for p, hw, t in S.YOL:
    if hw < 4: continue
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for i, u in enumerate(np.arange(12, cum[-1] - 8, 26.)):
        c = np.array([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])]); d = np.array([np.interp(u + 1, cum, p[:, 0]), np.interp(u + 1, cum, p[:, 1])]) - c; n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6) * (1 if i % 2 else -1); q = c + n * (hw - .4)
        if S.mes(*(c + n * (hw + 1.5))) < 0: S.ESY.append(['ame_lamp', round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(-n[0], -n[1]), 3)])
ES = ['ame_water_tank', 'ame_planter', 'ame_giant_pipe_elbow', 'ame_giant_pipe_straight', 'ame_bench']
S.avlu_esya({k: ES for k in EV}, dict(merkez=.3, kule=.3, konut=.35, sanayi=.6), 420, 3.5)
# 2026-12-21 kullanici "su damlayan assetler yaptik yagmur koyunde hicbiri yok": koyun kendi sokak yapilari
# 2026-12-23 kullanici "sacma sapan planlamalar": duvara / suya / kata baglanan parcalar (merdiven, asansor, teras duvari, boru koprusu, izgara yol,
# boru agzi, su basmis sokak) sokak ortasinda bosta duruyordu -> kaldirildi; kanal kenari golun rihtiminda (p19). Oluk evin ON DUVARINA takilir.
for ad_, n_, yer_ in (('signpost', 18, 'meydan'), ('water_tank', 12, 'yol')): print('kendi', ad_, S.kendi_esya(ad_, n_, yer_))
OLUK = [q for q in S.YAPI if q[0] in ('am_ev_a', 'am_ev_b', 'am_depo')]
for q in R.sample(OLUK, min(110, len(OLUK))):
    nm, x, z, ya = q[:4]; S.ESY.append(['ame_rain_gutter', round(x - 3 * math.cos(ya) + .04 * math.sin(ya), 2), round(z + 3 * math.sin(ya) + .04 * math.cos(ya), 2), round(ya, 3)])
print('oluk', min(110, len(OLUK)))
S.yaz(kaya=DIS, dam=[], kage=['am_lider', 0, MZ, 0], gecit=GEC, taban='zemin', yer={k: list(v) for k, v in Y0.items()})
f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]
json.dump(dict(cadde={}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 10), z + b * k * math.cos(i * pi / 10)) for i in range(21)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 30 else (.25, .5, .78))]), open(KOK + 'godot/data/world/ame_yol.json', 'w'), separators=(',', ':'))

import runpy; runpy.run_path(KOK + 'plan/ame_kule.py')   # uzun siluet kuleleri
