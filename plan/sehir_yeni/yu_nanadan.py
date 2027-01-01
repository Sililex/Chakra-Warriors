"""NANADAN (kimlik: yu) - ozgun tasarim, bkz. KONSEPTLER.md. Yedi basamakli kaplica amfisi: sicak su tepeden basamak basamak iner, soguk irmak hendek gibi dolanir, kozalak kule buhari toplar.
Yerel koordinat: x dogu, z guney, sehir merkezi 0,0. Calistir: python plan/sehir_yeni/yu_nanadan.py  -> _tmp/sehir_yeni/cikti/yu*"""
from motor import *
AD = 'yu'; RY = 430.
FP, _, _ = olcu(AD); FP = {k: v for k, v in FP.items()}; FP['yn_kozalak'] = [-8.5, 8.5, 8.5, 8.5]
KAT.setdefault('yn_kozalak', dict(ad='yn_kozalak', kutu=[-8.5, 8.5, -1.5, 38., -8.5, 8.5], tri=0))
MAH = [('carsi', -20, 250), ('carsi', -10, 130), ('han', 60, 60), ('han', 130, 150), ('han', 10, -60), ('ust', 0, -190), ('ev', 250, -40), ('ev', 300, 90), ('ev', -160, -60), ('ev', -200, 60), ('ev', -250, 170), ('bahce', 330, 230), ('bahce', -300, -60), ('bahce', -110, 330), ('bahce', 130, 340)]
OL = dict(carsi=(1700, 1.8, 'lane'), han=(2100, 1.9, 'lane'), ust=(4500, 2.2, 'lane'), ev=(2300, 1.8, 'lane'), bahce=(7000, 1.6, 'path'))
EV = dict(carsi=['yu_ev_c', 'yu_kucuk', 'yu_ev_b', 'yu_house_a', 'yu_ev_c', 'yu_shop'], han=['yu_han', 'yu_ev_a', 'yu_inn_a', 'yu_ev_c', 'yu_kucuk'], ust=['yu_ev_a', 'yu_ev_c', 'yu_ev_b'], ev=['yu_ev_b', 'yu_house_b', 'yu_ev_a', 'yu_kucuk', 'yu_house_d', 'yu_ev_c'], bahce=['yu_house_c', 'yu_ev_b', 'yu_kucuk'])
ARA = dict(carsi=(.3, 1., 6, 3., .3, .0), han=(.5, 1.8, 5, 4., .4, .03), ust=(3., 7., 3, 8., 1.4, .15), ev=(1.2, 3.5, 4, 6.5, .8, .06), bahce=(6., 13., 3, 14., 2., .25))
# yapilasma: yogun cekirdek + dort ayri mahalle; aralari bostan, meyvelik ve cayir (sehrin kenari acilir)
MB_ = [(0, 90, 150, 215), (10, -140, 145, 88), (272, -98, 108, 74), (300, 98, 88, 60), (-262, 10, 112, 74), (-228, 166, 100, 54), (40, 345, 140, 34)]
def alan(x, z): d = np.min([np.hypot((x - a) / p, (z - b) / q) for a, b, p, q in MB_], 0); return d + .07 * np.sin(x / 17 + z / 29) + .05 * np.sin(z / 13 - x / 31) < 1.
S = Sehir(AD, RY, FP, MAH, OL, EV, ARA, 407, alan=alan, dalga=10.); R = S.R; A = Yer(S, AD); X, Z, D = A.X, A.Z, A.D

# ================= 1. ARAZI: guneye acilan basamakli amfi + arkasindaki tepe
T = -Z + X ** 2 / 1500. + 9 * A.gur(150, 2) + 4 * A.gur(60, 3)
SICAK = [(114, -222), (116, -196), (108, -160), (100, -120), (88, -70), (74, -30), (72, 10), (84, 60), (92, 110), (86, 160), (92, 205), (106, 232), (126, 300), (150, 360), (168, 430), (176, 509)]
PATIKA = [egri(p, 2.) for p in ([(-62, 186), (-66, 120), (-62, 66)], [(48, 246), (44, 190), (50, 150)], [(-90, 40), (-84, -10), (-96, -72)], [(34, 34), (34, -20), (30, -76)], [(-52, -96), (-46, -150), (-44, -192)], [(226, 96), (222, 50), (232, -8)], [(-246, 52), (-238, 10), (-250, -30)], [(-262, 150), (-256, 110), (-262, 66)], [(276, -62), (282, -100), (270, -132)])]
dik = np.minimum(A.uzak(egri(SICAK, 6.))[0] / 34, np.min([A.uzak(p[::6])[0] for p in PATIKA], 0) / 24)   # dere ve merdiven yerinde basamak dik kalir
BAS = []; KAT_H = np.full_like(X, 2.)
for i, (sv, yk) in enumerate(((-205., 4), (-152., 2), (-88., 4), (-22., 4), (40., 2), (98., 4), (176., 4))):   # yedi basamak: ara ve yukseklik degisir, yer yer cimenli yamaca doner
    Ti = T + 15 * A.gur(170, 60 + i) * np.clip(dik, 0, 1); w = 1.5 + 30 * ss(-.02, .30, A.gur(125, 80 + i)) * ss(.8, 1.7, dik); KAT_H += yk * ss(-w, w, Ti - sv); BAS.append((Ti, sv, yk))
dogu = np.exp(-(A.uzak([(400, -116), (600, -196), (829, -263)])[0] / 110) ** 2); govde = 1 - ss(455 - 45 * dogu, 640 + 170 * dogu, D + 14 * A.gur(90, 4))
omuz = 52 * (1 - ss(20, 190, np.hypot((X + 70) / 1.25, Z + 672) + 26 * A.gur(90, 15) + 9 * A.gur(34, 16))) ** 1.2; hu = np.hypot((X - 50) / 1.55, Z + 590) + 34 * A.gur(150, 5) + 14 * A.gur(52, 6); tepe = 62 * (1 - ss(40, 345, hu)) ** 1.25 + 9 * np.maximum(0, 1 - hu / 300) * A.gur(70, 7)
A.H = KAT_H * govde + tepe + omuz
# tepenin bati omzu: ustunde tarn duzlugu, onu kesen kayalik (selale buradan)
uz = np.maximum(np.hypot((X + 215) / 1.35, Z + 565) - 98 + 10 * A.gur(60, 8) + 5 * A.gur(24, 9), -200); uz = np.minimum(uz, A.uzak(np.array([(-198, -585), (-218, -594), (-255, -603), (-287, -586), (-300, -553)], float))[0] - 30); w = 1 - ss(-5, 5, uz); A.H = np.maximum(A.H, 0) * (1 - w) + np.where(X < -120, 40. + 1.5 * A.gur(50, 12) + np.maximum(0, A.H - 40) * ss(-215, -120, X), np.maximum(A.H, 40.)) * w
et = (1 - ss(4, 95, uz)) * (1 - w); A.H = np.maximum(A.H, 11 * et ** 1.6)   # kayaligin dibinde moloz etegi
for x, z, r, h in ((300, -560, 150, 26), (520, -400, 130, 17), (-620, -330, 120, 13), (-640, 520, 130, 9), (640, 200, 120, 8), (-700, 60, 120, 15), (-420, 700, 150, 14), (180, 770, 110, 9), (660, -560, 140, 21), (720, 470, 110, 12)): A.H += h * (1 - ss(20, r, np.hypot(X - x, Z - z) + 18 * A.gur(70, 13)))   # etek tepecikleri
YER = dict(stadium=[235, 255], training=[-230, 250], lookout=[190, -90])
def duzle(x, z, r, h=None, k=16.):
    q = ss(r + k, r, np.hypot(X - x, Z - z)); h = float(A.H[np.hypot(X - x, Z - z) < 6].mean()) if h is None else h; A.H = A.H * (1 - q) + h * q; return h
duzle(*YER['stadium'], 74, 2.); duzle(*YER['training'], 34, 2.); duzle(20, -222, 58, 26.); duzle(*YER['lookout'], 13)
S.daire(*YER['stadium'], 58, 'arena'); S.daire(*YER['training'], 27, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')

# ================= 2. SIMGE + LIDER KONAGI (kapidan gorulen eksen)
esya_ = lambda nm, x, z, yaw: S.ESY.append([nm, round(float(x), 2), round(float(z), 2), round(float(yaw), 3)]); KO = 1.45; KULE = (24., -266.); KONAK = (-34., -248.); S.daire(*KULE, 20); S.daire(14, -232, 17); S.sabit('yu_leader_hall', *KONAK, 0., 3., yaz=False, on=8)

# ================= 3. YOLLAR (once iskelet, sonra ada bolen sokaklar)
OM = []
def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))
yol([(-108, 881), (-104, 780), (-84, 660), (-70, 560), (-62, 500), (-52, 425), (-30, 340), (-14, 262), (-22, 190), (-34, 120), (-14, 48), (-4, -20), (-20, -90), (-14, -150), (4, -200)], 3.7, 'street')   # kapi caddesi
yol([(-862, 153), (-760, 132), (-650, 96), (-560, 78), (-500, 78), (-420, 76), (-320, 64), (-210, 54), (-110, 56), (-14, 48)], 3.4, 'street')
yol([(-14, 48), (60, 40), (130, 22), (200, 0), (290, -52), (380, -106), (460, -146), (530, -172), (600, -196), (720, -234), (829, -263)], 3.4, 'street')
yol([(-14, 262), (60, 250), (112, 262), (166, 262)], 2.6, 'lane'); yol([(-14, 262), (-90, 262), (-150, 236), (-196, 236)], 2.6, 'lane')
yol([(-34, 120), (30, 146), (100, 146), (170, 120), (250, 100), (340, 84)], 2.6, 'lane'); yol([(-34, 120), (-120, 140), (-210, 140), (-300, 168), (-350, 150)], 2.6, 'lane')
yol([(-20, -90), (50, -84), (120, -72), (164, -84), (250, -130), (300, -56)], 2.4, 'lane'); yol([(-20, -90), (-110, -80), (-190, -46), (-270, -20), (-320, 64)], 2.4, 'lane')
yol([(4, -200), (40, -206), (74, -196), (84, -150), (92, -80)], 2.3, 'lane'); yol([(4, -200), (-60, -196), (-110, -160), (-110, -80)], 2.3, 'lane')
yol([(-30, 340), (-120, 338), (-220, 320), (-300, 168)], 2.2, 'lane'); yol([(-30, 340), (50, 352), (120, 350)], 2.2, 'lane'); yol([(250, 100), (320, 170), (330, 262), (300, 330)], 2.2, 'lane')
yol([(-104, 780), (40, 690), (190, 640), (300, 632)], 1.8, 'path')   # celtik yolu (irmak guneyi)
SOGUK = [(-218, -594), (-255, -603), (-287, -586), (-300, -553), (-319, -521), (-350, -496), (-392, -462), (-452, -392), (-520, -270), (-548, -120), (-530, 40), (-512, 160), (-470, 290), (-380, 402), (-260, 468), (-150, 494), (-40, 506), (90, 500), (200, 512), (300, 540), (350, 552)]
A.vadi(SOGUK[5:], 9., 150., son=-1.6); A.kenar(); A.yollar(OM, 30.); A.yol_yumusat(); A.kenar()
for p in PATIKA: S.YOL.append([p, 1.1, 'path']); S.ciz(p, 1.1)   # merdivenli gecitler: zemini yumusatilmaz

# ================= 4. SU: soguk irmak (kaynak tarn -> selale -> havuz -> hendek -> gol) ve sicak su (kaynak havuzu -> 5 caglayan -> irmak)
TARN = 38.6; A.havuz(-198, -574, 34, 25, TARN, 2.6, ad='tarn'); KAYNAK2 = float(A.h(-52, -690)) - .6; A.havuz(-52, -690, 9, 7, KAYNAK2, 1.2, 4.)
EK = []; SEL = []; IRM = []
A.irmak([(-56, -686), (-84, -664), (-104, -640), (-128, -626), (-146, -604), (-172, -586)], 1.9, .9, .5, 3., KAYNAK2 - .05, TARN, 0., 'dag deresi')   # tarni besleyen dag deresi
GOL = -2.2; A.havuz(452, 560, 122, 84, GOL, 4.5, 14., ad='gol')
GEC = A.irmak(SOGUK, 5.6, 2., .6, 5., TARN - .05, GOL, 62., 'soguk')
KAYN = 25.2; A.havuz(112, -232, 17, 12, KAYN, 1.6, 4., ad='kaynak')
sg = A.irm[1]; kk = int(np.argmin(np.hypot(sg['P'][:, 0] - 176, sg['P'][:, 1] - 509))); KAV = float(sg['su'][kk]); GEC += A.irmak(SICAK, 2.1, 1.1, .45, 3., KAYN - .05, KAV, 0., 'sicak')
for q in A.irm:
    if q['ad'] == 'soguk': e, f, k = caglayan(A, q, 'yn_selale_m', 8.)
    elif q['ad'] == 'sicak': e, f, k = caglayan(A, q, 'yn_selale_s', 1.3, .95, .7)
    else: e, f, k = [], [], [q]
    EK += e; SEL += f; IRM += k
SX, SZ = SEL[0][:2]; tum = ss(27, 9, np.hypot(X + 262, Z + 563) + 5 * A.gur(20, 30)) * (nd.distance_transform_edt(~A.SU) * 2 > 4); A.H += 10 * tum   # dudagin hemen arkasinda kayali tumsek: dere onu dolanir, bosluk gorunmez; print('selaleler', SEL)
S.meydan('ana', -14, 48, 19, 15); S.meydan('pazar', -14, 262, 18, 13); S.meydan('konak', 4, -204, 19, 12); S.meydan('m1', 164, -84, 11, 9); S.meydan('m2', -210, 140, 13, 10)
KAY = []
# hamamlar: sicak suyun kiyisinda, suyu oradan alir (dere bes metre oteden gecer)
HAM = [(132, -150, -pi / 2, ''), (52, -132, pi / 2, '_kaya'), (112, 84, -pi / 2, ''), (46, 188, pi / 2, '_kiyi'), (128, 196, -pi / 2, '_kaya')]
for i, (x, z, ya, t) in enumerate(HAM):
    q = kose(x, z, ya, -7.6, 12.4, -10.6, 12.); mx, mz = np.mean(q, 0); r = 17.; m = (np.hypot(X - mx, Z - mz) < 9) & ~A.SU; h = float(np.median(A.H[m])); k = ss(r + 7, r - 2, np.hypot(X - mx, Z - mz)) * (nd.distance_transform_edt(~A.SU) * 2 > 3.5); A.H = A.H * (1 - k) + h * k
    S.sabit('onsen', x, z, ya, .6, fp=[-7.6, 12.4, 10.6, 12.], yaz=False)
A.govde()
# ================= 5. ADA, ODA, EV
n0 = len(S.YOL); S.adalar(); kisa_sokak(S, n0)
ISTEK = dict(academy=('yu_akademi', -120, 178), hospital=('yu_hastane', 150, 60), home_player=('yu_player_home', -130, 80), inn=('yu_inn_b', 40, 60), teahouse=('yu_food', 30, 262), bbq=('yu_kucuk', -50, 300), ramen=('yu_food', -40, 230), pharmacy=('yu_kucuk', 120, 130), weapon_shop=('yu_ev_c', -60, 150), tailor=('yu_shop', 0, 200), gamble=('yu_ev_a', 70, 270), scrolls=('yu_ev_b', -60, -80), library=('yu_ev_a', -70, -190), secret_hq=('yu_ev_b', 260, -120), contract_hall=('yu_ev_b', -40, 90))
for r, (nm, x, z) in ISTEK.items(): S._oda(r, nm, x, z)
S.kule('pazar', 'yu_kule'); S.kule('m2', 'yu_kule'); S.evler(); S.arka(dict(carsi=.9, han=.8, ust=.15, ev=.8, bahce=.2), 14000, 7.)
def bina_taban():   # binanin altinda duz sahanlik; komsuya, yola, suya dokunmaz
    Y = [q[:4] for q in S.YAPI] + [list(q[:4]) for q in S.ODA.values()] + [['yu_leader_hall', *KONAK, 0.]]; ic = np.zeros(A.H.shape, bool); L = []
    for nm, x, z, ya in Y:
        f = S.FP[nm]; c, s = math.cos(ya), math.sin(ya); a = (X - x) * c - (Z - z) * s; b = (X - x) * s + (Z - z) * c; u = np.maximum(np.abs(a - (f[0] + f[1]) / 2) - (f[1] - f[0]) / 2, np.abs(b - (f[3] - f[2]) / 2) - (f[2] + f[3]) / 2); m = u < 2.2; ic |= m; L.append((u, float(np.median(A.H[m]))))
    su = nd.distance_transform_edt(~A.SU) * 2 < 3.
    for u, h in L: k = ss(6.5, 2.2, u); k = np.where((ic & (u > 2.2)) | su | (A.YM > -.5), 0, k); A.H = A.H * (1 - k) + h * k
carpisan(S); S.YAPI = [q for q in S.YAPI if max(S.mes(*p) for p in kose(q[1], q[2], q[3], S.FP[q[0]][0], S.FP[q[0]][1], -S.FP[q[0]][2], S.FP[q[0]][3])) < .6]; bina_taban()
from matplotlib.path import Path as Pt_
def on_acik(q):   # kapisinin onune baska ev dusen ya da yamacta kalan ev kalkar
    f = S.FP[q[0]]; w = [(q[1] + math.sin(q[3]) * (f[3] + k), q[2] + math.cos(q[3]) * (f[3] + k)) for k in (1., 2.2)]; P = np.array(kose(q[1], q[2], q[3], f[0], f[1], -f[2], f[3])); h = A.al(A.H, *np.vstack([P, (P + np.roll(P, 1, 0)) / 2]).T) - A.h(q[1], q[2])
    HK = [(hx + math.sin(ha) * (12.6 + k) + math.cos(ha) * a, hz + math.cos(ha) * (12.6 + k) - math.sin(ha) * a) for hx, hz, ha, _ in HAM for k in (1., 3., 5.) for a in (-2, 0, 2, 4)]
    if Pt_(P).contains_points(HK).any(): return False
    return np.abs(h).max() < .75 and not any(abs(e[1] - q[1]) < 45 and abs(e[2] - q[2]) < 45 and e is not q and Pt_(kose(e[1], e[2], e[3], S.FP[e[0]][0], S.FP[e[0]][1], -S.FP[e[0]][2], S.FP[e[0]][3])).contains_points(w).any() for e in S.YAPI + list(S.ODA.values()))
S.YAPI = [q for q in S.YAPI if on_acik(q)]
for x, z, ya, t in HAM: KAY.append(['rural_onsen' + t, x, z, round(ya, 3), 1., 1.])

# ================= 6. DUVAR, SIMGE, TARLA (kesin yukseklikli parcalar)
DV, MERD = istinat(S, A, BAS, PATIKA, kosul=lambda x, z: math.hypot(x, z) < 455 and all(math.hypot(x - f[0], z - f[1]) > 11 for f in SEL)); EK += DV; S.YAPI = [q for q in S.YAPI if on_acik(q)]; k_ = np.max([ss(16, 6, np.hypot(X - a, Z - b)) for a, b in ((-261, 74), (272, -127), (48, 161))], 0); A.H = A.H * (1 - k_) + nd.gaussian_filter(A.H, 4.) * k_; print('merdiven', len(MERD)); EK.append(['yn_kozalak', KULE[0], round(A.h(*KULE), 2), KULE[1], 0., KO, KO, KO])
# kapi: iki tas ayakli gozcu kulesi koprunun / yolun iki yaninda, yaninda nobetci kulubesi
for (gx_, gz_), (hx, hz) in (((-62, 470), (-57, 440)), ((-470, 78), (-440, 77)), ((424, -128), (400, -116))):
    u = np.array([hx - gx_, hz - gz_], float); u /= np.hypot(*u); m_ = np.array([-u[1], u[0]]); ya = math.atan2(-u[0], -u[1])
    for sg in (-1, 1): q = np.array([gx_, gz_]) + m_ * sg * 14.; h = duzle(*q, 7, None, 7); EK.append(['rural_tower_sicak', round(float(q[0]), 2), round(h, 2), round(float(q[1]), 2), round(ya, 3), 1., 1., 1.])
for i in range(4):
    for j in range(2):
        x, z = 40 + i * 42 + j * 6, 592 + j * 27 + i * -4; h = duzle(x, z + 0, 20, None, 9); EK.append(['konoha_paddy_plot', x, round(h + .02, 2), z + 10., 0., 1., 1., 1.])
for x, z, ya in ((-30, 640, 2.2), (214, 664, 3.5)): h = duzle(x, z, 14, None, 9); EK.append(['konoha_farmhouse', x, round(h, 2), z, ya, 1., 1., 1.])
h = duzle(505, -190, 12, None, 9); KAY.append(['rural_tower', 505., -190., -1.2, 1., 1.])
# ================= 7. ESYA: yalniz sebebi olan yerde
def esya(nm, x, z, yaw): S.ESY.append([nm, round(x, 2), round(z, 2), round(yaw, 3)])
def onune(r, nm, a, b, d=0.): q = S.ODA[r]; c, s = math.cos(q[3]), math.sin(q[3]); esya(nm, q[1] + a * c + b * s, q[2] - a * s + b * c, q[3] + d)
for r, L in dict(academy=[('konoha_kunai_targets', -21, 6, 0), ('konoha_training_stumps', 21, 4, 0)], hospital=[('laundry_line', 15, -3, 0), ('npc_st_seed_bed', -15, -3, 0)], weapon_shop=[('npc_st_anvil', 9.5, -1, 0)], tailor=[('laundry_line', 9, -5, 0)], inn=[('konoha_life_rain_barrel', -6.5, -2, 0)], pharmacy=[('npc_st_seed_bed', 8, -2, 0)]).items():
    for nm, a, b, d in L: r in S.ODA and onune(r, nm, a, b, d)
mx, mz = S.MEY['pazar'][:2]
for i, a in enumerate((-58, -34, 34, 58, 122, 148, -122, -148)): t = math.radians(a); esya('konoha_market_stall_' + 'abc'[i % 3], mx + 12.8 * math.sin(t), mz + 9. * math.cos(t), t + pi)
esya('well_stone', S.MEY['m2'][0], S.MEY['m2'][1], 0.); esya('well_stone', S.MEY['ana'][0] + 10, S.MEY['ana'][1] - 7, 0.); esya('konoha_life_notice_board', S.MEY['ana'][0] - 12, S.MEY['ana'][1] - 7, .9)
for a in (.5, 1.1, 5.2, 5.8): esya('bench_red', S.MEY['ana'][0] + 13 * math.sin(a), S.MEY['ana'][1] + 10 * math.cos(a), a + pi)
lambalar(S, 'stone_toro', 38.)
CT = ['konoha_bamboo_fence', 'konoha_hedge_row']
cephe(S, A, dict(carsi=dict(kapi=['konoha_life_noren_back', 'crates_barrels', 'konoha_life_bench', 'konoha_life_potted_bamboo', 'npc_st_supply_stack', 'konoha_life_umbrella_stand'], cit=['konoha_bamboo_fence', 'konoha_bamboo_fence', 'vending_cart'], oran=.75), han=dict(kapi=['konoha_life_bench', 'konoha_life_potted_bamboo', 'planter_bonsai', 'konoha_life_rain_barrel'], cit=CT, oran=.7), ust=dict(kapi=['planter_bonsai', 'konoha_life_stone_lantern'], cit=['konoha_hedge_row'], oran=.6),
    ev=dict(kapi=['konoha_life_firewood', 'konoha_life_pots_b', 'konoha_life_rain_barrel', 'konoha_life_veg_box', 'konoha_life_broom_bucket', 'konoha_life_bench'], cit=CT, oran=.65), bahce=dict(kapi=['konoha_life_firewood', 'konoha_life_veg_box'], cit=['konoha_hedge_row'], oran=.7)))
S.avlu_esya(dict(carsi=['crates_barrels', 'npc_st_supply_stack', 'laundry_line'], han=['laundry_line', 'laundry_line', 'planter_bonsai'], ev=['laundry_line', 'npc_st_seed_bed', 'crates_barrels', 'npc_st_seed_bed'], bahce=['npc_st_seed_bed', 'npc_st_seed_bed', 'npc_st_supply_stack']), dict(carsi=.7, han=.6, ev=.7, bahce=.5), 300)
# ================= 8. BITKI: yukseklik, egim ve neme gore
n = {}; SM = nd.distance_transform_edt(~A.SU) * 2; ds = lambda x, z: float(A.al(SM, [x], [z])[0]); TR = A.gur(130, 21); orman = lambda x, z: float(A.al(TR, [x], [z])[0])
for ox, oz, nx, nz, aci, tur in ((-150, 290, 7, 4, .2, 'flora_sakura_a'), (178, -26, 5, 5, -.3, 'flora_maple_b'), (-330, 110, 5, 6, .1, 'flora_sakura_b'), (356, 20, 5, 6, .4, 'flora_maple_b')):   # sirali meyvelik
    for i in range(nx):
        for j in range(nz):
            a, b = (i - nx / 2) * 9., (j - nz / 2) * 9.; x, z = ox + a * math.cos(aci) - b * math.sin(aci), oz + a * math.sin(aci) + b * math.cos(aci); k = S.OTO[int(z) - S.M0 - 3:int(z) - S.M0 + 4, int(x) - S.M0 - 3:int(x) - S.M0 + 4]
            if S.mes(x, z) < -2.5 and ds(x, z) > 4 and not k.any(): S.AGAC.append([tur, round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.62, .78), 2)])
for ox, oz, nx, nz, aci in ((-150, 215, 4, 3, .2), (170, 30, 4, 3, -.2), (-160, -60, 3, 4, .15), (180, -160, 3, 3, .3)):   # bostan tavalari
    for i in range(nx):
        for j in range(nz): x, z = ox + i * 6.5 * math.cos(aci) - j * 5 * math.sin(aci), oz + i * 6.5 * math.sin(aci) + j * 5 * math.cos(aci); S.mes(x, z) < -3 and esya('npc_st_seed_bed', x, z, -aci)
bosluk = [(-150, 290, 36), (178, -26, 26), (-330, 110, 32), (356, 20, 32), (110, 620, 125), (452, 560, 140), (SX, SZ, 40), (505, -190, 16), (24, -266, 26), (*YER['stadium'], 60), (*YER['training'], 30), (*YER['lookout'], 13), (4, -204, 22)]; acik = lambda x, z: all(math.hypot(x - a, z - b) > r for a, b, r in bosluk)
n['akcaagac'] = cali(S, A, 620, ['momiji_big_a', 'momiji_big_b', 'flora_maple_a', 'flora_broadleaf_a', 'flora_broadleaf_c'], lambda x, z, h, e: math.hypot(x, z) < 445 and e < .3 and acik(x, z) and ds(x, z) > 4, (.5, .85), 9.)
n['cam'] = cali(S, A, 1900, ['flora_ladin_A', 'flora_ladin_B', 'flora_ladin_A'], lambda x, z, h, e: (math.hypot(x, z) > 450 or z < -298 + abs(x) * .12) and h > 15 and e < .62 and acik(x, z) and ds(x, z) > 7, (.8, 1.25), 9.)
n['yaprakli'] = cali(S, A, 1500, AG + ['momiji_big_c'], lambda x, z, h, e: 470 < math.hypot(x, z) < 860 and h <= 19 and e < .5 and acik(x, z) and ds(x, z) > 8 and orman(x, z) > .06, (.9, 1.4), 9.)
n['sogut'] = cali(S, A, 46, ['willow_a', 'willow_b'], lambda x, z, h, e: h < 6 and 5 < ds(x, z) < 13 and e < .4 and math.hypot(x, z) > 380, (.6, .85), 26.)
n['cali'] = cali(S, A, 900, CAL, lambda x, z, h, e: e < .9 and ds(x, z) > 3 and acik(x, z), (.7, 1.3), 7.)
gzz, gxx = np.gradient(A.H, 2.); eg = np.hypot(gxx, gzz); B = np.argwhere((eg > 1.1) & (D > 470) & (SM > 14) & (np.hypot(X - SX, Z - SZ) > 44)); R.shuffle(B := B.tolist()); al = []
for i, j in B:
    x, z = float(X[i, j]), float(Z[i, j])
    if all(math.hypot(x - a, z - b) > 21 for a, b in al): al.append((x, z)); kazik(A, KAY, 'kaya_granit_' + 'abc'[len(al) % 3], x, z, R.uniform(0, 6.28), R.uniform(.9, 1.4))
    if len(al) >= 46: break
kiyi(S, A, KAY)
for i_ in range(26):   # tumsek ve dudak yani: iri kaya + cam
    a_ = R.uniform(0, 6.28); r_ = R.uniform(2, 24); x, z = -262 + r_ * math.cos(a_), -563 + r_ * math.sin(a_)
    if ds(x, z) > 5: S.AGAC.append([R.choice(('flora_ladin_A', 'flora_ladin_B')), round(x, 1), round(z, 1), round(a_, 2), round(R.uniform(.9, 1.3), 2)])
for x, z, o_ in ((-277, -552, .8), (-272, -546, .6), (-280, -563, .55)): kazik(A, KAY, 'kaya_granit_a', x, z, x, o_)
# bina ve kaya icinde kalan bitki / esya kalkar
OB = [([(p[0], p[1]) for p in kose(q[1], q[2], q[3], *(lambda f: (f[0] - .6, f[1] + .6, -f[2] - .6, f[3] + .6))(S.FP[q[0]]))]) for q in S.YAPI + list(S.ODA.values()) + [['yu_leader_hall', *KONAK, 0.]]] + [kose(x, z, ya, -8.4, 13, -11, 12.6) for x, z, ya, _ in HAM] + [kose(e[1], e[3], e[4], KAT[e[0]]['kutu'][0], KAT[e[0]]['kutu'][1], KAT[e[0]]['kutu'][4], KAT[e[0]]['kutu'][5]) for e in EK]
from matplotlib.path import Path
MSK = np.zeros(A.H.shape, bool)
for q in OB: q = np.array(q); i0, i1, j0, j1 = [int(np.clip((v + 900) / 2, 0, 899)) for v in (q[:, 1].min() - 2, q[:, 1].max() + 3, q[:, 0].min() - 2, q[:, 0].max() + 3)]; k = (slice(i0, i1 + 1), slice(j0, j1 + 1)); MSK[k] |= Path(q).contains_points(np.c_[X[k].ravel(), Z[k].ravel()], radius=1e-6).reshape(X[k].shape)
ACK = [(*YER['stadium'], 56), (*YER['training'], 28), (*YER['lookout'], 11)]; dol = lambda x, z: any(math.hypot(x - a, z - b) < q for a, b, q in ACK) or MSK[int((z + 900) / 2), int((x + 900) / 2)]
S.AGAC = [a for a in S.AGAC if not dol(a[1], a[2]) and (a[0].startswith('gc_') or ds(a[1], a[2]) > 2.5)]; DUZ = lambda e: (lambda k: np.abs(A.al(A.H, *np.array(kose(e[1], e[2], e[3], k[0], k[1], k[4], k[5])).T) - A.h(e[1], e[2])).max() < .35)(KAT[e[0]]['kutu']); n_ = len(S.ESY); S.ESY = [e for e in S.ESY if DUZ(e)]; print('egri zeminde kalan esya -%d' % (n_ - len(S.ESY))); S.ESY = [e for e in S.ESY if not dol(e[1], e[2]) and ds(e[1], e[2]) > 1.5]
A.kenar(); A.irm = IRM; S.YAPI = [q for q in S.YAPI if on_acik(q)]
gz2, gx2 = np.gradient(A.H, 2.); EG2 = nd.maximum_filter(np.hypot(gx2, gz2), 3); S.AGAC = [a for a in S.AGAC if float(A.al(EG2, [a[1]], [a[2]])[0]) < .85 and np.hypot((a[1] + 198) / 38, (a[2] + 574) / 29) > 1.05]
J = yaz(S, A, AD, ['yu_leader_hall', *KONAK, 0.], GEC, YER, KAY, EK, 'yu_kopru', dict(selale=SEL, merdiven=[[round(float(v), 1) for v in m] for m in MERD], ad='Nanadan', kapilar=[[-52, 425], [-420, 76], [420, -126]], sicak_kaynak=[112, -232], hamam=[list(h[:3]) for h in HAM]))
cizim(S, A, AD, J); print('yapi', len(S.YAPI), 'oda', len(S.ODA), 'gecit', len(GEC), 'duvar', sum('terrace' in e[0] for e in EK), 'kaya', len(KAY), 'esya', len(S.ESY), 'agac', len(S.AGAC), n)
