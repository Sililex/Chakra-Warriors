"""sahne + veri geçişleri + birleştirme. Ekranda yalnız EN YAKIN ruh yüzeyi + içindeki kemik çizilir (oyunda derinlik ön geçişi)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from ruh import *; from skit import roles, lin; import OpenImageIO as oiio
from mathutils import Vector, Matrix
YON = r"D:\Naruto 3D Game\_tmp\susanoo_yeni\yeni_yon"; AS = r"D:\Naruto 3D Game\godot\assets"
def temizle():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.view_settings.view_transform = "Standard"; sc.render.threads_mode = "FIXED"; sc.render.threads = 8; c = bpy.data.cameras.new("k"); o = bpy.data.objects.new("k", c); sc.collection.objects.link(o); sc.camera = o; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; return sc
OLC = {'nn': (.45, .5), 'vv': (.2, .4), 'yer': (1 / 170, .5)}
def ozmat(ad, tip):
    m = bpy.data.materials.get(ad)
    if m: return m
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    if tip in ("nn", "vv"): a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = tip; src = a.outputs["Vector"]
    elif tip == "yer": g = nt.nodes.new("ShaderNodeNewGeometry"); src = g.outputs["Position"]
    k, c = OLC[tip]; x = nt.nodes.new("ShaderNodeVectorMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = (k,) * 3; x.inputs[2].default_value = (c,) * 3; nt.links.new(src, x.inputs[0]); nt.links.new(x.outputs[0], e.inputs[0])   # negatif ışıma kırpılır: 0..1 aralığına alınır
    m.use_backface_culling = False; return m
def kamera(yer, bak, fov, res):
    sc = bpy.context.scene; o = sc.camera; o.location = yer; o.rotation_euler = (Vector(bak) - Vector(yer)).to_track_quat("-Z", "Y").to_euler(); o.data.angle = math.radians(fov); o.data.clip_end = 3000; o.data.clip_start = .1; sc.render.resolution_x, sc.render.resolution_y = res
def oku(p): i = oiio.ImageInput.open(p); a = i.read_image("float"); i.close(); return np.asarray(a, np.float32)
def yaz(a, p): a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); o = oiio.ImageOutput.create(p); o.open(p, oiio.ImageSpec(a.shape[1], a.shape[0], 3, "uint8")); o.write_image((a * 255 + .5).astype(np.uint8)); o.close()
def gecis(objs, hepsi, tip, gizli=()):
    """yalnız objs görünür; tip özniteliği EXR'a"""
    sc = bpy.context.scene; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.image_settings.color_mode = "RGBA"; sc.render.film_transparent = True; sc.eevee.taa_render_samples = 1; sc.render.filter_size = 0.01; m = ozmat("oz_" + tip, tip)
    for o in hepsi: o.hide_render = o not in objs
    for o in objs: o.data.materials.clear(); o.data.materials.append(m)
    p = os.path.join(YON, "_%d_g.exr" % os.getpid()); sc.render.filepath = p; bpy.ops.render.render(write_still=True); a = oku(p); os.remove(p); k, c = OLC[tip]; a[..., :3] = (a[..., :3] - c) / k; return a
def veri(objs, hepsi): 
    n = gecis(objs, hepsi, "nn"); v = gecis(objs, hepsi, "vv"); y = gecis(objs, hepsi, "yer"); return dict(m=n[..., 3] > .5, n=n[..., :3], v=v[..., :3], p=y[..., :3])
def gur2(p, fr, tohum=0):
    q = p * np.array(fr, np.float32) + 100; b = np.floor(q); f = q - b; f = f * f * (3 - 2 * f); o = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                h = np.sin(((b[..., 0] + i) * 127.1 + (b[..., 1] + j) * 311.7 + (b[..., 2] + k) * 74.7) % 6283.185 + tohum) * 43758.5453; h -= np.floor(h); o = o + h * (f[..., 0] if i else 1 - f[..., 0]) * (f[..., 1] if j else 1 - f[..., 1]) * (f[..., 2] if k else 1 - f[..., 2])
    return o
def gm(p, m, fr, t=0): o = np.zeros(m.shape, np.float32); o[m] = gur2(p[m], fr, t); return o
def kay(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)
def genis(m, r):
    o = m.copy()
    for i in range(1, r + 1):
        for dy, dx in ((i, 0), (-i, 0), (0, i), (0, -i), (int(i * .7), int(i * .7)), (-int(i * .7), int(i * .7)), (int(i * .7), -int(i * .7)), (-int(i * .7), -int(i * .7))): o |= kay(m, dy, dx)
    return o
KOR = (0, -.35, 6.9)
def boya(zemin, dis, ic, goz, renk, kam, olcek, sure, gece, kal=3, taban=3.9, iz=None):
    """zemin: doğrusal RGB. dis/ic/goz: veri geçişleri. renk: oyuncunun iki rengi (roles ile aynı türetme)"""
    R = [np.array(lin(c), np.float32) for c in roles(*renk)]; ANA, PLA, ACI, KEN, KOY, _, KEM, KNK = R; CEK = np.array(lin(tuple(.35 * x + .65 for x in roles(*renk)[6])), np.float32); out = zemin.copy(); kam = np.array(kam, np.float32)
    def ndv(d): v = kam - d["p"]; v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-6; return np.abs((d["n"] * v).sum(-1)), v
    TINT = np.clip(ANA / (ANA.max() + 1e-3), .22, 1) * .8 + .1   # arkadaki manzara chakra renginden süzülür
    def koy_(m, c, a, tint=None): 
        nonlocal out
        a = np.broadcast_to(np.asarray(a, np.float32), m.shape)[m][:, None]; out[m] = out[m] * (1 - a) * (TINT if tint is None else np.where(tint[m][:, None], 1, TINT)) + (c if c.ndim == 1 else c[m]) * a
    # --- iç: kemik ve çekirdek
    nv, _ = ndv(ic); m = ic["m"]; kr = ic["v"][..., 0] > .5; rk = np.linalg.norm(ic["p"] / olcek - np.array(KOR, np.float32), axis=-1) + (gm(ic["p"] / olcek, m, (2, 2, 1.2), 5) - .5) * .8 + (nv < .4) * .45; c = np.empty(zemin.shape, np.float32); c[:] = ANA; c[rk < 2.7] = ACI; c[rk < 1.95] = KEN; c[rk < 1.25] = CEK; c[kr] = CEK; Y = ic["p"][..., 2] / olcek; sil = gm(ic["p"] / olcek, m, (1.1, 1.1, .8), 3) * 2.2 + (Y - taban) * .9 > .4; koy_(m & sil, c, .95)
    # --- dış: en yakın yüzey
    nv, vv = ndv(dis); m = dis["m"]; h, oy, tur = dis["v"][..., 0], dis["v"][..., 1], dis["v"][..., 2]; q = dis["p"] / olcek; Y = q[..., 2]; n = dis["n"]
    aki = np.stack([q[..., 0], q[..., 1], Y - sure * 1.6], -1); sw = gm(aki, m, (.55, .55, .45), 7) - .5; w = aki + np.stack([sw, -sw, sw * 0], -1) * 1.5; g = np.abs(gm(w, m, (1.35, 1.35, .24), 1) - .5) * 2; g2 = np.abs(gm(w, m, (2.9, 2.9, .55), 5) - .5) * 2
    serit = g < .13; serit2 = (g < .22) | (g2 < .07); isik = (n * nrm((-.35, -.55, .75))).sum(-1); karin = yumusak(1.6, .5, np.abs(q[..., 0])) * yumusak(7.4, 6.4, Y)
    MOR = np.array(lin((.03, .02, .10)), np.float32); DER = ANA * .26 + MOR * .5; DE2 = ANA * .10 + MOR * .6; ORT = ANA * .62; SIC = CEK
    C = np.empty(zemin.shape, np.float32); C[:] = DER; al = .84 - .22 * karin; ykb = (tur > .15) & (tur < .5)
    def sec(k, c, a):
        nonlocal al
        C[k] = c; al = np.where(k, a, al)
    be = tur < .5; et = be & (h <= .03); al_ = be & (h > .03)
    # gövde = yukarı akan sivri alev bantları. ortada seyrek ve ince (saydam), kenara doğru sık ve parlak. parlama / halka yok
    fz = gm(np.stack([q[..., 0], q[..., 1], Y * .10], -1), m, (.9, .9, 1), 31) * 4; ku = gm(np.stack([q[..., 0] + sw * .7, q[..., 1] - sw * .7, Y * .12 - sure * .08], -1), m, (3.3, 3.3, 1), 12); tt = Y * .20 - sure * .45 + fz; tt = tt - np.floor(tt)
    fz2 = gm(np.stack([q[..., 0], q[..., 1], Y * .1], -1), m, (1.7, 1.7, 1), 41) * 5; ku2 = gm(np.stack([q[..., 0] - sw * .5, q[..., 1] + sw * .5, Y * .16 - sure * .12], -1), m, (7.0, 7.0, 1), 17); t2 = Y * .34 - sure * .75 + fz2; t2 = t2 - np.floor(t2)
    ken_ = yumusak(.85, .30, nv); b1 = ku - (.38 + .46 * tt - .14 * ken_ + .5 * yumusak(.16, 0, tt)); b2 = ku2 - (.46 + .46 * t2 - .18 * ken_ + .5 * yumusak(.14, 0, t2))
    al = np.where(et, .56 + .13 * np.floor(ken_ * 2.99) + .06 * (isik < 0), al); sec(et & (isik < -.05), DE2, .86); sec(et & (oy > .03), DE2 * .6, .93)
    sec(et & (b1 > 0) & ~ykb, ORT, .80); sec(et & (b1 > .14) & ~ykb, ANA, .90); sec(et & (b2 > 0) & (nv < .88) & ~ykb, ANA, .92); sec(et & (b2 > .16) & (nv < .5) & ~ykb, ACI, .95)
    sec(ykb & et & (isik > .12), DER, .97); sec(ykb & et & (isik > .45), ORT, .97); sec(ykb & et & (oy > .03), DE2 * .55, 1)
    ke = nv + (ku2 - .5) * .22; sec(et & (ke < .36), ANA, .95); sec(et & (ke < .22), ACI, .97); sec(et & (ke < .12), KEN, 1)
    # alev: gövdeyle aynı dil. içi koyu ve saydam, kenarı parlak; kökte sıcak iç dil
    hh = h + .50 * (1 - nv) + (ku2 - .5) * .22   # bant sınırı kenarda aşağı sarkar: iç içe diller
    sec(al_, DER, .72); sec(al_ & (hh < .72), ORT, .80); sec(al_ & (hh < .42), ANA, .88); sec(al_ & (nv > .80 + .55 * h) & (h < .34), ACI, .92)
    sec(al_ & (nv < .5), ANA, .94); sec(al_ & (nv < .32), ACI, .96); sec(al_ & (nv < .17) & (h < .8), KEN, 1)
    zr = (tur > .5) & (tur < 1.5); sec(zr, DE2, .95); sec(zr & (isik > .2), DER, .95); sec(zr & (b1 > .05), ORT, .95); sec(zr & (nv < .34), ANA, .97); sec(zr & (nv < .2), KEN, 1)
    si = (tur > 1.5) & (tur < 2.5); sec(si, DE2, .97); sec(si & (h + (g - .4) * .16 > .27), DER, .97); sec(si & (h + (g - .4) * .22 > .60), ANA, .97); sec(si & (h > .74), ACI, 1); sec(si & (h > .84), CEK, 1); par = (tur > 2.5); sec(par, KEN, 1); sec(par & (nv > .5), CEK, 1.0)
    er = gm(np.stack([q[..., 0] + sw * .5, q[..., 1], Y * .13 - sure * .12], -1), m, (2.3, 2.3, 1), 9) < (Y - 2.5) / 2.9 + .12   # alt gövde dikey şeritlere ayrılıp biter
    m2 = m & (er | (taban < 0) | (tur > 1.5) | (h > .05)) & ((taban < 0) | (dis['p'][..., 2] > yuks(dis['p'][..., 0], dis['p'][..., 1]) - .15)); al = np.where(ykb, 1.0, al); yk = yumusak(3.2, .5, np.linalg.norm(q - np.array(KOR, np.float32), axis=-1)); al = np.where(et & ic['m'] & (nv > .3) & ~ykb, np.where(kr, .15, al * (1 - .2 * np.ceil(yk * 3))), al); koy_(m2, C, al, ic['m'])
    # --- koyu kontur: maske kenarı + derinlik sıçraması
    d = np.where(m2, np.linalg.norm(dis["p"] - kam, axis=-1), 1e4); e = np.zeros_like(m2)
    for dy, dx in ((0, kal), (kal, 0), (0, -kal), (-kal, 0), (kal - 1, kal - 1), (1 - kal, kal - 1), (kal - 1, 1 - kal), (1 - kal, 1 - kal)): e |= (kay(d, dy, dx) - d) > olcek * np.where(h > .03, .17, .3)
    koy_(e & m2 & (tur < 2.5), np.minimum(KOY * .55, .05), .96)
    for k, d_ in enumerate(goz):   # göz ve ağız koru: yalnız önünde yüzey yoksa
        dd = np.linalg.norm(d_["p"] - kam, axis=-1); g_ = d_["m"] & (dd < d + olcek * d_.get("pay", .05)); nv, _ = ndv(d_); nv = nv + (d_.get("ic", 0) > 0) * (gm(np.stack([d_["p"][..., 0], d_["p"][..., 1], d_["p"][..., 2] - sure * 5], -1) / olcek, d_["m"], (5, 5, 2.2), 4) - .5) * .5; koy_(genis(g_, kal + 1) & ~g_ & m2, KOY * .5, .9); koy_(g_, np.where((nv > d_.get("ic", .35))[..., None], CEK, KEN).astype(np.float32), 1.0)
    return out, m2
def kucult(a, k): h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3))
# ------------------------------------------------------------------ çevre
def doku(ad, renkler, fr=.35, bump=False):
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; g = nt.nodes.new("ShaderNodeNewGeometry"); z = nt.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = fr; z.inputs["Detail"].default_value = 5; nt.links.new(g.outputs["Position"], z.inputs["Vector"]); r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements; e[0].color = (*lin(renkler[0]), 1); e[1].position = .46; e[1].color = (*lin(renkler[1]), 1)
    for i, c in enumerate(renkler[2:]): q = e.new(.56 + .08 * i); q.color = (*lin(c), 1)
    nt.links.new(z.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"]); return m
def yuks(x, y):
    r = np.hypot(x, y); return 1.1 * np.sin(x * .045 + 1) * np.cos(y * .038) + .5 * np.sin(x * .11 + y * .07) + .12 * np.sin(x * .5) * np.sin(y * .43) + 34 * yumusak(130, 330, np.hypot(x, y - 40)) * (.55 + .45 * np.sin(np.arctan2(y, x) * 9 + 1.3) * np.sin(np.arctan2(y, x) * 4)) * (y > -60)
def getir(yol, ad):
    o0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=yol); yeni = [o for o in bpy.data.objects if o not in o0]; k = bpy.data.collections.new(ad)
    for o in yeni:
        for c in list(o.users_collection): c.objects.unlink(o)
        k.objects.link(o)
        if o.type == "MESH" and ("col" in o.name.lower() or not any(m for m in o.data.materials)): o.hide_render = True
    return k
def koy(k, yer, don=0, ol=1.0): e = bpy.data.objects.new(k.name + "_k", None); e.instance_type = "COLLECTION"; e.instance_collection = k; e.location = (yer[0], yer[1], float(yuks(np.float32(yer[0]), np.float32(yer[1]))) + (yer[2] if len(yer) > 2 else 0)); e.rotation_euler = (0, 0, math.radians(don)); e.scale = (ol,) * 3; bpy.context.scene.collection.objects.link(e); return e
def kisi(yer, don):
    """oyunun kendi insan modeli; kollar yana iner"""
    k = getir(os.path.join(AS, "vrm", "masc_vroid.glb"), "kisi"); ar = [o for o in k.objects if o.type == "ARMATURE"]
    for a in ar:
        for ad, d in (("J_Bip_L_UpperArm", -72), ("J_Bip_R_UpperArm", 72)):
            b = a.pose.bones.get(ad)
            if b: b.rotation_mode = "XYZ"; M = b.bone.matrix_local.to_3x3(); b.rotation_euler = (M.inverted() @ Matrix.Rotation(math.radians(d), 3, "Y") @ M).to_euler()
    m = bpy.data.materials.new("giysi"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin((.13, .15, .24)), 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    for o in k.objects:
        if o.type == "MESH" and any(w in o.name.lower() for w in ("ico", "sphere")): o.hide_render = True
        if o.type == "MESH" and o.name.startswith("Body"):
            for q in o.material_slots: q.material = m
    return koy(k, yer, don)
def cevre(gece, isiklar, renk, ev=None, agac=(), adam=None):
    sc = bpy.context.scene; n = 420; xs = np.linspace(-380, 380, n); ys = np.linspace(-110, 420, n); X, Y = np.meshgrid(xs, ys, indexing="ij"); P = np.stack([X, yuks(X, Y), -Y], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    t = blag("arazi", P, [F], None, {}, 1.0); t.data.materials.append(doku("cim", [(.30, .42, .19), (.37, .50, .22), (.45, .57, .27), (.50, .46, .30)], .09)); C = [t]
    # ot tutamları (ön plan)
    rg = np.random.default_rng(4); pts = []; fc = []
    for _ in range(9000):
        x, y = rg.uniform(-34, 34), rg.uniform(-92, -34); z = float(yuks(x, y)); a = rg.uniform(0, 6.28); h = rg.uniform(.25, .7); b = len(pts); dx, dy = math.cos(a) * .05, math.sin(a) * .05; pts += [(x - dx, z - .05, -y + dy), (x + dx, z - .05, -y - dy), (x + rg.uniform(-.15, .15), z + h, -y + rg.uniform(-.15, .15))]; fc.append((b, b + 1, b + 2))
    ot = blag("ot", np.array(pts, np.float32), [np.array(fc)], None, {}, 1.0); ot.data.materials.append(doku("otm", [(.27, .40, .15), (.36, .52, .20), (.47, .6, .26)], .4)); C.append(ot)
    if ev: k = getir(os.path.join(AS, "world_bl", "konoha2", ev[0] + ".glb"), "ev"); C += [koy(k, e_[0], e_[1]) for e_ in ev[1]]
    ka = getir(os.path.join(AS, "world_bl", "common", "tree_broadleaf_a.glb"), "agac_a"); kb = getir(os.path.join(AS, "world_bl", "common", "tree_pine.glb"), "agac_b"); C += [koy(ka if a[2] == 0 else kb, a[:2], a[3], a[4]) for a in agac]
    if adam: C.append(kisi(*adam))
    w = sc.world.node_tree; w.nodes.clear(); o = w.nodes.new("ShaderNodeOutputWorld"); b1 = w.nodes.new("ShaderNodeBackground"); b2 = w.nodes.new("ShaderNodeBackground"); mx = w.nodes.new("ShaderNodeMixShader"); lp = w.nodes.new("ShaderNodeLightPath"); w.links.new(lp.outputs[0], mx.inputs[0]); w.links.new(b1.outputs[0], mx.inputs[1]); w.links.new(b2.outputs[0], mx.inputs[2]); w.links.new(mx.outputs[0], o.inputs[0]); tc = w.nodes.new("ShaderNodeTexCoord"); sp = w.nodes.new("ShaderNodeSeparateXYZ"); w.links.new(tc.outputs["Generated"], sp.inputs[0]); r = w.nodes.new("ShaderNodeValToRGB"); w.links.new(sp.outputs[2], r.inputs[0]); w.links.new(r.outputs[0], b2.inputs[0]); e = r.color_ramp.elements
    if gece: b1.inputs[0].default_value = (.05, .08, .16, 1); b1.inputs[1].default_value = .55; e[0].color = (*lin((.20, .25, .38)), 1); e[1].color = (*lin((.05, .07, .15)), 1); e[1].position = .5
    else: b1.inputs[0].default_value = (.55, .72, .95, 1); b1.inputs[1].default_value = .75; e[0].color = (*lin((.86, .92, .95)), 1); e[1].color = (*lin((.36, .60, .86)), 1); e[1].position = .55
    s = bpy.data.lights.new("gunes", "SUN"); s.energy = .35 if gece else 3.2; s.color = (.65, .78, 1) if gece else (1, .95, .86); s.angle = .01; so = bpy.data.objects.new("gunes", s); so.rotation_euler = (math.radians(48), math.radians(-28), math.radians(25)); sc.collection.objects.link(so); C.append(so); L = []
    for (p, g) in isiklar: l = bpy.data.lights.new("ruh", "POINT"); l.energy = g * (.55 if gece else .28); l.color = lin(renk); l.shadow_soft_size = 1.5; lo = bpy.data.objects.new("ruh", l); lo.location = p; sc.collection.objects.link(lo); L.append(lo)
    sc.eevee.use_shadows = True; return C, L
def arka(gizli, C):
    sc = bpy.context.scene; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.film_transparent = False; sc.eevee.taa_render_samples = 24; sc.render.filter_size = 1.2
    for o in gizli: o.hide_render = True
    for o in C: o.hide_render = False
    p = os.path.join(YON, "_%d_a.exr" % os.getpid()); sc.render.filepath = p; bpy.ops.render.render(write_still=True); a = oku(p)[..., :3]; os.remove(p)
    for o in C: o.hide_render = True
    return a
