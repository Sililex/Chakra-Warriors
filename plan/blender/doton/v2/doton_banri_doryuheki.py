# Doton: Banri Doryūheki v2 (Doton rehberi kart 070): merkezden uçlara açılan dokuz parçalı sur. Palet S (yapı).
# Bir modül = oyundaki çarpışma kutusu: genişlik 7.4 (X), derinlik 1.2 (Y), yükseklik 12 (Z, taban z=0). Modüller 7 m arayla dizilir:
#   tas_duvar    : orta modül; ön / arka yüz yatay tortu katları (derinlik 1.12-1.2, çarpışma kutusunun içinde), gövde ±3.5;
#                  iç çekirdek (derinlik 0.84) ±3.72'ye uzanır ve komşunun içinde gizlenir → dikişte ışık sızmaz, üst kenar kesintisiz
#   tas_duvar_uc : uç modül (sağ uç +X kaba kırık, sol çekirdek); oyunda sol uçta 180° döndürülür
#   eteğ: gövde zeminin 4 m altına iner (eğimde açık kalmaz)
#   tas_dudak0..1: tabanda kalkan kırık zemin dudakları, tas_parca0..1: yıkılırken üst kenardan dökülen parçalar
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
import bmesh
from mathutils import Vector

ID = "doton_banri_doryuheki"
basla(70)
H = 12.0
ETEK = -4.0
KATLAR = [(ETEK, 1.3), (1.3, 3.1), (3.1, 4.6), (4.6, 6.7), (6.7, 8.2), (8.2, 10.3), (10.3, 11.35), (11.35, 12.0)]


def renk_katli(z0, z1, k, ev):
    def fn(p, n, ph):
        h = (p.z - ETEK) / (H - ETEK)
        r = 0.08 if p.z < 0.3 else min(1.0, 0.5 + 0.5 * h)          # gömülü etek koyu kök
        g = 0.82 if ph else (0.7 if n.z > 0.72 else (0.25 if abs(n.x) > 0.7 else 0.32))
        return (r, g, ev, 0.15 + 0.7 * (p.z - ETEK) / (H - ETEK))
    return fn


def modul(ad, x0, x1, uc=False):
    """x0..x1 gövde; kat sınırları ve ön yüz kıvrımı 7 m periyotlu (komşu modülde aynen devam eder: dikişte kırılmaz).
    Her kat: üstü hafif içe çekik (ışık alan eğik ön yüz), yatayda dalgalı tortu sınırı. uc: sağ uç kaba kırık."""
    bm_all = bmesh.new()
    rnd = random.Random(sum(map(ord, ad)))
    T = 2 * math.pi / 7.0
    def dal(x, k):
        return 0.0 if k == 0 else 0.16 * math.sin(T * x + k * 1.9) + 0.06 * math.sin(2 * T * x + k * 0.7)
    def der(x, k):
        return 0.56 + 0.035 * math.sin(2 * T * x + k * 2.3) + (0.02 if k % 2 else 0.0)
    for k, (z0, z1) in enumerate(KATLAR):
        xs = [x0 + (x1 - x0) * i / 6 for i in range(7)]
        if uc:
            xs[-1] = x1 - rnd.uniform(0.0, 0.22)
        ic = 0.035 if k < 7 else 0.0
        on_a = [Vector((x, -der(x, k), z0 + dal(x, k))) for x in xs]
        on_u = [Vector((x, -(der(x, k) - ic), z1 + dal(x, k + 1) if k < 7 else z1)) for x in xs]
        ar_a = [Vector((x, der(x, k + 3), z0 + dal(x, k))) for x in reversed(xs)]
        ar_u = [Vector((x, der(x, k + 3) - ic, z1 + dal(x, k + 1) if k < 7 else z1)) for x in reversed(xs)]
        alt = on_a + ar_a
        ust = on_u + ar_u
        # halka saat yönü tutarlı olsun (alttan bakınca): ön soldan sağa, arka sağdan sola
        bm = prizma_bm(alt, ust)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        uc_x = [x0] + ([] if uc else [x1])
        sert_kenar = [e for e in bm.edges if e.calc_face_angle(0.0) > math.radians(30)
                      and not any(all(abs(v.co.x - ux) < 1e-4 for v in e.verts) for ux in uc_x)]   # dikiş kenarı pahsız: komşuyla düz birleşir
        bmesh.ops.bevel(bm, geom=sert_kenar, offset=0.05 if k != 7 else 0.12, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True)
        me = bpy.data.meshes.new("_t"); bm.to_mesh(me); bm.free()
        bm_all.from_mesh(me); bpy.data.meshes.remove(me)
    # iç çekirdek: komşu modülün içine uzanır
    cx0 = -3.72 if x0 <= -3.49 else x0 + 0.1
    cx1 = 3.72 if not uc else x1 - 0.1
    bm = kutu_bm(cx0, cx1, -0.42, 0.42, ETEK, H - 0.2)
    me = bpy.data.meshes.new("_t"); bm.to_mesh(me); bm.free()
    bm_all.from_mesh(me); bpy.data.meshes.remove(me)
    ob = sert_bm(ad, bm_all, pah=0.0, renk_fn=renk_katli(ETEK, H, 0, 0.3))
    # pah yüzleri: bevel sonrası eksene dik olmayan yüzler → G yüksek (kat sınırı ışık çizgisi)
    me = ob.data
    vc = me.color_attributes["Col"]
    for p in me.polygons:
        nn = p.normal
        egik = max(abs(nn.x), abs(nn.y), abs(nn.z)) < 0.95
        if egik:
            for vi in p.vertices:
                c = list(vc.data[vi].color); c[1] = 0.82; vc.data[vi].color = c
    return ob


modul("tas_duvar", -3.5, 3.5)
modul("tas_duvar_uc", -3.5, 3.7, uc=True)

# taban dudakları: uzun yassı kırık plaka (oyunda duvarın iki yanında dışa yatık)
for k in range(2):
    r2 = random.Random(700 + k)
    L = 1.5 + 0.4 * k
    alt = []; ust = []
    for i in range(6):
        a = i / 6 * math.tau + r2.uniform(-0.2, 0.2)
        rx = L * 0.5 * (0.85 + 0.2 * r2.random()); ry = 0.45 * (0.8 + 0.3 * r2.random())
        alt.append(Vector((math.cos(a) * rx, math.sin(a) * ry, -0.5)))
        ust.append(Vector((math.cos(a) * rx * 0.95, math.sin(a) * ry * 0.9, 0.16)))
    def rf(p, n, ph):
        r = 0.08 + 0.92 * min(1.0, max(0.0, (p.z + 0.5) / 0.66))
        return (r, 0.82 if ph else (0.68 if n.z > 0.72 else 0.3), 0.5, 0.5)
    sert("tas_dudak%d" % k, alt + ust, pah=0.05, renk_fn=rf)
for k in range(2):
    r2 = random.Random(710 + k)
    pts = [Vector((r2.uniform(-1, 1) * 0.5, r2.uniform(-1, 1) * 0.35, r2.uniform(-1, 1) * 0.3)) for _ in range(10)]
    pts += [Vector((0.5, 0, 0.2)), Vector((-0.5, 0.1, 0.25)), Vector((0, 0, -0.3))]
    sert("tas_parca%d" % k, pts, pah=0.05)

for ob in bpy.context.scene.objects:
    if ob.type == 'MESH':
        print("UCGEN", ob.name, say(ob))
disa_aktar(ID)

if "--onizle" in sys.argv:
    for i, x in enumerate([-7, 0, 7]):
        if i == 1:
            o = bpy.data.objects["tas_duvar"]
        else:
            o = bpy.data.objects["tas_duvar"].copy(); bpy.context.scene.collection.objects.link(o)
        o.location = (x, 0, 0)
    e = bpy.data.objects["tas_duvar_uc"]; e.location = (14, 0, 0)
    for k, (x, y, a) in enumerate([(-1.5, -1.3, 0.45), (2.0, 1.3, -0.45)]):
        o = bpy.data.objects["tas_dudak%d" % k]; o.location = (x, y, 0); o.rotation_euler = (a, 0, 0)
    bpy.data.objects["tas_parca0"].location = (4, -2, 0.3)
    bpy.data.objects["tas_parca1"].location = (5.5, -2, 0.3)
    onizle_d(ID, "dS", acilar=[("on", (3, -40, 6), (3, 0, 6), 32.0), ("yan", (40, -6, 6), (0, 0, 6), 16.0),
                               ("omuz", (-10, -26, 12), (4, 0, 5), 30.0), ("ust", (3, -0.1, 40), (3, 0, 0), 32.0), ("yakin", (8, -9, 3), (6, 0, 3.0), 9.0)])
