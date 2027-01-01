"""Çim öbeği / kır çiçeği kurucu. Mantık: yapraklar zeminin 2 cm altından çıkar, dipte koyu uçta açık (köşe rengi);
4 salınım kemiği, ağırlık yükseklikle artar (dip sabit). 2 sn döngü (120 kare)."""
import math, random
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _nature as N

LOOP = 120


def tuft(name, seed, n_blades, radius, hmin, hmax, flowers=0):
    rnd = random.Random(seed)
    K.reset()
    root = K.root(name)
    m_g = N.vc_mat("M_grass_blade", (0.55, 0.78, 0.32))
    m_f = N.vc_mat("M_flower", (1.0, 1.0, 1.0))
    mb = N.MB()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
    sw = []
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        nm = "w%d" % i
        rig.bone(nm, (math.cos(a) * radius * 0.4, math.sin(a) * radius * 0.4, 0.0), (math.cos(a) * radius * 0.4, math.sin(a) * radius * 0.4, hmax), "root")
        sw.append((nm, Vector((math.cos(a), math.sin(a), 0)) * radius * 0.4))

    def wts(p, t):
        ds = [(nm, max(0.05, (Vector((p.x, p.y, 0)) - c).length)) for nm, c in sw]
        inv = [(nm, 1 / d ** 2) for nm, d in ds]
        s = sum(w for _, w in inv)
        k = min(1.0, t) ** 1.4
        out = {nm: k * w / s for nm, w in inv}
        out["root"] = 1 - k
        return out
    for i in range(n_blades):
        a = rnd.uniform(0, 6.28); r = radius * math.sqrt(rnd.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, -0.02))
        d = Vector((math.cos(a), math.sin(a), 0)) if r > 0.02 else Vector((1, 0, 0))
        d = (d + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))).normalized()
        h = rnd.uniform(hmin, hmax) * (1.0 - 0.35 * r / radius)
        tone = rnd.choice((1.0, 0.9, 0.8))
        N.blade(mb, base, d, h, rnd.uniform(0.025, 0.04), rnd.uniform(0.25, 0.55), 0,
                lambda t, base=base: wts(base, t), (0.42 * tone, 0.48 * tone, 0.40 * tone), (tone, tone, tone))
    cols = [(1.0, 1.0, 0.98), (1.0, 0.90, 0.35), (0.80, 0.70, 1.0), (1.0, 0.75, 0.85)]
    for i in range(flowers):
        a = rnd.uniform(0, 6.28); r = radius * 0.8 * math.sqrt(rnd.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, -0.02))
        h = rnd.uniform(hmax * 0.9, hmax * 1.35)
        top = base + Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), h))
        # sap (ince 2 parça dörtgen)
        side = Vector((0.006, 0, 0))
        mid = base.lerp(top, 0.5) + Vector((0.02, 0, 0))
        ids = []
        for p, t in ((base, 0), (mid, 0.5), (top, 1.0)):
            w = wts(base, t)
            ids.append((mb.vert(p - side, w, col=(0.35, 0.45, 0.25)), mb.vert(p + side, w, col=(0.35, 0.45, 0.25))))
        for k in range(2):
            mb.face((ids[k][0], ids[k][1], ids[k + 1][1], ids[k + 1][0]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
        # baş: 5 taç yaprak üçgeni + sarı göbek (merkez köşe sarı)
        cc = cols[i % len(cols)]
        w = wts(base, 1.0)
        pr = rnd.uniform(0.05, 0.07)
        cv = mb.vert(top + Vector((0, 0, 0.004)), w, cn=(0, 0, 1), col=(1.0, 0.85, 0.25))
        rot = rnd.uniform(0, 6.28)
        for k in range(5):
            a0 = rot + k * 2 * math.pi / 5 - 0.42; a1 = rot + k * 2 * math.pi / 5 + 0.42
            p0 = top + Vector((math.cos(a0) * pr, math.sin(a0) * pr, 0.01))
            p1 = top + Vector((math.cos(a1) * pr, math.sin(a1) * pr, 0.01))
            mb.face((cv, mb.vert(p0, w, cn=(0, 0, 1), col=cc), mb.vert(p1, w, cn=(0, 0, 1), col=cc)), [(0.5, 0.5), (0, 1), (1, 1)], 1)
    rig.done()
    o = mb.build(root, name + "_mesh", [m_g, m_f])
    rig._attach(o)
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
    rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, 7.0, i * 1.3, 1, 2, 0.35) for i, b in enumerate(names)})
    print("TRIS", name, mb.tris())
    A.finish_anim(root, name, rig, LOOP, check_frames=[0, 30, 60, 90])
    return mb.tris()
