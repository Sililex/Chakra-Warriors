"""SHIMOGAKURE (refs/koyler/shimogakure.png): karli vadi; kuzeyde tas teraslar ustunde kademeli konak, guneye inen teraslarda koyu ahsap evler, doguda derin dere yarigi
+ kopruler, batida ucurum, guneybatida torii + kopru, ufukta pence kollu dev buz agaci."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('shimo'); RY = 400
MAH = [('merkez', 0, 0), ('merkez', -110, 30), ('merkez', 60, 130), ('merkez', -40, 180)] + [(('ev', 'ev', 'bahce')[i % 3], 280 * math.sin(i * .63), 280 * math.cos(i * .63)) for i in range(10)]
OL = dict(merkez=(6000, 3.4, 'lane'), ev=(8000, 3., 'lane'), bahce=(13000, 2.4, 'path')); EV = dict(merkez=['sm_ev_a', 'sm_ev_c', 'sm_ev_b', 'sm_uzun', 'sm_kule', 'sm_kucuk'], ev=['sm_ev_a', 'sm_ev_b', 'sm_uzun', 'sm_kucuk', 'sm_ev_c'], bahce=['sm_ev_b', 'sm_kucuk', 'sm_uzun']); ARA = dict(merkez=(2.5, 7., 3, 10., 2.2, .12), ev=(4., 11., 3, 13., 2.6, .2), bahce=(10., 22., 2, 22., 4., .35))
S = Sehir('shimo', RY, FP, MAH, OL, EV, ARA, 91, dalga=12., RK=dict(zemin=(215, 222, 232), yol=(180, 184, 192), merkez=(130, 120, 115), ev=(150, 140, 130), bahce=(165, 160, 150), dis=(160, 170, 185), dolu=(190, 198, 210))); R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
KG = [kapi_yolu(g, 260, 1000, 12.) for g in (233.8, 44.3)]; aciklik = np.minimum.reduce([A.uzak(p)[0] for p in KG])
f = np.clip((170 - Z) / 95 + .55 * A.gur(130, 2) + .2 * A.gur(45, 3), 0, 5); t = f - np.floor(f); A.H += 5. * (np.floor(f) + ss(.42, .58, t)) * (1 - ss(380, 540, D))
KX, KZ = 10., -150.; duz = 1 - ss(62, 80, np.hypot(X - KX, (Z - KZ + 24) / .9) + 7 * A.gur(30, 4)); A.H = A.H * (1 - duz) + 40. * duz
hlk = D + 40 * A.gur(140, 5) + 12 * A.gur(38, 6); acik_g = ss(24, 46, aciklik + 8 * A.gur(40, 8)); bati = ss(-60, 60, -X + 80 * A.gur(160, 11)); ic_ = 415 - 55 * bati; m = ss(ic_ - 9, ic_ + 9, hlk) * acik_g; boy = 44 + 14 * A.gur(120, 9); A.H = A.H * (1 - m) + np.maximum(boy, A.H + 10) * m
m2 = ss(560, 600, hlk) * acik_g; A.H += 30 * m2 * (1 + A.gur(90, 10))
OM = []
def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))
S.sabit('sm_salon', KX, KZ, 0, 3, fp=[-31, 31, 41, 3], yaz=False, on=6); YER = dict(stadium=[-215, 190], training=[100, 265], lookout=[-215, -60]); S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol([(KX, KZ + 14), (6, -70), (-30, 0), (10, 70), (-20, 140), (-90, 190), (-170, 260) if 0 else (-120, 250), *kapi_yolu(233.8, 400, 900)], 6.5, 'street'); yol([(-30, 0), (60, -20), (130, -60), (180, -130), *kapi_yolu(44.3, 320, 900)], 5., 'street')
yol([(-30, 0), (-110, 10), (-190, -10), (-280, 20)], 4.2, 'lane'); yol([(10, 70), (90, 80), (150, 60), (240, 80), (330, 60)], 4.2, 'lane'); yol([(-20, 140), (60, 170), (110, 220), (90, 320)], 4.2, 'lane'); yol([(-110, 10), (-120, 100), (-90, 190)], 3.4, 'lane'); yol([(-110, 10), (-120, -110), (-160, -200), (-120, -290)], 3.4, 'lane'); yol([(90, 80), (60, 170)], 3.4, 'lane'); yol([(60, -20), (90, 80)], 3.4, 'lane'); yol([(240, 80), (260, 170), (220, 260)], 3.4, 'lane')
A.yollar(OM, 26.); GEC = A.dere([(330, -640), (240, -470), (210, -330), (150, -240), (130, -150), (185, -60), (195, 40), (180, 130), (165, 210), (190, 300), (150, 420), (190, 560), (140, 720)], 9., -20., -17.5, 10.); GEC += A.dere([(-620, 420), (-420, 330), (-330, 270), (-290, 180) if 0 else (-250, 330), (-150, 330), (-40, 300), (40, 360), (150, 420)], 8., -20., -17.5, 9.); A.govde()
S.meydan('ana', -30, 2, 24, 18); S.meydan('pazar', -20, 142, 18, 14); S.meydan('m1', 92, 82, 13, 11); S.meydan('m2', -112, 10, 13, 11); S.meydan('m3', 250, 82, 12, 10)
S.adalar(); odalar(S, {**standart_oda('sm', 'ev_c', 'ev_a', 'kucuk', 'uzun', -20, 10), 'secret_hq': ('sm_uzun', 250, 60), 'contract_hall': ('sm_uzun', -140, -180)}); S.kule('m1', 'sm_kule'); S.kule('m2', 'sm_kule'); S.kule('pazar', 'sm_kule'); S.evler(); S.arka(dict(merkez=.5, ev=.32, bahce=.07), 3000, 9.5)
KAY = []; kazik(A, KAY, 'sm_buz', 300, -640, .15, 1.9)
p = OM[0][0]; k = int(np.argmin(np.abs(np.hypot(*p.T) - 345) + (p[:, 1] < 0) * 999)); d = p[k + 1] - p[k]; kazik(A, KAY, 'sm_torii', *p[k], math.atan2(d[0], d[1]), 1.35)
for g in GEC:   # kopru basi citleri
    pass
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -9, 0)
for ad in ('m1', 'm2', 'm3'): S.halka(ad, 'shimo_well' if ad == 'm1' else 'bench_red', 0. if ad == 'm1' else 4.2, 1 if ad == 'm1' else 3, .3)
lambalar(S, 'stone_toro', 32.)
PN = ['pine_snow_a', 'pine_snow_b', 'pine_snow_c']
n1 = cali(S, A, 620, PN, lambda x, z, h, e: math.hypot(x, z) < 420 and e < .5, (1.1, 1.9), 11.); n3 = cali(S, A, 1500, PN, lambda x, z, h, e: 400 < math.hypot(x, z) < 850 and e < .7, (1.5, 2.8), 14.); print(n1, n3)
bitir(S, A, 'shimo', 870, ['sm_salon', KX, KZ, 0], GEC, YER, KAY, gm='sm_kopru')
