"""KUSAGAKURE (refs/koyler/kusagakure.png): agaclarin icinde seyrek krem evler; ortadan kivrilan kayalik dere + ahsap kopruler, toprak yollar, saat kuleli konak,
bambu koruluklari, dev kirmizi mantarlar, gozcu kuleleri."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('kusa'); RY = 440; FP['mantar'] = [-9, 9, 9, 9]
MAH = [('merkez', 0, 0), ('merkez', 20, 130), ('merkez', 150, 10)] + [(('ev', 'bahce')[i % 2], 290 * math.sin(i * .63), 290 * math.cos(i * .63)) for i in range(10)]
OL = dict(merkez=(7000, 3.4, 'lane'), ev=(10500, 3., 'path'), bahce=(17000, 2.4, 'path')); E_ = ['ks_ev_a', 'ks_ev_b', 'ks_ev_c', 'ks_ev_d', 'ks_kucuk', 'ks_kule_ev']
EV = dict(merkez=E_, ev=['ks_ev_a', 'ks_ev_b', 'ks_ev_c', 'ks_kucuk', 'ks_ev_d'], bahce=['ks_ev_b', 'ks_ev_d', 'ks_kucuk', 'ks_ev_a']); ARA = dict(merkez=(4., 10., 3, 12., 2.4, .2), ev=(7., 16., 3, 18., 3., .3), bahce=(14., 30., 2, 30., 4., .4))
S = Sehir('kusa', RY, FP, MAH, OL, EV, ARA, 31, dalga=14., RK=dict(zemin=(120, 160, 90), yol=(180, 150, 110), merkez=(220, 200, 150), ev=(200, 170, 130), bahce=(180, 190, 130), dis=(80, 120, 70), dolu=(100, 140, 80))); R = S.R; A = Arazi(S)
# ---- kabartma: yumusak tepeler, disarida ormanli sirt
A.H += 3.2 * ss(60, 200, A.D) * (A.gur(150, 3) + .5 * A.gur(60, 4)) + 16 * ss(430, 640, A.D) * (1.1 + A.gur(170, 8))
MZ = -70.; S.sabit('ks_salon', 0, MZ, 0, 5, fp=[-18, 18, 18, 1], yaz=False, on=8)
YER = dict(stadium=[-300, 250], training=[255, -235], lookout=[230, 205]); S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
OM = []
def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))
yol([(0, -60), (30, -30), (60, 30), (40, 110), (58, 200), (20, 300), *kapi_yolu(185.1, 420, 900)], 6.5, 'street'); yol([(0, -50), (70, -70), (150, -110), *kapi_yolu(27.5, 300, 900)], 5., 'street'); yol([(60, 30), (160, 60), (230, 130), *kapi_yolu(133.4, 340, 900)], 5., 'street')
yol([(0, -50), (-70, -40), (-150, -10), (-240, 30), (-330, 10), (-400, 60)], 4.2, 'lane'); yol([(40, 110), (-40, 130), (-130, 150), (-220, 170), (-320, 170)], 4.2, 'lane'); yol([(-70, -40), (-110, -140), (-90, -240), (-160, -330)], 4.2, 'lane'); yol([(150, -110), (120, -220), (160, -330)], 3.4, 'lane'); yol([(160, 60), (270, 20), (380, 10)], 4.2, 'lane'); yol([(20, 300), (-80, 310), (-170, 370)], 3.4, 'lane'); yol([(58, 200), (150, 250), (200, 340)], 3.4, 'lane')
D1 = [(-620, -700), (-430, -560), (-300, -420), (-220, -300), (-170, -190), (-150, -90), (-60, 40), (-30, 70), (-30, 180), (-70, 260), (-20, 360), (-90, 460), (-60, 620), (-140, 800)]
A.yollar(OM, 18.); GEC = A.dere(D1, 7., -8.5, -6.8, 6.); A.H -= 1.4 * (1 - ss(14, 34, A.uzak(egri(D1, 12.))[0])) * (1 - ss(-6, -2.5, A.YM)); A.govde()
S.meydan('ana', 4, -42, 24, 17); S.meydan('pazar', 48, 80, 19, 16); S.meydan('m1', -235, 30, 13, 11); S.meydan('m2', 160, 60, 14, 12); S.meydan('m3', -130, 150, 13, 11); S.meydan('m4', -90, -240, 13, 11)
KAY = []; MAN = []
for x, z, s in ((-110, -300, 1.5), (120, -165, 1.8), (330, -120, 1.5), (-340, -120, 1.7), (-290, 100, 1.2), (320, 250, 1.6), (-190, 320, 1.4), (90, 380, 1.5), (215, -380, 2.), (-30, -420, 2.1), (-480, -200, 2.2), (470, 80, 2.), (-440, 380, 2.1), (360, -420, 2.2), (520, -270, 2.3)):
    nm = 'ks_mantar'
    if S.mes(x, z) > -5: continue
    S.daire(x, z, 12, 'mantar'); kazik(A, KAY, nm, x, z, R.uniform(0, 6), s * .72)
BAM = []
for x, z, r in ((-190, -60, 26), (-250, -200, 30), (60, -150, 18), (285, -40, 24), (-330, 60, 26), (300, 120, 22), (-30, 230, 18), (120, 190, 16), (-180, 230, 22), (30, -330, 28), (-400, -40, 30)): S.daire(x, z, r, 'bambu')
S.adalar(); odalar(S, {**standart_oda('ks', 'ev_c', 'ev_a', 'kucuk', 'ev_b', 30, 0), 'secret_hq': ('ks_ev_b', 220, -150), 'contract_hall': ('ks_ev_b', -120, -200)}); S.kule('m2', 'ks_kule_ev'); S.kule('pazar', 'ks_gozcu'); S.kule('m1', 'ks_gozcu'); S.kule('m4', 'ks_kule_ev')
S.evler(); S.arka(dict(merkez=.3, ev=.2, bahce=.06), 2500, 10.); S.koy(None, 'ks_sundurma', 42, -74, 0.)
for ad in ('m1', 'm2', 'm3', 'm4'): S.halka(ad, 'bench_red', 4.2, 3, R.uniform(0, 2))
TZ = ['konoha_market_stall_a', 'konoha_market_stall_b']
S.TZ = TZ
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -11, 0)
lambalar(S, 'street_lamp', 34.)
for x, z, b, t in S.KOR:
    if t != 'bambu': continue
    for _ in range(int(b * 1.1)):
        a, d = R.uniform(0, 6.28), b * math.sqrt(R.uniform(0, 1)); q = (x + d * math.sin(a), z + d * math.cos(a))
        if S.mes(*q) < -2.5 and A.h(*q) > -2: S.AGAC.append(['flora_bambu_' + R.choice('ABC'), round(q[0], 1), round(q[1], 1), round(R.uniform(0, 6), 2), round(R.uniform(1.6, 2.5), 2)])
kiyi_kaya(S, A, KAY, D1, 11., 260); n1 = cali(S, A, 1500, AG, lambda x, z, h, e: math.hypot(x, z) < 450 and e < .5 and R.random() < (.35 if math.hypot(x, z + 20) < 90 else .9), (1.1, 1.9), 11.)
n2 = cali(S, A, 900, CAL, lambda x, z, h, e: math.hypot(x, z) < 450, (.7, 1.4), 6.)
n3 = cali(S, A, 1000, AG + ['tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c'] if 0 else AG, lambda x, z, h, e: 440 < math.hypot(x, z) < 850, (1.9, 3.2), 17.); print(n1, n2, n3)
bitir(S, A, 'kusa', 870, ['ks_salon', 0, MZ, 0], GEC, YER, KAY, gm='ks_kopru')
