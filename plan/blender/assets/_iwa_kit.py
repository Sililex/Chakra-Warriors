"""Iwagakure (Kaya Köyü) asset seti ortak parçaları. asset_kit / big_kit / _prop_anim / _pass_helpers / _kiri_kit /
_kumo_kit / _suna_kit üstüne kurulur; onların imzalarını DEĞİŞTİRMEZ.

Kaynak ortak tasarımı (refs/iwa/: Iwagakure_no_Sato.png = köyler/Iwagakure_no_Sato.webp genel görünüm, Iwa_Infinite_Tsukuyomi.png
Tsuchikage kulesi yakın, Tsuchikage__guards.png kayaya oyulmuş kemerli kapı + kemerli korkuluklu yuvarlak teras + halat köprü,
_tmp/vs/fr_v_iwa_* kareleri: Tsuchikage kulesi gövdesi tuğla sıralı tambur, uçurum duvarına yapışık köprü):
- Kahverengi-gri kaya; yapılar kayaya OYULMUŞ ya da kayadan çıkan kule; yatay tabakalar / basamaklı halkalar.
- Pencereler çerçevesiz küçük koyu dikdörtgen delik; kapılar kemerli, koyu.
- Kule tepelerinde küçük renkli konik başlık (mor, turuncu-kiremit, gri-mavi).
- Kuleler arası halat / kablo hatları, halat köprüler; korkuluklar kemerli açıklıklı taş korkuluk.
- Tsuchikage: tuğla sıralı geniş tambur + çıkıntılı silme + üst tambur + bantlı koni çatı, konide kırmızı halkalı 土 madalyon.
Plan §6 + cw02 cities2: köşeleri pahlı tüf ev, kırmızı yatay katman, içe giren ahşap kapı.
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
import _suna_kit as S

R_MAX, TREAD, LAND, RAIL = 0.16, 0.34, 2.4, 1.1
UP = Vector((0, 0, 1))


def pal():
    p = KK.pal()
    t = KK._tex_or_flat
    # flora_rock_streak ort. (0.608, 0.591, 0.553) -> tint ile kahverengi-gri tonlar
    p["irock"] = t("M_iwa_rock", "flora_rock_streak", (0.56, 0.50, 0.45), (0.92, 0.85, 0.80), tile=7.0)
    p["irock_lt"] = t("M_iwa_rock_light", "flora_rock_streak", (0.60, 0.56, 0.51), (0.98, 0.94, 0.90), tile=7.0)
    p["irock_dk"] = t("M_iwa_rock_dark", "flora_rock_streak", (0.44, 0.39, 0.35), (0.72, 0.66, 0.63), tile=7.0)
    p["irock_red"] = t("M_iwa_rock_red", "flora_rock_streak", (0.54, 0.47, 0.42), (0.88, 0.78, 0.75), tile=7.0)
    p["carve"] = t("M_iwa_carved", "M_stone", (0.55, 0.52, 0.48), (1.0, 1.0, 1.0), tile=2.6)
    p["carve_dk"] = t("M_iwa_carved_dark", "M_stone", (0.44, 0.41, 0.38), (0.84, 0.82, 0.80), tile=2.6)
    p["brick"] = t("M_iwa_brick", "M_stone", (0.60, 0.57, 0.53), (1.0, 1.0, 1.0), tile=2.4)
    p["pave"] = t("M_iwa_paving", "ground_cobble", (0.52, 0.49, 0.45), (1.0, 0.98, 0.98), tile=3.0)
    p["dirt"] = t("M_iwa_dirt", "ground_dirt", (0.55, 0.47, 0.38), (0.86, 0.90, 1.0), tile=4.0)
    p["cap_purple"] = K.mat("M_iwa_cap_purple", (0.45, 0.33, 0.55), rough=0.7)
    p["cap_orange"] = K.mat("M_iwa_cap_orange", (0.74, 0.44, 0.27), rough=0.7)
    p["cap_blue"] = K.mat("M_iwa_cap_blue", (0.36, 0.42, 0.56), rough=0.7)
    p["iwa_red"] = K.mat("M_cloth_iwa_red", (0.62, 0.17, 0.15), rough=0.9)
    p["ochre"] = K.mat("M_cloth_ochre", (0.84, 0.62, 0.28), rough=0.9)
    p["medal"] = K.mat("M_iwa_medal_red", (0.62, 0.20, 0.16), rough=0.6)
    p["medal_in"] = K.mat("M_iwa_medal_face", (0.82, 0.78, 0.70), rough=0.6)
    p["rope"] = K.mat("M_rope", (0.58, 0.49, 0.35), rough=0.95)
    p["plank"] = t("M_wood_plank", "M_wood_light", (0.55, 0.43, 0.30), (0.88, 0.88, 0.90), tile=2.0)
    p["brass"] = K.mat("M_brass", (0.80, 0.64, 0.28), rough=0.4, metal=0.6)
    p["black"] = K.mat("M_ink_black", (0.08, 0.08, 0.09), rough=0.7)
    p["ore"] = K.mat("M_iwa_ore", (0.30, 0.29, 0.30), rough=0.6, metal=0.3)
    return p


def mats_door(p):
    """S.arch_door / S.oprism uyumlu sözlük."""
    return dict(wall=p["carve"], band=p["carve_dk"], dark=K.mat("M_window_dark", (0.07, 0.06, 0.06), rough=1.0),
                wood=p["wood"], lat=p["wood_lt"], iron=p["iron"], step=p["carve"])


def setup(name):
    K.reset()
    K.mat("_ground", (0.50, 0.45, 0.38))   # görüntüde kuru kahverengi zemin (glb'ye girmez)
    root = K.root(name)
    return root, BK.Geo(root)


# ------------------------------------------------------------------ B-I2 tabakalı kaya kulesi
def spire(parent, name, H, r0, r1, seed, p, segs=32, layer=(2.0, 4.2), bottom=-4.0, top_flat=0.0, lean=(0.0, 0.0),
          cracks=7, squash=(1.0, 1.0), ledge=(0.93, 0.97), expo=1.35, flat_frac=0.62, shift=0.0, apex_off=(0.0, 0.0),
          apex_k=1.2, nk=1.0, mats_=None):
    """Tabakalı kaya kulesi: sert tabakalar dışa (çıkıntı), yumuşaklar içe (oyuk) -> tabaka sınırında yatay raf (tırmanma
    tutamağı). Kesit büyük gürültü + tüm boyda süren dikey yarık olukları (köşeli, prizmatik kaynak görünüşü).
    Malzeme tabakadan: sert = kaya / ara ara kırmızı bant, yumuşak = koyu; üste bakan yüz açık. top_flat>0 düz tepe.
    Tek mesh, çarpışma kendi şekli (-col). Döndürür: (nesne, tepe merkezi, tepe kotu)."""
    rnd = random.Random(seed)
    cr = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.07, 0.17), rnd.uniform(0.07, 0.18)) for _ in range(cracks)]

    def rad(z):
        t = max(0.0, min(1.0, (z - bottom) / (H - bottom)))
        sh = 1.0 + 0.17 * noise.noise(Vector((seed * 0.21, z * 0.028, 2.0)))   # omuz / bel (düzgün koni olmasın)
        return (r1 + (r0 - r1) * (1.0 - t) ** expo) * sh, t

    def cross(z, sc, ls, off=(0.0, 0.0)):
        r, t = rad(z)
        cx = off[0] + lean[0] * t ** 1.5 + r0 * 0.07 * noise.noise(Vector((z * 0.03, seed * 0.5, 1.0)))
        cy = off[1] + lean[1] * t ** 1.5 + r0 * 0.07 * noise.noise(Vector((z * 0.03, seed * 0.5, 7.0)))
        pts = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            n1 = noise.noise(Vector((ca * 1.1, sa * 1.1, seed * 0.37 + t * 0.9)))
            n2 = noise.noise(Vector((ca * 3.0, sa * 3.0, ls)))
            n3 = noise.noise(Vector((ca * 2.2, sa * 2.2, seed * 0.13)))      # tüm boyda süren köşeli yüzler
            f = 1.0 + (0.26 * n1 + 0.10 * n2 + 0.12 * n3) * nk
            for ac, w, d in cr:
                da = (a - ac + math.pi) % (2 * math.pi) - math.pi
                f -= d * math.exp(-(da / w) ** 2)
            pts.append(Vector((cx + r * sc * f * ca * squash[0], cy + r * sc * f * sa * squash[1], z + 0.08 * n2)))
        return pts

    bm = bmesh.new()
    rings = []     # (verts, layer_mat)
    off = (0.0, 0.0)
    z = bottom
    li = 0
    while z < H - 0.01:
        h = rnd.uniform(*layer)
        z1 = min(H, z + h)
        if H - z1 < layer[0] * 0.6:
            z1 = H
        hard = rnd.random() < 0.55
        sc = rnd.uniform(1.0, 1.045) if hard else rnd.uniform(*ledge)
        m = (4 if rnd.random() < 0.18 else 0) if hard else 2
        ls = rnd.uniform(0, 100)
        o0 = tuple(off)
        if shift > 0:
            off = (off[0] + rnd.uniform(-shift, shift), off[1] + rnd.uniform(-shift, shift))   # kayan kütle
        rb = [bm.verts.new(q) for q in cross(z + 0.01, sc * (0.985 if hard else 1.0), ls, off)]
        rings.append((rb, m, li))
        if z1 - z > 2.4:
            rm = [bm.verts.new(q) for q in cross((z + z1) / 2, sc * rnd.uniform(0.975, 1.02), ls + 3.3, off)]
            rings.append((rm, m, li))
        rt = [bm.verts.new(q) for q in cross(z1, sc, ls, off)]
        rings.append((rt, m, li))
        z = z1
        li += 1
    for i in range(len(rings) - 1):
        a, ma, la = rings[i]
        b, mb_, lb = rings[i + 1]
        mi = ma if la == lb else mb_     # aynı tabaka: yan yüz; tabaka sınırı: raf
        for s in range(segs):
            f = bm.faces.new([a[s], a[(s + 1) % segs], b[(s + 1) % segs], b[s]])
            f.material_index = mi
    top = rings[-1][0]
    c = sum((v.co for v in top), Vector()) / len(top)
    if top_flat > 0:
        for v in top:
            v.co.z = H
        inner = [bm.verts.new(Vector((c.x, c.y, H)).lerp(Vector((v.co.x, v.co.y, H)), flat_frac)) for v in top]
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], inner[(s + 1) % segs], inner[s]])
        ctr = bm.verts.new((c.x, c.y, H))
        for s in range(segs):
            bm.faces.new([inner[s], inner[(s + 1) % segs], ctr])
        topz = H
    else:
        ap = bm.verts.new(c + Vector((apex_off[0], apex_off[1], max(2.0, rad(H)[0] * apex_k))))
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], ap])
        topz = ap.co.z
    bm.faces.new(rings[0][0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z > 0.6:
            f.material_index = 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in (mats_ or (p["irock"], p["irock_lt"], p["irock_dk"], p["dirt"], p["irock_red"])):
        me.materials.append(mm)
    o = bpy.data.objects.new(name + "-col", me)
    K._link(o, parent)
    return o, Vector((c.x, c.y, topz)), topz


def rock_block(G, p, W, H, D, seed, y0=-0.6, inset_fn=None, breaks=(), x0=0.0, rough=0.6, amp=0.5):
    """Oyma ev / maden için tabakalı kaya kütlesi (S.strata): ön yüz yaklaşık y0..y0+1,9 (sert tabaka önde, yumuşak geride),
    arka y0+D. Tabaka malzemesi: sert = kaya / kırmızı bant (sırayla), yumuşak = koyu (cw02: kırmızı yatay katman)."""
    mats_ = [p["irock"], p["irock_dk"], p["irock_red"], p["irock_dk"]]
    return S.strata(G, mats_, W, H, D, inset_fn or (lambda z: 0.0), seed=seed, Mx=Matrix.Translation((x0, y0, 0)),
                    periodic=False, shared_amp=amp, amp_scale=amp, step=0.8, breaks=breaks, rough=rough, lean=0.35)


# ------------------------------------------------------------------ boolean oyma
class Cutter:
    """Oyma hacimleri (tek kapalı mesh topluluğu). carve() ile kaya nesnelerinden çıkarılır."""

    def __init__(self):
        self.bm = bmesh.new()

    def prism_y(self, pts_xz, y0, y1):
        """XZ profil (dünya x, z), y0..y1 boyunca."""
        a = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        b = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]
        self.bm.faces.new(list(reversed(a))); self.bm.faces.new(b)
        n = len(pts_xz)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((a[i], a[j], b[j], b[i]))

    def box(self, c, s):
        vs = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        for v in vs:
            v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))

    def hexa(self, pts):
        """8 köşeli kapalı hacim: pts = alt 4 (sırayla) + üst 4 (aynı sırayla)."""
        v = [self.bm.verts.new(q) for q in pts]
        for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
            self.bm.faces.new([v[i] for i in f])

    def arch_y(self, x, z, w, h, y0, y1, n=12):
        self.prism_y([(x + u, z + v) for u, v in S.arch_pts(w, h, n)], y0, y1)


def carve(objs, cutter, keep_cutter=False):
    bmesh.ops.recalc_face_normals(cutter.bm, faces=cutter.bm.faces)
    me = bpy.data.meshes.new("_cutter"); cutter.bm.to_mesh(me)
    co = bpy.data.objects.new("_cutter", me)
    bpy.context.scene.collection.objects.link(co)
    for o in objs:
        md = o.modifiers.new("cut", 'BOOLEAN')
        md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = co
        try:
            md.use_self = True      # kesiciler üst üste biniyor (cephe + pencere + kapı)
        except Exception:
            pass
        bpy.context.view_layer.objects.active = o
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=md.name)
    if not keep_cutter:
        bpy.data.objects.remove(co, do_unlink=True)


def rock_objs(objs):
    return [o for o in objs if "M_iwa_rock" in o.name]


# ------------------------------------------------------------------ yapı parçaları
def frame_x(x, y, z):
    """Ön yüzü −Y'ye bakan düzlem çerçevesi (u = +X, v = +Z, d = −Y dışa)."""
    return S.pframe((x, y, z), (0, -1, 0))


def door(G, p, x, y, z, w=1.2, h=2.3, mold=0.18):
    """Kayaya oyulmuş kemerli kapı: (y = oyuk dibi) koyu ahşap kanat (içe giren), demir kuşak, taş kemer silmesi,
    eşik. Oyuk Cutter.arch_y ile ayrıca açılmalı (w+0.1, h+0.05)."""
    M_ = mats_door(p)
    M = frame_x(x, y, z)
    S.oprism(G, p["wood"], M, S.arch_pts(w, h), -0.12, 0.0, col=True)
    hs = h - w / 2
    for k in range(-2, 3):
        u = k * w / 5 + w / 10
        if k < 2:
            top = hs + math.sqrt(max((w / 2) ** 2 - u * u, 0)) - 0.04
            S.lbox(G, M_["dark"], M, (u, top / 2, 0.005), (0.025, top, 0.012))
    for zb in (0.4, hs - 0.15):
        S.lbox(G, p["iron"], M, (0, zb, 0.02), (w - 0.1, 0.07, 0.04))
    G.sphere(p["iron"], tuple(S.L(M, w * 0.3, 1.0, 0.05)), 0.05, segs=8, rings=5)
    # kemer silmesi (oyuk ağzında, dışa 0,08)
    pts = [S.L(M, u, v, 0.0) for u, v in S.arch_pts(w + 0.1 + mold, h + 0.05 + mold / 2, 14)[2:]]
    pts = [S.L(M, -(w + 0.1 + mold) / 2, 0.0, 0.0)] + pts + [S.L(M, (w + 0.1 + mold) / 2, 0.0, 0.0)]
    return pts


def arch_mold(G, m, x, y, z, w, h, r=0.12, n=16, depth=0.0):
    """Oyuk ağzını saran yarım yuvarlak taş silme (kemer)."""
    hs = h - w / 2
    pts = [Vector((x - w / 2 - r * 0.5, y - depth, z))]
    pts.append(Vector((x - w / 2 - r * 0.5, y - depth, z + hs)))
    for k in range(1, n):
        a = math.pi - math.pi * k / n
        pts.append(Vector((x + (w / 2 + r * 0.5) * math.cos(a), y - depth, z + hs + (w / 2 + r * 0.5) * math.sin(a))))
    pts.append(Vector((x + w / 2 + r * 0.5, y - depth, z + hs)))
    pts.append(Vector((x + w / 2 + r * 0.5, y - depth, z)))
    G.tube(m, pts, r, segs=8)
    # kilit taşı
    G.box(m, (x, y - depth - 0.05, z + h + r * 0.2), (0.34, 0.3, 0.42))


def window(G, p, cut, x, y_face, z, w=0.7, h=0.9, depth=0.6, sill=True):
    """Çerçevesiz küçük koyu dikdörtgen pencere (kaynak): kayaya oyulur (cut), dipte koyu, altta taş denizlik."""
    cut.box((x, y_face + depth / 2 - 1.5, z + h / 2), (w, depth + 3.0, h))
    G.box(mats_door(p)["dark"], (x, y_face + depth + 0.02, z + h / 2), (w + 0.1, 0.06, h + 0.1))
    G.box(p["wood_lt"], (x, y_face + depth - 0.03, z + h / 2), (0.05, 0.05, h))
    if sill:
        G.box(p["carve_dk"], (x, y_face - 0.08, z - 0.06), (w + 0.3, 0.36, 0.12), col=True)


def arcade_rail(G, root, p, name, a, b, h=RAIL, bay=0.55, t=0.22, m=None, col=True):
    """Kaynaktaki kemerli açıklıklı taş korkuluk (a -> b doğru parçası, a/b zemin noktası): taban + dikmeler + kemerler +
    üst başlık. Çarpışma: ince dik katı (-colonly)."""
    m = m or p["carve"]
    a = Vector(a); b = Vector(b)
    d = (b - a); L = d.length; d.normalize()
    n = d.cross(UP).normalized()
    M = S.pframe(a, n)
    S.oprism(G, m, M, [(0, 0), (L, 0), (L, 0.2), (0, 0.2)], -t / 2 - 0.02, t / 2 + 0.02)
    S.oprism(G, m, M, [(0, h - 0.16), (L, h - 0.16), (L, h), (0, h)], -t / 2 - 0.03, t / 2 + 0.03)
    nb = max(1, int(round(L / bay)))
    bw = L / nb
    pw = 0.11
    for i in range(nb + 1):
        u = i * bw
        u0 = max(0.0, u - pw / 2); u1 = min(L, u + pw / 2)
        S.oprism(G, m, M, [(u0, 0.2), (u1, 0.2), (u1, h - 0.16), (u0, h - 0.16)], -t / 2, t / 2)
    # kemer köşe dolguları
    rr = (bw - pw) / 2
    zs = h - 0.16 - rr - 0.06
    for i in range(nb):
        uc = (i + 0.5) * bw
        for sg in (-1, 1):
            pts = [(uc + sg * rr, zs), (uc + sg * rr, h - 0.16), (uc, h - 0.16)]
            for k in range(0, 5):
                ang = math.pi / 2 * k / 5
                pts.append((uc + sg * rr * math.sin(ang), zs + rr * math.cos(ang)))
            if sg > 0:
                pts = pts[::-1]
            S.oprism(G, m, M, pts, -t / 2, t / 2)
    if col:
        PH.rail_col(root, name + "_rc", [tuple(a), tuple(b)], h=h)


def flight(G, root, p, name, start, d, n, width, fill_to=0.0, m=None, R=None, T=TREAD, col=True):
    """Düz taş merdiven kolu: start = ilk basamağın alt kenar ortası (zemin kotu), d = çıkış yönü (yatay birim),
    n rıht (≤12), dolu gövde fill_to'ya kadar. Eğik yürüme rampası (-colonly). Döndürür: (üst kenar noktası, üst kot)."""
    m = m or p["carve"]
    R = R or R_MAX
    s0 = Vector(start); d = Vector(d).normalized()
    sv = UP.cross(d)
    for i in range(n):
        ztop = s0.z + (i + 1) * R
        c = s0 + d * (T * (i + 0.5))
        G.obox(m, (c.x, c.y, (ztop + fill_to) / 2), d, sv, (T + 0.01, width, ztop - fill_to), col=col)
        # basamak burnu (kabarık kenar)
        G.obox(p["carve_dk"], (c.x - d.x * (T / 2 - 0.03), c.y - d.y * (T / 2 - 0.03), ztop - 0.03), d, sv, (0.08, width + 0.02, 0.06))
    top = s0 + d * (T * n) + Vector((0, 0, n * R))
    ramp(root, name + "_ramp", s0 + Vector((0, 0, R * 0.5)), top + Vector((0, 0, 0.02)), width)
    return top, top.z


def ramp(root, name, a, b, width, thick=0.3):
    a = Vector(a); b = Vector(b)
    d = Vector((b.x - a.x, b.y - a.y, 0)).normalized()
    sv = UP.cross(d) * (width / 2)
    bm = bmesh.new()
    pts = [a - sv, a + sv, b + sv, b - sv]
    v = [bm.verts.new(q) for q in pts] + [bm.verts.new(q - Vector((0, 0, thick))) for q in pts]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return K._link(bpy.data.objects.new(name + "-colonly", me), root)


def cap(G, m, cx, cy, z, r, h, rings=3, finial=True, pal_=None):
    """Kaynaktaki kule başlığı: hafif taşan saçak + basamaklı (halka) koni + tepe topuzu."""
    prof = [(0.0, z), (r + 0.25, z), (r + 0.25, z + 0.18)]
    for k in range(rings):
        t0 = k / rings; t1 = (k + 1) / rings
        r0 = (r + 0.1) * (1 - t0) + 0.15 * t0
        r1 = (r + 0.1) * (1 - t1) + 0.15 * t1
        prof += [(r0, z + 0.18 + h * t0), (r1 + 0.06, z + 0.18 + h * t1 - 0.06), (r1, z + 0.18 + h * t1)]
    prof.append((0.0, z + 0.18 + h))
    G.lathe(m, cx, cy, prof, 24, col=True)
    if finial and pal_ is not None:
        G.sphere(pal_["iron"], (cx, cy, z + 0.18 + h + 0.12), 0.14, segs=8, rings=6)


def boulders(G, p, cx, cy, n, spread, size, seed, z=0.0, m_list=None):
    """Kaya yığını: düzensiz çok yüzlü kaya parçaları (dışbükey gövde), birbirine yaslanır. Katı (-col)."""
    rnd = random.Random(seed)
    m_list = m_list or [p["irock"], p["irock_dk"], p["irock_lt"]]
    out = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); rr = spread * math.sqrt(rnd.random())
        s = size * rnd.uniform(0.45, 1.0) * (1.0 - 0.45 * rr / max(spread, 1e-3))
        c = Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), z + s * 0.35 + (1 - rr / max(spread, 1e-3)) * size * 0.5))
        pts = []
        for k in range(10):
            v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.7, 0.8)))
            pts.append(c + Vector((v.x * s, v.y * s * rnd.uniform(0.7, 1.1), v.z * s * 0.75)))
        G.hull(m_list[i % len(m_list)], pts, col=True)
        out.append(c)
    return out


def ropes_between(root, p, name, a, b, sag, r=0.03, n=14):
    o, pts = A.sag_rope(root, name, a, b, sag, r, p["rope"], n=n)
    return o, pts


def finish(root, name, an=None, view=(35, 20), zoom=0.9, aim=None, check_frames=(0, 60, 120, 180)):
    if an is not None and an.rig is None:
        an.build()
    U.finish(root, name, an, view=view, zoom=zoom, aim=aim, check_frames=check_frames)
    t = KK.tris(root)
    lo, hi = K._bounds(root)
    print("IWA_STATS", name, "tris=%d" % t, "size=%.1fx%.1fx%.1f" % tuple(hi - lo))


# ------------------------------------------------------------------ oyma ev parçaları
def slope_wall(G, root, p, name, a, b, h=RAIL, t=0.22, m=None, col=True):
    """Merdiven yanı eğik taş korkuluk duvarı (a, b basamak burnu çizgisi noktaları) + başlık; çarpışma ince katı."""
    m = m or p["carve"]
    a = Vector(a); b = Vector(b)
    G.seg_box(m, a + Vector((0, 0, h / 2 - 0.1)), b + Vector((0, 0, h / 2 - 0.1)), t, h + 0.2, up=(0, 0, 1))
    G.seg_box(p["carve_dk"], a + Vector((0, 0, h + 0.03)), b + Vector((0, 0, h + 0.03)), t + 0.08, 0.1, up=(0, 0, 1))
    if col:
        PH.rail_col(root, name + "_rc", [tuple(a), tuple(b)], h=h)


def noren(an, root, p, name, top_c, w=1.3, h=0.85, panels=3, mats_=None, phase=0.0):
    """Kapı perdesi (noren): üst kenarı çubuğa bağlı, dikey yarıklı panolar; rüzgârda gecikmeli dalga."""
    mats_ = mats_ or [p["iwa_red"], p["cloth_w"]]
    def mf(u, v):
        if v > 0.22 and abs((u * panels) % 1.0) < 0.04:
            return -1
        return 1 if (0.4 < v < 0.75 and abs(((u * panels) % 1.0) - 0.5) < 0.18) else 0
    o = A.cloth(root, name, w, h, panels * 6, 8, mats_, mat_fn=mf, origin=(0, 0, 0), thick=0.008)
    o.data.transform(Matrix.Translation(Vector(top_c)))
    c = Vector(top_c)
    PH.pipe(root, name + "_rod", c + Vector((-w / 2 - 0.1, 0.0, 0.03)), c + Vector((w / 2 + 0.1, 0.0, 0.03)), 0.025, p["wood"], segs=6)
    an.sheet(name, o, c + Vector((-w / 2, 0, 0)), c + Vector((w / 2, 0, 0)), h, cols=3, nseg=3, amp=7.0, k=1, lag=0.6, side=0.3)
    return o


def wall_lantern(an, root, p, name, wall_pt, out_dir, phase=0.0):
    hp = PH.bracket(root, name, wall_pt, out_dir, p["iron"], reach=0.5)
    return KK.hang_lantern(an, root, name + "_l", tuple(hp), p, r=0.16, h=0.4, phase=phase)


def facade(G, p, cut, x0, x1, z0, z1, fy, plinth=True, cornices=()):
    """Kayaya düz cephe düzlemi oy (y = fy'ye kadar): kaya yanlarda ve üstte çerçeve kalır. Taban silmesi + kat silmeleri."""
    cut.box(((x0 + x1) / 2, fy - 3.0, (z0 + z1) / 2), (x1 - x0, 6.0, z1 - z0))
    if plinth:
        G.box(p["carve_dk"], ((x0 + x1) / 2, fy - 0.08, z0 + 0.2), (x1 - x0, 0.2, 0.4), col=True)
    for zc in cornices:
        G.box(p["carve_dk"], ((x0 + x1) / 2, fy - 0.12, zc), (x1 - x0, 0.3, 0.22), col=True)
        G.box(p["carve"], ((x0 + x1) / 2, fy - 0.06, zc - 0.17), (x1 - x0, 0.16, 0.12))


def entry(G, p, cut, x, fy, z, w=1.3, h=2.4, frame_w=None, frame_h=None):
    """Cephede kemerli kapı: içe giren oyuk (0,5 m), koyu ahşap kanat, kemer silmesi, eşik."""
    cut.arch_y(x, z, w + 0.1, h + 0.05, fy - 0.5, fy + 0.55)
    door(G, p, x, fy + 0.5, z, w, h)
    arch_mold(G, p["carve"], x, fy, z, frame_w or (w + 0.25), frame_h or (h + 0.15), r=0.11)
    G.box(p["carve_dk"], (x, fy + 0.22, z + 0.04), (w + 0.1, 0.56, 0.08), col=True)


# ------------------------------------------------------------------ pazar tezgâhı
def stall(G, root, an, p, name, x, y, face, w=2.4, d=1.1, cloth=None, phase=0.0, seed=1, back_tie=None, z0=0.0):
    """(G bir alt düğümün Geo'su olabilir: z0 = o düğümün kotu; saçak bezi köke dünya koordinatıyla bağlanır.)"""
    """Pazar tezgâhı: ahşap tezgâh + mallar, 4 dikme, eğik bez çatı (arka kenar yüksek), önde sarkan saçak bezi (dalgalanır).
    face = +1/-1: müşteri tarafı (tezgâh önü) Y yönü. back_tie: arka dikme başlarının bağlandığı nokta kotu (korkuluk)."""
    rnd = random.Random(seed)
    cloth = cloth or p["iwa_red"]
    fy = y + face * d / 2          # ön kenar
    by = y - face * d / 2          # arka kenar
    G.box(p["plank"], (x, y, 0.95), (w, d, 0.08), col=True)
    G.box(p["wood"], (x, y + face * (d / 2 - 0.03), 0.48), (w, 0.06, 0.9), col=True)
    for sx in (-1, 1):
        G.box(p["wood"], (x + sx * (w / 2 - 0.05), y, 0.48), (0.08, d, 0.9), col=True)
    for sx in (-1, 1):
        G.box(p["wood"], (x + sx * (w / 2 + 0.05), fy, 1.15), (0.1, 0.1, 2.3), col=True)
        G.box(p["wood"], (x + sx * (w / 2 + 0.05), by - face * 0.3, 1.35), (0.1, 0.1, 2.7), col=True)
    zf, zb = 2.3, 2.75
    G.seg_box(p["wood"], (x - w / 2 - 0.1, fy, zf), (x + w / 2 + 0.1, fy, zf), 0.1, 0.1)
    G.seg_box(p["wood"], (x - w / 2 - 0.1, by - face * 0.3, zb), (x + w / 2 + 0.1, by - face * 0.3, zb), 0.1, 0.1)
    # eğik bez çatı (statik, gerili)
    bm = G._bm(cloth, False)
    a = [Vector((x - w / 2 - 0.25, fy + face * 0.15, zf + 0.06)), Vector((x + w / 2 + 0.25, fy + face * 0.15, zf + 0.06)),
         Vector((x + w / 2 + 0.25, by - face * 0.3, zb + 0.06)), Vector((x - w / 2 - 0.25, by - face * 0.3, zb + 0.06))]
    vs = [bm.verts.new(q) for q in a] + [bm.verts.new(q + Vector((0, 0, 0.02))) for q in a]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([vs[i] for i in f])
    # mallar: sepetler (kesik koni), sandık, yığılı meyve / taş
    for k in range(3):
        gx = x - w / 2 + 0.45 + k * (w - 0.9) / 2
        G.cyl(p["wood_lt"], (gx, y + face * 0.1, 1.07), 0.28, 0.16, segs=10, r2=0.33)
        mt = [p["ochre"], p["iwa_red"], p["ore"], p["leaf"]][(seed + k) % 4]
        for q in range(4):
            G.sphere(mt, (gx + rnd.uniform(-0.14, 0.14), y + face * 0.1 + rnd.uniform(-0.14, 0.14), 1.2 + rnd.uniform(0, 0.08)), 0.1, segs=6, rings=4)
    G.box(p["wood_lt"], (x + w / 2 - 0.35, y - face * 0.2, 1.17), (0.5, 0.4, 0.36))
    # saçak bezi (önde sarkar)
    top = Vector((x, fy + face * 0.17, zf + 0.05 + z0))
    o = A.cloth(root, name + "_flap", w + 0.5, 0.42, 12, 4, [cloth, p["cloth_w"]], mat_fn=lambda u, v: 1 if v > 0.75 else 0,
                origin=(0, 0, 0), thick=0.008)
    o.data.transform(Matrix.Translation(top))
    an.sheet(name + "_flap", o, top - Vector((w / 2 + 0.25, 0, 0)), top + Vector((w / 2 + 0.25, 0, 0)), 0.42, cols=3, nseg=2,
             amp=9.0, k=1, lag=0.5, side=0.3)
    return Vector((x, fy, 0))


def spire_cluster(parent, name, H, r0, seed, p, segs=14, flat_shelf=True):
    """B-I2 kaynak silueti: tek düzgün koni değil, kaynaşmış birkaç tabakalı kaya kütlesi. Ana kütle sivri / kırık zirveli,
    tabakalar yanlara kayar (shift), az kenarlı köşeli kesit + derin dikey yarıklar; yanında 2-3 alçak omuz kütlesi
    (biri düz tepeli: yapı oturacak sahanlık); tabanda devrik kaya blokları. Her kütle kendi şekli -col.
    Döndürür: (nesneler, sahanlık merkezi, sahanlık kotu)."""
    rnd = random.Random(seed)
    objs = []
    lx, ly = rnd.uniform(-0.12, 0.12) * r0, rnd.uniform(-0.12, 0.12) * r0
    lay = (0.8 + H * 0.02, 1.5 + H * 0.06)          # tabaka kalınlığı boya göre: uzun kulede ince halka pastası olmasın
    o, c, tz = spire(parent, name + "_main", H, r0, r0 * 0.2, seed, p, segs=segs, layer=lay, bottom=-4.0,
                     lean=(lx, ly), cracks=8, ledge=(0.92, 0.99), expo=1.0, shift=r0 * 0.06, nk=1.6,
                     apex_off=(rnd.choice((-1, 1)) * r0 * 0.12, rnd.uniform(-0.5, 0.5) * r0 * 0.12), apex_k=0.9)
    objs.append(o)
    shelf = (None, None)
    nlobe = 3
    a0 = rnd.uniform(0, 2 * math.pi)
    for i in range(nlobe):
        a = a0 + i * 2 * math.pi / nlobe + rnd.uniform(-0.5, 0.5)
        d = r0 * rnd.uniform(0.55, 0.75)
        hh = H * rnd.uniform(0.32, 0.62)
        rr = r0 * rnd.uniform(0.45, 0.62)
        flat = flat_shelf and i == 0
        ob, cc, tt = spire(parent, "%s_lobe%d" % (name, i), hh, rr, rr * (0.62 if flat else 0.2), seed * 7 + i, p, segs=segs,
                           layer=lay, bottom=-4.0, top_flat=1.0 if flat else 0.0, cracks=5, ledge=(0.92, 0.99),
                           expo=1.0, shift=rr * 0.06, nk=1.5, flat_frac=0.85, apex_k=0.8,
                           apex_off=(rnd.uniform(-0.3, 0.3) * rr, rnd.uniform(-0.3, 0.3) * rr))
        ob.location = (d * math.cos(a), d * math.sin(a), 0.0)
        if flat:
            shelf = (Vector((cc.x + d * math.cos(a), cc.y + d * math.sin(a), tt)), tt)
        objs.append(ob)
    G = BK.Geo(parent)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        dd = r0 * rnd.uniform(1.05, 1.5)
        boulders(G, p, dd * math.cos(a), dd * math.sin(a), rnd.randint(1, 3), r0 * 0.12, r0 * rnd.uniform(0.10, 0.2),
                 seed * 13 + i, m_list=[p["irock"], p["irock_dk"], p["irock_red"]])
    objs += G.flush()
    return objs, shelf[0], shelf[1]


def bone_col(an, root, name, bone, center, size, mat, suffix="-colonly"):
    """Hareketli zemin çarpışması: ayrı kutu nesnesi (ad = name, Godot'ta StaticBody), animasyonlu kemiğe KEMİK
    ebeveyniyle bağlı -> glb'de kemik düğümünün çocuğu, Godot BoneAttachment ile birlikte taşınır. Dinlenme pozunda bağlanır."""
    if an.rig is None:
        an.build()
    rig = an.rig.obj
    o = K.box(root, name + suffix, center, size, mat)
    arm = rig.data
    old = arm.pose_position
    arm.pose_position = 'REST'
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig
    o.parent_type = 'BONE'
    o.parent_bone = bone
    bpy.context.view_layer.update()
    o.matrix_world = mw
    arm.pose_position = old
    bpy.context.view_layer.update()
    return o


def hillside(parent, name, p, x0, x1, ya, yb, prof, core, seed, res=0.4, side_w=3.5, side_back=0.7, strata=1.3,
             step=0.55, amp=0.35, uv=4.0):
    """B-I1 oyma ev yamacı: kutu blok yerine yamaç kütlesi (yükseklik alanı + etek + taban, kapalı mesh, -col).
    prof = [(y, z)] artan y: yamacın ön kesiti (ön ayak -> cephe üstü -> geriye kademeli tabakalar). core = (xa, xb): kesitin
    tam olduğu cephe aralığı; dışında kütle geriye çekilir ve alçalarak zemine kaynar (yanlar yamaçla birleşir, kutu köşe yok).
    Dik yerlerde tabaka basamakları (yatay raf + dik kırık alın) ve gürültü; düz sahanlıklar dokunulmaz (döşeme oturur).
    Malzeme: üste bakan = açık, yan yüz z bandına göre kaya / koyu / kırmızı tabaka."""
    import bisect
    ys = [q[0] for q in prof]; zs = [q[1] for q in prof]

    def base(y):
        if y <= ys[0]:
            return max(-0.3, zs[0] + (y - ys[0]) * 3.0)
        if y >= ys[-1]:
            return max(-0.3, zs[-1] - (y - ys[-1]) * 3.0)
        i = bisect.bisect_right(ys, y) - 1
        t = (y - ys[i]) / (ys[i + 1] - ys[i])
        return zs[i] + (zs[i + 1] - zs[i]) * t

    def slope(y):
        return abs(base(y + 0.2) - base(y - 0.2)) / 0.4

    sd = seed * 0.173

    def h(x, y):
        d = max(core[0] - x, x - core[1], 0.0)
        yy = y - d * side_back * (1.0 + 0.4 * noise.noise(Vector((x * 0.2, sd, 3.0))))
        z = base(yy)
        st = min(1.0, slope(yy) / 1.5)                       # 0 = düz sahanlık, 1 = dik
        if st > 0.05 and z > 0.2:
            k = strata * (1.0 + 0.25 * noise.noise(Vector((sd, z * 0.3, 5.0))))
            zn = z + 0.45 * noise.noise(Vector((x * 0.25, sd, z * 0.2)))
            q = math.floor(zn / k); fr = zn / k - q
            zq = k * (q + max(0.0, (fr - step) / (1.0 - step)) ** 0.7)
            z = z + (zq - z) * st * 0.8
            z += amp * st * noise.noise(Vector((x * 0.55, y * 0.55, sd + 9.0)))
        fall = 1.0 - 0.95 * (min(1.0, d / side_w) ** 1.2)
        rough = 0.5 * noise.noise(Vector((x * 0.4, y * 0.4, sd + 2.0))) * (1.0 - fall)
        return max(-0.3, z * fall + rough * max(0.0, z) / max(1.0, max(zs)))

    nx = max(2, int(round((x1 - x0) / res))); ny = max(2, int(round((yb - ya) / res)))
    bm = bmesh.new()
    top = [[bm.verts.new((x0 + (x1 - x0) * i / nx, ya + (yb - ya) * j / ny, 0.0)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx + 1):
        for j in range(ny + 1):
            v = top[i][j]
            v.co.z = h(v.co.x, v.co.y)
            if i in (0, nx) or j in (0, ny):
                v.co.z = -0.3
    for i in range(nx):
        for j in range(ny):
            a, b, c, d_ = top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]
            if (a.co - c.co).length < (b.co - d_.co).length:
                fs = (bm.faces.new((a, b, c)), bm.faces.new((a, c, d_)))
            else:
                fs = (bm.faces.new((a, b, d_)), bm.faces.new((b, c, d_)))
            cq = (a.co + b.co + c.co + d_.co) / 4          # tabaka bandı dörtgen başına (üçgen dişi olmasın)
            band = int(math.floor((cq.z + 0.5 * noise.noise(Vector((cq.x * 0.15, sd, 1.0)))) / strata))
            for ff in fs:
                ff.material_index = (0, 2, 4, 2, 0, 2)[band % 6] if band >= 0 else 2
    ring = [top[i][0] for i in range(nx + 1)] + [top[nx][j] for j in range(1, ny + 1)] + \
           [top[i][ny] for i in range(nx - 1, -1, -1)] + [top[0][j] for j in range(ny - 1, 0, -1)]
    low = [bm.verts.new((v.co.x, v.co.y, -0.6)) for v in ring]
    n = len(ring)
    for k in range(n):
        bm.faces.new((ring[(k + 1) % n], ring[k], low[k], low[(k + 1) % n]))
    bm.faces.new(low)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nrm = f.normal
        c = f.calc_center_median()
        if nrm.z > 0.72:
            f.material_index = 1
        elif len(f.verts) != 3:
            f.material_index = 2
        ax = max(range(3), key=lambda i: abs(nrm[i]))
        for lp in f.loops:
            q = lp.vert.co
            lp[uvl].uv = ((q.y, q.z) if ax == 0 else (q.x, q.z) if ax == 1 else (q.x, q.y))
            lp[uvl].uv = (lp[uvl].uv[0] / uv, lp[uvl].uv[1] / uv)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for mm in (p["irock"], p["irock_lt"], p["irock_dk"], p["dirt"], p["irock_red"]):
        me.materials.append(mm)
    o = bpy.data.objects.new(name + "_M_iwa_rock-col", me)
    K._link(o, parent)
    for poly in me.polygons:
        poly.use_smooth = False
    return o


def cliff_stair(G, root, p, rock, center, z_top, a0, sense=-1, width=2.2, inset=1.3, n_rise=12, cut_h=7.0, name="cst"):
    """Kaya kütlesinin dış yüzüne OYULMUŞ, zeminden z_top platosuna çıkan merdiven yolu (kaya çevresinde sarmal):
    12 rıhtlı kollar + 2,4 m sahanlıklar (iwa_carved_stair modül ölçüsü: basış 0,34, rıht <= 0,16). Yol kaya yüzünün
    inset m içine oyulur (iç yanda kaya duvarı, dışta oyuk açık + taş korkuluk 1,1 m). Kaya yüzü ışınla ölçülür (gerçek
    şekil). sense = -1 saat yönü. Döndürür: (Cutter, varış noktası). Cutter'ı carve([rock], cut) ile uygula."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(rock, dg)
    C = Vector((center[0], center[1], 0.0))
    mw = rock.matrix_world; mi = mw.inverted()

    def rsurf(a, z):
        u = Vector((math.cos(a), math.sin(a), 0.0))
        o = C + u * 90.0 + Vector((0, 0, z))
        hit = bvh.ray_cast(mi @ o, mi.to_3x3() @ (-u))
        if hit[0] is None:
            return 20.0
        q = mw @ hit[0]
        return (Vector((q.x, q.y, 0)) - C).length

    def r_at(a, z):
        return min(rsurf(a + k * 0.03, z + dz) for k in (-1, 0, 1) for dz in (0.3, 1.5))

    nfl = math.ceil(z_top / (n_rise * R_MAX) - 1e-6)
    R = z_top / (nfl * n_rise)
    cut = Cutter()
    a = a0
    z = 0.0
    P = C + Vector((math.cos(a), math.sin(a), 0)) * (r_at(a, 0.0) - inset - width / 2)
    hw = width / 2
    for k in range(nfl):
        for seg in ("fl", "ld") if k < nfl - 1 else ("fl",):
            L = n_rise * TREAD if seg == "fl" else LAND
            dz = n_rise * R if seg == "fl" else 0.0
            rcur = (Vector((P.x, P.y, 0)) - C).length
            an = a + sense * L / max(rcur, 1.0)
            rt = r_at(an, z + dz) - inset - hw
            T = C + Vector((math.cos(an), math.sin(an), 0)) * rt
            d = Vector((T.x - P.x, T.y - P.y, 0)).normalized()
            E = Vector((P.x, P.y, 0)) + d * L
            mid = (Vector((P.x, P.y, 0)) + E) / 2
            out = (mid - C); out.z = 0; out.normalize()
            sv = UP.cross(d)
            if sv.dot(out) < 0:
                sv = -sv                       # sv = dışa
            nm = "%s%d%s" % (name, k, seg)
            if seg == "fl":
                I_top, _ = flight(G, root, p, nm, (P.x, P.y, z), d, n_rise, width, fill_to=z - 0.8, R=R)
            else:
                G.obox(p["carve"], ((P.x + E.x) / 2, (P.y + E.y) / 2, z - 0.4), d, sv, (L + 0.02, width, 0.8), col=True)
                G.obox(p["pave"], ((P.x + E.x) / 2, (P.y + E.y) / 2, z - 0.03), d, sv, (L, width, 0.06), col=True)
            # dış korkuluk (basamak çizgisi üstünde, genişliğin içinde)
            ea = Vector((P.x, P.y, z)) + sv * (hw - 0.12)
            eb = Vector((E.x, E.y, z + dz - (R if seg == "fl" else 0.0))) + sv * (hw - 0.12)
            slope_wall(G, root, p, nm + "_w", ea, eb, t=0.2)
            # oyuk: iç kaya duvarından dışa, yol tabanından cut_h yukarı (ucu uca bindirmeli)
            e0 = Vector((P.x, P.y, 0)) - d * 0.3; e1 = E + d * 0.3
            zb0, zb1 = z - 0.06 - 0.3 * R, z + dz - 0.06 + 0.3 * R if seg == "fl" else z - 0.06
            si = -sv * (hw + 0.02); so = sv * (hw + 12.0)
            pts = [e0 + si + Vector((0, 0, zb0)), e1 + si + Vector((0, 0, zb1)), e1 + so + Vector((0, 0, zb1)), e0 + so + Vector((0, 0, zb0))]
            cut.hexa(pts + [q + Vector((0, 0, cut_h)) for q in pts])
            P = E
            z += dz
            a = math.atan2(P.y - C.y, P.x - C.x)
    print("CLIFF_STAIR", name, "flights=%d rise=%.4f end=(%.1f,%.1f,%.2f)" % (nfl, R, P.x, P.y, z))
    return cut, Vector((P.x, P.y, z))
