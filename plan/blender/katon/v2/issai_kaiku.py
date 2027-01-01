# Issai Kaiku v2 (Katon rehberi ek kart 71, palet P; ANA BİÇİM MOKUTON: ahşap büstler Mokuton kitaplığından aynen kalır).
# Bu dosya yalnız tekniğin ateş tarafını üretir (ikincil Katon):
#   kabuk   büst gövdesinin kabuk aralıklarında yürüyen kor damarları (gövdeye sarılı zikzak şeritler; R = yükseklik, aşağıdan yukarı belirir)
#   tepe    üst dalların arasından çıkan ayrı turuncu diller (büstün başının arkası)
#   akim    büst ağzından çıkan alev seli (+Y boyunca 0..1, Godot'ta ~14 m'ye ölçeklenir; uca doğru açılan diller)
#   dalga   alanı süpüren alçak alev yelpazesi: yay biçimli dil sırası (genişlik 1, boy 1; ileri kıvrık)
#   damar   yarıktan yükselen ateş damarı: dört dik dil kümesi (boy 1)
# Büst ölçüleri MokutonFXA._clone_bust'tan (Godot: gövde y -0.5..1.75, yarıçap 0.48 → 0.36; ağız (0, 2.38, -0.3); dallar arkada z +0.1..+0.5).
# Eksen: Blender +Y = Godot -Z (ön), +Z = Godot +Y. Çıkış godot/data/fx_issai_kaiku.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(71)


def govde_r(z):
    """büst gövdesinin yarıçapı (Godot y = z)"""
    ks = [(-0.5, 0.48), (0.4, 0.42), (1.2, 0.38), (1.75, 0.36)]
    for (z0, r0), (z1, r1) in zip(ks, ks[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0))
    return 0.36


# ---------------------------------------------------------------- 1) kabuk aralığı kor damarları: gövdeye sarılı, aşağıdan yukarı zikzak
kb = Yap()
for k in range(7):
    a0 = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    ev = random.random()
    pts = []
    for i in range(14):
        u = i / 13
        z = -0.3 + 2.05 * u
        a = a0 + 0.35 * math.sin(u * 9 + ev * 6) + 0.25 * u
        r = govde_r(z) * 1.2 + 0.06          # büst 1.2 ölçekli; kabuğun hemen üstünde
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z * 1.2)))
    t = tup(pts, lambda u: (0.035 + 0.02 * math.sin(u * 13), 0.012), m=4, bas=1.0, ton=0.75, evre=ev)
    t.R = [max(0.0, min(1.0, (v.z / 1.2 + 0.3) / 2.05)) for v in t.V]
    kb.ekle(t)
kb.kur("kabuk")

# ---------------------------------------------------------------- 2) üst dalların arasından diller (başın arkası, Godot (0, 2.7, +0.25) → Blender (0, -0.25, 2.7)) × 1.2
tp = Yap()
for k in range(5):
    x = (-0.24 + k * 0.12) * 1.25 * 1.2
    ev = random.random()
    boy = random.uniform(0.55, 0.9)
    pts = [Vector((x * (1 + 0.3 * u) + 0.05 * math.sin(u * 5 + ev * 6), -0.3 * 1.2 - 0.25 * u, 2.65 * 1.2 + boy * u)) for u in [i / 6 for i in range(7)]]
    tp.ekle(tup(pts, lambda u: (0.11 * (1 - u) ** 0.8 + 0.005, 0.07 * (1 - u) ** 0.8 + 0.004), m=5, bas=1.0, ton=0.5, evre=ev))
tp.kur("tepe")

# ---------------------------------------------------------------- 3) ağız alev seli: 0..1 boyunca, uca doğru açılan diller
ak = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        r = 0.02 + 0.09 * u ** 1.2
        pts.append(Vector((math.cos(a) * r + 0.02 * math.sin(u * 8 + ev * 5), u, math.sin(a) * r * 0.8 + 0.015 * math.cos(u * 7 + ev))))
    ak.ekle(tup(pts, lambda u: (0.03 + 0.06 * u ** 0.8 * (1 - u * 0.6), 0.025 + 0.045 * u ** 0.8 * (1 - u * 0.6)), m=5, bas=1.0, ton=0.75 - 0.25 * (k % 2), evre=ev, dondur=1.5))
ak.kur("akim")

# ---------------------------------------------------------------- 4) yelpaze dalgası: yay boyunca 11 dil, ileri (+Y) kıvrık, ortası yüksek
dg = Yap()
for k in range(11):
    s = -0.5 + k / 10
    ev = random.random()
    boy = (0.65 + 0.35 * math.cos(s * math.pi)) * random.uniform(0.85, 1.1)
    p0 = Vector((s, -0.12 * (s * 2) ** 2, 0))
    pts = [p0 + Vector((0.03 * math.sin(u * 6 + ev * 5), 0.28 * u ** 1.8, boy * u)) for u in [i / 7 for i in range(8)]]
    dg.ekle(tup(pts, lambda u: (0.07 * (1 - u) ** 0.7 + 0.004, 0.035 * (1 - u) ** 0.7 + 0.003), m=5, bas=1.0, ton=0.55 + 0.15 * (k % 3 == 1), evre=ev))
taban = [Vector((-0.5 + i / 20, -0.12 * ((-0.5 + i / 20) * 2) ** 2, 0.03)) for i in range(21)]
dg.ekle(tup(taban, lambda u: (0.03, 0.05), m=5, bas=1.0, ton=0.45))
dg.kur("dalga")

# ---------------------------------------------------------------- 5) yarık damarı: dik diller kümesi (boy 1)
dm = Yap()
for k in range(4):
    a = k / 4 * math.tau + random.uniform(-0.4, 0.4)
    ev = random.random()
    boy = random.uniform(0.6, 1.0)
    pts = [Vector((math.cos(a) * 0.12 * (1 + u), math.sin(a) * 0.12 * (1 + u), boy * u)) + Vector((0.04 * math.sin(u * 6 + ev * 6), 0, 0)) for u in [i / 6 for i in range(7)]]
    dm.ekle(tup(pts, lambda u: (0.14 * (1 - u) ** 0.75 + 0.005, 0.08 * (1 - u) ** 0.75 + 0.004), m=5, bas=1.0, ton=0.6 if k % 2 else 0.45, evre=ev))
dm.kur("damar")

disa_aktar("issai_kaiku")
if "--onizle" in sys.argv:
    import k65_onizle
    # önizlemede büst gövdesinin yerini kahverengi bir silindirle göster (yalnız ölçü kıyası; oyuna gitmez, dışa aktarıldıktan sonra eklendi)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.48 * 1.2, depth=2.25 * 1.2, location=(0, 0, 0.625 * 1.2))
    cy = bpy.context.active_object
    cy.name = "olcu"
    vc = cy.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i in range(len(cy.data.vertices)):
        vc.data[i].color = (0, 0, 0.0, 1)
    KAH = ["8A5A3A", "5A3A26", "3A2418"]
    EM = ["FFE9A0", "FF8A1E", "8A2A12"]
    k65_onizle.onizle("issai_kaiku", "F",
                      yerlesim={"akim": (2.0, 0, 1.0), "dalga": (4.0, 0, 0), "damar": (5.6, 0, 0)},
                      renkler={"olcu": KAH, "kabuk": EM},
                      acilar=[("yan", (2.4, 9, 1.6), (2.4, 0, 1.6), 8.0), ("capraz", (-5, 5, 4), (1.6, 0, 1.2), 8.0)])
