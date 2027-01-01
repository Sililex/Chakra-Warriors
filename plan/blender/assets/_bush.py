"""Çalı kurucu (nature_bush_a/b). Mantık: birkaç ince dal zeminin 0,2 m altından çıkar ve her biri bir yaprak kümesinin
içinde biter; kümeler o dalın kemiğine bağlı (salınım). İç dolgu kütlesi yok: tonu kart köşe rengi verir."""
import math, random
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _nature as N

LOOP = 180


def bush(name, seed, clumps, cards=40, dark=1.0, card_f=0.9):
    """clumps: [(x, y, z, r, flat)] küme merkezi ve yarıçapı."""
    rnd = random.Random(seed)
    K.reset()
    root = K.root(name)
    m_bark = K.mat_tex("M_bark_broadleaf", "bark_broadleaf", normal=False)
    m_leaf = N.leaf_mat("M_leaf_broadleaf", "leaf_broadleaf")
    mb = N.MB()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.3), (0, 0, 0.05))
    for i, (x, y, z, r, fl) in enumerate(clumps):
        c = Vector((x, y, min(z, r * fl * 0.85))); bn = "c%d" % i   # küme zemine oturur (altı açık şemsiye olmasın)
        s = Vector((x * 0.25, y * 0.25, -0.2))
        rig.bone(bn, tuple(s + Vector((0, 0, 0.2))), tuple(c), "root")
        pts = N.curve(s, c - Vector((0, 0, r * 0.2)), n=4)
        N.tube(mb, pts, [0.035, 0.028, 0.02, 0.01], 0, segs=5, u_rep=1, v_len=0.4,
               wfn=lambda i_, t, p, bn=bn: {bn: t, "root": 1 - t}, seed=i)
        N.shell_cards(mb, c, (r, r, r * fl), cards, r * card_f, 1, {bn: 1.0}, rnd, flat_bottom=0.92,
                      shells=((1.0, 1.0), (0.65, 0.4)), dark=dark)
    rig.done()
    o = mb.build(root, name + "_mesh", [m_bark, m_leaf])
    rig._attach(o)
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
    ph = {b: rnd.uniform(0, 6.28) for b in names}
    rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, 2.5, ph[b], 1, 2, 0.3) for b in names})
    print("TRIS", name, mb.tris())
    A.finish_anim(root, name, rig, LOOP, check_frames=[0, 45, 90, 135])
    N.closeup(name, clumps[0][:3], (0.9, -1.4, 0.6), "inside")
    return mb.tris()
