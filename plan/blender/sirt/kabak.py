"""Kum kabağı (tür: kabak). ÖZGÜN TASARIM: altı dilimli (kavun gibi oluklu) alt hazne, küçük üst boğum, ağızdan akıp kurumuş kum kabuğu,
kum tepesi kuşağı, olukların içinden geçen halat askı, çivit mavisi sashiko kuşak + bel kuşağı, mantar tıpada kiremit kordon ve boncuklu püskül."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("kabak")
E.yerlestir()
g = E.o
DILIM = 6

PR = catmull([(0.0, -0.405), (0.062, -0.400), (0.118, -0.374), (0.156, -0.326), (0.173, -0.262), (0.168, -0.198), (0.141, -0.138), (0.104, -0.086),
              (0.083, -0.040), (0.080, -0.004), (0.093, 0.036), (0.112, 0.080), (0.116, 0.126), (0.100, 0.170), (0.073, 0.204), (0.053, 0.228),
              (0.047, 0.250), (0.050, 0.266), (0.060, 0.277), (0.059, 0.288), (0.044, 0.292)], 2)
PR = [(max(r, 0.0), y) for k, (r, y) in enumerate(PR) if k % 2 == 0 or 3 < k < 15]
PR[0] = (0.0, PR[0][1])


def rad(y):
    for a, b in zip(PR, PR[1:]):
        if a[1] <= y <= b[1] or b[1] <= y <= a[1]:
            t = (y - a[1]) / ((b[1] - a[1]) or 1e-9)
            return a[0] + (b[0] - a[0]) * t
    return PR[-1][0]


def oluk(a, y):
    """Alt haznenin dilimleri: oluk dar, sırt geniş; boğazda ve dipte söner. Üst boğumda hafif iz."""
    w = max(0.0, 1 - ((y + 0.250) / 0.165) ** 2)
    c = abs(math.sin(a * DILIM / 2))                          # 0 = oluk
    q = 1 - 0.150 * w * (1 - c) ** 1.5 + 0.022 * w * c
    ey = math.exp(-((y - 0.115) / 0.05) ** 2)
    q *= 1 - 0.030 * ey * (1 - c) ** 2
    return q * (1 + 0.012 * math.sin(a * 2 + 1.1 + y * 9) + 0.008 * math.sin(a * 5 - y * 21))


O = V(0.012, 0.0, -0.172)
AX = V(0.135, 1.0, -0.045)
M = eksen(O, AX)
donel(g, PR, 36, "kabak_govde", M, rf=lambda i, a, r, y: (r * oluk(a, y), y), keskin=(len(PR) - 3,))

# ağızdan akıp kurumuş kum kabuğu: kenarı damla damla, gerçek kalınlıkta
def sinir(a):
    d = 0.5 + 0.5 * math.sin(a * 5 + 0.6) * math.cos(a * 2 - 0.8)
    return 0.198 - 0.105 * d ** 1.5 - 0.020 * abs(math.sin(a * 7 + 2))

KA = 28
KY = ((0.0, 0.004), (0.25, 0.0065), (0.60, 0.0060), (0.93, 0.0078), (1.0, -0.002))
rows = []; yk = []
for k, (t, kl) in enumerate(KY):
    r_ = []; q_ = []
    for j in range(KA):
        a = 2 * math.pi * j / KA
        y = 0.262 + (sinir(a) - 0.262) * t
        r = rad(y) * oluk(a, y) + kl * (1 + 0.25 * math.sin(a * 11 + k * 2))
        r_.append(g.vert(M @ V(math.sin(a) * r, y, math.cos(a) * r))); q_.append((0.265 - y) / 0.175)
    rows.append(r_); yk.append(q_)
for k in range(len(rows) - 1):
    for j in range(KA):
        q = (j + 1) % KA
        s0, s1 = (j % (KA // 2)) / (KA // 2), (j % (KA // 2) + 1) / (KA // 2)          # çevrede iki tekrar
        g.face([rows[k][j], rows[k + 1][j], rows[k + 1][q], rows[k][q]], [(s0, yk[k][j]), (s0, yk[k + 1][j]), (s1, yk[k + 1][q]), (s1, yk[k][q])], "kum_kabuk")
    if k == 2:
        for j in range(KA):
            g.mark_sharp(rows[k + 1][j], rows[k + 1][(j + 1) % KA])

# mantar tıpa + kiremit kordon
donel(g, [(0.041, 0.278), (0.043, 0.300), (0.047, 0.326), (0.044, 0.337), (0.030, 0.341)], 14, "mantar", M, uc1=True, keskin=(2,), tt=2, s1=0.8)
for dy, r in ((0.303, 0.0475), (0.311, 0.0485)):
    halka(g, M @ V(0, dy, 0), AX, r, 0.0048, "kordon", 14, 4, boy=0.09)
bag = M @ V(0.012, 0.306, -0.050)
for sx in (-1, 1):                                             # fiyonk kulakları
    ip(g, [bag, bag + V(0.020 * sx, 0.016, -0.012), bag + V(0.044 * sx, 0.006, -0.010), bag + V(0.030 * sx, -0.012, -0.007), bag], 0.0040, "kordon", 5, 0.09)
donel(g, [(0.0, 0.010), (0.0085, 0.006), (0.0095, 0.0), (0.0085, -0.006), (0.0, -0.010)], 8, "kordon", eksen(bag, V(1, 0.1, 0)))


def yuzey(a, y, pay):
    r = rad(y) * oluk(a, y) + pay
    return M @ V(math.sin(a) * r, y, math.cos(a) * r)

# kordon ağızdan üst boğumun karnına iner, oradan serbest sallanır (sallanan parça)
a0 = math.pi * 1.10
ip(g, [bag] + [yuzey(a0 + 0.10 * k / 5, y, 0.0085) for k, y in enumerate((0.262, 0.226, 0.190, 0.152, 0.120))], 0.0042, "kordon", 5, 0.09)
kok = yuzey(a0 + 0.10, 0.120, 0.0085)
for c in "mf":
    Y = E.yer[c]; s = Ag("p"); q = Y @ kok; ol = E.gv[c].olc
    ip(s, [q + V(0, 0.004, 0), q + V(0, -0.045 * ol, -0.004), q + V(0, -0.092 * ol, -0.004)], 0.0042 * ol, "kordon", 5, 0.09)
    bc = q + V(0, -0.100 * ol, -0.004)
    donel(s, [(0.004, 0.013), (0.011, 0.008), (0.0125, 0.0), (0.011, -0.008), (0.004, -0.013)], 10, "ahsap_koyu", eksen(bc, V(0, 1, 0)))
    puskul(s, bc + V(0, -0.013, 0), V(0, -1, 0), 0.070 * ol, 0.014 * ol, "puskul", "kordon")
    E.sarkan(s, [q + V(0, 0.002, 0), q + V(0, -0.05 * ol, -0.004), q + V(0, -0.10 * ol, -0.004), q + V(0, -0.145 * ol, -0.004), q + V(0, -0.19 * ol, -0.004)], c)

# halat askı: haznenin omzunda çift halka, olukların içinden dibe inen altı kol, dipte halka
for y, r in ((-0.128, 0.0066), (-0.116, 0.0062)):
    boru(g, [yuzey(2 * math.pi * k / 24, y, r * 0.7) for k in range(24)], r, "halat", 5, kapali=True, boy=0.11)
for k in range(DILIM):
    a = 2 * math.pi * k / DILIM
    pts = [yuzey(a, y, 0.0062) for y in (-0.122, -0.150, -0.185, -0.225, -0.265, -0.305, -0.342, -0.374, -0.398)]
    ip(g, pts, 0.0056, "halat", 4, 0.11, n_per=1, uc=False)
    d = yuzey(a, -0.122, 0.010)                                # düğüm
    donel(g, [(0.0, 0.010), (0.0112, 0.003), (0.0105, -0.005), (0.0, -0.010)], 6, "halat", eksen(d, AX))
halka(g, M @ V(0, -0.399, 0), AX, 0.052, 0.0058, "halat", 12, 4, boy=0.11)

# boğazı saran kuşak: iki tur, üstte düğüm şişkinliği
for y, en_, f in ((-0.022, 0.060, 0.0), (0.004, 0.044, 0.35)):
    n = 20; H = []
    for k in range(n):
        a = 2 * math.pi * k / n
        row = []
        for u, kl in ((-1, 0.0015), (-0.92, 0.0062), (-0.35, 0.0088), (0.35, 0.0080), (0.92, 0.0062), (1, 0.0015)):
            yy = y + u * en_ / 2 + 0.006 * math.sin(a + f * 9)
            kl2 = kl + (0.0022 * math.sin(a * 3 + u * 4 + f * 5) if abs(u) < 0.5 else 0) + f * 0.012
            r = max(rad(yy) * oluk(a, yy), 0.0815) + kl2
            row.append(g.vert(M @ V(math.sin(a) * r, yy, math.cos(a) * r)))
        H.append(row)
    for k in range(n):
        A, C = H[k], H[(k + 1) % n]
        s0, s1 = k / n, (k + 1) / n
        for j in range(5):
            g.face([A[j], C[j], C[j + 1], A[j + 1]], [(s0, j / 5), (s1, j / 5), (s1, (j + 1) / 5), (s0, (j + 1) / 5)], "kusak")

# kayışlar: her gövdeye ayrı
for c in "mf":
    gv = E.gv[c]; Y = E.yer[c]; ol = gv.olc; k = E.kay[c]
    W2 = lambda x, y, z: V(x * ol, gv.ch.y + y * ol, z * ol)
    eng = Engel(gv, g, Y)
    yan = lambda sx, y, z=0.0: Y @ (M @ V(0.074 * sx, y, 0.030 + z))
    # omuz kuşağı: kabağın boğazının solundan çıkar, sol koltuk altından öne, göğsü çapraz geçip sağ omuzdan boğazın sağına döner
    yol = [yan(1, -0.010), W2(0.150, -0.085, -0.080), W2(0.190, -0.105, 0.030), W2(0.120, -0.080, 0.150), W2(0.010, 0.030, 0.175), W2(-0.085, 0.120, 0.110),
           W2(-0.112, 0.170, 0.010), W2(-0.100, 0.120, -0.110), yan(-1, 0.004)]
    a_, b_, c_ = W2(-0.105, 0.135, 0.040), W2(0.0, 0.026, 0.110), W2(0.135, -0.070, 0.060)
    P = gergin(eng, yol, 46, pay=0.004, on_duzlem=(b_, (a_ - b_).cross(c_ - b_).normalized(), 0.035 * ol))
    bant(k, eng, P, 0.088 * ol, 0.0042, "kusak", boy=0.52, nw=5, kiv=0.0048, bom=0.001, tohum=3, uc_esya=0.20,
         enf=lambda t: 0.62 + 0.38 * min(1.0, min(t, 1 - t) * 6))
    # bel kuşağı: halat halkasının iki yanından çıkar, önden dolanır
    yb = -0.165
    yolb = [Y @ (M @ V(0.118, -0.124, 0.048)), W2(0.150, yb, -0.050), W2(0.165, yb, 0.030), W2(0.100, yb, 0.150), W2(0, yb, 0.175), W2(-0.100, yb, 0.150),
            W2(-0.165, yb, 0.030), W2(-0.150, yb, -0.050), Y @ (M @ V(-0.118, -0.124, 0.048))]
    PB = gergin(eng, yolb, 40, pay=0.0045)
    bant(k, eng, PB, 0.066 * ol, 0.0045, "kusak", boy=0.52, nw=3, kiv=0.0040, bom=0.001, tohum=8, uc_esya=0.20,
         enf=lambda t: 0.55 + 0.45 * min(1.0, min(t, 1 - t) * 7))
    # önde, solda düğüm + iki serbest uç
    i = min(range(len(PB)), key=lambda q: abs(PB[q].x - 0.050 * ol) + (9 if PB[q].z < 0 else 0))
    p = PB[i]; t = (PB[i + 1] - PB[i - 1]).normalized(); n = V(p.x, 0, p.z).normalized()
    n = (n - t * n.dot(t)).normalized(); k.tut(i)
    MK = Matrix((t, V(0, 1, 0), n)).transposed().to_4x4(); MK.translation = p + n * 0.014 * ol
    dug = lambda q, a, r, y: (r * (1 + 0.07 * math.sin(a * 3 + q)), y)
    donel(k, [(0.0, 0.030), (0.017, 0.026), (0.0215, 0.010), (0.0205, -0.008), (0.016, -0.025), (0.0, -0.029)], 12, "kusak",
          MK @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Diagonal((1.25 * ol, 1.2 * ol, 0.80 * ol, 1)), rf=dug, s0=0.30, s1=0.36)
    for sx in (-1, 1):                                          # yana yatan kulak
        ku = [MK @ V(0.008 * sx, 0.004, 0.0), MK @ V(0.040 * sx * ol, 0.022 * ol, 0.006), MK @ V(0.076 * sx * ol, 0.006 * ol, 0.001)]
        boru(k, catmull(ku, 4), [0.012, 0.017, 0.021, 0.024, 0.026, 0.026, 0.024, 0.020, 0.011], "kusak", 8, yassi=(1.0, 0.42), boy=None, t0=0.25, t1=0.75)
    k.tut()
    for q, (dx, uz, e0) in enumerate(((-0.014, 0.205, 0.044), (0.016, 0.160, 0.040))):
        s = Ag("u"); s.cy, s.cg = k.son[0][i], k.son[1][i]
        r0 = MK @ V(dx * ol, -0.010 * ol, 0.004 + 0.004 * q)
        dn = (V(0, -1, 0) + t * (0.10 if q else -0.12) + n * 0.10).normalized(); yanv = t
        pts = [r0 + dn * uz * ol * j / 6 + n * 0.004 * math.sin(j * 1.1 + q) for j in range(7)]
        H = []
        for j, pp in enumerate(pts):
            e = e0 * ol * (0.55 + 0.55 * min(1, j / 3)) * 0.5
            kv = 0.0035 * math.sin(j * 0.9 + q * 2)
            w = 0.0022
            sar = 0.012 * ol if j == 6 else 0.0                # uç verev kesik
            H.append([s.vert(pp - yanv * e + n * (kv - w)), s.vert(pp + yanv * e + n * (-kv - w) - dn * sar), s.vert(pp + yanv * e + n * (-kv + w) - dn * sar), s.vert(pp - yanv * e + n * (kv + w))])
        for j in range(6):
            for a, (ta, tb) in enumerate(((0.0, 1.0), (0.97, 1.0), (1.0, 0.0), (0.0, 0.03))):
                b = (a + 1) % 4
                s.face([H[j][a], H[j][b], H[j + 1][b], H[j + 1][a]], [(0.1 + j * 0.055 + q * 0.4, ta), (0.1 + j * 0.055 + q * 0.4, tb), (0.155 + j * 0.055 + q * 0.4, tb), (0.155 + j * 0.055 + q * 0.4, ta)], "kusak")
        s.face(H[0][::-1], [(0.1, 0.1)] * 4, "kusak", False); s.face(H[-1], [(0.1, 0.1)] * 4, "kusak", False)
        E.sarkan(s, [pts[0], pts[2], pts[4], pts[6]], c)

E.cikar()
