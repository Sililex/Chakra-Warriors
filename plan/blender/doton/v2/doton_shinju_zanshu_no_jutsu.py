# Doton: Shinjū Zanshu no Jutsu v2 (Doton rehberi kart 008): yer altından kavrayıp boyna kadar gömme (palet Y).
# Parçalar: tas_dalis (atanın daldığı yerde içe çöken toprak dudağı), tas_tumsek (yer altı yolunda kabaran uzun toprak sırtı),
# tas_yarik (hedef ayağında açılan ikinci yarık: yıldız biçimli üç kollu oluk), tas_yaka (omuz çevresinde kapanan kırık halka:
# iç yarıçap 1 = hedef yarıçapına göre ölçeklenir), tas_dokuntu0-1 (kurtuluşta omuzdan dökülen kir topağı).
# Çıkış: godot/data/fx_doton_shinju_zanshu_no_jutsu.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_shinju_zanshu_no_jutsu"
basla(81)
rnd = random.Random(81)
rf = lambda p: 0.05 if p.z < 0.0 else 1.0


def halka(ad, r0, n, boyut, egim, tohum):
    h = Duz()
    for i in range(n):
        a = i / n * math.tau + rnd.uniform(-0.1, 0.1)
        d = Duz()
        tas_topak(d, (0, 0, -0.12), boyut, tohum + i, basik=0.7, rfn=rf, g=0.35, b=i / n, a=0.3 + 0.6 * (i % 3) / 2)
        d.donustur(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.radians(egim + rnd.uniform(-8, 8)), 3, 'Y'),
                   (math.cos(a) * r0, math.sin(a) * r0, 0))
        h.ekle(d)
    h.kur(ad)


halka("tas_dalis", 0.75, 8, (0.24, 0.16, 0.18), 30, 100)     # dışa yatık (içe çöken çukurun dudağı)
halka("tas_yaka", 1.15, 9, (0.26, 0.17, 0.2), -18, 200)        # içe yatık: boyun çevresinde kapanan halka (iç kenar ~0.95)

# yer altı sırtı: Y boyunca uzun, alçak, kırık sırtlı tümsek (1.1 m)
d = Duz()
n = 6
poly = []
for i in range(n):
    a = i / n * math.tau
    poly.append(Vector((math.cos(a) * 0.38, math.sin(a) * 0.62)))
poly, pk = pah_kose(poly, 0.1)
zs = [-0.15, 0.08, 0.2]
olc = [1.0, 0.85, 0.45]
hk = [[Vector((p.x * o + rnd.uniform(-0.02, 0.02), p.y * o, z + (rnd.uniform(-0.03, 0.03) if k == 2 else 0))) for p in poly] for k, (z, o) in enumerate(zip(zs, olc))]
loft_duz(d, hk, pk, lambda p: 0.05 if p.z < 0.02 else 1.0, g_ana=0.35, g_pah=0.85, b=0.0, a=0.6)
d.kur("tas_tumsek")

# üç kollu yarık
d = Duz()
for k in range(3):
    a = k / 3 * math.tau + rnd.uniform(-0.2, 0.2)
    yon = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-yon.y, yon.x, 0))
    L = rnd.uniform(0.7, 1.0)
    m = 5
    for i in range(m):
        u0, u1 = i / m, (i + 1) / m
        w0, w1 = 0.09 * (1 - u0) + 0.01, 0.09 * (1 - u1) + 0.01
        c0, c1 = yon * (L * u0 + 0.05), yon * (L * u1 + 0.05)
        for s in (1, -1):
            o0, o1 = c0 + yan * s * w0 + Vector((0, 0, 0.03)), c1 + yan * s * w1 + Vector((0, 0, 0.03))
            d0, d1 = c0 + Vector((0, 0, -0.15)), c1 + Vector((0, 0, -0.15))
            e0, e1 = c0 + yan * s * (w0 + 0.08), c1 + yan * s * (w1 + 0.08)
            if s > 0:
                d.yuz([d0, d1, o1, o0], 0.1, 0.0, 1.0, lambda p: 0.0); d.yuz([d0, o0, o1, d1], 0.1, 0.0, 1.0, lambda p: 0.0)
                d.yuz([o0, o1, e1, e0], 0.85, 0.0, 1.0, lambda p: 1.0); d.yuz([o0, e0, e1, o1], 0.85, 0.0, 1.0, lambda p: 1.0)
            else:
                d.yuz([d0, o0, o1, d1], 0.1, 0.0, 1.0, lambda p: 0.0); d.yuz([d0, d1, o1, o0], 0.1, 0.0, 1.0, lambda p: 0.0)
                d.yuz([o0, e0, e1, o1], 0.85, 0.0, 1.0, lambda p: 1.0); d.yuz([o0, o1, e1, e0], 0.85, 0.0, 1.0, lambda p: 1.0)
d.kur("tas_yarik")

for v in range(2):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.09, 0.12][v], [0.07, 0.09][v], [0.08, 0.1][v]), 300 + v, rfn=lambda p: 1.0, g=0.45, a=0.5)
    d.kur("tas_dokuntu%d" % v)

yol = disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"tas_": "Y"})
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    obs["tas_dalis"].location = (0, -4.0, 0)
    for k in range(3):
        o = bpy.data.objects.new("_t%d" % k, obs["tas_tumsek"].data); bpy.context.scene.collection.objects.link(o)
        o.location = (0, -2.8 + k * 1.1, 0)
    obs["tas_tumsek"].location = (0, 0.5, 0); obs["tas_tumsek"].hide_render = True
    obs["tas_yaka"].scale = (0.75, 0.75, 1.0)
    obs["tas_yarik"].location = (0, 0, -0.01)
    obs["tas_dokuntu0"].location = (0.6, 0.3, 0.45); obs["tas_dokuntu1"].location = (-0.5, -0.4, 0.3)
    # gömülü hedef: yalnız baş ve omuz üstü görünür
    sahne_ek(True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0, 0, 0.32), segments=16, ring_count=8)
    b = bpy.context.active_object; b.name = "_bas"; b.data.materials.append(toon_mat("_bas", "INSAN"))
    cam = render_ayar(1600, 900)
    isik_kur(False)
    for ad, loc, hd, persp in [("on", (0.5, 4.0, 1.4), (0, -0.5, 0.2), True), ("yan", (4.5, -1.5, 1.4), (0, -1.5, 0.2), True),
                                ("omuz", (0.6, -7.5, 2.0), (0, -1.5, 0.2), True), ("ust", (0, -2.0, 10), (0, -2.0, 0), False)]:
        kamera(cam, loc, hd, persp, olcek=6.0, lens=35.0)
        cek("BLENDER_%s_%s" % (ID, ad))
