"""Mağara ağızları (10_ASSET_LISTESI §N "mağara ağzı biyoma göre 6 tür" + maden çerçeveli granit), 01_HARITA §6.
Her biri: tek başına duran kaya kütlesi (34-40 m geniş, 16-22 m yüksek; iki yanı geri kıvrılıp alçalan omuz, arkası
yamaca gömülür) + içinde gerçek AÇIKLIK: 15-25 m derin boğaz, yürünebilir taban (hafif iner), yuvarlak kapalı dip.
Açıklık boolean ile kaya katısından oyulur -> iç duvar / tavan / taban kayanın kendi yüzleri, çarpışma = görselin kendisi.
İç yüzler derinlikle koyulaşan ton (boyalı arka plan gibi); taban ayrı renk. Orijin: ağız önü taban ortası (z=0),
ağız -Y'ye bakar. Tavan / çatlak / boğaz şekli her biyomun kendi kayasından:
- forest: yosunlu yeşil-gri kaya, ağzın üstünden sarkan kalın ağaç kökleri + ince kök sakalları (Ölüm Ormanı kök mağarası)
- canyon: kızıl-okr kumtaşı katmanlar, rüzgârla genişlemiş alçak geniş ağız, kum taban (Suna kanyon mezarı girişi)
- granite: gri granit levhalar, dar yüksek yarık ağız (Iwa)
- mine: aynı granit + düz kesilmiş tünel, ahşap destek çerçeveleri, ray, giriş başlığı (Iwa madeni)
- ice: mavi buz, köşeli kristal yüzler, kar örtüsü, ağızda / tavanda buz sarkıtları, iç yüzler hafif ışıyan mavi (Shimo)
- volcanic: siyah volkanik kaya, tabanda ve yüzde ışıyan lav çatlağı (emisyon), ağız çevresi kavrulmuş (Yu volkan tüneli)
- sea: koyu ıslak kıyı kayası, tabanı su altında (yarı batık), sağ duvarda yürünebilir raf, su yüzü (Kiri mercan mağarası)
Kullanım: blender -b --python cave_mouth.py -- [forest canyon granite mine ice volcanic sea]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _flora_kit as F
import _nature as N
import _cliff_kit as C

V = Vector


def bump(x, c, w):
    u = abs(x - c) / w
    return 0.0 if u >= 1 else 0.5 + 0.5 * math.cos(math.pi * u)


STYLES = {
    "forest": dict(W=36, H=18, D=30, ground=(0.36, 0.48, 0.28), mouth=(9.0, 7.5), end=(4.5, 4.0), Lin=20.0,
                   cols=[(0.66, 0.70, 0.64), (0.60, 0.64, 0.60), (0.70, 0.72, 0.66)], top=(0.40, 0.58, 0.28),
                   floor=(0.42, 0.36, 0.28), kind="block", amp=0.6, tex="flora_rock"),
    "canyon": dict(W=40, H=16, D=30, ground=(0.80, 0.62, 0.42), mouth=(13.0, 6.5), end=(5.0, 3.8), Lin=18.0,
                   cols=[(0.80, 0.44, 0.30), (0.92, 0.64, 0.44), (0.99, 0.82, 0.70), (0.66, 0.36, 0.26)], top=(0.98, 0.80, 0.62),
                   floor=(0.92, 0.74, 0.52), kind="block", amp=0.9, tex="flora_rock_streak"),
    "granite": dict(W=34, H=22, D=30, ground=(0.50, 0.50, 0.44), mouth=(6.5, 10.0), end=(4.0, 5.0), Lin=22.0,
                    cols=[(0.92, 0.92, 0.94), (0.84, 0.87, 0.95), (0.95, 0.93, 0.90)], top=(0.76, 0.80, 0.66),
                    floor=(0.62, 0.60, 0.56), kind="block", amp=0.5, tex="flora_rock_streak"),
    "mine": dict(W=34, H=20, D=30, ground=(0.50, 0.50, 0.44), mouth=(5.0, 4.6), end=(5.0, 4.6), Lin=22.0,
                 cols=[(0.92, 0.92, 0.94), (0.84, 0.87, 0.95), (0.95, 0.93, 0.90)], top=(0.76, 0.80, 0.66),
                 floor=(0.50, 0.44, 0.38), kind="block", amp=0.5, tex="flora_rock_streak"),
    "ice": dict(W=34, H=18, D=30, ground=(0.86, 0.90, 0.94), mouth=(9.0, 8.0), end=(4.5, 4.5), Lin=20.0,
                cols=[(0.80, 0.92, 1.0), (0.70, 0.86, 0.98), (0.88, 0.96, 1.0)], top=(0.97, 0.98, 1.0),
                floor=(0.86, 0.94, 1.0), kind="lean", amp=0.8, tex=None),
    "volcanic": dict(W=36, H=17, D=30, ground=(0.30, 0.28, 0.27), mouth=(8.0, 7.0), end=(4.0, 4.0), Lin=21.0,
                     cols=[(0.50, 0.47, 0.48), (0.42, 0.40, 0.42), (0.56, 0.50, 0.48)], top=(0.60, 0.55, 0.48),
                     floor=(0.30, 0.27, 0.27), kind="block", amp=0.8, tex="flora_rock_streak"),
    "sea": dict(W=38, H=18, D=30, ground=(0.30, 0.52, 0.62), mouth=(12.0, 11.0), end=(5.0, 4.5), Lin=22.0,
                cols=[(0.66, 0.68, 0.70), (0.58, 0.62, 0.66), (0.72, 0.72, 0.70)], top=(0.50, 0.66, 0.38),
                floor=(0.40, 0.42, 0.40), kind="block", amp=0.7, tex="flora_rock_streak"),
}


def build(style):
    S = STYLES[style]
    name = "cave_mouth_" + style
    K.reset()
    K.mat("_ground", S["ground"])
    root = K.root(name)
    rnd = random.Random(len(style) * 7 + ord(style[0]))
    hang = None
    vs = rnd.randrange(100)
    W, H, D = S["W"], S["H"], S["D"]
    bottom = -6.0 if style == "sea" else -3.0
    # ---- katmanlar
    spec, z, i = [], bottom, 0
    while z < H - 1:
        th = rnd.uniform(2.0, 4.0) if style == "canyon" else rnd.uniform(3.0, 6.0)
        kind = S["kind"]
        if style == "canyon" and i % 2 == 1:
            kind, th = "soft", rnd.uniform(1.0, 1.8)
        step = rnd.uniform(1.0, 2.2) if kind != "soft" else rnd.uniform(1.2, 2.0)
        if style == "canyon" and i % 2 == 0 and i > 0:
            step = -0.8
        spec.append((th, kind, S["amp"] if kind != "soft" else 1.0, step, S["cols"][i % len(S["cols"])], 1.0))
        z += th; i += 1
    w = C.Wall(W, H, D, seed=vs, vseed=vs, bottom=bottom, dx=1.0, dz=1.6, edge=0.01, noise_amp=0.05)
    w.set_bands(spec)
    # levhalar (granit / buz / volkanik köşeli; orman yuvarlak blok)
    xj = -W / 2 + rnd.uniform(2, 4)
    while xj < W / 2 - 2:
        w.joints.append(xj); xj += rnd.uniform(3.0, 7.0)
    sa = {"granite": 1.6, "mine": 1.6, "ice": 1.4, "volcanic": 1.2, "forest": 0.9, "canyon": 1.0, "sea": 1.0}[style]
    w.slab = [[rnd.uniform(-sa, sa) for _ in spec] for _ in range(len(w.joints) + 1)]
    if style in ("granite", "mine", "ice"):
        tx = [rnd.uniform(-0.3, 0.3) for _ in w.slab]
        jx = [-W / 2] + w.joints + [W / 2]
        w.feats.append(lambda x, z: tx[w.slab_of(x)] * (x - 0.5 * (jx[w.slab_of(x)] + jx[w.slab_of(x) + 1])))
    # ağız çevresi: hafif içe çekilmiş giriş nişi (ağız yüzü kayanın önünde değil, içinde)
    mw, mh = S["mouth"]
    w.feats.append(lambda x, z: 2.2 * max(0.0, 1.0 - math.hypot(x / (mw * 1.05), max(0.0, z) / (mh * 1.45))) ** 0.7)
    # omuzlar: iki yanda geri kıvrılır + alçalır (tek başına duran kayalık)
    bd = w.depth

    def depth(x, z):
        u = abs(x) / (W / 2)
        s = C.ss(0.30, 1.0, u)
        d = bd(x, z)
        d += s ** 1.3 * (D - 2.0 - d) * (0.45 + 0.55 * C.ss(bottom, H, z))
        return min(d, D - 1.0)
    w.depth = depth
    w.zscale = lambda x: (1.0 - 0.62 * C.ss(0.12, 1.0, abs(x) / (W / 2))) * (1.0 + 0.12 * noise.noise(V((x * 0.12, vs, 1.0))))
    rock = w.build_bm()
    # ---- boğaz (tünel katısı)
    y_front = min(depth(xx, 2.0) for xx in (-mw / 2, 0.0, mw / 2))
    y0, y1 = y_front - 6.0, y_front + S["Lin"]
    ew, eh = S["end"]
    sea = style == "sea"
    mine = style == "mine"

    def sec(t):
        tt = C.ss(0.0, 0.45, t)
        wv = mw + (ew - mw) * tt
        hv = mh + (eh - mh) * tt
        if t > 0.86:                         # yuvarlak dip
            k = math.cos((t - 0.86) / 0.14 * math.pi / 2) ** 0.6
            wv *= max(0.18, k); hv *= max(0.25, k)
        if mine:
            hw = wv / 2
            return [(-hw, 0.0), (hw, 0.0), (hw * 1.02, hv * 0.7), (hw * 0.7, hv * 0.98), (-hw * 0.7, hv), (-hw * 1.02, hv * 0.7)]
        if sea:
            return C.arch_section(wv, hv, vs + t * 3, n=14, ledge=(wv * 0.18, 0.45), floor_drop=2.2, jag=0.10)
        return C.arch_section(wv, hv, vs + t * 3, n=14, jag=0.14 if style != "ice" else 0.2)
    path_x = lambda t: 1.2 * math.sin(t * 2.4 + vs) * C.ss(0.2, 0.8, t)
    floor_z = (lambda t: 0.0) if sea else (lambda t: -1.2 * C.ss(0.15, 0.9, t))
    tun = C.Tunnel(y0, y1, 26, sec, path_x=path_x, floor_z=floor_z)
    rbm = C.boolean_diff(rock, [tun.bm()])
    # ---- renk
    if S["tex"] is None:      # buz: dokusuz, parlak düz yüz (köşeli kristal)
        m_rock = F.vc_only_mat("M_cave_" + style, (1.0, 1.0, 1.0), rough=0.25)
    else:
        m_rock = F.tex_vc_mat("M_cave_" + style, S["tex"], (1.0, 1.0, 1.0), normal=False)
    m_glow = None
    if style == "ice":
        m_glow = K.mat("M_cave_ice_glow", (0.70, 0.90, 1.0), rough=0.2, emit=(0.35, 0.70, 1.0))
        m_glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    if style == "volcanic":
        m_glow = K.mat("M_cave_lava_glow", (1.0, 0.42, 0.10), rough=0.6, emit=(1.0, 0.32, 0.05))
        m_glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0

    def unz(x, z):            # omuz alçaltmasını (zscale) geri al -> katman / derinlik tablosundaki z
        return z / w.zscale(x) if z > 0 else z

    def inside(c):
        z0 = unz(c.x, c.z)
        return c.y > depth(c.x, max(bottom, min(H, z0))) + 0.6 and abs(c.x) < mw * 0.75 + 1.5 and c.z < mh + 1.5

    def fn(c, n):
        cz = unz(c.x, c.z)
        k, b = w.band_of(cz)
        j = w.slab_of(c.x)
        col = b["col"] if style in ("canyon", "sea") else S["cols"][(j * 7 + k) % len(S["cols"]) if style == "volcanic" else j % len(S["cols"])]
        col = C.mul(col, 1.0 + 0.05 * (C.h01(j, k) - 0.5))
        s = C.shade(n, down=0.72) if style != "forest" else C.shade_soft(n)
        if style == "ice":
            s = C.shade(n, up=1.05, hi=1.0, mid=0.9, lo=0.8, down=0.78)
        mi = 0
        if inside(c):
            dd = C.ss(y_front, y1 - 2.0, c.y)
            if n.z > 0.6 and c.z < 0.6:
                col = S["floor"]; s = 1.0 - 0.45 * dd
            else:
                s = (0.86 - 0.5 * dd) * (1.0 if n.z > -0.4 else 0.85)
            if style == "ice":
                col = C.mixc(col, (0.45, 0.75, 1.0), 0.5); s = max(s, 0.75)
                if n.z <= 0.6:
                    mi = 1
            if style == "volcanic" and c.z < 2.0:
                col = C.mixc(col, (0.95, 0.45, 0.20), 0.6 * (1 - c.z / 2.0)); s = max(s, 0.7)
            if sea and c.z < 0.6:
                col = C.mixc(col, (0.20, 0.30, 0.28), 0.6)
        else:
            if n.z > 0.62:
                if c.z > 2.0 and (c.z > w.zscale(c.x) * H - 0.6 or style in ("forest", "sea", "ice")):
                    col = S["top"]
                elif style in ("forest", "sea"):
                    col = C.mixc(col, S["top"], 0.6)
            if sea and c.z < 1.6:          # ıslak dalga bandı + midye beyazı
                col = C.mixc(col, (0.22, 0.26, 0.24), 0.7) if c.z < 1.0 else (0.80, 0.80, 0.74)
            if style == "volcanic" and abs(c.x) < mw * 0.9 and c.z < mh + 2.5 and c.y < y_front + 2.0:
                col = C.mul(col, 0.75)    # kavrulmuş ağız
            s *= 0.86 + 0.14 * C.ss(bottom, 6.0, c.z)
        return (mi, C.mul(col, s))
    mats = [m_rock] + ([m_glow] if m_glow else [])
    F.bm_obj(root, name + "_rock", rbm, mats, fn, tile=6.0, suffix="-col", smooth=(style == "forest"))
    bpy.context.view_layer.update()
    rock_o = [o for o in root.children if o.name.startswith(name + "_rock")][0]
    bvh = C.bvh_of([rock_o])

    def roof_at(x, y, zf=0.3):
        hit = bvh.ray_cast(V((x, y, zf)), V((0, 0, 1)), 40)
        return hit[0]

    # ---- içte moloz (yürünebilir, çarpışmalı)
    fr = lambda c, n: (0, C.mul(C.mixc(S["cols"][0], S["floor"], 0.3), C.shade(n) * 0.8))
    if not sea:
        for i in range(4):
            t = rnd.uniform(0.25, 0.7)
            yy = y0 + (y1 - y0) * t
            xx = path_x(t) + rnd.choice((-1, 1)) * rnd.uniform(1.2, 2.0)
            s = rnd.uniform(0.6, 1.3)
            C.rock_piece(root, "%s_rubble%d" % (name, i), (s * 1.4, s, s * 0.8), vs + i * 3, (xx, yy, floor_z(t)), rnd.uniform(0, 6.3),
                         m_rock, fr, cuts=6, sub=1, amp=0.1, tile=2.0)
    # ---- biyoma özgü ekler
    if style in ("granite", "canyon", "forest", "sea"):     # sarkıtlar
        ms = m_rock
        bm = bmesh.new()
        for i in range(10):
            t = rnd.uniform(0.3, 0.85); yy = y0 + (y1 - y0) * t
            xx = path_x(t) + rnd.uniform(-1.5, 1.5)
            r = roof_at(xx, yy)
            if r is None or r.z > 12:
                continue
            L = rnd.uniform(0.5, 1.6)
            cn = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.02, radius2=rnd.uniform(0.15, 0.3), depth=L)
            bmesh.ops.translate(bm, vec=(xx, yy, r.z - L / 2 + 0.1), verts=cn["verts"])
        F.bm_obj(root, name + "_stalactites", bm, [ms], lambda c, n: (0, C.mul(S["cols"][0], 0.55)), tile=1.0)
    if style == "forest":
        hang = roots_and_beard(root, name, rnd, w, depth, mw, mh, bvh)
    if style == "ice":
        icicles(root, name, rnd, mw, mh, y_front, y0, y1, path_x, roof_at, bvh)
    if style == "volcanic":
        lava(root, name, rnd, m_glow, y_front, y1, path_x, floor_z, bvh, mw, mh, depth)
    if style == "mine":
        mine_frames(root, name, rnd, y_front, y1, path_x, floor_z, S)
    if sea:
        wm = K.mat("M_cave_sea_water", (0.20, 0.46, 0.52), rough=0.08)
        wm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.78
        wm.surface_render_method = 'BLENDED'
        K.box(root, name + "_water", (0, (y0 + y1) / 2 - 4, -0.05), (W * 0.9, (y1 - y0) + 8, 0.02), wm)
    if hang is not None:
        an = C.hang_sway(root, name, hang[0], hang[1], amp=3.5)
        C.finish_anim(root, name, an, views=((24, 8), (-40, 14), (8, 3)))
    else:
        C.finish(root, name, views=((24, 8), (-40, 14), (8, 3)))


def roots_and_beard(root, name, rnd, w, depth, mw, mh, bvh):
    """ağzın üstünden sarkan kalın kökler (yukarıdaki ağaçtan) + ince kök sakalları. Kökler kaya yüzüne yapışarak iner
    (her adım ışınla yüzeye oturur), ağız dudağına gelince boşlukta serbest sarkar; yol boyu incelir ve dallanır."""
    mb = N.MB()
    m_bark = K.mat_tex("M_cave_root", "bark_broadleaf", tint=(0.62, 0.50, 0.40))

    def hug(p, r):
        hit = bvh.ray_cast(V((p.x, p.y - 12.0, p.z)), V((0, 1, 0)), 40)
        if hit[0] is None or hit[1].y > 0.3:
            return None
        return hit[0] + hit[1] * (r * 0.8)

    mbh = N.MB()                 # serbest sarkan parçalar (rüzgârda salınır)
    hpaths = []

    def grow(start, r0, steps, spread, seed, depth_i=0):
        pts = [start]
        p = start.copy()
        free = False
        fi = None
        for k in range(steps):
            q = p + V((spread * rnd.uniform(0.2, 1.0) + rnd.uniform(-0.3, 0.3), 0, -rnd.uniform(1.0, 1.7)))
            if q.z < 0.2:
                break
            h = None if free else hug(q, r0)
            if h is None or (abs(h.x) < mw * 0.42 and h.z < mh * 0.95 and h.y > depth(h.x, max(0.0, h.z)) + 0.8):
                if not free:
                    fi = len(pts) - 1
                free = True              # ağız boşluğu: serbest sarkar
                q = V((q.x, p.y - 0.15, q.z))
            else:
                q = h
            pts.append(q); p = q
            if depth_i == 0 and k in (2, 4) and rnd.random() < 0.7 and not free:
                grow(q, r0 * 0.5, steps - k, -spread + rnd.uniform(-0.4, 0.4), seed + k, 1)
        if len(pts) > 1:
            radii = [r0 * (1 - 0.88 * i / (len(pts) - 1)) for i in range(len(pts))]
            if fi is None:
                N.tube(mb, pts, radii, 0, segs=6, u_rep=1, v_len=1.5, seed=seed)
            else:
                if fi >= 1:
                    N.tube(mb, pts[:fi + 1], radii[:fi + 1], 0, segs=6, u_rep=1, v_len=1.5, seed=seed)
                if len(pts) - fi >= 2:
                    N.tube(mbh, pts[fi:], radii[fi:], 0, segs=6, u_rep=1, v_len=1.5, seed=seed + 1)
                    hpaths.append(pts[fi:])
    for i in range(8):
        x0 = rnd.uniform(-mw * 0.85, mw * 0.85)
        ztop = w.zscale(x0) * w.H
        hit = bvh.ray_cast(V((x0, depth(x0, w.H * 0.9) - 6.0, ztop - 1.2)), V((0, 1, 0)), 40)
        if hit[0] is None:
            continue
        top = hit[0] + V((0, 1.5, 1.2))       # tepe toprağından çıkar
        r0 = rnd.uniform(0.28, 0.5)
        grow(top, r0, rnd.randint(7, 12), rnd.choice((-1, 1)) * rnd.uniform(0.1, 0.5), i * 13)
    o = mb.build(root, name + "_roots", [m_bark])
    # kök sakalı: ağız dudağından sarkan ince lifler (düz renk)
    for i in range(26):
        x0 = rnd.uniform(-mw * 0.5, mw * 0.5)
        top = V((x0, depth(x0, mh) + rnd.uniform(0.2, 1.5), mh * rnd.uniform(0.82, 0.98)))
        hit = bvh.ray_cast(top - V((0, 0, 2.0)), V((0, 0, 1)), 10)
        if hit[0] is not None:
            top = hit[0]
        L = rnd.uniform(0.8, 2.6)
        pts = [top, top + V((rnd.uniform(-0.1, 0.1), 0, -L * 0.5)), top + V((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.1, 0.1), -L))]
        N.tube(mbh, pts, [0.05, 0.035, 0.012], 0, segs=4, seed=i)
        hpaths.append(pts)
    oh = mbh.build(root, name + "_hanging", [m_bark])
    return oh, hpaths


def icicles(root, name, rnd, mw, mh, y_front, y0, y1, path_x, roof_at, bvh):
    m = K.mat("M_cave_icicle", (0.82, 0.94, 1.0), rough=0.15)
    bm = bmesh.new()
    n = 0
    for i in range(40):
        if i < 22:
            x = rnd.uniform(-mw * 0.55, mw * 0.55); y = y_front + rnd.uniform(-0.5, 2.5)
        else:
            t = rnd.uniform(0.15, 0.8); y = y0 + (y1 - y0) * t; x = path_x(t) + rnd.uniform(-2.0, 2.0)
        r = roof_at(x, y)
        if r is None or r.z > 14:
            continue
        L = rnd.uniform(0.6, 2.4)
        cn = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.01, radius2=rnd.uniform(0.12, 0.3), depth=L)
        bmesh.ops.translate(bm, vec=(x, y, r.z - L / 2 + 0.08), verts=cn["verts"])
        n += 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    F.bm_obj(root, name + "_icicles", bm, [F.vc_only_mat("M_cave_icicle_vc", (0.86, 0.96, 1.0))],
             lambda c, n_: (0, C.mul((0.80, 0.93, 1.0), C.shade(n_, up=1.1, hi=1.05, mid=0.92, lo=0.8, down=0.75))), tile=1.0)


def lava(root, name, rnd, m_glow, y_front, y1, path_x, floor_z, bvh, mw, mh, depth):
    """ışıyan lav çatlağı: boğazın dibinden ağza tabanda zikzak + ağız yanında yüzde yukarı çatlak; kabuk kenarlı."""
    bm = bmesh.new()
    crust = bmesh.new()

    def strip(target, pts, wdt, lift):
        prev = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(V((0, 0, 1)))
            if side.length < 0.1:
                side = V((1, 0, 0))
            side.normalize()
            ww = wdt * (0.6 + 0.4 * math.sin(i * 1.7))
            a = target.verts.new(p + side * ww + V((0, 0, lift)))
            b = target.verts.new(p - side * ww + V((0, 0, lift)))
            if prev:
                target.faces.new([prev[0], prev[1], b, a])
            prev = (a, b)
    pts = []
    for i in range(22):
        y = (y1 - 3.0) + ((y_front - 4.0) - (y1 - 3.0)) * i / 21
        tt = max(0.0, min(1.0, (y - (y_front - 6.0)) / (y1 - (y_front - 6.0))))
        x = path_x(tt) + 0.6 * math.sin(i * 1.3) + rnd.uniform(-0.2, 0.2)
        hit = bvh.ray_cast(V((x, y, floor_z(tt) + 1.5)), V((0, 0, -1)), 6)
        z = hit[0].z if hit[0] is not None else floor_z(tt)
        pts.append(V((x, y, z)))
    strip(bm, pts, 0.22, 0.03)
    strip(crust, pts, 0.6, 0.015)
    # yüzde çatlak: ağız kenarından yukarı dallanan ince kızgın damar (ışın ile yüzeye oturur, yüzey normaline göre)
    def face_crack(x0, z0, n, dirx, wd):
        pts, x, z = [], x0, z0
        for i in range(n):
            hit = bvh.ray_cast(V((x, -30.0, z)), V((0, 1, 0)), 80)
            if hit[0] is not None:
                pts.append((hit[0] + hit[1] * 0.05, hit[1]))
            x += dirx * rnd.uniform(0.1, 0.7) + rnd.uniform(-0.35, 0.35); z += rnd.uniform(0.5, 1.1)
        prev = None
        for i, (p, nn) in enumerate(pts):
            side = nn.cross(V((0, 0, 1)))
            side = side.normalized() if side.length > 0.1 else V((1, 0, 0))
            ww = wd * (1 - 0.8 * i / max(1, len(pts) - 1))
            a = bm.verts.new(p + side * ww); b = bm.verts.new(p - side * ww)
            if prev:
                bm.faces.new([prev[0], prev[1], b, a])
            prev = (a, b)
        return pts
    for side_x, dx in ((mw * 0.55, 1), (-mw * 0.6, -1)):
        main = face_crack(side_x, 0.3, 9, dx, 0.12)
        if len(main) > 4:
            p = main[3][0]
            face_crack(p.x, p.z, 5, dx * 2.0, 0.07)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    F.bm_obj(root, name + "_lava", bm, [m_glow], lambda c, n: (0, (1.0, 0.8, 0.5)), tile=1.0)
    F.bm_obj(root, name + "_lava_crust", crust, [F.vc_only_mat("M_cave_lava_crust", (1, 1, 1))],
             lambda c, n: (0, (0.55, 0.22, 0.10)), tile=1.0)


def mine_frames(root, name, rnd, y_front, y1, path_x, floor_z, S):
    """maden: ahşap destek çerçeveleri (2 dikme + başlık + tavan kalası), tabanda ray + travers, girişte başlık."""
    wd = F.tex_vc_mat("M_mine_timber", "M_wood", (1.0, 1.0, 1.0), normal=False) if os.path.exists(os.path.join(K.TEX_DIR, "M_wood.png")) else K.mat("M_mine_timber", (0.48, 0.36, 0.24))
    iron = K.mat("M_mine_rail", (0.30, 0.30, 0.32), rough=0.5, metal=0.6)
    mw, mh = S["mouth"]
    hw = mw / 2 - 0.45
    k = 0
    y = y_front + 2.2
    tw = lambda c, n: (0, C.mul((0.56, 0.40, 0.27), C.shade(n)))
    while y < y1 - 3.0:
        t = (y - (y_front - 6.0)) / (y1 - (y_front - 6.0))
        px, fz = path_x(t), floor_z(t)
        top = fz + mh * 0.86
        for sx in (-1, 1):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.32, 0.32, top - fz), verts=bm.verts)
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-sx * 0.06, 3, 'Y'), verts=bm.verts)
            bmesh.ops.translate(bm, vec=(px + sx * (hw - 0.1), y, fz + (top - fz) / 2), verts=bm.verts)
            F.bm_obj(root, "%s_post%d_%d" % (name, k, sx > 0), bm, [wd], tw, tile=1.5, suffix="-col")
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(2 * hw + 0.6, 0.36, 0.36), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(px, y, top + 0.18), verts=bm.verts)
        F.bm_obj(root, "%s_cap%d" % (name, k), bm, [wd], tw, tile=1.5, suffix="-col")
        for q in range(5):     # tavan kalası (bir sonraki çerçeveye)
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.34, 2.6, 0.1), verts=bm.verts)
            bmesh.ops.translate(bm, vec=(px - hw + 0.3 + q * (2 * hw - 0.6) / 4, y + 1.3, top + 0.42), verts=bm.verts)
            F.bm_obj(root, "%s_lag%d_%d" % (name, k, q), bm, [wd], tw, tile=1.5)
        k += 1
        y += 2.6
    # ray + traversler
    yy = y_front - 7.0
    n = 0
    while yy < y1 - 3.5:
        t = max(0.0, (yy - (y_front - 6.0)) / (y1 - (y_front - 6.0)))
        px, fz = path_x(t), floor_z(t)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(1.6, 0.22, 0.12), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(px, yy, fz + 0.06), verts=bm.verts)
        F.bm_obj(root, "%s_tie%d" % (name, n), bm, [wd], lambda c, n_: (0, C.mul((0.44, 0.34, 0.26), C.shade(n_))), tile=1.0)
        n += 1
        yy += 0.8
    for sx in (-0.5, 0.5):
        pts = []
        for i in range(30):
            yy = y_front - 7.0 + (y1 - 3.5 - (y_front - 7.0)) * i / 29
            t = max(0.0, (yy - (y_front - 6.0)) / (y1 - (y_front - 6.0)))
            pts.append((path_x(t) + sx, yy, floor_z(t) + 0.18))
        bm = bmesh.new()
        prev = None
        for p in pts:
            a = bm.verts.new((p[0] - 0.04, p[1], p[2] - 0.06)); b = bm.verts.new((p[0] + 0.04, p[1], p[2] - 0.06))
            c = bm.verts.new((p[0] + 0.04, p[1], p[2] + 0.06)); d = bm.verts.new((p[0] - 0.04, p[1], p[2] + 0.06))
            if prev:
                for (u, v) in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    q = (a, b, c, d)
                    bm.faces.new([prev[u], prev[v], q[v], q[u]])
            prev = (a, b, c, d)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name + "_rail"); bm.to_mesh(me); bm.free(); me.materials.append(iron)
        K._link(bpy.data.objects.new(name + "_rail%d" % (sx > 0), me), root)
    # giriş başlığı: kalın kiriş + iki eğik payanda + ip / fener kancası
    t = 0.2
    px = path_x(0.0)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(2 * hw + 1.6, 0.5, 0.55), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(px, y_front + 0.4, mh * 0.86 + 0.4), verts=bm.verts)
    F.bm_obj(root, name + "_header", bm, [wd], tw, tile=1.5, suffix="-col")
    for sx in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.4, 0.4, mh * 0.86 + 0.5), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(px + sx * (hw + 0.1), y_front + 0.4, (mh * 0.86 + 0.5) / 2), verts=bm.verts)
        F.bm_obj(root, "%s_jamb%d" % (name, sx > 0), bm, [wd], tw, tile=1.5, suffix="-col")


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or list(STYLES)):
    build(v)
