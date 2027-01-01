# Suiton: Suihachi v2 (Suiton rehberi kart 071): avuç çizgileri görünen dev su eli. Yerden yandan çıkan önkol, hedefin arkasında dik avuç,
# hedefin gövdesine yatay sarılan dört parmak (her biri 3 boğum) + dıştan kapanan başparmak (2 boğum). Boğumlar ayrı parça: oyunda
# her kare tek tek bükülür (60 kare/sn, parmaklar boğumdan sırayla kapanır). Palet D (canlı form).
# Parçalar (Godot ekseni; Blender +Y = Godot -Z):
#   el      : avuç (hedef çevresinde yay, iç yüzde avuç çizgileri) + bilek + yere inen önkol; hedef ekseni orijinde, kavrama yarıçapı 1.0
#   p1 p2 p3: işaret parmağı boğumları, kök orijinde, +Y (Godot -Z) boyunca 1.6 / 1.35 / 1.1 m (öteki parmaklar ölçekli)
#   b1 b2   : başparmak boğumları 1.25 / 1.0 m
#   etek    : önkolun yerden çıktığı yerdeki kırık taç + yerde yayılan etek (yarıçap 1)
#   sizinti : parmak aralığından sızan ince akış (1 m, aşağı)
#   lif     : açılırken parmak ucundan dağılan lif demeti (1 m, +Y)
#   halka   : çöküşte yere yayılan alçak dalga halkası (yarıçap 1)
#   islak   : (doku) yerde kısa ıslak leke
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(71)


def kapsul_r(L, r0, r1, kap=None):
    """kapsül profili: s ∈ [-r0, L + r1] boyunca yarıçap; uçlar yarım küre (yumuşak boğum)"""
    def f(s):
        if s < 0:
            return r0 * math.sqrt(max(0.0, 1 - (s / r0) ** 2))
        if s > L:
            return r1 * math.sqrt(max(0.0, 1 - ((s - L) / r1) ** 2))
        return r0 + (r1 - r0) * s / L
    return f


def bogum(ad, L, r0, r1, a0, a1, uc=False, m=9):
    """Tek parmak boğumu: kökü orijinde, +Y boyunca L. Yassı (genişlik > kalınlık), sırtta hafif akış sırtları, boğum şişkinliği.
    A: a0 (kök) → a1 (uç). uc: tırnaksız yuvarlak uç + uçta köpük."""
    prof = kapsul_r(L, r0, r1)
    n = 14
    ss = []
    for i in range(n + 1):
        k = i / n
        # uçlara yoğun halka (yuvarlak kapak)
        s = -r0 + (L + r0 + r1) * (0.5 - 0.5 * math.cos(k * math.pi))
        ss.append(s)
    yol = [Vector((0, s, 0)) for s in ss]
    Ltop = L + r0 + r1

    def yr(u, a):
        s = ss[0] + u * Ltop
        r = prof(s)
        sis = 1.0 + 0.10 * math.exp(-((s - 0.0) / (0.35 * r0)) ** 2)   # boğum şişkinliği
        sirt = 1.0 + 0.04 * math.cos(a * 3 + 0.5) * (1 if 0 < s < L else 0)
        return (max(r * sis, 0.003) * 0.72, max(r * sis * sirt, 0.003) * 1.2)   # (dikey, yatay)

    def rk(u, a, p):
        s = ss[0] + u * Ltop
        k = max(0.0, min(1.0, s / L))
        g = 0.0
        if uc and s > L - 0.1:
            g = 0.75
        return (0.15 + 0.2 * k, g, random.random() * 0.2 + 0.3, a0 + (a1 - a0) * k)
    y = YapA()
    # boru 'kapa' kullanmıyoruz: profil uçta zaten sıfıra iniyor
    y.ekle(boru(yol, yr, rk, m=m, kapa_bas=True, kapa_son=True, ref=(0, 0, 1)))
    return y


# ---------------------------------------------------------------- parmak ve başparmak boğumları (işaret parmağı ölçüsünde)
bogum("p1", 1.6, 0.30, 0.27, 0.62, 0.55).kur("p1")
bogum("p2", 1.35, 0.27, 0.24, 0.55, 0.42).kur("p2")
bogum("p3", 1.1, 0.24, 0.17, 0.42, 0.12, uc=True).kur("p3")
bogum("b1", 1.25, 0.36, 0.32, 0.6, 0.5).kur("b1")
bogum("b2", 1.0, 0.32, 0.22, 0.5, 0.15, uc=True).kur("b2")

# ---------------------------------------------------------------- avuç + bilek + önkol (tek parça)
el = YapA()
# avuç: hedef çevresinde yay (φ 158° → 66°), dik elips kesit; iç yüzde 3 avuç çizgisi (oluk), parmak kökü tarafında boğum tümsekleri
Rp = 1.3
n_av = 18
yol = []
for i in range(n_av + 1):
    u = i / n_av
    ph = math.radians(158 - 92 * u)
    yol.append(Vector((math.cos(ph) * Rp, math.sin(ph) * Rp, 1.17 + 0.05 * math.sin(u * 3))))
cizgiler = [(0.35, 0.25, 0.5), (0.62, -0.15, 0.35), (0.45, 0.55, 0.3)]   # (u merkez, z ofseti, eğim) iç yüzde oluk


def av_r(u, a):
    # boru kesiti: cos(a) = dikey (yukarı), sin(a) > 0 = içe (hedefe)
    yuk = 0.98 * (1.0 - 0.08 * u)
    kal = 0.34
    z = math.cos(a)
    # parmak kökü ucunda (u→1) dört boğum tümseği: yukarı-aşağı dizilmiş
    if u > 0.8:
        tum = 0.0
        for zc in (0.66, 0.2, -0.26, -0.68):
            tum += math.exp(-((z - zc) / 0.13) ** 2)
        kal *= 1.0 + 0.35 * tum * (u - 0.8) / 0.2
    # iç yüzde avuç çizgileri (sığ oluk)
    ic = max(0.0, math.sin(a))
    oluk = 0.0
    for uc_, zo, eg in cizgiler:
        zz = z - zo - eg * (u - uc_)
        if abs(u - uc_) < 0.28:
            oluk += math.exp(-(zz / 0.05) ** 2) * (1 - abs(u - uc_) / 0.28)
    kal *= 1.0 - 0.22 * oluk * ic
    return (yuk, kal)


def av_c(u, a, p):
    g = 0.0
    if math.cos(a) > 0.85 and math.sin(a) < 0.2:
        g = 0.65 + 0.2 * nz(p, 3.0)   # üst dış kenarda kırılan su
    return (0.1, g, 0.5 + 0.2 * nz(p, 2.0), 0.88 + 0.1 * u)


el.ekle(boru(yol, av_r, av_c, m=16, ref=(0, 0, 1)))
# bilek + önkol: avucun φ=158° ucundan dışa ve aşağı, yerin altına
w0 = yol[0]
kol = catmull([w0 + Vector((0.25, -0.15, 0.0)), w0, w0 + Vector((-0.75, 0.25, -0.12)), Vector((-2.7, 1.15, 0.25)),
               Vector((-3.55, 1.45, -0.7)), Vector((-3.95, 1.6, -1.9))], 16)


def kol_r(u, a):
    r = 0.62 + 0.42 * u
    return (r * 0.88, r * 1.12)


def kol_c(u, a, p):
    g = 0.0
    if p.z > 1.0 and math.cos(a) > 0.7:
        g = 0.62
    return (0.05, g, 0.4 + 0.2 * nz(p, 1.5), 0.93 + 0.07 * u)


el.ekle(boru(kol, kol_r, kol_c, m=14, kapa_bas=True, kapa_son=False, ref=(0, 0, 1)))
el.kur("el")

# ---------------------------------------------------------------- etek: yerden çıkışta kırık taç (dik dudaklar) + yerde yayılan alçak etek
et = YapA()
N = 40


def et_p(u, v):
    # u: içten dışa (0..1), v: çevre
    a = v * math.tau
    dudak = 0.55 + 0.35 * max(0.0, math.sin(a * 7 + 1.3)) + 0.25 * nz((math.cos(a) * 2, math.sin(a) * 2, 0.4), 1.0)
    # profil: iç kenar yüksek dudak (u=0), dışa doğru alçalan etek
    r = 0.72 + (0.55 + 0.25 * nz((math.cos(a) * 1.7, math.sin(a) * 1.7, 2.2), 1.0) + 0.1 * math.sin(a * 5)) * u
    z = dudak * (1 - u) ** 2.2 + 0.03
    if u < 0.12:
        r = 0.72 + 0.12 * (u / 0.12) - 0.08 * (1 - u / 0.12)
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def et_c(u, v, p):
    g = 0.8 if u < 0.15 else (0.65 if 0.8 < u < 0.92 and math.sin(v * 37) > 0.3 else 0.0)
    return (u, g, 0.3, 1.0 - 0.6 * u)


et.ekle(izgara(10, N, et_p, et_c, kapali_v=True))
et.kur("etek")

# ---------------------------------------------------------------- sızıntı: parmak aralığından dökülen ince, dalgalı akış + uçta damla
sz = catmull([Vector((0, 0, 0)), Vector((0.05, 0.12, -0.3)), Vector((-0.04, 0.18, -0.65)), Vector((0.02, 0.2, -1.0))], 12)
boru(sz, lambda u, a: (0.07 + 0.03 * math.sin(u * 9)) * (1 - 0.3 * u) + (0.06 * math.exp(-((u - 0.95) / 0.07) ** 2)),
     lambda u, a, p: (u, 0.7 if u < 0.12 else 0.0, 0.5, 1.0 - 0.7 * u), m=7).kur("sizinti")

# ---------------------------------------------------------------- lif demeti: kökte birleşik, uca doğru ayrılan 6 ince lif
lf = YapA()
for k in range(6):
    ac = k / 6 * math.tau
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        pts.append(Vector((math.cos(ac) * 0.35 * u ** 1.3 + 0.06 * math.sin(u * 7 + ev * 6),
                           u * random.uniform(0.85, 1.1),
                           math.sin(ac) * 0.35 * u ** 1.3 - 0.25 * u * u)))
    lf.ekle(boru(pts, lambda u, a: 0.045 * (1 - u) ** 0.8 + 0.004, lambda u, a, p, ev=ev: (u, 0.0, ev, 0.9 - 0.85 * u), m=5))
lf.kur("lif")

# ---------------------------------------------------------------- çöküş halkası: alçak, dışa devrilen dalga sırtı + köpüklü tepe
hl = YapA()


def hl_p(u, v):
    a = v * math.tau
    # u: kesit boyunca (iç taban → tepe → dış taban)
    cr = 0.06 * nz((math.cos(a) * 3, math.sin(a) * 3, 1.0), 1.0)
    r = 0.78 + 0.34 * u + cr
    z = 0.32 * math.sin(u * math.pi) ** 1.4 * (1 + 0.4 * max(0.0, math.sin(a * 5 + 0.7)))
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def hl_c(u, v, p):
    g = 0.78 if 0.45 < u < 0.75 else 0.0
    return (u, g, 0.2, 1.0 - 0.5 * abs(u - 0.5))


hl.ekle(izgara(8, 44, hl_p, hl_c, kapali_v=True))
hl.kur("halka")

# ---------------------------------------------------------------- ıslak leke dokusu (koyu, düzensiz sınır, 2 ton)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.75 + 0.14 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 0.7))) + 0.05 * math.sin(a * 9)
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            px[i:i + 4] = [0.05, 0.09, 0.12, 0.55 if k < 0.8 else 0.38]
disa_aktar("suiton_suihachi", {"islak": (S, px)})

# ---------------------------------------------------------------- poz (oyundaki ile aynı hesap): kapalı parmaklar hedef çevresinde yay çizer
PARMAK = [(1.82, 1.0), (1.37, 1.08), (0.92, 1.0), (0.5, 0.82)]   # (yükseklik, ölçek)
BOY = [1.6, 1.35, 1.1]


def parmak_zinciri(z, s, kap, Rc=1.25, ph0=66.0):
    """kap: boğum başına kapanma (0 açık, 1 kapalı). Dönen: [(kök, yön)]"""
    ph = math.radians(ph0)
    p = Vector((math.cos(ph) * Rc, math.sin(ph) * Rc, z))
    acik = ph - math.pi / 2 + math.radians(30)
    out = []
    for j in range(3):
        L = BOY[j] * s
        d_ = 2 * math.asin(min(0.99, L / (2 * Rc)))
        kapali = ph - d_ / 2 - math.pi / 2
        th = acik + (kapali - acik) * kap[j]
        yon = Vector((math.cos(th), math.sin(th), (z - 1.17) * 0.18 * (1 - kap[j])))
        yon.normalize()
        out.append((p.copy(), yon))
        p = p + yon * L
        ph = ph - d_ * kap[j] + 0.0
        acik = th - math.radians(8)
    return out


def yerlestir(ad, kok, yon, s):
    me = bpy.data.objects[ad].data
    ob = bpy.data.objects.new(ad + "_k", me)
    bpy.context.scene.collection.objects.link(ob)
    q = yon.to_track_quat('Y', 'Z')
    ob.matrix_world = Matrix.Translation(kok) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
    return ob


if "--onizle" in sys.argv:
    for z, s in PARMAK:
        for j, (k, d) in enumerate(parmak_zinciri(z, s, [1, 1, 1])):
            yerlestir("p%d" % (j + 1), k, d, s)
    # başparmak: dıştan, ters yönde
    Rt = 2.05
    ph = math.radians(160)
    p = Vector((math.cos(ph) * Rt, math.sin(ph) * Rt, 1.2))
    for j, L in enumerate([1.25, 1.0]):
        d_ = 2 * math.asin(L / (2 * Rt))
        th = ph + d_ / 2 + math.pi / 2
        yon = Vector((math.cos(th), math.sin(th), -0.05))
        yerlestir("b%d" % (j + 1), p, yon.normalized(), 1.0)
        p = p + yon.normalized() * L
        ph += d_
    for ad in ("p1", "p2", "p3", "b1", "b2"):
        bpy.data.objects[ad].location = (8, 8, -20)
    onizle("suiton_suihachi", "sD", yerlesim={"etek": (-3.35, 1.3, 0.0), "sizinti": (1.0, -1.5, 1.6), "lif": (3.5, 2.5, 2.0), "halka": (4.5, -2.5, 0)},
           acilar=[("on", (0, -14, 4), (0, 0, 1.3), 9.0), ("yan", (14, 0.5, 4), (0, 0.5, 1.3), 9.0), ("ust", (0, -3, 16), (0, 0, 0), 11.0),
                   ("omuz", (-2.5, -9, 5), (0, 0, 1.2), 9.0)])
