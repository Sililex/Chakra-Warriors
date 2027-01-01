"""GECE 2026-12-16: beş köyün (Suna / Kiri / Kumo / Iwa / Ame) eksik yapıları için ortak yardımcılar.
asset_kit / big_kit / _prop_anim / _suna_kit üstüne kurulur, onları değiştirmez.

- Malzemeler düz renk K.mat; adları _tex_map kurallarına uyar → BLDWX=1 ile boyalı v2 doku + nesne başına kir.
- Kapı: Blender -Y (glb / Godot +Z, mevcut köy parçalarıyla aynı yön). Orijin = ana kapı önü, zemin z=0.
- Duvarlar gerçek açıklıklı (pencere / kapı boşluğu duvar kalınlığı kadar derin), görünen her duvar "-col".
- Merdivenler: basamaklar dolu + basamak burunlarından geçen eğik "-colonly" rampa, uçlarda 1,2 m düz dudak.
- Asılı bez / fener / tabela: S.Anim ile tek iskelet, "<ad>_loop" 4 sn.
- Önizleme: Ekran görüntüleri/2026-12-16/<köy>/<ad>.png (4 açı) + <ad>_yakin.png; bilgi satırı _tmp/assets/vx_info.jsonl.
"""
import sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _suna_kit as S

DAY = "2026-12-16"
VIEWS = ((35, 22), (-125, 18), (150, 26), (5, 60))
INFO = os.path.join(K.ROOT_DIR, "_tmp", "assets", "vx_info.jsonl")
FACES = {'-Y': (0, -1, 0), '+Y': (0, 1, 0), '-X': (-1, 0, 0), '+X': (1, 0, 0)}
RISE = 0.16
TREAD = 0.32

GROUND = {"suna": (0.78, 0.64, 0.44), "kiri": (0.46, 0.52, 0.50), "kumo": (0.62, 0.60, 0.55),
          "iwa": (0.52, 0.50, 0.48), "ame": (0.30, 0.32, 0.34)}

_state = {}


def begin(village, name):
    K.reset()
    K.OUT_SHOT = os.path.join(K.ROOT_DIR, "Ekran görüntüleri", DAY, village)
    os.makedirs(K.OUT_SHOT, exist_ok=True)
    K.mat("_ground", GROUND[village])
    root = K.root(name)
    G = BK.Geo(root)
    _state.clear()
    _state.update(village=village, name=name, anim=[], root=root, door=(0.0, 0.0, 0.0), notes=[])
    random.seed(sum(map(ord, name)))
    return root, G


# ------------------------------------------------------------------ malzemeler
def pal(v, tone=None):
    m = K.mat
    P = dict(
        dark=m("M_window_dark", (0.09, 0.08, 0.08), rough=1.0),
        iron=m("M_metal_dark", (0.22, 0.22, 0.24), rough=0.55, metal=0.5),
        ink=m("M_ink_sign", (0.08, 0.07, 0.07), rough=0.9),
        leaf=m("M_leaf_plant", (0.36, 0.52, 0.28)),
        succ=m("M_leaf_succulent", (0.46, 0.60, 0.44)),
        rope=m("M_rope_hemp", (0.58, 0.48, 0.33)),
        soil=m("M_soil_pot", (0.36, 0.26, 0.18)),
        glass=m("M_window_glass", (0.20, 0.27, 0.32), rough=0.3),
        lamp=m("M_lantern_paper_" + v, (1.0, 0.86, 0.62), emit=(1.0, 0.72, 0.40)),
        lampcap=m("M_lantern_cap", (0.12, 0.10, 0.09)),
        red=m("M_paint_red", (0.66, 0.16, 0.14)),
        gold=m("M_gold_trim", (0.82, 0.66, 0.30), rough=0.5),
        food=m("M_food_mix", (0.86, 0.62, 0.32)),
    )
    if v == "suna":
        tone = tone or "sand"
        c = S.TONES[tone]
        P.update(
            wall=m("M_adobe_" + tone, c), band=m("M_adobe_" + tone + "_dark", tuple(x * 0.8 for x in c)),
            step=m("M_adobe_" + tone + "_step", tuple(x * 0.9 for x in c)),
            stone=m("M_sandstone_suna", (0.80, 0.66, 0.46)), pave=m("M_paving_suna", (0.80, 0.70, 0.52)),
            wood=m("M_wood_suna", (0.42, 0.28, 0.17)), wood_dk=m("M_wood_suna_dark", (0.28, 0.19, 0.12)),
            lat=m("M_wood_lattice", (0.55, 0.40, 0.25)), roof=m("M_dome_suna_" + tone, tuple(x * 0.95 for x in c)),
            roof2=m("M_clay_pot_suna", (0.80, 0.52, 0.32)),
            c1=m("M_cloth_suna_red", (0.66, 0.24, 0.18)), c2=m("M_cloth_suna_cream", (0.90, 0.84, 0.70)),
            c3=m("M_cloth_suna_teal", (0.26, 0.48, 0.50)), metal=m("M_pipe_suna", (0.48, 0.42, 0.36), rough=0.6, metal=0.3),
        )
    elif v == "kiri":
        P.update(
            wall=m("M_brick_kiri", (0.72, 0.66, 0.68)), band=m("M_plaster_kiri_band", (0.80, 0.80, 0.82)),
            roof3=m("M_roof_kiri_pink", (0.72, 0.46, 0.58)), roof4=m("M_roof_kiri_blue", (0.34, 0.42, 0.72)),
            plaster=m("M_plaster_kiri", (0.74, 0.81, 0.84)),
            step=m("M_stone_kiri_step", (0.55, 0.57, 0.58)), stone=m("M_stone_block_kiri", (0.50, 0.52, 0.54)),
            pave=m("M_paving_kiri", (0.52, 0.54, 0.55)), wood=m("M_wood_kiri", (0.36, 0.27, 0.20)),
            wood_dk=m("M_wood_kiri_dark", (0.24, 0.18, 0.14)), lat=m("M_wood_lattice_kiri", (0.48, 0.38, 0.28)),
            roof=m("M_roof_kiri_purple", (0.48, 0.36, 0.58)), roof2=m("M_roof_kiri_teal", (0.26, 0.48, 0.52)),
            c1=m("M_cloth_kiri_blue", (0.24, 0.36, 0.56)), c2=m("M_cloth_kiri_white", (0.85, 0.86, 0.84)),
            c3=m("M_cloth_kiri_wine", (0.55, 0.20, 0.22)), metal=m("M_pipe_kiri", (0.45, 0.50, 0.52), rough=0.55, metal=0.4),
        )
    elif v == "kumo":
        P.update(
            wall=m("M_plaster_kumo", (0.92, 0.92, 0.89)), band=m("M_wall_kumo_blue", (0.22, 0.40, 0.72)),
            step=m("M_stone_kumo_step", (0.66, 0.64, 0.60)), stone=m("M_rock_kumo", (0.72, 0.64, 0.52)),
            pave=m("M_paving_kumo", (0.66, 0.66, 0.64)), wood=m("M_wood_kumo", (0.40, 0.30, 0.22)),
            wood_dk=m("M_wood_kumo_dark", (0.27, 0.20, 0.15)), lat=m("M_wood_lattice_kumo", (0.52, 0.42, 0.30)),
            roof=m("M_dome_kumo_blue", (0.20, 0.38, 0.70)), roof2=m("M_plaster_kumo_grey", (0.78, 0.79, 0.80)),
            olive=m("M_plaster_kumo_olive", (0.56, 0.58, 0.47)), olive_dk=m("M_plaster_kumo_olive_dark", (0.42, 0.44, 0.36)),
            trim=m("M_trim_kumo_blue", (0.18, 0.32, 0.60)), deck=m("M_wood_deck_kumo", (0.62, 0.50, 0.40)),
            tile=m("M_roof_kumo_slate", (0.36, 0.40, 0.48)),
            c1=m("M_cloth_kumo_blue", (0.20, 0.36, 0.66)), c2=m("M_cloth_kumo_white", (0.92, 0.92, 0.90)),
            c3=m("M_cloth_kumo_yellow", (0.90, 0.74, 0.26)), metal=m("M_metal_kumo_rail", (0.30, 0.32, 0.36), rough=0.5, metal=0.5),
        )
    elif v == "iwa":
        P.update(
            wall=m("M_stone_block_iwa", (0.62, 0.61, 0.62)), band=m("M_stone_block_iwa_dark", (0.46, 0.45, 0.47)),
            step=m("M_stone_iwa_step", (0.55, 0.53, 0.52)), stone=m("M_rock_iwa", (0.60, 0.54, 0.52)),
            pave=m("M_cobble_iwa", (0.55, 0.54, 0.54)), wood=m("M_wood_iwa", (0.38, 0.26, 0.17)),
            wood_dk=m("M_wood_iwa_dark", (0.25, 0.17, 0.11)), lat=m("M_wood_lattice_iwa", (0.50, 0.37, 0.25)),
            roof=m("M_roof_iwa_purple", (0.47, 0.38, 0.62)), roof2=m("M_roof_iwa_orange", (0.80, 0.48, 0.25)),
            c1=m("M_cloth_iwa_red", (0.70, 0.16, 0.15)), c2=m("M_cloth_iwa_linen", (0.86, 0.82, 0.72)),
            c3=m("M_cloth_iwa_violet", (0.36, 0.30, 0.50)), metal=m("M_metal_iwa", (0.34, 0.33, 0.34), rough=0.6, metal=0.4),
        )
    elif v == "ame":
        P.update(
            wall=m("M_concrete_ame", (0.43, 0.43, 0.47)), band=m("M_concrete_ame_dark", (0.30, 0.30, 0.34)),
            step=m("M_metal_grate_ame", (0.30, 0.31, 0.33), rough=0.6, metal=0.4), stone=m("M_concrete_ame_base", (0.36, 0.37, 0.40)),
            pave=m("M_paving_ame", (0.34, 0.35, 0.37)), wood=m("M_wood_ame", (0.30, 0.24, 0.20)),
            wood_dk=m("M_wood_ame_dark", (0.20, 0.16, 0.14)), lat=m("M_metal_ame_bars", (0.26, 0.27, 0.29), rough=0.5, metal=0.5),
            roof=m("M_roof_metal_ame", (0.36, 0.40, 0.44), rough=0.55, metal=0.3), roof2=m("M_roof_metal_ame_rust", (0.52, 0.36, 0.26), rough=0.7, metal=0.2),
            c1=m("M_cloth_ame_blue", (0.30, 0.36, 0.52)), c2=m("M_cloth_ame_grey", (0.70, 0.70, 0.66)),
            c3=m("M_cloth_ame_rust", (0.55, 0.25, 0.22)), metal=m("M_pipe_ame", (0.50, 0.54, 0.56), rough=0.45, metal=0.5),
            glow=m("M_window_glow_ame", (1.0, 0.85, 0.55), emit=(1.0, 0.78, 0.45)),
            pipe=m("M_pipe_ame_green", (0.44, 0.53, 0.49), rough=0.45, metal=0.4), moss=m("M_moss_ame", (0.30, 0.36, 0.26)),
        )
    return P


# ------------------------------------------------------------------ çerçeve + temel
def fr(face, x, y, z=0.0):
    return S.pframe((x, y, z), FACES[face])


def lb(G, m, M, c, s, col=False):
    return S.lbox(G, m, M, c, s, col)


def rrect(w, d, r, n=4, cx=0.0, cy=0.0, seg=None):
    """Köşeleri yuvarlatılmış dikdörtgen (XY) nokta listesi. seg: düz kenarları bu boydan kısa parçalara böl."""
    if seg:
        base = rrect(w, d, r, n, cx, cy)
        out = []
        for i in range(len(base)):
            a = Vector(base[i]); b = Vector(base[(i + 1) % len(base)])
            k = max(1, int(math.ceil((b - a).length / seg)))
            for j in range(k):
                p = a.lerp(b, j / k)
                out.append((p.x, p.y))
        return out
    r = min(r, w / 2 - 0.01, d / 2 - 0.01)
    pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx, ccy = cx + sx * (w / 2 - r), cy + sy * (d / 2 - r)
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return pts


def wall_holes(G, m, M, u0, u1, v0, v1, t, holes=(), col=True, d_out=0.0):
    """Düz duvar (yerel u0..u1, v0..v1, kalınlık t içeri), holes [(uc, vb, w, h)] gerçek açıklık."""
    us = {u0, u1}; vs = {v0, v1}
    for (uc, vb, w, h) in holes:
        for u in (uc - w / 2, uc + w / 2):
            if u0 < u < u1:
                us.add(u)
        for vv in (vb, vb + h):
            if v0 < vv < v1:
                vs.add(vv)
    us = sorted(us); vs = sorted(vs)

    def inside(u, vv):
        for (uc, vb, w, h) in holes:
            if uc - w / 2 < u < uc + w / 2 and vb < vv < vb + h:
                return True
        return False
    for j in range(len(vs) - 1):
        va, vb_ = vs[j], vs[j + 1]
        run = None
        for i in range(len(us) - 1):
            ua, ub = us[i], us[i + 1]
            solid = not inside((ua + ub) / 2, (va + vb_) / 2)
            if solid:
                run = (run[0], ub) if run else (ua, ub)
            if (not solid or i == len(us) - 2) and run:
                a, b = run
                lb(G, m, M, ((a + b) / 2, (va + vb_) / 2, d_out - t / 2), (b - a, vb_ - va, t), col)
                run = None


def door_fill(G, P, M, uc, vb, w, h, t, kind="wood", step=True, frame_m=None, leaf_m=None):
    """Açıklığa kapı kanadı (içe gömülü) + kalın söve + lento + eşik."""
    fm = frame_m or P.get("trim") or P["wood_dk"]
    lm = leaf_m or P["wood"]
    if kind == "metal":
        lm = P.get("metal", P["iron"])
    lb(G, lm, M, (uc, vb + h / 2, -t * 0.65), (w, h, 0.08), col=True)
    n = max(2, int(w / 0.28))
    for k in range(1, n):
        lb(G, P["dark"], M, (uc - w / 2 + w * k / n, vb + h / 2, -t * 0.65 + 0.045), (0.025, h - 0.1, 0.012))
    if kind == "metal":
        for z in (0.3, h * 0.5, h - 0.3):
            lb(G, P["iron"], M, (uc, vb + z, -t * 0.65 + 0.05), (w - 0.06, 0.06, 0.02))
    for s in (-1, 1):
        lb(G, fm, M, (uc + s * (w / 2 + 0.07), vb + h / 2, 0.02), (0.14, h + 0.02, 0.16))
    lb(G, fm, M, (uc, vb + h + 0.09, 0.04), (w + 0.42, 0.18, 0.2))
    G.sphere(P["iron"], tuple(S.L(M, uc + w * 0.32, vb + 1.0, -t * 0.65 + 0.07)), 0.045, segs=8, rings=5)
    if step and vb < 0.4:
        lb(G, P["step"], M, (uc, max(vb, 0.12) / 2, 0.35), (w + 0.7, max(vb, 0.12), 0.7), col=True)


def win_fill(G, P, M, uc, vb, w, h, t, mull=(1, 1), shutters=False, bars=False, frame_m=None, sill=True, glow=False):
    fm = frame_m or P.get("trim") or P["wood_dk"]
    gm = P.get("glow") if glow and P.get("glow") else P["dark"]
    lb(G, gm, M, (uc, vb + h / 2, -t * 0.7), (w, h, 0.04))
    mu, mv = mull
    for k in range(1, mu + 1):
        lb(G, P["lat"], M, (uc - w / 2 + w * k / (mu + 1), vb + h / 2, -t * 0.62), (0.045, h, 0.05))
    for k in range(1, mv + 1):
        lb(G, P["lat"], M, (uc, vb + h * k / (mv + 1), -t * 0.62), (w, 0.045, 0.05))
    for s in (-1, 1):
        lb(G, fm, M, (uc + s * (w / 2 + 0.05), vb + h / 2, 0.02), (0.1, h + 0.2, 0.1))
    lb(G, fm, M, (uc, vb + h + 0.06, 0.03), (w + 0.3, 0.12, 0.13))
    if sill:
        lb(G, P["band"], M, (uc, vb - 0.05, 0.08), (w + 0.36, 0.1, 0.22))
    if shutters:
        for s in (-1, 1):
            lb(G, P["wood"], M, (uc + s * (w * 0.75 + 0.14), vb + h / 2, 0.06), (w * 0.5, h, 0.05))
            for k in range(4):
                lb(G, P["wood_dk"], M, (uc + s * (w * 0.75 + 0.14), vb + h * (k + 0.5) / 4, 0.09), (w * 0.46, 0.03, 0.02))
    if bars:
        nb = max(2, int(w / 0.14))
        for k in range(1, nb):
            lb(G, P["iron"], M, (uc - w / 2 + w * k / nb, vb + h / 2, 0.02), (0.03, h, 0.03))


def shell(G, P, x0, x1, y0, y1, z0, z1, t=0.3, open_=None, m=None, col=True, fill=True, wkw=None, faces=('-Y', '+Y', '-X', '+X')):
    """Kutu gövde: dört duvar gerçek açıklıklı. open_ = {face: [(uc, vb, w, h, kind)]}; kind 'door'|'win'|'door_m'|
    'win_s' (kepenkli)|'win_b' (parmaklıklı)|'win_g' (ışıklı)|'gap' (boş). uc yüz ortasına göre (dışarıdan bakana sağ +)."""
    m = m or P["wall"]
    open_ = open_ or {}
    W = x1 - x0; D = y1 - y0
    spec = {'-Y': (((x0 + x1) / 2, y0), W / 2), '+Y': (((x0 + x1) / 2, y1), W / 2),
            '-X': ((x0, (y0 + y1) / 2), D / 2 - t), '+X': ((x1, (y0 + y1) / 2), D / 2 - t)}
    frames = {}
    for face, ((ox, oy), hw) in spec.items():
        if face not in faces:
            continue
        M = fr(face, ox, oy, z0)
        frames[face] = M
        ops = open_.get(face, [])
        wall_holes(G, m, M, -hw, hw, 0.0, z1 - z0, t, [(o[0], o[1], o[2], o[3]) for o in ops], col=col)
        if not fill:
            continue
        for o in ops:
            uc, vb, w, h, kind = o[:5]
            if kind == "hole":
                lb(G, P["dark"], M, (uc, vb + h / 2, -t * 0.75), (w, h, 0.04))
            elif kind.startswith("door"):
                door_fill(G, P, M, uc, vb, w, h, t, kind="metal" if kind == "door_m" else "wood", step=(z0 + vb) < 0.5)
            elif kind.startswith("win"):
                win_fill(G, P, M, uc, vb, w, h, t, mull=(1, 1) if w < 1.3 else (2, 1),
                         shutters=kind == "win_s", bars=kind == "win_b", glow=kind == "win_g", **(wkw or {}))
    return frames


def slab(G, m, x0, x1, y0, y1, z0, z1, col=True):
    G.box(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), col=col)


def band_rect(G, m, x0, x1, y0, y1, z, h=0.18, out=0.08):
    slab(G, m, x0 - out, x1 + out, y0 - out, y1 + out, z - h / 2, z + h / 2, col=False)


def parapet(G, m, x0, x1, y0, y1, z, h=1.0, t=0.22, gaps=(), cap=None):
    """Düz dam korkuluğu. gaps: [(face, u_center, w)]."""
    segs = []
    for face, (a, b, fixed) in (('-Y', (x0, x1, y0)), ('+Y', (x0, x1, y1)), ('-X', (y0 + t, y1 - t, x0)), ('+X', (y0 + t, y1 - t, x1))):
        cuts = sorted([(g[1] - g[2] / 2, g[1] + g[2] / 2) for g in gaps if g[0] == face])
        cur = a
        for c0, c1 in cuts + [(b, b)]:
            if c0 - cur > 0.05:
                segs.append((face, cur, c0, fixed))
            cur = max(cur, c1)
    for face, a, b, f in segs:
        if face in ('-Y', '+Y'):
            yy = f + (t / 2 if face == '-Y' else -t / 2)
            G.box(m, ((a + b) / 2, yy, z + h / 2), (b - a, t, h), col=True)
            if cap:
                G.box(cap, ((a + b) / 2, yy, z + h + 0.05), (b - a + 0.06, t + 0.1, 0.1))
        else:
            xx = f + (t / 2 if face == '-X' else -t / 2)
            G.box(m, (xx, (a + b) / 2, z + h / 2), (t, b - a, h), col=True)
            if cap:
                G.box(cap, (xx, (a + b) / 2, z + h + 0.05), (t + 0.1, b - a + 0.06, 0.1))


def offset_in(outer, t):
    """CCW çokgeni t kadar içeri kaydır (köşe başına ortalama normal) — aynı nokta sayısı."""
    n = len(outer)
    out = []
    for i in range(n):
        a = Vector(outer[i - 1]); b = Vector(outer[i]); c = Vector(outer[(i + 1) % n])
        n1 = Vector(((b - a).y, -(b - a).x)).normalized(); n2 = Vector(((c - b).y, -(c - b).x)).normalized()
        nn = (n1 + n2).normalized()
        k = t / max(0.3, nn.dot(n1))
        out.append((b.x - nn.x * k, b.y - nn.y * k))
    return out


def ring(G, m, outer, inner, z0, z1, gaps=(), col=True):
    """Halka duvar: outer CCW çokgen, inner aynı sayıda nokta ya da kalınlık (sayı). gaps: atlanacak kenar indisleri."""
    if not isinstance(inner, (list, tuple)):
        inner = offset_in(outer, inner)
    n = len(outer)
    bm = G._bm(m, col)
    for i in range(n):
        if i in gaps:
            continue
        j = (i + 1) % n
        vs = [bm.verts.new((p[0], p[1], z)) for p, z in ((outer[i], z0), (outer[j], z0), (inner[j], z0), (inner[i], z0),
                                                          (outer[i], z1), (outer[j], z1), (inner[j], z1), (inner[i], z1))]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[k] for k in f])


def gap_idx(pts, x, y, r):
    out = []
    n = len(pts)
    for i in range(n):
        a = Vector(pts[i]); b = Vector(pts[(i + 1) % n])
        if ((a + b) / 2 - Vector((x, y))).length < r:
            out.append(i)
    return out


def rail_line(G, m, p0, p1, h=1.05, post=1.2, r=0.035, col=True, mid=True):
    """İki nokta (zemin hizası) arası korkuluk: dikme + üst küpeşte (+ ara çubuk). Eğimli olabilir."""
    p0 = Vector(p0); p1 = Vector(p1)
    L_ = (p1 - p0).length
    n = max(1, int(math.ceil(L_ / post)))
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        G.box(m, (p.x, p.y, p.z + h / 2), (r * 2, r * 2, h), col=col)
    up = Vector((0, 0, h))
    G.seg_box(m, p0 + up, p1 + up, r * 2.4, r * 2.0, col=col)
    if mid:
        G.seg_box(m, p0 + up * 0.5, p1 + up * 0.5, r * 1.4, r * 1.4)


# ------------------------------------------------------------------ merdiven + rampa çarpışması
def ramp_strip(root, name, pts, side, width, thick=0.3):
    """pts: orta hat noktaları (basamak burunları / sahanlık), side: yatay yan vektör. Eğik yürüme şeridi -colonly."""
    side = Vector(side).normalized() * (width / 2)
    bm = bmesh.new()
    rows = []
    for p in pts:
        p = Vector(p)
        rows.append([bm.verts.new(p - side), bm.verts.new(p + side), bm.verts.new(p + side - Vector((0, 0, thick))),
                     bm.verts.new(p - side - Vector((0, 0, thick)))])
    for i in range(len(rows) - 1):
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new((rows[i][k], rows[i][l], rows[i + 1][l], rows[i + 1][k]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return K._link(bpy.data.objects.new(name + "-colonly", me), root)


def stair(G, root, P, p0, dirv, width, z_top, tag="stair", m=None, solid=True, rails=(True, True), rail_m=None,
          land_every=12, lip=1.2, side_wall=None, z0=None, open_riser=False):
    """Düz merdiven: p0 = ilk basamağın dibi (orta), dirv = çıkış yönü (yatay). z_top'a kadar; 12 rıhtta 1,2 m sahanlık;
    üstte 'lip' kadar düz dudak (çarpışma). Döndürür: üst dudak sonu noktası."""
    m = m or P["step"]
    d = Vector(dirv).normalized(); side = Vector((-d.y, d.x, 0))
    p = Vector(p0); zb = p.z if z0 is None else z0
    H = z_top - p.z
    n = max(1, int(math.ceil(H / RISE - 1e-6)))
    R = H / n
    path = [p.copy()]
    z = p.z
    s = p.copy()
    cnt = 0
    rail_pts = [p.copy()]
    for i in range(n):
        z += R
        c = s + d * (TREAD / 2)
        if solid:
            hh = z - zb
            G.obox(m, (c.x, c.y, zb + hh / 2), d, side, (TREAD, width, hh), col=False)
        else:
            G.obox(m, (c.x, c.y, z - 0.04), d, side, (TREAD + 0.03, width, 0.08), col=False)
        G.obox(P["band"], (c.x - d.x * (TREAD / 2 - 0.02), c.y - d.y * (TREAD / 2 - 0.02), z - 0.02), d, side, (0.05, width + 0.02, 0.04))
        s = s + d * TREAD
        path.append(Vector((s.x - d.x * TREAD, s.y - d.y * TREAD, z)))
        cnt += 1
        if cnt == land_every and i < n - 1:
            cnt = 0
            c = s + d * 0.6
            if solid:
                G.obox(m, (c.x, c.y, zb + (z - zb) / 2), d, side, (1.2, width, z - zb), col=False)
            else:
                G.obox(m, (c.x, c.y, z - 0.06), d, side, (1.2, width, 0.12), col=False)
            path.append(Vector((s.x, s.y, z)))
            s = s + d * 1.2
            path.append(Vector((s.x, s.y, z)))
            rail_pts.append(Vector((s.x - d.x * 1.2, s.y - d.y * 1.2, z)))
            rail_pts.append(Vector((s.x, s.y, z)))
    top = Vector((s.x, s.y, z))
    path.append(top)
    path.append(top + d * lip)
    path = [Vector((q.x, q.y, q.z)) for q in path]
    path.insert(0, Vector(p0) - d * 0.6)
    ramp_strip(root, tag + "_ramp", path, side, width - 0.1)
    # görünür taraf duvarları da çarpışma (basamak gövdeleri yukarıda col=False: rampa yürünür, yan yüzü duvar)
    if solid:
        bm_pts = []
    rail_pts.append(top)
    rm = rail_m or P.get("metal", P["iron"])
    for si, on in zip((-1, 1), rails):
        if not on:
            continue
        off = side * (si * (width / 2 - 0.06))
        prev = Vector(p0) + off
        prev.z = Vector(p0).z + R
        for q in rail_pts[1:]:
            qq = q + off
            rail_line(G, rm, prev, qq, h=1.0, post=1.1, r=0.03)
            prev = qq
    if side_wall:
        for si in (-1, 1):
            if not side_wall[si > 0]:
                continue
    return top, R, n


def stair_block_col(G, m, p0, dirv, width, length, z0, z1):
    """Merdiven kütlesinin yan yüzleri için katı kutu (rampanın altında kalır; dışarıdan yan duvar)."""
    d = Vector(dirv).normalized(); side = Vector((-d.y, d.x, 0))
    c = Vector(p0) + d * (length / 2)
    G.obox(m, (c.x, c.y, (z0 + z1) / 2), d, side, (length, width, z1 - z0), col=True)


# ------------------------------------------------------------------ yazı / simge
KJ = {
    "ramen": [  # ラーメン (dört hücre)
        [((-0.5, 0.75), (0.5, 0.75)), ((-0.6, 0.25), (0.6, 0.25)), ((0.6, 0.25), (0.35, -0.4)), ((0.35, -0.4), (-0.35, -0.85))],
        [((-0.75, 0.0), (0.75, 0.0))],
        [((0.5, 0.8), (-0.6, -0.85)), ((-0.45, 0.25), (0.55, -0.45))],
        [((-0.65, 0.65), (-0.3, 0.4)), ((-0.65, -0.7), (0.65, 0.55))]],
    "buki": [[((-0.4, 0.75), (0.1, 0.75)), ((-0.75, 0.4), (0.6, 0.4)), ((0.2, 0.9), (0.35, -0.3)), ((0.35, -0.3), (0.75, -0.85)),
              ((-0.5, 0.05), (-0.5, -0.7)), ((-0.5, -0.3), (-0.1, -0.3)), ((-0.25, 0.12), (-0.25, -0.72)), ((-0.8, -0.75), (0.05, -0.75)),
              ((0.55, 0.8), (0.72, 0.62))]],
    "fuku": [[((-0.75, 0.8), (-0.8, -0.85)), ((-0.75, 0.8), (-0.25, 0.8)), ((-0.25, 0.8), (-0.25, -0.85)), ((-0.75, 0.3), (-0.25, 0.3)),
              ((-0.75, -0.15), (-0.25, -0.15)), ((0.05, 0.8), (0.05, -0.85)), ((0.05, 0.8), (0.65, 0.8)), ((0.65, 0.8), (0.6, 0.4)),
              ((0.05, 0.1), (0.75, 0.1)), ((0.2, 0.1), (0.75, -0.85)), ((0.7, 0.1), (0.2, -0.6))]],
    "kusuri": [[((-0.8, 0.7), (0.8, 0.7)), ((-0.35, 0.92), (-0.35, 0.5)), ((0.35, 0.92), (0.35, 0.5)),
                ((-0.2, 0.38), (0.2, 0.38)), ((-0.2, 0.38), (-0.2, 0.05)), ((0.2, 0.38), (0.2, 0.05)), ((-0.2, 0.05), (0.2, 0.05)),
                ((-0.55, 0.3), (-0.4, 0.1)), ((0.55, 0.3), (0.4, 0.1)),
                ((-0.7, -0.2), (0.7, -0.2)), ((0.0, -0.05), (0.0, -0.92)), ((0.0, -0.2), (-0.6, -0.75)), ((0.0, -0.2), (0.6, -0.75))]],
    "yado": [[((0.0, 0.95), (0.0, 0.8)), ((-0.8, 0.75), (0.8, 0.75)), ((-0.8, 0.75), (-0.8, 0.55)), ((0.8, 0.75), (0.8, 0.55)),
              ((-0.45, 0.5), (-0.7, 0.0)), ((-0.55, 0.2), (-0.55, -0.9)), ((-0.2, 0.45), (0.75, 0.45)), ((-0.1, 0.25), (0.65, 0.25)),
              ((-0.1, 0.25), (-0.1, -0.85)), ((0.65, 0.25), (0.65, -0.85)), ((-0.1, -0.3), (0.65, -0.3)), ((-0.1, -0.85), (0.65, -0.85))]],
    "chohan": [[((-0.8, 0.7), (0.8, 0.7)), ((0.1, 0.7), (0.1, -0.7)), ((0.1, -0.7), (-0.2, -0.5))],
               [((-0.5, 0.8), (-0.3, 0.5)), ((0.5, 0.8), (0.3, 0.5)), ((-0.6, 0.3), (0.6, 0.3)), ((-0.85, -0.1), (0.85, -0.1)), ((0.0, 0.9), (0.0, -0.9))]],
    "nin": [[((-0.4, 0.8), (-0.75, 0.2)), ((-0.55, 0.45), (-0.55, -0.85)), ((0.8, 0.8), (-0.1, 0.6)), ((-0.1, 0.15), (0.85, 0.15)),
             ((0.35, 0.65), (0.35, -0.75)), ((-0.1, -0.75), (0.85, -0.75))]],
    "hon": [[((-0.8, 0.45), (0.8, 0.45)), ((0.0, 0.9), (0.0, -0.9)), ((0.0, 0.45), (-0.75, -0.5)), ((0.0, 0.45), (0.75, -0.5)),
             ((-0.35, -0.45), (0.35, -0.45))]],
    "ban": [[((0.5, 0.9), (-0.5, 0.75)), ((-0.6, 0.5), (0.6, 0.5)), ((0.0, 0.85), (0.0, 0.05)), ((0.0, 0.4), (-0.6, 0.05)),
             ((0.0, 0.4), (0.6, 0.05)), ((-0.5, -0.05), (0.5, -0.05)), ((-0.5, -0.05), (-0.5, -0.9)), ((0.5, -0.05), (0.5, -0.9)),
             ((-0.5, -0.9), (0.5, -0.9)), ((-0.5, -0.47), (0.5, -0.47)), ((0.0, -0.05), (0.0, -0.9))]],
    "shoku": [[((0.0, 0.95), (-0.8, 0.35)), ((0.0, 0.95), (0.8, 0.35)), ((-0.4, 0.3), (0.4, 0.3)), ((-0.4, 0.3), (-0.4, -0.8)),
               ((0.4, 0.3), (0.4, -0.25)), ((-0.4, 0.0), (0.4, 0.0)), ((-0.4, -0.25), (0.4, -0.25)), ((-0.4, -0.8), (0.6, -0.5)),
               ((0.1, -0.35), (0.7, -0.85))]],
}


def sign_text(G, P, M, key, cx, cy, h, d=0.0, w=0.07, vertical=False):
    """Levhaya kabartma mürekkep yazı. M = levha yüzü çerçevesi; cx,cy yazı merkezi; h karakter boyu."""
    cells = KJ[key]
    n = len(cells)
    for i, st in enumerate(cells):
        if vertical:
            ox, oy = cx, cy + (n - 1) * h * 0.55 - i * h * 1.1
        else:
            ox, oy = cx - (n - 1) * h * 0.55 + i * h * 1.1, cy
        strokes = [((a[0] * 0.5 + ox / h, a[1] * 0.5 + oy / h), (b[0] * 0.5 + ox / h, b[1] * 0.5 + oy / h)) for a, b in st]
        S.kanji(G, P["ink"], M, strokes, h, w, d=0.03, z=d)


def board(G, P, M, cx, cy, w, h, key=None, m=None, frame=True, vertical=False, th=0.07):
    """Tabela levhası: M yüzünde (u,v) merkez; d=0 yüzden dışa doğru th kalın."""
    m = m or P["wood"]
    lb(G, m, M, (cx, cy, th / 2), (w, h, th))
    if frame:
        for s in (-1, 1):
            lb(G, P["wood_dk"], M, (cx + s * (w / 2 + 0.03), cy, th / 2 + 0.01), (0.06, h + 0.12, th + 0.04))
            lb(G, P["wood_dk"], M, (cx, cy + s * (h / 2 + 0.03), th / 2 + 0.01), (w + 0.12, 0.06, th + 0.04))
    if key:
        nch = len(KJ[key])
        ch = min(h * 0.72, w * 0.8 / (nch * 1.1)) if not vertical else min(w * 0.72, h * 0.8 / (nch * 1.1))
        sign_text(G, P, M, key, cx, cy, ch, d=th, w=max(0.035, ch * 0.09), vertical=vertical)


def emblem(G, m, M, village, cx, cy, r, d=0.0):
    """Köy simgesi kabartması (bayrak / levha üstü)."""
    if village == "ame":
        for k in range(4):
            u = cx - r * 0.6 + k * r * 0.4
            S.lbox(G, m, M, (u, cy, d + 0.02), (r * 0.1, r * 1.6, 0.04))
    elif village == "suna":
        S.kanji(G, m, M, [((-0.5, 0.6), (0.5, 0.6)), ((0.5, 0.6), (-0.5, -0.6)), ((-0.5, -0.6), (0.5, -0.6)), ((-0.5, 0.6), (0.5, -0.6))],
                r, r * 0.1, d=0.03, z=d)
    elif village == "kiri":
        S.kanji(G, m, M, [((-0.8, 0.5), (0.8, 0.5)), ((-0.5, 0.0), (0.5, 0.0)), ((-0.25, -0.5), (0.25, -0.5)),
                          ((-0.8, 0.5), (-0.25, -0.5)), ((0.8, 0.5), (0.25, -0.5))], r, r * 0.1, d=0.03, z=d)
    elif village == "kumo":
        S.kanji(G, m, M, [((-0.8, -0.3), (0.8, -0.3)), ((-0.8, -0.3), (-0.6, 0.2)), ((-0.6, 0.2), (-0.2, 0.3)),
                          ((-0.2, 0.3), (0.0, 0.7)), ((0.0, 0.7), (0.4, 0.5)), ((0.4, 0.5), (0.5, 0.2)), ((0.5, 0.2), (0.8, -0.3))],
                r, r * 0.1, d=0.03, z=d)
    else:  # iwa: dağ
        S.kanji(G, m, M, [((-0.8, -0.5), (0.8, -0.5)), ((-0.8, -0.5), (0.0, 0.7)), ((0.0, 0.7), (0.8, -0.5)),
                          ((-0.3, -0.05), (0.3, -0.05))], r, r * 0.1, d=0.03, z=d)


# ------------------------------------------------------------------ hareketli parçalar (S.Anim kuyruğu)
def q(kind, *a, **kw):
    _state["anim"].append((kind, a, kw))


def noren(name, top, w, h, mats_, axis='X', panels=3, phase=0.0):
    nu = panels * 3 + (panels - 1)
    gaps = {i * 4 + 3 for i in range(panels - 1)}

    def fn(u, v, nu=nu, gaps=gaps):
        i = min(int(u * nu), nu - 1)
        if i in gaps and v > 0.22:
            return -1
        return 0
    q("hang", name, top, w, h, mats_, mat_fn=fn, axis=axis, ncol=3, nb=4, amp=6.0, phase=phase, nu=nu, nv=8)


def lantern(root, P, name, top, h=0.55, r=0.2, phase=0.0, paper=None):
    objs = A.chochin(root, name, top, h, r, paper or P["lamp"], P["lampcap"])
    q("rigid", name + "_b", top, objs, amp=(5.0, 2.5), phase=phase)
    return objs


def swing_sign(root, P, name, pivot, w, h, key=None, axis='X', phase=0.0, m=None):
    """Kollu demirden sarkan tabela (iki kanca + levha) — ayrı nesne, sarkaç."""
    x, y, z = pivot
    Gs = BK.Geo(root)
    nrm = (0, -1, 0) if axis == 'X' else (-1, 0, 0)
    Mf = S.pframe((x, y, z - 0.18 - h), nrm)
    board(Gs, P, Mf, 0.0, h / 2, w, h, key, m=m, th=0.05)
    Mb = S.pframe((x, y, z - 0.18 - h), tuple(-c for c in nrm))
    lb(Gs, m or P["wood"], Mb, (0.0, h / 2, 0.025), (w, h, 0.05))
    for s in (-1, 1):
        lb(Gs, P["iron"], Mf, (s * w * 0.35, h + 0.09, 0.0), (0.02, 0.2, 0.02))
    Gs.root = root
    old = dict(Gs.parts)
    objs = []
    for (mname, col), (bm, mm) in old.items():
        o = K.mesh_obj(root, "%s_%s" % (name, mname), bm, mm, False)
        objs.append(o)
    Gs.parts = {}
    q("rigid", name + "_b", pivot, objs, amp=(9.0, 3.0), phase=phase, axis=axis)
    return objs


def flag(name, top, fw, fh, mats_, phase=0.0):
    q("flag", name, top, fw, fh, mats_, phase=phase)


def cloth_awning(name, x0, x1, y0, y1, z, sag, mats_, z_end=None, phase=0.0):
    q("billow", name, x0, x1, y0, y1, z, sag, mats_, z_end=z_end, phase=phase)


def _run_anim(root, name):
    if not _state["anim"]:
        return None
    a = S.Anim(root, name)
    for kind, args, kw in _state["anim"]:
        getattr(a, kind)(*args, **kw)
    return a.done()


# ------------------------------------------------------------------ küçük donatı
def pot(G, P, x, y, r=0.25, h=0.45, plant="leaf", m=None):
    G.lathe(m or P["band"], x, y, [(0.0, 0.0), (r * 0.75, 0.0), (r, h * 0.85), (r * 1.08, h), (r * 0.9, h), (0.0, h * 0.85)], 12, col=True)
    G.cyl(P["soil"], (x, y, h * 0.9), r * 0.88, 0.04, segs=10)
    if plant == "succ":
        for k in range(7):
            a = k * 2.4
            G.sphere(P["succ"], (x + r * 0.4 * math.cos(a), y + r * 0.4 * math.sin(a), h + 0.12 + 0.05 * (k % 2)), r * 0.35,
                     segs=8, rings=5, scale=(0.5, 0.5, 1.3))
    elif plant == "leaf":
        for k in range(9):
            a = k * 2.1
            tip = Vector((x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), h + 0.35 + 0.15 * (k % 3)))
            G.seg_box(P["leaf"], (x, y, h + 0.02), tip, 0.09, 0.015)
    elif plant == "bonsai":
        G.tube(P["wood_dk"], [(x, y, h), (x + 0.08, y, h + 0.25), (x - 0.05, y, h + 0.45)], [0.05, 0.04, 0.03], segs=6)
        G.sphere(P["leaf"], (x - 0.05, y, h + 0.55), r * 1.2, segs=10, rings=6, scale=(1.2, 1.0, 0.55))


def crate(G, P, x, y, z, s=0.6, rot=0.0):
    G.box(P["wood"], (x, y, z + s / 2), (s, s, s), rot=(0, 0, rot), col=True)
    for dz in (0.08, s - 0.08):
        G.box(P["wood_dk"], (x, y, z + dz), (s + 0.02, s + 0.02, 0.06), rot=(0, 0, rot))


def barrel(G, P, x, y, z=0.0, r=0.3, h=0.85, m=None):
    G.lathe(m or P["wood"], x, y, [(0.0, z), (r * 0.88, z), (r, z + h / 2), (r * 0.88, z + h), (0.0, z + h)], 14, col=True)
    for zz in (0.15, h - 0.15):
        G.lathe(P["iron"], x, y, [(r * 0.9, z + zz - 0.03), (r * 0.97, z + zz - 0.03), (r * 0.97, z + zz + 0.03), (r * 0.9, z + zz + 0.03)], 14)


def stool(G, P, x, y, h=0.65, r=0.2, m=None):
    G.cyl(m or P["wood"], (x, y, h - 0.04), r, 0.08, segs=12, col=True)
    G.cyl(P["iron"], (x, y, (h - 0.08) / 2), 0.04, h - 0.08, segs=6, col=True)
    G.cyl(P["iron"], (x, y, 0.02), r * 0.8, 0.04, segs=10)


def bench(G, P, x, y, w=1.8, rot=0.0, m=None, back=False):
    R = BK.rotm((0, 0, rot))
    def P_(dx, dy, dz):
        v = R @ Vector((dx, dy, dz))
        return (x + v.x, y + v.y, v.z)
    G.box(m or P["wood"], P_(0, 0, 0.45), (w, 0.42, 0.07), rot=(0, 0, rot), col=True)
    for s in (-1, 1):
        G.box(P["wood_dk"], P_(s * (w / 2 - 0.15), 0, 0.21), (0.1, 0.38, 0.42), rot=(0, 0, rot), col=True)
    if back:
        G.box(m or P["wood"], P_(0, 0.2, 0.8), (w, 0.05, 0.3), rot=(0, 0, rot))


def sack(G, P, x, y, z=0.0, r=0.25, m=None):
    G.sphere(m or P["c2"], (x, y, z + r * 0.9), r, segs=10, rings=6, scale=(1.0, 0.85, 1.1))


def cushion_plinth(G, m, x, y, r, h=0.3):
    G.lathe(m, x, y, [(0, 0), (r, 0), (r + 0.06, h * 0.5), (r, h), (0, h)], 24, col=True)


# ------------------------------------------------------------------ bitiş
def finish(root, G, close=None, door=None, extra_note=""):
    name = _state["name"]; village = _state["village"]
    G.flush()
    _run_anim(root, name)
    K.finish(root, name, video=False, views=VIEWS, res=(960, 540))
    lo, hi = K._bounds(root)
    tris = BK.eval_tris(root)
    d = door if door is not None else _state["door"]
    if close:
        cam, tgt = close
        S.extra_shot(name, "yakin", cam, tgt, lens=30, res=(960, 540))
    rec = dict(name=name, village=village, tris=tris,
               size_m=[round(hi.x - lo.x, 1), round(hi.y - lo.y, 1), round(hi.z - lo.z, 1)],
               godot_x=[round(lo.x, 2), round(hi.x, 2)], godot_z=[round(-hi.y, 2), round(-lo.y, 2)], height=round(hi.z, 2),
               door_godot=[round(d[0], 2), round(d[2], 2), round(-d[1], 2)], note=extra_note)
    with open(INFO, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("VX_OK", json.dumps(rec, ensure_ascii=False))


# ------------------------------------------------------------------ tambur gövde (gerçek açıklıklı) + taç + çalı
def drum_open(G, P, cx, cy, r, z0, z1, holes=(), t=0.35, m=None, segs=40, fill=True, col=True):
    """Kalın tambur duvar; holes [(ang_deg, w, vb, h, kind)] gerçek açıklık. kind door|door_m|win|win_s|win_b|gap."""
    m = m or P["wall"]
    ri = r - t
    hs = sorted([(math.radians(a) - (w / 2) / r, math.radians(a) + (w / 2) / r, vb, h, a, w, kind) for a, w, vb, h, kind in holes])
    prof = lambda za, zb: [(ri, za), (r, za), (r, zb), (ri, zb)]
    if not hs:
        G.lathe(m, cx, cy, prof(z0, z1), segs, col=col)
        return
    n = len(hs)
    for i in range(n):
        a0, a1, vb, h, a, w, kind = hs[i]
        nxt = hs[(i + 1) % n][0] + (2 * math.pi if i == n - 1 else 0)
        if nxt - a1 > 0.01:
            G.lathe(m, cx, cy, prof(z0, z1), max(2, int(segs * (nxt - a1) / (2 * math.pi))), a1, nxt, col=col)
        k = max(2, int(segs * (a1 - a0) / (2 * math.pi)) + 1)
        if vb > 0.01:
            G.lathe(m, cx, cy, prof(z0, z0 + vb), k, a0, a1, col=col)
        if z0 + vb + h < z1 - 0.01:
            G.lathe(m, cx, cy, prof(z0 + vb + h, z1), k, a0, a1, col=col)
        if not fill:
            continue
        M = S.wframe(cx, cy, r, math.radians(a), z0)
        if kind == "hole":
            lb(G, P["dark"], M, (0.0, vb + h / 2, -t * 0.75), (w, h, 0.04))
        elif kind.startswith("door"):
            door_fill(G, P, M, 0.0, vb, w * 0.92, h, t, kind="metal" if kind == "door_m" else "wood", step=(z0 + vb) < 0.5)
        elif kind.startswith("win"):
            win_fill(G, P, M, 0.0, vb, w * 0.9, h, t, mull=(1, 1), shutters=kind == "win_s", bars=kind == "win_b", glow=kind == "win_g")


def crown(G, m, cx, cy, r, z, over=0.55, rise=0.8, t=0.45, segs=40, col=True, ribs=True):
    """Kiri kule tacı: duvardan dışa taşan kiremit halka (alt kenarı kalkık), içi açık bahçe."""
    prof = [(r - t, z), (r + 0.05, z), (r + over, z + 0.15), (r + over + 0.05, z + 0.32), (r + 0.25, z + rise), (r - t, z + rise)]
    G.lathe(m, cx, cy, prof, segs, col=col)
    if ribs:
        G.skirt_ribs(m, cx, cy, r + 0.25, z + rise, r + over + 0.02, z + 0.3, int(segs * 1.2), w=0.1, h=0.05)


def shrub(G, P, x, y, z, r=0.8, h=0.9, n=26, m=None):
    """Çalı: yaprak kartı demeti (küre değil) — ince eğik yaprak plakaları + birkaç dal."""
    m = m or P["leaf"]
    for k in range(n):
        a = random.uniform(0, 2 * math.pi); rr = r * math.sqrt(random.uniform(0.05, 1.0))
        zz = z + h * random.uniform(0.15, 1.0) * (1.0 - 0.5 * (rr / r) ** 2)
        c = (x + rr * math.cos(a), y + rr * math.sin(a), zz)
        G.box(m, c, (random.uniform(0.28, 0.45), random.uniform(0.16, 0.26), 0.012),
              rot=(random.uniform(-0.9, 0.9), random.uniform(-0.9, 0.9), random.uniform(0, math.pi)))
    for k in range(4):
        a = k * 1.7
        G.seg_box(P["wood_dk"], (x, y, z), (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), z + h * 0.6), 0.04, 0.04)


def roof_garden(G, P, cx, cy, r, z, n=4):
    G.cyl(P["soil"], (cx, cy, z + 0.25), r, 0.5, segs=24, col=True)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.4
        rr = r * 0.55 if n > 1 else 0.0
        shrub(G, P, cx + rr * math.cos(a), cy + rr * math.sin(a), z + 0.45, r=min(1.2, r * 0.45), h=1.0, n=22)


def slit_rows(G, P, cx, cy, r, z0, dz, rows, n, w=0.7, h=0.32, a0=0.0, skip=None, m=None):
    """Kule yüzünde yatay yarık pencere sıraları: koyu gömme + alt denizlik."""
    for i in range(rows):
        z = z0 + i * dz
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + (math.pi / n if i % 2 else 0.0)
            if skip and skip(a, z):
                continue
            M = S.wframe(cx, cy, r, a, z)
            S.lbox(G, m or P["dark"], M, (0, 0, -0.02), (w, h, 0.08))
            S.lbox(G, P["band"], M, (0, -h / 2 - 0.04, 0.03), (w + 0.12, 0.06, 0.1))
