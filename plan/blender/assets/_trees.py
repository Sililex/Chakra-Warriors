"""Ağaç kurucuları (nature_tree_*.py çağırır). Kaynak: refs/konoha_kat/forest/_sheet.jpg (Ölüm Ormanı, 3. Antrenman
Alanı, Konoha ormanı): anime ağacı = gri-kahve belirgin gövde, yüzeye yayılan kökler, taç = birkaç yuvarlak yeşil
küme (üstü açık, altı koyu), kümelerin arasından dallar görünür.

Yapı mantığı: kökler gövde dibinden dışa ve AŞAĞI (zemin altına -0,3..-0,5 m) iner; gövde zeminin 0,5 m altından başlar;
her dal gövdeden çıkar ve ucu bir yaprak kümesinin İÇİNDE biter (küme havada süzülmez); kümeler o dalın kemiğine bağlı."""
import math, random
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _nature as N

LOOP = 180   # 3 sn @ 60 FPS


def _roots(mb, base_r, n, m_bark, rnd, wd, v_len):
    for i in range(n):
        ang = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        L = base_r * rnd.uniform(2.6, 3.6)
        p0 = d * base_r * 0.5 + Vector((0, 0, base_r * 1.1))
        p1 = d * (base_r + L * 0.45) + Vector((0, 0, base_r * 0.12))
        p2 = d * (base_r + L) + Vector((0, 0, -0.45))       # zemine girer
        pts = N.curve(p0, p2, bend=(p1 - (p0 + p2) / 2) * 1.6, n=5)
        N.tube(mb, pts, [base_r * 0.72, base_r * 0.55, base_r * 0.38, base_r * 0.22, base_r * 0.1], 0,
               segs=6, u_rep=1, v_len=v_len, wfn=lambda i_, t, p: wd, seed=rnd.randrange(999))


def broadleaf(name, seed, H, crown_w, trunk_r, n_clumps, lean=(0.0, 0.0), twin=False, clump_cards=140, low_branch=False,
              leaf_tex="leaf_broadleaf", bark_tint=None, crown_base_f=0.42, flat=0.78, card_f=0.85, top_f=0.80, hue_exp=(1.0, 1.0, 1.0)):
    rnd = random.Random(seed)
    K.reset()
    root = K.root(name)
    m_bark = K.mat_tex("M_bark_broadleaf" if bark_tint is None else "M_bark_sakura", "bark_broadleaf", tint=bark_tint)
    m_leaf = N.leaf_mat("M_" + leaf_tex, leaf_tex)
    mb = N.MB()
    crown_base = H * crown_base_f
    top = Vector((lean[0], lean[1], H * top_f))
    # ---- kemikler
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.5), (0, 0, 0.3))
    rig.bone("trunk", (0, 0, 0.3), tuple(top), "root")
    # ---- gövde (zemin altından başlar)
    trunk_pts = N.curve((0, 0, -0.5), top, bend=(lean[0] * 0.3 + rnd.uniform(-0.3, 0.3), lean[1] * 0.3 + rnd.uniform(-0.3, 0.3), 0), n=9)
    radii = [trunk_r * (1.55 if i == 0 else (1.25 if i == 1 else 1.0 - 0.6 * (i / 8) ** 1.2)) for i in range(9)]

    def w_trunk(i, t, p):
        a = max(0.0, min(1.0, (p.z - 0.3) / (top.z - 0.3))) ** 1.3
        return {"trunk": a, "root": 1 - a}
    v_len = 2 * math.pi * trunk_r / 2.0     # doku 2 kez sarar, kare piksel
    N.tube(mb, trunk_pts, radii, 0, segs=10, u_rep=2, v_len=v_len, wfn=w_trunk, seed=seed)
    _roots(mb, trunk_r, 5, m_bark, rnd, {"root": 1.0}, v_len)
    trunks = [(trunk_pts, "trunk")]
    if twin:   # ikiz gövde: 2,5 m'de ayrılan ikinci kol
        fork = trunk_pts[3]
        t2 = fork + Vector((-lean[0] - 1.6, -lean[1] + 0.8, H * 0.38))
        rig.bone("trunk2", tuple(fork), tuple(t2), "trunk")
        pts2 = N.curve(fork, t2, bend=(-0.5, 0.2, 0.4), n=6)
        N.tube(mb, pts2, [trunk_r * 0.62 * (1 - 0.6 * i / 5) for i in range(6)], 0, segs=8, u_rep=2, v_len=v_len,
               wfn=lambda i, t, p: {"trunk2": t ** 1.2, "trunk": 1 - t ** 1.2}, seed=seed + 1)
        trunks.append((pts2, "trunk2"))
    # ---- küme merkezleri (2. tur, kaynak: Storm/anime ağacı = birleşik büyük bulut kütlesi): ortada büyük ÇEKİRDEK küme,
    # üstte tepe, ortada 3-4 ve altta 2-3 küme; hepsi çekirdeğe %25-40 bindirir -> taç tek dolgun siluet, kenarda girintili.
    R = crown_w / 2
    cz = (crown_base + H) / 2
    centers = [(Vector((lean[0], lean[1], cz)), R * 0.62), (top + Vector((0, 0, H * 0.08)), R * 0.52)]
    n_mid = max(3, (n_clumps - 2 + 1) // 2 + 1); n_low = max(0, n_clumps - 2 - n_mid)
    a0 = rnd.uniform(0, 6.28)
    for i in range(n_mid):
        a = a0 + 2 * math.pi * i / n_mid + rnd.uniform(-0.2, 0.2)
        centers.append((Vector((math.cos(a) * R * 0.48 + lean[0], math.sin(a) * R * 0.48 + lean[1], cz + H * 0.04 + rnd.uniform(-0.3, 0.4))), R * rnd.uniform(0.48, 0.54)))
    for i in range(n_low):
        a = a0 + math.pi / max(1, n_low) + 2 * math.pi * i / max(1, n_low) + rnd.uniform(-0.3, 0.3)
        centers.append((Vector((math.cos(a) * R * 0.42 + lean[0] * 0.8, math.sin(a) * R * 0.42 + lean[1] * 0.8, crown_base + R * 0.38 + rnd.uniform(-0.1, 0.3))), R * rnd.uniform(0.42, 0.46)))
    ells = [(c, (cr, cr, cr * flat)) for c, cr in centers]
    # ---- dallar: gövdeden kümenin içine (uç küme merkezinin biraz altında, kütlenin içinde)
    for ci, (c, cr) in enumerate(centers):
        bn = "c%d" % ci
        # en yakın gövde üstünde çıkış noktası
        tp, tb = min(trunks, key=lambda tr: min((Vector((q.x, q.y, 0)) - Vector((c.x, c.y, 0))).length for q in tr[0][-3:]))
        zt = max(crown_base * 0.85, min(c.z - cr * 0.9, tp[-1].z - 0.3))
        src = min(tp, key=lambda q: abs(q.z - zt))
        if ci == 1:          # tepe kümesi: gövdenin ucundan
            src = tp[-2]
        end = c - Vector((0, 0, cr * 0.25))
        rig.bone(bn, tuple(src), tuple(end), tb)
        br = trunk_r * (0.42 if ci else 0.5) * (0.9 + 0.2 * rnd.random())
        pts = N.curve(src, end, bend=(0, 0, -0.15 * (end - src).length if ci else 0), n=6)
        N.tube(mb, pts, [br * (1 - 0.75 * i / 5) for i in range(6)], 0, segs=6, u_rep=1, v_len=v_len,
               wfn=lambda i, t, p, bn=bn, tb=tb: {bn: t ** 1.3, tb: 1 - t ** 1.3}, seed=ci)
        # yan çatallar (kümenin içine)
        for j in range(2):
            s2 = pts[3]
            e2 = c + Vector((rnd.uniform(-1, 1) * cr * 0.4, rnd.uniform(-1, 1) * cr * 0.4, rnd.uniform(-0.2, 0.2) * cr))
            N.tube(mb, N.curve(s2, e2, n=4), [br * 0.45, br * 0.32, br * 0.2, br * 0.1], 0, segs=5, u_rep=1, v_len=v_len,
                   wfn=lambda i, t, p, bn=bn: {bn: 1.0}, seed=ci * 7 + j)
        wd = {bn: 1.0}
        rr = (cr, cr, cr * flat)
        dk = 0.88 if c.z < crown_base + R * 0.5 else 1.0     # alt kümeler gölgede
        N.shell_cards(mb, c, rr, int(clump_cards * (1.3 if ci == 0 else 1.0)), cr * card_f, 1, wd, rnd, dark=dk, hue_exp=hue_exp,
                      exclude=[e for k, e in enumerate(ells) if k != ci])     # başka kümenin içinde kalan kart yok
    # alçak çıplak dal (gövdenin altında görünen dal - ref: 3. Antrenman Alanı)
    if low_branch:
        a = a0 + 1.3
        s = trunk_pts[3]
        e = s + Vector((math.cos(a) * R * 0.9, math.sin(a) * R * 0.9, H * 0.12))
        rig.bone("low", tuple(s), tuple(e), "trunk")
        pts = N.curve(s, e, bend=(0, 0, -0.4), n=6)
        N.tube(mb, pts, [trunk_r * 0.35 * (1 - 0.8 * i / 5) for i in range(6)], 0, segs=6, u_rep=1, v_len=v_len,
               wfn=lambda i, t, p: {"low": t, "trunk": 1 - t}, seed=77)
        # uçta ayrı yaprak topu YOK (2. tur: taçtan kopuk top görünüyordu); ref 3. Antrenman Alanı: çıplak alçak dal
    rig.done()
    o = mb.build(root, name + "_mesh", [m_bark, m_leaf])
    rig._attach(o)
    # çarpışma: yalnız gövde silindiri
    cc = K.cyl(root, name + "_trunk", (0, 0, top.z * 0.35), trunk_r * 1.05, top.z * 0.7, m_bark, segs=10)
    cc.name = name + "_trunk-colonly"
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
    rnd2 = random.Random(seed + 5)
    ph = {b: rnd2.uniform(0, 6.28) for b in names}

    def pose(f, p):
        out = {}
        for b in names:
            if b == "trunk":
                out[b] = N.wind_rot(p, 0.5, ph[b], 1, 2, 0.2)
            elif b == "trunk2":
                out[b] = N.wind_rot(p, 0.9, ph[b], 1, 2, 0.3)
            else:
                out[b] = N.wind_rot(p, 1.4, ph[b], 1, 2, 0.35)   # bindiren kümeler ayrışmasın: küçük genlik
        return out
    rig.animate(LOOP, pose)
    print("TRIS", name, mb.tris())
    A.finish_anim(root, name, rig, LOOP, check_frames=[0, 45, 90, 135])
    c0 = centers[0][0]
    # taç altından yukarı bakış: gövdeden R+2 m uzakta, taç tabanının altında
    N.closeup(name, c0, Vector((R * 0.6 + 2.0, -1.2, crown_base * 0.35 - c0.z)), "inside", lens=22)
    N.closeup(name, (0, 0, 1.0), (3.5, -5.0, 1.2), "base")
    return mb.tris()


def pine(name, seed, H, trunk_r, tiers=7):
    """Çam (Konoha ormanı / Ölüm Ormanı): düz uzun gövde, alt %35 çıplak; katlar halinde gövdeden ışınsal çıkan hafif sarkık
    dallar; her dalın üstünde yassı iğne yastığı (leaf_pine kartları) - yastık dalın kendisine oturur; tepede koni."""
    rnd = random.Random(seed)
    K.reset()
    root = K.root(name)
    m_bark = K.mat_tex("M_bark_pine", "bark_pine")
    m_leaf = N.leaf_mat("M_leaf_pine", "leaf_pine")
    mb = N.MB()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.5), (0, 0, 0.3))
    top = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), H))
    rig.bone("trunk", (0, 0, 0.3), tuple(top * 0.98), "root")
    pts = N.curve((0, 0, -0.5), top, bend=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0), n=10)
    radii = [trunk_r * (1.45 if i == 0 else 1.0 - 0.9 * (i / 9)) for i in range(10)]
    v_len = 2 * math.pi * trunk_r / 2.0
    N.tube(mb, pts, radii, 0, segs=10, u_rep=2, v_len=v_len,
           wfn=lambda i, t, p: {"trunk": max(0.0, min(1.0, (p.z - 0.3) / H)) ** 1.2, "root": 1 - max(0.0, min(1.0, (p.z - 0.3) / H)) ** 1.2}, seed=seed)
    _roots(mb, trunk_r, 5, m_bark, rnd, {"root": 1.0}, v_len)

    def trunk_at(z):
        t = (z + 0.5) / (H + 0.5)
        return N.curve((0, 0, -0.5), top, n=2)[0].lerp(top, t)
    k = 0
    z0 = H * 0.38
    for ti in range(tiers):
        f = ti / (tiers - 1)
        z = z0 + (H * 0.90 - z0) * f
        L = (H * 0.30) * (1 - f) ** 0.9 + 1.0
        nb = 5 if ti < tiers - 2 else 4
        a0 = rnd.uniform(0, 6.28)
        for j in range(nb):
            a = a0 + 2 * math.pi * j / nb + rnd.uniform(-0.3, 0.3)
            d = Vector((math.cos(a), math.sin(a), 0))
            s = trunk_at(z)
            e = s + d * L + Vector((0, 0, -L * 0.12 + rnd.uniform(-0.2, 0.3)))
            bn = "b%d" % k; k += 1
            rig.bone(bn, tuple(s), tuple(e), "trunk")
            bp = N.curve(s, e, bend=(0, 0, L * 0.12), n=5)
            br = trunk_r * 0.28 * (1 - 0.5 * f)
            N.tube(mb, bp, [br * (1 - 0.8 * i / 4) for i in range(5)], 0, segs=5, u_rep=1, v_len=v_len,
                   wfn=lambda i, t, p, bn=bn: {bn: t ** 1.2, "trunk": 1 - t ** 1.2}, seed=k)
            # yastık: dalın dış 2/3'ü boyunca yassı elipsoid, dalın üstüne oturur
            c = s.lerp(e, 0.62) + Vector((0, 0, 0.25))
            r = (L * 0.42, L * 0.42, 0.55 + 0.1 * L)
            N.shell_cards(mb, c, r, int(20 + 4 * L), 1.35 + 0.17 * L, 1, {bn: 1.0}, rnd, flat_bottom=0.7, shells=((1.0, 1.0), (0.6, 0.35)),
                          dark=0.9 if ti < 2 else 1.0, up_tilt=0.6)
    # tepe konisi
    rig.bone("tip", tuple(trunk_at(H * 0.86)), tuple(top + Vector((0, 0, 1.2))), "trunk")
    for i in range(3):
        c = trunk_at(H * (0.90 + 0.05 * i)) + Vector((0, 0, 0.3))
        rr = 1.3 - 0.35 * i
        N.shell_cards(mb, c, (rr, rr, rr * 1.2), 22, 1.2, 1, {"tip": 1.0}, rnd, flat_bottom=0.6, up_tilt=0.5)
    rig.done()
    o = mb.build(root, name + "_mesh", [m_bark, m_leaf])
    rig._attach(o)
    cc = K.cyl(root, name + "_trunk", (0, 0, H * 0.45), trunk_r * 1.05, H * 0.9, m_bark, segs=10)
    cc.name = name + "_trunk-colonly"
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
    rnd2 = random.Random(seed + 5)
    ph = {b: rnd2.uniform(0, 6.28) for b in names}

    def pose(f, p):
        return {b: N.wind_rot(p, 0.4 if b == "trunk" else (2.5 if b == "tip" else 1.8), ph[b], 1, 2, 0.3) for b in names}
    rig.animate(LOOP, pose)
    print("TRIS", name, mb.tris())
    A.finish_anim(root, name, rig, LOOP, check_frames=[0, 45, 90, 135])
    N.closeup(name, (0, 0, H * 0.55), (4.0, -4.5, -1.0), "inside")
    N.closeup(name, (0, 0, 1.0), (3.5, -5.0, 1.2), "base")
    return mb.tris()
