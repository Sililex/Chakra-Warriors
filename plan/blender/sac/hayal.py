"""Kullanıcının tarif ettiği özgün saç (2027-01-01): koyu lacivert, asimetrik vahşi tepe, sağ kaştan çapraz üç katman perçem, dört katman arka,
sol kulak arkasında iki koyu metal halkalı ince örgü. ÖNİZLEME: oyun verisine yazmaz, onaydan sonra sac.py'ye taşınır.
  blender.exe -b -t 4 --python plan/blender/sac/hayal.py"""
import bpy, math, json, sys
K = "D:/Naruto 3D Game/"
kod = open(K + "plan/blender/sac/sac.py", encoding="utf8").read()
exec(kod[:kod.index("PARCA = {")])
exec(kod[kod.index("def cr(p):"):kod.index('if "resim"')])
O, A, (B, uc, yon) = on_hayal(), arka_hayal(), orgu_hayal()
json.dump({"Front/933": O.t, "Back/933": A.t, "Orgu/933": B.t, "halka": [list(uc), list(yon)]}, open(K + "_tmp/hayal_sac.json", "w"))
print("HAYAL tutam", len(O.t), len(A.t), len(B.t))

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.62, .66, .72, 1)
lp = w.node_tree.nodes.new("ShaderNodeLightPath"); w.node_tree.links.new(lp.outputs["Is Camera Ray"], bg.inputs[1])


def cel(renkler, esik=(.18, .55)):
    """üç ton: gölge / ana / ışık"""
    m = bpy.data.materials.new("cel"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear()
    d = n.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); sr = n.new("ShaderNodeShaderToRGB"); r = n.new("ShaderNodeValToRGB"); e = n.new("ShaderNodeEmission"); o = n.new("ShaderNodeOutputMaterial")
    r.color_ramp.interpolation = "CONSTANT"; el = r.color_ramp.elements
    el[0].position = 0; el[0].color = (*renkler[0], 1); el[1].position = esik[0]; el[1].color = (*renkler[1], 1); u = el.new(esik[1]); u.color = (*renkler[2], 1)
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "golge"; mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    l.new(d.outputs[0], sr.inputs[0]); l.new(sr.outputs[0], mu.inputs[0]); l.new(at.outputs["Fac"], mu.inputs[1]); l.new(mu.outputs[0], r.inputs[0]); l.new(r.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); return m


ms = cel(((.0035, .0045, .013), (.011, .015, .042), (.046, .040, .105)), (.20, .60)); mt = cel(((.55, .33, .25), (.86, .60, .46), (.95, .72, .58))); mg = cel(((.02, .02, .03),) * 3); mb = cel(((.10, .12, .17), (.17, .20, .28), (.24, .28, .38))); mm = cel(((.02, .02, .025), (.07, .07, .085), (.42, .42, .48)), (.3, .8))
R_ = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
Y = json.load(open(K + "_tmp/sakal_yuz.json"))


def elips(c, r, n=32):
    vs = [V(c) + V((r[0] * math.sin(t) * math.cos(f), r[1] * math.cos(t), r[2] * math.sin(t) * math.sin(f))) for t in (math.pi * i / 20 for i in range(21)) for f in (math.tau * j / n for j in range(n))]
    return vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(20) for j in range(n)]


SIRA = []                                              # köşe -> (tutam no, kökten uca 0..1)


def sac_ag(tt):
    vs, fs = [], []; SIRA.clear()
    for no, t in enumerate(tt):
        c = cr([V(a) for a in t["p"]]); r = cr([V(a) for a in t["r"]]); n = len(c); b0 = len(vs); g = t["g"]
        for k in range(n):
            tg = (c[min(k + 1, n - 1)] - c[max(k - 1, 0)]).normalized(); rad = (r[k] - tg * r[k].dot(tg)).normalized(); sd = tg.cross(rad)
            x = k / (n - 1) * (len(g) - 1); i = min(len(g) - 2, int(x)); ww = t["w"] * .6 * (g[i] + (g[i + 1] - g[i]) * (x - i)); h = ww * max(.55, t["h"] * 1.7)
            SIRA.extend([(no, k / (n - 1))] * 5)
            vs += [c[k] - sd * ww, c[k] - sd * ww * .5 + rad * h * .8, c[k] + rad * h, c[k] + sd * ww * .5 + rad * h * .8, c[k] + sd * ww]
        for k in range(n - 1):
            for e in range(4): fs.append((b0 + 5 * k + e, b0 + 5 * k + 5 + e, b0 + 5 * k + 6 + e, b0 + 5 * k + 1 + e))
    return vs, fs


def halka(c, y, r=.0105, k=.0032):
    a = y.cross(V((0, 0, 1))).normalized(); b = y.cross(a); vs = []
    for i in range(20):
        t = i / 20 * math.tau; d = a * math.cos(t) + b * math.sin(t)
        for j in range(8): f = j / 8 * math.tau; vs.append(c + d * (r + k * math.cos(f)) + y * k * 1.5 * math.sin(f))
    return vs, [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) % 20 * 8 + (j + 1) % 8, (i + 1) % 20 * 8 + j) for i in range(20) for j in range(8)]


kaydir = V((0, .2263 - .0233, 0))
parca = [([V(v) - kaydir for v in y["v"]], [tuple(y["i"][k:k + 3]) for k in range(0, len(y["i"]), 3)], mt if "SKIN" in y["mat"] else mg) for y in Y]
parca += [(*elips((0, -.112, .004), (.098, .108, .104)), mt), (*elips((0, -.29, -.012), (.045, .09, .045)), mt), (*elips((0, -.60, -.02), (.19, .27, .085)), mb)]
mw, mi = cel(((.8, .8, .82),) * 3), cel(((.03, .03, .05),) * 3)
for x in (-1, 1): parca += [(*elips((x * .038, -.150, .0885), (.019, .0095, .006)), mw), (*elips((x * .037, -.150, .0925), (.0085, .0092, .004)), mi), (*elips((x * .039, -.1395, .092), (.021, .0018, .005)), mi)]
parca += [(*sac_ag(O.t + A.t + B.t), ms), (*halka(uc - yon * .002, yon), mm), (*halka(uc - yon * .016, yon), mm)]
for j, don in enumerate((0, math.radians(-75), math.radians(75), math.pi)):
    for vs, fs, m in parca:
        me = bpy.data.meshes.new("m"); me.from_pydata([R_ @ V(v) for v in vs], [], fs); me.materials.append(m)
        for f in me.polygons: f.use_smooth = True
        ga = me.attributes.new("golge", "FLOAT", "POINT")
        for i in range(len(vs)): ga.data[i].value = ((.10, .62, 1, .74, .10)[i % 5] * (.78 + .22 * math.sin(SIRA[i][0] * 2.4)) * (1.08 - .25 * SIRA[i][1])) if m is ms else 1
        o = bpy.data.objects.new("o", me); sc.collection.objects.link(o); o.location = (j * .62, 0, 0); o.rotation_euler = (0, 0, don)
g = bpy.data.lights.new("g", "SUN"); g.energy = 3.0; go = bpy.data.objects.new("g", g); sc.collection.objects.link(go); go.rotation_euler = (math.radians(24), math.radians(-22), 0)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.55; cam.location = (.93, -4, -.235); cam.rotation_euler = (math.pi / 2, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = 3200, 1060
sc.render.filepath = K + "_tmp/hayal_sac.png"; bpy.ops.render.render(write_still=True)
