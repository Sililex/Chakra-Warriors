# Katon: Hōsenka v2 (Katon rehberi kart 04, 2026-12-22): beş ayrı, yaprak uçlu alev; aralarında karanlık boşluk.
# Parçalar: tohum (yaprak uçlu alev gövdesi: önde sivri yaprak ucu, ortada damar, arkada iki kısa dil), ic (sarı çekirdek),
# yildiz (alevin içinde gizli şuriken, kanon), iz (mermi yönünde bırakılan ince iz dili), cicek (temasta açılan küçük çiçek, 6 taç yaprak),
# dudak (atış öncesi dudak hizasında titreyen kısa dil), yanık izi (çiçek biçimli).
# Beş mermi 2.500 üçgeni paylaşır. Eksen: +Y ileri (Godot -Z). Çıkış: godot/data/fx_katon_housenka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(44)

# ---------------------------------------------------------------- 1) tohum: yaprak biçimli alev (boy ~1.1, en 0.42, yassı mercek kesit)
t = Yap()
n_, m_ = 11, 10
halka = []
for i in range(n_ + 1):
    u = i / n_                                  # 0 ön uç (yaprak ucu), 1 arka
    yy = 0.45 - 1.0 * u
    w = 0.22 * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.75 if u < 0.8 else 0.22 * math.sin(math.pi * 0.8 * 1.25) ** 0.75 * (1 - (u - 0.8) / 0.2 * 0.6)
    hk = []
    for j in range(m_):
        a = j / m_ * math.tau
        rx = w * (1.0 + 0.08 * math.sin(a * 2 + u * 5))
        rz = w * 0.55
        # damar: üst ortada hafif sırt
        sirt = 0.03 * max(0.0, math.sin(a)) ** 6 * math.sin(math.pi * u)
        hk.append(t.nokta(Vector((math.cos(a) * rx, yy, math.sin(a) * (rz + sirt))), u ** 1.2, 0.3, 0.72 - 0.35 * u + 0.12 * max(0.0, math.sin(a)) ** 6, (u, j / m_)))
    halka.append(hk)
for i in range(n_):
    for j in range(m_):
        t.F.append((halka[i][j], halka[i][(j + 1) % m_], halka[i + 1][(j + 1) % m_], halka[i + 1][j]))
uc = t.nokta(Vector((0, 0.62, 0.01)), 0.0, 0.3, 0.85, (0.0, 0.5))        # sivri yaprak ucu
for j in range(m_):
    t.F.append((halka[0][(j + 1) % m_], halka[0][j], uc))
for k, yon in enumerate((-1, 1)):            # arkada iki kısa, yana açılıp geri kıvrılan dil
    p0 = Vector((yon * 0.05, -0.3, 0.0))
    pts = [p0 + Vector((yon * (0.14 * v - 0.05 * v * v), -0.55 * v, 0.06 * math.sin(v * 5 + k))) for v in [i / 6 for i in range(7)]]
    t.ekle(tup(pts, lambda v: (0.09 * (1 - v) ** 0.8 + 0.005, 0.05 * (1 - v) ** 0.8 + 0.004), m=5, bas=1.0, ton=0.32, dondur=0.5))
t.kur("tohum")

# ---------------------------------------------------------------- 2) ic: tohumun ön yarısında sarı çekirdek (damar boyu)
pts = [Vector((0, 0.32 - 0.6 * v, 0.02)) for v in [i / 6 for i in range(7)]]
tup(pts, lambda v: (0.1 * math.sin(math.pi * min(1.0, v * 1.2 + 0.1)) + 0.01, 0.06 * math.sin(math.pi * min(1.0, v * 1.2 + 0.1)) + 0.01), m=6, bas=1.0, ton=1.0).kur("ic")

# ---------------------------------------------------------------- 3) yildiz: gizli dört kollu şuriken (koyu demir, düz)
y = Yap()
merk = y.nokta(Vector((0, 0, 0.012)), 0.0, 0.0, 0.0, (0.5, 0.5))
merk2 = y.nokta(Vector((0, 0, -0.012)), 0.0, 0.0, 0.0, (0.5, 0.5))
cev = []
for k in range(8):
    a = k / 8 * math.tau
    r = 0.13 if k % 2 == 0 else 0.035
    cev.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0)), 0.0, 0.0, 0.0, (0.5, 0.5)))
for k in range(8):
    y.F.append((merk, cev[k], cev[(k + 1) % 8]))
    y.F.append((merk2, cev[(k + 1) % 8], cev[k]))
y.kur("tas_yildiz")   # yatay düzlemde (Godot XZ): uçarken dikey eksende döner

# ---------------------------------------------------------------- 4) iz: ince, sivri iz dili (kök önde, uç geride)
pts = [Vector((0.015 * math.sin(v * 7), -0.9 * v, 0.01 * math.cos(v * 5))) for v in [i / 7 for i in range(8)]]
tup(pts, lambda v: (0.07 * (1 - v) ** 0.7 + 0.004, 0.04 * (1 - v) ** 0.7 + 0.003), m=5, bas=1.0, ton=0.5, dondur=1.0).kur("iz")

# ---------------------------------------------------------------- 5) çiçek: temas yüzeyinden (+Z normal) açılan 6 yaprak + orta tepecik
c = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.1, 0.1)
    boy = random.uniform(0.85, 1.1)
    pts = []
    for i in range(8):
        v = i / 7
        r = 0.08 + 0.75 * v * boy
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.05 + (0.5 * v - 0.1 * v * v * v) * boy)))   # yukarı açılır, ucu dışa kıvrık
    c.ekle(tup(pts, lambda v: (0.16 * math.sin(math.pi * min(1.0, v * 0.95 + 0.12)) ** 0.6 + 0.008, 0.05 * math.sin(math.pi * min(1.0, v * 0.95 + 0.12)) ** 0.6 + 0.005), m=6, bas=1.0, ton=0.55, dondur=0.2))
pts = [Vector((0.02 * math.sin(v * 5), 0, 0.02 + 0.45 * v)) for v in [i / 6 for i in range(7)]]
c.ekle(tup(pts, lambda v: (0.12 * (1 - v) ** 0.6 + 0.006, 0.12 * (1 - v) ** 0.6 + 0.006), m=6, bas=1.0, ton=0.95))
c.kur("cicek")

# ---------------------------------------------------------------- 6) dudak: ağız önünde titreyen kısa dil (kök 0, ileri +Y)
pts = [Vector((0.02 * math.sin(v * 6), 0.12 * v, 0.03 * v * v)) for v in [i / 5 for i in range(6)]]
tup(pts, lambda v: (0.025 * (1 - v) + 0.003, 0.018 * (1 - v) + 0.003), m=5, bas=1.0, ton=0.75).kur("dudak")

# ---------------------------------------------------------------- yanık izi: küçük çiçek biçimli kurum (6 yaprak gölgesi)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        yap = 0.45 + 0.4 * abs(math.cos(a * 3)) ** 1.5 + 0.06 * noise.noise(Vector((x * 4, z * 4, 0.3)))
        i = (yy_ * S + xx) * 4
        if r < yap:
            k = r / yap
            ton = 0.05 if k < 0.45 else (0.1 if k < 0.8 else 0.17)
            px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.9 if k < 0.8 else 0.65]
disa_aktar("katon_housenka", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    def cek(acilar):
        sc = bpy.context.scene; cam = sc.camera
        for ad, loc, hedef, olcek in acilar:
            cam.location = loc
            cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = olcek
            sc.render.filepath = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22", "BLENDER_katon_housenka_%s.png" % ad)
            bpy.ops.render.render(write_still=True)
            print("ONIZLEME", sc.render.filepath)
    onizle("katon_housenka", "F", yerlesim={"cicek": (2.2, 0, -0.3), "iz": (-1.2, -0.6, 0), "dudak": (-1.2, 0.8, 0), "tas_yildiz": (-1.8, 0, 0)},
           acilar=[("ust", (0.3, 0, 8), (0.3, 0.01, 0), 5.0)])
    # beşli yelpaze (−24..24°): kopyalar
    kaynak = [bpy.data.objects[a] for a in ("tohum", "ic")]
    for k in range(5):
        aci = math.radians(-24 + k * 12)
        for ob in kaynak:
            kp = ob.copy(); bpy.context.scene.collection.objects.link(kp)
            kp.location = (math.sin(-aci) * 3.0 - 6, math.cos(aci) * 3.0 - 6, 0)
            kp.rotation_euler = (0, 0, aci)
    cek([("yan", (6, 0, 0.3), (0, 0, 0), 3.5), ("capraz", (-3, 3, 2), (0.5, -0.5, 0), 4.0), ("yelpaze", (-6, -6, 10), (-6, -2.99, 0), 7.5)])
