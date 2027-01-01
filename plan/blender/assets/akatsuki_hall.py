"""Akatsuki sığınağı iç salonu (Gedō Mazō mühürleme salonu) — iç mekân sahnesi.
Kaynaklar (refs/akatsuki/hideout + refs/akatsuki, naruto.fandom):
  Akatsuki_extracting_Shukaku / Matatabi, Shukaku_Being_Extracted : koyu mavi-gri doğal mağara, kaba kaya duvar, karanlık,
     heykelin el parmakları yukarıda; üyeler parmak uçlarında durur (Gen'ei / hayalet), ışık yeşil yüzük kanjileri + hayvan
     ruhunun mavi parıltısı
  Phantom_Dragons_Nine_Consuming_Seals (iki kare) : parmak uçlarında yeşil parlayan yüzük kanjileri (零 青 白 朱 玄 三 南 北 空 玉),
     zemin kaba kaya, duvar dibinde moloz
  Gedo_Mazo_Akatsuki_Rings / Statue_sumoned : heykel zeminden belden yukarısı çıkar, mağara tavanı yüksek ve karanlık
Ortak tasarım: giriş tüneli (4,4 x 4,8 m, 9 m) -> yuvarlak doğal salon (yarıçap 24 m, duvar 16 m, kubbe tepesi 40 m,
tepede çatlak ışık gözü). Ortada heykel çukuru (yarıçap 9, 1,8 m derin, kırık taş kenar) — Gedō Mazō glb'si (ayakta 48,7 m)
burada belden gömülü durur (öneri: ölçek 0,55, ayak tabanı çukur dibinde -> tepe ~25 m). Çukur çevresinde 10 "parmak" kaidesi:
5-9 m kaya sütunlar, düz tepe (2 m) — üyelerin durduğu yer; her birinin önünde yeşil parlayan yüzük kanjisi taş levhada.
Işık: tepe gözü (soluk mavi), 6 taş mangal (kor + alev), yeşil kanjiler. Duvar dibinde su birikintisi + moloz.
Çerçeve (_int_kit): orijin = giriş eşiğinin ortası, oda +Y, z yukarı; kapı boşluğu geçilmez (çıkış [F]).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vbld as V
import bpy, bmesh
from mathutils import Vector, noise
from _vbld import K, A, PH, KK, RK, S2, IK
import _int_kit as I

NAME = "akatsuki_hall"
I.reset()
V.shots("akatsuki")
root = K.root(NAME)
M = K.mat
rock = M("M_aka_rock_blue", (0.34, 0.36, 0.42)); rock2 = M("M_aka_rock_blue_dark", (0.22, 0.23, 0.28))
rock3 = M("M_aka_rock_blue_light", (0.46, 0.47, 0.52)); floor_m = M("M_aka_rock_floor", (0.38, 0.37, 0.40))
green = M("M_ring_glow_green", (0.45, 1.0, 0.45), emit=(0.35, 1.0, 0.35))
green.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
sky = M("M_sky_glow_cave", (0.62, 0.72, 0.86), emit=(0.62, 0.72, 0.86))
ember = M("M_ember", (1.0, 0.42, 0.12), emit=(1.0, 0.36, 0.08)); flame = M("M_flame_glow", (1.0, 0.70, 0.30), emit=(1.0, 0.6, 0.2))
water = M("M_water_cave", (0.20, 0.28, 0.34), rough=0.05)
moss = M("M_moss_cave", (0.24, 0.32, 0.22))
dark = M("M_interior_dark", (0.03, 0.03, 0.04), rough=1.0)
rnd = random.Random(7)

LT = 9.0               # tünel boyu
R = 24.0
CY = LT + R - 1.0      # salon merkezi
HW, HD = 16.0, 40.0    # duvar, kubbe tepesi
TW, TH = 2.2, 4.8      # tünel yarı eni, yüksekliği


def nz(p, s=0.18, o=0.0):
    return noise.noise(Vector((p[0] * s + o, p[1] * s, p[2] * s)))


# ---------------------------------------------------------------- salon kabuğu (duvar + kubbe, içe bakan)
NT, NZ, ND = 64, 9, 9
bm = bmesh.new()
rows = []
for j in range(NZ + ND + 1):
    if j <= NZ:
        z = -0.6 + (HW + 0.6) * j / NZ
        rr = R
    else:
        phi = (j - NZ) / ND * (math.pi / 2) * 0.93          # tepe gözü açık (r ~2,6)
        z = HW + (HD - HW) * math.sin(phi)
        rr = R * math.cos(phi)
    row = []
    for i in range(NT):
        a = 2 * math.pi * i / NT
        p = (math.cos(a) * rr, math.sin(a) * rr, z)
        d = 1.0 + 0.09 * nz(p, 0.16) + 0.04 * nz(p, 0.5, 3.0)
        if j <= 2:
            d += 0.03 * (2 - j)                               # dipte döküntü şevi
        row.append(bm.verts.new((math.cos(a) * rr * d, CY + math.sin(a) * rr * d, z + 0.8 * nz(p, 0.3, 7.0) * (j > 0))))
    rows.append(row)
ENT = -math.pi / 2
for j in range(len(rows) - 1):
    for i in range(NT):
        a = 2 * math.pi * (i + 0.5) / NT
        da = math.atan2(math.sin(a - ENT), math.cos(a - ENT))
        zc = (rows[j][i].co.z + rows[j + 1][i].co.z) / 2
        if abs(da) < (TW + 0.4) / R and zc < TH + 0.6:
            continue                                         # tünel ağzı
        bm.faces.new([rows[j][i], rows[j][(i + 1) % NT], rows[j + 1][(i + 1) % NT], rows[j + 1][i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:                                           # normaller merkeze (içeri)
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, c.y - CY, c.z - 8.0))) > 0:
        f.normal_flip()
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.8)
dome = K.mesh_obj(root, "hall_shell", bm, rock2, col=True)
I.HIDE_TOP.append(dome)
# tepe gözü: dışında soluk gök (ışık çatlağı)
o = K.cyl(root, "oculus_sky", (0.0, CY, HD + 1.5), R * math.cos(math.pi / 2 * 0.93) + 1.0, 0.1, sky, segs=12)
I.HIDE_TOP.append(o)

# ---------------------------------------------------------------- zemin (kaba kaya) + heykel çukuru
PR, PD = 9.0, 1.8
bm = bmesh.new()
NR, NA = 16, 64
grid = []
for k in range(NR + 1):
    rr = (R + 0.6) * k / NR
    ring = []
    for i in range(NA if k else 1):
        a = 2 * math.pi * i / NA
        x, y = math.cos(a) * rr, math.sin(a) * rr
        if rr < PR - 1.5:
            z = -PD
        elif rr < PR + 0.3:
            z = -PD * max(0.0, (PR + 0.3 - rr) / 1.8)
        else:
            z = 0.12 * nz((x, y, 0), 0.35) + 0.06 * nz((x, y, 0), 1.1, 2.0)
        ring.append(bm.verts.new((x, CY + y, z)))
    grid.append(ring)
for i in range(NA):
    bm.faces.new([grid[0][0], grid[1][i], grid[1][(i + 1) % NA]])
for k in range(1, NR):
    for i in range(NA):
        bm.faces.new([grid[k][i], grid[k][(i + 1) % NA], grid[k + 1][(i + 1) % NA], grid[k + 1][i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    if f.normal.z < 0:
        f.normal_flip()
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.5)
K.mesh_obj(root, "hall_floor", bm, floor_m, col=True)
# çukur kenarı: kırık iri taşlar (halka)
for i in range(22):
    a = 2 * math.pi * i / 22 + rnd.uniform(-0.08, 0.08)
    if i % 7 == 3:
        continue
    S2.rock_mass(root, "rim%d" % i, (math.cos(a) * (PR + 0.4), CY + math.sin(a) * (PR + 0.4), 0.15), (rnd.uniform(1.2, 2.0), rnd.uniform(1.0, 1.5), rnd.uniform(0.5, 0.9)),
                 rock if i % 2 else rock3, seed=100 + i, sub=1, rough=0.25, bottom=-0.4)

# ---------------------------------------------------------------- giriş tüneli (kaba kemer kesit)
bm = bmesh.new()
NS, NL = 14, 10
secs = []
for k in range(NL + 1):
    y = -0.3 + (LT + 2.2) * k / NL
    sec = []
    for i in range(NS + 1):
        t = i / NS
        if t < 0.2:      # sol duvar
            x, z = -TW, TH * 0.62 * t / 0.2
        elif t > 0.8:
            x, z = TW, TH * 0.62 * (1 - t) / 0.2
        else:           # kemer
            a = math.pi * (1 - (t - 0.2) / 0.6)
            x, z = math.cos(a) * TW, TH * 0.62 + math.sin(a) * TH * 0.38
        nn = 0.22 * nz((x, y, z), 0.6, 11.0) if 0 < k < NL else 0.08 * nz((x, y, z), 0.6, 11.0)
        sec.append(bm.verts.new((x * (1 + nn), y, max(0.0, z + nn * 0.6))))
    secs.append(sec)
for k in range(NL):
    for i in range(NS):
        bm.faces.new([secs[k][i], secs[k][i + 1], secs[k + 1][i + 1], secs[k + 1][i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, 0, c.z - TH * 0.4))) > 0:
        f.normal_flip()
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.6)
tun = K.mesh_obj(root, "tunnel", bm, rock2, col=True)
I.HIDE_TOP.append(tun)
RK.block(root, "tunnel_floor", -TW - 0.3, TW + 0.3, -0.3, LT + 2.0, -0.4, 0.0, floor_m)
for i in range(12):            # tünel döşeme taşları (aşınmış yol)
    K.box(root, "tflag%d" % i, (rnd.uniform(-1.2, 1.2), 0.6 + i * 0.8, 0.02), (rnd.uniform(0.6, 1.1), 0.6, 0.05), rock3,
          rot=(0, 0, rnd.uniform(-0.3, 0.3)))
# giriş: dış ışık + geçilmez kapı boşluğu (iç mekân kuralı)
o = K.box(root, "door_outside", (0, -0.5, TH / 2), (2 * TW + 0.8, 0.02, TH + 0.4), M("M_outside_glow_rain", (0.55, 0.60, 0.66), emit=(0.55, 0.60, 0.66)))
I.HIDE_TOP.append(o)
I.colonly(root, "door_gap", (0, -0.15, TH / 2), (2 * TW + 0.6, 0.3, TH + 0.5))

# ---------------------------------------------------------------- 10 parmak kaidesi + yüzük kanjileri
RINGS = "零青白朱玄三南北空玉"
PRR = 15.0
for i, ch in enumerate(RINGS):
    a = math.radians(-35 + i * 250 / 9)          # girişin (-90 derece) karşısında, iki yana 250 derecelik yay
    x, y = math.cos(a) * PRR, CY + math.sin(a) * PRR
    h = 5.0 + 4.0 * (0.5 + 0.5 * math.sin(i * 1.3 + 0.6))
    S2.rock_mass(root, "fing%d" % i, (x, y, h / 2 - 0.4), (3.0, 3.0, h + 0.9), rock if i % 2 else rock2, seed=200 + i, sub=2, rough=0.14,
                 flat_top=h, bottom=-0.5)
    S2.rock_mass(root, "fing_base%d" % i, (x, y, 0.2), (4.2, 4.2, 1.4), rock2, seed=230 + i, sub=1, rough=0.2, bottom=-0.4)
    # yüze bakan taş levha + yeşil kanji (merkeze bakar)
    to_c = math.atan2(CY - y, -x)
    e = PH.empty(root, "ring_%d" % i, (x + math.cos(to_c) * 1.35, y + math.sin(to_c) * 1.35, h - 0.6), to_c + math.pi / 2)
    K.box(e, "ring_tab%d" % i, (0, -0.02, 0), (0.8, 0.12, 0.8), rock2)
    K.cyl(e, "ring_disc%d" % i, (0, -0.1, 0), 0.33, 0.03, green, segs=20, axis='Y')
    IK.kanji(e, "ring_k%d" % i, ch, (0, -0.125, 0), 0.42, rock2, depth=0.01)
# heykel yeri işareti (glb'ye girmez): görüntüde büyük silüet göstermek yerine yalnız boş çukur

# ---------------------------------------------------------------- mangallar (6) + su birikintisi + moloz
for i in range(6):
    a = math.radians(-90 + 30 + i * 60) + math.radians(15)
    rr = PR + 3.2
    x, y = math.cos(a) * rr, CY + math.sin(a) * rr
    A.lathe(root, "braz%d" % i, [(0.0, 0.0), (0.35, 0.0), (0.25, 0.5), (0.3, 0.75), (0.55, 0.95), (0.5, 1.02), (0.0, 1.0)], rock3, segs=10,
            center=(x, y, 0.0), col=False)
    RK.colonly_box(root, "braz%d_c" % i, (x, y, 0.5), (1.0, 1.0, 1.0))
    K.cyl(root, "braz%d_e" % i, (x, y, 1.02), 0.42, 0.06, ember, segs=10)
    for k in range(3):
        K.cyl(root, "braz%d_f%d" % (i, k), (x + 0.15 * math.cos(k * 2.1), y + 0.15 * math.sin(k * 2.1), 1.3), 0.1 - k * 0.02, 0.5 - k * 0.1, flame,
              segs=6, r2=0.01)
for i, (a, w) in enumerate(((math.radians(30), 5.0), (math.radians(150), 3.6))):
    x, y = math.cos(a) * (R - 3.5), CY + math.sin(a) * (R - 3.5)
    K.cyl(root, "pool%d" % i, (x, y, 0.06), w / 2, 0.04, water, segs=14)
    S2.rock_mass(root, "pool_moss%d" % i, (x + 1.2, y + 0.8, 0.05), (2.2, 1.6, 0.3), moss, seed=300 + i, sub=1, rough=0.2, col=False)
for i in range(14):
    a = rnd.uniform(0, 2 * math.pi)
    if abs(math.atan2(math.sin(a - ENT), math.cos(a - ENT))) < 0.3:
        continue
    S2.rubble(root, "deb%d" % i, (math.cos(a) * (R - 1.5), CY + math.sin(a) * (R - 1.5), 0.0), 1.8, 6, 400 + i, [rock, rock2, rock3], size=(0.3, 1.1))
# tavandan sarkan sarkıtlar
for i in range(18):
    a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(6, R - 5)
    x, y = math.cos(a) * rr, CY + math.sin(a) * rr
    zt = HW + (HD - HW) * math.sqrt(max(0.0, 1 - (rr / R) ** 2)) - 0.6
    L = rnd.uniform(1.5, 4.0)
    o = K.cyl(root, "stal%d" % i, (x, y, zt - L / 2), 0.45, L, rock2, segs=6, r2=0.02)
    o.rotation_euler = (math.pi, 0, 0)
    I.HIDE_TOP.append(o)

W_, D_, H_ = 2 * R, LT + 2 * R, HD
cams = [((0.0, 1.0, 1.7), (0.0, CY, 8.0), 18),
        ((-14.0, CY + 12.0, 3.0), (6.0, CY - 6.0, 4.0), 18),
        ((12.0, CY - 16.0, 9.0), (-4.0, CY + 8.0, 4.0), 18)]
lights = [((math.cos(math.radians(-60 + i * 60)) * (PR + 3.2), CY + math.sin(math.radians(-60 + i * 60)) * (PR + 3.2), 1.6), 900, (1.0, 0.6, 0.3))
          for i in range(6)] + [((0, CY, 14.0), 6000, (0.6, 0.75, 1.0)), ((0, CY - 6, 6.0), 2500, (0.5, 1.0, 0.5))]
I.finish_interior(root, NAME, W_, D_, H_, None, cams=cams, lights=lights, ambient=(0.55, 0.60, 0.75), amb_strength=0.35, res=(1280, 720),
                  top_sets=((),), top_z=None)
V.info(root, NAME, (0.0, 0.0, 0.0), "salon_merkezi_glb=(0,0,%.1f) heykel_cukuru r=%.0f derin=%.1f kaide_ust 5-9" % (-CY, PR, PD))
