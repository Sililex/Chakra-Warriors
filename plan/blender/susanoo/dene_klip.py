"""dene_klip.py <silah> [serit|video|yakin]: kare şeridi (yan + ön), kısa video, sayılar, glb"""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(__file__))
from anim import *; import importlib
a = sys.argv[sys.argv.index("--") + 1:]; ad = a[0]; mod = a[1].split(",") if len(a) > 1 else ["serit"]; only = a[2].split(",") if len(a) > 2 else None
import klipler; Ks, sil, sol = klipler.set_(ad); R = os.path.join(OUT, "render"); os.makedirs(R, exist_ok=True)
sc = scene(); set_palette((.2, .44, .7), (.98, .74, .28)); arm = armature_silah()
from zirh2 import zirh
ob = [q.obj(arm=arm) for q in (govde(), alt(), *zirh(klipler.ZR.get(ad, 0))[:2], *yuz(klipler.YZ.get(ad, 0))[:2])]
def tak(parts, bone):
    L = []
    for q in parts:
        q = q[0] if isinstance(q, tuple) else q; q.b = [bone] * len(q.v); o_ = jp(J[bone][0]) + OFF[bone]; q.v = [(x + o_.x, y + o_.y, z + o_.z) for x, y, z in q.v]; L.append(q.obj(arm=arm))
    return L
w = tak(sil(), "SilahSag") if sil else []; w += tak(sol(), "SilahSol") if sol else []
for o in ob + w: outline(o, .004)
zm = P("zemin"); zm.box((0, -.02, 0), (9, .04, 9), PLAKA); zo = zm.obj(); gm = bpy.data.materials.new("z"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.12, .14, .1, 1); zo.data.materials.clear(); zo.data.materials.append(gm)
sonuc = []
for K in Ks:
    if only and K.ad not in only: continue
    L = bake(arm, K); d = olc(K, L); sonuc.append(d); print("OLCU", json.dumps(d, ensure_ascii=False)); N = len(L) - 1; h = round(d["vurus"] * FPS)
    if "serit" in mod:
        fs = sorted({0, max(1, round(d["pencere"][0] * FPS) - 3), round(d["pencere"][0] * FPS), h - 1, h, h + 2, round(d["pencere"][1] * FPS) + 3, (h + N) // 2 + 2}); P_ = []
        for y, pt in ((90, 5), (12, 14)):
            for f in fs[:8]: sc.frame_set(f); q = os.path.join(R, "_f%d_%d.png" % (y, f)); shot(q, (0, 1.05, .35) if y == 90 else (0, 1.1, 0), 3.6, y, pt, (470, 400)); P_.append(q)
        sheet(P_, os.path.join(R, "serit_%s.jpg" % K.ad), len(fs[:8]))
        for q in P_: os.remove(q)
    if "video" in mod:
        for f in range(N + 1): sc.frame_set(f); shot(os.path.join(R, "_v%s_%03d.png" % (K.ad, f)), (0, 1.05, .25), 3.7, 52, 10, (640, 480))
        os.makedirs(os.path.join(OUT, "video"), exist_ok=True); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(R, "_v%s_%%03d.png" % K.ad), "-pix_fmt", "yuv420p", os.path.join(OUT, "video", K.ad + ".mp4")])
        for f in range(N + 1): os.remove(os.path.join(R, "_v%s_%03d.png" % (K.ad, f)))
os.makedirs(os.path.join(OUT, "glb"), exist_ok=True)
if not only: json.dump(sonuc, open(os.path.join(OUT, "glb", "klip_%s.json" % ad), "w", encoding="utf8"), ensure_ascii=False, indent=1)
if "yakin" in mod:
    sc.frame_set(0); p = arm.pose.bones["RightHand"].head; g = (p.x, p.z, -p.y); P_ = []
    for y in (-60, 20, 100, 200): q = os.path.join(R, "_c%d.png" % y); shot(q, g, .75, y, 10, (520, 520)); P_.append(q)
    sheet(P_, os.path.join(R, "yakin_%s.jpg" % ad), 4); [os.remove(q) for q in P_]
