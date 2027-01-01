"""TANIGAKURE (resmi kaynak yok; kanon tarif: Nehirler ulkesi, derin vadide gizli koy): kuzeyden guneye derin nehir yarigi, iki yakada kat kat tas teraslar, yuksek kopruler, su carklari, kaya kulesi selaleleri."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('tani'); RY = 400
MAH = [('merkez', 90, 0), ('merkez', -120, 40), ('merkez', 110, 140), ('merkez', -90, -130)] + [(('ev', 'bahce', 'ev')[i % 3], 280 * math.sin(i * .63), 280 * math.cos(i * .63)) for i in range(10)]
OL = dict(merkez=(5600, 3.2, 'lane'), ev=(8000, 3., 'lane'), bahce=(13000, 2.4, 'path')); EV = dict(merkez=['tn_ev_c', 'tn_ev_a', 'tn_ev_b', 'tn_kucuk'], ev=['tn_ev_a', 'tn_ev_b', 'tn_kucuk', 'tn_ev_c'], bahce=['tn_ev_b', 'tn_kucuk'])
ARA = dict(merkez=(2., 6., 3, 10., 2., .12), ev=(4., 11., 3, 13., 2.6, .2), bahce=(10., 22., 2, 22., 4., .35))
S = Sehir('tani', RY, FP, MAH, OL, EV, ARA, 73, dalga=12., RK=dict(zemin=(150, 160, 110), yol=(190, 175, 140), merkez=(90, 140, 130), ev=(110, 150, 140), bahce=(140, 150, 120), dis=(110, 120, 85), dolu=(150, 145, 120)))
R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
NEH = [(-900, -1120), (-640, -860), (-470, -640), (-330, -470), (-190, -330), (-40, -200), (0, -70), (-30, 60), (20, 190), (90, 320), (110, 470), (150, 640), (150, 1000)]; dn, _ = A.uzak(egri(NEH, 10.))
f = np.clip((dn - 46) / 92 + .5 * A.gur(130, 2) + .18 * A.gur(44, 3), 0, 4); t = f - np.floor(f); A.H += 6. * (np.floor(f) + ss(.42, .58, t)) * (1 - ss(400, 520, D))
KUL = ((-300, 190, 40, 46), (255, -250, 46, 52), (330, 120, 32, 38), (-330, -110, 30, 34))
for x, z, r, b in KUL: A.plato(np.hypot(X - x, Z - z) - r + 11 * A.gur(32, 30), b, 5.)
OM = []


def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))


S.sabit('tn_salon', 110, -70, 0, 4, fp=[-15.5, 15.5, 18, 2], yaz=False, on=8); YER = dict(stadium=[-220, 290], training=[235, 250], lookout=[-170, -250])
S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol([(110, -50), (105, 10), (110, 80), (150, 170), (170, 260), (210, 380)], 6., 'street'); yol([(105, 10), (30, 0), (-60, 10), (-140, 30), (-220, 70), *kapi_yolu(258.6, 320, 900)], 6., 'street')
yol([(105, 10), (180, -40), (190, -140), (140, -250), *kapi_yolu(13.9, 330, 900)], 6., 'street'); yol([(-60, 10), (-80, -80), (-100, -170), (-200, -200)], 4.2, 'lane'); yol([(-60, 10), (-80, 110), (-60, 210), (-40, 330)], 4.2, 'lane')
yol([(110, 80), (40, 110), (-30, 120), (-80, 110), (-170, 130), (-250, 120)], 4.2, 'lane'); yol([(150, 170), (240, 170), (290, 200)], 3.4, 'lane'); yol([(180, -40), (260, -30), (350, -40)], 4.2, 'lane')
yol([(190, -140), (100, -170), (80, -200)], 3.4, 'lane'); yol([(-60, 210), (30, 250), (130, 240)], 3.4, 'lane'); yol([(-140, 30), (-160, -80), (-240, -60)], 3.4, 'lane')
A.yollar(OM, 24.); GEC = A.dere(NEH, 13., -14.5, -10., 6.); A.govde(); SEL = []
for x, z, _, _ in KUL:   # kaya kulelerinden dokulen sular
    u = np.array([-x, -z]) / math.hypot(x, z); rr = np.arange(0, 90, 2.); hh = A.al(A.H, x + u[0] * rr, z + u[1] * rr); k = np.nonzero(hh < hh[0] * .6)[0]
    if not len(k): continue
    r1 = rr[k[0]]; t = float(hh[max(k[0] - 4, 0)]); b = float(hh[min(k[0] + 6, len(rr) - 1)])
    SEL.append([[round(float(x + u[0] * r), 1), round(float(z + u[1] * r), 1), round(y, 1), 6.] for r, y in ((r1 - 16, t + .5), (r1 - 2, t + .5), (r1 + 4, t - 4), (r1 + 7, (t + b) / 2), (r1 + 9, b + .4), (r1 + 18, b + .3))])
S.meydan('ana', 108, 0, 24, 16); S.meydan('pazar', -82, 108, 18, 14); S.meydan('m1', 152, 172, 13, 11); S.meydan('m2', -142, 32, 13, 11); S.meydan('m3', 190, -140, 12, 10); S.adalar()
odalar(S, {**standart_oda('tn', 'ev_a', 'ev_c', 'kucuk', 'ev_b', 110, 50, .9), 'academy': ('tn_akademi', -120, 70), 'contract_hall': ('tn_ev_b', -130, -110), 'secret_hq': ('tn_ev_b', 240, -60), 'gamble': ('tn_ev_c', -100, 150), 'weapon_shop': ('tn_ev_c', -60, 80)})
S.kule('m1', 'tn_kule'); S.kule('m2', 'tn_kule'); S.kule('m3', 'tn_kule'); S.evler(); S.arka(dict(merkez=.5, ev=.32, bahce=.07), 3000, 9.5)
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -9, 0)
for ad in ('m1', 'm2', 'm3'): S.halka(ad, 'bench_red', 4., 3, R.uniform(0, 2))
KAY = []; P = egri(NEH, 10.)
for zz in (-110, 40, 150, 265):   # kiyi carklari
    i = int(np.argmin(np.abs(P[:, 1] - zz))); d = P[i + 1] - P[i - 1]; d = d / np.hypot(*d); n = np.array([d[1], -d[0]]); q = P[i] + n * 24
    if S.mes(*q) < -8: kazik(A, KAY, 'tn_cark', *q, math.atan2(-d[0], -d[1]), 1.)
kiyi_kaya(S, A, KAY, NEH, 18., 240, olc=(1., 2.8)); lambalar(S, 'stone_toro', 32.)
n1 = cali(S, A, 520, AG, lambda x, z, h, e: math.hypot(x, z) < 420 and e < .5, (1.1, 1.8), 11.); n2 = cali(S, A, 900, CAL, lambda x, z, h, e: math.hypot(x, z) < 450 and e < 1.5, (.7, 1.5), 6.)
n3 = cali(S, A, 800, AG, lambda x, z, h, e: 410 < math.hypot(x, z) < 850 and e < .6, (1.5, 2.5), 16.); print(n1, n2, n3, 'selale', len(SEL))
bitir(S, A, 'tani', 870, ['tn_salon', 110, -70, 0], GEC, YER, KAY, gm='tn_kopru', selale=SEL)
