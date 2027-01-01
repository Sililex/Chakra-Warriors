"""Amegakure asset seti ortak parçaları (asset_kit + _prop_anim + _pass_helpers + _kiri_kit üstüne; onları DEĞİŞTİRMEZ).

Kaynak (refs/ame/): Amegakure.png (kademeli kare kuleler, cepheye tırmanan yeşilimsi gri boru demetleri, çıkıntılı kat
saçakları, parmaklıklı pencere bölmeleri, tepede incelen kademe + sivri çubuk / anten tacı), Jiraiya_infiltrates.png (gölün
ortasında iğne gibi kule ormanı, alt katlarda sık gecekondu dokusu, pencerelerde küçük ışıklar), Pain_s_Tower.png (en yüksek
kulede org borusu gibi dikey boru demeti, morumsu beton, pas lekeli borular; kanon yüzler alınmadı), Kakashi_at_Amegakure.png
(ıslak taş döşeme, birikinti), Hidden_Doorway_Technique.png (beton duvar, çatlak, dikey ince borular), Team_25 (ıslak duvar).
Plan: DUNYA_PLANI §7 (K-1 batık sokak, K0 gecekondu, K1-K2 balkon + boru üstü ızgara, K3 kule tepesi + Lider Kulesi, K4 taç).
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK


def pal():
    p = KK.pal()
    t = KK._tex_or_flat
    p["conc"] = t("M_ame_concrete", "M_concrete", (0.46, 0.45, 0.44), (0.66, 0.63, 0.60), tile=3.0)
    p["conc_dk"] = t("M_ame_concrete_dark", "M_concrete", (0.34, 0.33, 0.33), (0.48, 0.46, 0.45), tile=3.0)
    p["conc_lead"] = t("M_ame_concrete_violet", "M_concrete", (0.40, 0.35, 0.43), (0.58, 0.50, 0.63), tile=3.0)
    p["conc_lead_dk"] = t("M_ame_concrete_violet_dark", "M_concrete", (0.30, 0.26, 0.33), (0.44, 0.38, 0.48), tile=3.0)
    p["stone_old"] = t("M_ame_stone_old", "M_stone", (0.42, 0.43, 0.44), (0.62, 0.64, 0.66), tile=2.0)
    p["stain"] = K.mat("M_ame_rain_stain", (0.17, 0.18, 0.20), rough=0.35)
    p["apipe"] = K.mat("M_ame_pipe", (0.47, 0.55, 0.53), rough=0.45, metal=0.35)
    p["apipe_dk"] = K.mat("M_ame_pipe_dark", (0.36, 0.42, 0.42), rough=0.5, metal=0.35)
    p["apipe_gray"] = K.mat("M_ame_pipe_gray", (0.50, 0.52, 0.56), rough=0.45, metal=0.35)
    p["rust_spot"] = K.mat("M_ame_rust", (0.50, 0.31, 0.20), rough=0.85)
    p["win_cold"] = K.mat("M_ame_window_cold", (0.80, 0.90, 1.0), emit=(0.62, 0.80, 1.0))
    p["win_dark"] = K.mat("M_ame_window_dark", (0.10, 0.12, 0.15), rough=0.2)
    p["grate"] = K.mat("M_ame_grate", (0.24, 0.26, 0.28), rough=0.5, metal=0.6)
    p["steel"] = K.mat("M_ame_steel", (0.34, 0.37, 0.40), rough=0.5, metal=0.5)
    p["tin"] = K.mat("M_ame_tin", (0.56, 0.58, 0.58), rough=0.5, metal=0.5)
    p["tin_rust"] = K.mat("M_ame_tin_rust", (0.50, 0.34, 0.24), rough=0.8, metal=0.2)
    p["tin_blue"] = K.mat("M_ame_tin_blue", (0.36, 0.46, 0.54), rough=0.6, metal=0.3)
    p["tin_green"] = K.mat("M_ame_tin_green", (0.38, 0.48, 0.40), rough=0.6, metal=0.3)
    p["plank"] = p["wood_wet"]
    p["tarp"] = K.mat("M_ame_tarp", (0.34, 0.44, 0.50), rough=0.9)
    lw = K.mat("M_water", (0.36, 0.44, 0.48), rough=0.06)
    lw.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.78
    lw.surface_render_method = 'BLENDED'
    lw.use_backface_culling = False
    p["lake"] = lw
    return p


# ------------------------------------------------------------------ yüz çerçevesi (duvara yerleştirme)
class Face:
    """Duvar yüzü: O = yüz üstünde taban noktası (z=0), n dış normal (yatay), u = yüz boyunca yatay eksen.
    box(a, d, z, w, depth, h): a = u boyunca, d = normal boyunca (0 = duvar yüzü), z = yükseklik (merkez)."""

    def __init__(self, O, n, half=1.0):
        self.n = Vector((n[0], n[1], 0)).normalized()
        self.u = Vector((self.n.y, -self.n.x, 0))
        self.O = Vector((O[0], O[1], 0))
        self.half = half
        self.yaw = math.atan2(self.u.y, self.u.x)

    def at(self, a, d, z):
        return self.O + self.u * a + self.n * d + Vector((0, 0, z))

    def box(self, parent, name, a, d, z, w, depth, h, mat, col=False):
        return K.box(parent, name, self.at(a, d, z), (w, depth, h), mat, rot=(0, 0, self.yaw), col=col)

    def door_yaw(self):
        return math.atan2(self.n.x, -self.n.y)


def sq_faces(cx, cy, hx, hy):
    return [Face((cx + hx, cy), (1, 0), hy), Face((cx, cy + hy), (0, 1), hx),
            Face((cx - hx, cy), (-1, 0), hy), Face((cx, cy - hy), (0, -1), hx)]


def cyl_face(cx, cy, r, ang):
    n = (math.cos(ang), math.sin(ang))
    return Face((cx + r * n[0], cy + r * n[1]), n, 0.6)


# ------------------------------------------------------------------ cephe ayrıntısı
def win_strip(F, parent, tag, a, z0, z1, p, rnd, objs, lits, lit=0.22, w=0.9, floor=3.2, pier=None):
    """Dikey pencere şeridi: koyu cam bant + iki yanda çıkıntılı beton ayak + kat kirişleri + 2 dikey parmaklık;
    bazı katlarda soğuk ışıklı pencere (emissive, camın önünde)."""
    h = z1 - z0
    if h < 1.5:
        return
    zc = (z0 + z1) / 2
    pier = pier or p["conc_dk"]
    objs.append(F.box(parent, tag + "_g", a, 0.02, zc, w, 0.08, h, p["win_dark"]))
    for s in (-1, 1):
        objs.append(F.box(parent, tag + "_p%d" % s, a + s * (w / 2 + 0.09), 0.08, zc, 0.18, 0.2, h + 0.2, pier))
    nf = max(1, int(round(h / floor)))
    fh = h / nf
    for k in range(1, nf):
        objs.append(F.box(parent, tag + "_m%d" % k, a, 0.07, z0 + k * fh, w, 0.12, 0.16, pier))
    for s in (-0.22, 0.22):
        objs.append(F.box(parent, tag + "_b%d" % int(s * 100), a + s * w, 0.11, zc, 0.04, 0.04, h, p["grate"]))
    for k in range(nf):
        if rnd.random() < lit:
            lits.append(F.box(parent, tag + "_l%d" % k, a, 0.065, z0 + (k + 0.55) * fh, w - 0.12, 0.03, fh * 0.55, p["win_cold"]))


def stains(F, parent, tag, z_top, half, p, rnd, n, objs, lmin=1.5, lmax=7.0):
    """Saçak altından inen yağmur izi lekeleri: duvardan 2 cm kabarık ince koyu plakalar (gerçek 3B), uca doğru daralan."""
    for i in range(n):
        a = rnd.uniform(-half + 0.3, half - 0.3)
        L = rnd.uniform(lmin, lmax)
        w = rnd.uniform(0.3, 0.8)
        objs.append(F.box(parent, "%s_st%d" % (tag, i), a, 0.012, z_top - L / 2, w, 0.022, L, p["stain"]))
        objs.append(F.box(parent, "%s_sx%d" % (tag, i), a + rnd.uniform(-0.05, 0.05), 0.014, z_top - L - 0.6, w * 0.45, 0.024, 1.2, p["stain"]))


def rust_spots(parent, tag, pts_r, p, rnd, objs, n=6):
    """Boru üstüne pas lekeleri: (merkez, yarıçap, eksen) listesinden rastgele yerlere ince kavisli plaka."""
    for i in range(n):
        c, r, ax = pts_r[rnd.randrange(len(pts_r))]
        ax = Vector(ax).normalized()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(up).normalized(); v = ax.cross(u)
        ang = rnd.uniform(0, 2 * math.pi)
        nrm = u * math.cos(ang) + v * math.sin(ang)
        pos = Vector(c) + ax * rnd.uniform(-1.0, 1.0) + nrm * (r + 0.004)
        o = K.box(parent, "%s_r%d" % (tag, i), (0, 0, 0), (rnd.uniform(0.08, 0.22), rnd.uniform(0.12, 0.4), 0.012), p["rust_spot"])
        o.location = pos
        o.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler()
        objs.append(o)


def rivet_ring(parent, tag, c, ax, r, p, objs, n=14, mat=None):
    """Boru çevresinde perçin sırası + ek bileziği (dev boru levha eki)."""
    ax = Vector(ax).normalized(); c = Vector(c)
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(up).normalized(); v = ax.cross(u)
    objs.append(PH.pipe(parent, tag + "_band", c - ax * 0.09, c + ax * 0.09, r + 0.025, mat or p["apipe_dk"], segs=20))
    for k in range(n):
        a = 2 * math.pi * k / n
        nr = u * math.cos(a) + v * math.sin(a)
        for s in (-0.05, 0.05):
            q = c + ax * s + nr * (r + 0.025)
            objs.append(PH.pipe(parent, "%s_rv%d_%d" % (tag, k, int(s * 100)), q, q + nr * 0.035, 0.022, p["iron"], segs=5))


# ------------------------------------------------------------------ metal ızgara döşeme
def grate_deck(parent, name, c, L, W, yaw, p, bar=0.12, col=True, z_top=None):
    """Izgara döşeme: iki yan U-profil + enine taşıyıcı + ince lama çubuklar (gerçek geometri). c = üst yüz merkezi.
    Uzun eksen yerel X (yaw ile döner). Yürüme çarpışması ayrı ince kutu (-colonly)."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector(c)
    def at(x, y, z):
        return c + R @ Vector((x, y, z))
    objs = []
    for s in (-1, 1):
        objs.append(K.box(parent, "%s_ch%d" % (name, s), at(0, s * (W / 2 - 0.04), -0.09), (L, 0.08, 0.18), p["iron"], rot=(0, 0, yaw)))
    nb = max(2, int(L / bar))
    for i in range(nb):
        x = -L / 2 + (i + 0.5) * L / nb
        objs.append(K.box(parent, "%s_b%d" % (name, i), at(x, 0, -0.025), (0.03, W - 0.12, 0.05), p["grate"], rot=(0, 0, yaw)))
    for j in (-0.3, 0.3):
        objs.append(K.box(parent, "%s_lb%d" % (name, int(j * 10)), at(0, j * W, -0.06), (L, 0.025, 0.04), p["grate"], rot=(0, 0, yaw)))
    ncr = max(2, int(L / 1.6) + 1)
    for i in range(ncr):
        x = -L / 2 + 0.05 + (L - 0.1) * i / (ncr - 1)
        objs.append(K.box(parent, "%s_cr%d" % (name, i), at(x, 0, -0.14), (0.08, W - 0.1, 0.1), p["iron"], rot=(0, 0, yaw)))
    m = KK.merge(parent, name, objs)
    if col:
        o = K.box(parent, name + "_walk", at(0, 0, -0.05), (L, W, 0.1), p["grate"], rot=(0, 0, yaw))
        o.name = name + "_walk-colonly"
    return m


def rails_path(parent, name, path, p, h=1.1, spacing=1.2):
    PH.rail(parent, name, path, p["iron"], h=h, spacing=spacing, col=False, mids=(0.37, 0.74))
    PH.rail_col(parent, name + "_c", path, h=h)


def balcony(parent, name, F, a, z, width, depth, p, gap=1.8, gap_side="front"):
    """Kule dış balkonu: ızgara döşeme + duvardan konsol payandalar + korkuluk; gap_side kenarında gap genişliğinde
    açıklık (ızgara yolun / merdivenin bağlandığı yer)."""
    c = F.at(a, depth / 2 + 0.02, z)
    grate_deck(parent, name + "_deck", c, width, depth, F.yaw, p)
    objs = []
    for s in (-1, 1):
        b0 = F.at(a + s * (width / 2 - 0.3), 0.0, z - 1.1)
        b1 = F.at(a + s * (width / 2 - 0.3), depth * 0.85, z - 0.16)
        objs.append(PH.beam(parent, "%s_br%d" % (name, s), b0, b1, 0.12, 0.12, p["iron"]))
        objs.append(F.box(parent, "%s_pl%d" % (name, s), a + s * (width / 2 - 0.3), 0.02, z - 0.6, 0.3, 0.04, 1.2, p["iron"]))
    KK.merge(parent, name + "_frame", objs)
    L0 = F.at(a - width / 2, 0.05, z); L1 = F.at(a - width / 2, depth, z)
    R1 = F.at(a + width / 2, depth, z); R0 = F.at(a + width / 2, 0.05, z)
    if gap_side == "front":
        g0 = F.at(a - gap / 2, depth, z); g1 = F.at(a + gap / 2, depth, z)
        rails_path(parent, name + "_rl", [L0, L1, g0], p)
        rails_path(parent, name + "_rr", [g1, R1, R0], p)
    elif gap_side == "left":
        rails_path(parent, name + "_r", [L1, R1, R0], p)
    elif gap_side == "right":
        rails_path(parent, name + "_r", [L0, L1, R1], p)
    else:
        rails_path(parent, name + "_r", [L0, L1, R1, R0], p)
    return F.at(a, depth, z)


def drain_spout(an, parent, name, F, a, z_top, z_mouth, p, r=0.14, reach=0.9):
    """Saçak süzgecinden inen yağmur borusu: duvar boyunca iner, altta dışa kıvrılır, ağızdan göle su döker.
    Döndürür: ağız noktası."""
    d = r + 0.1
    pts = [F.at(a, 0.0, z_top), F.at(a, d, z_top), F.at(a, d, z_mouth + 0.6), F.at(a, d + reach, z_mouth)]
    elbow(parent, name, pts, r, p, mat=p["apipe"], bend=0.35, segs=8)
    clips = []
    z = z_top - 2.0
    while z > z_mouth + 1.0:
        clips.append(PH.beam(parent, "%s_clip%d" % (name, int(z * 10)), F.at(a, 0.0, z), F.at(a, d, z), 0.06, 0.05, p["iron"]))
        clips.append(PH.pipe(parent, "%s_cb%d" % (name, int(z * 10)), F.at(a, d, z - 0.05), F.at(a, d, z + 0.05), r + 0.03, p["iron"], segs=8))
        z -= 3.0
    if clips:
        KK.merge(parent, name + "_clips", clips)
    return F.at(a, d + reach + 0.05, z_mouth - 0.06), F.n


# ------------------------------------------------------------------ akan su (anime: yarı saydam perde + kayan köpük çizgileri)
def pour(an, root, name, pts, w, th, p, side=(0, 1, 0), nb=4, per_lane=3, k=4, wob=1.0, lanes=None,
         slen=0.25, swid=0.035):
    side = Vector(side)
    rib, path = A.ribbon(root, name, pts, w, th, p["water"], side=side, w_fn=lambda t: 1.0 + 0.25 * t)
    names = []
    for i in range(nb):
        a = path.at(path.L * i / nb)[0]; b = path.at(path.L * (i + 1) / nb)[0]
        dv = (b - a).normalized()
        names.append(an.bone("%s_c%d" % (name, i), a, b, names[-1] if names else None,
                             roll=(0, 1, 0) if abs(dv.y) < 0.9 else (1, 0, 0)))
    an.binds.append(("path", rib, (path, names)))

    def pz(f, ph, out, names=names):
        for i, bn in enumerate(names):
            out[bn] = (math.radians(wob * (0.6 + 0.5 * i)) * math.sin(8 * ph + i * 0.9), 0.0,
                       math.radians(wob * 0.5 * i) * math.sin(6 * ph - i))
    an.pose(pz)
    lanes = lanes or [(-w * 0.22, 0.9), (w * 0.2, 1.1)]
    fl = A.Flow(None, root, name + "f", path, lanes, per_lane, k, p["foam"], length=slen, width=swid,
                lift=th / 2 + 0.004, fade=min(0.3, path.L * 0.15), side=side)
    L_, W_, T_, foam = fl.dims
    for bn, s0, lx, lsc in fl.items:
        pos, tan = path.at(0)
        o = A.streak_mesh(root, "fx_" + bn, L_ * lsc, W_ * (0.7 + 0.3 * lsc), T_, foam)
        o.location = pos
        an.rigid(bn, pos, [o], tail=pos + Vector((0, 0.05, 0)), roll=(0, 0, 1))
    an.pose(lambda f, ph, out, fl=fl: fl.pose(f, KK.N, out))
    return rib, path


def flow_on(an, root, name, pts, p, lanes, per_lane=3, k=2, slen=0.25, swid=0.035, lift=0.004, side=(1, 0, 0)):
    """Düz su yüzeyi üstünde akış yönünde kayan köpük çizgileri (oluk, kanal)."""
    path = A.Path(pts)
    fl = A.Flow(None, root, name, path, lanes, per_lane, k, p["foam"], length=slen, width=swid, lift=lift,
                fade=min(0.3, path.L * 0.15), side=Vector(side))
    L_, W_, T_, foam = fl.dims
    for bn, s0, lx, lsc in fl.items:
        pos, tan = path.at(0)
        o = A.streak_mesh(root, "fx_" + bn, L_ * lsc, W_ * (0.7 + 0.3 * lsc), T_, foam)
        o.location = pos
        an.rigid(bn, pos, [o], tail=pos + Vector((0, 0.05, 0)), roll=(0, 0, 1))
    an.pose(lambda f, ph, out, fl=fl: fl.pose(f, KK.N, out))
    return path


def splash(an, root, name, c, p, n=3, k=2, r=0.2):
    """Düşen suyun yüzeye çarptığı yerde doğup büyüyen köpük halkaları."""
    c = Vector(c)
    for i in range(n):
        bm = bmesh.new(); seg = 18
        rr = [(r * 0.8, 0.0), (r, 0.01), (r * 1.2, 0.0)]
        rings = [[bm.verts.new((a_ * math.cos(2 * math.pi * q / seg), a_ * math.sin(2 * math.pi * q / seg), z_)) for q in range(seg)] for a_, z_ in rr]
        for a2 in range(2):
            for q in range(seg):
                bm.faces.new([rings[a2][q], rings[a2][(q + 1) % seg], rings[a2 + 1][(q + 1) % seg], rings[a2 + 1][q]])
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.005)
        o = K.mesh_obj(root, "fx_%s%d" % (name, i), bm, p["foam"])
        o.location = c
        an.rigid("%s%d" % (name, i), c, [o], tail=c + Vector((0, 0.05, 0)), roll=(0, 0, 1))

    def pz(f, ph, out):
        for i in range(n):
            u = (k * f / KK.N + i / n) % 1.0
            sc = 0.2 + 1.6 * (1 - (1 - u) ** 2)
            dz = -0.03 * max(0.0, (u - 0.7) / 0.3) ** 2
            out["%s%d" % (name, i)] = {'mat': Matrix.Translation(c + Vector((0, 0, dz))) @ Matrix.Rotation(i * 0.7, 4, 'Z'),
                                       'scale': (sc, sc, 1.0)}
    an.pose(pz)


def arc_pts(mouth, out_dir, v0, z_end, n=9, drop_extra=0.0):
    """Yatay hızla çıkan suyun parabolü: ağızdan z_end'e."""
    m = Vector(mouth); d = Vector((out_dir[0], out_dir[1], 0)).normalized()
    h = m.z - z_end
    tf = math.sqrt(2 * max(h, 0.05) / 9.81)
    return [m + d * (v0 * tf * i / (n - 1)) + Vector((0, 0, -0.5 * 9.81 * (tf * i / (n - 1)) ** 2)) for i in range(n)]


def cage_lamp(an, parent, name, top, p, cord=0.35, phase=0.0, amp=(5.0, 4.0)):
    """Kafesli sokak lambası (soğuk ışık): kablo + metal şapka + ampul + tel kafes; asılma noktasında salınır."""
    x, y, z = top
    objs = [K.cyl(parent, name + "_cord", (x, y, z - cord / 2), 0.008, cord, p["iron"], segs=4)]
    zs = z - cord
    objs.append(K.cyl(parent, name + "_shade", (x, y, zs - 0.08), 0.05, 0.16, p["steel"], segs=12, r2=0.05, cap=True))
    objs.append(K.cyl(parent, name + "_hat", (x, y, zs - 0.18), 0.22, 0.08, p["steel"], segs=12, r2=0.06))
    objs.append(K.cyl(parent, name + "_bulb", (x, y, zs - 0.3), 0.09, 0.18, p["win_cold"], segs=10, r2=0.06))
    for k in range(4):
        a = k * math.pi / 2
        q0 = Vector((x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), zs - 0.21))
        q1 = Vector((x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), zs - 0.42))
        objs.append(PH.pipe(parent, "%s_w%d" % (name, k), q0, q1, 0.008, p["iron"], segs=4))
    o = KK.merge(parent, name, objs)
    an.sway(name, top, [o], amp=amp, k=(1, 1), phase=(phase, phase + 1.3))
    return o


def corrugated(parent, name, O, u, v, W, H, mat, pitch=0.15, amp=0.022, smp=4):
    """Oluklu sac levha: O köşe, u genişlik yönü (oluklar boyunca dalga), v oluk yönü (H boyu). Tek yüz (iki yüzlü malzeme)."""
    O = Vector(O); u = Vector(u).normalized(); v = Vector(v).normalized()
    n = u.cross(v).normalized()
    nu = max(2, int(W / pitch * smp))
    bm = bmesh.new()
    rows = []
    for j in (0, 1):
        row = []
        for i in range(nu + 1):
            x = W * i / nu
            off = amp * math.sin(2 * math.pi * x / pitch)
            row.append(bm.verts.new(O + u * x + v * (H * j) + n * off))
        rows.append(row)
    for i in range(nu):
        bm.faces.new([rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]])
    return K.mesh_obj(parent, name, bm, mat)


def lake_ctx(name, half=30.0, bed=-3.0, cx=0.0, cy=0.0):
    return KK.water_ctx(name, cx - half, cx + half, cy - half, cy + half, z=0.0, bed=bed)


# ------------------------------------------------------------------ B-A1 kule kurucusu
def _face_of(shape, idx_or_ang, h):
    if shape == "sq":
        return sq_faces(0, 0, h, h)[idx_or_ang]
    return cyl_face(0, 0, h, idx_or_ang)


def tower(root, p, an, spec, seed=1):
    """Kademeli Ame kulesi. spec:
      shape 'sq' | 'cyl'; secs [(yarı genişlik / yarıçap, üst kot)] alttan üste (taban göl dibi -3);
      body / pier malzemesi; doors [(yüz indisi | açı, kot)] -> K1/K2 kapı + balkon (+ önde açıklık) + kafes lamba;
      pipes [(yüz | açı, a, r, son kesit)] cepheye tırmanan borular; spout (yüz | açı, a) saçak yağmur borusu -> göle döker;
      crown dict(h=iğne boyu, rods=çubuk sayısı). Döndürür: bilgi sözlüğü (balkon ağızları, tepe kotu)."""
    shape = spec["shape"]; secs = spec["secs"]
    body = spec.get("body", p["conc"]); pier = spec.get("pier", p["conc_dk"])
    rnd = random.Random(seed)
    deco, lits = [], []
    info = {"balconies": []}
    z0 = -3.0
    doors = spec.get("doors", [])
    for i, (h, z1) in enumerate(secs):
        if shape == "sq":
            K.box(root, "body%d" % i, (0, 0, (z0 + z1) / 2), (2 * h, 2 * h, z1 - z0), body, col=True)
            K.box(root, "ledge%d" % i, (0, 0, z1 - 0.35), (2 * h + 1.6, 2 * h + 1.6, 0.7), pier, col=True)
            deco.append(K.box(root, "ledge_lip%d" % i, (0, 0, z1 - 0.85), (2 * h + 0.9, 2 * h + 0.9, 0.3), pier))
            deco.append(K.box(root, "ledge_curb%d" % i, (0, 0, z1 + 0.12), (2 * h + 1.6, 2 * h + 1.6, 0.24), body))
            n = max(2, 2 * int(h / 3.0))
            faces = [(k, sq_faces(0, 0, h, h)[k]) for k in range(4)]
            for k, F in faces:
                sp = 2 * h / n
                zs0 = max(z0, 2.5) + 0.8; zs1 = z1 - 1.3
                for s in range(n):
                    a = -h + (s + 0.5) * sp
                    # kapı / balkon önündeki şeridi kapının üstünden başlat
                    zz0 = zs0
                    for (dk, dz) in doors:
                        if dk == k and abs(a) < sp * 0.9 and zz0 < dz + 3.2 and zs1 > dz - 0.5:
                            zz0 = max(zz0, dz + 3.4) if dz + 3.4 < zs1 - 2 else zz0
                    if (i, k) in spec.get("blank", ()):
                        continue
                    win_strip(F, root, "w%d_%d_%d" % (i, k, s), a, zz0, zs1, p, rnd, deco, lits, pier=pier)
                stains(F, root, "s%d_%d" % (i, k), z1 - 0.75, h, p, rnd, max(3, int(h * 0.6)), deco)
        else:
            KK.drum(root, "body%d" % i, 0, 0, h, z0, z1, body, segs=32, col=True)
            KK.ring(root, "ledge%d" % i, 0, 0, h - 0.1, h + 0.6, z1 - 0.5, z1, pier, segs=32, col=True)
            KK.disc(root, "roof%d" % i, 0, 0, z1, h, 0.3, pier, segs=32)
            n = max(6, int(2 * math.pi * h / 2.6))
            for s in range(n):
                ang = 2 * math.pi * (s + 0.5) / n
                F = cyl_face(0, 0, h - 0.06, ang)
                zz0 = max(z0, 2.5) + 0.8
                for (dk, dz) in doors:
                    dd = abs((ang - dk + math.pi) % (2 * math.pi) - math.pi)
                    if dd < 2 * math.pi / n * 1.2 and zz0 < dz + 3.2:
                        zz0 = dz + 3.4
                win_strip(F, root, "w%d_%d" % (i, s), 0.0, zz0, z1 - 1.3, p, rnd, deco, lits, w=0.8, pier=pier)
                if s % 2 == 0:
                    stains(F, root, "s%d_%d" % (i, s), z1 - 0.75, 0.9, p, rnd, 1, deco)
        z0 = z1
        if len(deco) > 300:
            KK.merge(root, "deco%d" % i, deco); deco = []
    if deco:
        KK.merge(root, "deco_end", deco); deco = []
    if lits:
        KK.merge(root, "lit_windows", lits)
    h0 = secs[0][0]
    # su çizgisi: ıslak bant + yosun
    if shape == "sq":
        K.box(root, "wetband", (0, 0, 0.3), (2 * h0 + 0.05, 2 * h0 + 0.05, 1.0), p["wet"])
        for k, F in enumerate(sq_faces(0, 0, h0 + 0.03, h0 + 0.03)):
            KK.moss_strip(root, "moss%d" % k, F.at(-h0, 0, 0)[:2], F.at(h0, 0, 0)[:2], F.n[:2], -0.1, 1.2, 3 + k, p["moss_dk"], n=8)
    else:
        KK.ring(root, "wetband", 0, 0, h0 - 0.02, h0 + 0.03, -0.2, 0.8, p["wet"], segs=32)
        KK.moss_skirt(root, "moss", 0, 0, h0 + 0.03, -0.1, 1.2, seed, p["moss_dk"])
    # cepheye tırmanan borular (kademe geçişinde içe kıvrılır, son kesit tepesinde duvara girer)
    pr = []
    prust = []
    plist = []
    for e in spec.get("pipes", []):
        fk, a, r, top = e[:4]
        nbun = e[4] if len(e) > 4 else 1
        for q in range(nbun):
            plist.append((fk, a + (q - (nbun - 1) / 2) * (2 * r + 0.06), r, top))
    for j, (fk, a, r, top) in enumerate(plist):
        d = r + 0.14
        pts = []
        def W(hh, aa, z, dd=d):
            F = _face_of(shape, fk, hh)
            return F.at(aa if shape == "sq" else 0.0, dd, z) if shape == "sq" else F.at(aa, dd, z)
        pts.append(W(secs[0][0], a, -1.0))
        for s in range(top):
            hs, zt = secs[s]; hn = secs[s + 1][0]
            an_ = a * (hn / hs) if shape == "sq" else a
            pts.append(W(hs, a, zt + 0.7))
            pts.append(W(hn, an_, zt + 2.2))
            a = an_
        ht, zt = secs[top]
        zend = zt - 1.6
        pts.append(W(ht, a, zend))
        pts.append(W(ht, a, zend, 0.0))
        mat = [p["apipe"], p["apipe_dk"], p["apipe_gray"]][j % 3]
        o, path = elbow(root, "pipe%d" % j, pts, r, p, mat=mat, bend=max(0.4, r * 2.5), segs=6 if r < 0.35 else (8 if r < 0.5 else 10))
        for q0, q1 in zip(pts[:-1], pts[1:]):
            if (q1 - q0).length > 4:
                prust.append(((q0 + q1) / 2, r, q1 - q0))
        # duvar kelepçeleri
        z = 4.0
        while z < zend - 1:
            hs = next(hh for hh, zz in secs if zz > z)
            if abs(z - next(zz for hh, zz in secs if zz > z)) > 1.0:
                pr.append(PH.beam(root, "pclip%d_%d" % (j, int(z)), W(hs, a if True else 0, z, 0.0), W(hs, a, z, d), 0.08, 0.06, p["iron"]))
            z += 9.0
    if prust:
        rust_spots(root, "prust", prust, p, rnd, pr, n=min(24, 3 * len(prust)))
    if pr:
        KK.merge(root, "pipe_clips", pr)
    # alt kat org boruları: sudan çıkan sık dikey boru dizisi, kubbe başlı, tepede duvara dirsek
    org = []
    for (fk, a0, a1, ztop, r) in spec.get("organ", []):
        F = _face_of(shape, fk, h0)
        nn = max(2, int((a1 - a0) / (2 * r + 0.05)) + 1)
        for q in range(nn):
            a = a0 + (a1 - a0) * q / (nn - 1)
            zt = ztop - (q % 3) * 0.9 - rnd.uniform(0, 0.6)
            org.append(PH.pipe(root, "org%d_%d" % (fk, q), F.at(a, r + 0.08, -1.0), F.at(a, r + 0.08, zt), r, p["apipe"], segs=10))
            org.append(K.cyl(root, "orgc%d_%d" % (fk, q), F.at(a, r + 0.08, zt + r * 0.35), r, r * 0.7, p["apipe"], segs=10, r2=r * 0.35))
            org.append(PH.pipe(root, "orgb%d_%d" % (fk, q), F.at(a, 0.0, zt - 0.8), F.at(a, r + 0.08, zt - 0.8), r * 0.45, p["apipe_dk"], segs=6))
            prust.append((F.at(a, r + 0.08, zt * 0.5), r, (0, 0, 1)))
        org.append(F.box(root, "orgband%d" % fk, (a0 + a1) / 2, r + 0.08, 3.0, a1 - a0 + 2 * r + 0.1, 2 * r + 0.12, 0.3, p["iron"]))
    if org:
        rust_spots(root, "orust", prust[-8:] if prust else [], p, rnd, org, n=12) if prust else None
        KK.merge(root, "organ", org)
    # yan çıkıntı kutuları (kaynaktaki duvara asılı küçük odacıklar / makine kutuları)
    ax = []
    for (fk, a, z0_, z1_, w, dd) in spec.get("annex", []):
        hs = next(hh for hh, zz in secs if zz > z1_)
        F = _face_of(shape, fk, hs)
        F.box(root, "annex%d_%d" % (fk, int(z0_)), a, dd / 2, (z0_ + z1_) / 2, w, dd, z1_ - z0_, body, col=True)
        ax.append(F.box(root, "annexr%d_%d" % (fk, int(z0_)), a, dd / 2 + 0.1, z1_ + 0.1, w + 0.4, dd + 0.4, 0.2, pier))
        ax.append(F.box(root, "annexb%d_%d" % (fk, int(z0_)), a, dd * 0.4, z0_ - 0.9, 0.25, dd * 0.8, 1.6, p["iron"]))
        Fa = Face(F.at(a, dd, 0), F.n, w / 2)
        win_strip(Fa, root, "annexw%d_%d" % (fk, int(z0_)), 0.0, z0_ + 0.6, z1_ - 0.5, p, rnd, ax, ax, lit=0.5, w=w * 0.45, pier=pier)
        for s_ in (-1, 1):
            ax.append(F.box(root, "annexs%d_%d_%d" % (fk, int(z0_), s_), a + s_ * (w / 2 - 0.25), dd + 0.1, (z0_ + z1_) / 2, 0.2, 0.2, z1_ - z0_, pier))
    if ax:
        KK.merge(root, "annex_parts", ax)
    # K1 / K2 kapıları + balkonlar + kafes lamba
    for bi, (fk, dz) in enumerate(doors):
        hs = next(hh for hh, zz in secs if zz > dz + 3)
        F = _face_of(shape, fk, hs if shape == "sq" else hs - 0.06)
        KK.door(root, "door%d" % bi, *F.at(0, 0.0, dz)[:2], dz, F.door_yaw(), p, w=1.2, h=2.3, mat=p["steel"])
        if shape == "sq":
            mouth = balcony(root, "balc%d" % bi, F, 0.0, dz, 4.2, 2.0, p)
        else:   # silindir: döşeme duvara 0,3 m gömülür -> köşelerde boşluk kalmaz
            Fi = _face_of(shape, fk, hs - 0.36)
            mouth = balcony(root, "balc%d" % bi, Fi, 0.0, dz, 3.4, 2.3, p)
        info["balconies"].append((mouth, F.n.copy(), dz))
        hook = PH.bracket(root, "lbr%d" % bi, F.at(1.4, 0.0, dz + 2.8), F.n, p["iron"], reach=0.6)
        cage_lamp(an, root, "lamp%d" % bi, hook, p, phase=bi * 1.7)
    # saçak yağmur borusu -> göle
    if spec.get("spout"):
        fk, a = spec["spout"]
        hs, zt = secs[0]
        F = _face_of(shape, fk, hs)
        mouth, n = drain_spout(an, root, "spout", F, a, zt - 0.4, 1.4, p)
        pts = arc_pts(mouth, n, 1.6, 0.0)
        pour(an, root, "spout_w", pts, 0.2, 0.06, p, side=F.u, nb=3, per_lane=3, k=5, slen=0.22, swid=0.03)
        splash(an, root, "spout_s", (pts[-1].x, pts[-1].y, 0.01), p, n=3, k=2, r=0.18)
    # taç: incelen kademeler + sivri çubuk + anten çubukları + aralarında sarkan kablo
    hT, zT = secs[-1]
    cr = spec.get("crown", {})
    objs = []
    if shape == "sq":
        K.box(root, "crown0", (0, 0, zT + 1.5), (2 * hT * 0.72, 2 * hT * 0.72, 3.0), body, col=True)
        K.box(root, "crown1", (0, 0, zT + 3.0 + 1.75), (2 * hT * 0.42, 2 * hT * 0.42, 3.5), pier, col=True)
        c0 = hT * 0.72
    else:
        KK.drum(root, "crown0", 0, 0, hT * 0.72, zT, zT + 3.0, body, segs=24)
        KK.drum(root, "crown1", 0, 0, hT * 0.42, zT + 3.0, zT + 6.5, pier, segs=20)
        c0 = hT * 0.72 * 0.7
    zc = zT + 6.5
    H = cr.get("h", 16.0)
    objs.append(K.cyl(root, "spire_base", (0, 0, zc + 1.5), hT * 0.22, 3.0, p["steel"], segs=12, r2=hT * 0.16))
    objs.append(K.cyl(root, "spire", (0, 0, zc + 3.0 + H / 2), 0.38, H, p["steel"], segs=10, r2=0.03))
    for k in range(3):
        zz = zc + 4.5 + k * H * 0.22
        ww = 2.4 - k * 0.6
        objs.append(K.box(root, "xbar%d" % k, (0, 0, zz), (ww, 0.08, 0.08), p["iron"], rot=(0, 0, k * 0.8)))
        objs.append(K.box(root, "xbarb%d" % k, (0, 0, zz), (0.08, ww * 0.6, 0.08), p["iron"], rot=(0, 0, k * 0.8)))
    rods = []
    nr = cr.get("rods", 4)
    for k in range(nr):
        a = math.pi / 4 + 2 * math.pi * k / nr + rnd.uniform(-0.2, 0.2)
        rr = c0 * 0.85
        base = Vector((rr * math.cos(a), rr * math.sin(a), zT + 3.0))
        hh = rnd.uniform(4.0, 9.0)
        lean = Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.0, 0.9)
        tip = base + Vector((0, 0, hh)) + lean
        objs.append(PH.pipe(root, "rod%d" % k, base, tip, 0.07, p["steel"], segs=6))
        objs.append(PH.pipe(root, "rodx%d" % k, tip - Vector((0, 0, 1.0)) - lean.normalized().cross(Vector((0, 0, 1))) * 0.6 if lean.length > 0 else tip,
                            tip - Vector((0, 0, 1.0)) + (lean.normalized().cross(Vector((0, 0, 1))) * 0.6 if lean.length > 0 else Vector((0.6, 0, 0))), 0.03, p["iron"], segs=4))
        rods.append(tip)
    # tepe ikaz ışığı (soğuk)
    objs.append(K.cyl(root, "beacon", (0, 0, zc + 3.0 + H * 0.62), 0.18, 0.3, p["win_cold"], segs=8))
    KK.merge(root, "crown_parts", objs)
    for k in range(min(2, len(rods) - 1)):
        a_ = rods[k] - Vector((0, 0, 0.3)); b_ = rods[k + 1] - Vector((0, 0, 0.3))
        sag = (b_ - a_).length * 0.12
        o, pts = A.sag_rope(root, "cable%d" % k, a_, b_, sag, 0.025, p["iron"], n=12, segs=4)
        an.strand("cable%d_b" % k, o, pts, nb=4, amp=4.0, k=1, lag=0.6, phase=k * 1.3)
    info["top"] = zc + 3.0 + H
    info["roof"] = zT
    return info


def tower_finish(root, name, an, info, close_aim):
    import sys
    lo, hi = K._bounds(root)
    big = (hi - lo).length
    zoom = 14.0 / big
    an.build()
    KK.finish(root, name, an, check_frames=(0, 60, 120, 180), view=(30, 12), zoom=zoom, aim=close_aim)


# ------------------------------------------------------------------ B-A3 gecekondu parçaları
def stilt_deck(root, p, x0, x1, y0, y1, z, bed=-1.5, rnd=None, name="deck", grid=1.5, steel=False):
    """Kazıklı tahta döşeme: göl dibine çakılı kazıklar + kuşak kirişler + çapraz bağ + tahta kaplama (aralıklı).
    Yürüme çarpışması tek ince kutu (-colonly)."""
    rnd = rnd or random.Random(3)
    objs = []
    nx = max(1, int(round((x1 - x0) / grid))); ny = max(1, int(round((y1 - y0) / grid)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + 0.1 + (x1 - x0 - 0.2) * i / nx; y = y0 + 0.1 + (y1 - y0 - 0.2) * j / ny
            tilt = Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), 0))
            objs.append(PH.pipe(root, "%s_st%d_%d" % (name, i, j), Vector((x, y, bed)) + tilt, (x, y, z - 0.12),
                                0.07 if steel else 0.09, p["iron"] if steel else p["wood_wet"], segs=6))
        objs.append(K.box(root, "%s_jx%d" % (name, i), (x0 + 0.1 + (x1 - x0 - 0.2) * i / nx, (y0 + y1) / 2, z - 0.17), (0.12, y1 - y0, 0.14), p["wood"]))
    for j in range(ny + 1):
        y = y0 + 0.1 + (y1 - y0 - 0.2) * j / ny
        objs.append(PH.beam(root, "%s_br%d" % (name, j), (x0 + 0.1, y, bed + 0.6), (x1 - 0.1, y, z - 0.4), 0.06, 0.04, p["wood_wet"]))
    np_ = int((y1 - y0) / 0.22)
    for k in range(np_):
        y = y0 + (k + 0.5) * (y1 - y0) / np_
        dz = rnd.uniform(-0.012, 0.012)
        objs.append(K.box(root, "%s_pl%d" % (name, k), ((x0 + x1) / 2 + rnd.uniform(-0.05, 0.05), y, z - 0.03 + dz),
                          (x1 - x0 + rnd.uniform(-0.1, 0.1), (y1 - y0) / np_ - 0.025, 0.05), p["plank"] if k % 4 else p["wood"]))
    o = K.box(root, name + "_walk", ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.05), (x1 - x0, y1 - y0, 0.1), p["plank"])
    o.name = name + "_walk-colonly"
    return KK.merge(root, name, objs)


def hut(root, p, an, cx, cy, W, Dd, zf, Hf, Hb, rnd, name="hut", door_a=0.0, win_a=None, roof_over=(0.6, 0.3, 0.25),
        lit_mat=None, mats=None):
    """Teneke gecekondu odası: köşe dikmeleri, yamalı oluklu sac duvarlar (kapı / pencere boşluğu), tahta kapı, ışıklı
    pencere + sac kepenk, tek eğimli oluklu sac çatı (öne saçak), çatıda ağırlık taşları/lastik. Ön yüz -Y.
    Döndürür: saçak kenarı (y, z) ve x aralığı -> damla noktaları için."""
    mats = mats or [p["tin"], p["tin"], p["tin_rust"], p["tin_blue"], p["tin_green"]]
    x0, x1 = cx - W / 2, cx + W / 2
    y0, y1 = cy - Dd / 2, cy + Dd / 2
    objs, cols = [], []
    def zroof(y):          # duvar üstü: önde zf+Hf, arkada zf+Hb
        t = (y - y0) / (y1 - y0)
        return zf + Hf + (Hb - Hf) * t
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        objs.append(K.box(root, "%s_post%d%d" % (name, int(x * 10), int(y * 10)), (x, y, (zf + zroof(y)) / 2), (0.1, 0.1, zroof(y) - zf), p["wood"]))
    objs.append(K.box(root, "%s_sill" % name, ((x0 + x1) / 2, y0, zf + 0.05), (W, 0.1, 0.1), p["wood"]))
    def wall(tag, A_, B_, outn, openings):
        """A_->B_ duvar çizgisi; openings [(a0, a1, z0, z1)] (a = A'dan uzaklık, z = taban kotu üstü).
        Levhalar 0,7-1,1 m; boşluk kenarlarında bölünür, boşluğun üstü / altı ayrı levha."""
        A_ = Vector((A_[0], A_[1], 0.0)); B_ = Vector((B_[0], B_[1], 0.0)); u = (B_ - A_); L = u.length; u.normalize()
        on = Vector(outn)
        cuts = [0.0]
        a = 0.0
        while a < L - 0.05:
            a = min(L, a + rnd.uniform(0.7, 1.1)); cuts.append(a)
        for (o0, o1, oz0, oz1) in openings:
            cuts += [o0, o1]
        cuts = sorted(set(round(c, 3) for c in cuts if 0 <= c <= L))
        for k, (c0, c1) in enumerate(zip(cuts[:-1], cuts[1:])):
            w = c1 - c0
            if w < 0.04:
                continue
            top = min(zroof(A_.y + u.y * c0), zroof(A_.y + u.y * c1)) - 0.02
            spans = [(zf + 0.05, top)]
            for (o0, o1, oz0, oz1) in openings:
                if c0 >= o0 - 1e-3 and c1 <= o1 + 1e-3:
                    nsp = []
                    for z0_, z1_ in spans:
                        if zf + oz0 > z0_ + 0.05:
                            nsp.append((z0_, min(z1_, zf + oz0)))
                        if zf + oz1 < z1_ - 0.05:
                            nsp.append((max(z0_, zf + oz1), z1_))
                    spans = nsp
            ov = 0.04 if rnd.random() < 0.4 else 0.0     # üst üste binen yama levha
            m_ = rnd.choice(mats)
            for q, (z0_, z1_) in enumerate(spans):
                objs.append(corrugated(root, "%s_%s%d_%d" % (name, tag, k, q), A_ + u * c0 + on * (0.03 + ov) + Vector((0, 0, z0_)),
                                       u, (0, 0, 1), w, z1_ - z0_, m_))
        c = (A_ + B_) / 2
        cb = K.box(root, "%s_%s_c" % (name, tag), (c.x, c.y, (zf + zroof(c.y)) / 2), (abs(u.x) * L + 0.1 if abs(u.x) > 0.5 else 0.12, abs(u.y) * L + 0.1 if abs(u.y) > 0.5 else 0.12, zroof(c.y) - zf), p["tin"])
        cb.name = "%s_%s_c-colonly" % (name, tag)
    dw = 0.9
    wa = win_a if win_a is not None else (W * 0.75)
    da = W / 2 + door_a - dw / 2
    wall("f", (x0, y0), (x1, y0), (0, -1, 0), [(da, da + dw, 0.0, 2.0), (wa - 0.4, wa + 0.4, 1.0, 1.65)] if wa > da + dw + 0.5 else [(da, da + dw, 0.0, 2.0)])
    wall("b", (x1, y1), (x0, y1), (0, 1, 0), [])
    wall("l", (x0, y1), (x0, y0), (-1, 0, 0), [(Dd * 0.35, Dd * 0.35 + 0.7, 1.0, 1.6)])
    wall("r", (x1, y0), (x1, y1), (1, 0, 0), [])
    # kapı (tahta, eğreti), pencere (ışık + parmaklık + yarı açık sac kepenk)
    dx = x0 + da + dw / 2
    for k in range(4):
        objs.append(K.box(root, "%s_door%d" % (name, k), (dx - 0.33 + k * 0.22, y0 - 0.02, zf + 1.0), (0.2, 0.04, 1.96 - (k % 2) * 0.04), p["wood_wet"]))
    for zz in (0.4, 1.5):
        objs.append(K.box(root, "%s_dbar%d" % (name, int(zz * 10)), (dx, y0 - 0.05, zf + zz), (0.84, 0.03, 0.1), p["wood"]))
    objs.append(K.box(root, "%s_dhead" % name, (dx, y0 - 0.03, zf + 2.04), (1.0, 0.08, 0.08), p["wood"]))
    if wa > da + dw + 0.5:
        wx = x0 + wa
        lit_mat = lit_mat or p["warm"]
        objs.append(K.box(root, "%s_wlight" % name, (wx, y0 + 0.08, zf + 1.32), (0.76, 0.04, 0.6), lit_mat))
        for s in (-0.2, 0.0, 0.2):
            objs.append(K.box(root, "%s_wbar%d" % (name, int(s * 10)), (wx + s, y0 - 0.01, zf + 1.32), (0.03, 0.03, 0.64), p["iron"]))
        objs.append(K.box(root, "%s_wsh" % name, (wx, y0 - 0.25, zf + 1.72), (0.86, 0.04, 0.5), p["tin_rust"], rot=(math.radians(55), 0, 0)))
    lx = x0
    objs.append(K.box(root, "%s_swlight" % name, (x0 + 0.08, y0 + Dd * 0.35 + 0.35, zf + 1.3), (0.04, 0.66, 0.56), lit_mat or p["warm"]))
    # çatı: kirişler + oluklu sac (oluklar eğim boyunca)
    fo, bo, so = roof_over
    ya, yb = y0 - fo, y1 + bo
    za, zb = zroof(ya) + 0.06, zroof(yb) + 0.06
    sl = Vector((0, yb - ya, zb - za)); Ls = sl.length; sl.normalize()
    for k in range(3):
        x = x0 + W * k / 2
        objs.append(PH.beam(root, "%s_raft%d" % (name, k), (x, ya + 0.1, za - 0.07), (x, yb - 0.05, zb - 0.07), 0.08, 0.1, p["wood"]))
    xr = x0 - so
    while xr < x1 + so - 0.1:
        w = min(rnd.uniform(0.75, 1.0), x1 + so - xr)
        lift = 0.0 if rnd.random() < 0.6 else 0.02
        objs.append(corrugated(root, "%s_roof%d" % (name, int(xr * 10)), Vector((xr, ya, za + lift)), (1, 0, 0), sl, w + 0.05, Ls, rnd.choice(mats), pitch=0.18, amp=0.028))
        xr += w
    # çatı ağırlıkları: taş + eski lastik
    for k in range(3):
        t = rnd.uniform(0.2, 0.8); xx = rnd.uniform(x0 + 0.3, x1 - 0.3)
        y = ya + (yb - ya) * t; z = za + (zb - za) * t
        if k == 0:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.1, major_segments=12, minor_segments=6, location=(xx, y, z + 0.1))
            tt = bpy.context.object
            for c_ in tt.users_collection:
                c_.objects.unlink(tt)
            tt.name = "%s_tire" % name; tt.data.materials.append(p["iron"]); K._link(tt, root)
            tt.rotation_euler = (math.atan2(zb - za, yb - ya), 0, 0)
            objs.append(tt)
        else:
            objs.append(K.box(root, "%s_stone%d" % (name, k), (xx, y, z + 0.1), (0.3, 0.25, 0.18), p["stone_dk"], rot=(math.atan2(zb - za, yb - ya), 0, rnd.uniform(0, 1))))
    rc = K.box(root, "%s_roofc" % name, ((x0 + x1) / 2, (ya + yb) / 2, (za + zb) / 2 + 0.02), (W + 2 * so, Ls, 0.08), p["tin"], rot=(math.atan2(zb - za, yb - ya), 0, 0))
    rc.name = "%s_roofc-colonly" % name
    # soba borusu
    sx = x1 - 0.5; sy = y1 - 0.5
    objs.append(PH.pipe(root, "%s_stove" % name, (sx, sy, zroof(sy) - 0.3), (sx, sy, zroof(sy) + 1.0), 0.09, p["iron"], segs=8))
    objs.append(K.cyl(root, "%s_stovecap" % name, (sx, sy, zroof(sy) + 1.1), 0.2, 0.12, p["iron"], segs=8, r2=0.05))
    m = KK.merge(root, name, objs)
    return dict(eave_y=ya, eave_z=za, x0=x0 - so, x1=x1 + so, door=(dx, y0), y0=y0, y1=y1)


def eave_drips(an, p, info, floor_z, xs, name, k=2, n=2):
    dr = KK.Drips(an, p, name=name)
    for i, x in enumerate(xs):
        dr.add((x, info["eave_y"] + 0.02, info["eave_z"] - 0.04), floor_z, n=n, k=k, phase=i * 0.37, r=0.028)
    return dr


# ------------------------------------------------------------------ bükülmeyen dirsekli boru (paralel taşıma çerçevesi)
def tube_pt(parent, name, pts, r, material, segs=12):
    """A.tube gibi ama halka çerçevesi yol boyunca paralel taşınır -> dikey/yatay geçişte kesit dönmez / buruşmaz."""
    pts = [Vector(q) for q in pts]
    bm = bmesh.new()
    d0 = (pts[1] - pts[0]).normalized()
    up = Vector((0, 0, 1)) if abs(d0.z) < 0.9 else Vector((1, 0, 0))
    u = d0.cross(up).normalized()
    rings = []
    prev_d = d0
    for i, p_ in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ax = prev_d.cross(d)
        if ax.length > 1e-6:
            ang = prev_d.angle(d)
            u = Matrix.Rotation(ang, 3, ax.normalized()) @ u
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        prev_d = d
        rings.append([bm.verts.new(p_ + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new([rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, smooth=True)


def elbow(parent, name, pts, r, p, mat=None, bend=None, segs=12, flanges=True, n=5):
    """KK.elbow_pipe karşılığı (aynı yuvarlatma + flanş + kelepçe), gövde tube_pt ile."""
    mat = mat or p["apipe"]
    bend = bend if bend is not None else r * 3.0
    path = KK.round_path(pts, bend, n=n)
    o = tube_pt(parent, name, path, r, mat, segs=segs)
    objs = []
    if flanges:
        P = [Vector(q) for q in pts]
        for i in (0, len(P) - 1):
            d = (P[1] - P[0]).normalized() if i == 0 else (P[-1] - P[-2]).normalized()
            q = P[i] + d * 0.05 if i == 0 else P[i] - d * 0.05
            objs.append(PH.pipe(parent, "%s_fl%d" % (name, i), q - d * 0.04, q + d * 0.04, r * 1.28, p["iron"], segs=segs))
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            if (b - a).length > 2.2:
                d = (b - a).normalized(); m = (a + b) / 2
                objs.append(PH.pipe(parent, "%s_cl%d" % (name, i), m - d * 0.05, m + d * 0.05, r * 1.15, p["iron"], segs=segs))
    if objs:
        KK.merge(parent, name + "_rings", objs)
    return o, path


def wave_surface(an, root, name, x0, x1, y0, y1, z, mat, ng=(24, 12), nb=(6, 3), waves=None):
    """Dalgalı su yüzeyi (çarpışmasız): ızgara mesh + kemik ızgarası; dalga boyları parça boyuna tam bölünür (döşenince
    dikişsiz), zaman frekansı tam sayı (kusursuz döngü). Döndürür: yükseklik işlevi h(x, y, ph)."""
    Lx, Ly = x1 - x0, y1 - y0
    bm = bmesh.new()
    vs = [[bm.verts.new((x0 + Lx * i / ng[0], y0 + Ly * j / ng[1], z)) for i in range(ng[0] + 1)] for j in range(ng[1] + 1)]
    for j in range(ng[1]):
        for i in range(ng[0]):
            bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    surf = K.mesh_obj(root, name, bm, mat, smooth=True)
    grid = {}
    for j in range(nb[1] + 1):
        for i in range(nb[0] + 1):
            bn = "%s_w%d_%d" % (name, i, j)
            an.rigid(bn, (x0 + Lx * i / nb[0], y0 + Ly * j / nb[1], z), [])
            grid[(i, j)] = bn

    def bil(q):
        u = (q.x - x0) / Lx * nb[0]; v = (q.y - y0) / Ly * nb[1]
        i0 = min(max(int(math.floor(u)), 0), nb[0] - 1); j0 = min(max(int(math.floor(v)), 0), nb[1] - 1)
        fu = u - i0; fv = v - j0
        out = {}
        for di, wu in ((0, 1 - fu), (1, fu)):
            for dj, wv in ((0, 1 - fv), (1, fv)):
                w = wu * wv
                if w > 1e-4:
                    b = grid[(i0 + di, j0 + dj)]
                    out[b] = out.get(b, 0) + w
        return out
    an.weights(surf, bil)
    W = waves or [(0.035, 1, 0, 1, 0.0), (0.025, 0, 1, 2, 1.1), (0.018, 2, 1, 1, 2.3)]

    def h(x, y, ph):
        s = 0.0
        for a, kx, ky, kt, f in W:
            s += a * math.sin(2 * math.pi * (kx * (x - x0) / Lx + ky * (y - y0) / Ly) - kt * ph + f)
        return s

    def pz(f, ph, out):
        for (i, j), bn in grid.items():
            out[bn] = {'loc': (0.0, 0.0, h(x0 + Lx * i / nb[0], y0 + Ly * j / nb[1], ph))}
    an.pose(pz)
    return h
