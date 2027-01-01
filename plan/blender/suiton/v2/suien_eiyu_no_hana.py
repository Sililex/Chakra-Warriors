# Suien: Eiyū no Hana — Suiton rehberi kart 112. Yerden açılan iri, çok sıralı su nilüferi (G paleti). Ölçü: S = 2.9 (oyunda S/2.9).
# Parçalar (Blender +Z yukarı; yaprak tabanı başlangıçta, dışa açılma = Blender -Y yönüne yatma):
#   yaprak_dis / yaprak_orta / yaprak_ic : çanak biçimli yaprak (iç yüzü +Y'ye bakar), dibi (0,0,0); kenarda kesik köpük,
#            damarlar boyunca düşük A (patlamada su damarlardan yarılır, sonra uçlar)
#   yastik : zeminde tomurcuğu taşıyan geniş, çentikli nilüfer yaprağı (yatay)
#   goz    : ortadaki tohum kesesi (basık, üstü delikli görünüşlü kabarık düğüm)
#   gayzer : merkez patlamasında yükselen su sütunu + üstte açılan taç (6 m)
#   halka  : dışa kıvrılan zemin dalgası, yarıçap 10 (oyunda gerçek isabet yarıçapına ölçeklenir); dört kopuk yay
#   sinir  : açılırken zeminde ince su çizgisi, yarıçap 10 (gerçek alan sınırı)
#   gol    : kalıntı: düzensiz kenarlı ince su birikintisi, yarıçap 5
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar, Yap
from s111_114_yardim import *
from mathutils import Vector

ID = "suien_eiyu_no_hana"
basla(112)


def yaprak(L, W, kase, uc_kivri, sivri, nu=7, nv=9, kal=0.05, evre=0.0):
    """Kalınlıklı çanak yaprak. s: -1..1 en, v: 0..1 boy. Dış yüz (-Y) ile iç yüz (+Y) kenarda birleşir."""
    y = Yap(); y.A = []

    def gen(v):   # yaprak eni: dipte dar, ortada geniş, uçta sivri
        return W * 0.5 * (math.sin(math.pi * min(1.0, v * 1.08)) ** (0.55 if not sivri else 0.9)) * (1 - 0.25 * v) + 0.02

    def nok(s, v, yuz):
        x = s * gen(v)
        yy = kase * (1 - s * s) * -1 * math.sin(math.pi * v * 0.9) + kase * 0.9 * s * s * v   # çanak: kenarlar içe (+Y)
        yy += -uc_kivri * v ** 3                                                                # uç dışa kıvrılır
        yy += 0.025 * math.sin(s * 9 + v * 4 + evre)                                            # hafif dalgalı yüzey
        z = L * v
        k = kal * (1 - v * 0.7) * (1 - s * s * 0.6)
        return Vector((x, yy + (k * 0.5 if yuz > 0 else -k * 0.5), z))

    def renk(s, v):
        damar = max(0.0, 1 - abs(math.sin(s * math.pi * 1.5)) * 4)              # s = 0, ±0.67 damarları
        f = 0.88 if (abs(s) > 0.86 or v > 0.93) else (0.62 if abs(s) < 0.06 and 0.3 < v < 0.8 else 0.0)
        return (v, f, 0.4 + 0.2 * evre % 1, max(0.05, 1.0 - 0.55 * v - 0.35 * damar))

    ids = {}
    for yuz in (1, -1):
        for i in range(nu + 1):
            s = -1 + 2 * i / nu
            for j in range(nv + 1):
                v = j / nv
                c = renk(s, v)
                ids[(yuz, i, j)] = y.nokta(nok(s, v, yuz), c[0], c[1], c[2], (v, (s + 1) / 2)); y.A.append(c[3])
    for yuz in (1, -1):
        for i in range(nu):
            for j in range(nv):
                q = (ids[(yuz, i, j)], ids[(yuz, i + 1, j)], ids[(yuz, i + 1, j + 1)], ids[(yuz, i, j + 1)])
                y.F.append(q if yuz > 0 else tuple(reversed(q)))
    for j in range(nv):   # yan kenarlar
        for i in (0, nu):
            q = (ids[(1, i, j)], ids[(1, i, j + 1)], ids[(-1, i, j + 1)], ids[(-1, i, j)])
            y.F.append(q if i == 0 else tuple(reversed(q)))
    for i in range(nu):   # dip ve uç
        for j in (0, nv):
            q = (ids[(1, i, j)], ids[(-1, i, j)], ids[(-1, i + 1, j)], ids[(1, i + 1, j)])
            y.F.append(q if j == 0 else tuple(reversed(q)))
    return y


kur(yaprak(2.2, 1.45, 0.32, 0.25, False, evre=0.3), "yaprak_dis")
kur(yaprak(1.95, 1.1, 0.3, 0.12, False, evre=1.1), "yaprak_orta")
kur(yaprak(1.6, 0.68, 0.2, 0.0, True, nu=6, evre=2.2), "yaprak_ic")

# ---- yastık: geniş yatay nilüfer yaprağı (çentikli daire, kenarı hafif kalkık, dalgalı)
yp = Yap(); yp.A = []
NR, NA = 6, 28
cent = 0.22   # çentik açısı (rad)
rows = []
for i in range(NR + 1):
    r = 0.15 + 1.75 * i / NR
    row = []
    for j in range(NA + 1):
        a = cent / 2 + (math.tau - cent) * j / NA
        rr = r * (1 + 0.05 * math.sin(a * 7))
        z = 0.06 + 0.12 * (i / NR) ** 3 + 0.03 * math.sin(a * 9 + r * 3) * (i / NR)
        f = 0.85 if i == NR and math.sin(a * 13) > -0.3 else 0.0
        row.append(yp.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), i / NR, f, 0.3, (i / NR, j / NA))); yp.A.append(1.0 - 0.6 * i / NR)
    rows.append(row)
for i in range(NR):
    for j in range(NA):
        yp.F.append((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
alt = yp.nokta(Vector((0, 0, 0.04)), 0, 0, 0.3, (0, 0.5)); yp.A.append(1.0)
for j in range(NA):
    yp.F.append((alt, rows[0][j + 1], rows[0][j]))
kur(yp, "yastik")

# ---- tohum kesesi: basık, üstü düz, kenarı yuvarlak
kur(dondur([(0.0, 0.08, (0, 0, 0.5, 1)), (0.25, 0.28, (0.2, 0, 0.5, 1)), (0.5, 0.36, (0.4, 0.3, 0.5, 1)), (0.62, 0.34, (0.6, 0.85, 0.6, 1)),
             (0.66, 0.2, (0.8, 0.85, 0.6, 1)), (0.64, 0.002, (1.0, 0.7, 0.6, 1))], m=14, eks=(0, 0, 1),
            fn=lambda p, u, a: p + Vector((0, 0, 0.03 * math.sin(a * 6) * u))), "goz")

# ---- gayzer: yükselen sütun + açılan taç (A: tepeden önce çözülür)
pr = []
for i in range(14):
    u = i / 13
    z = u * 6.0
    r = 1.25 * (1 - u * 0.42) + (0.8 * ((u - 0.82) / 0.18) ** 1.5 if u > 0.82 else 0.0)
    pr.append((z, r, (u, 0.85 if u > 0.8 else (0.5 if math.sin(u * 30) > 0.7 else 0.0), 0.5, 1.0 - 0.8 * u)))
gz = dondur(pr, m=12, eks=(0, 0, 1), fn=lambda p, u, a: p + Vector((p.x, p.y, 0)) * 0.16 * math.sin(a * 4 + u * 7.0), kapa=False)   # burgulu loblar (düz tüp değil)
tac = [gz]
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.15, 0.15)
    d = Vector((math.cos(a), math.sin(a), 0))
    h = random.uniform(1.0, 1.7)
    pts = catmull([d * 1.6 + Vector((0, 0, 5.8)), d * 2.4 + Vector((0, 0, 5.8 + h * 0.7)), d * 3.4 + Vector((0, 0, 5.5 + h))], 7)
    tac.append(serit(pts, lambda u: 0.75 * (1 - u) + 0.05, lambda u: 0.22 * (1 - u) + 0.03, 2,
                     lambda u, s: (0.8 + 0.2 * u, 0.9 if u > 0.5 or s > 0.6 else 0.3, 0.6, 0.6 - 0.5 * u)))
kur(birles(*tac), "gayzer")


# ---- halka: dört kopuk yay, yarıçap 10, dışa kıvrık kesit
def yay_kesit(a0, a1, R, gen_, yuk, n=16, uz=0.0):
    pts = []
    for j in range(n):
        u = j / (n - 1)
        a = a0 + (a1 - a0) * u
        rr = R * (1 + 0.02 * math.sin(a * 5))
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, yuk * 0.5 * math.sin(math.pi * u) ** 0.4)))
    return pts


hy = []
for k in range(4):
    a0 = k / 4 * math.tau + random.uniform(-0.1, 0.1)
    a1 = a0 + math.tau / 4 * 0.86
    pts = yay_kesit(a0, a1, 10.0, 0.7, 0.9)
    hy.append(serit(pts, lambda u: 0.75 * math.sin(math.pi * u) ** 0.5 + 0.05, lambda u: 0.9 * math.sin(math.pi * u) ** 0.6 + 0.04, 3,
                    lambda u, s: (0.5, 0.9 if s > 0.35 else (0.5 if s > 0 else 0.0), 0.5, 0.3 + 0.7 * math.sin(math.pi * u))))
kur(birles(*hy), "halka")

# ---- sınır: ince, kesik zemin çizgisi (yarıçap 10)
sn = []
for k in range(12):
    a0 = k / 12 * math.tau
    pts = yay_kesit(a0, a0 + math.tau / 12 * 0.8, 10.0, 0.2, 0.0, n=8)
    sn.append(serit(pts, lambda u: 0.22 * math.sin(math.pi * u) ** 0.3 + 0.02, lambda u: 0.07, 1,
                    lambda u, s: (0.3, 0.8 if s > 0.2 else 0.0, 0.5, 0.4 + 0.6 * math.sin(math.pi * u))))
sob = kur(birles(*sn), "sinir")
sob["sert"] = 1   # düz ince çizgi: alt bölüm gerekmez

# ---- göl: düzensiz kenarlı ince birikinti (yarıçap 5)
gp = Yap(); gp.A = []
NR, NA = 5, 30
rows = []
for i in range(NR + 1):
    row = []
    for j in range(NA):
        a = j / NA * math.tau
        kenar = 5.0 * (1 + 0.12 * math.sin(a * 3 + 1) + 0.07 * math.sin(a * 7))
        r = kenar * i / NR
        f = 0.8 if i == NR and math.sin(a * 11) > 0 else 0.0
        row.append(gp.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0.04 * (1 - (i / NR) ** 2))), i / NR, f, 0.4, (i / NR, j / NA)))
        gp.A.append(1.0 - 0.7 * i / NR + 0.1 * math.sin(a * 5))
    rows.append(row)
for i in range(NR):
    for j in range(NA):
        gp.F.append((rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]))
kur(gp, "gol")

disa_aktar(ID, seviye=1)

if "--onizle" in sys.argv:
    import bpy
    # açılmış çiçek düzeni (oyundakiyle aynı mantık: dış 8 / orta 8 / iç 6, yatma açıları)
    for ad, n, aci, kay in (("yaprak_dis", 8, 62, 0.0), ("yaprak_orta", 8, 38, 0.5), ("yaprak_ic", 6, 8, 0.0)):
        src = bpy.data.objects[ad]
        for i in range(n):
            o = src.copy(); o.data = src.data; bpy.context.scene.collection.objects.link(o)
            o.rotation_euler = (math.radians(aci), 0, (i + kay) / n * math.tau)
            o.location = (0, 0, 0.15)
        src.hide_render = True
    if "--patla" in sys.argv:
        for o in list(bpy.context.scene.objects):
            if o.name.startswith(("yaprak", "goz", "yastik")):
                o.hide_render = True
        onizle_su(ID, "G", insan=(4, -3), acilar=[
            ("patla_capraz", (22, -22, 14), (0, 0, 2.0), 26.0),
        ])
    else:
        for ad in ("gayzer", "halka", "sinir", "gol"):
            bpy.data.objects[ad].hide_render = True
        onizle_su(ID, "G", insan=(4, -3), acilar=[
            ("acik_capraz", (9, -9, 6), (0, 0, 1.0), 7.5),
            ("acik_ust", (0.01, -0.01, 12), (0, 0, 0), 7.0),
        ])
