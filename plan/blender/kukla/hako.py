"""Kutu (klan 306), içinden çıkan kanatlı kukla ve küçük toprak örümceği (klan 316). Kendi tasarımımız. Oyun ekseni: +Y yukarı, yüz -Z.
Köşe alfası = malzeme: 1 taş, .8 metal, .6 tüy, .4 kor, .2 kemik/pençe. Örümcekte renk = (ton, bacak sırası/8, bacak boyunca 0..1), alfa = sırt lekesi.
blender -b --python plan/blender/kukla/hako.py -> godot/assets/fx_bl/kukla/{hako,satori,orumcek}.glb"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
TAS, TAS_A, TAS_K = H('3B3136'), H('6A5A5C'), H('1C1418')
KOR, KOR_A = H('C53C22'), H('FFB94B')
TUY, TUY_A, TUY_K = H('33262F'), H('6B5560'), H('190F16')
KEMIK, KEMIK_K = H('E3D2B4'), H('8D6F55')
TS, MT, TY, KR, KM = 1., .8, .6, .4, .2
S = 6.0
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
AY = np.diag([-1., 1., 1.])


# ------------------------------------------------------------------ yüz kabartması (yükseklik alanı)
def cizgi(U, V, P_, w):
    """çoklu çizgiye uzaklıktan yuvarlak sırt 0..1; uçlara doğru incelir"""
    P_ = np.array(P_, float); en = np.full(U.shape, 9.); top_ = len(P_) - 1
    for i in range(top_):
        a, b = P_[i], P_[i + 1]; d = b - a; t = np.clip(((U - a[0]) * d[0] + (V - a[1]) * d[1]) / (d @ d), 0, 1)
        s = (i + t) / top_; q = np.hypot(U - a[0] - d[0] * t, V - a[1] - d[1] * t) / (w * (.35 + .65 * np.sin(np.pi * np.clip(s * .8 + .15, 0, 1)))); en = np.minimum(en, q)
    return np.sqrt(np.clip(1 - en ** 2, 0, 1))


def el_(U, V, x, y, a, b): return np.hypot((U - x) / a, (V - y) / b)


def yuz(k):
    n = 116; u = np.linspace(-1, 1, n); U, V = np.meshgrid(u, u); A = np.abs(U)
    h = .34 * np.sqrt(np.clip(1 - el_(U, V, 0, -.02, .80, .96) ** 4, 0, 1)); mas = ss(1.0, .93, el_(U, V, 0, -.02, .80, .96))
    if k == 0:      # uğuldayan: yuvarlak dev ağız, yukarı kalkık alev kaşlar
        ag = el_(A, V, 0, -.40, .40, .43); goz = el_(A, V + .35 * (A - .36), .36, .36, .20, .085)
        kas = [[(.08, .40), (.24, .54), (.46, .66), (.70, .86)], [(.52, .50), (.68, .58), (.82, .74)]]; yan = [[(.56, .20), (.70, .02), (.70, -.26), (.56, -.56)]]; b0, b1 = .13, .30
    elif k == 1:    # sırıtan: geniş hilal ağız, kısık göz, burgulu yanak
        ag = np.maximum(el_(A, V, 0, -.18, .62, .52), (V + .20 - .42 * A ** 2) * 9 + 1) * 1.; goz = el_(A, V - .22 * np.cos((A - .36) * 7) + .1, .36, .36, .22, .065)
        kas = [[(.12, .58), (.32, .72), (.54, .64), (.68, .44)]]; yan = [[(.60, .12), (.74, .20), (.76, .02), (.64, -.04), (.62, .08)], [(.70, -.16), (.66, -.40), (.50, -.62)]]; b0, b1 = .17, .20
    elif k == 2:    # öfkeli: köşeli ağız, çatık kalın kaş, çene boynuzu
        ag = np.maximum(np.abs(U) / (.46 - .14 * (V + .42)), np.abs(V + .42) / .30); goz = el_(A, V - .45 * (A - .34), .34, .28, .20, .075)
        kas = [[(.05, .36), (.22, .44), (.48, .62), (.76, .70)], [(.10, .60), (.26, .74), (.40, .90)]]; yan = [[(.60, .10), (.76, -.10), (.72, -.40)], [(.46, -.80), (.62, -.70), (.76, -.84)]]; b0, b1 = .19, .24
    else:           # uyuyan: dar uzun ağız, kapalı kapak, gözyaşı olukları
        ag = el_(A, V, 0, -.46, .24, .40); goz = np.abs(V - .30 + .12 * np.cos((A - .36) * 8)) / .035 + np.maximum(0, np.abs(A - .36) - .20) * 40
        kas = [[(.10, .52), (.30, .60), (.52, .56), (.70, .40)]]; yan = [[(.36, .16), (.38, -.14), (.34, -.46)], [(.52, .14), (.56, -.18), (.50, -.52)]]; b0, b1 = .11, .36
    for q in kas: h = np.maximum(h, h + .24 * cizgi(A, V, q, .085))
    for q in yan: h = np.maximum(h, h + .16 * cizgi(A, V, q, .060))
    h += .30 * np.clip(1 - el_(A, V, 0, .10, b0, b1) ** 2, 0, 1) ** .6 * mas                      # burun
    h += .10 * np.exp(-((goz - 1.45) / .30) ** 2) * mas; h -= .30 * ss(1.12, .75, goz) * mas      # göz kapağı + çukur
    h += .20 * np.exp(-((ag - 1.18) / .16) ** 2); ic = ss(1.06, .92, ag); h = h * (1 - ic) - .75 * ic     # dudak + ağız kuyusu
    rng = np.random.RandomState(k + 4)
    for _ in range(7):       # yontu ve çatlak
        x, y = rng.uniform(-.75, .75), rng.uniform(-.8, .9); Q = [(x, y)]
        for _ in range(4): x += rng.uniform(-.10, .10); y -= rng.uniform(.03, .11); Q.append((x, y))
        h -= .05 * cizgi(U, V, Q, .014) * (1 - ic)
    for _ in range(5): e = np.pad(h, 1, 'edge'); h = e[1:-1, 1:-1] * .4 + (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) * .15
    W, Yk = S * .44, S * .455; X, Yy = U * W, S * .5 + V * Yk; Z = -S * .5 - h
    bl = h.copy()
    for _ in range(26): e = np.pad(bl, 1, 'edge'); bl = (e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 4
    kav = np.clip((h - bl) * 5.5, -1, 1); C = np.zeros(U.shape + (4,)); ana = np.array(TAS); ac = np.array(TAS_A); ko = np.array(TAS_K)
    kp = np.clip(kav, 0, 1)[..., None]; kn = np.clip(-kav * 1.3, 0, 1)[..., None]; C[..., :3] = ana * (1 - kp) + ac * kp; C[..., :3] = C[..., :3] * (1 - kn) + ko * kn; C[..., 3] = TS
    kr = (ag < .93) | ((goz < .72) & (k != 3)); C[kr, :3] = KOR; C[kr, 3] = KR
    p = P(); V_ = np.stack([X, Yy, Z], -1).reshape(-1, 3); F = []
    for j in range(n - 1):
        for i in range(n - 1): a = j * n + i; F.append((a, a + n, a + n + 1, a + 1))
    p.ek(V_, F, C.reshape(-1, 4))
    q = P(); return q.tasi(p, rot('y', -90 * k))


def govde_k():
    p = P(); d = S / 2; t = .30
    for k in range(4):
        q = P(); M = rot('y', -90 * k)
        kutu(q, (0, d, -d + 1.05), (S - 1.6, S - .3, t), TAS_K, TS, pah=.1)
        for x in (-1, 1): kutu(q, (x * (d - .16), d, -d - .02), (.42, S + .06, .30), kar(TAS, TAS_A, .25), TS, pah=.25)
        for y in (.17, S - .17): kutu(q, (0, y, -d - .04), (S - .5, .36, .30), TAS, TS, pah=.25)
        for i in range(9): kutu(q, (0 + (i - 4) * .56, S - .17, -d - .20), (.30, .17, .10), kar(TAS, TAS_A, .55), TS, pah=.3)
        for y in (.75, 2.2, 3.8, 5.25): kutu(q, (-d + .16, y, -d - .16), (.50, .26, .14), METAL, MT, pah=.3); mil(q, (-d + .16, y, -d - .24), .045, .05, 'z')
        p.tasi(q, M)
    kutu(p, (0, .15, 0), (S - .4, .3, S - .4), TAS_K, TS); return p


def kapak_k(sx):
    """üst kapağın yarısı: köken dış kenardaki menteşede, içe uzar"""
    p = P(); w = S / 2 + .12; kutu(p, (-sx * w / 2, .10, 0), (w - .02, .34, S + .24), TAS, TS, pah=.28)
    for z in (-2., 0, 2.): kutu(p, (-sx * w * .48, .30, z), (w * .86, .13, .46), METAL, MT, pah=.3); mil(p, (0, .12, z), .12, .62, 'z')
    for i in range(6): kutu(p, (-sx * (w - .10), .24, (i - 2.5) * .98), (.22, .30, .52), kar(TAS, TAS_A, .5), TS, pah=.3)
    return p


# ------------------------------------------------------------------ kanatlı kukla
def telek(p, k, yon, L, w, renk, uc, bom=.12, don=0.):
    """tek telek: ortada sap, iki yanda hafif çatı; yon düzlemi XY, bom = dışa bombe"""
    yon = np.array((yon[0], yon[1], 0.), float); yon /= np.linalg.norm(yon); sg = np.array((-yon[1], yon[0], 0.)); V, C, F = [], [], []; n = 7
    for i in range(n + 1):
        u = i / n; g = w * (min(1, u * 5 + .25)) * (1 - max(0, (u - .62) / .38) ** 2.2) * (.90 if i % 3 == 2 else 1.); o = np.array(k) + yon * L * u + np.array((0, 0, 1.)) * (bom * L * math.sin(u * 2.4) * .5) + sg * (-.10 * L * u * u * don)
        for x, z, t in ((-g * .62, .035, .18), (0, 0, .75), (g, .055, 0.)):
            V.append(o + sg * x + np.array((0, 0, z * w * 4))); C.append((*kar(ton(renk, .72 + .4 * u), uc, t * (.35 + .65 * u)), TY))
    for i in range(n):
        for j in range(2): a = i * 3 + j; F.append((a, a + 1, a + 4, a + 3))
    p.ek(V, F, C)


def kanat(par, sx):
    """0 kol, 1 ön, 2 uç: eklem kökende, kemik +X'e; telekler aşağı ve dışa"""
    p = P(); L = (1.25, 1.55, 1.05)[par]; r = (.13, .10, .075)[par]
    tup(p, [(0, 0, 0), (L * .3, .06, 0), (L * .7, .05, 0), (L, 0, 0)], [r, r * 1.15, r * .9, r * .7], kar(TUY, KEMIK_K, .35), KM, 10); top(p, (0, 0, 0), r * 1.35, KEMIK_K, KM); mil(p, (0, 0, 0), r * .45, r * 3.2, 'z')
    a0, a1, n, B = ((-92, -84, 5, 1.35), (-84, -62, 7, 2.1), (-60, -6, 8, 2.75))[par]
    for i in range(n):
        u = (i + .5) / n; a = math.radians(a0 + (a1 - a0) * u); b = B * ((1 - .06 * abs(i - n * .5)) if par < 2 else (1.05 - .42 * u)); telek(p, (L * u, 0, .05 + .006 * i), (math.cos(a), math.sin(a)), b, .17 if par < 2 else .13, TUY, TUY_A, don=1)
    for i in range(n + 1):      # örtü tüyleri
        u = (i + .2) / (n + 1); a = math.radians(a0 + (a1 - a0) * u + 5); telek(p, (L * u, .03, -.03), (math.cos(a), math.sin(a)), B * .42, .14, TUY_K, KOR, don=1)
    q = P(); return q.tasi(p, AY if sx < 0 else None)


def gov_s():
    p = P(); pr = [(.10, .98, TUY_K), (.36, .90, TUY), (.52, .62, TUY), (.56, .28, TUY), (.48, -.06, TUY), (.30, -.42, TUY_K), (.20, -.72, TUY_K), (.24, -.92, TUY), (.10, -1.06, TUY_K)]; dolu(p, pr, 20, TUY, TY, ez=.78)
    for y, r in ((.66, .545), (.46, .575), (-.32, .39), (-.52, .30)): kabuk(p, [(r * .98, y + .05), (r * 1.05, y), (r * .98, y - .05)], -150, 150, 18, .05, KEMIK_K, KM, ez=.80, kenar=KEMIK)
    rng = random.Random(5)
    for h in range(3):      # boyunsuz yaka: dik tüy çelengi
        for i in range(13):
            a = math.radians(-155 + 310 * i / 12 + h * 9); q = P(); telek(q, (0, 0, 0), (rng.uniform(-.12, .12), 1), .95 - h * .22 + rng.uniform(-.1, .12), .10, TUY if h else TUY_K, KOR if h == 1 else TUY_A, .3); p.tasi(q, rot('y', -math.degrees(a)) @ rot('x', -26 - h * 16), (math.sin(a) * (.20 + .08 * h), .80 - .06 * h, -math.cos(a) * (.16 + .06 * h)))
    kabuk(p, [(.565, .30), (.61, .25), (.575, .20)], -62, 62, 16, .10, KEMIK_K, KM, ez=.82, kenar=KEMIK)      # üst çene kemeri
    for i in range(7): x = (i - 3) / 3; a = math.radians(x * 50); L = .15 + .13 * (abs(x) > .6); tup(p, [(math.sin(a) * .59, .22, -math.cos(a) * .49), (math.sin(a) * .60, .22 - L * .6, -math.cos(a) * .51), (math.sin(a) * .57, .22 - L, -math.cos(a) * .47)], [.045, .032, .004], KEMIK, KM, 7)
    q = P(); top(q, (0, 0, 0), 1, KOR, KR, 14, .40, .15, .06); p.tasi(q, None, (0, .10, -.40)); return p


def cene_s():
    p = P(); kabuk(p, [(.56, -.02), (.60, -.09), (.50, -.20), (.34, -.26)], -58, 58, 16, .08, KEMIK_K, KM, ez=.84, kenar=KEMIK)
    for i in range(6): a = math.radians((i - 2.5) * 18); tup(p, [(math.sin(a) * .57, -.04, -math.cos(a) * .48), (math.sin(a) * .56, .10, -math.cos(a) * .47)], [.040, .004], KEMIK, KM, 7)
    return p


def kol_s(par, sx):
    p = P()
    if par == 0: tup(p, [(0, 0, 0), (.05, -.35, 0), (.04, -.85, 0)], [.13, .11, .08], TUY, TY, 10); top(p, (0, 0, 0), .16, KEMIK_K, KM); mil(p, (0, 0, 0), .05, .36)
    else:
        tup(p, [(0, 0, 0), (0, -.4, -.03), (0, -.80, 0)], [.085, .13, .07], TUY, TY, 10); mil(p, (0, 0, 0), .045, .24)
        for i in range(8): a = math.radians(i * 45); q = P(); telek(q, (0, 0, 0), (0, -1), .46, .09, TUY_K, TUY_A); p.tasi(q, rot('y', math.degrees(a)) @ rot('x', 14), (math.sin(a) * .10, -.42, math.cos(a) * .10))
        for f in range(4): x = (f - 1.5) * .07; tup(p, [(x, -.78, 0), (x * 1.9, -.98, -.07), (x * 2.2, -1.16, -.05), (x * 2.1, -1.34, .06)], [.040, .034, .024, .003], KEMIK_K, KM, 7, KEMIK)
    q = P(); return q.tasi(p, AY if sx < 0 else None)


def bacak_s():
    p = P(); tup(p, [(0, 0, 0), (.02, -.35, -.14), (0, -.62, .06), (0, -.98, 0)], [.15, .13, .075, .06], TUY, TY, 10, KEMIK_K); mil(p, (0, -.02, 0), .05, .34)
    for f in range(4): x = (f - 1) * .12 if f < 3 else 0; z = -.30 if f < 3 else .22; tup(p, [(0, -.95, 0), (x * .7, -.98, z * .6), (x, -1.10, z)], [.045, .036, .004], KEMIK_K, KM, 7, KEMIK)
    return p


def kuyruk():
    p = P(); Yl = [(0, 0, 0), (0, -.25, .45), (.06, -.10, .95), (.10, .30, 1.30), (.05, .75, 1.35)]; tup(p, Yl, [.09, .075, .06, .05, .04], TUY, TY, 8, KEMIK_K)
    for i in range(6): q = P(); telek(q, (0, 0, 0), (math.sin((i - 2.5) * .32), 1), .75, .09, TUY_K, KOR); p.tasi(q, rot('x', -12), (.05, .72, 1.35))
    return p


# ------------------------------------------------------------------ örümcek
def orumcek():
    p = P(); bd = lambda t, l=0.: ((t, 0, 0), l)
    def kure(c, r, ex, ey, ez, t0, t1, leke):
        q = P(); top(q, (0, 0, 0), r, (1, 1, 1), 1, 12, ex, ey, ez); V = np.array(q.v); C = []
        for v in V: k = (v[1] / (r * ey) + 1) / 2; L = 1. if leke and v[1] > r * ey * .45 and abs(v[0]) < r * .55 else 0.; C.append((t0 + (t1 - t0) * k, 0, 0, L))
        p.ek(V + np.array(c), q.f, C)
    kure((0, .17, -.10), .11, 1., .75, 1.15, .05, .55, 0); kure((0, .22, .17), .17, 1., .88, 1.2, .0, .70, 1)
    for sx in (-1, 1): q = P(); tup(q, [(sx * .04, .14, -.20), (sx * .05, .10, -.27), (sx * .025, .04, -.28)], [.024, .020, .003], (1, 1, 1), 1, 6); p.ek(q.v, q.f, [(.9, 0, 0, 0)] * len(q.v))
    for i in range(4):
        for sx in (-1, 1):
            a = math.radians((-52, -16, 20, 54)[i]); d = np.array((math.cos(a) * sx, 0, math.sin(a))); L = (.50, .44, .44, .54)[i]; o = np.array((0, .16, -.10)) + d * .08
            Yl = [o, o + d * L * .34 + (0, .20, 0), o + d * L * .60 + (0, .17, 0), o + d * L * .86 + (0, -.02, 0), o + d * L + (0, -.158, 0)]; q = P(); tup(q, Yl, [.026, .030, .021, .017, .004], (1, 1, 1), 1, 6); no = (i * 2 + (sx > 0)) / 8.
            p.ek(q.v, q.f, [(.15 + .55 * (((k // 6) % 2) if k // 6 < 4 else 1), no + .02, (k // 6) / 4, 0) for k in range(len(q.v))])
    return p


temiz(); g = nesne('govde', govde_k())
for k in range(4): nesne('yuz%d' % k, yuz(k), aci=60)
for ad, sx in (('kapakR', 1), ('kapakL', -1)): nesne(ad, kapak_k(sx), (sx * (S / 2 + .12), S + .02, 0), g)
yaz('hako')

temiz(); g = nesne('govde', gov_s()); nesne('cene', cene_s(), (0, .06, 0), g); nesne('kuyruk', kuyruk(), (0, -.95, .12), g)
for ad, sx in (('R', 1), ('L', -1)):
    a = None
    for q, (x, y, z) in enumerate(((.38, .72, .18), (1.63, .72, .18), (3.18, .72, .18))): a = nesne('kanat%s%d' % (ad, q), kanat(q, sx), (sx * x, y, z), a or g)
    a = nesne('kol%s0' % ad, kol_s(0, sx), (sx * .56, .55, -.05), g); nesne('kol%s1' % ad, kol_s(1, sx), (sx * .60, -.30, -.05), a); nesne('bacak' + ad, bacak_s(), (sx * .17, -.95, 0), g)
yaz('satori')


def kapan():
    """toprak kapak: köken menteşede (z=0), kapak -Z'ye uzar, çap 2; üstü çimenli, altında kök ve ipek astar"""
    p = P(); rng = random.Random(11); n = 30; V, C, F = [], [], []; ek = [1 + rng.uniform(-.05, .05) for _ in range(n)]
    for j, (r, y, rk) in enumerate(((.02, .17, (.62, 0, 0)), (.45, .165, (.55, 0, 0)), (.80, .13, (.66, 0, 0)), (.97, .05, (.95, 0, 0)), (1.0, -.05, (.42, 0, 0)), (.90, -.16, (.18, 0, 0)), (.70, -.13, (.10, 0, 0)), (.02, -.10, (.05, 0, 0)))):
        for i in range(n): a = 2 * math.pi * i / n; q = r * (ek[i] if r > .5 else 1); V.append((math.sin(a) * q, y + (rng.uniform(-.02, .02) if .1 < r else 0), -1 - math.cos(a) * q)); C.append((*rk, 0))
    for j in range(7):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; F.append((a, a + n, b + n, b))
    p.ek(V, F, C)
    for i in range(22):
        a = rng.uniform(0, 6.283); r = rng.uniform(.25, .9); L = rng.uniform(.12, .34); x, z = math.sin(a) * r, -1 - math.cos(a) * r; q = P(); tup(q, [(x, -.10, z), (x + rng.uniform(-.06, .06), -.10 - L * .5, z + .03), (x + rng.uniform(-.1, .1), -.10 - L, z)], [.020, .014, .002], (1, 1, 1), 1, 5); p.ek(q.v, q.f, [(.30, 0, 0, 0)] * len(q.v))
    for i in range(16):      # ağız dişleri: kenarda kabarık kesek
        a = 2 * math.pi * i / 16; q = P(); kutu(q, (0, 0, 0), (.20, .17, .15), (1, 1, 1), 1, .3); t = rng.uniform(.35, .85); p.ek(np.array(q.v) @ rot('y', rng.uniform(0, 90)).T + (math.sin(a) * .93, -.03, -1 - math.cos(a) * .93), q.f, [(t, 0, 0, 0)] * len(q.v))
    return p


def kelepce():
    """taş kelepçenin sağ yarısı: köken yerde menteşede (x=1), içe kavislenip gövdeyi kavrar"""
    p = P(); rng = random.Random(3); n = 9
    for i in range(n):
        u = i / (n - 1); a = math.radians(-8 + 118 * u); x, y = -.92 + .92 * math.cos(a) , 1.02 * math.sin(a); b = .40 - .17 * u; q = P(); kutu(q, (0, 0, 0), (b, .27, b * 1.15 + .12), (1, 1, 1), 1, .22, daral=.92)
        t = rng.uniform(.35, .62); p.ek(np.array(q.v) @ rot('z', math.degrees(a)).T @ rot('y', rng.uniform(-9, 9)).T + (x, y, 0), q.f, [(t + .35 * (v[1] > .05), 0, 0, 0) for v in q.v])
    for z in (-.15, .15): q = P(); tup(q, [(-.98, .98, z), (-1.12, .94, z), (-1.22, .80, z)], [.10, .07, .006], (1, 1, 1), 1, 6); p.ek(q.v, q.f, [(.85, 0, 0, 0)] * len(q.v))
    q = P(); tup(q, [(-.92 + 1.06 * math.cos(a), 1.16 * math.sin(a), 0) for a in np.radians(np.linspace(6, 100, 9))], [.03] * 9, (1, 1, 1), 1, 6); p.ek(q.v, q.f, [(.9, 0, 0, 1)] * len(q.v))      # doğa enerjisi damarı
    return p


temiz(); nesne('orumcek', orumcek()); nesne('kapan', kapan(), aci=50); nesne('kelepce', kelepce(), aci=30); yaz('orumcek')
