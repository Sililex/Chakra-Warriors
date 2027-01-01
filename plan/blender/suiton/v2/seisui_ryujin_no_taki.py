# Suien Hiden: Seisui Ryūjin no Taki — Suiton rehberi kart 113. Şelale, kutsal havuz, sarılarak yükselen iki ejder ve ortak dalış (G paleti).
# Ölçü S = 1 (oyunda S = 1.3 Kahraman Suyu). Blender +Z yukarı.
#   selale : üç kopuk, kavisli düşen su perdesi (yarıçap 3-4.6, boy 46 m; tabanı z=0). A: tepede 1 → dipte 0 (yukarıdan aşağı belirir)
#   havuz  : yarıçap 11 kutsal havuz (gerçek ilk isabet yarıçapı): ortası sakin, iç içe dalga sırtları, kenarı kalkık köpüklü dudak (sert: düz alt bölümsüz)
#   ejder  : tek ejder, BAŞ (0,0,0), gövde -Y yönünde 24 m (Godot +Z). Oyunda kendi gölgelendiricisi gövdeyi sarmal yola büker
#            (z = baştan uzaklık). Kafa: üst çene, açık alt çene, iki boynuz, iki bıyık, yele, göz; sırtta yüzgeç dizisi; kuyruk yelpazesi.
#   tac    : ortak dalışın açtığı tek taç (yarıçap 6, 14 sivri dil + taban halkası)
#   dalga  : dışa kıvrılan zemin dalgası, beş kopuk yay, yarıçap 14 (gerçek son isabet yarıçapı)
#   halka  : sakinleşen ince dalga halkası, yarıçap 1 (oyunda büyükten küçüğe ölçeklenir; sert)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar, Yap
from s111_114_yardim import *
from mathutils import Vector, Matrix

ID = "seisui_ryujin_no_taki"
basla(113)

# ---------------------------------------------------------------- şelale: üç kavisli perde
perde = []
for k, (a0, ac, R) in enumerate(((0.2, 1.7, 3.4), (2.35, 1.6, 4.4), (4.3, 1.55, 3.9))):
    p = Yap(); p.A = []
    NU, NV = 12, 16
    ids = {}
    for i in range(NU + 1):
        u = i / NU
        a = a0 + ac * u
        for j in range(NV + 1):
            v = j / NV                       # 0 dip, 1 tepe
            z = 46.0 * v
            rr = R * (1 + 0.06 * math.sin(a * 5 + z * 0.2)) + 0.25 * math.sin(u * math.pi * 6 + k) * (1 - v * 0.5)   # dikey oluklar
            kenar = min(u, 1 - u)
            f = 0.85 if kenar < 0.1 or v < 0.05 else (0.65 if math.sin(u * 37 + z * 0.15) > 0.8 else 0.0)
            ids[(i, j)] = p.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), 1 - v, f, 0.3 + 0.2 * k, (1 - v, u))
            p.A.append(0.05 + 0.95 * v + 0.05 * math.sin(u * 13))
    for i in range(NU):
        for j in range(NV):
            p.F.append((ids[(i, j)], ids[(i + 1, j)], ids[(i + 1, j + 1)], ids[(i, j + 1)]))
    perde.append(p)
kur(birles(*perde), "selale")

# ---------------------------------------------------------------- havuz (sert: yeterli kendi geometrisi)
hv = Yap(); hv.A = []
NR, NA = 14, 56
rows = []
for i in range(NR + 1):
    rn = i / NR
    row = []
    for j in range(NA):
        a = j / NA * math.tau
        r = 11.0 * rn * (1 + 0.03 * math.sin(a * 4) * rn)
        z = 0.05 + 0.06 * math.sin(rn * 22) * rn + (0.35 * ((rn - 0.9) / 0.1) ** 1.5 if rn > 0.9 else 0.0)
        f = 0.88 if rn > 0.93 and math.sin(a * 17) > -0.4 else (0.62 if 0.4 < rn < 0.9 and math.sin(rn * 22) > 0.93 else 0.0)
        row.append(hv.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), rn, f, 0.4, (rn, j / NA)))
        hv.A.append(1.0 - 0.75 * rn + 0.08 * math.sin(a * 6))
    rows.append(row)
for i in range(NR):
    for j in range(NA):
        hv.F.append((rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]))
hob = kur(hv, "havuz"); hob["sert"] = 1

# ---------------------------------------------------------------- ejder (baş 0, gövde -Y)
L = 24.0
parca = []


def boy_renk(yy, f=0.0, b=0.45):
    u = min(1.0, max(0.0, -yy / L))
    return (u, f, b, 1.0 - 0.8 * u)


# gövde: boyun → göğüs → kuyruk (dairesel değil: yanlardan hafif basık, karın düz)
prof = []
NB = 44
for i in range(NB):
    u = i / (NB - 1)
    yy = -1.2 - u * (L - 1.2)
    if u < 0.08:
        r = 0.78 + 0.25 * (u / 0.08)
    elif u < 0.3:
        r = 1.03 + 0.05 * math.sin((u - 0.08) / 0.22 * math.pi)
    else:
        r = 1.03 * (1 - ((u - 0.3) / 0.7) ** 1.25) + 0.06
    prof.append((yy, r, (min(1.0, -yy / L), 0.0, 0.45, 1.0 - 0.8 * min(1.0, -yy / L))))


def govde_bic(p, u, a):
    # yan basık (x 0.86), karın düzleşir (z<0 0.75), sırtta hafif sırt
    x, y_, z = p.x * 0.86, p.y, p.z
    if z < 0:
        z *= 0.75
    z += 0.08 * max(0.0, math.cos(a - math.pi / 2)) ** 6 * 1.0
    return Vector((x, y_, z))


g = dondur(prof, m=12, eks=(0, 1, 0), fn=govde_bic)
# karın pulları: alt orta şeritte köpük (opak ışık şeridi değil, kesik plakalar)
for i, vv in enumerate(g.V):
    if vv.z < -0.55 * 0.75 and math.sin(vv.y * 3.1) > 0.15:
        g.G[i] = 0.7
parca.append(g)

# sırt yüzgeçleri: 16 kavisli diş, boyundan kuyruğa küçülür
for k in range(12):
    u = 0.06 + k / 12 * 0.86
    yy = -1.6 - u * (L - 2.0)
    pr_ = [p for p in prof if p[0] <= yy]
    r = pr_[0][1] if pr_ else 0.3
    h = (0.95 - 0.6 * u) * (1.0 if k % 2 == 0 else 0.75)
    pts = catmull([Vector((0, yy + 0.25, r * 0.9)), Vector((0, yy - 0.15, r * 0.9 + h * 0.6)), Vector((0, yy - 0.7, r * 0.9 + h))], 6)
    parca.append(serit(pts, lambda w, h=h: (0.9 * h) * (1 - w) + 0.03, lambda w: 0.09 * (1 - w) + 0.02, 1,
                       lambda w, s, yy=yy: (min(1.0, -yy / L), 0.9 if w > 0.6 else 0.0, 0.6, 1.0 - 0.8 * min(1.0, -yy / L))))

# kuyruk yelpazesi
for sd in (-1, 1):
    pts = catmull([Vector((0, -L + 0.3, 0)), Vector((sd * 0.6, -L - 0.8, 0.3)), Vector((sd * 1.2, -L - 1.8, 0.9))], 7)
    parca.append(serit(pts, lambda w: 0.5 * (1 - w) + 0.05, lambda w: 0.08, 1, lambda w, s: (1.0, 0.9 if w > 0.55 else 0.2, 0.6, 0.12)))

# ---- KAFA (parçalar ayrı listede; sonunda bütün kafa 1.4 kat büyütülür: kafa boyundan iri)
kafa = []
kp = []
for i in range(18):
    u = i / 17
    yy = -1.7 + u * 3.2
    if u < 0.35:
        r = 0.82 + 0.12 * math.sin(u / 0.35 * math.pi)
    else:
        r = 0.82 * (1 - ((u - 0.35) / 0.65) ** 1.4) + 0.12
    kp.append((yy, r, boy_renk(yy, 0.85 if u > 0.94 else 0.0, 0.5)))


def kafa_bic(p, u, a):
    x, y_, z = p.x, p.y, p.z
    z = z * (0.62 if z < 0 else 0.8) + 0.15          # basık, alt yüz düz (ağız çizgisi)
    if p.y > 0.2:                                      # burun: kalkık uç
        z += 0.12 * (p.y - 0.2)
    if -0.9 < p.y < -0.1 and p.z > 0:                  # kaş çıkıntısı
        z += 0.18 * math.sin((p.y + 0.9) / 0.8 * math.pi) * max(0.0, abs(p.x) / max(0.01, abs(p.x) + 0.2))
    return Vector((x * 1.05, y_, z))


kafa.append(dondur(kp, m=14, eks=(0, 1, 0), fn=kafa_bic))
# üst dişler: üst çenenin alt yüzünde, aşağı bakan
for sd in (-1, 1):
    for k in range(4):
        yy = 0.05 + k * 0.3
        base = Vector((sd * (0.46 - k * 0.08), yy, -0.08))
        tip = base + Vector((0, 0.04, -0.24))
        kafa.append(serit([base, (base + tip) / 2, tip], lambda w: 0.1 * (1 - w) + 0.01, lambda w: 0.08 * (1 - w) + 0.01, 1,
                          lambda w, s: (0.02, 0.95, 0.6, 1.0)))
# alt çene: menteşe (y=-1.1, z=-0.2) önünde kurulur, 22° aşağı açılır; dişleri üstünde
cene = []
cp = []
for i in range(12):
    u = i / 11
    d = u * 2.0
    r = 0.6 * (1 - u * 0.5) + 0.06
    cp.append((d, r, (0.03, 0.85 if u > 0.9 else 0.0, 0.4, 1.0)))
cene.append(dondur(cp, m=12, eks=(0, 1, 0), fn=lambda p, u, a: Vector((p.x * 1.25, p.y, p.z * 0.38))))
for sd in (-1, 1):
    for k in range(3):
        d = 0.75 + k * 0.38
        w_ = 0.6 * 1.25 * (1 - d / 2.0 * 0.5)
        base = Vector((sd * w_ * 0.8, d, 0.12))
        tip = base + Vector((0, 0.03, 0.22))
        cene.append(serit([base, (base + tip) / 2, tip], lambda w: 0.09 * (1 - w) + 0.01, lambda w: 0.07 * (1 - w) + 0.01, 1,
                          lambda w, s: (0.02, 0.95, 0.6, 1.0)))
cz = birles(*cene)
donustur(cz, don=(-22, 0, 0), kay=(0, -1.1, -0.2))
kafa.append(cz)
# boynuzlar: kalın, geriye ve yukarı kıvrık
for sd in (-1, 1):
    pts = catmull([Vector((sd * 0.4, -0.8, 0.7)), Vector((sd * 0.65, -1.6, 1.4)), Vector((sd * 0.85, -2.4, 2.0)), Vector((sd * 0.8, -3.1, 2.7))], 10)
    kafa.append(serit(pts, lambda w: 0.34 * (1 - w) + 0.03, lambda w: 0.3 * (1 - w) + 0.03, 3,
                      lambda w, s: (0.08, 0.85 if w > 0.85 else 0.0, 0.25, 1.0)))
# bıyıklar: burun yanından uzun, geriye süzülen
for sd in (-1, 1):
    pts = catmull([Vector((sd * 0.35, 1.05, 0.15)), Vector((sd * 1.2, 0.6, 0.0)), Vector((sd * 1.9, -0.8, -0.4)), Vector((sd * 2.2, -2.8, -0.2)),
                   Vector((sd * 2.0, -4.6, 0.4))], 14)
    kafa.append(serit(pts, lambda w: 0.13 * (1 - w) + 0.02, lambda w: 0.1 * (1 - w) + 0.02, 1,
                      lambda w, s: (0.05 + 0.15 * w, 0.85 if w > 0.85 else 0.0, 0.6, 1.0 - 0.2 * w)))
# yele: başın arkasından, boynuzların altından geriye savrulan dil demeti
for k in range(5):
    a = -1.3 + k / 4 * 2.6
    sx, sz = math.sin(a), math.cos(a)
    h = random.uniform(1.8, 2.6)
    pts = catmull([Vector((sx * 0.7, -1.4, sz * 0.4)), Vector((sx * 1.1, -2.3, sz * 0.6 + 0.2)), Vector((sx * 1.3, -1.6 - h, sz * 0.6 + 0.6))], 8)
    kafa.append(serit(pts, lambda w: 0.36 * (1 - w) + 0.03, lambda w: 0.1 * (1 - w) + 0.02, 2,
                      lambda w, s: (0.08, 0.88 if w > 0.72 else 0.0, 0.55, 1.0)))
# gözler: kaşın altında, yüzeyden hafif taşan köpük beyazı badem
for sd in (-1, 1):
    gp = dondur([(-0.34, 0.01, (0.05, 0.95, 0.7, 1)), (-0.18, 0.2, (0.05, 0.95, 0.7, 1)), (0.12, 0.22, (0.05, 0.95, 0.7, 1)), (0.32, 0.01, (0.05, 0.95, 0.7, 1))],
                m=8, eks=(0, 1, 0), fn=lambda p, u, a: Vector((p.x * 0.55, p.y, p.z)))
    donustur(gp, don=(0, -sd * 40, sd * 18), kay=(sd * 0.66, -0.45, 0.7))
    kafa.append(gp)
for y_ in kafa:
    donustur(y_, olc=(1.4, 1.4, 1.4), kay=(0, 0, 0.1))
    parca.append(y_)

kur(birles(*parca), "ejder")

# ---------------------------------------------------------------- taç: tek ortak taç
tc = []
for k in range(4):   # taban: dört kopuk yay
    a0 = k / 4 * math.tau + random.uniform(-0.1, 0.1)
    pts = [Vector((math.cos(a0 + j / 9 * 1.35) * 5.2, math.sin(a0 + j / 9 * 1.35) * 5.2, 0.3)) for j in range(10)]
    tc.append(serit(pts, lambda w: 1.6 * math.sin(math.pi * w) ** 0.5 + 0.1, lambda w: 1.0 * math.sin(math.pi * w) ** 0.5 + 0.1, 2,
                    lambda w, s: (0.2, 0.85 if s > 0.4 else 0.2, 0.4, 0.4 + 0.6 * math.sin(math.pi * w))))
for k in range(11):
    a = k / 11 * math.tau + random.uniform(-0.12, 0.12)
    d = Vector((math.cos(a), math.sin(a), 0))
    h = random.uniform(5.5, 9.0) * (1.0 if k % 2 == 0 else 0.7)
    pts = catmull([d * 4.8 + Vector((0, 0, 0.2)), d * 5.6 + Vector((0, 0, h * 0.55)), d * 7.2 + Vector((0, 0, h * 0.9)), d * 8.6 + Vector((0, 0, h * 0.8))], 9)
    tc.append(serit(pts, lambda w: 1.5 * (1 - w) ** 0.8 + 0.06, lambda w: 0.5 * (1 - w) + 0.05, 1,
                    lambda w, s: (w, 0.9 if w > 0.6 or s > 0.75 else 0.0, 0.6, 1.0 - 0.85 * w)))
kur(birles(*tc), "tac")

# ---------------------------------------------------------------- dalga: beş kopuk yay, yarıçap 14
dl = []
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.1, 0.1)
    pts = []
    for j in range(16):
        w = j / 15
        a = a0 + w * math.tau / 5 * 0.88
        pts.append(Vector((math.cos(a) * 14 * (1 + 0.02 * math.sin(a * 6)), math.sin(a) * 14 * (1 + 0.02 * math.sin(a * 6)), 0.6 * math.sin(math.pi * w) ** 0.4)))
    dl.append(serit(pts, lambda w: 1.2 * math.sin(math.pi * w) ** 0.5 + 0.05, lambda w: 1.4 * math.sin(math.pi * w) ** 0.6 + 0.05, 3,
                    lambda w, s: (0.5, 0.9 if s > 0.35 else (0.55 if s > 0 else 0.0), 0.5, 0.3 + 0.7 * math.sin(math.pi * w))))
kur(birles(*dl), "dalga")

# ---------------------------------------------------------------- halka: ince sakin dalga halkası (yarıçap 1, sert)
hk = []
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0 + j / 15 * 1.95), math.sin(a0 + j / 15 * 1.95), 0.0)) for j in range(16)]
    hk.append(serit(pts, lambda w: 0.035 * math.sin(math.pi * w) ** 0.4 + 0.004, lambda w: 0.012, 1,
                    lambda w, s: (0.5, 0.8 if s > 0.2 else 0.0, 0.5, 0.3 + 0.7 * math.sin(math.pi * w))))
hob2 = kur(birles(*hk), "halka"); hob2["sert"] = 1

disa_aktar(ID, seviye=1)

if "--onizle" in sys.argv:
    import bpy
    e = bpy.data.objects["ejder"]
    if "--kafa" in sys.argv:
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and o.name != "ejder":
                o.hide_render = True
        onizle_su(ID, "G", zemin=False, acilar=[
            ("kafa_yan", (12, 0.5, 0.6), (0, -2.5, 0.3), 9.0),
            ("kafa_capraz", (6, 8, 4), (0, -1.5, 0.2), 8.0),
            ("govde_ust", (0.01, -12, 40), (0, -12, 0), 32.0),
        ])
    else:
        e.location = (0, 0, 8); e.rotation_euler = (math.radians(-60), 0, 0)
        bpy.data.objects["tac"].location = (30, 0, 0)
        bpy.data.objects["dalga"].location = (30, 0, 0)
        bpy.data.objects["halka"].scale = (8, 8, 8)
        onizle_su(ID, "G", insan=(6, -6), acilar=[
            ("genel", (60, -60, 40), (15, 0, 12), 75.0),
        ])
