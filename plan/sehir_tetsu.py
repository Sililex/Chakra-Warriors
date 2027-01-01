"""DEMIR KALESI (refs/tetsu): kar altinda samuray kalesi; yuksek tas platoda surlu ic kale + zirve salonu, guneyde dis surun icinde kasaba, ufukta Uc Kurt kayalari, sivri karli daglar."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('tetsu'); RY = 460; KAP = (171.3, 111.2)
MAH = [('merkez', 0, 90), ('merkez', 110, 110), ('merkez', -110, 110), ('merkez', 0, 210)] + [(('ev', 'ev', 'bahce')[i % 3], 320 * math.sin(i * .57), 320 * math.cos(i * .57) + 30) for i in range(11)]
OL = dict(merkez=(6000, 3.6, 'lane'), ev=(8000, 3.2, 'lane'), bahce=(13000, 2.6, 'path')); EV = dict(merkez=['tt_ev_a', 'tt_ev_b', 'tt_uzun', 'tt_kucuk'], ev=['tt_ev_a', 'tt_uzun', 'tt_ev_b', 'tt_kucuk'], bahce=['tt_ev_a', 'tt_kucuk'])
ARA = dict(merkez=(3., 6., 3, 10., 2., .08), ev=(4., 10., 3, 13., 2.4, .15), bahce=(10., 20., 2, 22., 3.6, .3))
S = Sehir('tetsu', RY, FP, MAH, OL, EV, ARA, 97, dalga=5., RK=dict(zemin=(212, 218, 228), yol=(170, 174, 184), merkez=(80, 84, 100), ev=(100, 104, 118), bahce=(130, 132, 142), dis=(150, 158, 172), dolu=(185, 192, 204)))
R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
KG = [kapi_yolu(g, 260, 1000, 8.) for g in KAP]; acik = ss(24, 48, np.minimum.reduce([A.uzak(p)[0] for p in KG]) + 8 * A.gur(40, 8)); A.H += 3 * A.gur(120, 2) * ss(120, 260, D)
MZ = -150.; A.plato(np.maximum(np.abs(X) - 118, np.abs(Z - MZ + 10) - 92) + 4 * A.gur(40, 3), 20., 4., False)
hlk = D + 50 * A.gur(150, 5) + 16 * A.gur(44, 6); m = ss(490, 520, hlk) * acik; A.H += m * (30 + 54 * (1 - np.abs(A.gur(90, 9))) ** 2 + 26 * A.gur(50, 10) * ss(540, 600, hlk))
OM = []


def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))


S.sabit('tt_salon', 0, MZ, 0, 4, fp=[-26, 26, 35, 8], yaz=False, on=8); YER = dict(stadium=[-300, 190], training=[76, -108], lookout=[330, -150])
S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 24, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol([(0, MZ + 14), (0, -70), (0, 30), (0, 130), (10, 240), (30, 330), *kapi_yolu(171.3, 420, 900, 8.)], 8., 'street'); yol([(0, 130), (110, 130), (220, 110), *kapi_yolu(111.2, 330, 900, 8.)], 6., 'street'); yol([(0, 130), (-110, 130), (-220, 110), (-360, 60)], 6., 'street')
yol([(-230, 30), (-110, 34), (0, 30), (110, 34), (230, 10), (340, -60)], 4.4, 'lane'); yol([(110, 34), (110, 130), (120, 240)], 4.4, 'lane'); yol([(-110, 34), (-110, 130), (-120, 240)], 4.4, 'lane')
yol([(-200, 260), (-120, 240), (10, 240), (120, 240), (240, 230)], 4.4, 'lane'); yol([(-220, 110), (-230, 30), (-220, -80), (-190, -200)], 3.6, 'lane'); yol([(220, 110), (230, 10), (210, -100), (190, -210)], 3.6, 'lane')
yol([(120, 240), (130, 350)], 3.6, 'lane'); yol([(-120, 240), (-110, 360)], 3.6, 'lane'); A.yollar(OM, 30.); A.govde(); KAY = []
for x0, z0, x1, z1, ya in ((-112, -234, 112, -234, 0.), (-112, -76, 112, -76, 0.), (-112, -234, -112, -76, pi / 2), (112, -234, 112, -76, pi / 2)):   # ic kale surlari
    n = int(round(math.hypot(x1 - x0, z1 - z0) / 20.4))
    for i in range(n):
        x, z = x0 + (x1 - x0) * (i + .5) / n, z0 + (z1 - z0) * (i + .5) / n
        if not (abs(x) < 16 and z > -100): kazik(A, KAY, 'tt_sur', x, z, ya, 1.02)
kazik(A, KAY, 'tt_kapi', 0, -76, 0., 1.)
for k in range(128):   # dis sur: iki kapi acik
    b = 2 * pi * (k + .5) / 128
    if min(abs(math.remainder(math.degrees(b) - g, 360)) for g in KAP) > 3.6: kazik(A, KAY, 'tt_sur', 452 * math.sin(b), -452 * math.cos(b), -b, 1.13)
for g in KAP: a = math.radians(g); kazik(A, KAY, 'tt_kapi', 450 * math.sin(a), -450 * math.cos(a), -a, 1.25)
kazik(A, KAY, 'tt_kurt', -40, -700, 0., 1.45)
S.meydan('ana', 0, 130, 30, 20); S.meydan('pazar', 110, 130, 18, 15); S.meydan('m1', -110, 130, 15, 13); S.meydan('m2', 10, 240, 15, 13); S.meydan('ic', 0, -104, 26, 16); S.adalar()
odalar(S, {**standart_oda('tt', 'uzun', 'ev_b', 'kucuk', 'uzun', 0, 110, 1.), 'scrolls': ('tt_ev_b', -160, 60), 'library': ('tt_ev_b', 160, 60), 'secret_hq': ('tt_uzun', 250, 40), 'contract_hall': ('tt_uzun', -260, 40)})
S.kule('ana', 'tt_kule'); S.kule('m1', 'tt_kule'); S.kule('m2', 'tt_kule'); [kazik(A, KAY, 'tt_kule', sx * 106, z, 0., 1.) for sx in (-1, 1) for z in (-228, -92)]; S.evler(); S.arka(dict(merkez=.5, ev=.34, bahce=.08), 3200, 9.5)
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -10, 0)
for ad in ('m1', 'm2'): S.halka(ad, 'bench_red', 5., 3, .3)
S.halka('ana', 'stone_toro', 15., 8, .2, True); lambalar(S, 'stone_toro', 28.); PN = ['pine_snow_a', 'pine_snow_b', 'pine_snow_c']
n1 = cali(S, A, 420, PN, lambda x, z, h, e: math.hypot(x, z) < 440 and e < .4, (1.1, 1.9), 12.)
n3 = cali(S, A, 1300, PN, lambda x, z, h, e: 470 < math.hypot(x, z) < 860 and e < .7 and math.hypot(x + 40, z + 700) > 130, (1.5, 2.8), 14.); print(n1, n3)
bitir(S, A, 'tetsu', 870, ['tt_salon', 0, MZ, 0], [], YER, KAY)
