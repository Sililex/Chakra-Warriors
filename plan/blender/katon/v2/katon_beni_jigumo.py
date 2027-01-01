# Katon: Beni Jigumo v2 (Katon rehberi kart 45, palet S): zeminde düzensiz radyal iplikler ve aralarını bağlayan kızıl ağ.
# Ağ yatay düzlemde (XY, +Z yukarı), yarıçap 1 (Godot'ta etki yarıçapı 5.6 m ile ölçeklenir, köşeler zemine yatırılır).
# Köşe rengi: R = merkeze uzaklık (kurulum sırası: önce ana teller merkezden dışa, sonra halkalar), G = sıra evresi (tel / halka sırası),
# B = ton (düğüm en sıcak). Parçalar: isin (ana teller), halka (aralarını bağlayan sarkık kirişler), dugum (kavşaktaki sıcak düğümler),
# alev (tetikte dikleşen tel alevi: boy 1, +Y boyunca sıra diller), ip (elden yere giden ince alev ipliği, +Y boyunca kavisli).
# Çıkış: godot/data/fx_katon_beni_jigumo.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "katon_beni_jigumo"
basla(45)


def serit(y, pts, w, R, G, B):
    """zemine yatık ince tel: iki yan köşe + ortada hafif sırt (üçgen kesit); pts XY düzleminde"""
    n = len(pts)
    sol, orta, sag = [], [], []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        yan = Vector((-t.y, t.x, 0)) * (w(i / (n - 1)) * 0.5)
        sol.append(y.nokta(pts[i] + yan, R(i), G, B, (i / (n - 1), 0)))
        orta.append(y.nokta(pts[i] + Vector((0, 0, w(i / (n - 1)) * 0.45)), R(i), G, B, (i / (n - 1), 0.5)))
        sag.append(y.nokta(pts[i] - yan, R(i), G, B, (i / (n - 1), 1)))
    for i in range(n - 1):
        y.F.append((sol[i], sol[i + 1], orta[i + 1], orta[i]))
        y.F.append((orta[i], orta[i + 1], sag[i + 1], sag[i]))


# ---------------------------------------------------------------- 1) ana teller: 9 düzensiz açı, düzensiz boy, hafif kıvrık
NI = 9
acilar = []
a = random.uniform(0, 0.5)
for i in range(NI):
    acilar.append(a)
    a += math.tau / NI * random.uniform(0.6, 1.4)
olc = math.tau / a
acilar = [x * olc for x in acilar]
boylar = [random.uniform(0.86, 1.06) for _ in range(NI)]
isin = Yap()
tel_pts = []
for i, (a, L) in enumerate(zip(acilar, boylar)):
    pts = []
    for q in range(16):
        r = 0.03 + (L - 0.03) * q / 15
        aa = a + 0.05 * math.sin(r * 7 + i) * r
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0)))
    tel_pts.append(pts)
    serit(isin, pts, lambda u: 0.013 * (1.0 - 0.45 * u) + 0.004, lambda q, pts=pts: pts[q].length, i / NI, 0.35)
isin.kur("isin")


def tel_nokta(i, r):
    """i. telin r yarıçapındaki noktası"""
    pts = tel_pts[i % NI]
    for q in range(len(pts) - 1):
        if pts[q + 1].length >= r:
            w = (r - pts[q].length) / max(1e-5, pts[q + 1].length - pts[q].length)
            return pts[q].lerp(pts[q + 1], w)
    return pts[-1]


# ---------------------------------------------------------------- 2) halkalar: komşu teller arasında merkeze doğru sarkan kirişler (5 kat, düzensiz)
halka = Yap()
dug = []
katlar = [0.2, 0.36, 0.52, 0.68, 0.84]
for kk, r0 in enumerate(katlar):
    for i in range(NI):
        ra = min(r0 * random.uniform(0.92, 1.08), boylar[i] - 0.03)
        rb = min(r0 * random.uniform(0.92, 1.08), boylar[(i + 1) % NI] - 0.03)
        if kk == len(katlar) - 1 and random.random() < 0.3:
            continue   # dış katta kopuk kirişler: ağ düzenli çember gibi görünmesin
        A, Bp = tel_nokta(i, ra), tel_nokta(i + 1, rb)
        pts = []
        for q in range(9):
            u = q / 8
            p = A.lerp(Bp, u)
            p -= p.normalized() * (0.045 * r0 * math.sin(u * math.pi))   # merkeze doğru sarkma
            pts.append(p)
        serit(halka, pts, lambda u: 0.008, lambda q, pts=pts: 1.0 + kk * 0.05, (kk + i / NI) / len(katlar), 0.28)
        dug.append((A, kk))
        dug.append((Bp, kk))
halka.kur("halka")

# ---------------------------------------------------------------- 3) düğümler: kavşaklarda küçük sıcak düğüm (yassı, dört köşeli) + merkez göbeği
d = Yap()
gor = set()
for p, kk in dug:
    key = (round(p.x, 3), round(p.y, 3))
    if key in gor:
        continue
    gor.add(key)
    s = random.uniform(0.012, 0.02)
    a0 = random.uniform(0, math.pi)
    c = d.nokta(p + Vector((0, 0, s * 0.8)), p.length, random.random(), 1.0, (0.5, 0.5))
    hk = [d.nokta(p + Vector((math.cos(a0 + j * math.pi / 2) * s * (1.4 if j % 2 == 0 else 0.8), math.sin(a0 + j * math.pi / 2) * s * (1.4 if j % 2 == 0 else 0.8), 0)), p.length, random.random(), 0.8, (j / 4, 0)) for j in range(4)]
    for j in range(4):
        d.F.append((hk[j], hk[(j + 1) % 4], c))
hk = []
for j in range(10):
    aa = j / 10 * math.tau
    rr = 0.04 * (1.0 + 0.3 * math.sin(aa * 3))
    hk.append(d.nokta(Vector((math.cos(aa) * rr, math.sin(aa) * rr, 0)), 0.0, 0.0, 0.8, (j / 10, 0)))
c = d.nokta(Vector((0, 0, 0.02)), 0.0, 0.0, 1.0, (0.5, 0.5))
for j in range(10):
    d.F.append((hk[j], hk[(j + 1) % 10], c))
d.kur("dugum")

# ---------------------------------------------------------------- 4) tel alevi: boy 1 (+Y) tel boyunca sıra halinde dikleşen kızıl diller (+Z)
random.seed(4501)
al = Yap()
for q in range(6):
    u0 = 0.06 + q / 5 * 0.88 + random.uniform(-0.03, 0.03)
    p0 = Vector((random.uniform(-0.02, 0.02), u0, 0))
    boy = random.uniform(0.5, 0.95) * (1.0 - 0.35 * abs(u0 - 0.5) * 2)
    ev = random.random()
    pts = []
    for i in range(8):
        t = i / 7
        pts.append(p0 + Vector((0.05 * math.sin(t * 5 + ev * 6) * t, 0.06 * math.sin(t * 3 + ev) * t, boy * t)))
    al.ekle(tup(pts, lambda t: (0.07 * (1 - t) ** 0.85 + 0.004, 0.04 * (1 - t) ** 0.85 + 0.003), m=6, bas=1.0, ton=random.uniform(0.45, 0.7), evre=ev))
al.kur("alev")

# ---------------------------------------------------------------- 5) ip: elden yere giden ince alev ipliği (boy 1, +Y), ortası yukarı kavisli
pts = [Vector((0.015 * math.sin(i * 1.3), i / 23, 0.12 * math.sin(i / 23 * math.pi))) for i in range(24)]
tup(pts, lambda t: (0.006 + 0.003 * math.sin(t * 9), 0.006), m=5, bas=1.0, ton=0.75, evre=0.2).kur("ip")

disa_aktar(ID)
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:
        if ob.name in ("isin", "halka", "dugum"):
            ob.scale = (4, 4, 4)
    bpy.data.objects["alev"].scale = (1.2, 1.2, 1.2)
    onizle(ID, "S", yerlesim={"alev": (6.0, -1.0, 0), "ip": (6.0, 1.5, 0)},
           acilar=[("ust", (2.5, 0, 14), (2.5, 0, 0), 11.0), ("capraz", (-5, -6, 4), (1.5, 0, 0), 11.0)])
