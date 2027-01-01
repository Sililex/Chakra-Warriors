"""Büyük yer şekli modülleri (10_ASSET_LISTESI §N): yar duvarı modülleri (biyoma göre 4 tür x 3, yan yana döşenebilir),
mağara ağzı (biyoma göre 6 + maden), moloz / talus setleri.

Kaynak (_tmp/plan_ref/*.jpg + refs/atmosphere): anime arka plan kayası = geniş DÜZ yüzler + net kenar + 3 ton cel
(üst açık / yan orta / alt koyu), az ama okunur koyu çatlak çizgisi. Suna: düz tepeli, kat kat kızıl-okr kumtaşı, sert
katman çıkıntı, yumuşak katman içe oyuk (rüzgâr). Iwa: gri granit, dikey levhalar, sivri tepeler. Kumo: açık bej-gri,
yuvarlak aşınmış yastık katmanlar + dikey oluklar. Kiri / Yu: koyu sütunlu bazalt, yosunlu raflar.

Yar duvarı geometrisi: tek kapalı katı. Her X sütununda bir profil çizgisi (ön yüz alttan üste, düz tepe, arka yüz, taban)
X boyunca süpürülür. Ön yüz derinliği d(x, z): katman tablosu (stil ortak) + değişkene özgü levha / çatlak / çıkıntı.
Katman sınırında iki satır (0,03 m arayla) farklı derinlikte -> yatay RAF (yürünebilir). Levha ekleminde iki sütun -> dik
basamak yüzü. Döşenebilirlik: |x| W/2'ye yaklaşınca (son 6 m) derinlik stilin ortak kenar profiline karışır; bütün
değişkenlerin sol / sağ kesiti birebir aynı, yan yana konunca dikiş yok. Çarpışma = görselin kendisi (-col).
Yön: ön yüz -Y'ye bakar (Godot +Z), orijin = ön yüz dibi ortası (z=0 zemin), taban -3 m'ye gömülü.
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import asset_kit as K
import _flora_kit as F
import _nature as N

V = Vector
LIGHT = V((-0.45, -0.65, 0.62)).normalized()


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mul(c, k):
    """ton çarpanı; 1'i aşınca kanal kanal kırpmak yerine bütün rengi ölçekler (ton / doygunluk korunur)."""
    r = [max(0.0, x * k) for x in c]
    m = max(r)
    if m > 1.0:
        r = [x / m for x in r]
    return tuple(r)


def mixc(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def shade(n, up=1.10, hi=1.0, mid=0.86, lo=0.72, down=0.58):
    """3 ton cel: ışığa bakan / yan / gölge; üst ve alt ayrı."""
    if n.z > 0.62:
        return up
    if n.z < -0.45:
        return down
    l = n.dot(LIGHT)
    return hi if l > 0.22 else (mid if l > -0.12 else lo)


def shade_facet(n, up=1.08, down=0.70, steps=((0.62, 1.04), (0.42, 0.93), (0.15, 0.81), (-9, 0.69))):
    """büyük düz yüzler için 4 ton (ışığa dönen yüz açık, dönmeyen koyu) -> düzlemler okunur."""
    if n.z > 0.62:
        return up
    if n.z < -0.45:
        return down
    l = n.dot(LIGHT)
    for t, v in steps:
        if l > t:
            return v
    return steps[-1][1]


def shade_soft(n):
    """yuvarlak aşınmış kaya: yumuşak geçişli ton (dama deseni yok), alt yüzler çok koyulmaz."""
    l = n.dot(LIGHT)
    return 0.76 + 0.30 * ss(-0.35, 0.65, l) + 0.06 * ss(0.5, 0.9, n.z)


def h01(*a):
    """deterministik 0-1 karma."""
    x = math.sin(sum(v * k for v, k in zip(a, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453
    return x - math.floor(x)


# =========================================================================================== yar duvarı
class Wall:
    def __init__(self, W, H, D, seed, vseed, bottom=-3.0, dx=1.2, dz=2.2, edge=6.0, slope=0.0, noise_amp=0.2):
        self.W, self.H, self.D, self.bottom = W, H, D, bottom
        self.seed, self.vseed = seed, vseed
        self.dx, self.dz, self.edge, self.slope, self.noise_amp = dx, dz, edge, slope, noise_amp
        self.bands = []      # dict z0 z1 kind amp off col ax
        self.joints = []     # levha sınırları (x)
        self.slab = []       # levha ofsetleri (len joints+1), her biri katmana göre liste ya da sayı
        self.cracks = []     # dict x w dep z0 z1
        self.feats = []      # f(x, z) -> derinlik eki (yalnız orta bölge)
        self.extra_x = []    # ek korunan sütunlar
        self.extra_z = []
        self.zscale = None
        self.warp = None     # f(x) -> katman eğilmesi (m); kenarda ve tepe / tabanda sıfır   # f(x) -> tepe ölçeği (mağara kayalığında omuzlar alçalır)

    # ---- katman tablosu (stil ortak): steps = katman tabanında bir alttakine göre geri çekilme (m, + içeri)
    def set_bands(self, spec):
        """spec: [(kalınlık, tür, genlik, geri_çekilme, renk, x_değişim)] alttan üste. İlk katman bottom'dan başlar."""
        z = self.bottom
        off = 0.0
        for th, kind, amp, step, col, ax in spec:
            off += step
            self.bands.append(dict(z0=z, z1=z + th, kind=kind, amp=amp, off=off, col=col, ax=ax))
            z += th
        self.bands[-1]["z1"] = self.H   # son katman tepeye kadar

    def band_of(self, z):
        for k, b in enumerate(self.bands):
            if z <= b["z1"] + 0.015:
                return k, b
        return len(self.bands) - 1, self.bands[-1]

    def slab_of(self, x):
        for j, xj in enumerate(self.joints):
            if x <= xj + 0.015:
                return j
        return len(self.joints)

    @staticmethod
    def prof(kind, t, amp):
        if kind == "soft":       # rüzgâr oyuğu: ortası içe
            return amp * math.sin(math.pi * t) ** 0.7
        if kind == "hard":       # sert: dolgun yuvarlatılmış blok (alt / üst kenar aşınmış), yüzü düz
            return -amp * math.sin(math.pi * t) ** 0.3
        if kind == "block":      # sert: düz yüz, alt / üst kenarda pah (keskin düzlemler)
            return -amp * min(1.0, t / 0.14, (1 - t) / 0.10)
        if kind == "pillow":     # yuvarlak yastık: ortası dışa
            return -amp * math.sin(math.pi * t) ** 0.8
        if kind == "lean":       # geriye yatık düz yüz
            return amp * t
        return 0.0

    def edge_w(self, x):
        if self.edge <= 0.05:
            return 0.0
        return ss(self.W / 2 - self.edge, self.W / 2 - 0.4, abs(x))

    def depth(self, x, z):
        k, b = self.band_of(z)
        t = max(0.0, min(1.0, (z - b["z0"]) / max(0.01, b["z1"] - b["z0"])))
        d = b["off"] + self.prof(b["kind"], t, b["amp"]) + self.slope * (z - self.bottom)
        e = self.edge_w(x)
        if e < 1.0:
            c = b["ax"] * noise.noise(V((x * 0.055, k * 1.37 + self.vseed * 3.1, 0.5)))
            if self.joints:
                j = self.slab_of(x)
                s = self.slab[j]
                c += s[k % len(s)] if isinstance(s, (list, tuple)) else s
            for cr in self.cracks:
                u = abs(x - cr["x"]) / cr["w"]
                if u < 1.0 and cr["z0"] < z < cr["z1"]:
                    taper = ss(cr["z0"], cr["z0"] + 3, z) * (1 - ss(cr["z1"] - 3, cr["z1"], z))
                    c += cr["dep"] * (1 - u) * taper
            for f in self.feats:
                c += f(x, z)
            c += self.noise_amp * noise.noise(V((x * 0.37, z * 0.33, self.vseed * 1.7)))
            d += (1 - e) * c
        return d

    def dzw(self, x, z):
        if self.warp is None or not (self.bottom < z < self.H):
            return 0.0
        g = math.sin(math.pi * (z - self.bottom) / (self.H - self.bottom)) ** 0.5
        return self.warp(x) * (1 - self.edge_w(x)) * g

    def xs(self):
        prot = []
        for xj in self.joints:
            prot += [xj, xj + 0.03]
        for cr in self.cracks:
            prot += [cr["x"] - cr["w"], cr["x"], cr["x"] + cr["w"]]
        prot += self.extra_x
        prot = [x for x in prot if -self.W / 2 + 0.3 < x < self.W / 2 - 0.3]
        out = list(prot)
        n = int(round(self.W / self.dx))
        for i in range(n + 1):
            x = -self.W / 2 + self.W * i / n
            if i in (0, n) or all(abs(x - p) > 0.45 for p in prot):
                out.append(x)
        return sorted(set(round(x, 4) for x in out))

    def zs(self):
        prot = []
        for b in self.bands[:-1]:
            prot += [b["z1"], b["z1"] + 0.03]
        prot += self.extra_z
        out = list(prot) + [self.bottom, self.H]
        for b in self.bands:
            h = b["z1"] - b["z0"]
            n = max(1, int(round(h / self.dz)))
            for i in range(1, n):
                z = b["z0"] + 0.03 + (h - 0.03) * i / n
                if all(abs(z - p) > 0.3 for p in prot):
                    out.append(z)
        return sorted(set(round(z, 4) for z in out))

    def build_bm(self):
        """süpürülmüş profil katısı."""
        xs, zs = self.xs(), self.zs()
        bm = bmesh.new()
        cols = []
        for x in xs:
            prof = [V((x, self.depth(x, z), z + self.dzw(x, z))) for z in zs]
            prof.append(V((x, self.D, self.H)))
            prof.append(V((x, self.D, self.bottom)))
            if self.zscale is not None:
                k = self.zscale(x)
                for p in prof:
                    if p.z > 0:
                        p.z *= k
            cols.append([bm.verts.new(p) for p in prof])
        m = len(cols[0])
        for i in range(len(cols) - 1):
            a, b = cols[i], cols[i + 1]
            for k in range(m):
                l = (k + 1) % m
                bm.faces.new([a[k], b[k], b[l], a[l]])
        bm.faces.new(cols[0])
        bm.faces.new(cols[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    def color(self, base_fn, top_col, ledge_col=None, crack_k=0.55, ao=(0.0, 8.0, 0.82), soft_tone=0.8, shade_fn=None):
        """yüz rengi işlevi: base_fn(k, band, c) -> renk; üst düzlük top_col; raf ledge_col."""
        def fn(c, n):
            c = V((c.x, c.y, c.z - self.dzw(c.x, c.z)))
            k, b = self.band_of(c.z)
            col = base_fn(k, b, c)
            if n.z > 0.62:
                if c.z > self.H - 0.2 and c.y > 0.5:
                    return (0, mul(top_col, 1.0))
                if ledge_col is not None:
                    col = ledge_col(k, b, c) if callable(ledge_col) else ledge_col
            s = (shade_fn or shade)(n)
            if b["kind"] == "soft" and n.z <= 0.62:     # oyuk katman: tek gölge tonu (dama deseni yok)
                s = min(s, soft_tone)
            for cr in self.cracks:
                if abs(c.x - cr["x"]) < cr["w"] * 0.45 and cr["z0"] + 2 < c.z < cr["z1"] - 2 and self.edge_w(c.x) < 0.5:
                    s *= crack_k
            s *= ao[2] + (1 - ao[2]) * ss(ao[0], ao[1], c.z)
            return (0, mul(col, s))
        return fn


def wall_obj(root, name, wall, mat, fn, tile=6.0, smooth=False):
    bm = wall.build_bm()
    return F.bm_obj(root, name, bm, [mat], fn, tile=tile, smooth=smooth, suffix="-col")


def rock_piece(root, name, size, seed, loc, rot_z, mat, fn, cuts=7, sub=2, amp=0.22, flare=1.18, bury=0.16,
               smooth=False, col=True, tile=4.0, lip=0.05, nscale=1.7, tilt=None):
    bm = F.rock_bm(size, seed, cuts=cuts, sub=sub, amp=amp, lip=lip, flare=flare, bury=bury, nscale=nscale)
    if tilt is not None:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=tilt, verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=V(loc), verts=bm.verts)
    return F.bm_obj(root, name, bm, [mat], fn, tile=tile, smooth=smooth, suffix="-col" if col else "")


def hex_prism(bm, c, r, z0, z1, rot=0.0, top_tilt=(0.0, 0.0)):
    """altıgen sütun (bazalt): taban z0, tepe z1 (+ hafif eğik tepe)."""
    lo, hi = [], []
    for s in range(6):
        a = rot + math.pi / 3 * s
        x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
        lo.append(bm.verts.new((x, y, z0)))
        hi.append(bm.verts.new((x, y, z1 + top_tilt[0] * (x - c[0]) + top_tilt[1] * (y - c[1]))))
    for s in range(6):
        t = (s + 1) % 6
        bm.faces.new([lo[s], lo[t], hi[t], hi[s]])
    bm.faces.new(hi)
    bm.faces.new(lo[::-1])


def pine_small(root, name, base, h, rnd, mat, lean=V((0, 0, 0))):
    """yar çatlağında cılız çam: gövde + 3-4 yassı katmanlı koni (anime arka plan çamı), düz gölge."""
    bm = bmesh.new()
    top = V(base) + V((0, 0, h)) + lean
    tr = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=h * 0.035, radius2=h * 0.012, depth=h * 0.9)
    vs = tr["verts"]
    bmesh.ops.translate(bm, vec=(0, 0, h * 0.45), verts=vs)
    tiers = rnd.choice((3, 4))
    for i in range(tiers):
        f = i / tiers
        z = h * (0.32 + 0.6 * f)
        r = h * (0.34 - 0.22 * f) * rnd.uniform(0.85, 1.1)
        cn = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r * 0.08, depth=h * 0.3)
        bmesh.ops.translate(bm, vec=(0, 0, z), verts=cn["verts"])
    for v in bm.verts:   # gövde eğimi (rüzgâr / yardan dışa)
        t = v.co.z / h
        v.co += lean * t * t
    bmesh.ops.translate(bm, vec=V(base), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    trunk = (0.36, 0.26, 0.20); leaf = (0.22, 0.38, 0.27)

    def fn(c, n):
        rr = math.hypot(c.x - base[0] - lean.x * ((c.z - base[2]) / h) ** 2, c.y - base[1] - lean.y * ((c.z - base[2]) / h) ** 2)
        is_trunk = rr < h * 0.05
        col = trunk if is_trunk else leaf
        return (0, mul(col, shade(n, up=1.25, hi=1.08, mid=0.9, lo=0.72, down=0.55)))
    return F.bm_obj(root, name, bm, [mat], fn, tile=2.0)


def ray_down(bvh, x, y, z_from, z_min=-50):
    hit = bvh.ray_cast(V((x, y, z_from)), V((0, 0, -1)), z_from - z_min)
    return hit


def bvh_of(objs):
    bm = bmesh.new()
    for o in objs:
        me = o.data
        tmp = bmesh.new(); tmp.from_mesh(me)
        bmesh.ops.transform(tmp, matrix=o.matrix_world, verts=tmp.verts)
        m2 = bpy.data.meshes.new("_b"); tmp.to_mesh(m2); tmp.free()
        bm.from_mesh(m2); bpy.data.meshes.remove(m2)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


# =========================================================================================== mağara
class Tunnel:
    """kapalı tünel katısı: Y boyunca kesitler. sec(t) -> [(x, z)] saat yönü tersine (önden bakınca), taban düz."""
    def __init__(self, y0, y1, n, sec_fn, path_x=lambda t: 0.0, floor_z=lambda t: 0.0):
        self.y0, self.y1, self.n, self.sec_fn, self.path_x, self.floor_z = y0, y1, n, sec_fn, path_x, floor_z

    def bm(self):
        bm = bmesh.new()
        rings = []
        for i in range(self.n + 1):
            t = i / self.n
            y = self.y0 + (self.y1 - self.y0) * t
            px, fz = self.path_x(t), self.floor_z(t)
            rings.append([bm.verts.new((px + x, y, fz + z)) for x, z in self.sec_fn(t)])
        m = len(rings[0])
        for i in range(self.n):
            a, b = rings[i], rings[i + 1]
            for k in range(m):
                l = (k + 1) % m
                bm.faces.new([a[k], a[l], b[l], b[k]])
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm


def arch_section(w, h, rnd_seed, n=14, floor_w=0.8, jag=0.12, flat_floor=True, ledge=None, floor_drop=0.0):
    """mağara kesiti: düz taban (floor_w x w), yan duvarlar hafif şişkin, düzensiz kemer tavan.
    ledge=(x_from, z) sağ duvarda raf (yarı su altı deniz mağarası). floor_drop: taban bu kadar aşağıda (su altı)."""
    pts = []
    hw = w / 2
    fz = -floor_drop
    if ledge is None:
        pts.append((-hw * floor_w, fz)); pts.append((hw * floor_w, fz))
    else:
        lx, lz = ledge
        pts.append((-hw * floor_w, fz)); pts.append((lx - 0.4, fz)); pts.append((lx, lz)); pts.append((hw * 0.98, lz))
    for k in range(1, n):
        a = math.pi * k / n          # 0 sağ -> pi sol
        r = 1.0 + jag * noise.noise(V((math.cos(a) * 2.3, math.sin(a) * 2.3, rnd_seed)))
        x = hw * math.cos(a) * r * (1.0 + 0.08 * math.sin(a))
        z = h * math.sin(a) ** 0.85 * r
        if ledge is not None and x > ledge[0] - 0.4:
            z = max(z, ledge[1] + 0.35)       # raf hizasının altına inme (köşe sayısı sabit)
        pts.append((x, max(z, 0.35 if ledge is None else -floor_drop + 0.35)))
    # saat yönü tersi (önden: sağ tabandan yukarı, tavan, sol)
    return pts


def boolean_diff(rock_bm, cutters_bm):
    """rock_bm - kesiciler (EXACT). Yeni bmesh döner."""
    me = bpy.data.meshes.new("_rock"); rock_bm.to_mesh(me); rock_bm.free()
    ro = bpy.data.objects.new("_rock", me); bpy.context.scene.collection.objects.link(ro)
    cuts = []
    for i, cb in enumerate(cutters_bm):
        mc = bpy.data.meshes.new("_cut%d" % i); cb.to_mesh(mc); cb.free()
        co = bpy.data.objects.new("_cut%d" % i, mc); bpy.context.scene.collection.objects.link(co)
        co.hide_render = True
        mod = ro.modifiers.new("b%d" % i, 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = co
        cuts.append(co)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ro.evaluated_get(dg)
    m2 = bpy.data.meshes.new_from_object(ev)
    out = bmesh.new(); out.from_mesh(m2)
    bpy.data.meshes.remove(m2)
    for o in cuts + [ro]:
        d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    bmesh.ops.triangulate(out, faces=[f for f in out.faces if len(f.verts) > 4])
    return out


def outcrop_wall(W, H, D, seed, vseed, spec, wrap=0.55, **kw):
    """mağara kayalığı: Wall + iki yana doğru geri kıvrılan ve alçalan omuzlar (tek başına durur, arkası yamaca gömülür)."""
    w = Wall(W, H, D, seed, vseed, edge=0.01, **kw)
    w.set_bands(spec)
    base_depth = w.depth

    def depth(x, z):
        u = abs(x) / (W / 2)
        s = ss(wrap, 1.0, u)
        d = base_depth(x, z)
        # omuz: yana doğru geri kıvrılır; üstte daha çok (kubbe)
        d += s ** 1.4 * (D - 1.5 - d) * (0.55 + 0.45 * ss(0, H, z))
        d += (1 - s) * 0 + 0.0
        return min(d, D - 0.8)
    w.depth = depth
    return w


def _cam_fit(sc, lo, hi, yaw_deg, pitch_deg, name="cam"):
    """K._cam yerine: dikey görüş açısına göre sığdırma (uzun yarlar kırpılmasın)."""
    c = (lo + hi) / 2
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    fwd = V((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)))
    right = V((math.cos(yaw), math.sin(yaw), 0))
    up = fwd.cross(right).normalized()
    if up.z < 0:
        up = -up
    corners = [V((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    hw = max(abs((p - c).dot(right)) for p in corners)
    hh = max(abs((p - c).dot(up)) for p in corners)
    dep = max(abs((p - c).dot(fwd)) for p in corners)
    cd = bpy.data.cameras.new(name); cd.lens = 35
    cd.clip_end = 5000
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    dist = max(hw / 0.514, hh / 0.289) * 0.98 + dep * 0.6
    co.location = c + fwd * dist
    co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co, c, dist


def finish(root, name, views=((28, 10), (-62, 14), (12, 48)), video=False):
    old = K._cam
    K._cam = _cam_fit
    try:
        K.finish(root, name, video=video, views=views)
    finally:
        K._cam = old


def spire_bm(r, h, seed, segs=6, rings=4, apex_off=(0.0, 0.0), bury=2.0, chips=3, flat_top=0.0):
    """sivri kaya tepesi: az kenarlı, halkaları dönük kesik piramit -> büyük düz üçgen / dörtgen yüzler (cel düzlemleri).
    flat_top>0: tepe düzlüğü (yarıçap oranı)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    rs = []
    a0 = rnd.uniform(0, 6.28)
    for i in range(rings):
        t = i / rings
        z = -bury + (h + bury) * t ** 0.9
        rr = r * (1 - t) ** 0.85
        rot = a0 + rnd.uniform(-0.35, 0.35) * i
        off = V((apex_off[0] * t * t, apex_off[1] * t * t, 0))
        ring = []
        for s in range(segs):
            a = rot + 2 * math.pi * s / segs + rnd.uniform(-0.18, 0.18)
            k = rnd.uniform(0.8, 1.15)
            ring.append(bm.verts.new((off.x + rr * k * math.cos(a), off.y + rr * k * math.sin(a), z)))
        rs.append(ring)
    for i in range(rings - 1):
        a, b = rs[i], rs[i + 1]
        for s in range(segs):
            t = (s + 1) % segs
            bm.faces.new([a[s], a[t], b[t], b[s]])
    top = rs[-1]
    if flat_top > 0:
        bm.faces.new(top)
    else:
        ap = bm.verts.new((apex_off[0], apex_off[1], h))
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], ap])
    bm.faces.new(rs[0][::-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for _ in range(chips):    # kırık yüzler: düzlem kesimi
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.25, 0.35))).normalized()
        zc = rnd.uniform(0.15, 0.6) * h
        rr = r * (1 - zc / h) ** 0.85
        co = V((0, 0, zc)) + V((d.x, d.y, 0)).normalized() * rr * 0.82
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=d, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            try:
                bmesh.ops.edgeloop_fill(bm, edges=edges)
            except Exception:
                bmesh.ops.holes_fill(bm, edges=edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def spire_obj(root, name, r, h, seed, loc, mat, fn, rot_z=0.0, tile=8.0, col=True, **kw):
    bm = spire_bm(r, h, seed, **kw)
    return F.bm_obj(root, name, bm, [mat], fn, tile=tile, loc=loc, rot_z=rot_z, suffix="-col" if col else "")


def dome_bm(r, h, seed, flutes=9, segs=36, rings=12, bury=5.0, flute_amp=0.10, lean=(0.0, 0.0)):
    """yuvarlak oluklu kaya kubbesi / mermi tepe (Kumo): kesit dikey oluklu daire, profil yuvarlak uçlu koni."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    rs = []
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for i in range(rings):
        t = i / (rings - 1)
        z = -bury + (h + bury) * t
        rr = r * (1 - t ** 2.2) ** 0.6 if t < 1 else 0.0
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            k = 1 + flute_amp * math.cos(flutes * a + ph[0] + 0.6 * math.sin(a * 2 + ph[1])) + 0.06 * math.sin(2 * a + ph[2])
            ring.append(bm.verts.new((lean[0] * t * t + rr * k * math.cos(a), lean[1] * t * t + rr * k * math.sin(a), z)))
        rs.append(ring)
    for i in range(rings - 2):
        a, b = rs[i], rs[i + 1]
        for s in range(segs):
            t = (s + 1) % segs
            bm.faces.new([a[s], a[t], b[t], b[s]])
    top = rs[-2]
    ap = bm.verts.new((lean[0], lean[1], h))
    for s in range(segs):
        bm.faces.new([top[s], top[(s + 1) % segs], ap])
    bm.faces.new(rs[0][::-1])
    for v in rs[-1]:
        bm.verts.remove(v)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# =========================================================================================== 2. geçiş: yüzey duvarı
# Ön yüz (x, s) ızgarası: s = katman koordinatı (satırlar eğik / dalgalı katman çizgilerini izler, sınırlar keskin).
# Derinlik = büyük düzlemsel yüzler (güç diyagramı: min_i düzlem_i + kappa r^2 -> 3-8 m düz yüzler, aralarında doğal
# vadi / kenar çizgileri) + kısmi raflar + eğik çatlak oluğu. Tepe: düz plato değil; ön kenar yuvarlanır (lip), sonra
# yamaç halinde geriye yükselir (çim / toprak örtü). Döşeme: kenar bandında (edge m) her şey stil-ortak ve x'te W
# periyotlu alanlara karışır -> sol ve sağ kesit birebir aynı, a/b/c karışık dizilir.

def facet_field(cells, kappa, kz=1.0, period=None):
    """cells: [(cx, cs, o, gx, gs)] -> f(x, s) = min_i o + gx(x-cx) + gs(s-cs) + kappa((x-cx)^2 + kz(s-cs)^2)."""
    def f(x, s):
        best = 1e9
        for cx, cs, o, gx, gs in cells:
            dx = x - cx
            if period:
                dx = (dx + period / 2) % period - period / 2
            ds = s - cs
            v = o + gx * dx + gs * ds + kappa * (dx * dx + kz * ds * ds)
            if v < best:
                best = v
        return best
    return f


def scatter_cells(rnd, x0, x1, s0, s1, sx, sz, jit=0.8):
    """gevşek ızgara + titreme (eşit blok olmasın): ortalama hücre aralığı sx x sz."""
    out = []
    nz = max(1, int(round((s1 - s0) / sz)))
    for j in range(nz + 1):
        s = s0 + (s1 - s0) * j / nz
        off = rnd.uniform(0, sx)
        x = x0 - off
        while x < x1 + sx:
            out.append((x + rnd.uniform(-jit, jit) * sx * 0.5, s + rnd.uniform(-jit, jit) * sz * 0.5))
            x += sx * rnd.uniform(0.6, 1.4)
    return out


def crack_path(rnd, x0, s0, length, ang_deg, jag=14.0, seg=(3.0, 6.0)):
    """eğik kırık çizgi (x, s); ang = yataydan açı (90 = dik)."""
    pts = [(x0, s0)]
    L = 0.0
    a = math.radians(ang_deg)
    while L < length:
        d = rnd.uniform(*seg)
        aa = a + math.radians(rnd.uniform(-jag, jag))
        x, s = pts[-1]
        pts.append((x + d * math.cos(aa), s + d * math.sin(aa)))
        L += d
    return pts


def _seg_dist(px, ps, ax, as_, bx, bs):
    vx, vs = bx - ax, bs - as_
    l2 = vx * vx + vs * vs
    t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * vx + (ps - as_) * vs) / l2))
    qx, qs = ax + vx * t, as_ + vs * t
    return math.hypot(px - qx, ps - qs), t


class FacetWall:
    def __init__(self, W, H, D, seed, vseed, bottom=-3.0, dx=1.0, ds=1.3, edge=7.0, lip_h=8.0, lip_d=4.0):
        self.W, self.H, self.D, self.bottom = W, H, D, bottom
        self.seed, self.vseed = seed, vseed
        self.dx, self.ds, self.edge = dx, ds, edge
        self.lip_h, self.lip_d = lip_h, lip_d
        # stil-ortak (x'te W periyotlu) ve değişken alanlar
        self.dep_sh = lambda x, s: 0.0
        self.dep_var = lambda x, s: 0.0
        self.warp_sh = lambda x, s: 0.0
        self.warp_var = lambda x, s: 0.0
        self.top_sh = lambda x: H
        self.top_var = lambda x: H
        self.xwarp = None                  # f(x, s) -> x kayması (yalnız orta bölge; bazalt sütun eğimi)
        self.top_rows = [(2.5, 0.9), (7.0, 2.2), (13.0, 3.4)]   # ön kenardan geriye (dy, dz)
        self.back_rise = 5.0
        self.cracks = []                   # dict pts w dep rw
        self.extra_x, self.extra_s = [], []
        self.pmap = {}

    # ---- alanlar
    def e(self, x):
        return ss(self.W / 2 - self.edge, self.W / 2 - 0.3, abs(x))

    def g(self, s):
        if not (self.bottom < s < self.H):
            return 0.0
        return math.sin(math.pi * (s - self.bottom) / (self.H - self.bottom)) ** 0.6

    def crack_depth(self, x, s):
        d = 0.0
        for cr in self.cracks:
            pts = cr["pts"]
            best, tb = 1e9, 0.0
            acc = 0.0
            for i in range(len(pts) - 1):
                dd, t = _seg_dist(x, s, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
                if dd < best:
                    best, tb = dd, (i + t) / (len(pts) - 1)
            if best < cr["w"]:
                taper = ss(0.0, 0.18, tb) * ss(0.0, 0.18, 1 - tb)
                d += cr["dep"] * (1 - best / cr["w"]) * taper
        return d

    def depth(self, x, s):
        e = self.e(x)
        d = e * self.dep_sh(x, s) + (1 - e) * (self.dep_var(x, s) + self.crack_depth(x, s))
        if s > self.H - self.lip_h:
            u = (s - (self.H - self.lip_h)) / self.lip_h
            d += self.lip_d * u * u
        return d

    def ztop(self, x):
        e = self.e(x)
        return e * self.top_sh(x) + (1 - e) * self.top_var(x)

    def zof(self, x, s):
        e = self.e(x)
        z = s + (e * self.warp_sh(x, s) + (1 - e) * self.warp_var(x, s)) * self.g(s)
        top0 = self.bottom + 0.35 * (self.H - self.bottom)
        return z + (self.ztop(x) - self.H) * ss(top0, self.H, s)

    def xof(self, x, s):
        if self.xwarp is None:
            return x
        return x + self.xwarp(x, s) * (1 - self.e(x)) * self.g(s)

    def pos(self, x, s, push=0.0):
        return V((self.xof(x, s), self.depth(x, s) - push, self.zof(x, s)))

    # ---- ızgara
    def xs(self):
        prot = [x for x in self.extra_x if -self.W / 2 + 0.3 < x < self.W / 2 - 0.3]
        out = list(prot)
        n = int(round(self.W / self.dx))
        for i in range(n + 1):
            x = -self.W / 2 + self.W * i / n
            if i in (0, n) or all(abs(x - p) > 0.35 for p in prot):
                out.append(x)
        return sorted(set(round(x, 4) for x in out))

    def srows(self):
        prot = [s for s in self.extra_s if self.bottom + 0.3 < s < self.H - 0.3]
        out = list(prot) + [self.bottom, self.H]
        n = int(round((self.H - self.lip_h - self.bottom) / self.ds))
        for i in range(1, n + 1):
            s = self.bottom + (self.H - self.lip_h - self.bottom) * i / n
            if all(abs(s - p) > 0.35 for p in prot):
                out.append(s)
        for i in range(1, 6):     # tepe kenarı yuvarlaması için sık satır
            out.append(self.H - self.lip_h + self.lip_h * i / 6)
        return sorted(set(round(s, 4) for s in out))

    def build_bm(self):
        xs, sr = self.xs(), self.srows()
        nf = len(sr)
        bm = bmesh.new()
        cols, info = [], []
        for x in xs:
            prof = [self.pos(x, s) for s in sr]
            pt = prof[-1]
            zt = pt.z
            for dy, dz in self.top_rows:
                prof.append(V((pt.x, min(pt.y + dy, self.D - 1.0), zt + dz)))
            prof.append(V((pt.x, self.D, zt + self.back_rise)))
            prof.append(V((pt.x, self.D, self.bottom)))
            cols.append([bm.verts.new(p) for p in prof])
        m = len(cols[0])
        self.pmap = {}
        for i in range(len(cols) - 1):
            a, b = cols[i], cols[i + 1]
            xm = 0.5 * (xs[i] + xs[i + 1])
            for k in range(m):
                l = (k + 1) % m
                f = bm.faces.new([a[k], b[k], b[l], a[l]])
                if k < nf - 1:
                    reg, s = "face", 0.5 * (sr[k] + sr[k + 1])
                elif k < nf - 1 + len(self.top_rows) + 1:
                    reg, s = "top", float(k - (nf - 1))
                else:
                    reg, s = "back", 0.0
                self.pmap[self._key(f.calc_center_median())] = (reg, xm, s)
        f0 = bm.faces.new(cols[0]); f1 = bm.faces.new(cols[-1][::-1])
        for f in (f0, f1):
            self.pmap[self._key(f.calc_center_median())] = ("side", 0.0, 0.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    @staticmethod
    def _key(c):
        return (round(c.x, 2), round(c.y, 2), round(c.z, 2))

    def param(self, c):
        return self.pmap.get(self._key(c), ("face", c.x, c.z))

    def crack_near(self, x, s, k=1.0):
        """en yakın çatlak çizgisine uzaklık / genişlik oranı (<1 içeride)."""
        best = 9.0
        for cr in self.cracks:
            pts = cr["pts"]
            for i in range(len(pts) - 1):
                dd, _ = _seg_dist(x, s, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
                best = min(best, dd / (cr["w"] * k))
        return best

    # ---- koyu çatlak çizgisi şeridi (oluğun dibinde; anime arka planındaki koyu kırık çizgisi)
    def crack_ribbons(self, root, name, mat, col=(0.20, 0.20, 0.24)):
        bm = bmesh.new()
        for cr in self.cracks:
            pts = cr["pts"]
            P = A_path2(pts)
            n = max(3, int(P[-1][2] / 0.7))
            prev = None
            for j in range(n + 1):
                t = j / n
                x, s, tx, ts = path2_at(P, t)
                if self.e(x) > 0.6 or not (self.bottom + 0.5 < s < self.H - 1.0):
                    prev = None
                    continue
                hw = cr["rw"] * (0.25 + 0.75 * math.sin(math.pi * t) ** 0.5) * (0.8 + 0.4 * h01(j, cr["w"]))
                nx, ns = -ts, tx
                l = self.pos(x + nx * hw, s + ns * hw, push=0.12)
                r = self.pos(x - nx * hw, s - ns * hw, push=0.12)
                vl, vr = bm.verts.new(l), bm.verts.new(r)
                if prev is not None:
                    bm.faces.new([prev[0], prev[1], vr, vl])
                prev = (vl, vr)
        if not bm.faces:
            bm.free()
            return None
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            if f.normal.y > 0:
                f.normal_flip()
        return F.bm_obj(root, name, bm, [mat], lambda c, n: (0, col), tile=4.0)


def A_path2(pts):
    out = [(pts[0][0], pts[0][1], 0.0)]
    for i in range(1, len(pts)):
        L = out[-1][2] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        out.append((pts[i][0], pts[i][1], L))
    return out


def path2_at(P, t):
    s = t * P[-1][2]
    for i in range(1, len(P)):
        if s <= P[i][2] or i == len(P) - 1:
            seg = P[i][2] - P[i - 1][2]
            u = (s - P[i - 1][2]) / seg if seg > 0 else 0.0
            tx, ts = P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]
            ln = math.hypot(tx, ts) or 1.0
            return P[i - 1][0] + tx * u, P[i - 1][1] + ts * u, tx / ln, ts / ln


def ledge_fn(z0, step, soft, xc, xw, fade=4.0):
    """kısmi raf: s=z0 çizgisinde üstü 'step' m geri çekilir (step<0 -> saçak, altı eğik); x'te xc±xw, uçları sönümlü."""
    def f(x, s):
        m = 1.0 - ss(xw - fade, xw, abs(x - xc))
        return step * ss(z0 - soft, z0 + soft, s) * m
    return f


def per_x(W, n, amp, seed, phase=0.0):
    """x'te W periyotlu yumuşak dalga (döşeme kenarında iki yan eşit)."""
    rnd = random.Random(seed)
    ks = [(k, rnd.uniform(-1, 1) * amp / k, rnd.uniform(0, 6.283)) for k in range(1, n + 1)]
    return lambda x: sum(a * math.sin(2 * math.pi * k * x / W + p + phase) for k, a, p in ks)


def sway_anim(root, name, items, amp=2.2):
    """items: [(obj, [p0, p1, p2...])] -> tek iskelet, '<name>_loop' (4 sn kusursuz döngü) yavaş rüzgâr salınımı."""
    import _kiri_kit as KK
    an = KK.Anim(root, name)
    for i, (o, pts) in enumerate(items):
        an.strand("sw%d_" % i, o, pts, nb=2 if len(pts) < 4 else 3, amp=amp * (0.8 + 0.4 * h01(i, 3.1)), k=1,
                  lag=0.55, phase=6.283 * h01(i, 7.7), axis_mix=0.6)
    an.build()
    return an


def finish_anim(root, name, an, views=((28, 10), (-62, 14), (12, 48))):
    """iskeletli: döngü denetimi (kare 0 = kare N) + glb + görüntü sayfası (video yok)."""
    import _kiri_kit as KK
    n = KK.N
    def snap(f):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in root.children_recursive:
            if o.type == 'MESH' and o.modifiers:
                ev = o.evaluated_get(dg); me = ev.to_mesh()
                out += [ev.matrix_world @ v.co for v in me.vertices]
                ev.to_mesh_clear()
        return out
    a = snap(0); b = snap(n); q = snap(n // 4)
    d = max([(p - r).length for p, r in zip(a, b)] or [0])
    mv = max([(p - r).length for p, r in zip(a, q)] or [0])
    print("LOOP_CHECK", name, "maxdiff_0_vs_N=%.6f" % d, "max_move_quarter=%.3f" % mv)
    bpy.context.scene.frame_set(0)
    finish(root, name, views=views)
    import json, struct
    with open(os.path.join(K.OUT_GLB, name + ".glb"), "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    print("GLB_ANIMS", name, [(x.get("name"), len(x["channels"])) for x in js.get("animations", [])])


def soften_tex(mat, k=0.5, to=(1.0, 1.0, 1.0)):
    """doku kontrastını düşür: doku rengi -> beyaza k oranında karışır (kutu UV'nin yüz yüz kare lekeleri okunmasın)."""
    nt = mat.node_tree
    ti = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and not n.image.name.endswith("_n.png"))
    link = next(l for l in nt.links if l.from_node == ti and l.from_socket.name == "Color")
    dst = link.to_socket
    nt.links.remove(link)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    mx.inputs[0].default_value = k
    mx.inputs[7].default_value = (*tuple(K._lin(c) for c in to), 1)
    nt.links.new(ti.outputs["Color"], mx.inputs[6])
    nt.links.new(mx.outputs[2], dst)
    return mat


def vertex_recolor(obj, fn):
    """yumuşak gölgeli kaya: köşe rengini yüz yerine köşe normaliyle yeniden hesapla (yüz yüz piksel lekesi olmasın).
    fn(face_center, vertex_normal, vertex_co) -> rgb."""
    me = obj.data
    cl = me.color_attributes["Col"]
    for p in me.polygons:
        c = p.center
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            r = fn(c, v.normal, v.co)
            cl.data[li].color = (K._lin(r[0]), K._lin(r[1]), K._lin(r[2]), 1.0)


def hang_sway(root, name, obj, paths, amp=3.0):
    """tek nesnede birçok serbest sarkan parça (kök, lif): her yol bir kemik zinciri, köşe en yakın yolun zincirine
    bağlanır; '<name>_loop' 4 sn kusursuz döngü, yavaş sarkaç salınımı (uç daha çok)."""
    import _kiri_kit as KK
    import _prop_anim as A
    an = KK.Anim(root, name)
    samples = []          # (konum, zincir kemikleri, yol param oranı)
    for i, pts in enumerate(paths):
        path = A.Path(pts)
        nb = 2 if path.L < 4 else 3
        names = []
        for b in range(nb):
            a = path.at(path.L * b / nb)[0]; c = path.at(path.L * (b + 1) / nb)[0]
            names.append(an.bone("hg%d_%d" % (i, b), a, c, names[-1] if names else None, roll=(0, 1, 0)))
        ph = 6.283 * h01(i, 2.7)
        ai = amp * (0.7 + 0.6 * h01(i, 9.1))
        def pose(f, p_, out, names=names, ph=ph, ai=ai):
            for b, bn in enumerate(names):
                g = math.radians(ai * (0.5 + 0.5 * b / max(1, len(names) - 1)))
                out[bn] = (g * math.sin(p_ - 0.6 * b + ph), 0.0, g * 0.6 * math.sin(p_ - 0.6 * b + ph + 1.2))
        an.pose(pose)
        for k in range(41):
            q = path.at(path.L * k / 40)[0]
            samples.append((q, names, k / 40))

    def wfn(p):
        q, names, u = min(samples, key=lambda t: (t[0] - p).length_squared)
        nb = len(names)
        x = min(max(u * nb - 0.5, 0.0), nb - 1.0)
        k0 = int(math.floor(x)); k1 = min(k0 + 1, nb - 1); fk = x - k0
        out = {names[k0]: 1 - fk}
        out[names[k1]] = out.get(names[k1], 0) + fk
        return out
    an.weights(obj, wfn)
    an.build()
    return an
