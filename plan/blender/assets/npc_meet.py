"""CW05 buluşma noktası (MUH) parçaları (D grubu).
- npc_meet_tea_set: avlu çay seti — hasır goza serili, iki zabuton minder karşılıklı, ortada npc_tea_tray.glb'nin kendisi
  (içe aktarılır, yeniden yapılmaz). Oturma noktaları seat_0 / seat_1 (yerel +Y = oturanın baktığı yön).
- npc_meet_bench_suna / npc_meet_bench_kiri: sohbet bankı bölge varyantları (Konoha'da mevcut bench_red.glb kullanılır).
Kullanım: blender -b --python npc_meet.py -- [ad ...]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _npc_kit as NK
from _npc_kit import K, A, Vector, Matrix
import bpy

B = {}


def item(fn):
    B["npc_meet_" + fn.__name__] = fn
    return fn


def seat(root, name, loc, face):
    NK.grip(root, name, loc, (0, 0, 1), face)


def zabuton(r, name, c, m_cloth, m_tie, rot=0.0):
    """Zabuton: 0,55 x 0,6 m, ortası kabarık (dörtgen yastık), köşelerde ve ortada tutturma püskülü."""
    cx, cy, cz = c
    rings = []
    for z, s in ((0.0, 0.96), (0.03, 1.0), (0.075, 0.9), (0.085, 0.55)):
        pts = [Vector((-0.275 * s, -0.3 * s, z)), Vector((0.275 * s, -0.3 * s, z)), Vector((0.275 * s, 0.3 * s, z)), Vector((-0.275 * s, 0.3 * s, z))]
        rings.append([Matrix.Rotation(rot, 3, 'Z') @ p + Vector(c) for p in pts])
    NK.loft(r, name, rings, m_cloth)
    K.box(r, name + "_tuft", (cx, cy, cz + 0.088), (0.03, 0.03, 0.012), m_tie)


@item
def tea_set():
    n = "npc_meet_tea_set"; r = NK.new(n); m = NK.P()
    K.box(r, "goza", (0, 0, 0.006), (1.8, 1.2, 0.012), m["tatami"] if "tatami" in m else K.mat("M_npc_goza", (0.78, 0.72, 0.48)))
    for i in range(12):
        K.box(r, "weave%d" % i, (-0.825 + 0.15 * i, 0, 0.0125), (0.006, 1.2, 0.002), K.mat("M_npc_goza_line", (0.62, 0.56, 0.34)))
    K.box(r, "hem", (0, 0, 0.004), (1.84, 1.24, 0.008), m["indigo"])   # kenar bandı gozanın altında, dışa taşar
    zabuton(r, "zab0", (-0.55, 0, 0.013), m["crimson"], m["black"], math.pi / 2)
    zabuton(r, "zab1", (0.55, 0, 0.013), m["crimson"], m["black"], math.pi / 2)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, "npc_tea_tray.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        r.users_collection[0].objects.link(o)
        if o.parent is None:
            o.parent = r
            o.location = (0.21, 0.0, 0.013)    # tepsi: grip_R kökü -> tepsi kenarı goza ortasına
    for o in new:
        if o.type == 'EMPTY' and o.name.startswith("grip"):
            bpy.data.objects.remove(o, do_unlink=True)
    seat(r, "seat_0", (-0.55, 0, 0.1), (1, 0, 0))
    seat(r, "seat_1", (0.55, 0, 0.1), (-1, 0, 0))
    t = NK.eval_tris(r)
    print("NPC_MEET", n, "tris=%d" % t)
    NK.record(n, tris=t, budget=4000, anims=[], cols=0, note="tepsi = npc_tea_tray.glb içe aktarıldı")
    K.finish(r, n)


@item
def bench_suna():
    """Suna sohbet bankı: duvara yaslı kerpiç seki (yastık silmeli, sıvası dökük köşeler), üstünde dokuma kilim minder,
    iki direk arasında gerili bez gölgelik (arka kenarı duvarda, önü iplerle) rüzgârda dalgalanır; sekinin iki ucunda su testisi.
    Kumaş gölgeliğin iki yanından sohbet (06_yerel: suna-MUH)."""
    n = "npc_meet_bench_suna"; r = NK.new(n); m = NK.P()
    K.box(r, "wall", (0, 0.55, 1.1), (2.6, 0.3, 2.2), m["adobe"], col=True)
    K.box(r, "seki", (0, 0.12, 0.22), (2.2, 0.56, 0.44), m["adobe_d"], col=True)
    K.box(r, "mold", (0, -0.17, 0.43), (2.24, 0.04, 0.04), m["adobe"])
    K.box(r, "kilim", (0, 0.1, 0.455), (1.7, 0.5, 0.03), m["crimson"])
    for k in range(4):
        K.box(r, "kband%d" % k, (-0.6 + 0.4 * k, 0.1, 0.472), (0.06, 0.5, 0.004), m["indigo"] if k % 2 else m["beige"])
    for s in (-1, 1):
        NK.lathe(r, "jug%d" % s, [(0, 0), (0.08, 0), (0.12, 0.1), (0.1, 0.22), (0.04, 0.3), (0.05, 0.33)], m["clay"], segs=10, center=(s * 1.0, 0.15, 0.44))
        K.box(r, "pole%d" % s, (s * 1.2, -0.75, 1.05), (0.07, 0.07, 2.1), m["wood_d"], col=True)
    Z0 = 2.05
    cl = A.cloth(r, "awning", 2.4, 1.1, 4, 3, [m["beige"]], thick=0.008, origin=(0, 0.4, Z0))
    for v in cl.data.vertices:
        t = (Z0 - v.co.z) / 1.1
        v.co.y = 0.4 - t * 1.15
        v.co.z = Z0 - t * 0.12 - 0.08 * math.sin(math.pi * t)
    K.box(r, "awn_bar", (0, 0.4, Z0 + 0.02), (2.5, 0.05, 0.05), m["wood_d"])
    NK.rod(r, "awn_front", (-1.2, -0.75, Z0 - 0.12), (1.2, -0.75, Z0 - 0.12), 0.015, m["rope"], segs=4)
    rig = A.Rig(r, n)
    rows = [rig.chain("aw%d_" % a, (-1.2 + 0.6 * a, 0.4, Z0), (0, -1.15, -0.12), 1.15, 3, roll_z=(0, 0, 1)) for a in range(5)]
    rig.done()
    rig.bind_grid(cl, rows, lambda p: ((p.x + 1.2) / 0.6, (0.4 - p.y) / (1.15 / 3)))

    def pose(f, ph):
        out = {}
        for a, row in enumerate(rows):
            edge = 0.25 if a in (0, 4) else 1.0
            for k, b in enumerate(row):
                out[b] = (edge * math.radians(2.2 * (k + 1)) * math.sin(2 * ph - 0.8 * k + 0.6 * a), 0.0, 0.0)
        return out
    rig.animate(NK.N, pose)
    seat(r, "seat_0", (-0.45, 0.05, 0.47), (0, -1, 0))
    seat(r, "seat_1", (0.45, 0.05, 0.47), (0, -1, 0))
    t = NK.eval_tris(r)
    print("NPC_MEET", n, "tris=%d" % t)
    NK.record(n, tris=t, budget=4000, anims=[n + "_loop"], cols=4)
    A.finish_anim(r, n, rig, NK.N, check_frames=(0, 60, 120, 180), view=(30, 15))


@item
def bench_kiri():
    """Kiri sohbet bankı (rıhtım): iki kesme taş ayak üstünde aralıklı ahşap oturak + sırt tahtası (tuz lekeli, koyu),
    bankın ucunda halat sarılı palamar babası; babaya asılı yağ kâğıdı fener sisli havada sallanır; bankın altında
    ağ şamandırası ve sarılı halat."""
    n = "npc_meet_bench_kiri"; r = NK.new(n); m = NK.P()
    for s in (-1, 1):
        K.box(r, "leg%d" % s, (s * 0.7, 0.0, 0.2), (0.3, 0.42, 0.4), m["stone_d"], col=True)
    for k in range(4):
        K.box(r, "slat%d" % k, (0, -0.15 + 0.1 * k, 0.43), (1.9, 0.085, 0.05), m["wood_d"], col=(k == 0))
    for s in (-1, 1):
        K.box(r, "bpost%d" % s, (s * 0.7, 0.24, 0.7), (0.07, 0.06, 0.6), m["wood_d"])
    K.box(r, "back1", (0, 0.25, 0.75), (1.9, 0.04, 0.12), m["wood_d"], col=True)
    K.box(r, "back2", (0, 0.25, 0.92), (1.9, 0.04, 0.1), m["wood_d"])
    for k in range(5):
        K.box(r, "salt%d" % k, (-0.8 + 0.4 * k, -0.15 + 0.1 * (k % 4), 0.456), (0.12, 0.05, 0.002), K.mat("M_npc_salt", (0.82, 0.84, 0.82)))
    bx = 1.25
    K.cyl(r, "bollard", (bx, 0.0, 0.45), 0.13, 0.9, m["wood_d"], segs=10, col=True)
    K.cyl(r, "bollard_cap", (bx, 0.0, 0.92), 0.16, 0.06, m["wood_d"], segs=10)
    for k in range(4):
        K.cyl(r, "wrap%d" % k, (bx, 0.0, 0.25 + 0.045 * k), 0.145, 0.035, m["rope"], segs=10)
    K.box(r, "arm", (bx, -0.18, 1.6), (0.06, 0.4, 0.05), m["iron"])
    NK.rod(r, "lpost", (bx, 0.0, 0.92), (bx, 0.0, 1.65), 0.03, m["wood_d"], segs=6)
    hp = Vector((bx, -0.35, 1.58))
    lamp = [NK.rod(r, "lcord", hp, hp + Vector((0, 0, -0.08)), 0.004, m["cord"], segs=3)]
    c = hp + Vector((0, 0, -0.08))
    lamp.append(NK.lathe(r, "lpaper", [(0.08, -0.36), (0.12, -0.26), (0.12, -0.12), (0.08, -0.04)], m["paper_glow"], segs=10, center=c, cap=False))
    lamp.append(NK.lathe(r, "lcapT", [(0.085, -0.05), (0.085, 0.0), (0, 0.01)], m["black"], segs=10, center=c))
    lamp.append(NK.lathe(r, "lcapB", [(0, -0.4), (0.085, -0.4), (0.085, -0.35)], m["black"], segs=10, center=c, cap=False))
    lamp.append(NK.rod(r, "lcandle", c + Vector((0, 0, -0.35)), c + Vector((0, 0, -0.26)), 0.015, m["glow"], segs=6))
    NK.grip(r, "lamp_paper", c + Vector((0, 0, -0.2)), (0, 0, 1), (0, 1, 0))
    NK.lathe(r, "float", [(0, -0.07), (0.09, -0.03), (0.09, 0.03), (0, 0.07)], m["veg_o"], segs=10, center=(-0.3, 0.02, 0.07))
    for k in range(3):
        pts = [(0.25 + 0.16 * math.cos(2 * math.pi * i / 10) * (1 - 0.15 * k), 0.02 + 0.16 * math.sin(2 * math.pi * i / 10) * (1 - 0.15 * k), 0.02 + 0.035 * k) for i in range(11)]
        NK.tube(r, "coil%d" % k, pts, 0.016, m["rope"], 4)
    rig = NK.swing_rig(r, n, [dict(bone="lamp", pivot=hp, tail=(0, 0, -0.3), objs=lamp,
                                   fn=lambda ph: (math.radians(5) * math.sin(ph) + math.radians(1.5) * math.sin(3 * ph), 0.0, math.radians(3.5) * math.sin(2 * ph + 1.0)))])
    seat(r, "seat_0", (-0.45, -0.05, 0.46), (0, -1, 0))
    seat(r, "seat_1", (0.45, -0.05, 0.46), (0, -1, 0))
    t = NK.eval_tris(r)
    print("NPC_MEET", n, "tris=%d" % t)
    NK.record(n, tris=t, budget=4000, anims=[n + "_loop"], cols=5)
    A.finish_anim(r, n, rig, NK.N, check_frames=(0, 60, 120, 180), view=(30, 15))


if __name__ == "__main__":
    NK.run(B)
