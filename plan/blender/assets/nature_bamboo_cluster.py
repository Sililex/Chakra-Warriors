"""Bambu kümesi: 11 sap (6-9 m), boğumlu yeşil gövde (bamboo_stalk dokusu, boğum aralığı 0,4 m), üst yarıda boğumlardan
çıkan ince yan dallar ve uçlarında sarkık mızrak yaprak demetleri. Mantık: saplar zeminin 0,3 m altından çıkar, yapraklar
yalnız yan dalların üstünde (dala bağlı), her sap 3 kemiklik zincirle rüzgârda eğilir (tepe en çok). 3 sn döngü."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _nature as N

NAME = "bamboo_cluster"; LOOP = 180
rnd = random.Random(7)
K.reset()
root = K.root(NAME)
m_st = K.mat_tex("M_bamboo_stalk", "bamboo_stalk", normal=False)
m_lf = N.vc_mat("M_bamboo_leaf", (0.50, 0.70, 0.30))
m_tw = K.mat("M_bamboo_twig", (0.55, 0.62, 0.32))
mb = N.MB()
rig = A.Rig(root, NAME)
rig.bone("root", (0, 0, -0.5), (0, 0, 0.2))
stalks = []
for i in range(11):
    a = rnd.uniform(0, 6.28); rr = 1.1 * math.sqrt(rnd.random())
    base = Vector((math.cos(a) * rr, math.sin(a) * rr, -0.3))
    H = rnd.uniform(6.0, 9.0)
    lean = Vector((math.cos(a), math.sin(a), 0)) * (0.25 + rr * 0.5) + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0))
    tip = base + Vector((0, 0, H)) + lean * H * 0.12
    stalks.append((base, tip, H, rnd.uniform(0.045, 0.065)))
for si, (base, tip, H, r) in enumerate(stalks):
    nb = 3
    pts = N.curve(base, tip, bend=((tip - base) * 0.0 + Vector((0, 0, 0))) - Vector(((tip - base).x * 0.25, (tip - base).y * 0.25, 0)), n=11)
    bones = []
    for b in range(nb):
        h0 = pts[int(b * 10 / nb)]; h1 = pts[int((b + 1) * 10 / nb)]
        nm = "s%d_%d" % (si, b)
        rig.bone(nm, tuple(h0), tuple(h1), bones[-1] if bones else "root")
        bones.append(nm)

    def wfn(t, bones=bones):
        u = t * len(bones) - 0.5
        k0 = int(math.floor(max(0.0, min(u, len(bones) - 1.0)))); k1 = min(k0 + 1, len(bones) - 1)
        fr = max(0.0, min(1.0, u - k0))
        if t < 0.08:
            return {"root": 1.0}
        return {bones[k0]: 1 - fr, bones[k1]: fr} if k0 != k1 else {bones[k0]: 1.0}
    N.tube(mb, pts, [r * (1.0 - 0.35 * i / 10) for i in range(11)], 0, segs=8, u_rep=1, v_len=0.8,
           wfn=lambda i, t, p, wfn=wfn: wfn(t), seed=si)
    # yan dallar + yaprak demetleri (üst %50, boğum yüksekliklerinde)
    for j in range(12):
        t = rnd.uniform(0.42, 0.97)
        s = pts[0].lerp(pts[-1], t) + (N.curve(base, tip, n=3)[1] - (base + tip) / 2) * 0  # sap üzerinde
        s = pts[min(10, int(t * 10))].lerp(pts[min(10, int(t * 10) + 1)], (t * 10) % 1)
        ang = rnd.uniform(0, 6.28)
        d = Vector((math.cos(ang), math.sin(ang), 0.7)).normalized()
        e = s + d * rnd.uniform(0.45, 0.8)
        wd = wfn(t)
        N.tube(mb, [s, e], [0.008, 0.004], 2, segs=3, u_rep=1, v_len=1, wfn=lambda i, tt, p, wd=wd: wd, cap_end=False)
        for k in range(9):
            la = ang + rnd.uniform(-1.3, 1.3)
            ld = Vector((math.cos(la), math.sin(la), rnd.uniform(-0.9, -0.2))).normalized()
            p0 = e.lerp(s, rnd.uniform(0, 0.35))
            Lf = rnd.uniform(0.30, 0.45); wf = Lf * 0.17
            side = ld.cross(Vector((0, 0, 1))).normalized()
            up = side.cross(ld).normalized()
            if up.z < 0:
                up = -up
            tone = rnd.choice((1.0, 0.86, 0.72)) * (0.85 if t < 0.65 else 1.0)
            col = (tone, tone, tone)
            q = [p0, p0 + ld * Lf * 0.35 + side * wf / 2, p0 + ld * Lf, p0 + ld * Lf * 0.35 - side * wf / 2]
            ids = [mb.vert(x, wd, cn=up, col=col) for x in q]
            mb.face(ids, [(0, 0), (1, 0.3), (0.5, 1), (0, 0.3)], 1)
    # çarpışma: sapın alt 3 m'si ince silindir
    c = K.cyl(root, "stalk%d" % si, (base.x, base.y, 1.35), r * 1.1, 3.3, m_st, segs=6)
    c.name = "stalk%d-colonly" % si
rig.done()
o = mb.build(root, NAME + "_mesh", [m_st, m_lf, m_tw])
rig._attach(o)
names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
ph = {b: (int(b.split("_")[0][1:]) * 0.9) % 6.28 for b in names}


def pose(f, p):
    out = {}
    for b in names:
        lvl = int(b.split("_")[1])
        out[b] = N.wind_rot(p, 0.9 + 0.8 * lvl, ph[b] + lvl * 0.5, 1, 2, 0.3)
    return out


rig.animate(LOOP, pose)
print("TRIS", NAME, mb.tris())
A.finish_anim(root, NAME, rig, LOOP, check_frames=[0, 45, 90, 135])
N.closeup(NAME, (0, 0, 5.5), (3.0, -4.0, -1.5), "inside")
