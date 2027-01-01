# Doton: Chōkeijūgan v2 (Doton rehberi kart 071): hafifleyen kullanıcı ve havada taşınan dev kaya. Palet T (kaya) + A (beden kırıntısı).
# Parçalar: tas_kaya_a / tas_kaya_b (dev kayanın iki yarısı: birlikte tek kaya, çarpışta ikiye ayrılır; ~4.6 m, alt yüz yassı, üstte ışık
#           alan geniş düzlemler), kok (kayanın altında asılı toprak kökü: yükselirken dökülür), cukur (kayanın söküldüğü yerde kalan
#           çukur: kırık dudak + koyu iç), krater (düştüğü yerde geniş kırık dudak), tas_parca0..2 (çarpışta saçılan iri parçalar)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
import bmesh
from mathutils import Vector, noise

ID = "doton_chokeijugan"
basla(71)

rnd = random.Random(710)
# dev kaya: elipsoit üzerinde seyrek noktalar → geniş temiz düzlemler; alt yassı (yerden sökülmüş taban)
pts = []
for i in range(26):
    u = rnd.uniform(-1, 1); a = rnd.uniform(0, math.tau)
    r = math.sqrt(1 - u * u)
    p = Vector((math.cos(a) * r * 2.3, math.sin(a) * r * 2.0, u * 1.7 + 0.2))
    p.z = max(p.z, -1.05 + 0.15 * rnd.random())
    pts.append(p)
pts += [Vector((0.4, -0.3, 2.05)), Vector((-0.8, 0.5, 1.85)), Vector((1.4, 0.4, 1.4)), Vector((-1.6, -0.6, 1.2))]


def yarim(ad, isaret):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(5), verts=bm.verts[:], edges=bm.edges[:])
    # kırık düzlemi: hafif eğik dikey düzlem (iki yarı birbirine tam oturur)
    no = Vector((1.0, 0.18, 0.12)).normalized() * isaret
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.15, 0, 0), plane_no=no, clear_inner=True)
    kenar = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bmesh.ops.holes_fill(bm, edges=kenar, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    def rf(p, n, ph):
        h = (p.z + 1.1) / 3.3
        kesit = abs(n.dot(no)) > 0.98
        r = 0.1 if kesit else (0.15 if p.z < -0.8 else 0.4 + 0.6 * h)    # kırık yüz ve taban koyu
        g = 0.82 if ph else (0.7 if n.z > 0.62 and not kesit else 0.3)
        return (r, g, 0.3 if isaret > 0 else 0.7, 0.2 + 0.7 * (1 - h))
    return sert_bm(ad, bm, pah=0.09, renk_fn=rf)


yarim("tas_kaya_a", 1.0)
yarim("tas_kaya_b", -1.0)

# kok: kayanın altında asılı toprak (yumuşak, sarkan loblar)
y = Yap(); A = []
NX, NY = 20, 7
idx = {}
for i in range(NX):
    for j in range(NY + 1):
        a = i / NX * math.tau; w = j / NY
        lob = 1.0 + 0.25 * math.sin(a * 5 + 0.3) + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.4)))
        r = 1.6 * (1 - w ** 1.6) * lob
        z = -0.95 - 0.9 * w * (0.8 + 0.4 * max(0, math.sin(a * 3 + 1.0)))
        idx[i, j] = y.nokta(Vector((math.cos(a) * r * 1.1, math.sin(a) * r, z)), 0.35 + 0.4 * (1 - w), 0.3, 0.5, (i / NX, w)); A.append(0.1 + 0.9 * (1 - w))
for i in range(NX):
    for j in range(NY):
        y.F.append((idx[i, j], idx[(i + 1) % NX, j], idx[(i + 1) % NX, j + 1], idx[i, j + 1]))
nesne("kok", y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


def cukur(ad, R0, H, ic_der, lob, ev):
    y = Yap(); A = []
    NX, NY = 28, 7
    idx = {}
    for i in range(NX):
        for j in range(NY + 1):
            a = i / NX * math.tau; w = j / NY
            lo = 1.0 + 0.1 * math.sin(a * lob + ev) + 0.07 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, ev)))
            if w < 0.5:
                t = w / 0.5
                r = R0 * (1.25 - 0.25 * t) * lo
                z = H * math.sin(t * math.pi * 0.5) ** 1.4 - (0.06 if j == 0 else 0)
                rr = 0.2 + 0.8 * t; g = 0.78 if t > 0.8 else 0.3
            else:
                t = (w - 0.5) / 0.5
                r = R0 * (1 - t) ** 0.9 * lo
                z = H * (1 - t) ** 2.2 + ic_der * t
                rr = 0.03 + 0.9 * (1 - min(1.0, t * 2.5)) ** 2; g = 0.25
            idx[i, j] = y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), rr, g, 0.5, (i / NX, w)); A.append(0.2 + 0.8 * (1 - w))
    for i in range(NX):
        for j in range(NY):
            y.F.append((idx[i, j], idx[(i + 1) % NX, j], idx[(i + 1) % NX, j + 1], idx[i, j + 1]))
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=A)


cukur("cukur", 2.0, 0.35, 0.03, 6, 0.4)
cukur("krater", 3.0, 0.55, 0.03, 8, 1.7)

for k in range(3):
    r2 = random.Random(720 + k)
    s = 0.45 + 0.15 * k
    pp = [Vector((r2.uniform(-1, 1) * s, r2.uniform(-1, 1) * s * 0.8, r2.uniform(-1, 1) * s * 0.7)) for _ in range(11)]
    pp += [Vector((s, 0, 0.2 * s)), Vector((-s, 0.1, 0.3 * s)), Vector((0, 0, -0.7 * s))]
    sert("tas_parca%d" % k, pp, pah=0.05)

for ob in bpy.context.scene.objects:
    if ob.type == 'MESH':
        print("UCGEN", ob.name, say(ob))
disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["tas_kaya_a"].location = (0.25, 0, 3.2)
    bpy.data.objects["tas_kaya_b"].location = (-0.25, 0, 3.2)
    bpy.data.objects["kok"].location = (0, 0, 3.2)
    bpy.data.objects["cukur"].location = (0, 0, 0.0)
    bpy.data.objects["krater"].location = (8, 0, 0)
    for k in range(3):
        bpy.data.objects["tas_parca%d" % k].location = (6.5 + k * 1.4, -3.2, 0.4)
    onizle_d(ID, "dT", acilar=[("on", (3, -22, 3), (3, 0, 2.2), 15.0), ("yan", (22, 0, 3), (0, 0, 2.2), 15.0),
                               ("omuz", (-6, -14, 9), (3, 0, 1.5), 16.0), ("ust", (3, 0, 20), (3, 0, 0), 16.0)])
