"""Dev muhafız (Susanoo) parça takımı: ortak iskelet, ağ yardımcıları, cel malzeme, önizleme, glb çıkışı.
Birim ve eksen OYUN iskeletiyle aynı: +X sol, +Y yukarı, +Z ön, masc_vroid dinlenme pozu (T). Blender'a yazarken (x, -z, y).
Her köşe TEK kemiğe bağlıdır (sert zırh): oyunda tek derili ağ ya da kemik kemik bölünmüş parça olarak kullanılabilir.
Renk pişmez: UV.x = rol / 8, UV.y = ton; oyunda rol -> oyuncunun seçtiği renk."""
import bpy, math, os, sys
from mathutils import Vector as V, Matrix, Quaternion

ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "_tmp", "susanoo_yeni")
for d in ("glb", "blend", "render", "fx"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

ANA, PLAKA, ACIK, KENAR, KOYU, GOZ, KEMIK, KENARK = range(8)
TAS, TASA, TASK, OD1, OD2, OD3, SIM, KARA = range(8, 16)   # yalnız efektler: zemin taşı (oyunda yerin rengi), ateş, şimşek, kara alev (sabit)
EFR = [(.47, .41, .35), (.66, .6, .5), (.2, .16, .15), (1, .95, .55), (1, .56, .12), (.72, .14, .06), (.86, .95, 1), (.07, .04, .1)]
pi = math.pi; TAU = 2 * pi
sin, cos = math.sin, math.cos

# ---------------------------------------------------------------- iskelet (masc_vroid dinlenme pozu)
J = {"Hips": (None, 0, .9945, .0036), "Spine": ("Hips", 0, 1.0521, .0174), "Chest": ("Spine", 0, 1.1771, .0208),
     "UpperChest": ("Chest", 0, 1.2962, .0046), "Neck": ("UpperChest", 0, 1.4426, -.0378), "Head": ("Neck", 0, 1.5344, -.0272)}
_L = {"Shoulder": ("UpperChest", .0248, 1.4132, -.0286), "UpperArm": ("Shoulder", .1489, 1.3955, -.0286), "LowerArm": ("UpperArm", .3687, 1.3955, -.0286),
      "Hand": ("LowerArm", .6185, 1.3955, -.0281),
      "ThumbMetacarpal": ("Hand", .6224, 1.3844, -.0105), "ThumbProximal": ("ThumbMetacarpal", .6616, 1.3821, .023), "ThumbDistal": ("ThumbProximal", .6865, 1.3811, .0426),
      "IndexProximal": ("Hand", .691, 1.4037, -.0064), "IndexIntermediate": ("IndexProximal", .7278, 1.4037, -.0071), "IndexDistal": ("IndexIntermediate", .7504, 1.403, -.008),
      "MiddleProximal": ("Hand", .692, 1.4037, -.0259), "MiddleIntermediate": ("MiddleProximal", .733, 1.4037, -.0259), "MiddleDistal": ("MiddleIntermediate", .7583, 1.4037, -.0259),
      "RingProximal": ("Hand", .6911, 1.4037, -.0432), "RingIntermediate": ("RingProximal", .7292, 1.4037, -.0432), "RingDistal": ("RingIntermediate", .7511, 1.4037, -.0432),
      "LittleProximal": ("Hand", .6861, 1.4037, -.0604), "LittleIntermediate": ("LittleProximal", .7209, 1.4037, -.0604), "LittleDistal": ("LittleIntermediate", .741, 1.4037, -.0604),
      "UpperLeg": ("Hips", .0854, .9505, -.0005), "LowerLeg": ("UpperLeg", .0854, .5621, -.0086), "Foot": ("LowerLeg", .0854, .1064, -.036), "Toes": ("Foot", .0854, .0284, .1011)}
for k, (p, x, y, z) in _L.items():
    for s, sx in (("Left", 1), ("Right", -1)):
        J[s + k] = (p if p in ("UpperChest", "Hips") else s + p, sx * x, y, z)
def jp(n): return V(J[n][1:])
FINGERS = ["Thumb", "Index", "Middle", "Ring", "Little"]


def cr(P, t):
    """Catmull-Rom: t 0..1"""
    n = len(P) - 1
    q = min(max(t, 0), .99999) * n; i = int(q); f = q - i
    a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    if isinstance(b, (int, float)):
        return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * (f * f) + (3 * b - a - 3 * c + d) * (f ** 3))
def lerp(a, b, t): return a + (b - a) * t
def rnd(i, s=0): 
    x = sin(i * 12.9898 + s * 78.233) * 43758.5453
    return x - math.floor(x)


class P:
    """Parça toplayıcı. bone: o an eklenen geometrinin kemiği; mir: sol taraf yazılır, sağa aynalanır"""
    def __init__(s, name, bone="Chest"):
        s.name, s.bone = name, bone
        s.v, s.f, s.r, s.b = [], [], [], []
        s.mir = False
        s.xf = None      # eklenen geometriye uygulanan yer dönüşümü
        s.ref = None     # plakanın dış yüzü bu noktadan UZAĞA bakar (xf öncesi uzayda); None = kemik ekseni

    def _ref(s, m):
        if s.ref is not None: return V(s.ref)
        if s.xf is not None: return V((0, 0, 0))
        k = s.bone.replace("Left", "").replace("Right", "")
        if s.bone.startswith("Left") and k in ("UpperArm", "LowerArm", "UpperLeg", "LowerLeg"):
            a = jp(s.bone); b = jp("Left" + {"UpperArm": "LowerArm", "LowerArm": "Hand", "UpperLeg": "LowerLeg", "LowerLeg": "Foot"}[k])
            t = max(0, min(1, (m - a).dot(b - a) / (b - a).length_squared)); return a.lerp(b, t)
        return V((0, m.y, -.02))

    def _add(s, vs, fs, role, flip=False):
        roles = role if isinstance(role, list) else [role] * len(fs)
        if s.xf is not None: vs = [s.xf @ V(q) for q in vs]
        for sx in ((1, -1) if s.mir else (1,)):
            o = len(s.v)
            bn = s.bone
            if sx < 0 and bn.startswith("Left"): bn = "Right" + bn[4:]
            for q in vs:
                s.v.append((q[0] * sx, q[1], q[2])); s.b.append(bn)
            for f, r in zip(fs, roles):
                g = [o + i for i in f]
                if (sx < 0) != flip: g.reverse()
                s.f.append(g); s.r.append(r)

    # ---- süpürme: kesit halkaları (kapalı), uçları kapalı
    def loft(s, rings, role, cap=True, roles=None, flip=False):
        n = len(rings[0]); vs = [q for r in rings for q in r]; fs = []; rl = []
        for i in range(len(rings) - 1):
            for k in range(n):
                fs.append([i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k]); rl.append(roles(i, k) if roles else role)
        if cap:
            fs.append(list(range(n))[::-1]); rl.append(roles(0, 0) if roles else role)
            fs.append([(len(rings) - 1) * n + k for k in range(n)]); rl.append(roles(len(rings) - 2, 0) if roles else role)
        # yön: ilk halkanın yönüne göre otomatik (hacim işareti)
        vol = 0
        for f in fs:
            a = vs[f[0]]
            for i in range(1, len(f) - 1): vol += V(a).dot(V(vs[f[i]]).cross(V(vs[f[i + 1]])))
        if vol < 0: fs = [f[::-1] for f in fs]
        s._add(vs, fs, rl)

    def tube(s, pts, rad, role, seg=8, sub=3, up=None, roles=None, sq=2.0, smooth=True):
        """Yol boyunca tüp. rad: sayı ya da (en, boy); sq: kesit üssü (2 yuvarlak, 4 köşeli)"""
        pts = [V(p) for p in pts]
        if not isinstance(rad, list): rad = [rad] * len(pts)
        rad = [r if isinstance(r, tuple) else (r, r) for r in rad]
        N = (len(pts) - 1) * sub + 1 if smooth and len(pts) > 2 else len(pts)
        C = [cr(pts, i / (N - 1)) for i in range(N)] if N != len(pts) else pts
        R = [(max(.0004, cr([r[0] for r in rad], i / (N - 1))), max(.0004, cr([r[1] for r in rad], i / (N - 1)))) for i in range(N)] if N != len(pts) else rad
        rings = []; side = None
        for i, c in enumerate(C):
            t = (C[min(N - 1, i + 1)] - C[max(0, i - 1)]).normalized()
            if side is None:
                u = V(up) if up else (V((0, 0, 1)) if abs(t.y) > .9 else V((0, 1, 0)))
                side = t.cross(u).normalized()
            side = (side - t * side.dot(t)).normalized(); w = side.cross(t)
            ring = []
            for k in range(seg):
                a = TAU * (k + .5) / seg; ca, sa = cos(a), sin(a)
                m = (abs(ca) ** sq + abs(sa) ** sq) ** (-1 / sq)
                ring.append(c + side * (ca * m * R[i][0]) + w * (sa * m * R[i][1]))
            rings.append(ring)
        s.loft(rings, role, roles=roles)

    def lathe(s, prof, role, seg=24, o=(0, 0, 0), ax=(0, 1, 0), ref=None, sx=1, sz=1, roles=None, a0=0, wob=None):
        """prof: [(yarıçap, eksen boyu)]; eksen ax"""
        ax = V(ax).normalized(); u = V(ref) if ref else (V((0, 0, 1)) if abs(ax.z) < .9 else V((0, 1, 0)))
        u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u); o = V(o); rings = []
        for r, h in prof:
            rings.append([o + ax * h + w * (sin(TAU * k / seg + a0) * max(r, .0004) * sx * (wob(k, seg) if wob else 1)) + u * (cos(TAU * k / seg + a0) * max(r, .0004) * sz * (wob(k, seg) if wob else 1)) for k in range(seg)])
        s.loft(rings, role, roles=(lambda i, k: roles[i]) if isinstance(roles, list) else roles)

    def sph(s, c, r, role, seg=14, ring=8, ax=(0, 1, 0)):
        r = V((r, r, r)) if isinstance(r, (int, float)) else V(r)
        rings = [[V(c) + V((r.x * sin(pi * i / ring) * cos(TAU * k / seg), -r.y * cos(pi * i / ring), r.z * sin(pi * i / ring) * sin(TAU * k / seg))) for k in range(seg)] for i in range(1, ring)]
        s.loft(rings, role)

    def plate(s, fn, nu, nv, th, role, trim=None, tw=.12, lift=.35, trims="udlr", back=None, row=None):
        """Kalın kavisli zırh plakası: fn(u,v)->Vector orta yüzey (u,v 0..1). Kenarda kabarık şerit (trim), arka yüz koyu.
        row(i,j): iç hücre rolü"""
        us = [0] + ([tw] if trim is not None and "l" in trims else []) + [lerp(tw if trim is not None and "l" in trims else 0, 1 - (tw if trim is not None and "r" in trims else 0), i / nu) for i in range(1, nu)] + ([1 - tw] if trim is not None and "r" in trims else []) + [1]
        twv = tw
        vs_ = [0] + ([twv] if trim is not None and "u" in trims else []) + [lerp(twv if trim is not None and "u" in trims else 0, 1 - (twv if trim is not None and "d" in trims else 0), i / nv) for i in range(1, nv)] + ([1 - twv] if trim is not None and "d" in trims else []) + [1]
        NU, NV = len(us), len(vs_)
        def nrm(u, v):
            e = .01
            a = V(fn(min(1, u + e), v)) - V(fn(max(0, u - e), v)); b = V(fn(u, min(1, v + e))) - V(fn(u, max(0, v - e)))
            n = a.cross(b)
            return n.normalized() if n.length > 1e-12 else V((0, 0, 1))
        G = []; m_ = V(fn(.5, .5)); inv = nrm(.5, .5).dot(m_ - s._ref(m_)) < 0
        for v in vs_:
            for u in us: G.append((V(fn(u, v)), nrm(u, v) * (-1 if inv else 1)))
        F, B_ = [], []
        for p, n in G: F.append(p + n * th * .5); B_.append(p - n * th * .5)
        vv = F + B_; o = len(F); fs, rl = [], []
        def istrim(i, j):
            if trim is None: return False
            return (("l" in trims and i == 0) or ("r" in trims and i == NU - 2) or ("u" in trims and j == 0) or ("d" in trims and j == NV - 2))
        # kabarık kenar: kenar hücreleri ayrı köşelerle yükseltilir
        ev = []
        for j in range(NV - 1):
            for i in range(NU - 1):
                a, b, c, d = j * NU + i, j * NU + i + 1, (j + 1) * NU + i + 1, (j + 1) * NU + i
                if istrim(i, j):
                    q = [len(vv) + k for k in range(4)]
                    vv += [G[k][0] + G[k][1] * th * (.5 + lift) for k in (a, b, c, d)]
                    fs.append(q); rl.append(trim)
                    for (m, n_, i2, j2) in ((0, 1, i, j - 1), (1, 2, i + 1, j), (2, 3, i, j + 1), (3, 0, i - 1, j)):
                        out = i2 < 0 or j2 < 0 or i2 > NU - 2 or j2 > NV - 2
                        if out or not istrim(i2, j2):
                            lo = (a, b, c, d)
                            fs.append([q[n_], q[m], lo[m], lo[n_]]); rl.append(trim)
                else:
                    fs.append([a, b, c, d]); rl.append(row(i, j) if row else role)
                fs.append([o + d, o + c, o + b, o + a]); rl.append(KOYU if back is None else back)
        ed = [[j * NU + i for i, j in e] for e in ([(i, 0) for i in range(NU)], [(NU - 1, j) for j in range(NV)], [(i, NV - 1) for i in range(NU)][::-1], [(0, j) for j in range(NV)][::-1])]
        for e in ed:
            for a, b in zip(e, e[1:]):
                fs.append([b, a, o + a, o + b]); rl.append(trim if trim is not None else role)
        s._add(vv, fs, rl, flip=inv)

    def slab(s, ol, th, role, xf=None, edge=None, bev=.25, inset=None):
        """2B dış çizgi (x,y saat yönü tersine, yıldız-dışbükey olması gerekmez; merkezden kapatılır) -> kalın levha, pahlı kenar"""
        A = sum(ol[i][0] * ol[(i + 1) % len(ol)][1] - ol[(i + 1) % len(ol)][0] * ol[i][1] for i in range(len(ol)))
        if A < 0: ol = ol[::-1]
        n = len(ol); xf = xf or Matrix.Identity(4); edge = role if edge is None else edge
        b = th * bev if inset is None else inset
        def off(d):
            out = []
            for i in range(n):
                a, c, e = V((*ol[i - 1], 0)), V((*ol[i], 0)), V((*ol[(i + 1) % n], 0))
                n1 = (c - a).normalized(); n2 = (e - c).normalized()
                n1 = V((-n1.y, n1.x, 0)); n2 = V((-n2.y, n2.x, 0)); m = (n1 + n2)
                m = m.normalized() / max(.5, m.normalized().dot(n1)) if m.length > 1e-6 else n1
                out.append(c + m * d)
            return out
        a, c = off(b), off(0)
        L = [[q + V((0, 0, -th / 2)) for q in a], [q + V((0, 0, -th / 2 + min(b, th * .3))) for q in c], [q + V((0, 0, th / 2 - min(b, th * .3))) for q in c], [q + V((0, 0, th / 2)) for q in a]]
        vs = [xf @ q for l in L for q in l]; fs, rl = [], []
        for i in range(3):
            for k in range(n): fs.append([i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k]); rl.append(edge)
        from mathutils.geometry import tessellate_polygon
        for t in tessellate_polygon([[V((q.x, q.y, 0)) for q in a]]):
            t = list(t)
            q0, q1, q2 = a[t[0]], a[t[1]], a[t[2]]
            if (q1 - q0).cross(q2 - q0).z < 0: t = t[::-1]
            fs.append([3 * n + i for i in t]); rl.append(role); fs.append([i for i in t[::-1]]); rl.append(role)
        s._add(vs, fs, rl, flip=xf.determinant() < 0)

    def box(s, c, sz, role, xf=None, edge=None, bev=.12):
        m = (xf or Matrix.Identity(4)) @ Matrix.Translation(V(c))
        x, y, z = sz[0] / 2, sz[1] / 2, sz[2]
        s.slab([(-x, -y), (x, -y), (x, y), (-x, y)], z, role, m, edge, inset=min(sz) * bev)

    def spike(s, base, d, L, r, role, bend=(0, 0, 0), flat=1.0, seg=6, tip=None, up=None):
        d = V(d).normalized(); base = V(base); bend = V(bend)
        pts = [base + d * L * t + bend * L * t * t for t in (0, .3, .6, .85, 1)]
        rd = [(r * flat * k, r * k) for k in (1, .8, .52, .22, .01)]
        n = 4 * 2
        s.tube(pts, rd, role, seg, 2, up=up, roles=(lambda i, k: tip if i >= n * .55 else role) if tip is not None else None)

    def rope(s, pts, r, role, role2, turns=10, seg=9, sub=6):
        """Burgulu halat: üç kordonun kabarttığı döner kesit"""
        pts = [V(p) for p in pts]; N = (len(pts) - 1) * sub + 1; C = [cr(pts, i / (N - 1)) for i in range(N)]
        rings = []; side = None
        for i, c in enumerate(C):
            t = (C[min(N - 1, i + 1)] - C[max(0, i - 1)]).normalized()
            if side is None: side = t.cross(V((0, 0, 1)) if abs(t.z) < .8 else V((0, 1, 0))).normalized()
            side = (side - t * side.dot(t)).normalized(); w = side.cross(t); ph = turns * TAU * i / (N - 1) / 3
            rings.append([c + (side * cos(TAU * k / seg + ph) + w * sin(TAU * k / seg + ph)) * r * (1.12 if k % 3 else .74) for k in range(seg)])
        s.loft(rings, role, roles=lambda i, k: role2 if k // 3 == 0 else role)

    def ring(s, c, R, r, role, ax=(0, 1, 0), seg=28, rs=6, sx=1, sz=1, a0=0, a1=TAU, sq=2):
        ax = V(ax).normalized(); u = V((0, 0, 1)) if abs(ax.z) < .9 else V((0, 1, 0)); u = (u - ax * u.dot(ax)).normalized(); w = ax.cross(u); r = r if isinstance(r, tuple) else (r, r)
        full = a1 - a0 >= TAU - 1e-4; rings = []
        for i in range(seg + (0 if full else 1)):
            a = lerp(a0, a1, i / seg); d = w * sin(a) * sx + u * cos(a) * sz; ce = V(c) + d * R; dn = d.normalized()
            rings.append([ce + dn * cos(TAU * (k + .5) / rs) * r[0] + ax * sin(TAU * (k + .5) / rs) * r[1] for k in range(rs)])
        if full: rings.append(rings[0]); s.loft(rings, role, cap=False)
        else: s.loft(rings, role)

    def tris(s): return sum(len(f) - 2 for f in s.f)

    def obj(s, col=None, arm=None, smooth=38):
        me = bpy.data.meshes.new(s.name)
        me.from_pydata([(x, -z, y) for x, y, z in s.v], [], s.f)
        uv = me.uv_layers.new(name="Rol")
        for p, r in zip(me.polygons, s.r):
            for li in p.loop_indices: uv.data[li].uv = ((r + .5) / 8, .5)
            p.use_smooth = True
        o = bpy.data.objects.new(s.name, me)
        (col or bpy.context.scene.collection).objects.link(o)
        idx = {}
        for i, b in enumerate(s.b): idx.setdefault(b, []).append(i)
        for b, l in idx.items(): o.vertex_groups.new(name=b).add(l, 1, "REPLACE")
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.set_sharp_from_angle(angle=math.radians(smooth))
        me.materials.append(mat())
        if arm:
            o.parent = arm; m = o.modifiers.new("Iskelet", "ARMATURE"); m.object = arm
        return o


# ---------------------------------------------------------------- malzeme (önizleme; oyunda susanoo_cel.gdshader)
PAL = {"ana": (.45, .22, .85), "kenar": (1, .75, .25)}
def lin(c): return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def mixc(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))
def lum(c): return .3 * c[0] + .59 * c[1] + .11 * c[2]
def roles(ana, kenar):
    """susanoo_cel.gdshader ile AYNI türetme: yalnız oyuncunun iki rengi (color, rim_color); göz bugünkü sabit sarı"""
    W, K = (1, 1, 1), (.03, .02, .05)
    a = mixc(ana, W, max(0, .16 - lum(ana)) * 1.3)                  # çok koyu renkte bantlar seçilsin
    r = mixc(tuple(min(1, x * 1.18) for x in kenar), W, .10 + max(0, .3 - lum(kenar)) * .9)
    d = abs(a[0] - r[0]) + abs(a[1] - r[1]) + abs(a[2] - r[2])
    if d < .45: r = mixc(r, W, .5) if lum(a) < .7 else mixc(r, K, .42)   # iki renk aynıysa (kenar seçilmemişse) süs açık / çok açık gövdede koyu ton
    return [a, mixc(a, K, .36), mixc(a, W, .42), r, mixc(a, K, .82), (1, .92, .45), mixc(r, W, .55), mixc(r, K, .40)]
def set_palette(ana, kenar):
    im = bpy.data.images.get("palet") or bpy.data.images.new("palet", 16, 1)
    im.colorspace_settings.name = "sRGB"
    im.pixels = [x for c in roles(ana, kenar) + EFR for x in (*c, 1)]
    im.update(); im.pack()
def mat():
    m = bpy.data.materials.get("SUS_cel")
    if m: return m
    if not bpy.data.images.get("palet"): set_palette(PAL["ana"], PAL["kenar"])
    m = bpy.data.materials.new("SUS_cel"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images["palet"]; tx.interpolation = "Closest"
    df = N("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (1, 1, 1, 1); s2 = N("ShaderNodeShaderToRGB"); L(df.outputs[0], s2.inputs[0])
    rp = N("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; e = rp.color_ramp.elements
    e[0].position = 0; e[0].color = (.2, .17, .3, 1); e[1].position = .16; e[1].color = (.5, .47, .6, 1); q = e.new(.5); q.color = (1, 1, 1, 1)
    L(s2.outputs[0], rp.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
    L(tx.outputs[0], mx.inputs[6]); L(rp.outputs[0], mx.inputs[7])
    # göz rolü ışıktan bağımsız
    uv = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0]); hf = N("ShaderNodeVectorMath"); hf.operation = "MULTIPLY"; hf.inputs[1].default_value = (.5, 1, 1); L(uv.outputs[0], hf.inputs[0]); L(hf.outputs[0], tx.inputs[0])
    cm = N("ShaderNodeMath"); cm.operation = "COMPARE"; cm.inputs[1].default_value = (GOZ + .5) / 8; cm.inputs[2].default_value = .03; L(sp.outputs[0], cm.inputs[0])
    m2 = N("ShaderNodeMix"); m2.data_type = "RGBA"; L(cm.outputs[0], m2.inputs[0]); L(mx.outputs[2], m2.inputs[6]); L(tx.outputs[0], m2.inputs[7])
    em = N("ShaderNodeEmission"); L(m2.outputs[2], em.inputs[0]); ou = N("ShaderNodeOutputMaterial"); L(em.outputs[0], ou.inputs[0])
    return m
def ink():
    m = bpy.data.materials.get("SUS_kontur")
    if m: return m
    m = bpy.data.materials.new("SUS_kontur"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (.006, .004, .012, 1); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ou.inputs[0])
    m.use_backface_culling = True; return m
def outline(o, w):
    if len(o.data.materials) < 2: o.data.materials.append(ink())
    m = o.modifiers.new("Kontur", "SOLIDIFY"); m.thickness = -w; m.offset = -1; m.use_flip_normals = True; m.material_offset = 1; m.use_rim = False
    m.thickness = w; m.offset = 1


def armature():
    ar = bpy.data.armatures.new("Iskelet"); o = bpy.data.objects.new("Iskelet", ar); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
    ch = {}
    for n, j in J.items(): ch.setdefault(j[0], []).append(n)
    for n, j in J.items():
        b = ar.edit_bones.new(n); b.head = (j[1], -j[3], j[2]); b.tail = (j[1], -j[3], j[2] + .04)   # hepsi dik: yerel eksen = dünya ekseni
        b.roll = 0
        if j[0]: b.parent = ar.edit_bones[j[0]]
    bpy.ops.object.mode_set(mode="OBJECT"); return o


GROW = {"LeftShoulder": 1.32, "RightShoulder": 1.32, "LeftHand": 1.3, "RightHand": 1.3, "Head": .95}   # susanoo.gd build() ile aynı
def pose(arm, rots, grow=GROW):
    """rots: kemik -> [(eksen oyun uzayında, derece), ...] sırayla (ebeveyn uzayında)"""
    for b in arm.pose.bones: b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1); b.location = (0, 0, 0)
    for n, k in grow.items(): arm.pose.bones[n].scale = (k,) * 3
    for n, l in rots.items():
        q = Quaternion()
        for ax, dg in l: q = Quaternion(V((ax[0], ax[1], ax[2])), math.radians(dg)) @ q
        # kemik yerel ekseni: Blender dik kemikte yerel y = dünya z(yukarı), yerel x = dünya x, yerel z = -dünya y = ön
        arm.pose.bones[n].rotation_quaternion = q
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def curl(side, k=1.0):
    sx = 1 if side == "Left" else -1; d = {}
    for f in FINGERS[1:]:
        for sg, a in (("Proximal", 78), ("Intermediate", 82), ("Distal", 55)): d[side + f + sg] = [(Z, -sx * a * k)]
    d[side + "ThumbProximal"] = [(Y, sx * -20 * k), (Z, -sx * 30 * k)]; d[side + "ThumbDistal"] = [(Y, -sx * -30 * k)]
    return d
def idle():
    d = {"LeftUpperArm": [(Z, -58), (Y, -12)], "RightUpperArm": [(Z, 58), (Y, 12)], "LeftLowerArm": [(Y, -28)], "RightLowerArm": [(Y, 42)],
         "LeftUpperLeg": [(Z, 7)], "RightUpperLeg": [(Z, -7)], "LeftFoot": [(Z, -7)], "RightFoot": [(Z, 7)]}
    d.update(curl("Right")); d.update(curl("Left", .3)); return d


# ---------------------------------------------------------------- sahne / çizim
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = False; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.0, .0, .0, 1)
    sc.eevee.use_shadows = False
    for n, e, r in (("gunes", 2.7, (52, 0, 32)), ("arka", .7, (60, 0, 205))):
        l = bpy.data.lights.new(n, "SUN"); l.energy = e; lo = bpy.data.objects.new(n, l); lo.rotation_euler = [math.radians(a) for a in r]; sc.collection.objects.link(lo)
    c = bpy.data.cameras.new("k"); c.type = "ORTHO"; co = bpy.data.objects.new("k", c); sc.collection.objects.link(co); sc.camera = co
    return sc
def shot(path, tgt=(0, .95, 0), size=2.2, yaw=0, pitch=4, res=(700, 900), bg=(.62, .70, .74)):
    """yaw 0 = önden (oyun +Z tarafı), 90 = soldan, 180 = arkadan"""
    sc = bpy.context.scene; co = sc.camera; co.data.ortho_scale = size; co.data.clip_end = 500; co.data.clip_start = .01
    y, p = math.radians(yaw), math.radians(pitch); d = V((sin(y) * cos(p), -cos(y) * cos(p), sin(p))); t = V((tgt[0], -tgt[2], tgt[1]))
    co.location = t + d * 40; co.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); co.data.sensor_fit = "VERTICAL"
    # zemin rengi: dünya yalnız kameraya
    w = sc.world.node_tree
    if not w.nodes.get("LP"):
        lp = w.nodes.new("ShaderNodeLightPath"); lp.name = "LP"; b2 = w.nodes.new("ShaderNodeBackground"); b2.name = "BG2"; mx = w.nodes.new("ShaderNodeMixShader")
        w.links.new(lp.outputs[0], mx.inputs[0]); w.links.new(w.nodes["Background"].outputs[0], mx.inputs[1]); w.links.new(b2.outputs[0], mx.inputs[2]); w.links.new(mx.outputs[0], w.nodes["World Output"].inputs[0])
    w.nodes["BG2"].inputs[0].default_value = (*lin(bg), 1)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def sheet(paths, out, cols=4):
    import numpy as np
    ims = []
    for p in paths:
        i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, dtype=np.float32); i.pixels.foreach_get(a); ims.append(a.reshape(h, w, 4)); bpy.data.images.remove(i)
    h, w = ims[0].shape[:2]; rows = -(-len(ims) // cols); A = np.ones((rows * h, cols * w, 4), np.float32)
    for k, a in enumerate(ims): r, c = divmod(k, cols); A[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = a
    o = bpy.data.images.new("s", cols * w, rows * h); o.pixels.foreach_set(A.ravel()); o.filepath_raw = out; o.file_format = "PNG" if out.endswith("png") else "JPEG"; o.save(); bpy.data.images.remove(o)
def export(objs, arm, name):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs:
        for m in list(o.modifiers):
            if m.type != "ARMATURE": o.modifiers.remove(m)
        while len(o.data.materials) > 1: o.data.materials.pop()
        o.select_set(True)
    if arm: arm.select_set(True); pose(arm, {}, {})
    p = os.path.join(OUT, "glb", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_yup=True, export_animations=False, export_materials="PLACEHOLDER", export_skins=bool(arm), export_apply=False, export_def_bones=False)
    return p
