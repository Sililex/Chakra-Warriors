# Katon: Kibaku Enjin v2 (Katon rehberi kart 15): sınırı kapalı, içinde ardışık alev cepheleri dolaşan kafes (palet F).
# Parçalar (çeper sabit ayrı kök; iç vuruşlar çeperi yeniden başlatmaz):
#   etiket : patlayıcı kâğıt (gerçek renkli: krem kâğıt, kırmızı mühür yazısı, koyu bağ şeridi; ışık alır)
#   kose   : köşede yükselen ince alev çizgisi (sınır önce köşelerden kurulur)
#   duvar  : sekizgenin bir kenarı (5 m) boyunca içe yatık alev perdesi (R = yükseklik: açılış üstten aşağı)
#   dalga  : iç alev cephesi halkası (yarıçap 1; içe yatık diller; Godot'ta daralarak merkeze yürür)
#   sutun  : dalgaların buluştuğu yerde yükselen burulmuş alev sütunu
#   doku "yanik": sekizgen yanık izi (kenarlar koyu, köşeler daha koyu)
# Eksen: zemin XY, yukarı +Z; sekizgen yarıçapı 6.5 m (oyundaki isabet yarıçapı).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(15)
RAD = 6.5
KENAR = 2 * RAD * math.sin(math.pi / 8)

# ---------------------------------------------------------------- 1) etiket: 0.16 x 0.42 kâğıt; köşe renkleri gerçek renk (Godot'ta köşe rengi malzemesi)
et = Yap()
def kart(x0, x1, y0, y1, z, renk):
    a = et.nokta(Vector((x0, y0, z)), *renk, (0, 0)); b2 = et.nokta(Vector((x1, y0, z)), *renk, (1, 0))
    c2 = et.nokta(Vector((x1, y1, z)), *renk, (1, 1)); d2 = et.nokta(Vector((x0, y1, z)), *renk, (0, 1))
    et.F.append((a, b2, c2, d2))
KAGIT = (0.93, 0.9, 0.8)
KIRMIZI = (0.68, 0.08, 0.06)
KOYU = (0.2, 0.15, 0.12)
kart(-0.08, 0.08, -0.21, 0.21, 0.0, KAGIT)
kart(-0.08, 0.08, 0.15, 0.19, 0.002, KOYU)                 # bağ şeridi
kart(-0.012, 0.012, -0.17, 0.12, 0.002, KIRMIZI)           # dikey mühür çizgisi
for i in range(5):                                         # yatay vuruşlar
    yy = -0.14 + i * 0.055
    w = 0.03 + 0.02 * (i % 2)
    kart(-w, w, yy, yy + 0.014, 0.003, KIRMIZI)
kart(-0.05, 0.05, -0.2, -0.185, 0.003, KIRMIZI)
et.kur("etiket")

# ---------------------------------------------------------------- 2) köşe çizgisi: ince, dik, hafif burulmuş (4.2 m; kafesin direği)
k = Yap()
pts = [Vector((0.03 * math.sin(i * 0.9), 0.03 * math.cos(i * 1.1), 4.2 * i / 11)) for i in range(12)]
k.ekle(tup(pts, lambda u: (0.14 * (1 - u) ** 0.4 + 0.02, 0.14 * (1 - u) ** 0.4 + 0.02), m=5, bas=1.0, ton=1.0, evre=0.1))
for i in range(3):   # dibinde kısa diller
    a = i / 3 * math.tau
    yol = egri(Vector((0, 0, 0.05)), Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1)).normalized(), 0.6, -0.5, n=5, evre=random.random())
    k.ekle(tup(yol, lambda u: (0.08 * (1 - u) + 0.005, 0.05 * (1 - u) + 0.005), m=4, bas=1.0, ton=0.7))
k.kur("kose")

# ---------------------------------------------------------------- 3) duvar: kenar boyunca (X, -K/2..K/2) perde; diller içe (+Y) yatık, 3.4 m
d = Yap()
N = 9
for i in range(N):
    x0 = -KENAR / 2 + KENAR * (i + 0.5) / N + random.uniform(-0.12, 0.12)
    ev = random.random()
    boy = random.uniform(1.9, 2.4) + 0.9 * (2 * abs((i + 0.5) / N - 0.5)) ** 2
    pts = []
    for j in range(9):
        u = j / 8
        pts.append(Vector((x0 + 0.12 * math.sin(u * 5 + ev * 6) * u, 0.55 * u ** 1.6, boy * u)))
    d.ekle(tup(pts, lambda u: (0.38 * (1 - u) ** 0.7 + 0.02, 0.12 * (1 - u) + 0.02), m=5, bas=1.0, ton=0.5 + 0.08 * (i % 2), evre=ev))
d.ekle(tup([Vector((-KENAR / 2 + KENAR * i / 10, 0.05, 0.15 + 0.05 * math.sin(i * 1.7))) for i in range(11)], lambda u: (0.25, 0.12), m=5, bas=1.0, ton=0.62))
# üst ray: köşeden köşeye 3.6 m'de ince yatay alev çizgisi (kafesin kirişi), içe sarkık
ray = [Vector((-KENAR / 2 + KENAR * i / 12, 0.25 * math.sin(i / 12 * math.pi), 3.6 - 0.35 * math.sin(i / 12 * math.pi))) for i in range(13)]
d.ekle(tup(ray, lambda u: (0.07, 0.07), m=4, bas=1.0, ton=0.9, kapa_bas=False))
for i in range(5):
    p0 = ray[1 + i * 2 + 1]
    yol = egri(p0, Vector((0, 0.3, 1)).normalized(), 0.45, -0.8, n=4, evre=random.random())
    d.ekle(tup(yol, lambda u: (0.08 * (1 - u) + 0.005, 0.03 * (1 - u) + 0.005), m=4, bas=1.0, ton=0.7, kapa_bas=False))
d.kur("duvar")

# ---------------------------------------------------------------- 4) iç dalga: yarıçap 1 halka, alçak, merkeze (içe) yatık diller
w = Yap()
M = 16
for i in range(M):
    a = i / M * math.tau
    r0 = 1.0
    p0 = Vector((math.cos(a) * r0, math.sin(a) * r0, 0.0))
    ic = Vector((-math.cos(a), -math.sin(a), 0))
    boy = random.uniform(0.11, 0.17)
    pts = [p0 + ic * boy * 0.9 * (j / 6) ** 1.3 + Vector((0, 0, boy * 1.6 * math.sin(j / 6 * math.pi * 0.6))) for j in range(7)]
    w.ekle(tup(pts, lambda u: (0.07 * (1 - u) ** 0.7 + 0.004, 0.025 * (1 - u) + 0.003), m=4, bas=1.0, ton=0.62, evre=random.random()))
cem = [Vector((math.cos(i / 40 * math.tau) * 1.0, math.sin(i / 40 * math.tau) * 1.0, 0.03)) for i in range(42)]
w.ekle(tup(cem, lambda u: (0.035, 0.06), m=4, bas=1.0, ton=0.8))
w.kur("dalga")

# ---------------------------------------------------------------- 5) sütun: 6 m, burulmuş diller, tepede açılır
s = Yap()
for i in range(6):
    a0 = i / 6 * math.tau
    ev = random.random()
    pts = []
    for j in range(12):
        u = j / 11
        a = a0 + u * 1.6
        rr = 0.6 + 0.4 * math.sin(u * math.pi) + 0.9 * u ** 3
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 6.0 * u)))
    s.ekle(tup(pts, lambda u: (0.5 * (1 - u) ** 0.6 + 0.03, 0.22 * (1 - u) ** 0.8 + 0.02), m=5, bas=1.0, ton=0.75 - 0.05 * (i % 3), evre=ev, dondur=0.5))
s.ekle(kutle("_", 0.9, -0.9, 0.95, 0.95, loblar=6, kivrim=5, lob_guc=0.2, gurultu=0.1, basik=0.8, m=12, n=7))
s.kur("sutun")

# ---------------------------------------------------------------- sekizgen yanık izi (doku merkez = sekizgen merkezi, kenar = 6.5 m)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        th = math.atan2(z, x); r = math.hypot(x, z)
        sek = math.cos(math.pi / 8) / math.cos(((th + math.pi / 8) % (math.pi / 4)) - math.pi / 8)   # sekizgen sınırı (1 = kenar)
        q = r / (0.95 * sek)
        n2 = noise.noise(Vector((x * 6, z * 6, 3.1)))
        i = (yy_ * S + xx) * 4
        if q < 1.0:
            kose = abs(((th + math.pi / 8) % (math.pi / 4)) - math.pi / 8) < 0.06 and q > 0.8
            if q > 0.88 + 0.03 * n2 or kose:
                px[i:i + 4] = [0.05, 0.035, 0.03, 0.92]
            elif q < 0.25 + 0.05 * n2:
                px[i:i + 4] = [0.06, 0.04, 0.03, 0.88]
            elif n2 > 0.15:
                px[i:i + 4] = [0.14, 0.1, 0.07, 0.45]
disa_aktar("katon_kibaku_enjin", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def _kam(*a_):
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    # önizleme: sekiz duvar ve köşe kopyası (oyundaki yerleşim), dalga 4 m'ye ölçekli
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        if i:
            for ad in ("duvar", "kose"):
                ob = bpy.data.objects[ad].copy(); ob.data = bpy.data.objects[ad].data; bpy.context.scene.collection.objects.link(ob); ob.name = "%s%d" % (ad, i)
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        dw = bpy.data.objects["duvar" if i == 0 else "duvar%d" % i]
        dw.location = (math.cos(a) * RAD * math.cos(math.pi / 8), math.sin(a) * RAD * math.cos(math.pi / 8), 0)
        dw.rotation_euler = (0, 0, a + math.pi / 2)
        ks = bpy.data.objects["kose" if i == 0 else "kose%d" % i]
        ka = a + math.pi / 8
        ks.location = (math.cos(ka) * RAD, math.sin(ka) * RAD, 0)
    bpy.data.objects["dalga"].scale = (4, 4, 4)
    onizle("katon_kibaku_enjin", "F", yerlesim={"sutun": (0, 0, 0), "etiket": (0, -RAD - 1, 0)},
           acilar=[("ust", (0, 0, 40), (0, 0, 0), 17.0), ("capraz", (14, -14, 9), (0, 0, 1.5), 18.0)])
