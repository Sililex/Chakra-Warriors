# Katon: Karyū Endan v2 (Katon rehberi kart 05, 2026-12-22): uzun boyunlu tek alev ejderi. Kaş sırtları geriye yatık, alt çenesi ince, yelesi kesik.
# Parçalar: bas (kafatası + burun + geriye yatık kaş sırtları; köken = ense), cene (ince alt çene; köken = menteşe), biyik (yana savrulan bıyık),
# kas (atış öncesi ağız önünde çatallanan sıcak kaş çizgisi), boyun (boyun halkası: önü 1, arkası 0.9 yarıçap, boy 1; oyunda zincir),
# yele (kesik yele tutamı: dış virajda açılır), sarmal (temasta başa yığılıp yukarı taşan boyun kıvrımları; A = yükseklik sırası), yanık izi.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_katon_karyuu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(55)


def alfa(ob, fn):
    vc = ob.data.color_attributes["Col"].data
    for i, v in enumerate(ob.data.vertices):
        c = vc[i].color
        vc[i].color = (c[0], c[1], c[2], max(0.0, min(1.0, fn(v.co, c[0]))))


def loft(kesitler, m=12, evre=0.2):
    """kesitler: [(y, genislik, yukseklik, z_merkez, ust_bas, ton)] → kapalı gövde (ust_bas: üst yarı basıklığı)"""
    y = Yap()
    halka = []
    n = len(kesitler)
    for i, (yy, w, h, zc, ub, ton) in enumerate(kesitler):
        u = i / (n - 1)
        hk = []
        for j in range(m):
            a = j / m * math.tau
            s = math.sin(a)
            hz = h * (ub if s > 0 else 1.0)
            p = Vector((math.cos(a) * w, yy, zc + s * hz))
            p += Vector((noise.noise(p * 3 + Vector((evre, 0, 0))), 0, noise.noise(p * 3 + Vector((0, evre, 2))))) * 0.025
            hk.append(y.nokta(p, 0.15 + 0.5 * (1 - u) * 0.0 + 0.1 * u, evre, ton + 0.12 * max(0.0, s), (u, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    on = y.nokta(Vector((0, kesitler[-1][0] + 0.08, kesitler[-1][3])), 0.2, evre, kesitler[-1][5], (1.0, 0.5))
    ar = y.nokta(Vector((0, kesitler[0][0] - 0.05, kesitler[0][3])), 0.0, evre, kesitler[0][5], (0.0, 0.5))
    for j in range(m):
        y.F.append((halka[-1][j], halka[-1][(j + 1) % m], on))
        y.F.append((halka[0][(j + 1) % m], halka[0][j], ar))
    return y


# ---------------------------------------------------------------- 1) baş: ense (y −0.3) → burun ucu (y 1.75); alın yüksek, burun sivri, üst çene hattı z≈−0.05
b = loft([(-0.3, 0.42, 0.40, 0.05, 1.0, 0.4), (0.05, 0.48, 0.44, 0.1, 1.1, 0.44), (0.4, 0.46, 0.36, 0.14, 1.25, 0.5),
          (0.75, 0.36, 0.26, 0.1, 1.0, 0.54), (1.1, 0.27, 0.2, 0.06, 0.9, 0.58), (1.45, 0.2, 0.16, 0.04, 0.95, 0.62), (1.7, 0.13, 0.12, 0.05, 1.0, 0.7)], m=14)
for yon in (-1, 1):   # geriye yatık kaş sırtları: gözün üstünden çıkar, ense üstünden geriye ve yukarı süpürülür
    pts = []
    for i in range(10):
        u = i / 9
        pts.append(Vector((yon * (0.26 + 0.18 * u), 0.85 - 2.0 * u, 0.42 + 0.15 * u + 0.45 * u * u)))
    b.ekle(tup(pts, lambda u: (0.12 * (1 - u) ** 0.6 + 0.01, 0.07 * (1 - u) ** 0.6 + 0.008), m=6, bas=1.0, ton=0.92, dondur=0.2))
    # burun deliği üstündeki küçük kabarık + yanak dikeni
    yan = [Vector((yon * (0.38 + 0.2 * u), 0.1 - 0.55 * u, -0.02 + 0.06 * u)) for u in [i / 5 for i in range(6)]]
    b.ekle(tup(yan, lambda u: (0.07 * (1 - u) + 0.006, 0.05 * (1 - u) + 0.005), m=5, bas=1.0, ton=0.4))
b.kur("bas")

# ---------------------------------------------------------------- 2) alt çene: ince, menteşe (0,0,0) → uç (0, 1.55, −0.1); oyunda köken ense altına konur
pts = [Vector((0, 1.55 * u, -0.06 * u - 0.05 * math.sin(math.pi * u))) for u in [i / 9 for i in range(10)]]
tup(pts, lambda u: (0.3 * (1 - u) ** 0.8 + 0.04, 0.09 * (1 - u) ** 0.5 + 0.03), m=8, bas=1.0, ton=0.48).kur("cene")

# ---------------------------------------------------------------- 3) bıyık: burun yanından geriye ve dışa savrulan uzun ince bıyık (kök 0)
pts = [Vector((0.9 * u ** 1.2, -1.5 * u, 0.25 * math.sin(u * 4.0) - 0.2 * u)) for u in [i / 11 for i in range(12)]]
tup(pts, lambda u: (0.045 * (1 - u) ** 0.7 + 0.004, 0.035 * (1 - u) ** 0.7 + 0.004), m=5, bas=1.0, ton=0.75, dondur=1.0).kur("biyik")

# ---------------------------------------------------------------- 4) kaş çizgisi (hazırlık): ağız önünden çatallanıp yukarı-dışa kıvrılan sıcak çizgi
pts = [Vector((0.18 * u + 0.12 * u * u, 0.35 * u, 0.12 * u * u)) for u in [i / 7 for i in range(8)]]
tup(pts, lambda u: (0.025 * (1 - u) ** 0.7 + 0.003, 0.018 * (1 - u) ** 0.7 + 0.003), m=5, bas=1.0, ton=0.95).kur("kas")

# ---------------------------------------------------------------- 5) boyun halkası: köken önde (y 0), arkaya (−Y) 1 birim; oyunda −Z öne değil, sonraki halkaya bakar
#     yarıçap önde 1, arkada 0.9; üstte kesik pul sırtı. Godot: -Z = halkanın arkası (bir önceki halkaya doğru değil, sonrakine doğru)
y = Yap()
n_, m_ = 6, 11
halka = []
for i in range(n_ + 1):
    u = i / n_
    hk = []
    for j in range(m_):
        a = j / m_ * math.tau
        r = (1.0 - 0.1 * u) * (1.0 + 0.06 * math.sin(a * 3 + u * 6))
        s = math.sin(a)
        p = Vector((math.cos(a) * r, 1.06 * u - 0.03, s * r * 0.92 + 0.12 * max(0.0, s) ** 8 * math.sin(math.pi * u)))
        hk.append(y.nokta(p, 0.25 + 0.3 * max(0.0, -s), 0.1 + u * 0.5, 0.5 + 0.2 * max(0.0, s) ** 3 - 0.18 * max(0.0, -s), (u, j / m_)))
    halka.append(hk)
for i in range(n_):
    for j in range(m_):
        y.F.append((halka[i][j], halka[i][(j + 1) % m_], halka[i + 1][(j + 1) % m_], halka[i + 1][j]))
y.kur("boyun")

# ---------------------------------------------------------------- 6) yele: kesik uçlu üç dil (kök 0, +Z yukarı, geriye −Y yatar); oyunda halkanın üstüne
yl = Yap()
for k in range(3):
    x0 = (k - 1) * 0.18
    boy = [0.9, 1.3, 0.8][k]
    pts = [Vector((x0 + 0.1 * math.sin(u * 5 + k), -0.7 * u * u * boy, boy * u * (1 - 0.3 * u))) for u in [i / 7 for i in range(8)]]
    yl.ekle(tup(pts, lambda u: (0.16 * (1 - u) ** 0.5 + 0.03, 0.07 * (1 - u) ** 0.5 + 0.02), m=5, bas=1.0, ton=0.38, kapa_bas=False))   # uç küt (kesik)
yl.kur("yele")

# ---------------------------------------------------------------- 7) sarmal: yerden yukarı burularak taşan boyun kıvrımları (2.5 tur, yarıçap 1.3 → 0.4, yükseklik 4)
pts = []
for i in range(60):
    u = i / 59
    a = u * 2.5 * math.tau
    r = 1.3 - 0.9 * u
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.3 + 4.0 * u ** 0.9)))
sm = tup(pts, lambda u: (0.55 * (1 - u) ** 0.6 + 0.06, 0.5 * (1 - u) ** 0.6 + 0.05), m=9, bas=1.0, ton=0.62, dondur=4.0)
ob = sm.kur("sarmal")
alfa(ob, lambda co, r: min(1.0, max(0.0, (co.z - 0.2) / 4.3)))

# ---------------------------------------------------------------- yanık izi: geniş, sarmal kollu kurum
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        kol = 0.5 + 0.5 * math.sin(a * 3 - r * 9)
        sinir = 0.55 + 0.25 * kol ** 2 + 0.06 * noise.noise(Vector((x * 3, z * 3, 0.9)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.04 if k < 0.5 else (0.09 if k < 0.82 else 0.15)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.92 if k < 0.82 else 0.7]
disa_aktar("katon_karyuu", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_katon_karyuu_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    # önizleme: baş + çene + bıyıklar + S biçimli boyun zinciri (oyundaki yerleşimin eşi)
    ob = bpy.data.objects
    ob["cene"].location = (0, -0.1, -0.12); ob["cene"].rotation_euler = (math.radians(-14), 0, 0)
    ob["biyik"].location = (0.18, 1.45, 0.0)
    kp = ob["biyik"].copy(); kp.scale = (-1, 1, 1); bpy.context.scene.collection.objects.link(kp); kp.location = (-0.18, 1.45, 0.0)
    ob["kas"].location = (6, 3, 0)
    ob["sarmal"].location = (9, -4, -2)
    yol = []
    for i in range(16):
        u = i / 15
        yol.append(Vector((1.4 * math.sin(u * 5.0), -0.2 - 9.0 * u, -0.1 - 0.4 * math.sin(u * 3.0))))
    for i in range(14):
        w = 0.5 - 0.028 * i
        a, b2 = yol[i], yol[i + 1]
        h = ob["boyun"].copy(); bpy.context.scene.collection.objects.link(h)
        h.location = a
        h.rotation_euler = (b2 - a).to_track_quat('Y', 'Z').to_euler()
        h.scale = (w, (b2 - a).length * 1.02, w)
        if 1 <= i <= 7 and i % 2 == 1:
            yk = ob["yele"].copy(); bpy.context.scene.collection.objects.link(yk)
            yk.location = a + Vector((0, 0, w * 0.8)); yk.scale = (w * 1.3, w * 1.3, w * 1.3)
            yk.rotation_euler = h.rotation_euler
    ob["boyun"].location = (6, -6, 0); ob["yele"].location = (6, -4, 0)
    onizle("katon_karyuu", "F", acilar=[("yan", (14, -3, 0.3), (0, -3.01, 0.3), 13.0)])
    cek([("on_capraz", (5, 6, 2.5), (0, 0.6, 0.1), 4.5), ("capraz", (9, 5, 6), (0, -3, 0), 13.0), ("ust", (0, -3, 16), (0, -2.99, 0), 14.0)])
