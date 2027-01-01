"""DALGA KASABASI (refs/nami): nehrin iki yakasi, bitisik carsi siralari, kopru basinda halkali kule; guney ve bati deniz, batidan uzanan buyuk kopru, burunda deniz feneri, guneyde iskeleler."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('nami'); RY = 440
MAH = [('merkez', 40, 90), ('merkez', -90, 110), ('merkez', 0, -120), ('merkez', 130, -120), ('merkez', -140, -110)] + [(('ev', 'ev', 'bahce')[i % 3], 310 * math.sin(i * .63), 310 * math.cos(i * .63)) for i in range(10)]
OL = dict(merkez=(4200, 3.2, 'lane'), ev=(7000, 3., 'lane'), bahce=(13000, 2.4, 'path'))
EV = dict(merkez=['nm_sira_a', 'nm_sira_b', 'nm_sira_c', 'nm_ev_b', 'nm_sira_a', 'nm_ev_a'], ev=['nm_ev_b', 'nm_sira_b', 'nm_kucuk', 'nm_ev_a', 'nm_kucuk'], bahce=['nm_kucuk', 'nm_ev_b'])
ARA = dict(merkez=(1., 3., 3, 9., 2., .08), ev=(3., 9., 3, 13., 2.4, .2), bahce=(10., 22., 2, 22., 4., .35))
S = Sehir('nami', RY, FP, MAH, OL, EV, ARA, 67, dalga=12., RK=dict(zemin=(150, 170, 110), yol=(225, 200, 140), merkez=(130, 110, 120), ev=(150, 115, 100), bahce=(160, 140, 110), dis=(90, 130, 80), dolu=(150, 160, 115)))
R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
kiyi = np.minimum(X + 330 + 42 * A.gur(140, 2) + 14 * A.gur(40, 3), 350 - Z + 40 * A.gur(150, 4) + 14 * A.gur(44, 5)); burun = np.hypot((X + 350) / 2.1, Z - 250) - 46 + 8 * A.gur(30, 6); kiyi = np.maximum(kiyi, -burun)   # <0 deniz
A.H += 5. * ss(60, 240, kiyi) * (1 + .7 * A.gur(120, 7)) * ss(120, 320, D) - 2.2 * (1 - ss(0, 60, kiyi))
OM = []


def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))


S.sabit('nm_salon', 10, 10, 0, 3, fp=[-9.5, 9.5, 20, 0], yaz=False, on=8); YER = dict(stadium=[300, -230], training=[270, 190], lookout=[-260, -190])
S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
yol([(-420, -40), (-300, -36), (-180, 24), (-60, 30), (36, 34), (160, 30), (290, 60), (400, 60)], 6.5, 'street'); yol([(36, 34), (40, -20), (30, -90), (0, -180), (-40, -280), *kapi_yolu(345.2, 360, 900)], 6.5, 'street')
yol([(-60, 30), (-70, 110), (-60, 190), (-120, 270)], 4.2, 'lane'); yol([(36, 34), (60, 120), (40, 200), (70, 290)], 4.2, 'lane'); yol([(-180, 110), (-70, 110), (60, 120), (190, 130), (230, 140)], 4.2, 'lane')
yol([(-250, -110), (-130, -100), (30, -90), (150, -100), (260, -110), (380, -120)], 4.2, 'lane'); yol([(0, -180), (110, -200), (190, -280)], 4.2, 'lane'); yol([(0, -180), (-130, -190), (-200, -260)], 4.2, 'lane')
yol([(-60, 190), (40, 200), (160, 220), (220, 280)], 3.4, 'lane'); yol([(160, 30), (190, 130)], 3.4, 'lane'); yol([(-180, 24), (-210, 110), (-230, 200), (-300, 240), (-400, 250)], 3.4, 'lane')
A.yollar(OM, 24.); GEC = A.dere([(900, -330), (640, -210), (480, -60), (370, -20), (230, -50), (110, -34), (-40, -40), (-160, -20), (-250, -70), (-420, -90)], 11., -9., -3.2, 4.)
den = (1 - ss(-12, 12, kiyi)) * (1 - ss(-7, -2, A.YM) * (kiyi > -30)); A.KES = np.maximum(A.KES, 1 - ss(-40, 60, kiyi)); A.H = A.H * (1 - den) - 11. * den; A.SU |= den > .3
A.gol += [[-620., 0., -3.2, 470., 1000.], [0., 660., -3.2, 1000., 470.]]; A.govde()
S.meydan('ana', 10, 42, 26, 13); S.meydan('pazar', -20, -98, 22, 14); S.meydan('m1', 190, 130, 13, 11); S.meydan('m2', -130, -102, 13, 11); S.meydan('m3', -62, 112, 12, 10); S.adalar()
odalar(S, {**standart_oda('nm', 'ev_a', 'ev_b', 'kucuk', 'ev_b', 20, 20), 'scrolls': ('nm_ev_b', -90, -150), 'library': ('nm_ev_b', 100, -140), 'secret_hq': ('nm_ev_b', 230, -160), 'contract_hall': ('nm_ev_b', -190, -170)})
S.kule('ana', 'nm_kule'); S.kule('m1', 'nm_kule'); S.kule('m2', 'nm_kule'); S.evler(); S.arka(dict(merkez=.8, ev=.45, bahce=.07), 3600, 8.)
KAY = []; kazik(A, KAY, 'nami_lighthouse', -425, 250, 0., 1.5); BX = -345.; kazik(A, KAY, 'nm_kopru_kapi', BX + 4, -38, 0., 1.1)
kt = lambda i: round(min(-2.1 + 1.5 * i, 5.6, -.5 + 1.5 * (18 - i)), 2)   # iki ucta karaya iner
for i in range(18): GEC.append([BX - 30. * i, -38., kt(i), BX - 30. * (i + 1), -38., kt(i + 1), 'nm_buyuk_kopru', 1.8])
for x in (-190, -90, 30, 120): z = next((z for z in range(200, 420, 3) if A.h(x, z) < -4), 340); GEC.append([x, z - 12., -1.6, x, z + 22., -1.6, 'nm_iskele', 1.8])
for j in range(5): S.koy('pazar', 'konoha_market_stall_' + 'abc'[j % 3], -14 + j * 7, -9, 0)
for ad in ('m1', 'm2', 'm3'): S.halka(ad, 'bench_red', 4., 3, R.uniform(0, 2))
lambalar(S, 'street_lamp', 32.)


def kara(x, z): return float(A.al(kiyi, [x], [z])[0]) > 22


n1 = cali(S, A, 560, AG, lambda x, z, h, e: math.hypot(x, z) < 440 and e < .5 and kara(x, z), (1.1, 1.9), 11.); n2 = cali(S, A, 600, CAL, lambda x, z, h, e: math.hypot(x, z) < 470 and kara(x, z), (.7, 1.4), 6.)
n3 = cali(S, A, 1100, AG, lambda x, z, h, e: 430 < math.hypot(x, z) < 860 and e < .7 and kara(x, z), (1.7, 2.8), 13.); print(n1, n2, n3)
bitir(S, A, 'nami', 890, ['nm_salon', 10, 10, 0], [g if isinstance(g[6], str) else g[:6] + ['nm_kopru'] + g[6:] for g in GEC], YER, KAY, gm=None)
