"""Biyom türleri ortak yardımcıları (tree_hero_taki, mushroom_*, palm_*, willow_*, momiji_big_*, mangrove_*, dead_tree_ame_*,
pine_*, birch_*, rock_needle_karst_*, granite_mass_*, reed_bed_strip, rice_paddy_plants, vine_wall_hang_*).
Onaylı hat üstüne kurulur, onları DEĞİŞTİRMEZ: _giant.G (LOD0+LOD1 birlikte), _flora_kit.clump (iç dolgusuz kabuk kartları),
_prop_anim.Rig (kemik + <ad>_loop), asset_kit.finish (glb + görüntü sayfası).

Plant: yapraksız / özel biçimli bitkiler için Tree benzeri kurucu (gövde boruları, kümeler, kemik türüne göre salınım genliği,
-colonly silindirleri, mound / özel çarpışma mesh'i). Kurallar: her dal gövdeden çıkar, uç kümenin içinde biter; gövde zeminin
altından başlar; çarpışma yalnız gövde / kök / kaya (yaprakta fizik yok). Döngü 3 sn @ 60 FPS."""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F
import _giant as Gt

V = Vector
LOOP = 180


def novideo():
    return os.environ.get("ASSET_NOVIDEO") == "1"


class Plant:
    def __init__(self, name, seed):
        self.name = name
        self.rnd = random.Random(seed)
        self.seed = seed
        K.reset()
        self.root = K.root(name)
        self.g = Gt.G()
        self.rig = A.Rig(self.root, name)
        self.rig.bone("root", (0, 0, -1.0), (0, 0, 0.5))
        self.kind = {}
        self.cols = []
        self.col_meshes = []
        self.extra = []

    def bone(self, nm, head, tail, parent="root", kind="mass"):
        self.rig.bone(nm, tuple(head), tuple(tail), parent)
        self.kind[nm] = kind
        return nm

    def tube(self, pts, rfn, mat, s0, s1, wfn, colfn=None, u_rep=1.0, v_len=2.0, lod1=True, step1=2, cap=True):
        if not callable(rfn):
            rr = list(rfn)
            rfn = lambda i, t, o, rr=rr: rr[i]
        if isinstance(wfn, dict):
            wd = wfn
            wfn = lambda i, t, p, wd=wd: wd
        self.g.tube([V(p) for p in pts], rfn, mat, s0, s1, wfn, colfn, u_rep, v_len, lod1, step1, cap)

    def clump(self, c, r, n, size, mat, bone, n1=None, **kw):
        self.g.clump(V(c), r, n, size, mat, {bone: 1.0} if isinstance(bone, str) else bone, self.rnd,
                     n1 if n1 is not None else max(8, int(n * 0.15)), **kw)

    def col(self, nm, p0, p1, r):
        self.cols.append((nm, V(p0), V(p1), r))

    def finish(self, mats, amp, closeups=(), check=True, frames_view=(35, 18)):
        rig = self.rig; name = self.name
        rig.done()
        o0 = self.g.m0.build(self.root, name + "_mesh", mats)
        o1 = self.g.m1.build(self.root, name + "_lod1", mats)
        rig._attach(o0); rig._attach(o1)
        o1.hide_render = True
        for (cn, p0, p1, r) in self.cols:
            F.col_cyl(self.root, name + "_" + cn, p0, p1, r, segs=10)
        names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
        rnd2 = random.Random(self.seed + 7)
        ph = {b: rnd2.uniform(0, 6.28) for b in names}

        def pose(f, p):
            out = {}
            for b in names:
                a = amp.get(self.kind.get(b, "mass"), 1.0)
                if callable(a):                # özel poz: a(ph, faz) -> (rx, ry, rz)
                    out[b] = a(p, ph[b])
                elif isinstance(a, tuple):      # (genlik, k): k=2 iki kat hızlı
                    out[b] = N.wind_rot(p, a[0], ph[b], a[1], a[1] * 2, 0.3)
                else:
                    out[b] = N.wind_rot(p, a, ph[b], 1, 2, 0.3)
            return out
        if names:
            rig.animate(LOOP, pose)
        t0 = self.g.m0.tris(); t1 = self.g.m1.tris()
        print("TRIS", name, t0, "lod1", t1, flush=True)
        import _cliff_kit as CK
        old = K._cam; K._cam = CK._cam_fit          # dikey sığdırma: uzun ağacın tepesi kırpılmasın
        try:
            A.finish_anim(self.root, name, rig, LOOP, check_frames=[0, 45, 90, 135] if (check and not novideo()) else None, view=frames_view)
        finally:
            K._cam = old
        meshes, anims = F.glb_info(os.path.join(K.OUT_GLB, name + ".glb"))
        vis = sum(v for k, v in meshes.items() if not k.endswith("-colonly") and "_lod1" not in k and not k.endswith("-col"))
        vis += sum(v for k, v in meshes.items() if k.endswith("-col"))
        lod = sum(v for k, v in meshes.items() if "_lod1" in k)
        ncol = sum(1 for k in meshes if k.endswith("-colonly") or k.endswith("-col"))
        print("RESULT %s tris=%d lod1=%d cols=%d anims=%s" % (name, vis, lod, ncol, anims), flush=True)
        for (aim, off, tag, lens) in closeups:
            N.closeup(name, aim, off, tag, lens=lens)
        return t0, t1


def col_mesh(root, name, bm):
    """bmesh -> yalnız çarpışma nesnesi (-colonly)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return K._link(o, root)


def mound(mb, c, R, h, mat, wd, col_fn, rings=6, segs=20, seed=0, z0=-1.5):
    """alçak yumru tepe (kök adası / kaya dibi): merkez c, yarıçap R, tepe h; kenar z0'a iner (su / zemin altı)."""
    c = V(c)
    top = mb.vert(c + V((0, 0, h)), wd, col=col_fn(c + V((0, 0, h)), V((0, 0, 1))))
    prev = None
    for i in range(1, rings + 1):
        t = i / rings
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            k = 1 + 0.18 * noise.noise(V((math.cos(a) * 1.7, math.sin(a) * 1.7, seed)))
            r = R * t * k
            z = z0 + (h - z0) * (1 - t ** 2.2) if t < 1 else z0
            p = c + V((math.cos(a) * r, math.sin(a) * r, z))
            n = V((math.cos(a) * t, math.sin(a) * t, 1.2 - t)).normalized()
            ring.append(mb.vert(p, wd, cn=n, col=col_fn(p, n)))
        if prev is None:
            for s in range(segs):
                mb.face((top, ring[s], ring[(s + 1) % segs]), [(0.5, 0.5), (0, 0), (1, 0)], mat)
        else:
            for s in range(segs):
                s1 = (s + 1) % segs
                mb.face((prev[s], ring[s], ring[s1], prev[s1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)
        prev = ring


def mound_col(root, name, c, R, h, z0=-1.5, segs=12, rings=3, seed=0):
    bm = bmesh.new()
    c = V(c)
    top = bm.verts.new(c + V((0, 0, h)))
    prev = None; rs = []
    for i in range(1, rings + 1):
        t = i / rings
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            k = 1 + 0.18 * noise.noise(V((math.cos(a) * 1.7, math.sin(a) * 1.7, seed)))
            r = R * t * k
            z = z0 + (h - z0) * (1 - t ** 2.2) if t < 1 else z0
            ring.append(bm.verts.new(c + V((math.cos(a) * r, math.sin(a) * r, z))))
        if prev is None:
            for s in range(segs):
                bm.faces.new((top, ring[s], ring[(s + 1) % segs]))
        else:
            for s in range(segs):
                s1 = (s + 1) % segs
                bm.faces.new((prev[s], ring[s], ring[s1], prev[s1]))
        prev = ring
    bm.faces.new(list(reversed(prev)))
    return col_mesh(root, name, bm)


def bark_fn(base_dark=0.6, moss=None, moss_amt=0.0, ground_z=0.8, wet=None):
    """gövde köşe rengi (Gt.bark_colfn ile aynı mantık, + wet: dipte su çizgisi)."""
    f0 = F.bark_col(base_dark, moss, moss_amt, ground_z)
    if wet is None:
        return f0

    def f(q, o, t):
        c = f0(q, o, t)
        if q.z < wet[0]:
            k = wet[1]
            c = tuple(x * k for x in c)
        return c
    return f


def strand_bones(P, prefix, top, length, parent, n=3, kind_prefix="vine", d=V((0, 0, -1))):
    """sarkan zincir: top noktasından d yönünde n kemik; adları döner."""
    names = []
    d = V(d).normalized()
    for k in range(n):
        nm = "%s_%d" % (prefix, k)
        P.bone(nm, V(top) + d * (length * k / n), V(top) + d * (length * (k + 1) / n), names[-1] if names else parent, "%s%d" % (kind_prefix, k))
        names.append(nm)
    return names


def hang_card(mb, p_top, length, width, normal, mat, wfn, col_top, col_bot, segs=4, bend=V((0, 0, 0)), v0=0.0, v1=1.0):
    """dikey sarkan kart şeridi (söğüt dalı / sarmaşık perdesi): p_top'tan aşağı, segs bölüm (kemik zinciriyle bükülür).
    UV: u 0..1 enine, v v1 (üst) -> v0 (alt) - doku dikey (üst = v yüksek değil: PIL'de üst satır = v=1)."""
    n = V(normal).normalized()
    side = n.cross(V((0, 0, 1))).normalized()
    if side.length < 0.5:
        side = V((1, 0, 0))
    prev = None
    for k in range(segs + 1):
        t = k / segs
        p = V(p_top) + V((0, 0, -length * t)) + bend * (t * t)
        col = tuple(a + (b - a) * t for a, b in zip(col_top, col_bot))
        wd = wfn(t)
        a_ = mb.vert(p - side * width / 2, wd, cn=n, col=col)
        b_ = mb.vert(p + side * width / 2, wd, cn=n, col=col)
        vv = v1 - (v1 - v0) * t
        if prev is not None:
            mb.face((prev[0], prev[1], b_, a_), [(0, prev[2]), (1, prev[2]), (1, vv), (0, vv)], mat)
        prev = (a_, b_, vv)


def chain_w(names, t):
    return Gt.chain_w(names, t)


def leaves(P, lumps, mat, card=1.6, card_f=0.5, dens=1.0, tones=(1.0, 0.74, 0.52), dark_lo=0.82, tint=(1.0, 1.0, 1.0),
           flat_bottom=0.97, up_tilt=0.12):
    """Tree.leaves ile aynı: lumps = [(merkez, (rx, ry, rz), kemik)]; komşu kütle içindeki kart üretilmez."""
    ells = [(V(c), r) for (c, r, _) in lumps]
    zs = [V(c).z for c, _, _ in lumps]
    zlo, zhi = min(zs), max(zs)
    for li, (c, r, bn) in enumerate(lumps):
        ravg = (r[0] + r[2]) / 2
        s = max(0.6, min(card, ravg * card_f))
        n = int(dens * 55 * ravg * ravg / (s * s))
        h = (V(c).z - zlo) / max(1.0, zhi - zlo)
        dk = dark_lo + (1 - dark_lo) * h
        P.clump(c, r, n, s, mat, bn, max(8, int(n * 0.13)), dark=dk, tint=tint, tones=tones, inner=(0.66, 0.5), up_tilt=up_tilt,
                flat_bottom=flat_bottom, exclude=[e for k, e in enumerate(ells) if k != li])


def mass(P, c, R, head, parent, nl=3, flat=0.7, lumps=None):
    """Tree.mass gibi: kütle kemiği + çevresinde nl alt yumru; lumps listesine ekler, kemik adını döner."""
    rnd = P.rnd
    bn = "m%d" % len(P.kind)
    P.bone(bn, head, c, parent, "mass")
    lumps.append((V(c), (R, R, R * flat), bn))
    a0 = rnd.uniform(0, 6.28)
    for j in range(nl):
        a = a0 + 2 * math.pi * j / max(1, nl) + rnd.uniform(-0.45, 0.45)
        rr = R * rnd.uniform(0.52, 0.7)
        off = V((math.cos(a), math.sin(a), 0)) * R * rnd.uniform(0.6, 0.85) + V((0, 0, R * flat * rnd.uniform(-0.05, 0.45)))
        lumps.append((V(c) + off, (rr, rr, rr * flat), bn))
    return bn
