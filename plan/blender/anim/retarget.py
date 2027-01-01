"""Hareket kaydını (BVH) oyunun iskeletine (masc_vroid.glb, VRM kemikleri) Blender'da aktarır, 60 fps anahtarlar,
yan + ön video çıkarır. Kayıt ham hâliyle oyuna girmez: bu betiğin çıktısı Blender eylemi (action) olur, sonra düzenlenir.
Kullanım: blender -b --python retarget.py -- <bvh> <bas_sn> <bit_sn> <ad> [mirror=0] [katana=1]
Çıktı: _tmp/anim_bl/<ad>.blend, Ekran görüntüleri/<gün>/anim/<ad>.mp4"""
import bpy, sys, os, math, time, subprocess
from mathutils import Matrix, Quaternion, Vector

ROOT = r"D:\Naruto 3D Game"
RIG = os.path.join(ROOT, "godot", "assets", "vrm", "masc_vroid.glb")
OUT = os.path.join(ROOT, "_tmp", "anim_bl")
SHOT = os.path.join(ROOT, "Ekran görüntüleri", time.strftime("%Y-%m-%d"), "anim")
FPS = 60

MAP = {   # hedef kemik -> kaynak kemik (Chest = Spine ile Spine1 arası)
    "J_Bip_C_Hips": "Hips", "J_Bip_C_Spine": "Spine", "J_Bip_C_Chest": ("Spine", "Spine1"), "J_Bip_C_UpperChest": "Spine1",
    "J_Bip_C_Neck": "Neck", "J_Bip_C_Head": "Head",
    "J_Bip_L_Shoulder": "LeftShoulder", "J_Bip_L_UpperArm": "LeftArm", "J_Bip_L_LowerArm": "LeftForeArm", "J_Bip_L_Hand": "LeftHand",
    "J_Bip_R_Shoulder": "RightShoulder", "J_Bip_R_UpperArm": "RightArm", "J_Bip_R_LowerArm": "RightForeArm", "J_Bip_R_Hand": "RightHand",
    "J_Bip_L_UpperLeg": "LeftUpLeg", "J_Bip_L_LowerLeg": "LeftLeg", "J_Bip_L_Foot": "LeftFoot", "J_Bip_L_ToeBase": "LeftToeBase",
    "J_Bip_R_UpperLeg": "RightUpLeg", "J_Bip_R_LowerLeg": "RightLeg", "J_Bip_R_Foot": "RightFoot", "J_Bip_R_ToeBase": "RightToeBase",
}


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    return a[0], float(a[1]), float(a[2]), a[3], (len(a) > 4 and a[4] == "1"), (len(a) <= 5 or a[5] == "1")


def bvh_leg_len(path):
    """BVH'de kalça->bilek uzunluğu (OFFSET'lerden)"""
    ln = open(path).read().split("\n")
    tot = 0.0; inside = False; cnt = 0
    for i, l in enumerate(ln):
        if "JOINT LeftLeg" in l or "JOINT LeftFoot" in l:
            o = ln[i + 2].split()
            tot += Vector((float(o[1]), float(o[2]), float(o[3]))).length
    return tot


def main():
    bvh, t0, t1, name, mirror, katana = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=RIG)
    tgt = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    tgt.name = "CW_Rig"
    tb = tgt.data.bones
    leg_t = (tb["J_Bip_L_UpperLeg"].head_local - tb["J_Bip_L_Foot"].head_local).length
    scale = leg_t / bvh_leg_len(bvh)
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=bvh, global_scale=scale, frame_start=1, use_fps_scale=True, update_scene_fps=False,
                            update_scene_duration=True, rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
    src = [o for o in bpy.data.objects if o not in before][0]
    sb = src.data.bones
    # yön: hedefte sol bacak -X'te; kaynakta değilse Z etrafında 180 çevir
    sc.frame_set(1)
    if (src.matrix_world @ sb["LeftUpLeg"].head_local).x > 0:
        src.rotation_euler.z += math.pi
    bpy.context.view_layer.update()
    if mirror:
        src.scale.x = -1.0   # ayna (sol-sağ yer değiştirir; aşağıda kemik adları da değiştirilir)
        bpy.context.view_layer.update()
    mp = dict(MAP)
    if mirror:
        sw = lambda s: s.replace("Left", "#").replace("Right", "Left").replace("#", "Right")
        mp = {k: (tuple(sw(x) for x in v) if isinstance(v, tuple) else sw(v)) for k, v in MAP.items()}

    Rw_t = tgt.matrix_world.to_quaternion()
    rest_t = {b.name: b.matrix_local.copy() for b in tb}
    rest_ws = {b.name: (src.matrix_world @ b.matrix_local).to_quaternion() for b in sb}
    rest_wt = {b.name: Rw_t @ rest_t[b.name].to_quaternion() for b in tb}
    hips_rest_src = src.matrix_world @ sb["Hips"].head_local
    order = [b for b in tb]   # data.bones zaten ebeveyn önce sırada
    f0 = 1 + int(round(t0 * FPS)); f1 = 1 + int(round(t1 * FPS))

    def src_delta(nm):
        pb = src.pose.bones[nm]
        w = (src.matrix_world @ pb.matrix).to_quaternion()
        return w @ rest_ws[nm].inverted()

    # önce tüm karelerin kalça konumu -> yer yüksekliği düzeltmesi
    frames = list(range(f0, f1 + 1))
    data = []
    for f in frames:
        sc.frame_set(f)
        rec = {}
        for tn, sn in mp.items():
            if isinstance(sn, tuple):
                rec[tn] = src_delta(sn[0]).slerp(src_delta(sn[1]), 0.5)
            else:
                rec[tn] = src_delta(sn)
        hp = src.matrix_world @ src.pose.bones["Hips"].head
        toes = [(src.matrix_world @ src.pose.bones[n].head).z for n in (mp["J_Bip_L_ToeBase"], mp["J_Bip_R_ToeBase"])]
        rec["_hips"] = hp - hips_rest_src
        rec["_toe"] = min(toes)
        data.append(rec)
    # zemin: kayıttaki en alçak parmak ucu yüksekliği zemin kabul edilir
    toe_rest = min((src.matrix_world @ sb[mp[n]].head_local).z for n in ("J_Bip_L_ToeBase", "J_Bip_R_ToeBase"))
    floor = sorted(r["_toe"] for r in data)[max(0, len(data) // 50)] - toe_rest
    # başlangıç yatay konumu sıfırla (kök hareketi ayrı tutulur ama video ortada kalsın)
    x0 = data[0]["_hips"].x; y0 = data[0]["_hips"].y

    act = bpy.data.actions.new(name)
    tgt.animation_data_create(); tgt.animation_data.action = act
    for pb in tgt.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    for i, f in enumerate(frames):
        rec = data[i]
        pose = {}
        for b in order:
            par = b.parent
            pa = pose[par.name] if par else Matrix.Identity(4)
            pr = rest_t[par.name] if par else Matrix.Identity(4)
            base = pa @ pr.inverted() @ rest_t[b.name]
            if b.name in rec:
                A = Rw_t.inverted() @ (rec[b.name] @ rest_wt[b.name])
                M = A.to_matrix().to_4x4()
                if b.name == "J_Bip_C_Hips":
                    d = rec["_hips"]
                    pos = rest_t[b.name].translation + Vector((d.x - x0, d.y - y0, d.z - floor))
                    M.translation = pos
                else:
                    M.translation = base.translation
                basis = base.inverted() @ M
            else:
                basis = Matrix.Identity(4)
            pose[b.name] = base @ basis
            if b.name in rec:
                pb = tgt.pose.bones[b.name]
                loc, rot, _ = basis.decompose()
                pb.rotation_quaternion = rot
                pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                if b.name == "J_Bip_C_Hips":
                    pb.location = loc
                    pb.keyframe_insert("location", frame=i + 1)
    n = len(frames)
    if os.environ.get("SURVEY"):
        rh = []
        for f in range(1, n + 1, 6):
            sc.frame_set(f)
            rh.append(tgt.matrix_world @ tgt.pose.bones["J_Bip_R_Hand"].head)
        for k in range(0, len(rh) - 5, 5):
            sp = sum((rh[j + 1] - rh[j]).length for j in range(k, k + 5)) / 0.5
            print("SURVEY %.1f s el hizi %.2f m/s el yuk %.2f" % (t0 + k * 0.1, sp, rh[k].z))
        return
    bpy.data.objects.remove(src, do_unlink=True)
    sc.frame_start = 1; sc.frame_end = n
    os.makedirs(OUT, exist_ok=True); os.makedirs(SHOT, exist_ok=True)
    if katana:
        _katana(tgt, n)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))
    _render(tgt, name, n)


def _katana(tgt, n):
    """yer tutucu kılıç (gerçek model ajan tarafından üretiliyor): sap sol elden sağ ele, ağız sağ elin 0.75 m ötesine"""
    import bmesh
    me = bpy.data.meshes.new("katana_ph")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.012, 1.0, 0.03), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0.5, 0), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("katana_ph", me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("steel"); m.diffuse_color = (0.8, 0.82, 0.85, 1); me.materials.append(m)
    o.rotation_mode = 'QUATERNION'
    sc = bpy.context.scene
    for f in range(1, n + 1):
        sc.frame_set(f)
        L = tgt.matrix_world @ tgt.pose.bones["J_Bip_L_Hand"].head
        R = tgt.matrix_world @ tgt.pose.bones["J_Bip_R_Hand"].head
        d = (R - L)
        if d.length < 0.05:
            d = (tgt.matrix_world.to_3x3() @ Vector((0, 1, 0)))
        d.normalize()
        o.location = L - d * 0.05
        o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
        o.scale = (1, 1.0, 1)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)


def _render(tgt, name, n):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = True
    sc.render.resolution_x = 640; sc.render.resolution_y = 720
    # zemin ızgarası (ayak kayması görünsün)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=20, size=8)
    g = bpy.context.active_object
    gm = bpy.data.materials.new("grid"); gm.diffuse_color = (0.55, 0.6, 0.5, 1); g.data.materials.append(gm)
    bpy.ops.object.modifier_add(type='WIREFRAME'); g.modifiers[-1].thickness = 0.01
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.002))
    p = bpy.context.active_object; pm = bpy.data.materials.new("floor"); pm.diffuse_color = (0.85, 0.85, 0.8, 1); p.data.materials.append(pm)
    cam_d = bpy.data.cameras.new("c"); cam_d.lens = 35
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    hips = tgt.pose.bones["J_Bip_C_Hips"]
    tmp = os.path.join(OUT, name + "_frames")
    os.makedirs(tmp, exist_ok=True)
    for f in range(1, n + 1):
        sc.frame_set(f)
        hp = tgt.matrix_world @ hips.head
        fw = (tgt.matrix_world.to_3x3() @ hips.matrix.to_3x3() @ Vector((0, 0, 1)))   # kalça kemiğinin ileri yönü (VRM: kemik +Z = ileri)
        fa = (math.atan2(fw.y, fw.x) if abs(fw.x) + abs(fw.y) > 0.2 else math.pi * 0.5) + math.pi
        for vi, (az, dist) in enumerate([(-90.0, 4.2), (25.0, 4.2)]):   # yan (sağdan) + önden 3/4
            a = fa + math.radians(az)
            cam.location = (hp.x + math.cos(a) * dist, hp.y + math.sin(a) * dist, 1.25)
            cam.rotation_euler = (Vector((hp.x, hp.y, 0.95)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(tmp, "v%d_%05d.png" % (vi, f))
            bpy.ops.render.render(write_still=True)
    mp4 = os.path.join(SHOT, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "v0_%05d.png"),
                    "-framerate", str(FPS), "-i", os.path.join(tmp, "v1_%05d.png"),
                    "-filter_complex", "[0]pad=1280:720[a];[a][1]overlay=640:0", "-pix_fmt", "yuv420p", mp4])
    print("ANIM_OK", name, n, mp4)


if __name__ == "__main__":
    main()
