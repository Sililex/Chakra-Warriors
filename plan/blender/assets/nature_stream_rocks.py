"""Dere kesiti (8 m, akış +Y yönünde): çakıllı yatak + toprak / çim kıyı, yatağa gömülü taşlar, taşların ARASINDAN akan
yarı saydam turkuaz su, taşların akış-üstü (−Y) yüzünde köpük yayı ve akış-altında (+Y) V biçimli köpük izi, su
kenarında sazlar. Kaynak: refs/trees/_sheet.jpg (Son Vadi suyu, Konoha dere kıyısı): açık turkuaz-mavi düz su,
beyaz köpük çizgileri, kıyıda koyu yeşil saz.

Mantık denetimi: suyun yüzeyi (z=-0,12) yatak eğimini kıyıda keser -> su kıyının içinde biter (havada kenar yok); taşların
tabanı yatağın içinde; köpük yalnız suyun içinde duran taşlarda ve akış yönüyle tutarlı (önde yay, arkada iz); sazlar
yalnız su çizgisinin hemen kıyısında. Akış = doku kaydırma (KHR_texture_transform ofseti, KHR_animation_pointer ile glb
animasyonu); 4 sn'de tam 1 döşeme -> kusursuz döngü. Sazlar kemikle salınır (aynı 4 sn döngü). Duman / parçacık kartı yok."""
import sys, os, math, random, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _nature as N

NAME = "stream_rocks"; LOOP = 240

# önizleme zemini (asset_kit, z=0) dere yatağını örtüyor: yalnız bu betikte yatağın altına indir (asset_kit'e dokunmadan)
_orig_scene = K._scene_for_render


def _scene_low_ground(r):
    sc, lo, hi = _orig_scene(r)
    bpy.data.objects["_scale_ground"].location.z = -0.46
    return sc, lo, hi


K._scene_for_render = _scene_low_ground
WZ = -0.12            # su yüzeyi
rnd = random.Random(12)
K.reset()
root = K.root(NAME)
cx = lambda y: 0.30 * math.sin(y * 0.55)          # dere ekseninin hafif kıvrımı


def bed_z(x, y):
    d = abs(x - cx(y))
    if d < 0.95:
        return -0.42 + 0.04 * math.sin(x * 3 + y * 2)
    if d < 1.75:
        t = (d - 0.95) / 0.8
        return -0.42 + 0.42 * (3 * t * t - 2 * t ** 3)
    return 0.0


# ---------------------------------------------------------------- yatak + kıyı
m_peb = K.mat_tex("M_stream_bed", "ground_cobble", tint=(0.80, 0.82, 0.80))
m_dirt = K.mat_tex("M_ground_dirt", "ground_dirt", normal=False)
m_grass = K.mat_tex("M_ground_grass", "ground_grass", normal=False)
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
XS = [(-3.0 + 0.25 * i) for i in range(25)]
YS = [(-4.0 + 0.5 * j) for j in range(17)]
grid = [[bm.verts.new((x, y, bed_z(x, y))) for x in XS] for y in YS]
for j in range(len(YS) - 1):
    for i in range(len(XS) - 1):
        f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        c = f.calc_center_median()
        d = abs(c.x - cx(c.y))
        f.material_index = 0 if d < 1.25 else (1 if d < 2.1 else 2)
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x / 1.5, l.vert.co.y / 1.5)
me = bpy.data.meshes.new("bed"); bm.to_mesh(me); bm.free()
for m in (m_peb, m_dirt, m_grass):
    me.materials.append(m)
bed = bpy.data.objects.new("stream_bed-col", me); K._link(bed, root)

# ---------------------------------------------------------------- taşlar
m_rock = K.mat_tex("M_ground_rock", "ground_rock")
m_moss = K.mat_tex("M_moss", "ground_grass", normal=False, tint=(0.66, 0.74, 0.50))
in_water = []   # (x, y, yarıçap su çizgisinde)
rock_specs = [  # x ofset (eksene göre), y, boyut, tohum, suda mı
    (-0.35, -2.6, (0.9, 0.7, 0.75), 31, True),
    (0.45, -0.6, (1.1, 0.8, 0.85), 32, True),
    (-0.25, 1.4, (0.7, 0.6, 0.62), 33, True),
    (0.30, 3.0, (0.6, 0.55, 0.55), 34, True),
    (1.75, -1.9, (1.5, 1.2, 1.1), 35, False),
    (-1.85, 0.3, (1.8, 1.4, 1.3), 36, False),
    (1.65, 2.2, (0.9, 0.8, 0.7), 37, False),
    (-1.6, 3.4, (0.8, 0.7, 0.6), 38, False),
]
for k, (ox, y, sz, sd, wet) in enumerate(rock_specs):
    x = cx(y) + ox
    z = bed_z(x, y)
    N.rock_obj(root, "rock%d" % k, sz, sd, (x, y, z), rnd.uniform(0, 6.28), m_rock, m_moss, tile=max(sz) * 1.2,
               sink=0.22, cuts=7, sub=2, moss_dot=0.75 if wet else 0.62)
    if wet:
        in_water.append((x, y, min(sz[0], sz[1]) * 0.42))

# ---------------------------------------------------------------- su yüzeyi (akan)
m_water, mp_w = N.water_mat("M_water_stream", "water_stream", (1.0, 1.0))
try:
    m_water.surface_render_method = 'BLENDED'
except Exception:
    pass
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
rows = []
for y in YS:
    c = cx(y)
    rows.append([bm.verts.new((c - 1.45 + 0.25 * i, y, WZ)) for i in range(13)])
for j in range(len(rows) - 1):
    for i in range(12):
        f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        for l in f.loops:
            co = l.vert.co
            l[uvl].uv = ((co.x - cx(co.y)) / 2.9 + 0.5, co.y / 2.0)   # u dere boyunca sabit (akış çizgileri eksene paralel)
me = bpy.data.meshes.new("water"); bm.to_mesh(me); bm.free()
me.materials.append(m_water)
for p in me.polygons:
    p.use_smooth = True
wat = bpy.data.objects.new("stream_water", me); K._link(wat, root)

# ---------------------------------------------------------------- köpük: taş önünde yay + arkada V izi
m_foam, mp_f = N.water_mat("M_water_foam", "water_foam", (1.0, 1.0))
nt = m_foam.node_tree
b = nt.nodes["Principled BSDF"]
ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
for l in list(b.inputs["Alpha"].links):
    nt.links.remove(l)
rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
nt.links.new(ti.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
try:
    m_foam.blend_method = 'CLIP'
except Exception:
    pass
fb = bmesh.new(); fuv = fb.loops.layers.uv.new("UVMap")
FZ = WZ + 0.012
for (x, y, r) in in_water:
    # yay: akış-üstü yarım halka (açı 200 derece, −Y tarafı), iç kenar taşın içinde başlar
    n = 10; ring = []
    for i in range(n + 1):
        a = math.radians(-190 + 200 * i / n)     # -190..10 derece: −Y ekseni ortada
        a = math.radians(-90) + (a - math.radians(-90))
        d = Vector((math.cos(a), math.sin(a), 0))
        ring.append((fb.verts.new(Vector((x, y, FZ)) + d * r * 0.85), fb.verts.new(Vector((x, y, FZ)) + d * (r + 0.32)), i / n))
    for i in range(n):
        f = fb.faces.new((ring[i][0], ring[i + 1][0], ring[i + 1][1], ring[i][1]))
        for l, uv in zip(f.loops, [(ring[i][2] * 2, 0), (ring[i + 1][2] * 2, 0), (ring[i + 1][2] * 2, 0.35), (ring[i][2] * 2, 0.35)]):
            l[fuv].uv = uv
    # V izi: taşın iki yanından akış-altına (+Y) açılan iki şerit
    for s in (-1, 1):
        p0 = Vector((x + s * r * 0.8, y + r * 0.2, FZ))
        wl = min(1.9, 3.85 - (y + r * 0.2))            # iz dere kesitinin ucunda biter (dışarı taşmaz)
        p1 = Vector((x + s * (r * 0.8 + 0.55 * wl / 1.9), y + r * 0.2 + wl, FZ))
        side = Vector((1, 0, 0)) * 0.11
        q = [p0 - side, p0 + side, p1 + side * 1.6, p1 - side * 1.6]
        vs = [fb.verts.new(p) for p in q]
        f = fb.faces.new(vs)
        for l, uv in zip(f.loops, [(0.2 * s, 0), (0.35 * s, 0), (0.45 * s, 0.95), (0.1 * s, 0.95)]):
            l[fuv].uv = uv
me = bpy.data.meshes.new("foam"); fb.to_mesh(me); fb.free()
me.materials.append(m_foam)
foam = bpy.data.objects.new("stream_foam", me); K._link(foam, root)
N.animate_flow([(mp_w, 1.0), (mp_f, 1.0)], LOOP, tiles=1.0)

# ---------------------------------------------------------------- sazlar (su çizgisinin kıyısında, kemikle salınır)
m_reed = N.vc_mat("M_reed", (0.44, 0.62, 0.28))
m_cat = K.mat("M_cattail", (0.42, 0.27, 0.16))
mb = N.MB()
rig = A.Rig(root, NAME)
rig.bone("root", (0, 0, -0.6), (0, 0, -0.3))
spots = [(-2.9, 1), (-1.2, -1), (0.6, 1), (2.0, -1), (3.4, 1), (-3.5, -1), (1.3, -1)]
for k, (y, sgn) in enumerate(spots):
    # su çizgisi: bed_z(x)=WZ olan nokta (eksenden ~1,32 m), saz kökü bunun hemen kıyı tarafında
    d = 1.32 + 0.12
    x = cx(y) + sgn * d
    base = Vector((x, y, bed_z(x, y)))
    bn = "reed%d" % k
    rig.bone(bn, tuple(base), tuple(base + Vector((0, 0, 1.2))), "root")
    wf = lambda t, bn=bn: {bn: min(1.0, t) ** 1.3, "root": 1 - min(1.0, t) ** 1.3}
    for i in range(12):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0, 0.22)
        p = base + Vector((math.cos(a) * rr, math.sin(a) * rr, -0.04))
        dd = Vector((math.cos(a), math.sin(a), 0)) + Vector((-sgn * 0.6, 0, 0))   # suya doğru sarkar
        tone = rnd.choice((1.0, 0.88, 0.76))
        N.blade(mb, p, dd, rnd.uniform(0.7, 1.3), rnd.uniform(0.03, 0.045), rnd.uniform(0.15, 0.35), 0, wf,
                (0.40 * tone, 0.46 * tone, 0.36 * tone), (tone, tone * 1.02, tone * 0.95))
    for i in range(2):   # kamış başı (koyu kahve silindir) + sapı
        p = base + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), -0.04))
        h = rnd.uniform(1.0, 1.35)
        N.tube(mb, [p, p + Vector((0, 0, h))], [0.008, 0.006], 0, segs=3, u_rep=1, v_len=1,
               wfn=lambda ii, t, q, wf=wf: wf(t), cap_end=False)
        N.tube(mb, [p + Vector((0, 0, h * 0.78)), p + Vector((0, 0, h * 0.93))], [0.022, 0.022], 1, segs=6, u_rep=1, v_len=1,
               wfn=lambda ii, t, q, wf=wf: wf(0.85))
rig.done()
o = mb.build(root, "reeds_mesh", [m_reed, m_cat])
rig._attach(o)
names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, 4.0, i * 1.1, 1, 3, 0.3) for i, b in enumerate(names)})
print("TRIS", NAME, "reeds", mb.tris(), "water", len(wat.data.polygons) * 2, "foam", len(foam.data.polygons) * 2)
A.finish_anim(root, NAME, rig, LOOP, check_frames=[0, 60, 120, 180], view=(20, 35), zoom=0.7)
N.closeup(NAME, (cx(-0.6) + 0.45, -0.6, -0.1), (1.5, -3.2, 1.6), "close")

# ---------------------------------------------------------------- glb: tek animasyon (kemik + doku kayması), pointer açık
glb = os.path.join(K.OUT_GLB, NAME + ".glb")
lc = bpy.context.view_layer.layer_collection.children[NAME]
bpy.context.view_layer.active_layer_collection = lc
bpy.context.scene.frame_start = 0; bpy.context.scene.frame_end = LOOP
for o in list(bpy.data.objects):          # finish'in ölçek zemini / figürü asset koleksiyonuna düşüyor: glb'ye girmesin
    if o.name.startswith("_scale"):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.scene.name = NAME + "_loop"   # SCENE kipinde animasyon adı = sahne adı
# export_apply=False: değiştirici yok (iskelet derisi ayrıca aktarılır); True iken değerlendirilmiş malzeme kopyaları
# KHR_animation_pointer malzeme aramasını bozuyor (Blender 4.2 hatası)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True,
                          export_animation_mode='SCENE', export_pointer_animation=True)
# Blender 4.2 SCENE kipi pointer ile çöküyor -> ACTIONS kipinde ayrı çıkan animasyonları (kemik + su + köpük) tek
# "<ad>_loop" animasyonunda birleştir (yalnız JSON; örnek verisi tamponda aynen kalır).
with open(glb, "rb") as fh:
    data = fh.read()
ln = struct.unpack("<I", data[12:16])[0]
js = json.loads(data[20:20 + ln])
rest = data[20 + ln:]
anims = js.get("animations", [])
print("GLB_ANIMS_RAW", [(a.get("name"), len(a["channels"])) for a in anims])
if len(anims) > 1:
    merged = {"name": NAME + "_loop", "channels": [], "samplers": []}
    for an in anims:
        off = len(merged["samplers"])
        merged["samplers"] += an["samplers"]
        for ch in an["channels"]:
            ch = dict(ch); ch["sampler"] += off
            merged["channels"].append(ch)
    js["animations"] = [merged]
elif anims:
    anims[0]["name"] = NAME + "_loop"
jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
jb += b" " * ((4 - len(jb) % 4) % 4)
out = data[:12] + struct.pack("<I", len(jb)) + b"JSON" + jb + rest
out = out[:8] + struct.pack("<I", len(out)) + out[12:]
with open(glb, "wb") as fh:
    fh.write(out)
for an in js.get("animations", []):
    ptrs = [c["target"].get("extensions", {}).get("KHR_animation_pointer", {}).get("pointer") for c in an["channels"]]
    ptrs = [p for p in ptrs if p]
    durs = [js["accessors"][s["input"]].get("max", [0])[0] for s in an["samplers"]]
    print("GLB_ANIM2", an.get("name"), "channels=%d" % len(an["channels"]), "pointers=", ptrs, "dur=%.3f" % max(durs))
print("GLB_MATS", [(m["name"], m.get("alphaMode", "OPAQUE")) for m in js["materials"]])
print("GLB_EXT", js.get("extensionsUsed"))
for nd in js["nodes"]:
    if nd.get("name", "").endswith("-col") or nd.get("name", "").endswith("-colonly"):
        print("COLNODE", nd["name"])
