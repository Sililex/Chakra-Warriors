"""TAKIGAKURE (refs/taki): selalelerin ardindaki gizli cukur; ortada isiltili gol, adasinda dev agac; cevresinde pembe sivri catili ahsap evler, kuzey yamacta 滝 levhali konak,
cepecevre ucurum + dokulen selaleler."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('taki'); RY = 470; GZ = 20.; KAP = (211.9, 327.9)
MAH = [(('merkez', 'ev')[i % 2], 235 * math.sin(i * .7854), 235 * math.cos(i * .7854) + GZ) for i in range(8)] + [(('ev', 'bahce')[i % 2], 385 * math.sin(i * .5236 + .2), 385 * math.cos(i * .5236 + .2)) for i in range(12)]
OL = dict(merkez=(7000, 3.4, 'lane'), ev=(9500, 3., 'path'), bahce=(14000, 2.4, 'path'))
EV = dict(merkez=['tk_ev_c', 'tk_ev_b', 'tk_ev_a', 'tk_kucuk'], ev=['tk_ev_a', 'tk_ev_b', 'tk_ev_c', 'tk_kucuk'], bahce=['tk_ev_a', 'tk_kucuk', 'tk_ev_b'])
ARA = dict(merkez=(4., 9., 3, 12., 2.4, .2), ev=(6., 14., 3, 16., 3., .28), bahce=(12., 26., 2, 26., 4., .4))
S = Sehir('taki', RY, FP, MAH, OL, EV, ARA, 41, dalga=14., RK=dict(zemin=(110, 155, 95), yol=(185, 160, 120), merkez=(200, 110, 120), ev=(185, 120, 115), bahce=(150, 150, 110), dis=(70, 110, 70), dolu=(90, 130, 80)))
R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
KG = [kapi_yolu(g, 260, 1000, 12.) for g in KAP]; acik = ss(22, 42, np.minimum.reduce([A.uzak(p)[0] for p in KG]) + 7 * A.gur(40, 8))
A.H += 4. * ss(230, 330, D) * (1 + .6 * A.gur(90, 3)) + 3. * A.gur(70, 4) * ss(210, 300, D)
tepe = np.hypot(X / 1.35, Z + 318) + 10 * A.gur(50, 5); A.H += 15 * (1 - ss(52, 84, tepe))   # konak yamaci
hlk = D + 34 * A.gur(130, 6) + 10 * A.gur(36, 7); m = ss(492, 506, hlk) * acik; A.H = A.H * (1 - m) + (62 + 12 * A.gur(150, 9)) * m; A.H += 40 * ss(640, 680, hlk) * acik
gd = np.hypot(X, Z - GZ) + 12 * A.gur(60, 10) + 5 * A.gur(22, 11); ada = np.hypot(X, Z - GZ) + 5 * A.gur(26, 12)
OM = []


def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))


def cem(r, a0, a1, n): return [(r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)) + GZ) for a in np.linspace(a0, a1, n)]


S.sabit('tk_salon', 0, -300, 0, 5, fp=[-14, 14, 16, 1], yaz=False, on=8); YER = dict(stadium=[330, 190], training=[-330, 120], lookout=[275, -300])
S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol(cem(192, 0, 360, 30), 5., 'street'); yol([(0, -288), (6, -240), (0, -172)], 6., 'street')
for g in KAP: a = math.radians(g); yol([(192 * math.sin(a), -192 * math.cos(a) + GZ), *kapi_yolu(g, 270, 900)], 6., 'street')
yol(cem(330, -60, 60, 14), 4.2, 'lane'); yol([(190, 20), (270, 30), (390, 60), (430, 130)], 4.2, 'lane'); yol([(-190, 20), (-280, 40), (-400, 30), (-430, -60)], 4.2, 'lane')
yol(cem(320, 95, 170, 10), 4.2, 'lane'); yol([(60, 205), (90, 300), (60, 420)], 4.2, 'lane'); yol(cem(325, 205, 260, 8), 3.4, 'lane')
yol([(150, -110), (230, -190), (330, -230)], 4.2, 'lane'); yol([(-150, -110), (-240, -200), (-270, -330)], 4.2, 'lane')
A.yollar(OM, 20.)
g1 = 1 - ss(142, 153, gd + 4 * A.gur(30, 9)); A.H = A.H * (1 - g1) - 1.25 * g1; gol = 1 - ss(152, 170, gd + 4 * A.gur(30, 9)); A.H = A.H * (1 - gol) - 8. * gol   # 2026-12-21: duz yesil rampa yerine kiyi basamagi (su -1.8) + sig serit
gol = 1 - ss(150, 160, gd); am = 1 - ss(60, 78, ada); A.H = A.H * (1 - am) + 1.2 * am; A.SU |= (gol > .3) & (am < .5); A.gol.append([0., GZ, -1.8, 172., 172.])
GEC = []
for P in ([(-620, 420), (-470, 330), (-330, 250), (-230, 190), (-120, 120)], [(560, -420), (450, -330), (350, -170), (250, -80), (130, -20)]): GEC += A.dere(P, 5., -6.5, -1.8, 5.)
A.govde(); SEL = []
for a in (-38, -14, 14, 38, 62, 95, 128, 200, 232, 262, 290):   # ucurumdan dokulen selaleler
    q = math.radians(a); u = (math.sin(q), -math.cos(q)); rr = np.arange(400, 640, 2.); hh = A.al(A.H, rr * u[0], rr * u[1]); k = np.nonzero(hh > 45)[0]
    if not len(k) or k[0] < 6: continue
    r1 = rr[k[0]]; t = float(hh[min(k[0] + 5, len(rr) - 1)]); b = float(hh[max(k[0] - 8, 0)]); w = 9. if a % 4 else 13.
    SEL.append([[round(r * u[0], 1), round(r * u[1], 1), round(y, 1), w] for r, y in ((r1 + 26, t + .6), (r1 + 4, t + .7), (r1 - 3, t - 4), (r1 - 7, (t + b) / 2), (r1 - 10, b + .4), (r1 - 22, b + .3))])
S.meydan('ana', 0, -196, 30, 15); S.meydan('pazar', 150, 170, 18, 15); S.meydan('m1', -190, 60, 13, 11); S.meydan('m2', 205, -20, 13, 11); S.meydan('m3', -110, 190, 13, 11)
KAY = []; kazik(A, KAY, 'tk_agac', 0, GZ, 0., 1.); S.adalar()
odalar(S, {**standart_oda('tk', 'ev_b', 'ev_a', 'kucuk', 'ev_c', 0, 190, 1.2), 'scrolls': ('tk_ev_a', -215, -60), 'library': ('tk_ev_a', 215, -70), 'academy': ('tk_akademi', -235, 90), 'secret_hq': ('tk_ev_c', 250, -190), 'contract_hall': ('tk_ev_c', -240, -190), 'hospital': ('tk_hastane', 235, 80)})
for ad in ('m1', 'm2', 'pazar'): S.kule(ad, 'tk_kule')
S.evler(); S.arka(dict(merkez=.35, ev=.25, bahce=.06), 2600, 10.)
for ad in ('m1', 'm2', 'm3'): S.halka(ad, 'bench_red', 4.2, 3, R.uniform(0, 2))
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -10, 0)
lambalar(S, 'stone_toro', 30.); GEC.append([0., GZ - 168., .6, 0., GZ - 66., 2.2, 1.9])
n1 = cali(S, A, 800, AG, lambda x, z, h, e: math.hypot(x, z) < 480 and e < .5 and math.hypot(x, z - GZ) > 180, (1.1, 1.9), 11.)
n2 = cali(S, A, 900, CAL, lambda x, z, h, e: math.hypot(x, z) < 480 and math.hypot(x, z - GZ) > 150, (.7, 1.4), 6.)
n3 = cali(S, A, 1200, AG, lambda x, z, h, e: 490 < math.hypot(x, z) < 860 and e < .6, (1.8, 3.), 15.); print(n1, n2, n3, 'selale', len(SEL))
bitir(S, A, 'taki', 870, ['tk_salon', 0, -300, 0], GEC, YER, KAY, gm='tk_kopru', selale=SEL)
