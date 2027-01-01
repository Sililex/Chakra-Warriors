"""OTOGAKURE (refs/koyler/otogakure.png): ortada tepesi agacli dev kaya dagi, etegine yaslanan cok katli konak; batida kayalik kiyili gol, kademeli teraslar,
karsida fener kuleli tepe, yagmurlu hava."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('oto'); RY = 400
MAH = [('merkez', 30, 40), ('merkez', 150, 60), ('merkez', 10, 170)] + [(('ev', 'bahce', 'ev')[i % 3], 280 * math.sin(i * .63), 280 * math.cos(i * .63)) for i in range(10)]
OL = dict(merkez=(6000, 3.4, 'lane'), ev=(8000, 3., 'path'), bahce=(13000, 2.4, 'path')); EV = dict(merkez=['ot_ev_b', 'ot_ev_a', 'ot_ev_c', 'ot_uzun', 'ot_kucuk'], ev=['ot_ev_a', 'ot_ev_b', 'ot_ev_d', 'ot_uzun', 'ot_kucuk', 'ot_ev_c'], bahce=['ot_uzun', 'ot_ev_d', 'ot_kucuk', 'ot_ev_a']); ARA = dict(merkez=(3., 8., 3, 11., 2.2, .15), ev=(5., 12., 3, 14., 2.6, .22), bahce=(11., 24., 2, 24., 4., .35))
S = Sehir('oto', RY, FP, MAH, OL, EV, ARA, 57, dalga=12., RK=dict(zemin=(100, 125, 95), yol=(150, 130, 105), merkez=(190, 190, 195), ev=(170, 165, 160), bahce=(150, 165, 140), dis=(70, 90, 75), dolu=(120, 120, 118))); R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
kiyi = X + 205 + 40 * A.gur(120, 2) + 16 * A.gur(45, 3) - .12 * Z   # <0 : gol
f = np.clip((X + 190) / 135 + .9 * A.gur(150, 6) + .35 * A.gur(50, 9) - .45 * (D < 1), -1, 4); t = f - np.floor(f); A.H += 6.5 * (np.floor(f) + ss(.40, .60, t)) * (1 - ss(400, 560, D)) * ss(-10, 40, kiyi)
MZ = -22.; duz = 1 - ss(34, 60, np.hypot((X - 6) / 1.25, Z + 4)); A.H = A.H * (1 - duz) + 7. * duz
kb = np.hypot((X + 12) / 1.45, Z + 128) + 13 * A.gur(40, 11) + 6 * A.gur(17, 12); dag = 92 * (1 - ss(60, 80, kb)) + 6 * (1 - ss(80, 112, kb)); kat_ = dag + 5 * A.gur(26, 14) * ss(8, 30, dag) * (1 - ss(70, 82, dag)); A.H += np.where(Z < -46, kat_, kat_ * ss(-34, -50, Z))
SEK = [(-74, -66, 24, 17, 'ot_ev_c'), (-42, -74, 46, 15, 'ot_ev_b'), (52, -70, 34, 16, 'ot_ev_c'), (84, -84, 20, 18, 'ot_ev_b'), (22, -78, 62, 13, 'ot_kucuk')]   # dagin yuzundeki sekiler: evler kayaya yaslanir
for x_, z_, h_, r_, nm_ in SEK: k_ = ss(r_ + 3, r_ - 3, np.hypot(X - x_, (Z - z_) * 1.1)); A.H = A.H * (1 - k_) + (7 + h_) * k_
A.plato(np.hypot((X - 262) / 1.2, Z + 92) - 48 + 9 * A.gur(38, 15), 30., 7.)
for i in range(13):   # ufuktaki kubbe dagliklar
    a = i * .483 + .2; d = R.uniform(600, 760); x, z = d * math.sin(a), d * math.cos(a)
    if any(abs(math.remainder(a - (pi - math.radians(g)), 2 * pi)) < .16 for g in (204.8, 88.4, 353.4)): continue
    A.H += 10 * (1 - ss(20, 90, np.hypot(X - x, Z - z)))
OM = []
def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))
S.sabit('ot_salon', 6, MZ, 0, 4, fp=[-19.5, 19.5, 21, 0], yaz=False, on=8); YER = dict(stadium=[250, 225], training=[-40, 270], lookout=[262, -70]); S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim')
yol([(6, 0), (14, 60), (-6, 130), (-30, 200), *kapi_yolu(204.8, 300, 860)], 6.5, 'street'); yol([(14, 60), (90, 50), (170, 70), (260, 40), *kapi_yolu(88.4, 350, 860)], 5., 'street'); yol([(90, 50), (130, -30), (140, -140), (90, -230), *kapi_yolu(353.4, 330, 860, merkez=(40, 0))], 5., 'street')
yol([(14, 60), (-60, 50), (-120, 20), (-150, -50)], 4.2, 'lane'); yol([(-6, 130), (-90, 140), (-140, 200)], 4.2, 'lane'); yol([(-6, 130), (80, 150), (160, 150), (250, 120), (340, 130)], 4.2, 'lane'); yol([(80, 150), (90, 240), (60, 330)], 3.4, 'lane'); yol([(170, 70), (190, 0), (205, -40)], 3.4, 'lane'); yol([(90, -230), (200, -240), (300, -200)], 3.4, 'lane'); yol([(90, -230), (-20, -270), (-110, -240)], 3.4, 'lane')
A.yollar(OM, 20.); GEC = A.dere([(-260, 110), (-190, 105), (-110, 100), (-40, 92), (50, 108), (120, 112), (210, 96), (300, 78), (420, 60), (540, 90)], 7., -9., -7.2, 7.)
gol = (1 - ss(-9, 9, kiyi)) * (1 - ss(430, 520, D)) * (1 - ss(-6, -2, A.YM)); A.H = A.H * (1 - gol) - 12. * gol; A.SU |= (gol > .3); A.gol.append([-330., 0., -7.2, 250., 520.]); A.govde()
S.meydan('ana', 8, 18, 24, 16); S.meydan('pazar', -6, 132, 19, 15); S.meydan('m1', 172, 70, 14, 12); S.meydan('m2', -120, 20, 12, 10); S.meydan('m3', 90, -230, 13, 11)
S.adalar(); odalar(S, {**standart_oda('ot', 'ev_b', 'ev_a', 'kucuk', 'uzun', 20, 10), 'academy': ('ot_akademi', 120, 130), 'contract_hall': ('ot_uzun', 60, -260), 'secret_hq': ('ot_uzun', 200, -230)}); S.kule('m1', 'ot_ev_c'); S.kule('m3', 'ot_ev_c'); S.evler(); S.arka(dict(merkez=.45, ev=.3, bahce=.06), 3000, 9.5)
KAY = []
for i in range(22):   # kaya dagini saran granit sutunlar (salonun arkasi acik kalir, yanlardan sarar)
    a = 2 * pi * i / 22; q = (-12 + 1.45 * 86 * math.sin(a), -128 - 86 * math.cos(a)); on = math.cos(a) < -.2 and abs(q[0] - 6) < 96
    if on: continue
    kazik(A, KAY, ('ot_dag_a', 'ot_dag_b')[i % 2], *q, -a + pi if not on else 0., R.uniform(.95, 1.2)); KAY[-1][5] = round(R.uniform(1.0, 1.32), 2)
for i in range(13):   # ufuk kayalari
    a = i * .483 + .2; kazik(A, KAY, ('ot_dag_b', 'ot_dag_a')[i % 2], 660 * math.sin(a), 660 * math.cos(a), R.uniform(0, 6), R.uniform(1.7, 2.5)) if not any(abs(math.remainder(a - (pi - math.radians(g)), 2 * pi)) < .16 for g in (204.8, 88.4, 353.4)) else None
for z in range(-330, 400, 26):   # kayalik gol kiyisi
    x = next((x for x in range(-330, 60, 3) if A.h(x, z) > -3), None)
    if x is not None and math.hypot(x, z) < 430 and float(A.al(A.YM, [x], [z])[0]) < -10: kazik(A, KAY, 'ot_dag_c', x - 4, z, R.uniform(0, 6), R.uniform(.8, 1.5))
kazik(A, KAY, 'ot_kule', 262, -92, -.6, 1.15)
for x, z, b in ((-104, -70, .62), (-58, -88, .8), (4, -92, .9), (70, -92, .72), (112, -96, .6)): kazik(A, KAY, 'ot_dag_b', x, z, pi + R.uniform(-.3, .3), .62, b)
for x_, z_, h_, r_, nm_ in SEK: S.YAPI.append([nm_, x_, round(z_ + 3, 1), 0.])
for i in range(70):   # dagin tepesindeki koru
    a = R.uniform(0, 2 * pi); q = math.sqrt(R.random()) * 56; S.AGAC.append([R.choice(AG), round(-12 + 1.45 * q * math.sin(a), 1), round(-128 + q * math.cos(a), 1), round(R.uniform(0, 6.28), 2), round(R.uniform(1.7, 2.6), 2)])
lambalar(S, 'stone_toro', 32.)
for ad in ('m1', 'm2', 'm3'): S.halka(ad, 'bench_red', 4.2, 3, R.uniform(0, 2))
for j in range(4): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -10 + j * 7, -10, 0)
tepe = lambda x, z: math.hypot((x + 12) / 1.45, z + 128)
n0 = 0
for _ in range(400):   # tepe korusu
    a, d = R.uniform(0, 6.28), 52 * math.sqrt(R.random()); q = (-12 + 1.45 * d * math.sin(a), -128 + d * math.cos(a))
    if A.h(*q) > 66 and all(math.hypot(q[0] - b[1], q[1] - b[2]) > 10 for b in S.AGAC[-40:]): S.AGAC.append([R.choice(AG), round(q[0], 1), round(q[1], 1), round(R.uniform(0, 6.28), 2), round(R.uniform(2.2, 3.2), 2)]); n0 += 1
n1 = cali(S, A, 750, AG, lambda x, z, h, e: math.hypot(x, z) < 430 and e < .55, (1.1, 1.9), 11.); n2 = cali(S, A, 800, CAL, lambda x, z, h, e: math.hypot(x, z) < 450 and e < 1.4, (.7, 1.4), 6.); n3 = cali(S, A, 900, AG, lambda x, z, h, e: 430 < math.hypot(x, z) < 850 and e < .9, (1.7, 2.8), 17.); print(n0, n1, n2, n3)
bitir(S, A, 'oto', 870, ['ot_salon', 6, MZ, 0], GEC, YER, KAY, gm='ot_kopru')
