"""SUNAGAKURE (2026-12-19): kanyonun icinde ruzgarin oydugu sehir. Omurga: uc kanyon gecidinden ruzgar gibi kivrilan caddeler -> Kazekage meydani.
Gecmis nehrin kuru yatagi (hurma bahceleri, kuyular) sehri ikiye boler; kaya sivrilikleri mahallelerin ortasinda durur. Merkez sikisik kerpic carsi,
onun disinda kopruyle bagli kule kumeleri, kanyon dibinde kubbeli ve avlulu mahalleler. Cikti: sehir/suna.json + suna_yol.json (Game._suna_yol)."""
import sys, os, re, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sehir_ortak import *
o2 = open(KOK + 'godot/scripts/world/s2_olcu.gd', encoding='utf8').read(); sz = lambda ad: json.loads(re.search(r'const %s := (\{.*\})' % ad, o2).group(1))
FP, KH, DUV, AVL = sz('FP'), sz('KOPRU'), sz('DUVAR'), sz('AVLU')
B = KOK + 'godot/assets/world_bl/'
for k in ('a', 'b', 'c'): FP['s2_kaya_' + k] = [-12, 12, 12, 12]
FP['s2_mezarlik'] = [-13.3, 13.3, 9.3, 9.7]
MAH = [('carsi', 0, 70), ('carsi', 20, 190), ('carsi', -120, -20), ('carsi', 120, -70), ('kule', -260, -150), ('kule', 270, -200), ('zanaat', 290, 90), ('eski', -230, 130), ('eski', 130, 330), ('eski', -60, -260), ('kubbe', -60, 470), ('kule', -420, 330), ('bahce', -470, 40),
       ('kubbe', 480, -50), ('zanaat', 420, 330), ('kule', 60, -470), ('kubbe', -400, -400), ('bahce', 380, -450), ('eski', -700, -150), ('kubbe', -690, 260), ('zanaat', -560, 590), ('bahce', -200, 740), ('kule', 160, 780), ('kubbe', 520, 620), ('eski', 730, 230), ('kule', 740, -180), ('bahce', 640, -560), ('eski', 150, -760), ('zanaat', -200, -720), ('kubbe', -640, -520),
       ('kum', -860, -40), ('kum', -560, -720), ('kum', 330, -860), ('kum', 860, -420), ('kum', 840, 420), ('kum', 360, 860), ('kum', -420, 820), ('kum', -820, 480)]   # kum: kumul + kaya + tek tuk avlulu ev
OL = dict(carsi=(1700, 3.5, 'lane'), eski=(2600, 2.4, 'path'), kule=(5200, 3.5, 'lane'), zanaat=(5600, 3.5, 'lane'), kubbe=(5600, 2.4, 'path'), bahce=(8200, 2.4, 'path'), kum=(30000, 2.4, 'path'))
EV = dict(carsi=['s2_yuvar_blok', 's2_kerpic_c', 's2_kose_ev', 's2_yuvar_blok', 's2_kerpic_c', 's2_kerpic_b', 's2_omuzlu'], kule=['s2_basamakli', 's2_omuzlu', 's2_halkali_kule', 's2_duz_kule', 's2_kubbe_kule', 's2_yuvar_blok'], zanaat=['s2_borulu', 's2_duz_kule', 's2_kerpic_c', 's2_kose_ev', 's2_kerpic_a'],
          eski=['s2_dar_ev', 's2_kerpic_c', 's2_kerpic_b', 's2_dar_ev', 's2_yuvar_blok', 's2_kose_ev', 's2_kerpic_a'], kubbe=['s2_kubbe_ev', 's2_ikiz_kubbe', 's2_kubbe_kule', 's2_kubbe_ev'], bahce=['s2_kerpic_a', 's2_kose_ev', 's2_kubbe_ev', 's2_ikiz_kubbe'], kum=['s2_kubbe_ev', 's2_ikiz_kubbe', 's2_kerpic_a'])
ARA = dict(carsi=(.2, .6, 5, 2.4, .6, .02), eski=(.2, .7, 4, 2.2, .4, .05), kule=(.5, 1.5, 3, 5., .8, .05), zanaat=(.3, 1.1, 3, 7., .8, .07), kubbe=(1., 2.6, 3, 5., 1.2, .12), bahce=(3., 6., 3, 10., 2.6, .18), kum=(8., 22., 3, 30., 3., .4))
S = Sehir('suna', 965, FP, MAH, OL, EV, ARA, 1907, dalga=26., RK=dict(carsi=(226, 150, 90), eski=(236, 206, 150), kule=(205, 160, 130), zanaat=(190, 140, 90), kubbe=(240, 222, 180), bahce=(205, 200, 150))); R = S.R
yatak = lambda z: -150 + 190 * np.sin(np.asarray(z, float) / 260 + .5) + 40 * np.sin(np.asarray(z, float) / 95)   # kuru nehir yatagi (kuzeyden guneye)
# ---- simge yapilar (oyunun bildigi yerler)
S.sabit('s2_kazekage', 0, -66, 0, 2.5, yaz=False, on=3); S.daire(-509, -239, 84); S.daire(198, 665, 22); S.daire(-416, -636, 14)
S.sabit('s2_mezarlik', 560, -330, .3, 4, yaz=False); S.ESY.append(['s2_mezarlik', 560, -330, .3])
KAYA = [(-330, -300, 3), (335, -90, 3), (-640, 60, 4), (250, 500, 3), (620, 420, 4), (-300, 560, 3), (470, -640, 4), (-60, -600, 3), (800, 20, 3), (-800, -330, 3), (-30, 860, 3), (-560, 430, 2), (-880, -80, 4), (-840, 40, 3), (-600, -700, 4), (-500, -780, 3), (300, -880, 4), (400, -820, 3), (860, -400, 4), (800, -480, 2), (850, 400, 4), (780, 480, 3), (340, 870, 4), (-440, 830, 4), (-840, 440, 4), (-760, 540, 3)]   # kaya sivrilikleri
_kaya_yok = []   # 2026-12-20 kullanici: sehrin icine / cevresine serpilen kayalar kotu gorunuyor ve hatali; yerleri acik kum kalir, kaya KONMAZ
for x, z, n in KAYA:
    r = 16 + 5 * n; S.daire(x, z, r, 'kaya'); a0 = R.uniform(0, 6)
    for i in range(n): a = a0 + i * 2 * pi / n; d = 0 if i == 0 else R.uniform(9, 14); _kaya_yok.append([f's2_kaya_{"abc"[(i + int(x)) % 3 if i else int(x) % 2]}', round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1), round(R.uniform(0, 6.28), 2), round((R.uniform(.95, 1.25) if i == 0 else R.uniform(.55, .85)), 2)])
VAHA = [(z, 30 + 8 * math.sin(z)) for z in range(-900, 901, 62)]   # yatak boyunca hurma bahceleri
VAHA = [(float(yatak(z)), z, r) for z, r in VAHA if math.hypot(float(yatak(z)), z) < 930 and math.hypot(float(yatak(z)), z + 20) > 150]
VAHA = [(x, z, r) for x, z, r in VAHA if math.hypot(x + 509, z + 239) > 130 and math.hypot(x + 300, z - 560) > 70 and math.hypot(x + 60, z + 600) > 60 and math.hypot(x + 416, z + 636) > 60]
# ---- omurga
cadde = {}
for g, eg in ((96., 1), (29.5, -1), (215., 1)):
    t = math.radians(g); d = np.array([math.sin(t), -math.cos(t)]); o = np.array([d[1], -d[0]]); P = []
    for k in range(61):
        s = k / 60; u = 44 + 956 * s; y = eg * (62 * math.sin(s * 4.6) * (1 - s) ** .5 + 22 * math.sin(s * 11 + eg)) * min(1, (1 - s) * 5) * min(1, s * 6); P.append(d * u + o * y + np.array([0, 4]) * (1 - s))
    if g == 29.5: P = [np.array([44., 0.]), np.array([70., -60.]), np.array([84., -120.])] + [p for p in P if np.hypot(*p) > 190]
    cadde['%g' % g] = np.array(P); S.YOL.append([cadde['%g' % g], 5.4, 'road']); S.ciz(cadde['%g' % g], 5.4)
kus = lambda r, dx, dz, a0, a1, w, f: [(dx + (r + w * math.sin(a * 3 + f)) * math.sin(a), dz + (r * .94 + w * math.cos(a * 2 + f)) * math.cos(a)) for a in np.arange(a0, a1 + .01, .16)]
S.yol([(0, -58), (2, -40), (0, -8), (-3, 30), (6, 80), (-4, 130), (10, 185), (2, 240), (24, 300), (10, 372)], 6.0, 'street')   # carsi kolu: guneye, kumas golgeli pazar
S.yol([(10, 372), (-30, 440), (0, 520), (60, 590), (150, 632), (196, 640)], 3.5, 'lane'); S.yol([(60, 590), (40, 690), (80, 800), (30, 900)], 3.5, 'lane')
for r, dx, dz, a, b, w, f in ((250, 6, 6, .25, 2.75, 26, .3), (245, -4, -10, 3.3, 6.0, 24, 1.4), (455, 0, 0, .55, 2.7, 34, 2.), (470, -10, 10, 3.1, 4.5, 30, .6), (450, 20, -20, 4.95, 6.35, 30, .2), (700, 0, 0, .1, 1.9, 40, 1.1), (710, 0, 0, 2.25, 4.2, 36, 2.4), (690, 0, 0, 4.5, 6.1, 34, .9)): S.yol(kus(r, dx, dz, a, b, w, f), 3.5, 'lane')
S.yol([(float(yatak(z)) + 40 + 6 * math.sin(z / 40), z) for z in range(-860, -150, 24)], 3.5, 'lane'); S.yol([(float(yatak(z)) - 42, z) for z in range(170, 880, 24)], 3.5, 'lane')   # yatak boyu
for a, r0, r1 in ((.95, 270, 690), (2.25, 260, 700), (4.35, 250, 690), (5.55, 240, 700), (3.05, 720, 930), (1.2, 700, 930), (5.0, 720, 930), (5.9, 690, 930), (2.6, 460, 900), (.15, 480, 920)):
    S.yol([(math.sin(a + .12 * math.sin(r / 90)) * r, -math.cos(a + .12 * math.sin(r / 90)) * r) for r in range(r0, r1, 40)], 3.5, 'lane')
S.meydan('kaze', 0, -18, 40, 31); S.meydan('pazar', 4, 186, 25, 20)
for ad, g, r, a, b in (('bati_kapi', 215, 900, 30, 24), ('dogu_kapi', 96, 900, 30, 24), ('kuzey_kapi', 29.5, 900, 28, 24)): q = cadde['%g' % g]; i = int(np.argmin(np.abs(np.hypot(*q.T) - r))); S.meydan(ad, *q[i], a, b)
for ad, a, r in (('kuyu1', 1.05, 262), ('kuyu2', 2.2, 258), ('kuyu3', 4.3, 250), ('kuyu4', 5.4, 246), ('cinar', 2.3, 462), ('zanaat', 1.35, 452), ('tas', 4.1, 470), ('kuzey', 5.7, 455), ('guney', 3.1, 715), ('dogu', 1.15, 700), ('bati', 4.75, 690)):
    p = np.concatenate([q[0] for q in S.YOL if q[2] == 'lane']); w = np.array([math.sin(a) * r, -math.cos(a) * r]); c = p[np.argmin(np.hypot(*(p - w).T))]; S.meydan(ad, *c, 17, 14)
for x, z, r in VAHA:
    if S.mes(x, z) < -8 + r * .0 or True: S.daire(x, z, r, 'vaha')
S.adalar()
for room, nm, x, z in (('academy', 's2_akademi', -170, 60), ('hospital', 's2_hastane', 130, -20), ('home_player', 's2_ev_oyuncu', 90, 130), ('inn', 's2_han', -40, 20), ('teahouse', 's2_lokanta', 30, 60), ('bbq', 's2_lokanta', -20, 120), ('ramen', 's2_lokanta', 20, 160), ('pharmacy', 's2_eczane', 70, -30), ('weapon_shop', 's2_silahci', -30, 170),
                       ('tailor', 's2_terzi', 30, 220), ('gamble', 's2_gazino', -60, 240), ('scrolls', 's2_arsiv', -70, -60), ('library', 's2_arsiv', -90, -90), ('secret_hq', 's2_karakol', 90, -130), ('contract_hall', 's2_karakol', -60, -20), ('puppet', 's2_kukla', -210, -60)): S.oda(room, nm, x, z)
# ---- kopruyle bagli kule kumeleri: Kazekage binasindan ve kule mahallelerinden zincir
MB = (3.2, 4.6); KB = []


def hub(e): k = KH[e[0]]; return np.array([e[1] - math.sin(e[3]) * k[0], e[2] - math.cos(e[3]) * k[0]]), k[1]


def merd(e, d):   # ince kulede merdiven basi
    if e[0] != 's2_ince_kule': return False
    a = (math.atan2(d[0] * math.cos(e[3]) - d[1] * math.sin(e[3]), d[0] * math.sin(e[3]) + d[1] * math.cos(e[3]))) % (2 * pi); return MB[0] - .3 < a < MB[1] + .3


def yon(x, z):   # en yakin sokaga bak
    return max(((S.mes(x + math.sin(a) * d, z + math.cos(a) * d) - d * .4, a) for d in (9, 15, 22, 30) for a in np.arange(0, 2 * pi, pi / 12)))[1]


def uzat(e, a0, sac, nm):
    h, r = hub(e[0] if isinstance(e[0], list) else e); k = KH[nm]
    for _ in range(60):
        a = a0 + R.uniform(-sac, sac); d = np.array([math.sin(a), math.cos(a)])
        if merd(e, d) or any(np.dot(q, d) > .5 for q in BAG.get(tuple(e[:3]), [])): continue
        L = R.uniform(10, 26); m = h + d * (r + k[1] + L); ya = yon(*m); x, z = m + np.array([math.sin(ya), math.cos(ya)]) * k[0]; y = [nm, round(float(x), 2), round(float(z), 2), round(float(ya), 4)]
        if merd(y, -d) or not S.dene(nm, x, z, ya, pay=.7): continue
        S.YAPI[-1] = y; BAG.setdefault(tuple(e[:3]), []).append(d); BAG.setdefault(tuple(y[:3]), []).append(-d); q = S.maske(*(h + d * (r + L / 2)), math.atan2(d[0], d[1]), -1.6, 1.6, -L / 2, L / 2); S.YASAK[q[0]] |= q[1]; KB.append([e[1], e[2], y[1], y[2]]); S.KOP.append((tuple(h), tuple(m))); return y
    return None


BAG = {}; SI = ['s2_ince_kule', 's2_omuzlu', 's2_halkali_kule']; kage = ['s2_kazekage', 0, -66, 0.]
for i, a in enumerate((.95, -.95, 1.75, -1.75, 2.6, -2.6)):
    e = uzat(kage, a, .35, SI[i % 3])
    for s in range(3):
        if e is None: break
        e = uzat(e, math.atan2(e[1], e[2] + 92) + R.uniform(-.7, .7), .9, SI[(i + s + 1) % 3])
for mi, (ad, x, z) in enumerate(MAH):
    if ad not in ('kule', 'carsi'): continue
    for j in range(5 if ad == 'kule' else 2):
        for _ in range(40):
            px, pz = x + R.uniform(-130, 130), z + R.uniform(-130, 130); ya = yon(px, pz)
            if S.dene('s2_ince_kule', px, pz, ya, pay=.7):
                S.YAPI[-1] = e = ['s2_ince_kule', round(px, 2), round(pz, 2), round(ya, 4)]
                for k in range(R.randint(2, 4)):
                    e = uzat(e, R.uniform(0, 6.28), 3.1, SI[(j + k) % 3])
                    if e is None: break
                break
for ad in ('kuyu1', 'kuyu3', 'cinar', 'tas', 'guney', 'dogu', 'bati', 'kuzey'): S.kule(ad, R.choice(['s2_basamakli', 's2_omuzlu']))
for ad in ('bati_kapi', 'dogu_kapi', 'kuzey_kapi'): S.kule(ad, 's2_han'); S.kule(ad, 's2_basamakli')   # kervansaray
S.evler(); S.arka(dict(carsi=.5, eski=.7, kule=.25, zanaat=.3, kubbe=.25, bahce=.04), 7000, 7.2)
# ---- esya: carsi tezgahlari, meydanlar, vaha, avlu
p = S.YOL[3][0]; cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; TZ = ['s2_esya_tezgah', 's2_esya_baharat', 's2_esya_kilimci', 's2_esya_tezgah', 's2_esya_kupler']; t = 62.; i = 0
while t < cum[-1] - 6:
    for yan in (-1, 1):
        c = np.array([np.interp(t, cum, p[:, 0]), np.interp(t, cum, p[:, 1])]); d = np.array([np.interp(t + 1, cum, p[:, 0]), np.interp(t + 1, cum, p[:, 1])]) - c; n = np.array([-d[1], d[0]]) / np.hypot(*d) * yan; q = c + n * 7.4
        if S.mes(*(c + n * 12)) < 4: S.ESY.append([TZ[(i * 3 + (yan > 0)) % 5], round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(-n[0], -n[1]), 3)])
    i += 1; t += R.uniform(4.6, 7.2)
for ad in ('kuyu1', 'kuyu2', 'kuyu3', 'kuyu4', 'tas', 'guney', 'dogu', 'bati', 'kuzey'): S.koy(ad, 's2_esya_kuyu', 0, 0); S.halka(ad, 's2_esya_bank', 5., 3, R.uniform(0, 2)); S.koy(ad, 's2_esya_kupler', 2.6, -1.4, 1.); S.koy(ad, 's2_esya_golgelik', -7, 4, .4)
for ad in ('cinar', 'kuyu2', 'guney'): S.AGAC.append(['date_palm_a', S.MEY[ad][0] + 7, S.MEY[ad][1] - 4, 1., 1.])
for j in range(6): S.koy('pazar', TZ[j % 5], -14 + j * 5.4, -13.5, 0); S.koy('pazar', TZ[(j + 2) % 5], -14 + j * 5.4, 13.5, pi)
S.koy('zanaat', 's2_esya_araba', -4, 1, .5); S.koy('zanaat', 's2_esya_insaat', 5, -4, 1.); S.koy('zanaat', 's2_esya_odun', -8, -5, .2)
for ad in ('bati_kapi', 'dogu_kapi', 'kuzey_kapi'): S.koy(ad, 's2_esya_araba', 14, 12, .4); S.koy(ad, 's2_esya_araba', -14, 12, 2.); S.koy(ad, 's2_esya_golgelik', 17, -11, .1); S.koy(ad, 's2_esya_sandik', 12, -13, 1.); S.koy(ad, 's2_esya_kupler', -15, -10, 2.)
S.koru(dict(vaha=['date_palm_a', 'palm_oasis_a', 'palm_oasis_b', 'date_palm_a']), 10.)
for x, z, r, tur in S.KOR:   # vaha tabani: tarlalar, kuyu, ot; kaya dibi: calilar
    if tur == 'vaha':
        if R.random() < .5: S.ESY.append(['s2_esya_kuyu', round(x, 1), round(z, 1), R.uniform(0, 3)])
        for _ in range(60):
            a, d = R.uniform(0, 6.28), (r - 3) * math.sqrt(R.random()); q = (round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1))
            if S.mes(*q) < -1.5: S.AGAC.append([R.choice(['gc_wind_oasis_grass', 'gc_wind_oasis_grass', 'gc_wind_shrub_a', 'flora_shrub_a', 'gc_wind_succulent_a']), *q, round(a, 2), round(R.uniform(1.6, 3.), 2)])
    else:
        for _ in range(12):
            a, d = R.uniform(0, 6.28), r * R.uniform(.7, 1.02); q = (round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1))
            if S.mes(*q) < -1.5: S.AGAC.append([R.choice(['gc_wind_shrub_a', 'gc_wind_shrub_b', 'gc_wind_tumble_twigs', 'gc_wind_succulent_b']), *q, round(a, 2), round(R.uniform(1.5, 2.6), 2)])
S.avlu_agac(dict(bahce=['date_palm_a', 'palm_oasis_b'], kubbe=['palm_oasis_a'], eski=['palm_oasis_b'], kule=['date_palm_a'], zanaat=['palm_oasis_a']), dict(bahce=.5, kubbe=.16, eski=.12, kule=.1, zanaat=.08), 260, 3.2)
AV = list(AVL); S.avlu_esya(dict(carsi=['s2_esya_sandik', 's2_esya_kupler', 's2_esya_golgelik'], eski=['s2_esya_camasir', 's2_esya_saksilar', 's2_esya_golgelik', 's2_esya_kupler'], kule=['s2_esya_golgelik', 's2_esya_bank', 's2_esya_saksilar'], zanaat=['s2_esya_insaat', 's2_esya_odun', 's2_esya_araba', 's2_esya_sandik'], kubbe=['s2_esya_camasir', 's2_esya_ot_sergi', 's2_esya_kuyu', 's2_esya_golgelik'], bahce=['s2_esya_ot_sergi', 's2_esya_saksilar', 's2_esya_golgelik', 's2_esya_camasir']), dict(carsi=.8, eski=.7, kule=.6, zanaat=.8, kubbe=.6, bahce=.5), 1500, 2.2)
S.yaz(baglar=KB)
f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]   # y = kuzey
json.dump(dict(cadde={k: f(v) for k, v in cadde.items()}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL if t != 'road'] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 8), z + b * k * math.cos(i * pi / 8)) for i in range(17)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 26 else (.35, .75))]), open(KOK + 'godot/data/world/suna_yol.json', 'w'), separators=(',', ':'))
