"""Çıkan glb'yi OYUNDAKİ YÜKLEYİCİ GİBİ kurup gerçek gövdede görüntüler (doğrulama: dışa aktarılan dosyanın kendisi okunur).
blender -b --python onizle.py -- <tür> <çıktı öneki> <cins m|f> <giysi payı> <renk r,g,b> <görünümler: arka,yan,ucte,on,yakin,tek> [en] [boy]"""
import bpy, sys, os, math, json, struct
import numpy as np
from mathutils import Vector, Matrix
ROOT = r"D:\Naruto 3D Game"; TMP = os.path.join(ROOT, "_tmp", "sirt", "bl"); BL = os.path.join(ROOT, "godot", "assets", "back_bl")
a = sys.argv[sys.argv.index("--") + 1:]
tur, onek, cins, pay = a[0], a[1], a[2], float(a[3])
bc = tuple(float(x) for x in a[4].split(",")); gor = a[5].split(",")
EN = int(a[6]) if len(a) > 6 else 620; BOY = int(a[7]) if len(a) > 7 else 820


def glb_oku(yol):
    b = open(yol, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]; J = json.loads(b[20:20 + jl]); B = b[28 + jl:]
    CT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    def acc(i):
        A = J["accessors"][i]; bv = J["bufferViews"][A["bufferView"]]; o = bv.get("byteOffset", 0) + A.get("byteOffset", 0); n = NC[A["type"]]
        d = np.frombuffer(B, CT[A["componentType"]], A["count"] * n, o).reshape(-1, n)
        if A.get("normalized"):
            d = d.astype(float) / np.iinfo(d.dtype).max
        return d
    out = {}
    for N in J["nodes"]:
        M = np.eye(4)
        if "matrix" in N:
            M = np.array(N["matrix"]).reshape(4, 4).T
        else:
            from mathutils import Quaternion
            q = N.get("rotation", [0, 0, 0, 1])
            M = np.array(Matrix.LocRotScale(Vector(N.get("translation", [0, 0, 0])), Quaternion((q[3], q[0], q[1], q[2])), Vector(N.get("scale", [1, 1, 1]))))
        e = {"M": M}
        if "mesh" in N:
            p = J["meshes"][N["mesh"]]["primitives"]; assert len(p) == 1, "malzeme başına tek parça değil"
            p = p[0]; at = p["attributes"]
            e.update(v=acc(at["POSITION"]).astype(float), n=acc(at["NORMAL"]).astype(float), uv=acc(at["TEXCOORD_0"]).astype(float), uv2=acc(at["TEXCOORD_1"]).astype(float),
                     c=acc(at["COLOR_0"]).astype(float), f=acc(p["indices"]).astype(int).reshape(-1, 3))
        out[N["name"]] = e
    return out


def yon_coz(uv2):
    a = uv2 * 2 - 1
    x, y = a[:, 0].copy(), a[:, 1].copy(); c = 1 - np.abs(x) - np.abs(y)
    t = c < 0
    x2 = np.where(t, (1 - np.abs(y)) * np.where(x >= 0, 1, -1), x); y2 = np.where(t, (1 - np.abs(x)) * np.where(y >= 0, 1, -1), y)
    d = np.stack([x2, y2, -c], 1)
    return d / np.linalg.norm(d, axis=1, keepdims=True)


G = glb_oku(os.path.join(BL, tur + ".glb"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
P3 = lambda p: (p[0], -p[2], p[1])


def toon(ad, doku=None, renk=(1, 1, 1), koseli=False):
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new; L = nt.links.new
    d = n("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1)
    s = n("ShaderNodeShaderToRGB"); L(d.outputs[0], s.inputs[0])
    r = n("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0.10; e[0].color = (0.33, 0.35, 0.46, 1); e[1].position = 0.17; e[1].color = (0.74, 0.74, 0.78, 1)
    q = e.new(0.50); q.color = (0.74, 0.74, 0.78, 1); q = e.new(0.57); q.color = (1, 1, 1, 1)
    L(s.outputs[0], r.inputs[0])
    mu = n("ShaderNodeMixRGB"); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L(r.outputs[0], mu.inputs[1])
    if doku:
        t = n("ShaderNodeTexImage"); t.image = doku; uv = n("ShaderNodeUVMap"); uv.uv_map = "U"; L(uv.outputs[0], t.inputs[0])
        c = n("ShaderNodeVertexColor"); c.layer_name = "C"
        k = n("ShaderNodeMixRGB"); k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; L(t.outputs[0], k.inputs[1]); L(c.outputs[0], k.inputs[2]); L(k.outputs[0], mu.inputs[2])
    else:
        mu.inputs[2].default_value = (*[x ** 2.2 for x in renk], 1)
    em = n("ShaderNodeEmission"); L(mu.outputs[0], em.inputs[0]); o = n("ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])
    m.use_backface_culling = True
    return m


def ekle(ad, v, f, mat, uv=None, c=None, nor=None, duz=True):
    me = bpy.data.meshes.new(ad); me.from_pydata([P3(p) for p in v], [], [tuple(int(i) for i in t) for t in f])
    if uv is not None:
        l = me.uv_layers.new(name="U"); li = np.array([lp.vertex_index for lp in me.loops])
        u = uv[li].copy(); u[:, 1] = 1 - u[:, 1]; l.data.foreach_set("uv", u.ravel())
        k = me.color_attributes.new("C", "FLOAT_COLOR", "CORNER"); k.data.foreach_set("color", np.concatenate([c[li], np.ones((len(li), 1))], 1).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if nor is not None:
        me.normals_split_custom_set_from_vertices([P3(q) for q in nor])
    me.materials.append(mat); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o); return o


im = bpy.data.images.load(os.path.join(BL, "sirt_atlas.png"))
mat = toon("sirt", im)
PAY_BEL = pay * 0.75; BELDE = not any(k.startswith("gogus") for k in G)      # belde giysi payı göğüstekinin dörtte üçü (oyundaki eski kemerlerle aynı)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def kur(ad, yer=None):
    """oyundaki yükleyicinin aynısı: yer -> giysi payı -> renk"""
    e = G[ad]; M = G[yer]["M"] if yer else e["M"]; pay = PAY_BEL if ad.startswith(("bel", "sarkbel")) else globals()["pay"]
    v = e["v"] @ M[:3, :3].T + M[:3, 3]
    nr = e["n"] @ np.linalg.inv(M[:3, :3]); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    v = v + yon_coz(e["uv2"]) * pay * e["c"][:, 2:3] * 1.6
    ren = (1 - e["c"][:, :1]) + e["c"][:, :1] * np.array(bc)[None]
    ekle(ad, v, e["f"], mat, e["uv"], lin(ren * e["c"][:, 1:2]), nr)
    return v

tek = gor == ["tek"]
hep = []
for ad in G:
    if "v" not in G[ad]:
        continue
    if ad == "gogus": hep.append(kur(ad, "yer_" + cins))
    elif ad == "bel": hep.append(kur(ad, "yer_bel_" + cins))
    elif ad.endswith("_" + cins): hep.append(kur(ad)) if not tek or BELDE or (ad.startswith("sark") and G[ad]["v"][:, 2].mean() < 0) else None
hep = np.concatenate([h for h in hep if h is not None])

if not tek:
    d = np.load(os.path.join(TMP, "govde_%s.npz" % cins)); v = d["v"] * [-1, 1, -1]; f = d["f"]
    K = json.load(open(os.path.join(TMP, "kemik_%s.json" % cins))); sh = K["J_Bip_L_UpperArm"]; nk = K["J_Bip_C_Neck"][1]; hp = K["J_Bip_C_Hips"][1]
    vn = d["n"] * [-1, 1, -1]
    def kol(p):
        p = p.copy(); xs = abs(sh[0]); w = np.clip((np.abs(p[:, 0]) - xs + 0.03) / 0.10, 0, 1); w = w * w * (3 - 2 * w); w = np.where(p[:, 1] < sh[1] - 0.135, 0, w); an = np.radians(66) * w; s = np.sign(p[:, 0])
        dx = np.abs(p[:, 0]) - xs; dy = p[:, 1] - sh[1]
        p[:, 0] = s * (xs + dx * np.cos(an) + dy * np.sin(an)); p[:, 1] = sh[1] - dx * np.sin(an) + dy * np.cos(an); return p
    ten = toon("ten", renk=(0.90, 0.74, 0.62)); ust = toon("ust", renk=(0.62, 0.64, 0.66)); alt = toon("alt", renk=(0.36, 0.38, 0.44))
    y = v[f].mean(1)[:, 1]; x = np.abs(v[f].mean(1)[:, 0])
    kal = max((PAY_BEL if BELDE else pay) - 0.004, 0.0)                                                   # giysi: gövdenin şişirilmiş kopyası
    boyun = np.clip((nk + 0.03 - v[:, 1]) / 0.05, 0, 1)[:, None]
    g = v + vn * (0.003 + kal * boyun * (1 - 0.62 * np.clip(vn[:, 1:2], 0, 1) ** 1.5))
    import bmesh
    def kesik(v, f, duz):
        """ağı düzlemlerle temiz keser: [(nokta, atılan yön)]"""
        me = bpy.data.meshes.new("k"); me.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in t) for t in f]); bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for co, no in duz:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
        r = np.array([q.co[:] for q in bm.verts]), np.array([[q.index for q in t.verts] for t in bm.faces]); bm.free(); return r
    gv_, gf = kesik(g, f, [((0, hp - 0.075, 0), (0, -1, 0)), ((0, nk + 0.012, 0), (0, 1, 0)), ((sh[0] and abs(sh[0]) + 0.20, 0, 0), (1, 0, 0)), ((-abs(sh[0]) - 0.20, 0, 0), (-1, 0, 0))])
    av, af = kesik(v + vn * 0.0025, f, [((0, 0.10, 0), (0, -1, 0)), ((0, hp + 0.02, 0), (0, 1, 0))])
    ekle("govde", kol(v), f, ten); ekle("ust", kol(gv_), gf, ust); ekle("alt", av, af, alt)
    yz = np.load(os.path.join(TMP, "yuz_%s.npz" % cins)); c = yz["v"]; ekle("yuz", c, yz["f"], ten)
    e1 = c[yz["f"][:, 1]] - c[yz["f"][:, 0]]; e2 = c[yz["f"][:, 2]] - c[yz["f"][:, 0]]; fn = np.cross(e1, e2); cn = np.zeros_like(c)
    for k in range(3): np.add.at(cn, yz["f"][:, k], fn)
    cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9
    ekle("goz", c, yz["fb"], toon("goz", renk=(0.95, 0.95, 0.94))); ekle("iris", c, yz["fi"], toon("iris", renk=(0.30, 0.22, 0.18)))
    ust_y, on_z = c[:, 1].max(), c[:, 2].max(); sm = toon("sac", renk=(0.28, 0.24, 0.24))
    sv, sf = kesik(c + cn * 0.015, yz["f"], [((0, ust_y - 0.075, on_z - 0.030), (0, -0.75, 0.66)), ((0, ust_y - 0.115, 0), (0, -1, 0))]); ekle("sac", sv, sf, sm)
    ark = v[(v[:, 1] > nk + 0.12)][:, 2].min()
    sv, sf = kesik(v + vn * 0.011, f, [((0, nk + 0.050, ark), (0, -0.90, 0.44))]); ekle("sac2", sv, sf, sm)

sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; lp = w.node_tree.nodes.new("ShaderNodeLightPath"); mx_ = w.node_tree.nodes.new("ShaderNodeMixRGB")
mx_.inputs[1].default_value = (0.10, 0.10, 0.10, 1); mx_.inputs[2].default_value = (0.80, 0.815, 0.83, 1)
w.node_tree.links.new(lp.outputs["Is Camera Ray"], mx_.inputs[0]); w.node_tree.links.new(mx_.outputs[0], bg.inputs[0])
isik = bpy.data.objects.new("g", bpy.data.lights.new("g", 'SUN')); isik.data.energy = 3.0; isik.data.angle = 0.05; sc.collection.objects.link(isik)
cd = bpy.data.cameras.new("k"); cd.type = 'ORTHO'; kam = bpy.data.objects.new("k", cd); sc.collection.objects.link(kam); sc.camera = kam
sc.render.resolution_x, sc.render.resolution_y = EN, BOY
lo, hi = hep.min(0), hep.max(0); ort = (lo + hi) / 2
AC = {"arka": (180, 6), "ucte": (142, 12), "ucte2": (222, 14), "yan": (90, 4), "on": (0, 4), "onuc": (38, 8), "yakin": (152, 14), "tek": (205, 12), "omuz": (150, 48)}
for q in gor:
    az, el = (math.radians(z) for z in (((205, 24) if q == "tek" and BELDE else AC[q]) if q in AC else (float(q[1:]), 12)))      # y<açı>: o açıdan yakın
    d = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
    if q in ("yakin", "tek", "omuz") or q not in AC:
        c = ort.copy(); sp = max((hi - lo)[1] * 1.10, (hi - lo)[0] * 1.2 * BOY / EN)
        if q != "tek": sp *= 0.80 * float(os.environ.get("YAKIN", 1)); c = c + np.array([0, float(os.environ.get("YAKINY", 0)), 0])
        if q not in AC: sp *= 0.85
        if BELDE and q != "tek": sp = max(sp, 0.40)
        if BELDE and q == "tek": sp *= 0.92
    else:
        c = np.array([0, ort[1] + 0.03, 0]); sp = max((hi - lo)[1] * 1.25, 0.98)
        if q in ("yan", "ucte", "ucte2"): c = np.array([0, ort[1] + 0.03, ort[2] * 0.62])
    cd.ortho_scale = sp if BOY >= EN else sp * EN / BOY
    kam.location = P3(c + d * 4); kam.rotation_euler = (Vector(P3(c)) - kam.location).to_track_quat('-Z', 'Y').to_euler()
    ya = az + math.radians(-38); ld = Vector(P3((math.sin(ya) * 0.75, 0.80, math.cos(ya) * 0.75)))
    isik.rotation_euler = (-ld).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(TMP, "%s_%s.png" % (onek, q)); bpy.ops.render.render(write_still=True)
print("ONIZLE_OK", tur, cins, pay, "ucgen", sum(len(G[k]["f"]) for k in G if "v" in G[k] and not k.endswith("_f" if cins == "m" else "_m")))
