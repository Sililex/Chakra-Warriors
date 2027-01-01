# Ressenpū v2 (Fūton rehberi kart 032, palet V): geniş gövdeli kasırga. Birim gövde: yarıçap 1, yükseklik 1 (oyunda ölçeklenir).
# taban: dış çemberi belirleyen alçak toz şeridi (1.15 tur, yarıçapı biraz büyüyen sarmal; ucu başına biner)
# kol0-2: farklı yüksekliklerde dışa açılan üç üst kol (yarıçap 0.6 → 1.05), orta geniş boş kalır; her biri ayrı hızla döner
# ic: alt bölgede, iç akım (daha sık, ince, ters yönde hızlı)
# tas_parca0-1: dağılırken yakına düşen ağır parçalar (birkaç temiz pahlı düzlem, bölünmez)
# Çıkış: godot/data/fx_ressenpu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *
import bmesh

basla(32)

# ---------------------------------------------------------------- taban
n = 48
pts = []
for i in range(n):
    u = i / (n - 1)
    a = u * math.tau * 1.15
    r = 1.0 + 0.06 * u
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.06)))
y = serit(pts, lambda u: 0.05 * (1.0 - 0.5 * u) + 0.008, lambda u, i: (Vector((0, 0, 1)) + (pts[i].normalized() * 0.55)).normalized(),
          G=lambda u, v: 0.2 + 0.5 * v, A=lambda u: 1.0 - 0.5 * u, kalin=0.15,
          nrm=lambda u, i: Vector((pts[i].x, pts[i].y, 0)).normalized())
y.kur("taban")


# ---------------------------------------------------------------- üst kollar
def kol(ad, h0, h1, r0, r1, a0, tur, gen0, faz, ters=1.0):
    n = 30
    P = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + ters * u * tur * math.tau
        r = r0 + (r1 - r0) * (u ** 0.8)
        h = h0 + (h1 - h0) * u + 0.04 * math.sin(u * 8 + faz * 5)
        P.append(Vector((math.cos(a) * r, math.sin(a) * r, h)))

    def yan(u, i):
        t = teget(P, i)
        dis = Vector((P[i].x, P[i].y, 0)).normalized()
        return (Vector((0, 0, 1)) * 0.8 + dis * 0.45 * u).normalized()   # bant dik başlar, uca doğru dışa yatar
    return serit(P, lambda u: gen0 * 0.75 * (1 - u) ** 0.6 + 0.008, yan, G=lambda u, v: (1 - u) * v, faz=faz,
                 A=lambda u: 1.0 - 0.7 * u, kalin=0.12, nrm=lambda u, i: Vector((P[i].x, P[i].y, 0)).normalized())


y = kol("k", 0.12, 0.5, 0.62, 0.98, 0.0, 0.62, 0.13, 0.1)
y.ekle(kol("k", 0.2, 0.42, 0.7, 1.0, math.pi, 0.55, 0.09, 0.6))
y.kur("kol0")
y = kol("k", 0.35, 0.78, 0.66, 1.05, 2.0, 0.58, 0.12, 0.3)
y.ekle(kol("k", 0.45, 0.72, 0.72, 1.02, 5.1, 0.45, 0.08, 0.8))
y.kur("kol1")
y = kol("k", 0.6, 1.0, 0.7, 1.12, 4.0, 0.5, 0.11, 0.5)
y.ekle(kol("k", 0.7, 0.95, 0.75, 1.08, 1.0, 0.42, 0.075, 0.9))
y.kur("kol2")

# ---------------------------------------------------------------- iç akım (ters yönde, alçak)
y = kol("k", 0.02, 0.38, 0.38, 0.6, 0.5, 0.8, 0.06, 0.2, -1.0)
y.ekle(kol("k", 0.05, 0.3, 0.42, 0.62, 3.6, 0.7, 0.05, 0.7, -1.0))
for k in range(len(y.G)):
    y.G[k] = min(1.0, y.G[k] + 0.35)
y.kur("ic")


# ---------------------------------------------------------------- ağır parçalar (pahlı kaya; bölünmez)
def tas(ad, olc, tohum):
    random.seed(tohum)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * olc[0], v.co.y * olc[1], v.co.z * olc[2])) + Vector([random.uniform(-0.06, 0.06) for _ in range(3)])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.035, segments=1, affect='EDGES')
    bmesh.ops.split_edges(bm, edges=list(bm.edges))   # her düzlem kendi köşeleriyle: temiz pah, yumuşatılmış gölge yok
    me = bpy.data.meshes.new(ad)
    bm.to_mesh(me)
    bm.free()
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        s = 0.82 + 0.18 * (v.co.z / olc[2] + 0.5)
        vc.data[i].color = (s, s, s * 0.97, 1.0)
    me.uv_layers.new(name="UV")
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["kati"] = 1
    return ob


tas("tas_parca0", (0.22, 0.17, 0.14), 3)
tas("tas_parca1", (0.16, 0.2, 0.11), 9)

disa_aktar("ressenpu")
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and not ob.name.startswith("tas"):
            ob.scale = (3.0, 3.0, 3.5)
    onizle2("ressenpu", "fV", yerlesim={"tas_parca0": (4.2, 0, 0.2), "tas_parca1": (4.6, 0.5, 0.15)}, acilar=[
        ("yan", (0, -14, 1.8), (0, 0, 1.8), 8.5),
        ("capraz", (-9, -9, 7), (0, 0, 1.4), 9.0),
        ("ust", (0, 0, 14), (0, 0, 0), 8.0)])
