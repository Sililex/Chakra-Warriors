# Katon: Gōkakyū v2 (Katon rehberi kart 03, 2026-12-22): geniş alınlı, tek parça dev ateş topu. Önünde üç iri kıvrım,
# arkasında içe kapanan bir taç; kızıl hilaller gövdenin arkasında birbirini örter. Ağızdan çıkan dar boğaz topun alt üçte birine bağlanır.
# Parçalar (top yarıçapı 1; oyunda R ile ölçeklenir): alin (sarı geniş alın), govde (turuncu kütle), kivrim (öndeki üç iri kıvrım),
# hilal (arkada örtüşen kızıl hilaller), tac (arkada içe kapanan taç), bogaz (ağız → topun alt üçte biri), kalan (yerde kalan alev),
# canak (temas: yüzeye basılan geniş çanak), kurum (koyu kurum öbeği), yanık izi.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_katon_goukakyuu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(33)


def kabuk(ad, R, on_bas, ton_on, ton_arka, m=30, n=22, lob=0.0, evre=0.0):
    """Önü geniş ve hafif basık (alın), arkası yuvarlak kapalı kabuk. R kanalı: önden arkaya 0..1 (arka oynak), B: önde sıcak."""
    y = Yap()
    halka = []
    for i in range(1, n):
        th = i / n * math.pi                    # 0 ön kutup, pi arka kutup
        u = i / n
        hk = []
        for j in range(m):
            a = j / m * math.tau
            r = R * (1.0 + lob * math.sin(a * 5 + evre * 7 + u * 3) * u ** 2)
            yy = math.cos(th) * r
            if yy > 0:
                yy *= on_bas                    # alın: önde basık, geniş
            rr = math.sin(th) * r * (1.0 + 0.06 * (1 - u))
            p = Vector((math.cos(a) * rr, yy, math.sin(a) * rr * 0.96))
            p += Vector((noise.noise(p * 1.7 + Vector((evre, 0, 0))), noise.noise(p * 1.7 + Vector((0, 2.3, evre))), noise.noise(p * 1.7 + Vector((5.1, 0, 1))))) * 0.04 * R
            hk.append(y.nokta(p, u ** 1.5, evre, ton_on + (ton_arka - ton_on) * u, (u, j / m)))
        halka.append(hk)
    on_p = y.nokta(Vector((0, R * on_bas, 0)), 0.0, evre, ton_on, (0.0, 0.5))
    ar_p = y.nokta(Vector((0, -R, 0)), 1.0, evre, ton_arka, (1.0, 0.5))
    for j in range(m):
        y.F.append((halka[0][(j + 1) % m], halka[0][j], on_p))
        y.F.append((halka[-1][j], halka[-1][(j + 1) % m], ar_p))
    for i in range(len(halka) - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    return y


# ---------------------------------------------------------------- 1) alın: geniş sarı ön yüz (gövdenin önünde, biraz dışarıda; arka yarısı yok)
al = Yap()
m_, n_ = 28, 9
halka = []
for i in range(1, n_ + 1):
    th = i / n_ * math.pi * 0.47
    hk = []
    for j in range(m_):
        a = j / m_ * math.tau
        r = 1.03 + 0.05 * math.sin(a * 3 + 0.4) * (i / n_)
        p = Vector((math.cos(a) * math.sin(th) * r * 1.04, math.cos(th) * r * 0.86 + 0.02, math.sin(a) * math.sin(th) * r * 0.98))
        hk.append(al.nokta(p, (i / n_) ** 2 * 0.5, 0.2, 1.0 - 0.42 * (i / n_) ** 1.3, (i / n_, j / m_)))
    halka.append(hk)
c0 = al.nokta(Vector((0, 0.9, 0)), 0.0, 0.2, 1.0, (0.0, 0.5))
for j in range(m_):
    al.F.append((halka[0][(j + 1) % m_], halka[0][j], c0))
for i in range(n_ - 1):
    for j in range(m_):
        al.F.append((halka[i][j], halka[i][(j + 1) % m_], halka[i + 1][(j + 1) % m_], halka[i + 1][j]))
al.kur("alin")

# ---------------------------------------------------------------- 2) gövde: turuncu kapalı kütle, arkası hafif loblu
kabuk("govde", 1.0, 0.82, 0.62, 0.36, m=22, n=15, lob=0.08, evre=0.3).kur("govde")

# ---------------------------------------------------------------- 3) üç iri kıvrım: alının önünde yanlara ve geriye devrilen kalın sarı dalgalar
kv = Yap()
for k, (a0, yon) in enumerate([(math.radians(95), 1), (math.radians(215), -1), (math.radians(335), 1)]):
    pts = []
    for i in range(14):
        u = i / 13
        th = 0.25 + 1.25 * u                    # alının ortasından kenara ve arkaya
        a = a0 + yon * 0.9 * u
        r = 1.06 + 0.12 * math.sin(u * math.pi)
        pts.append(Vector((math.cos(a) * math.sin(th) * r, math.cos(th) * r * 0.9 + 0.05, math.sin(a) * math.sin(th) * r)))
    kv.ekle(tup(pts, lambda u: (0.34 * math.sin(math.pi * min(1.0, u * 1.1 + 0.08)) ** 0.7 + 0.02, 0.17 * math.sin(math.pi * min(1.0, u * 1.1 + 0.08)) ** 0.7 + 0.02),
                m=8, bas=1.0, ton=0.7, evre=k * 0.33, dondur=0.3))
kv.kur("kivrim")

# ---------------------------------------------------------------- 4) hilaller: arka yarıyı saran, birbirini örten kızıl hilaller (6)
hl = Yap()
for k in range(6):
    a0 = k / 6 * math.tau + random.uniform(-0.2, 0.2)
    pts = []
    for i in range(12):
        u = i / 11
        th = math.radians(70 + 95 * u)          # yandan arkaya
        a = a0 + 1.2 * (u - 0.5)
        r = 1.04 + 0.1 * math.sin(math.pi * u)
        pts.append(Vector((math.cos(a) * math.sin(th) * r, math.cos(th) * r, math.sin(a) * math.sin(th) * r)))
    hl.ekle(tup(pts, lambda u: (0.36 * math.sin(math.pi * u) ** 0.8 + 0.015, 0.1 * math.sin(math.pi * u) ** 0.8 + 0.01), m=6, bas=1.0, ton=0.3, evre=k * 0.17))
hl.kur("hilal")

# ---------------------------------------------------------------- 5) taç: arka kenardan geriye çıkıp eksene doğru içe kapanan diller (9)
tc = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 0.82, -0.55, math.sin(a) * 0.82))
    boy = random.uniform(1.3, 2.1) * (1.15 if math.sin(a) > 0.3 else 1.0)     # üst taraf biraz uzun
    pts = []
    for i in range(9):
        u = i / 8
        rr = 0.82 + 0.28 * math.sin(u * math.pi * 0.7) - 0.75 * u ** 1.6       # önce dışa, sonra içe kapanır
        pts.append(Vector((math.cos(a) * max(0.05, rr), -0.55 - boy * u, math.sin(a) * max(0.05, rr))))
    kal = random.uniform(0.22, 0.32)
    tc.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.75 + 0.01, kal * 0.55 * (1 - u) ** 0.75 + 0.01), m=5, bas=1.0, ton=0.45, dondur=0.9))
tc.kur("tac")

# ---------------------------------------------------------------- 6) boğaz: ağızdan (0,0,0) çıkıp öne ve hafif aşağı uzanan dar alev boynu (uzunluk 1, Godot'ta topa göre ölçeklenir)
pts = [Vector((0.03 * math.sin(u * 9), u, -0.12 * u * u + 0.02 * math.sin(u * 7))) for u in [i / 13 for i in range(14)]]
bg = tup(pts, lambda u: (0.05 + 0.2 * u ** 1.8, 0.05 + 0.16 * u ** 1.8), m=9, bas=1.0, ton=0.85, evre=0.6)
ob = bg.kur("bogaz")
vc = ob.data.color_attributes["Col"].data
for i, v in enumerate(ob.data.vertices):   # R: boğazda uç değil kök oynasın (ağız sabit, topa yakın kısım dalgalı)
    c = vc[i].color
    vc[i].color = (c[0] * 0.6, c[1], c[2], 1.0)

# ---------------------------------------------------------------- 7) kalan: yerde kısa yanan alev öbeği (3 dil, taban 0)
kl = Yap()
for k in range(3):
    a = k / 3 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 0))
    boy = [1.0, 0.7, 0.55][k]
    pts = [p0 + Vector((math.cos(a) * 0.12 * u, math.sin(a) * 0.12 * u, boy * u)) + Vector((0.06 * math.sin(u * 6 + k), 0.05 * math.cos(u * 5 + k), 0)) for u in [i / 8 for i in range(9)]]
    kl.ekle(tup(pts, lambda u, k=k: ((0.2 - 0.04 * k) * (1 - u) ** 0.8 + 0.005, (0.2 - 0.04 * k) * 0.7 * (1 - u) ** 0.8 + 0.005), m=6, bas=1.0, ton=0.7 - 0.1 * k))
kl.kur("kalan")

# ---------------------------------------------------------------- 8) çanak: yüzeye basılan çekirdekten dışa açılan geniş çanak (yarıçap 1, yerde +Z yukarı)
cn = Yap()
N = 14
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.08, 0.08)
    p0 = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.05))
    boy = random.uniform(0.85, 1.15)
    pts = []
    for i in range(9):
        u = i / 8
        r = 0.25 + 0.85 * u * boy
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.05 + (0.55 * u ** 1.6) * boy)) + Vector((-math.sin(a), math.cos(a), 0)) * 0.08 * math.sin(u * 5 + k))
    w = random.uniform(0.3, 0.42)
    cn.ekle(tup(pts, lambda u, w=w: (w * (1 - u) ** 0.7 + 0.01, w * 0.4 * (1 - u) ** 0.7 + 0.01), m=5, bas=1.0, ton=0.65, dondur=0.4))
taban = [Vector((math.cos(i / 30 * math.tau) * 0.45, math.sin(i / 30 * math.tau) * 0.45, 0.08)) for i in range(32)]
cn.ekle(tup(taban, lambda u: (0.3, 0.15), m=6, bas=1.0, ton=0.95))
cn.kur("canak")

# ---------------------------------------------------------------- 9) kurum: koyu, kesik kenarlı öbek
kutle("kurum", 0.5, -0.5, 0.55, 0.45, loblar=5, kivrim=6, lob_guc=0.3, kiv_guc=0.12, gurultu=0.18, basik=0.8, evre=0.55, m=16, n=11).kur("kurum")

# ---------------------------------------------------------------- yanık izi: geniş çanak izi (ortası koyu, dışa ışınsal kurum çizgileri)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.62 + 0.1 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 0.5))) + 0.05 * math.sin(a * 9)
        isin = 0.5 + 0.5 * math.sin(a * 14 + 2.0 * noise.noise(Vector((x * 2, z * 2, 1.0))))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.04 if k < 0.5 else (0.09 if k < 0.85 else 0.16)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.93 if k < 0.85 else 0.75]
        elif r < sinir + 0.3 * isin * isin and r < 0.98:
            px[i:i + 4] = [0.16, 0.11, 0.07, 0.55 * (1 - (r - sinir) / 0.3)]
disa_aktar("katon_goukakyuu", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_katon_goukakyuu_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    bpy.data.objects["bogaz"].scale = (1, 1.6, 1)
    onizle("katon_goukakyuu", "F", yerlesim={"bogaz": (0, -3.9, -0.45), "kalan": (4, 0, -1), "canak": (4, 4, -1), "kurum": (4, -4, 0)},
           renkler={"kurum": "K"}, acilar=[("on", (0, 12, 0.3), (0, 0, 0.3), 7.0)])
    cek([("yan", (14, 0, 0.5), (0, -0.5, 0), 9.0), ("capraz", (-8, 9, 4), (0, -0.5, 0), 8.0), ("arka", (5, -12, 3), (0, 0, 0), 7.0)])
    for ad in ("kivrim", "hilal", "tac", "alin", "kalan", "canak", "kurum", "bogaz"):   # kuyruk gizli: alın okunmalı
        if ad in ("tac", "kalan", "canak", "kurum", "bogaz"):
            bpy.data.objects[ad].hide_render = True
    cek([("kuyruksuz_yan", (14, 0, 0.5), (0, -0.5, 0), 9.0)])
