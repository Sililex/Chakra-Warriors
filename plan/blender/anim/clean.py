"""retarget.py çıktısını temizler (Blender): 1) basan ayak kilidi (temas anında ayak yerinde sabit, IK ile), 2) iki elli silahta
sol el sapa (sağ elin sap ekseninde HILT m gerisi, IK), 3) eller sapı kavrar (parmaklar kapalı), 4) silah sağ elin kemiğine bağlanır.
Sonra görsel anahtarlar pişirilir, video yeniden çıkar.
Kullanım: blender -b <_tmp/anim_bl/AD.blend> --python clean.py -- <ad_çıktı> [iki_el=1] [hilt=0.22]"""
import bpy, sys, os, math, time, subprocess
from mathutils import Vector, Matrix, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "_tmp", "anim_bl")
SHOT = os.path.join(ROOT, "Ekran görüntüleri", time.strftime("%Y-%m-%d"), "anim")
FPS = 60


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    return a[0], (len(a) <= 1 or a[1] == "1"), (float(a[2]) if len(a) > 2 else 0.22)


def wpos(rig, bn, tail=False):
    pb = rig.pose.bones[bn]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


def empty(name):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    return e


def main():
    out, two, HILT = args()
    sc = bpy.context.scene
    rig = bpy.data.objects["CW_Rig"]
    n = sc.frame_end
    kat = bpy.data.objects.get("katana_ph")
    # --- ölçüm: her karede ayak, diz, el, dirsek dünya konumları (orijinal hareket)
    rec = []
    for f in range(1, n + 1):
        sc.frame_set(f)
        r = {}
        for s in ("L", "R"):
            r["ank" + s] = wpos(rig, "J_Bip_%s_Foot" % s)
            r["toe" + s] = wpos(rig, "J_Bip_%s_ToeBase" % s)
            r["knee" + s] = wpos(rig, "J_Bip_%s_LowerLeg" % s)
            r["elb" + s] = wpos(rig, "J_Bip_%s_LowerArm" % s)
            r["hand" + s] = wpos(rig, "J_Bip_%s_Hand" % s)
        r["hipsQ"] = (rig.matrix_world @ rig.pose.bones["J_Bip_C_Hips"].matrix).to_quaternion()
        rec.append(r)
    # --- ayak teması: parmak ucu yere yakın + yatay hız düşük -> kilit
    toe0 = min(min(r["toeL"].z, r["toeR"].z) for r in rec)
    for s in ("L", "R"):
        con = []
        for i, r in enumerate(rec):
            j = min(i + 1, n - 1); k = max(i - 1, 0)
            v = (rec[j]["ank" + s] - rec[k]["ank" + s]); v.z = 0
            sp = v.length / ((j - k) / FPS)
            con.append(r["toe" + s].z < toe0 + 0.05 and sp < 0.45)
        # kısa delikleri kapat, çok kısa temasları at
        i = 0
        spans = []
        while i < n:
            if con[i]:
                j = i
                while j < n and con[j]:
                    j += 1
                if j - i >= 4:
                    spans.append((i, j))
                i = j
            else:
                i += 1
        tgt = empty("foot_ik_" + s); pole = empty("knee_pole_" + s)
        for i, r in enumerate(rec):
            p = r["ank" + s].copy()
            for (a, b) in spans:
                if a <= i < b:
                    lock = sum((rec[q]["ank" + s] for q in range(a, b)), Vector()) / (b - a)
                    # temasın başında / sonunda 3 karede yumuşak geçiş
                    w = min(1.0, (i - a + 1) / 3.0, (b - i) / 3.0)
                    p = p.lerp(Vector((lock.x, lock.y, p.z)), w)
            tgt.location = p; tgt.keyframe_insert("location", frame=i + 1)
            kp = r["knee" + s] + (r["knee" + s] - (r["ank" + s] + (rec[i]["hipsQ"] @ Vector((0, 0, 0))))) * 0.0
            fw = r["hipsQ"] @ Vector((0, 0, 1))
            pole.location = r["knee" + s] + fw * 0.6; pole.keyframe_insert("location", frame=i + 1)
        c = rig.pose.bones["J_Bip_%s_LowerLeg" % s].constraints.new('IK')
        c.target = tgt; c.pole_target = pole; c.chain_count = 2; c.pole_angle = math.radians(-90)
        print("FOOT", s, "temas", len(spans), "kare", sum(b - a for a, b in spans))
    # --- iki el: sol el sapa
    if two:
        tl = empty("hand_ik_L"); pl = empty("elbow_pole_L")
        for i, r in enumerate(rec):
            ax = (r["handR"] - r["handL"])
            if ax.length < 0.02:
                ax = Vector((0, 1, 0))
            ax.normalize()
            tl.location = r["handR"] - ax * HILT; tl.keyframe_insert("location", frame=i + 1)
            pl.location = r["elbL"] + (r["elbL"] - r["handL"]).normalized() * 0.3 + Vector((0, 0, -0.2)); pl.keyframe_insert("location", frame=i + 1)
        c = rig.pose.bones["J_Bip_L_LowerArm"].constraints.new('IK')
        c.target = tl; c.pole_target = pl; c.chain_count = 2; c.pole_angle = math.radians(-90)
    # --- kavrama: parmaklar kapalı (yumruk), başparmak sarar
    for s in ("L", "R"):
        for fn in ("Index", "Middle", "Ring", "Little"):
            for k, ang in ((1, 70), (2, 85), (3, 60)):
                pb = rig.pose.bones["J_Bip_%s_%s%d" % (s, fn, k)]
                pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (0, 0, math.radians(-ang if s == "R" else ang))
                pb.keyframe_insert("rotation_euler", frame=1)
        for k, (ax, ay) in ((1, (20, 25)), (2, (0, 35)), (3, (0, 30))):
            pb = rig.pose.bones["J_Bip_%s_Thumb%d" % (s, k)]
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(ax), math.radians(-ay if s == "R" else ay), 0)
            pb.keyframe_insert("rotation_euler", frame=1)
    # --- pişir (görsel anahtar), kısıtları kaldır
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.nla.bake(frame_start=1, frame_end=n, only_selected=True, visual_keying=True, clear_constraints=True, bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in list(bpy.data.objects):
        if o.type == 'EMPTY':
            bpy.data.objects.remove(o, do_unlink=True)
    # --- silahı yeniden yerleştir (sap sol elden sağ ele)
    if kat:
        for f in range(1, n + 1):
            sc.frame_set(f)
            L = wpos(rig, "J_Bip_L_Hand"); R = wpos(rig, "J_Bip_R_Hand")
            d = R - L
            if d.length < 0.03:
                d = Vector((0, 1, 0))
            d.normalize()
            kat.location = L - d * 0.06
            kat.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
            kat.keyframe_insert("location", frame=f); kat.keyframe_insert("rotation_quaternion", frame=f)
    # --- ölçüm: kilitli ayak kayması
    slide = {"L": 0.0, "R": 0.0}
    prev = None
    for f in range(1, n + 1):
        sc.frame_set(f)
        cur = {s: wpos(rig, "J_Bip_%s_ToeBase" % s) for s in ("L", "R")}
        if prev:
            for s in ("L", "R"):
                if cur[s].z < toe0 + 0.04 and prev[s].z < toe0 + 0.04:
                    d = cur[s] - prev[s]; d.z = 0
                    slide[s] += d.length
        prev = cur
    print("SLIDE yerdeyken toplam kayma m", {k: round(v, 3) for k, v in slide.items()})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, out + ".blend"))
    import retarget as RT
    RT.OUT = OUT; RT.SHOT = SHOT
    RT._render(rig, out, n)


main()
