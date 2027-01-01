"""IWAGAKURE (2026-12-19, refs/koyler/iwagakure.png): ayri yuksekliklerde tas platolar, aralarinda dibi sulu derin yariklar; kubbeli Tsuchikage binasi en yuksek
platoda; kirmizi konik catili kalin kuleler, ahsap gecitler, selaleler, cevrede dev kaya kuleleri. Arazi: sehir/iwa_arazi.bin (Game._koy_arazi), ana yollar
yarigi dogal tas setle gecer (yurunebilir), ahsap gecitler kestirmedir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sehir_ortak import *
OL_ = json.load(open(KOK + 'godot/data/world/sehir/iwa_olcu.json')); FP, YUK, DAM = OL_['FP'], OL_['YUK'], OL_['DAM']
RY, TABAN, DIP = 760, 45., -36.; rr = random.Random(77)
# ---- platolar: x, z, yukseklik, tur
PL = [(0, -40, 24, 'merkez'), (10, 225, 10, 'merkez'), (265, 120, 4, 'yuksek'), (250, -150, 12, 'yuksek'), (40, -330, 14, 'ev'), (-220, -230, 16, 'yuksek'), (-285, 40, 8, 'ev'), (-210, 280, 2, 'yuksek'),
      (30, 480, 0, 'ev'), (290, 400, 0, 'yuksek'), (500, 205, 0, 'ev'), (530, -60, 8, 'yuksek'), (460, -340, 18, 'bahce'), (215, -550, 22, 'ev'), (-90, -590, 24, 'bahce'), (-360, -480, 26, 'ev'), (-540, -230, 20, 'yuksek'), (-570, 70, 12, 'bahce'), (-470, 350, 6, 'ev'), (-230, 570, 4, 'bahce'), (200, 660, 0, 'yuksek'), (470, 560, 0, 'bahce')]
P_ = np.array([(p[0], p[1]) for p in PL], float); H_ = np.array([p[2] * 1.6 - 4 for p in PL], float)
MAH = [(p[3], p[0], p[1]) for p in PL]
OL = dict(merkez=(7000, 4.2, 'lane'), yuksek=(8500, 4.2, 'lane'), ev=(8000, 3.4, 'lane'), bahce=(15000, 2.4, 'path'))
EV = dict(merkez=['iw_kule_a', 'iw_kule_c', 'iw_kule_d', 'iw_ev', 'iw_yassi', 'iw_kule_b', 'iw_basamak'], yuksek=['iw_kule_c', 'iw_kule_d', 'iw_basamak', 'iw_kule_b', 'iw_kule_a', 'iw_ev'], ev=['iw_kule_a', 'iw_ev', 'iw_yassi', 'iw_kucuk', 'iw_kule_c', 'iw_basamak'], bahce=['iw_kucuk', 'iw_yassi', 'iw_ev', 'iw_kule_a'])
ARA = dict(merkez=(1.5, 4.5, 5, 8., 1.6, .08), yuksek=(2., 6., 4, 9., 1.8, .1), ev=(3., 8., 3, 12., 2., .2), bahce=(9., 20., 3, 24., 4., .35))


def pla(X, Z):   # en yakin plato, yarik kenarina uzaklik
    X = np.asarray(X, float); Z = np.asarray(Z, float); wx = X + 13 * np.sin(Z / 41) + 5 * np.sin(Z / 13 + X / 29); wz = Z + 13 * np.sin(X / 37 + 1) + 5 * np.sin(X / 15 - Z / 31); d1 = np.full(X.shape, 1e9); d2 = d1.copy(); i1 = np.zeros(X.shape, int); i2 = i1.copy()
    for i, (a, b) in enumerate(P_):
        d = np.hypot(wx - a, wz - b); y = d < d1; d2 = np.where(y, d1, np.where(d < d2, d, d2)); i2 = np.where(y, i1, np.where((d < d2 + 1e-9) & ~y, i, i2)); i1 = np.where(y, i, i1); d1 = np.where(y, d, d1)
    ay = np.hypot(P_[i1, 0] - P_[i2, 0], P_[i1, 1] - P_[i2, 1]); return i1, i2, (d2 ** 2 - d1 ** 2) / (2 * np.maximum(ay, 1.))


YAR = 12.   # yarigin yari genisligi
S = Sehir('iwa', RY, FP, MAH, OL, EV, ARA, 913, dalga=10., RK=dict(zemin=(196, 182, 150), yol=(170, 152, 120), merkez=(214, 120, 90), yuksek=(200, 140, 110), ev=(205, 160, 120), bahce=(170, 175, 130), dis=(90, 80, 66), dolu=(150, 160, 110)), alan=lambda X, Z: pla(X, Z)[2] > YAR + 4.5); R = S.R
MZ = 8.; S.sabit('iw_tsuchikage', 0, MZ, 0, 4, fp=[-45, 45, 92, 0], yaz=False, on=8)
S.daire(578, -39, 56, 'arena'); S.daire(-510, 422, 30, 'talim'); S.daire(331, 315, 14, 'gozcu')
# ---- ana yollar: komsu platolarin ortalari arasi; yarigi dik gecer
YO = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 1), (0, 3), (0, 5), (1, 8), (8, 9), (9, 2), (2, 10), (10, 11), (11, 3), (11, 12), (12, 13), (13, 4), (13, 14), (14, 15), (15, 5), (15, 16), (16, 17), (17, 6), (17, 18), (18, 7), (18, 19), (19, 8), (8, 20), (20, 21), (21, 9), (9, 10)]
KAL = {(0, 1): 8.1, (1, 2): 6.5, (2, 10): 6.5}; OM = []
for a, b in YO:
    A, B_ = P_[a].copy(), P_[b].copy()
    if a == 0: A = np.array([0., 40.]) if b == 1 else np.array([62. if b == 3 else -62., -10.])
    d = B_ - A; l = np.hypot(*d); n = np.array([-d[1], d[0]]) / l; w = rr.uniform(-9, 9); p = S.yol([A, A + d * .25 + n * w, A + d * .5, A + d * .75 - n * w, B_], KAL.get((a, b), 4.2), 'street' if (a, b) in KAL else 'lane'); OM.append((p, KAL.get((a, b), 4.2)))
S.yol([(0, 34), (40, 34), (62, -10), (64, -60), (30, -110), (0, -118), (-30, -110), (-64, -60), (-62, -10), (-40, 34), (0, 34)], 4.2, 'lane')
kg = math.radians(107.4); gx, gz = math.sin(kg), -math.cos(kg); p = S.yol([tuple(P_[10]), (590, 200), (gx * 760, gz * 760), (gx * 900, gz * 900), (gx * 1100, gz * 1100)], 8.1, 'street'); OM.append((p, 8.1))
for i, (ad, a, b) in enumerate((('ana', 34, 28), ('m2', 20, 17), ('m3', 18, 16), ('m4', 17, 15), ('m5', 18, 15), ('m6', 18, 15), ('m7', 20, 16), ('pazar', 26, 20), ('m9', 18, 15), ('kapi', 22, 18), ('m11', 18, 15))): S.meydan(ad, *map(float, P_[i + 1]), a, b)
# ---- yukseklik alani
X, Z = S.X, S.Z; i1, i2, kenar = pla(X, Z); HP = H_[i1]; dis = ss(RY + 10, RY + 60, S.D); HP = HP * (1 - dis)
YH = np.zeros_like(HP); YM = np.full(HP.shape, -99.)
for p, hw in OM:
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; a = pla(p[:, 0], p[:, 1]); hh = H_[a[0]] * (1 - ss(RY + 10, RY + 60, np.hypot(*p.T))); k = np.array([np.exp(-.5 * ((cum - c) / 25.) ** 2) for c in cum]); hs = (k * hh).sum(1) / k.sum(1)
    for j in range(len(p) - 1):
        q, r = p[j], p[j + 1]; pad = hw + 16; s0 = (slice(max(0, int(min(q[1], r[1]) - pad) - S.M0), int(max(q[1], r[1]) + pad) - S.M0), slice(max(0, int(min(q[0], r[0]) - pad) - S.M0), int(max(q[0], r[0]) + pad) - S.M0)); ab = r - q; t = np.clip(((X[s0] - q[0]) * ab[0] + (Z[s0] - q[1]) * ab[1]) / max(ab @ ab, 1e-4), 0, 1); m = hw - np.hypot(X[s0] - q[0] - ab[0] * t, Z[s0] - q[1] - ab[1] * t); y = m > YM[s0]; YM[s0] = np.where(y, m, YM[s0]); YH[s0] = np.where(y, hs[j] + (hs[j + 1] - hs[j]) * t, YH[s0])
kat_ = HP + .0; plt_ = YH * ss(-14, -3, YM) + kat_ * (1 - ss(-14, -3, YM)); taş = (1 - ss(YAR - 2.5, YAR + 2.5, kenar)) * (1 - ss(RY - 22, RY - 8, S.D)); taş = taş * (1 - ss(-7, -3, YM))
ARZ = plt_ * (1 - taş) + (DIP + 3 * np.sin(X / 19) * np.sin(Z / 23)) * taş
S.DOLU |= (np.abs(plt_ - kat_) > .3) & (YM > -14) | (kenar < YAR + 4.5)
# ---- kaya kuleleri
KAY, TEP = [], []; BOY = dict(a=51, b=82, c=36); GEN = dict(a=11, b=13, c=10); AG = ['flora_broadleaf_a', 'flora_broadleaf_b', 'flora_broadleaf_c']
def kaya(x, z, en, boy, agac=3):
    k = 'abc'[int(R.random() * 3)]; KAY.append(['rock_needle_karst_' + k, round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(en / GEN[k], 2), round(boy / BOY[k], 2)])
    for i in range(agac): a = R.uniform(0, 6.28); d = en * R.uniform(.05, .2); TEP.append([R.choice(AG), round(x + d * math.sin(a), 1), round(z + d * math.cos(a), 1), round(a, 2), round(R.uniform(.8, 1.2), 2), round(boy * R.uniform(.88, .95), 1), 1])
for x, z, n in ((-95, -135, 2), (110, -150, 2), (350, -60, 2), (-400, -80, 3), (-330, 190, 2), (360, -450, 3), (70, -450, 2), (-250, -380, 2), (-450, -370, 3), (-650, -90, 3), (640, 110, 2), (640, -220, 3), (-350, 470, 3), (110, 570, 2), (390, 510, 2), (150, 340, 1), (-110, 400, 2), (-620, 250, 3)):
    if S.mes(x, z) > -4: continue
    S.daire(x, z, 15 + 6 * n, 'kaya'); a0 = R.uniform(0, 6)
    for i in range(n + 1): a = a0 + i * 2 * pi / n; d = 0 if i == 0 else R.uniform(13, 19); kaya(x + d * math.sin(a), z + d * math.cos(a), R.uniform(20, 28) if i == 0 else R.uniform(10, 16), R.uniform(80, 140) if i == 0 else R.uniform(30, 65))
# cevre kaya duvari (2026-12-21 "sehri cevreleyen kayalar cok aralikli, Suna gibi sik degil"): eskiden 3 halkada 102 kaya, yakin halkada
# iki kaya arasi ~150 m bosluk vardi. Simdi halka basina kaya genisligine gore sik dizi (kayalar birbirine girer, duvar gibi); yalniz kapi
# yolunun gectigi bogaz acik: kaya merkezi yol cizgisine (yaricapi + 14 m)'den yakin olamaz.
ag = pi - kg
for t, (n, d0, d1, e0, e1, b0, b1) in enumerate(((110, 785, 845, 24, 36, 75, 140), (88, 895, 1000, 38, 56, 130, 230), (70, 1090, 1300, 58, 90, 210, 330))):
    for i in range(n):
        a = (i + R.uniform(-.3, .3) + t * .37) * 2 * pi / n; d = R.uniform(d0, d1); en = R.uniform(e0, e1)
        if abs(d * math.sin(math.remainder(a - ag, 2 * pi))) < 1.05 * en + 14 and math.cos(math.remainder(a - ag, 2 * pi)) > 0: continue
        kaya(d * math.sin(a), d * math.cos(a), en, R.uniform(b0, b1), 2 if t == 0 else 1)
# koy kapisi: yol kaya duvarina girmeden, bogazin agzinda
KAY.append(['iw_kapi', round(gx * (RY - 24), 1), round(gz * (RY - 24), 1), round(math.atan2(gx, gz), 3), 1.0, 1.0])
for i in range(16):
    a, r = i * .393 + .1, (190, 330, 470, 630)[i % 4]; x, z = r * math.sin(a), r * math.cos(a)
    if S.mes(x, z) < -4: S.daire(x, z, 18 + 4 * (i % 3), 'koru')
S.adalar()
for room, nm, x, z in (('academy', 'iw_akademi', -70, 220), ('hospital', 'iw_hastane', 90, 240), ('home_player', 'iw_ev', 60, 270), ('inn', 'iw_ev', -40, 270), ('teahouse', 'iw_yassi', 30, 300), ('bbq', 'iw_kucuk', -20, 440), ('ramen', 'iw_kucuk', 60, 450), ('pharmacy', 'iw_kucuk', 110, 200), ('weapon_shop', 'iw_ev', -20, 520),
                       ('tailor', 'iw_kucuk', 70, 520), ('gamble', 'iw_yassi', 230, 150), ('scrolls', 'iw_ev', 80, -80), ('library', 'iw_yassi', -80, -80), ('secret_hq', 'iw_kule_d', 250, -190), ('contract_hall', 'iw_kule_d', -230, -260)): S.oda(room, nm, x, z)
for ad in ('m2', 'm3', 'm4', 'm5', 'm6', 'm7'): S.kule(ad, R.choice(['iw_kule_d', 'iw_kule_c', 'iw_kule_b']))
S.evler(); S.arka(dict(merkez=.5, yuksek=.4, ev=.4, bahce=.08), 5000, 9.)
# ---- ahsap gecitler: yol olmayan yarik gecisleri
GEC = []
def hP(x, z):
    q = pla(np.array([x]), np.array([z])); return float(H_[q[0][0]]), float(q[2][0])
for a in range(len(PL)):
    for b in range(a + 1, len(PL)):
        d = P_[b] - P_[a]; l = np.hypot(*d)
        if l > 330: continue
        u = d / l; n = np.array([-u[1], u[0]])
        for yan in (-62, 62, -105, 105):
            best = None
            for t in np.arange(l * .3, l * .7, 2.):
                q = P_[a] + u * t + n * yan; i, j, k = pla(np.array([q[0]]), np.array([q[1]]))
                if {int(i[0]), int(j[0])} == {a, b} and (best is None or k[0] < best[1]): best = (q, k[0])
            if best is None or best[1] > 4 or np.hypot(*best[0]) > RY - 50: continue
            c = best[0]; e0, e1 = c - u * 17, c + u * 17; h0, h1 = H_[a], H_[b]
            if S.mes(*c) > -5.5 or S.mes(*e0) > 0 or any(np.hypot(*(c - g)) < 45 for g in GEC): continue
            q = [int(v) - S.M0 for v in (*e0, *e1)]
            if abs(ARZ[q[1], q[0]] - h0) > .4 or abs(ARZ[q[3], q[2]] - h1) > .4 or abs(h1 - h0) > 15: continue
            ic = [S.OTO[int(v[1]) - S.M0 - 3:int(v[1]) - S.M0 + 4, int(v[0]) - S.M0 - 3:int(v[0]) - S.M0 + 4].any() for v in (e0, e1)]
            if any(ic): continue
            GEC.append(c); KAY.append(dict(g=[round(float(v), 2) for v in (*e0, h0 + .1, *e1, h1 + .1)]))
gecit = [k['g'] for k in KAY if isinstance(k, dict)]; KAY = [k for k in KAY if not isinstance(k, dict)]
# ---- selaleler: yuksek plato kenarindan yariga
SEL = []
for a in range(len(PL)):
    for k in range(40):
        t = k * .157 * 7; u = np.array([math.sin(t), math.cos(t)]); s = None
        for r in range(40, 200, 2):
            q = P_[a] + u * r; i, j, kk = pla(np.array([q[0]]), np.array([q[1]]))
            if i[0] != a: break
            if kk[0] < YAR + 3: s = q; break
        if s is None or np.hypot(*s) > RY - 40 or S.mes(*s) > -5.5 or H_[a] < 8 or any(np.hypot(s[0] - g[0][0], s[1] - g[0][1]) < 120 for g in SEL) or any(np.hypot(*(s - g)) < 24 for g in GEC): continue
        continue   # 2026-12-21: plato kenarindan dusen selalenin kaynagi yoktu ("nereden nereye akiyor belli degil"); kaldirildi
        h = H_[a] + .35; w = R.uniform(2.6, 4.6); SEL.append([[round(float(s[0] + u[0] * e), 2), round(float(s[1] + u[1] * e), 2), round(float(y), 2), round(w * g, 2)] for e, y, g in ((-9, h - .5, .5), (-4, h, .9), (1.5, h - .1, 1), (4., h - 3, 1), (5.2, h - 10, 1.05), (6., (h + DIP) / 2, 1.1), (6.8, DIP + 5.5, 1.25))]); break
print('gecit', len(gecit), 'selale', len(SEL))
# ---- esya
TZ = ['iwa_stall_fruit', 'iwa_stall_spice', 'iwa_stall_tools']
for j in range(5): S.koy('pazar', TZ[j % 3], -14 + j * 7, -14, 0); S.koy('pazar', TZ[(j + 1) % 3], -14 + j * 7, 14, pi)
for j in range(3): S.koy('ana', TZ[j], -24 + j * 7, 19, pi); S.koy('kapi', TZ[j], -8 + j * 7, -13, 0)
for ad in ('m2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm9', 'm11'): S.koy(ad, 'iwa_planter', 0, 0); S.halka(ad, 'iwa_bench', 4.2, 3, R.uniform(0, 2)); S.koy(ad, TZ[R.randrange(3)], 9, -6, .4)
S.halka('ana', 'iwa_planter', 22, 8, .3); S.halka('ana', 'iwa_bench', 17, 6, .5, True)
for p, hw, t in S.YOL:
    if hw < 4: continue
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    for i, u in enumerate(np.arange(14, cum[-1] - 8, 30.)):
        c = np.array([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])]); d = np.array([np.interp(u + 1, cum, p[:, 0]), np.interp(u + 1, cum, p[:, 1])]) - c; n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6) * (1 if i % 2 else -1); q = c + n * (hw - .4)
        if S.mes(*(c + n * (hw + 1.5))) < 0: S.ESY.append(['iwa_lamp', round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(-n[0], -n[1]), 3)])
S.koru(dict(koru=AG), 11.)
S.avlu_agac(dict(merkez=AG, yuksek=AG, ev=AG, bahce=AG + ['flora_pine_jp_a']), dict(merkez=.5, yuksek=.55, ev=.55, bahce=.8), 1100, 3.)
n = 0   # yarik kenari: agac ve cali seridi
for _ in range(60000):
    z, x = R.randrange(40, S.W - 40), R.randrange(40, S.W - 40)
    if n >= 520 or S.D[z, x] > RY - 16: continue
    if YAR + 3 < kenar[z, x] < YAR + 8 and S.MES[z, x] < -3 and abs(ARZ[z, x] - HP[z, x]) < .6 and all(math.hypot(x + S.M0 - g[0], z + S.M0 - g[1]) > 9 for c in gecit for g in ((c[0], c[1]), (c[3], c[4]))):
        S.AGAC.append([R.choice(AG + ['flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c', 'flora_shrub_a']), x + S.M0, z + S.M0, round(R.uniform(0, 6.28), 2), round(R.uniform(.45, .9), 2)]); n += 1
S.avlu_esya(dict(merkez=['iwa_planter', 'iwa_bench'], yuksek=['iwa_planter', 'iwa_water_tank'], ev=['iwa_planter', 'iwa_bench'], bahce=['iwa_planter']), dict(merkez=.2, yuksek=.12, ev=.2, bahce=.1), 200, 3.)
DA = []
for nm, x, z, ya in [q[:4] for q in S.YAPI] + [q[:4] for q in S.ODA.values()]:
    if nm not in DAM: continue
    cy, r, h = DAM[nm]; cx, cz = x - math.sin(ya) * cy, z - math.cos(ya) * cy
    if nm == 'iw_basamak' and R.random() < .5: continue
    for i in range(2): a = i * pi + R.uniform(-.6, .6); d = r * (.98 if nm == 'iw_basamak' else .5); DA.append([R.choice(AG), round(cx + d * math.sin(a), 2), round(cz + d * math.cos(a), 2), round(a, 2), round(R.uniform(.22, .32), 2), h])
for q in S.AGAC:
    if 'broadleaf' in q[0]: q[4] = round(q[4] * 1.45, 2)
S.yaz(kaya=KAY, dam=DA + TEP, kage=['iw_tsuchikage', 0, MZ, 0], gecit=gecit, selale=SEL, yer=dict(stadium=[578, -39], training=[-510, 422], lookout=[331, 315]), su=DIP + 5.5, taban=TABAN)
f = lambda P: [[round(float(a), 1), round(-float(b), 1)] for a, b in P]
json.dump(dict(cadde={}, yol=[dict(kind=t, pts=f(P)) for P, hw, t in S.YOL] + [dict(kind='street', pts=f([(x + a * k * math.sin(i * pi / 10), z + b * k * math.cos(i * pi / 10)) for i in range(21)])) for x, z, a, b in S.MEY.values() for k in ((.55,) if a < 30 else (.25, .5, .78))]), open(KOK + 'godot/data/world/iwa_yol.json', 'w'), separators=(',', ':'))
N, rs = 900, 2.; g = (np.arange(N) + .5) * rs - N * rs / 2; GX, GZ = np.meshgrid(g, g); m = (np.abs(GX) < RY + 10) & (np.abs(GZ) < RY + 10); O = np.zeros((N, N), np.float32); iz, ix = np.clip(np.round(GZ).astype(int) - S.M0, 0, S.W - 1), np.clip(np.round(GX).astype(int) - S.M0, 0, S.W - 1); O[m] = ARZ[iz, ix][m]
O[np.hypot(GX, GZ) > RY + 8] = 0; (O + TABAN).astype('<f4').tofile(KOK + 'godot/data/world/sehir/iwa_arazi.bin'); json.dump(dict(n=N, res=rs, fade=8.), open(KOK + 'godot/data/world/sehir/iwa_arazi.json', 'w'))
from PIL import Image; Image.fromarray(np.clip((ARZ - DIP) / 62 * 255, 0, 255).astype(np.uint8)).save(KOK + '_tmp/sehir/iwa_yuk.png')
import subprocess, sys; subprocess.run([sys.executable, KOK + 'plan/kaya_agac.py', 'iwa'], check=True)   # kaya üstü ağaçları gerçek yüzeye
