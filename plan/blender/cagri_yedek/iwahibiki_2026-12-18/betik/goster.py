"""Denetim goruntuleri: CIKAN GLB geri alinip render edilir (blend degil).
blender -b --python goster.py -- <ad> views|clips|fx [hareket,hareket]     sonra:  python goster.py <ad> sayfa [views|clips|fx]"""
import sys, os, json, math, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "Ekran görüntüleri", "2026-12-18", "cagri")
try:
    import bpy
    from mathutils import Vector, Quaternion
    BP = True
except ImportError:
    BP = False

NF = 7


def frames_for(d):
    n = d["frames"]; r = d.get("release_frame")
    if d["loop"]:
        return [round(n * i / NF) for i in range(NF)]
    if r is None:
        return [round(n * i / (NF - 1)) for i in range(NF)]
    a = [0, round(r * 0.4), round(r * 0.78), r, min(n, r + max(3, round((n - r) * 0.22))), round(r + (n - r) * 0.6), n]
    return a


def setup(res):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.50, 0.66, 1)
    sd = bpy.data.lights.new("_sun", 'SUN'); sd.energy = 3.2; sd.angle = 0.02; so = bpy.data.objects.new("_sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(48), math.radians(8), math.radians(152))
    g = bpy.data.materials.new("_ground"); g.use_nodes = True; nt = g.node_tree; b = nt.nodes["Principled BSDF"]
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 100; ck.inputs[1].default_value = (0.17, 0.20, 0.10, 1); ck.inputs[2].default_value = (0.20, 0.235, 0.12, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1)
    nt.links.new(tc.outputs["UV"], ck.inputs[0]); nt.links.new(ck.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(g); bpy.context.object.name = "_zemin"
    cd = bpy.data.cameras.new("_cam"); cd.clip_end = 2000; co = bpy.data.objects.new("_cam", cd); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
    return sc, co


def toon():
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith("_") or "toon" in m:
            continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if b is None:
            continue
        m["toon"] = 1
        al = b.inputs["Alpha"].is_linked
        em = b.inputs["Emission Color"].is_linked
        if al:
            m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.show_transparent_back = True
        else:
            m.use_backface_culling = True
        if em or al:
            continue
        L = nt.links; src = b.inputs["Base Color"].links[0].from_socket
        df = nt.nodes.new("ShaderNodeBsdfDiffuse"); s2 = nt.nodes.new("ShaderNodeShaderToRGB"); L.new(df.outputs[0], s2.inputs[0])
        rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = 'LINEAR'; e = rp.color_ramp.elements
        e[0].position = 0.30; e[0].color = (0.36, 0.36, 0.50, 1); e[1].position = 0.34; e[1].color = (0.66, 0.66, 0.74, 1)
        for p, c in ((0.62, (0.66, 0.66, 0.74, 1)), (0.66, (1, 1, 1, 1))):
            x = e.new(p); x.color = c
        L.new(s2.outputs[0], rp.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L.new(src, mx.inputs[6]); L.new(rp.outputs[0], mx.inputs[7]); E = nt.nodes.new("ShaderNodeEmission"); L.new(mx.outputs[2], E.inputs[0])
        L.new(E.outputs[0], out.inputs[0])


def shoot(sc, co, path, loc, tgt, lens=35):
    co.location = Vector(loc); co.rotation_euler = (Vector(tgt) - co.location).to_track_quat('-Z', 'Y').to_euler(); co.data.lens = lens
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def load(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    d = os.path.join(ROOT, ad); bpy.ops.import_scene.gltf(filepath=os.path.join(d, ad + ".glb"), bone_heuristic='BLENDER')
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); info = json.load(open(os.path.join(d, "bilgi.json"), encoding="utf8"))
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    return d, arm, info


def act_of(nm):
    c = [a for a in bpy.data.actions if a.name == nm or a.name.startswith(nm + "_") or a.name.split(".")[0] == nm]
    c.sort(key=lambda a: len(a.name)); return c[0]


def setact(arm, nm):
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    arm.animation_data.action = act_of(nm)


def main(ad, what, only):
    d, arm, info = load(ad); R = os.path.join(d, "render"); os.makedirs(R, exist_ok=True)
    H = info["kamera_boy"]; L = info.get("kamera_boyu", H); C = Vector(info.get("kamera_merkez", (0, 0, H * 0.45))); D = max(H, L) * 2.0
    if what == "views":
        sc, co = setup((960, 720)); toon(); setact(arm, "idle"); sc.frame_set(0); bpy.context.view_layer.update()
        P = lambda n: os.path.join(R, "v_" + n + ".jpg")
        for n, a, el in (("1_on", 0, 8), ("2_on_sag", 38, 12), ("3_sag", 90, 8), ("4_arka_sag", 140, 20), ("5_arka", 180, 14), ("6_sol", -90, 14), ("7_on_sol_alt", -30, 2), ("8_ust", 25, 62)):
            a = math.radians(a); e = math.radians(el)
            q = C + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * D; q.z = max(q.z, 0.6); shoot(sc, co, P(n), q, C)
        b = arm.pose.bones["head"]; hc = arm.matrix_world @ ((b.head + b.tail) * 0.5) if "yuz_merkez" not in info else Vector(info["yuz_merkez"]); hr = info.get("yuz_uzaklik", H)
        for n, a, el in (("9_yuz_on", 0, 4), ("9_yuz_34", 35, 10), ("9_yuz_yan", 88, 4)):
            a = math.radians(a); e = math.radians(el); shoot(sc, co, P(n), hc + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * hr, hc, 50)
        if "roar" in info["klipler"]:
            setact(arm, "roar"); sc.frame_set(info["klipler"]["roar"].get("release_frame", 15)); shoot(sc, co, P("9_yuz_kukreme"), C + Vector((D * 0.45, D * 0.8, D * 0.12)), C)
    elif what == "clips":
        sc, co = setup((400, 300)); toon()
        for nm, k in info["klipler"].items():
            if only and nm not in only:
                continue
            setact(arm, nm); ang = math.radians(90 if nm in ("walk", "run") else 48)
            for f in frames_for(k):
                sc.frame_set(f); shoot(sc, co, os.path.join(R, "c_%s_%03d.jpg" % (nm, f)), C + Vector((math.sin(ang), math.cos(ang), 0.22)) * D * 1.05, C)
    elif what == "fx":
        sc, co = setup((480, 360))
        for nm, x in info.get("efektler", {}).items():
            if only and nm not in only:
                continue
            act = x["hareket"]; setact(arm, act); st = x["baslangic_kare"]; new = set(bpy.data.objects); na = set(bpy.data.actions)
            bpy.ops.import_scene.gltf(filepath=os.path.join(d, x["glb"])); obs = [o for o in bpy.data.objects if o not in new]
            toon(); sc.frame_set(st); bpy.context.view_layer.update()
            an = x["baglanti"]; pos = Vector((0, 0, 0))
            if an in arm.pose.bones and an != "root":
                pos = arm.matrix_world @ arm.pose.bones[an].head
            elif an == "hedef":
                pos = Vector((0, x.get("goster_uzaklik", 20), 0))
            for o in obs:
                if o.parent is None:
                    o.location = pos
                for ad_ in (o, o.data.shape_keys if o.type == 'MESH' else None):
                    if ad_ is None or ad_.animation_data is None:
                        continue
                    a = ad_.animation_data.action or (ad_.animation_data.nla_tracks[0].strips[0].action if ad_.animation_data.nla_tracks else None)
                    for t in list(ad_.animation_data.nla_tracks):
                        ad_.animation_data.nla_tracks.remove(t)
                    ad_.animation_data.action = None
                    if a:
                        s = ad_.animation_data.nla_tracks.new().strips.new("s", st, a); s.extrapolation = 'HOLD'
            n = x["kare"]; fr = [st + round(n * q) for q in (0.08, 0.22, 0.36, 0.5, 0.66, 0.84)]
            cv = x.get("kamera", (1.0, 1.0, 0.35, 1.5)); ct = C + Vector(x.get("kamera_kay", (0, 0, 0))); cl = info["klipler"][act]["frames"]
            for i, f in enumerate(fr):
                sc.frame_set(f); shoot(sc, co, os.path.join(R, "f_%s_%d.jpg" % (nm, i)), ct + Vector(cv[:3]).normalized() * D * cv[3], ct)
            for o in obs:
                bpy.data.objects.remove(o)
    print("GOSTER_OK")


def sayfa(ad, what):
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True); d = os.path.join(ROOT, ad); R = os.path.join(d, "render"); info = json.load(open(os.path.join(d, "bilgi.json"), encoding="utf8"))

    def grid(files, cols, w, h, out):
        rows = (len(files) + cols - 1) // cols; S = Image.new("RGB", (cols * w, rows * h), (20, 20, 20)); D = ImageDraw.Draw(S)
        for i, (p, lab) in enumerate(files):
            if os.path.exists(p):
                S.paste(Image.open(p).resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
            D.text((i % cols * w + 5, i // cols * h + 3), lab, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        S.save(out, quality=90); print(out, S.size)
    if what in (None, "views"):
        f = sorted(glob.glob(os.path.join(R, "v_*.jpg"))); grid([(p, os.path.basename(p)[2:-4]) for p in f], 4, 640, 480, os.path.join(SHOTS, ad + "_acilar.jpg"))
    if what in (None, "clips"):
        ks = list(info["klipler"].items())
        for pg in range(0, len(ks), 8):
            fl = []
            for nm, k in ks[pg:pg + 8]:
                fl += [(os.path.join(R, "c_%s_%03d.jpg" % (nm, f)), "%s  %d/%d%s" % (nm, f, k["frames"], "  ETKI" if f == k.get("release_frame") else "")) for f in frames_for(k)]
            grid(fl, NF, 280, 210, os.path.join(SHOTS, "%s_hareket_%d.jpg" % (ad, pg // 8 + 1)))
    if what in (None, "fx"):
        fl = []
        for nm, x in info.get("efektler", {}).items():
            fl += [(os.path.join(R, "f_%s_%d.jpg" % (nm, i)), "%s  efekt %d/%d" % (nm, round(x["kare"] * q), x["kare"])) for i, q in enumerate((0.08, 0.22, 0.36, 0.5, 0.66, 0.84))]
        if fl:
            grid(fl, 6, 400, 300, os.path.join(SHOTS, ad + "_efekt.jpg"))


if __name__ == "__main__":
    if BP:
        a = sys.argv[sys.argv.index("--") + 1:]; main(a[0], a[1], a[2].split(",") if len(a) > 2 else None)
    else:
        sayfa(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
