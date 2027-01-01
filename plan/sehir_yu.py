"""YUGAKURE (refs/koyler/yugagakure.png): iki yani yuksek duz tepeli ucurumlarla cevrili vadide kaplica kasabasi; tas doseli meydanin kuzeyinde dev 忍 kapisi,
kapinin otesinde alcalan ve icinden dere kivrilan vadi, citli teraslar."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('yu'); RY = 430
MAH = [('merkez', 0, 20), ('merkez', 110, 60), ('merkez', -110, 60), ('merkez', 0, 170)] + [(('ev', 'bahce', 'ev')[i % 3], 300 * math.sin(i * .63), 300 * math.cos(i * .63) + 40) for i in range(10)]
OL = dict(merkez=(6000, 3.4, 'lane'), ev=(8500, 3., 'lane'), bahce=(14000, 2.4, 'path')); EV = dict(merkez=['yu_ev_a', 'yu_ev_c', 'yu_ev_b', 'yu_han', 'yu_kucuk', 'yu_ev_c'], ev=['yu_ev_a', 'yu_ev_b', 'yu_ev_c', 'yu_kucuk', 'yu_han'], bahce=['yu_ev_b', 'yu_kucuk', 'yu_ev_a']); ARA = dict(merkez=(2.5, 7., 3, 10., 2., .12), ev=(5., 12., 3, 14., 2.6, .2), bahce=(10., 22., 2, 22., 3.6, .35))
S = Sehir('yu', RY, FP, MAH, OL, EV, ARA, 83, dalga=12., RK=dict(zemin=(150, 170, 110), yol=(205, 190, 160), merkez=(220, 140, 100), ev=(210, 160, 120), bahce=(190, 180, 130), dis=(110, 130, 90), dolu=(140, 150, 105)), alan=lambda x, z: z > -150 + 18 * np.sin(x / 60)); R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
KG = [kapi_yolu(g, 260, 1000, 12.) for g in (259.9, 72.4, 186.9)]; aciklik = np.minimum.reduce([A.uzak(p)[0] for p in KG])
# ---- vadi: kuzeye dogru iki basamak iner
A.H += -13 * ss(-165, -190, Z + 12 * np.sin(X / 60)) - 9 * ss(-300, -360, Z + 20 * A.gur(90, 3)); A.H += 5. * ss(60, 72, X + .25 * Z + 18 * A.gur(70, 21)) * ss(-150, -120, Z) * (1 - ss(400, 520, D)) - 3.5 * ss(-70, -82, X - .2 * Z + 18 * A.gur(70, 22)) * ss(-150, -120, Z) * (1 - ss(400, 520, D))
dere_ = [(-900, -560), (-640, -470), (-420, -420), (-230, -330), (-60, -390), (90, -300), (230, -360), (330, -470), (280, -620), (400, -900)]; dd = A.uzak(egri(dere_, 10.))[0]
# ---- ucurum halkasi: duz tepeli masalar, kuzeyde vadi agzi acik
gor = np.abs(X - 40 + .12 * Z) ; hlk = D + 46 * A.gur(150, 5) + 14 * A.gur(42, 6); kuz = (Z < -120); ic_ = np.where(kuz, 330 + 0 * D, 452); m = ss(ic_ - 8, ic_ + 8, hlk); acik_k = np.where(kuz, ss(85, 110, dd + 16 * A.gur(50, 7)), 1.); acik_g = ss(26, 48, aciklik + 8 * A.gur(40, 8)); boy = 46 + 10 * np.sign(A.gur(210, 9)); m = m * acik_k * acik_g; A.H = A.H * (1 - m) + boy * m
m2 = ss(560, 580, hlk) * acik_k * acik_g; A.H += 20 * m2
for x, z, r, b in ((185, -330, 44, 40), (-150, -520, 60, 52), (120, -560, 46, 44), (-330, -290, 40, 36)): A.plato(np.hypot(X - x, Z - z) - r + 12 * A.gur(34, 30), b, 6.)
OM = []
def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))
KAPI = (0., -118.); S.sabit('yu_salon', 0, 92, pi, 4, fp=[-16, 16, 18, 1], yaz=False, on=8); YER = dict(stadium=[235, 255], training=[-230, 250], lookout=[190, -90]); S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol([(0, -60), (0, -118), (4, -160), (-30, -230), (-60, -300), (-40, -420), (-100, -560), (-60, -760)], 6.5, 'street'); yol([(0, 70), (-50, 80), (-60, 130), (-20, 200), (10, 280), *kapi_yolu(186.9, 360, 900)], 6.5, 'street'); yol([(-60, -20), (-150, 0), (-240, 20), *kapi_yolu(259.9, 320, 900)], 5., 'street'); yol([(60, -20), (150, -30), (240, -60), *kapi_yolu(72.4, 330, 900)], 5., 'street')
yol([(0, 70), (50, 80), (60, 130), (-20, 200)], 4.2, 'lane'); yol([(60, 130), (150, 120), (250, 130), (340, 90)], 4.2, 'lane'); yol([(-60, 130), (-150, 130), (-250, 140), (-340, 110)], 4.2, 'lane'); yol([(10, 280), (110, 280), (150, 340)], 3.4, 'lane'); yol([(10, 280), (-90, 300), (-150, 360)], 3.4, 'lane'); yol([(150, -30), (150, 120)], 3.4, 'lane'); yol([(-150, 0), (-150, 130)], 3.4, 'lane')
# ---- kaplicalar: duzlenmis yerde tas cevrili buhar tuten havuzlar
ONS = [(-2, -30, 0., '_kaya'), (-112, -88, .3, ''), (115, -88, -.4, '_kaya'), (102, 190, 2.8, ''), (-98, 215, 3.3, '_kaya'), (205, 72, -1.4, ''), (-205, 76, 1.5, '_kiyi')]
A.yollar(OM, 24.)
for x, z, ya, t in ONS: k = ss(27, 16, np.hypot(X - x, Z - z)); A.H = A.H * (1 - k) + float(A.H[np.hypot(X - x, Z - z) < 8].mean()) * k
GEC = A.dere(dere_, 16., -27.5, -24.2, 12.); A.govde()
S.meydan('ana', 0, -30, 62, 52); S.meydan('pazar', -60, 132, 17, 14); S.meydan('m1', 150, 122, 13, 11); S.meydan('m2', -150, 132, 13, 11); S.meydan('m3', 10, 282, 14, 12)
KAY = []; kazik(A, KAY, 'yu_kapi', *KAPI, 0., 1.6); S.daire(KAPI[0], KAPI[1], 18, 'kapi')
for x, z, ya, t in ONS: S.sabit('onsen', x, z, ya, 1., fp=[-7.6, 12.4, 10.6, 12.], yaz=False); KAY.append(['rural_onsen' + t, x, z, ya, 1., 1.])
S.adalar(); odalar(S, {**standart_oda('yu', 'han', 'ev_c', 'kucuk', 'ev_b', 0, 30), 'scrolls': ('yu_ev_b', -120, -40), 'library': ('yu_ev_b', 120, -40), 'secret_hq': ('yu_ev_b', 220, 20), 'contract_hall': ('yu_ev_b', -220, 20)}); S.kule('ana', 'yu_kule'); S.kule('m1', 'yu_kule'); S.kule('m2', 'yu_kule')
for x, z, ya, nm in ((-66, 6, pi / 2, 'yu_ev_a'), (-64, -30, pi / 2, 'yu_ev_c'), (68, 10, -pi / 2, 'yu_ev_b'), (72, -38, -pi / 2, 'yu_ev_c')): S.dene(nm, x, z, ya, pay=.2)
S.evler(); S.arka(dict(merkez=.45, ev=.3, bahce=.07), 3000, 9.5)
for i in range(26):   # kapinin iki yaninda teras citi
    for s in (-1, 1):
        x = s * (24 + i * 12); z = -138 + 18 * 0 * x
        if abs(x) < 330 and S.mes(x, z) < -3 and A.h(x, z) > -6: KAY.append(['yu_cit', round(x, 1), z, 0., 1., 1.])
for j in range(5): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -12 + j * 6, -10, 0)
for dx, dz in ((-42, -8), (-40, 12), (40, 20), (36, -36)): S.koy('ana', 'yu_cardak', dx, dz, R.uniform(-.3, .3))
S.halka('ana', 'bench_red', 34, 6, .4, True)
lambalar(S, 'stone_toro', 30.)
n1 = cali(S, A, 700, AG, lambda x, z, h, e: math.hypot(x, z) < 440 and e < .5 and z > -145, (1.1, 1.8), 11.); n2 = cali(S, A, 700, CAL, lambda x, z, h, e: math.hypot(x, z) < 560 and e < 1., (.7, 1.4), 6.); n3 = cali(S, A, 2600, AG, lambda x, z, h, e: (math.hypot(x, z) > 440 or z < -150) and math.hypot(x, z) < 850 and e < .6, (1.5, 2.6), 11.); print(n1, n2, n3)
bitir(S, A, 'yu', 870, ['yu_salon', 0, 92, round(pi, 4)], GEC, YER, KAY, gm='yu_kopru')
