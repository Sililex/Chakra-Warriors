"""GECE 2026-12-16 Sunagakure eksik yapıları. Kullanım: blender -b --python vx_suna.py -- <asset>
Kaynak: refs/suna/Sunagakure.jpg (kubbe + tambur ev denizi), refs/suna/Kazekage_Residence.jpg (silme bantlı tamburlar,
yuvarlak delik pencere, kubbe tepesi topuz/baca), refs/suna/wall/* (düz teraslı kalkık kenarlı damlar, yarık pencere bandı),
refs/suna/extra/Yukata_and_Matsuri... (kemerli kapı, kumaş tente, gölgeli avlu). Mimari dil _suna_kit (tambur + yastık silme +
yumuşak kubbe + helezon dış merdiven). Kapı -Y; orijin = ana giriş önü zemin.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vx_kit as V
import _vx_dress as Dr
import _suna_kit as S
from mathutils import Vector

D = math.radians
VIL = "suna"


def corner_box(G, P, x0, x1, y0, y1, z0, z1, rc=0.7, m=None):
    """Kerpiç kutu köşesi yuvarlak: düz duvarların köşesine çeyrek tambur."""
    m = m or P["wall"]
    for (cx, cy, a0) in ((x1 - rc, y1 - rc, 0), (x0 + rc, y1 - rc, 90), (x0 + rc, y0 + rc, 180), (x1 - rc, y0 + rc, 270)):
        G.lathe(m, cx, cy, [(0, z0), (rc, z0), (rc, z1), (0, z1)], 8, D(a0), D(a0 + 90), col=True)


def adobe_box(G, P, x0, x1, y0, y1, z0, z1, open_=None, rc=0.6, t=0.4, cushion_z=(), parapet_h=0.9, roof=True, gaps=()):
    """Suna kutu ev / dükkân: köşeleri yuvarlak kalın kerpiç duvar, kat silmeleri (yastık), düz dam + kalkık kenar."""
    # düz duvarlar köşeler kadar içerde başlar → açıklıklar shell ile, köşe çeyrek tambur
    V.shell(G, P, x0 + rc, x1 - rc, y0, y1, z0, z1, t=t, open_={k: v for k, v in (open_ or {}).items() if k in ('-Y', '+Y')},
            faces=('-Y', '+Y'))
    sideP = {k: v for k, v in (open_ or {}).items() if k in ('-X', '+X')}
    for face, xx in (('-X', x0), ('+X', x1)):
        M = V.fr(face, xx, (y0 + y1) / 2, z0)
        hw = (y1 - y0) / 2 - rc
        V.wall_holes(G, P["wall"], M, -hw, hw, 0, z1 - z0, t, [(o[0], o[1], o[2], o[3]) for o in sideP.get(face, [])])
        for o in sideP.get(face, []):
            if o[4].startswith("win"):
                V.win_fill(G, P, M, o[0], o[1], o[2], o[3], t, shutters=o[4] == "win_s")
            else:
                V.door_fill(G, P, M, o[0], o[1], o[2], o[3], t)
    corner_box(G, P, x0, x1, y0, y1, z0, z1, rc)
    # yastık silmeler (yuvarlak köşeli halka)
    for z in cushion_z:
        pts = V.rrect(x1 - x0 + 0.24, y1 - y0 + 0.24, rc + 0.12, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2)
        G.prism(P["band"], pts, z - 0.14, z + 0.14)
    if roof:
        pts = V.rrect(x1 - x0, y1 - y0, rc, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2)
        G.prism(P["band"], pts, z1 - 0.3, z1, col=True)
        if parapet_h > 0:
            outer = V.rrect(x1 - x0 + 0.1, y1 - y0 + 0.1, rc + 0.05, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, seg=0.8)
            gi = []
            for (gx, gy, gr) in gaps:
                gi += gap_idx(outer, gx, gy, gr)
            ring(G, P["wall"], outer, 0.25, z1, z1 + parapet_h, gi)
            pts2 = V.rrect(x1 - x0 + 0.22, y1 - y0 + 0.22, rc + 0.11, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2)
            G.prism(P["band"], pts2, z1 - 0.05, z1 + 0.18)


ring = V.ring
gap_idx = V.gap_idx


def side_stair(G, root, P, x, y0, z_top, width=1.1, tag="st", dirv=(0, 1, 0), wall_side=1):
    """Duvara yaslı dış merdiven (dolu kerpiç gövde, dış yanda alçak duvar korkuluk)."""
    top, R, n = V.stair(G, root, P, (x, y0, 0.0), dirv, width, z_top, tag=tag, rails=(False, False))
    d = Vector(dirv).normalized(); side = Vector((-d.y, d.x, 0))
    p0 = Vector((x, y0, 0.0)) + side * (-wall_side * (width / 2 + 0.11))
    p1 = Vector((top.x, top.y, 0)) + side * (-wall_side * (width / 2 + 0.11))
    # eğimli korkuluk duvarı
    bm = G._bm(P["wall"], True)
    L_ = (p1 - p0).length
    hs = [(0.0, R + 1.0), (L_, z_top + 1.0)]
    pts = [p0, p1]
    vs = []
    for s in (-0.11, 0.11):
        o = side * s
        vs.append([bm.verts.new(pts[0] + o), bm.verts.new(pts[1] + o), bm.verts.new(pts[1] + o + Vector((0, 0, z_top + 1.0))),
                   bm.verts.new(pts[0] + o + Vector((0, 0, R + 1.0)))])
    a, b = vs
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for k in range(4):
        l = (k + 1) % 4
        bm.faces.new((a[k], b[k], b[l], a[l]))
    return top


# =================================================================== OYUNCU EVİ
def player_home():
    root, G = V.begin(VIL, "suna_player_home")
    P = V.pal(VIL, "honey")
    W, B = P["wall"], P["band"]
    # ana tambur (iki katlı, teraslı) + batıda küçük tambur (yatak odası) + önde duvarlı avlu
    cx, cy, r, h = -1.0, 9.6, 4.0, 3.4
    r2, h2 = 2.8, 2.7
    S.drum(G, W, cx, cy, r, 0, h)
    S.cushion(G, B, cx, cy, r, 0.18, h=0.36, out=0.14)
    a_s = D(-62)
    a_end, R, n = S.helix_stair(G, root, P, cx, cy, r, 1.0, a_s, h, tag="stair")
    S.cushion(G, B, cx, cy, r, h - 0.5, a0=a_end + 0.1, a1=a_s - 0.1 + 2 * math.pi)
    S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(16), a_end + D(2))])
    S.drum(G, W, cx, cy, r2, h, h + 1.2)
    S.cushion(G, B, cx, cy, r2, h + 1.1, h=0.3, out=0.2)
    S.window_band(G, P, cx, cy, r2, h + 1.2, h + 2.0, [D(a) for a in (-130, -90, -50, 150, 200, 250)], 0.2)
    S.cushion(G, B, cx, cy, r2, h + 2.15, h=0.3, out=0.2)
    S.drum(G, W, cx, cy, r2, h + 2.0, h + h2)
    S.cushion(G, B, cx, cy, r2, h + h2, h=0.5, out=0.35)
    zt = S.dome(G, P["roof"], cx, cy, r2 - 0.1, h + h2, 2.0, top_r=0.4)
    S.vent(G, P, cx, cy, zt)
    S.arch_door(G, P, S.wframe(cx, cy, r, D(-90)), w=1.3, h=2.45)
    S.arch_door(G, P, S.wframe(cx, cy, r2, a_end - D(10), h), w=1.0, h=2.15)
    for a in (150, 200, 240):
        S.round_window(G, P, S.wframe(cx, cy, r + 0.02, D(a), 1.8), ri=0.34)
    # aile arması levhası kapı üstünde (yuvarlak kalkan + simge)
    Mk = S.wframe(cx, cy, r + 0.2, D(-90), 3.0)
    S.olathe(G, P["c3"], Mk, [(0, -0.05), (0.42, -0.05), (0.45, 0.04), (0, 0.06)], 16)
    V.emblem(G, P["c2"], Mk, VIL, 0, 0, 0.34, d=0.05)
    # küçük tambur (batı) + kubbe + topuz
    c2x, c2y, rr, hh = -6.6, 10.4, 2.5, 2.9
    S.drum(G, W, c2x, c2y, rr, 0, hh)
    S.cushion(G, B, c2x, c2y, rr, 0.18, h=0.36, out=0.14)
    S.cushion(G, B, c2x, c2y, rr, hh, h=0.42, out=0.3)
    zt2 = S.dome(G, P["roof"], c2x, c2y, rr - 0.05, hh, 1.6)
    S.knob(G, W, c2x, c2y, zt2 - 0.12, 0.3)
    for a in (150, 200):
        S.round_window(G, P, S.wframe(c2x, c2y, rr + 0.02, D(a), 1.7), ri=0.28)
    S.window_band(G, P, c2x, c2y, rr, 1.4, 2.0, [D(110), D(250)], 0.12, mull=True)
    # avlu duvarı (önde kemerli kapı + iki yan), kalkık yuvarlak başlık
    AW, AY, WH, T = 5.6, 6.2, 1.9, 0.4
    Mf = S.pframe((0, 0, 0), (0, -1, 0))
    S.arch_wall(G, W, Mf, -1.5, 1.5, 0.0, 3.1, 1.7, 1.75, -T, 0.0, col=True)
    for s in (-1, 1):
        V.lb(G, W, Mf, (s * (AW + 1.5) / 2, WH / 2, -T / 2), (AW - 1.5, WH, T), col=True)
        V.lb(G, B, Mf, (s * (AW + 1.5) / 2, WH + 0.06, -T / 2), (AW - 1.5 + 0.02, 0.14, T + 0.14))
        G.box(W, (s * (AW - T / 2), AY / 2, WH / 2), (T, AY, WH), col=True)
        G.box(B, (s * (AW - T / 2), AY / 2, WH + 0.06), (T + 0.14, AY, 0.14))
        G.cyl(W, (s * (AW - T / 2), 0.0 + T / 2, 1.2), 0.34, 2.4, segs=12, col=True)   # köşe babası
        S.knob(G, B, s * (AW - T / 2), T / 2, 2.4, 0.22)
    V.lb(G, B, Mf, (0, 3.15, -T / 2), (3.2, 0.16, T + 0.16))
    # arka avlu duvarı: sol köşeden ana tambura, sağ köşeden merdiven ağzına kadar
    G.box(W, ((-AW + (cx - 1.7)) / 2, AY, WH / 2), ((cx - 1.7) + AW, T, WH), col=True)
    G.box(W, ((AW + 3.4) / 2, AY, WH / 2), (AW - 3.4, T, WH), col=True)
    # kapı kanatları (açık, ahşap, avluya katlanmış)
    for s in (-1, 1):
        G.box(P["wood"], (s * 0.95, 0.55, 1.05), (0.08, 0.95, 2.0), rot=(0, 0, s * D(8)), col=True)
    # isim levhası + iki duvar feneri (kanca + chōchin)
    V.board(G, P, Mf, 1.9, 1.35, 0.32, 0.7, None, m=P["wood"])
    for s in (-1, 1):
        G.seg_box(P["iron"], (s * 1.95, -0.05, 2.45), (s * 1.95, -0.5, 2.55), 0.04, 0.04)
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.95, -0.5, 2.5), h=0.5, r=0.17, phase=s)
    # avlu zemini + oturma köşesi (gölgelik bez, alçak masa, minder) + küp + saksılar
    V.slab(G, P["pave"], -AW + T, AW - T, T, AY - T / 2, 0.0, 0.06)
    for (px, py) in ((-4.8, 1.0), (-1.8, 1.0), (-4.8, 4.4), (-1.8, 4.4)):
        G.cyl(P["wood_dk"], (px, py, 1.35), 0.07, 2.7, segs=8, col=True)
    for py in (1.0, 4.4):
        G.box(P["wood_dk"], (-3.3, py, 2.66), (3.2, 0.1, 0.1))
    V.cloth_awning("shade", -4.8, -1.8, 1.0, 4.4, 2.68, 0.35, [P["c1"]], phase=0.4)
    G.box(P["wood"], (-3.3, 2.7, 0.35), (1.2, 0.8, 0.08), col=True)
    for s in (-1, 1):
        G.box(P["wood_dk"], (-3.3 + s * 0.5, 2.7, 0.16), (0.08, 0.7, 0.3))
        G.box(P["c3"], (-3.3 + s * 1.05, 2.7, 0.12), (0.6, 0.7, 0.16), col=True)
    G.lathe(B, 3.8, 1.2, [(0, 0.06), (0.3, 0.06), (0.48, 0.5), (0.3, 0.95), (0.34, 1.02), (0, 1.02)], 14, col=True)
    for (px, py, k) in ((4.6, 2.6, "succ"), (4.6, 3.6, "succ"), (-5.0, 5.4, "leaf"), (2.6, 5.6, "succ")):
        V.pot(G, P, px, py, r=0.28, h=0.5, plant=k, m=P["roof2"])
    # damda: aile bayrağı (direk teras korkuluğunda), su küpü
    fx, fy = cx + (r - 0.4) * math.cos(D(160)), cy + (r - 0.4) * math.sin(D(160))
    G.cyl(P["wood_dk"], (fx, fy, h + 2.4), 0.05, 4.8, segs=8, col=True)
    V.flag("banner", (fx, fy, h + 4.7), 1.4, 0.9, [P["c3"]], phase=0.3)
    G.lathe(B, cx + 3.1 * math.cos(D(110)), cy + 3.1 * math.sin(D(110)),
            [(0, h), (0.35, h), (0.45, h + 0.45), (0.3, h + 0.8), (0, h + 0.8)], 12, col=True)
    # kapı perdesi (ana kapı önünde kısa noren)
    dx, dy = cx, cy - r - 0.45
    V.noren("door_cloth", (dx, dy, 2.55), 1.5, 0.75, [P["c3"]], axis='X', panels=2)
    G.box(P["wood_dk"], (dx, dy, 2.57), (1.7, 0.06, 0.06))

    V.finish(root, G, close=((3.0, -6.0, 2.2), (0.0, 2.0, 1.6)),
             extra_note="avlu kapısı (0,0,0); ana kapı yerel (-1.0, 0, -5.6)Godot; dam terasına helezon merdiven")


# =================================================================== EV ÇEŞİTLERİ
def house_f():
    """Üç kubbeli aile evi (plan: 'kubbe ev büyük'): avlusuz küme; orta tambur teraslı, sağda iki katlı kule, solda alçak oda."""
    root, G = V.begin(VIL, "suna_house_f")
    P = V.pal(VIL, "ochre")
    W, B = P["wall"], P["band"]
    ax, ay, ar, ah = 0.0, 4.1, 3.6, 3.2
    S.drum(G, W, ax, ay, ar, 0, ah); S.cushion(G, B, ax, ay, ar, 0.18, h=0.36, out=0.14)
    a_s = D(200)
    a_end, R, n = S.helix_stair(G, root, P, ax, ay, ar, 1.0, a_s, ah, tag="stair", sign=-1)
    S.parapet_ring(G, W, ax, ay, ar, ah, gaps=[(a_end - D(2), a_end + D(18))])
    S.cushion(G, B, ax, ay, ar, ah - 0.5, a0=a_s + 0.1, a1=a_end - 0.1 + 2 * math.pi)
    S.drum(G, W, ax, ay, 2.2, ah, ah + 1.0)
    zt = S.dome(G, P["roof"], ax, ay, 2.25, ah + 1.0, 1.7, top_r=0.35); S.vent(G, P, ax, ay, zt)
    S.arch_door(G, P, S.wframe(ax, ay, ar, D(-90)), w=1.15, h=2.3)
    S.arch_door(G, P, S.wframe(ax, ay, 2.2, a_end + D(15), ah), w=0.9, h=1.0 + 0.95, depth=0.25, t=0.2)
    for a in (-40, -140):
        S.round_window(G, P, S.wframe(ax, ay, ar + 0.02, D(a), 1.8), ri=0.3)
    bx, by, br = 5.0, 6.0, 2.6
    S.drum(G, W, bx, by, br, 0, 3.0); S.cushion(G, B, bx, by, br, 0.18, h=0.36, out=0.14)
    S.cushion(G, B, bx, by, br, 3.0, h=0.3, out=0.2)
    S.window_band(G, P, bx, by, br, 3.0, 3.8, [D(a) for a in (-120, -60, 0, 60, 120, 180)], 0.18)
    S.drum(G, W, bx, by, br, 3.8, 5.6); S.cushion(G, B, bx, by, br, 3.85, h=0.3, out=0.2)
    S.cushion(G, B, bx, by, br, 5.6, h=0.45, out=0.3)
    zt = S.dome(G, P["roof"], bx, by, br - 0.05, 5.6, 1.9); S.knob(G, W, bx, by, zt - 0.15, 0.34)
    S.arch_door(G, P, S.wframe(bx, by, br, D(-80)), w=1.0, h=2.2)
    S.round_window(G, P, S.wframe(bx, by, br + 0.02, D(-40), 1.7), ri=0.26)
    cx_, cy_, cr = -4.6, 6.2, 2.3
    S.drum(G, W, cx_, cy_, cr, 0, 2.5); S.cushion(G, B, cx_, cy_, cr, 0.18, h=0.36, out=0.14)
    S.cushion(G, B, cx_, cy_, cr, 2.5, h=0.4, out=0.28)
    zt = S.dome(G, P["roof"], cx_, cy_, cr - 0.05, 2.5, 1.3); S.knob(G, W, cx_, cy_, zt - 0.1, 0.24)
    S.window_band(G, P, cx_, cy_, cr, 1.3, 1.9, [D(a) for a in (-70, -110, 160)], 0.14)
    # bağlantı duvarları (kalın kerpiç)
    G.box(W, (2.9, 5.6, 1.3), (1.6, 1.6, 2.6), col=True)
    G.box(W, (-3.0, 5.6, 1.1), (1.6, 1.4, 2.2), col=True)
    # çamaşır ipi orta teras → kule (bezler rüzgârda)
    p0 = Vector((ax + 1.6, ay + 1.6, ah + 1.9)); p1 = Vector((bx - 1.3, by - 1.4, 4.9))
    G.cyl(P["wood_dk"], tuple(p0 - Vector((0, 0, 0.95))), 0.04, 1.9, segs=6, col=True)
    G.seg_box(P["rope"], p0, p1, 0.015, 0.015)
    for i, (t, m) in enumerate(((0.3, P["c2"]), (0.55, P["c1"]), (0.8, P["c3"]))):
        c = p0.lerp(p1, t)
        V.q("hang", "wash%d" % i, (c.x, c.y, c.z - 0.02), 0.55, 0.7, [m], axis='X', ncol=2, nb=3, amp=8.0, phase=i)
    V.pot(G, P, 1.6, 0.0, plant="succ", m=P["roof2"]); V.pot(G, P, -1.7, 0.2, plant="succ", m=P["roof2"])
    V.finish(root, G, close=((2.5, -5.0, 2.0), (0, 2.0, 1.5)), extra_note="kapı (0,0,0) orta tambur; kule kapısı yerel x=5.5")


def house_g():
    """Köşeleri yuvarlak kerpiç blok ev (iki kat, düz teraslı dam, yan dış merdiven, dam köşkü kubbeli)."""
    root, G = V.begin(VIL, "suna_house_g")
    P = V.pal(VIL, "apricot")
    x0, x1, y0, y1 = -4.5, 4.5, 0.0, 8.0
    op = {'-Y': [(-2.0, 0.0, 1.1, 2.2, "door"), (1.4, 1.1, 1.1, 1.1, "win"), (-2.0, 3.9, 0.9, 1.0, "win"), (1.4, 3.9, 1.1, 1.0, "win")],
          '+Y': [(0, 1.1, 1.2, 1.0, "win"), (0, 3.9, 1.2, 1.0, "win")],
          '-X': [(0, 1.2, 0.9, 1.0, "win_s"), (0, 3.9, 0.9, 1.0, "win_s")],
          '+X': [(-1.5, 1.2, 0.9, 1.0, "win"), (3.1, 3.0, 1.0, 2.1, "door")]}
    adobe_box(G, P, x0, x1, y0, y1, 0, 6.0, open_=op, cushion_z=(0.2, 3.0), parapet_h=0.9)
    top = side_stair(G, root, P, x1 + 0.65, -0.6, 3.0, width=1.1, tag="side", dirv=(0, 1, 0), wall_side=-1)
    G.box(P["step"], (x1 + 0.65, top.y + 0.7, 1.5), (1.1, 1.4, 3.0), col=True)   # üst sahanlık (kat kapısı önü)
    V.rail_line(G, P["wood_dk"], (x1 + 1.2, top.y, 3.0), (x1 + 1.2, top.y + 1.4, 3.0), h=1.0)
    # dam köşkü + kubbe + su küpü + kapı tentesi
    S.drum(G, P["wall"], -2.2, 5.4, 1.3, 6.0, 8.2)
    zt = S.dome(G, P["roof"], -2.2, 5.4, 1.35, 8.2, 1.0); S.knob(G, P["wall"], -2.2, 5.4, zt - 0.1, 0.22)
    S.arch_door(G, P, S.wframe(-2.2, 5.4, 1.3, D(-60), 6.0), w=0.85, h=1.95, depth=0.2, t=0.2)
    G.lathe(P["band"], 2.4, 5.2, [(0, 6.0), (0.4, 6.0), (0.5, 6.5), (0.35, 6.9), (0, 6.9)], 12, col=True)
    for s in (-1, 1):
        G.seg_box(P["wood_dk"], (-2.0 + s * 0.8, 0.0, 2.6), (-2.0 + s * 0.8, -1.1, 2.4), 0.06, 0.06)
    G.box(P["wood_dk"], (-2.0, -1.1, 2.42), (1.8, 0.06, 0.06))
    V.cloth_awning("door_tent", -2.9, -1.1, -1.1, 0.0, 2.42, 0.12, [P["c1"]], z_end=2.62)
    G.tube(P["metal"], [(x0 + 0.1, 7.4, 5.9), (x0 - 0.15, 7.4, 5.6), (x0 - 0.15, 7.4, 0.3)], 0.07, segs=8)
    V.pot(G, P, 0.0, -0.4, plant="succ", m=P["roof2"])
    V.finish(root, G, close=((1.5, -5.5, 2.2), (-1.5, 0.5, 1.6)), extra_note="kapı yerel x=-2.0 (Godot +Z yüzü); doğu yanında 1. kat kapısına dış merdiven")


def house_h():
    """Sıra ev ikilisi: ortak duvarlı iki yuvarlak köşeli gövde, farklı boy; alçak olanın damı yüksek olanın terası."""
    root, G = V.begin(VIL, "suna_house_h")
    P = V.pal(VIL, "tile")
    adobe_box(G, P, -6.0, 0.0, 0.0, 6.5, 0, 3.4, open_={'-Y': [(0.6, 0, 1.1, 2.2, "door"), (-1.6, 1.2, 0.9, 0.9, "win")]},
              cushion_z=(0.2,), parapet_h=0.95, gaps=((-6.0, 6.0, 0.8),))
    P2 = V.pal(VIL, "sand")
    adobe_box(G, P2, -0.2, 5.8, 0.6, 7.1, 0, 5.6, open_={'-Y': [(-1.2, 0, 1.1, 2.2, "door"), (1.2, 1.2, 0.9, 1.0, "win"),
                                                              (-1.2, 3.6, 0.9, 1.0, "win"), (1.2, 3.6, 0.9, 1.0, "win")],
                                                       '+X': [(0, 3.6, 1.0, 1.0, "win_s")]},
              cushion_z=(0.2, 2.9), parapet_h=1.0)
    # alçak damdan yüksek eve kapı (teras kapısı) + dış merdiven (alçak evin batı yüzü)
    M = V.fr('-X', -0.2, 3.8, 3.4)
    V.lb(G, P["wood"], M, (0, 1.05, 0.05), (0.95, 2.05, 0.08), col=True)
    V.lb(G, P["wood_dk"], M, (0, 2.16, 0.08), (1.25, 0.16, 0.16))
    top = side_stair(G, root, P, -6.65, -2.8, 3.4, width=1.0, tag="side", dirv=(0, 1, 0), wall_side=1)
    G.box(P["step"], (-6.65, top.y + 0.6, 1.7), (1.0, 1.2, 3.4), col=True)
    V.ramp_strip(root, "land", [Vector((-6.65, top.y + 0.6, 3.4)), Vector((-5.3, top.y + 0.6, 3.4))], (0, 1, 0), 1.0)
    V.parapet  # dam korkuluğunda merdiven ağzı aşağıda açılır
    # teras: gölgelik + minder + saksı; yüksek dam: küçük kubbe + baca
    for (px, py) in ((-5.2, 1.0), (-1.2, 1.0), (-5.2, 4.0), (-1.2, 4.0)):
        G.cyl(P["wood_dk"], (px, py, 3.4 + 1.2), 0.06, 2.4, segs=8, col=True)
    for py in (1.0, 4.0):
        G.box(P["wood_dk"], (-3.2, py, 5.6), (4.1, 0.08, 0.08))
    V.cloth_awning("terrace", -5.2, -1.2, 1.0, 4.0, 5.62, 0.3, [P["c2"]], phase=1.1)
    G.box(P["c1"], (-3.2, 2.5, 3.5), (1.6, 1.0, 0.16), col=True)
    S.drum(G, P2["wall"], 3.6, 4.8, 1.1, 5.6, 6.6)
    zt = S.dome(G, P2["roof"], 3.6, 4.8, 1.15, 6.6, 0.9); S.vent(G, P2, 3.6, 4.8, zt, r=0.25, h=0.4)
    V.pot(G, P, -4.4, 4.8, plant="succ", m=P["roof2"]) if False else None
    for (px, py) in ((-0.7, -0.4), (1.9, 0.2)):
        V.pot(G, P, px, py, plant="succ", m=P["roof2"])
    V.finish(root, G, close=((0.5, -6.0, 2.4), (0.0, 1.0, 1.8)), extra_note="iki kapı: yerel x=0.6 (alçak ev) ve x=-1.4 (yüksek ev); batıda dama merdiven")


# =================================================================== HİZMET YAPILARI
def eatery():
    root, G = V.begin(VIL, "suna_eatery")
    P = V.pal(VIL, "sand")
    op = {'-Y': [(-0.9, 0.95, 4.2, 1.55, "gap"), (2.9, 0, 1.0, 2.2, "door")], '+X': [(0.5, 1.2, 0.9, 1.0, "win")]}
    adobe_box(G, P, -4.2, 4.2, 0.0, 6.5, 0, 3.8, open_=op, cushion_z=(0.2,), parapet_h=0.8)
    M = V.fr('-Y', 0, 0, 0)
    Dr.counter(G, P, Dr.Tf(-0.9, -0.3, 0.0), w=4.2, d=0.6, h=1.0, stools=5)
    V.lb(G, P["dark"], M, (-0.9, 1.7, -0.35), (4.2, 1.6, 0.05))   # iç karanlık (mutfak)
    for k in range(3):   # iç tezgâh: kazan + buhar bacası
        G.lathe(P["iron"], -2.5 + k * 1.6, 1.0, [(0, 1.0), (0.3, 1.0), (0.32, 1.4), (0, 1.4)], 12)
    V.noren("noren", (-0.9, -0.08, 2.48), 4.2, 0.6, [P["c3"]], axis='X', panels=5)
    G.box(P["wood_dk"], (-0.9, -0.08, 2.5), (4.4, 0.06, 0.06))
    for x in (-4.0, 2.2):
        G.cyl(P["wood_dk"], (x, -2.4, 1.45), 0.07, 2.9, segs=8, col=True)
    G.box(P["wood_dk"], (-0.9, -2.4, 2.88), (6.3, 0.08, 0.08))
    V.cloth_awning("awn", -4.0, 2.2, -2.4, 0.0, 2.88, 0.2, [P["c2"]], z_end=3.2, phase=0.6)
    Dr.menu_board(G, P, Dr.Tf(-0.9, -0.05, 0.0), w=2.4, h=0.7, z=3.3, key="shoku")
    S.drum(G, P["wall"], 2.6, 4.8, 0.55, 3.8, 5.4); S.vent(G, P, 2.6, 4.8, 5.4, r=0.4, h=0.5)
    for (px, py) in ((3.9, -0.5),):
        V.barrel(G, P, px, py)
    V.lantern(root, P, "lamp", (2.9, -0.6, 2.75), phase=0.5)
    G.seg_box(P["iron"], (2.9, 0.0, 2.8), (2.9, -0.6, 2.8), 0.04, 0.04)
    V.finish(root, G, close=((1.5, -5.5, 1.8), (-1.0, 0.0, 1.4)), door=(2.9, 0, 0), extra_note="tezgâh önde (yerel x -3..1.2); kapı x=2.9")


def weapon_shop():
    root, G = V.begin(VIL, "suna_weapon_shop")
    P = V.pal(VIL, "ochre")
    cx, cy, r = 0.0, 6.2, 3.6
    S.drum(G, P["wall"], cx, cy, r, 0, 4.0); S.cushion(G, P["band"], cx, cy, r, 0.18, h=0.36, out=0.14)
    S.cushion(G, P["band"], cx, cy, r, 4.0, h=0.45, out=0.32)
    zt = S.dome(G, P["roof"], cx, cy, r - 0.05, 4.0, 2.2, top_r=0.4); S.vent(G, P, cx, cy, zt)
    S.window_band(G, P, cx, cy, r, 2.4, 3.2, [D(a) for a in (-20, 30, 150, 200, 250, 300)], 0.16)
    op = {'-Y': [(0, 0, 1.4, 2.4, "door_m")], '-X': [(0, 1.1, 1.0, 1.0, "win_b")], '+X': [(0, 1.1, 1.0, 1.0, "win_b")]}
    adobe_box(G, P, -2.6, 2.6, 0.0, 3.4, 0, 3.2, open_=op, cushion_z=(0.2,), parapet_h=0.6)
    Mf = V.fr('-Y', 0, 0, 0)
    V.board(G, P, Mf, 0, 2.95, 2.0, 0.45, "buki")
    for s in (-1, 1):
        Dr.weapon_rack(G, P, Dr.Tf(s * 3.3, -1.3, s * 0.25), w=1.6, n=5)
    G.seg_box(P["iron"], (2.7, -0.05, 2.9), (2.7, -0.9, 2.9), 0.05, 0.05)
    V.swing_sign(root, P, "sign", (2.7, -0.85, 2.88), 0.7, 0.5, "buki", axis='X')
    for k in range(3):   # kalkanlar duvarda
        Mk = S.wframe(cx, cy, r + 0.02, D(-38 - k * 12), 1.7)
        S.olathe(G, P["metal"], Mk, [(0, 0), (0.32, 0), (0.3, 0.06), (0, 0.1)], 12)
    V.finish(root, G, close=((-2.5, -5.0, 1.8), (0.0, 0.0, 1.5)))


def tailor():
    root, G = V.begin(VIL, "suna_tailor")
    P = V.pal(VIL, "apricot")
    op = {'-Y': [(-1.6, 0, 1.2, 2.3, "door"), (1.6, 0.9, 1.8, 1.4, "win"), (-1.6, 3.6, 1.0, 1.2, "door"), (1.6, 3.8, 1.0, 1.0, "win")],
          '+X': [(0, 1.2, 1.0, 1.0, "win"), (0, 3.8, 1.0, 1.0, "win")]}
    adobe_box(G, P, -3.8, 3.8, 0.0, 6.4, 0, 6.2, open_=op, cushion_z=(0.2, 3.25), parapet_h=0.8)
    # ön balkon (kumaş asılı korkuluk)
    G.box(P["band"], (0, -0.7, 3.3), (7.0, 1.4, 0.2), col=True)
    for x in (-3.2, 0.0, 3.2):
        G.seg_box(P["wood_dk"], (x, -0.02, 2.4), (x, -1.2, 3.2), 0.12, 0.12)
    V.rail_line(G, P["wood_dk"], (-3.4, -1.35, 3.4), (3.4, -1.35, 3.4), h=1.0, post=1.15, r=0.04)
    for i, (x, m) in enumerate(((-2.6, P["c1"]), (-1.0, P["c3"]), (0.6, P["c2"]), (2.2, P["c1"]))):
        V.q("hang", "fabric%d" % i, (x, -1.42, 4.38), 0.9, 2.1, [m], axis='X', ncol=2, nb=4, amp=7.0, phase=i * 0.8)
    Dr.bolts_rack(G, P, Dr.Tf(2.0, -1.8, 0.0))
    Dr.mannequin(G, P, Dr.Tf(-3.0, -1.1, 0.0), m=P["c3"])
    Dr.mannequin(G, P, Dr.Tf(-0.4, -1.3, 0.3), m=P["c1"])
    G.seg_box(P["iron"], (-3.0, -0.05, 2.8), (-3.0, -0.8, 2.8), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (-3.0, -0.75, 2.78), 0.6, 0.55, "fuku", axis='X')
    V.finish(root, G, close=((1.5, -6.0, 2.2), (-1.0, 0.0, 2.0)), door=(-1.6, 0, 0))


def pharmacy():
    root, G = V.begin(VIL, "suna_pharmacy")
    P = V.pal(VIL, "sand")
    cx, cy, r = 0.0, 3.6, 3.2
    S.drum(G, P["wall"], cx, cy, r, 0, 3.4); S.cushion(G, P["band"], cx, cy, r, 0.18, h=0.36, out=0.14)
    S.cushion(G, P["band"], cx, cy, r, 3.4, h=0.45, out=0.3)
    zt = S.dome(G, P["roof"], cx, cy, r - 0.05, 3.4, 1.8, top_r=0.35); S.vent(G, P, cx, cy, zt)
    S.arch_door(G, P, S.wframe(cx, cy, r, D(-90)), w=1.15, h=2.3)
    for a in (-30, -150, 150, 30):
        S.round_window(G, P, S.wframe(cx, cy, r + 0.02, D(a), 1.7), ri=0.3)
    # yeşil levha + iki raf tentesi
    Mk = S.wframe(cx, cy, r + 0.15, D(-90), 2.95)
    V.board(G, P, Mk, 0, 0.0, 1.4, 0.42, "kusuri", m=P["c3"])
    for s in (-1, 1):
        x = s * 2.6
        Dr.jar_shelf(G, P, Dr.Tf(x, 0.4, -s * 0.5), w=1.4, h=1.8)
    Dr.herb_rack(G, P, Dr.Tf(3.6, 4.6, D(90)), w=2.2, z=2.0)
    for (px, py) in ((-1.0, -0.6), (1.0, -0.6)):
        V.pot(G, P, px, py, plant="leaf", m=P["roof2"])
    V.finish(root, G, close=((2.2, -4.0, 1.8), (0.0, 0.5, 1.6)))


def inn():
    root, G = V.begin(VIL, "suna_inn")
    P = V.pal(VIL, "honey")
    x0, x1, y0, y1 = -6.5, 6.5, 2.0, 11.0
    wins = []
    for z in (1.1, 4.0, 6.9):
        for u in (-4.5, -2.2, 2.2, 4.5):
            wins.append((u, z, 1.0, 1.1, "win_s" if z > 2 else "win"))
    op = {'-Y': wins + [(0, 0, 1.6, 2.5, "door")], '+X': [(u, z, 1.0, 1.0, "win") for u in (-2, 2) for z in (4.0, 6.9)],
          '-X': [(u, z, 1.0, 1.0, "win") for u in (-2, 2) for z in (4.0, 6.9)]}
    adobe_box(G, P, x0, x1, y0, y1, 0, 8.8, open_=op, cushion_z=(0.2, 3.1, 6.0), parapet_h=1.0)
    # ön revak: üç kemer, üstü teras
    M = V.fr('-Y', 0, 0, 0)
    for u in (-3.0, 0.0, 3.0):
        S.arch_wall(G, P["wall"], M, u - 1.5, u + 1.5, 0.0, 3.1, 2.1, 1.7, -0.5, 0.0, col=True)
    G.box(P["band"], (0, 1.0, 3.2), (9.4, 2.2, 0.3), col=True)
    for s in (-1, 1):
        G.box(P["wall"], (s * 4.6, 1.0, 1.55), (0.4, 2.0, 3.1), col=True)
    V.parapet(G, P["wall"], -4.7, 4.7, -0.1, 2.0, 3.35, h=0.9, t=0.2, gaps=[('+Y', 0, 9.4)])
    G.box(P["pave"], (0, 1.0, 0.03), (9.0, 2.0, 0.06), col=True)
    for u in (-3.0, 0.0, 3.0):
        V.lantern(root, P, "lamp%d" % int(u + 3), (u, -0.25, 2.95), h=0.55, r=0.19, phase=u)
    Mv = V.fr('-Y', 5.4, 2.0, 3.3)
    V.board(G, P, Mv, 0, 1.6, 0.8, 2.6, "yado", vertical=True)
    S.drum(G, P["wall"], -3.5, 8.0, 1.5, 8.8, 10.0)
    zt = S.dome(G, P["roof"], -3.5, 8.0, 1.55, 10.0, 1.2); S.knob(G, P["wall"], -3.5, 8.0, zt - 0.1, 0.25)
    V.flag("flag", (4.5, 9.0, 12.8), 1.3, 0.8, [P["c3"]])
    G.cyl(P["wood_dk"], (4.5, 9.0, 10.8), 0.06, 4.0, segs=8, col=True)
    V.finish(root, G, close=((3.5, -6.0, 2.4), (0.0, 1.0, 2.0)), extra_note="revak kemeri ortada; kapı (0,0,+2.0 içeride) Godot z=-2")


def gamble():
    root, G = V.begin(VIL, "suna_gamble")
    P = V.pal(VIL, "tile")
    op = {'-Y': [(0, 0, 1.6, 2.4, "door"), (-2.8, 1.4, 0.8, 0.8, "win_b"), (2.8, 1.4, 0.8, 0.8, "win_b")]}
    adobe_box(G, P, -4.5, 4.5, 0.0, 7.5, 0, 4.2, open_=op, cushion_z=(0.2, 3.7), parapet_h=0.6)
    S.drum(G, P["wall"], 0, 4.0, 2.8, 4.2, 5.0)
    S.cushion(G, P["band"], 0, 4.0, 2.8, 5.0, h=0.35, out=0.25)
    zt = S.dome(G, P["roof"], 0, 4.0, 2.75, 5.0, 1.5, top_r=0.3); S.knob(G, P["gold"], 0, 4.0, zt - 0.05, 0.3)
    V.noren("noren", (0, -0.08, 2.45), 1.7, 1.2, [P["red"]], axis='X', panels=3)
    Dr.dice_sign(G, P, Dr.Tf(0, -0.3, 0.0), z=3.25)
    # fener dizisi: iki direk arası ip, 5 kırmızı fener
    for s in (-1, 1):
        G.cyl(P["wood_dk"], (s * 4.2, -1.6, 1.6), 0.07, 3.2, segs=8, col=True)
    V.A.sag_rope(root, "rope", (-4.2, -1.6, 3.15), (4.2, -1.6, 3.15), 0.35, 0.015, P["rope"])
    for k in range(5):
        t = (k + 1) / 6
        x = -4.2 + 8.4 * t; z = 3.15 - 0.35 * 4 * t * (1 - t)
        V.lantern(root, P, "lamp%d" % k, (x, -1.6, z - 0.02), h=0.45, r=0.16, phase=k * 0.9,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
    V.board(G, P, V.fr('-Y', 0, 0, 0), 0, 3.95, 2.2, 0.5, "chohan", m=P["wood_dk"])
    V.finish(root, G, close=((2.0, -5.5, 2.0), (0, 0, 2.0)))


def mission_office():
    root, G = V.begin(VIL, "suna_mission_office")
    P = V.pal(VIL, "sand")
    op = {'-Y': [(0, 0.3, 2.0, 2.6, "door"), (-3.2, 1.4, 1.2, 1.2, "win"), (3.2, 1.4, 1.2, 1.2, "win")],
          '-X': [(0, 1.4, 1.2, 1.2, "win")], '+X': [(0, 1.4, 1.2, 1.2, "win")]}
    adobe_box(G, P, -5.0, 5.0, 0.0, 8.0, 0, 4.6, open_=op, cushion_z=(0.2, 4.0), parapet_h=0.9)
    G.box(P["step"], (0, -0.6, 0.15), (3.6, 1.2, 0.3), col=True)
    V.ramp_strip(root, "entry", [Vector((0, -1.5, 0)), Vector((0, -0.6, 0.3)), Vector((0, 0.2, 0.3))], (1, 0, 0), 3.4)
    S.drum(G, P["wall"], 0, 4.5, 2.2, 4.6, 8.0)
    S.cushion(G, P["band"], 0, 4.5, 2.2, 6.2, h=0.3, out=0.2)
    S.window_band(G, P, 0, 4.5, 2.2, 6.4, 7.2, [D(a) for a in (-90, -30, 30, 90, 150, 210)], 0.2)
    S.cushion(G, P["band"], 0, 4.5, 2.2, 8.0, h=0.45, out=0.3)
    zt = S.dome(G, P["roof"], 0, 4.5, 2.15, 8.0, 1.5); S.knob(G, P["wall"], 0, 4.5, zt - 0.1, 0.25)
    G.cyl(P["wood_dk"], (0, 4.5, zt + 1.6), 0.05, 3.0, segs=8, col=True)
    V.flag("flag", (0, 4.5, zt + 3.0), 1.4, 0.85, [P["c2"]])
    Dr.notice_board(G, P, Dr.Tf(-3.4, -1.8, 0.15), w=2.4)
    Dr.notice_board(G, P, Dr.Tf(3.4, -1.8, -0.15), w=2.4)
    Mf = V.fr('-Y', 0, 0, 0)
    V.board(G, P, Mf, 0, 3.4, 1.4, 0.55, "nin")
    Mk = S.wframe(0, 4.5, 2.32, D(-90), 5.3)
    S.olathe(G, P["c1"], Mk, [(0, -0.05), (0.55, -0.05), (0.58, 0.04), (0, 0.06)], 16)
    V.emblem(G, P["c2"], Mk, VIL, 0, 0, 0.45, d=0.05)
    V.finish(root, G, close=((2.5, -6.5, 2.2), (0, 0, 2.2)))


def library():
    root, G = V.begin(VIL, "suna_library")
    P = V.pal(VIL, "ochre")
    cx, cy, r = 0.0, 7.4, 5.2
    S.drum(G, P["wall"], cx, cy, r, 0, 6.2); S.cushion(G, P["band"], cx, cy, r, 0.18, h=0.36, out=0.14)
    for z in (2.8, 6.2):
        S.cushion(G, P["band"], cx, cy, r, z, h=0.4, out=0.3)
    S.window_band(G, P, cx, cy, r, 3.3, 5.6, [D(a) for a in range(-150, 210, 30)], 0.07)
    S.drum(G, P["wall"], cx, cy, 3.8, 6.2, 7.4)
    zt = S.dome(G, P["roof"], cx, cy, 3.85, 7.4, 3.0, top_r=0.5); S.vent(G, P, cx, cy, zt, r=0.45, h=0.6)
    # revak (kemerli giriş) + içinde görünen parşömen rafları
    M = V.fr('-Y', 0, 0, 0)
    S.arch_wall(G, P["wall"], M, -2.6, 2.6, 0.0, 4.2, 2.4, 2.1, -2.4, 0.0, col=False)
    for s in (-1, 1):
        G.box(P["wall"], (s * 2.4, 1.2, 2.1), (0.4, 2.4, 4.2), col=True)
    G.box(P["band"], (0, 1.2, 4.3), (5.6, 2.8, 0.3), col=True)
    G.box(P["pave"], (0, 1.2, 0.03), (4.4, 2.4, 0.06), col=True)
    V.lb(G, P["wood"], V.fr('-Y', 0, 2.25, 0), (0, 1.3, -0.04), (1.8, 2.6, 0.08), col=True)
    for s in (-1, 1):
        Dr.scroll_rack(G, P, Dr.Tf(s * 1.6, 1.7, s * D(70)), w=1.4, h=2.2, rows=5, cols=4)
    V.board(G, P, M, 0, 3.75, 1.2, 0.45, "hon")
    V.finish(root, G, close=((1.8, -4.5, 1.8), (0, 1.5, 1.6)), door=(0, 0, 2.3), extra_note="revak 0..2.4 derin, iç kapı Godot z=-2.3")


def police():
    root, G = V.begin(VIL, "suna_police")
    P = V.pal(VIL, "apricot")
    op = {'-Y': [(-1.0, 0, 1.3, 2.4, "door_m"), (1.8, 1.3, 1.0, 1.0, "win_b")], '-X': [(0, 1.3, 1.0, 1.0, "win_b")]}
    adobe_box(G, P, -4.0, 4.0, 0.0, 7.0, 0, 4.0, open_=op, cushion_z=(0.2,), parapet_h=1.0)
    tx, ty, tr = 3.6, 6.2, 1.9
    S.drum(G, P["wall"], tx, ty, tr, 0, 8.6)
    for z in (4.0, 8.6):
        S.cushion(G, P["band"], tx, ty, tr, z, h=0.4, out=0.25)
    S.window_band(G, P, tx, ty, tr, 6.6, 7.6, [D(a) for a in (-90, 0, 90, 180)], 0.18)
    # nöbet terası (mazgallı korkuluk) + gölgelik
    S.parapet_ring(G, P["wall"], tx, ty, tr, 8.6, h=1.0)
    for k in range(6):
        a = k * math.pi / 3
        G.box(P["wall"], (tx + tr * math.cos(a), ty + tr * math.sin(a), 9.75), (0.4, 0.4, 0.35), rot=(0, 0, a), col=True)
    S.arch_door(G, P, S.wframe(tx, ty, tr, D(200), 4.0), w=0.9, h=2.0, depth=0.25, t=0.22)
    Mf = V.fr('-Y', 0, 0, 0)
    V.board(G, P, V.fr('-Y', -2.6, 0, 0), 0, 1.6, 0.55, 1.8, "ban", vertical=True)
    Dr.notice_board(G, P, Dr.Tf(-2.6, -1.6, 0.0), w=1.6, h=1.0)
    G.box(P["wood"], (1.6, -1.0, 0.45), (1.8, 0.45, 0.07), col=True)
    for s in (-1, 1):
        G.box(P["wood_dk"], (1.6 + s * 0.75, -1.0, 0.21), (0.08, 0.4, 0.42))
    V.lantern(root, P, "lamp", (-1.0, -0.6, 2.95), phase=0.2)
    G.seg_box(P["iron"], (-1.0, 0.0, 3.0), (-1.0, -0.6, 3.0), 0.04, 0.04)
    V.finish(root, G, close=((2.0, -5.5, 2.0), (-1.0, 0, 1.6)), door=(-1.0, 0, 0), extra_note="dam terasından kuleye kapı (iç)")


def training_ground():
    root, G = V.begin(VIL, "suna_training_ground")
    P = V.pal(VIL, "sand")
    W_, D_ = 26.0, 20.0
    outer = V.rrect(W_, D_, 4.0, n=6, cx=0, cy=D_ / 2, seg=1.0)
    inner = V.offset_in(outer, 0.45)
    gp = gap_idx(outer, 0.0, 0.0, 2.2)
    ring(G, P["wall"], outer, inner, 0.0, 1.4, gp)
    ring(G, P["band"], V.offset_in(outer, -0.1), V.offset_in(outer, 0.55), 1.4, 1.58, gp, col=False)
    G.prism(V.K.mat("M_sand_floor_suna", (0.95, 0.85, 0.66)), inner, 0.0, 0.05, col=True)
    for s in (-1, 1):
        G.cyl(P["wall"], (s * 2.4, 0.3, 1.4), 0.45, 2.8, segs=12, col=True)
        S.knob(G, P["band"], s * 2.4, 0.3, 2.8, 0.3)
    for k in range(3):
        Dr.target_round(G, P, Dr.Tf(-8 + k * 3.2, 17.5, 0.0))
    for k in range(3):
        Dr.dummy(G, P, Dr.Tf(6 + k * 2.4, 12.0 + (k % 2) * 1.5, 0.0))
    for k in range(5):   # kum torbası / tırmanma direkleri
        G.cyl(P["wood"], (-9.0 + k * 1.1, 7.0, 0.6 + k * 0.35), 0.18, 1.2 + k * 0.7, segs=10, col=True)
    Dr.weapon_rack(G, P, Dr.Tf(10.5, 4.0, D(-90)), w=1.6)
    for k in range(2):
        V.bench(G, P, -6.0 + k * 3.0, 2.2, rot=0.0)
    G.cyl(P["wood_dk"], (11.0, 17.0, 3.0), 0.07, 6.0, segs=8, col=True)
    V.flag("flag", (11.0, 17.0, 5.9), 1.4, 0.85, [P["c3"]])
    V.finish(root, G, close=((-4.0, 2.0, 3.0), (-4.0, 14.0, 0.8)), extra_note="giriş boşluğu ön ortada (0,0,0); kum alan 25x19")


def cemetery():
    root, G = V.begin(VIL, "suna_cemetery")
    P = V.pal(VIL, "ochre")
    W_, D_ = 18.0, 14.0
    V.parapet(G, P["wall"], -W_ / 2, W_ / 2, 0.0, D_, 0.0, h=1.1, t=0.4, gaps=[('-Y', 0, 2.4)], cap=P["band"])
    for s in (-1, 1):
        G.cyl(P["wall"], (s * 1.6, 0.2, 1.1), 0.35, 2.2, segs=12, col=True)
        S.knob(G, P["band"], s * 1.6, 0.2, 2.2, 0.24)
    for row in range(3):
        for k in range(6):
            if row == 0 and k in (2, 3):
                continue
            x = -6.5 + k * 2.6; y = 4.0 + row * 3.0
            Dr.grave(G, P, Dr.Tf(x, y, 0.0), style="stele", m=P["stone"])
    # anıt taşı (köy simgeli) + gölgelik
    G.box(P["band"], (0, 12.0, 0.25), (3.0, 1.4, 0.5), col=True)
    G.box(P["stone"], (0, 12.0, 1.7), (1.8, 0.6, 2.4), col=True)
    G.cyl(P["stone"], (0, 12.0, 2.9), 0.9, 0.6, segs=16, axis='Y')
    V.emblem(G, P["ink"], V.fr('-Y', 0, 11.7, 0), VIL, 0, 2.1, 0.5)
    for k in range(3):
        V.pot(G, P, -0.9 + k * 0.9, 11.0, r=0.18, h=0.3, plant="succ", m=P["roof2"])
    V.finish(root, G, close=((3.0, 1.0, 2.5), (0, 9.0, 1.0)), extra_note="giriş ön ortada")


def _stall(name, kind, col, phase):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL, "sand")
    Dr.stall(G, P, Dr.Tf(0, 0.7, 0.0), kind=kind, w=2.8, d=1.6)
    V.cloth_awning("awn", -1.55, 1.55, -0.1, 1.5, 2.3, 0.15, [col(P)], z_end=2.6, phase=phase)
    for s in (-1, 1):
        G.box(P["wood_dk"], (s * 1.35, 0.7, 2.35), (0.08, 1.7, 0.08))
    V.sack(G, P, 1.9, 0.6); V.sack(G, P, 2.1, 1.2, r=0.2, m=P["c1"])
    V.finish(root, G, close=((1.5, -3.0, 1.8), (0, 0.6, 1.1)))


def stall_a():
    _stall("suna_stall_spice", "spice", lambda P: P["c1"], 0.2)


def stall_b():
    _stall("suna_stall_water", "water", lambda P: P["c3"], 1.0)


def stall_c():
    _stall("suna_stall_cloth", "cloth", lambda P: P["c2"], 2.0)


# =================================================================== GEÇİŞLER
def stair_terrace():
    """Kerpiç set merdiveni: 6 m kot, iki kol (sahanlık), iki yanda kalkık kerpiç korkuluk duvar; üstte 2,4 m düzlük."""
    root, G = V.begin(VIL, "suna_stair_terrace")
    P = V.pal(VIL, "ochre")
    wdt = 2.4
    top, R, n = V.stair(G, root, P, (0, 0, 0), (0, 1, 0), wdt, 6.0, tag="stair", rails=(False, False))
    Ltot = top.y
    for s in (-1, 1):
        x = s * (wdt / 2 + 0.2)
        bm = G._bm(P["wall"], True)
        prof = [(0, 0), (0, R + 0.9), (Ltot, 6.0 + 0.9), (Ltot + 2.4, 6.9), (Ltot + 2.4, 0)]
        G.xprism(P["wall"], [(y, z) for y, z in prof], x - 0.2, x + 0.2, col=True)
        G.xprism(P["band"], [(0, R + 0.9), (Ltot, 6.9), (Ltot + 2.4, 6.9), (Ltot + 2.4, 7.05), (Ltot, 7.05), (0, R + 1.05)], x - 0.26, x + 0.26)
    G.box(P["step"], (0, Ltot + 1.2, 3.0), (wdt, 2.4, 6.0), col=True)   # üst düzlük
    V.lantern(root, P, "lamp", (wdt / 2 + 0.2, Ltot + 1.5, 7.9), phase=0.3)
    G.cyl(P["wood_dk"], (wdt / 2 + 0.2, Ltot + 1.5, 7.4), 0.05, 1.0, segs=6)
    V.finish(root, G, close=((4.0, -3.0, 2.5), (0, 3.0, 2.0)), extra_note="dip (0,0,0) Godot +Z ucu; üst düzlük kotu 6.0, uç Godot z=-%.1f" % (Ltot + 2.4))


def terrace_wall():
    root, G = V.begin(VIL, "suna_terrace_wall")
    P = V.pal(VIL, "sand")
    Wd, H = 8.0, 5.0
    # şevli kerpiç set (ön yüz %10 eğik), üstte 2 m teras + korkuluk; yuvarlak payandalar
    G.xprism(P["wall"], [(0, 0), (0.5, H), (2.5, H), (2.5, 0)], -Wd / 2, Wd / 2, col=True)
    G.xprism(P["band"], [(0.45, H - 0.1), (0.45, H + 0.12), (2.5, H + 0.12), (2.5, H - 0.1)], -Wd / 2 - 0.05, Wd / 2 + 0.05)
    for x in (-2.7, 0.0, 2.7):
        G.lathe(P["band"], x, 0.3, [(0, 0), (0.55, 0), (0.42, H * 0.6), (0.3, H * 0.75), (0, H * 0.78)], 12, col=True)
    for x in (-1.35, 1.35):
        G.cyl(P["metal"], (x, 0.2, 0.9), 0.09, 0.5, segs=8, axis='Y')   # su akıtma deliği
    G.box(P["wall"], (0, 0.75, H + 0.62), (Wd, 0.3, 1.0), col=True)
    V.finish(root, G, close=((3.0, -5.0, 2.5), (0, 1.0, 2.5)), extra_note="modül 8 m (x), set ön yüzü y=0, üst teras 0.5..2.5 (Godot z -0.5..-2.5) kot 5.0; yan yana dizilir")


def rope_bridge():
    """Tenteli ip köprü (duvar evleri arası): iki kerpiç ayak + sarkık tahta köprü 12 m + kumaş tente."""
    root, G = V.begin(VIL, "suna_rope_bridge")
    P = V.pal(VIL, "honey")
    span, Z = 12.0, 6.0
    for s, y in ((-1, 0.0), (1, span + 3.0)):
        y0 = y if s < 0 else y - 3.0
        G.box(P["wall"], (0, y0 + 1.5, Z / 2), (3.4, 3.0, Z), col=True)
        G.box(P["band"], (0, y0 + 1.5, Z + 0.08), (3.6, 3.2, 0.16))
        for sx in (-1, 1):
            G.cyl(P["wood_dk"], (sx * 1.2, y0 + (2.9 if s < 0 else 0.1), Z + 1.6), 0.09, 3.2, segs=8, col=True)
    ya, yb = 3.0, span + 0.0 + 0.0
    yb = 3.0 + span
    sag = 0.6
    pts = []
    for i in range(25):
        t = i / 24
        y = ya + (yb - ya) * t
        z = Z - sag * 4 * t * (1 - t)
        pts.append(Vector((0, y, z)))
        if i < 24:
            G.box(P["wood"], (0, y + span / 48, z - 0.04), (2.0, span / 24 - 0.05, 0.08))
    V.ramp_strip(root, "deck", [Vector((0, 0.5, Z))] + pts + [Vector((0, yb + 2.5, Z))], (1, 0, 0), 1.9)
    for sx in (-1, 1):
        for hz in (0.0, 1.0):
            V.A.sag_rope(root, "rope%d%d" % (sx + 1, int(hz)), (sx * 1.05, ya, Z + hz + 0.05), (sx * 1.05, yb, Z + hz + 0.05), sag, 0.025, P["rope"])
        for i in range(1, 12):
            t = i / 12
            y = ya + (yb - ya) * t; z = Z - sag * 4 * t * (1 - t)
            G.seg_box(P["rope"], (sx * 1.05, y, z), (sx * 1.05, y, z + 1.0), 0.02, 0.02)
    for sx in (-1, 1):
        V.A.sag_rope(root, "top%d" % (sx + 1), (sx * 1.2, ya - 0.1, Z + 3.15), (sx * 1.2, yb + 0.1, Z + 3.15), 0.4, 0.03, P["rope"])
    V.cloth_awning("tent", -1.2, 1.2, ya, yb, Z + 3.1, 0.5, [P["c1"]], phase=0.5) if False else None
    for k in range(4):
        y0 = ya + span * k / 4
        V.cloth_awning("tent%d" % k, -1.2, 1.2, y0 + 0.1, y0 + span / 4 - 0.1, Z + 3.05 - 0.4 * 4 * ((k + 0.5) / 4) * (1 - (k + 0.5) / 4), 0.18,
                       [P["c1"] if k % 2 == 0 else P["c2"]], phase=k)
    V.finish(root, G, close=((3.5, 0.5, Z + 1.5), (0, 8.0, Z)), extra_note="iki ayak üstü kot 6.0; köprü Godot z -3..-15, tüm boy 18 m")


# =================================================================== SOKAK EŞYASI
def lamp():
    root, G = V.begin(VIL, "suna_lamp")
    P = V.pal(VIL, "sand")
    G.lathe(P["wall"], 0, 0, [(0, 0), (0.42, 0), (0.42, 0.3), (0.3, 0.45), (0.26, 2.3), (0.34, 2.45), (0, 2.5)], 14, col=True)
    G.seg_box(P["iron"], (0, 0, 2.35), (0.75, 0, 2.45), 0.05, 0.05)
    V.lantern(root, P, "lamp", (0.72, 0, 2.42), h=0.5, r=0.17)
    V.finish(root, G, close=((2.0, -2.5, 2.0), (0.3, 0, 1.8)))


def signpost():
    root, G = V.begin(VIL, "suna_signpost")
    P = V.pal(VIL, "sand")
    G.lathe(P["wall"], 0, 0, [(0, 0), (0.35, 0), (0.3, 0.6), (0, 0.65)], 12, col=True)
    G.cyl(P["wood_dk"], (0, 0, 1.6), 0.07, 2.4, segs=8, col=True)
    for k, (z, a) in enumerate(((2.4, 20), (2.05, -35), (1.7, 140))):
        R = BK_rot(a)
        c = Vector((0, 0, z)) + R @ Vector((0.55, 0, 0))
        G.box(P["wood"], tuple(c), (1.0, 0.05, 0.25), rot=(0, 0, D(a)))
        G.box(P["ink"], tuple(c + R @ Vector((0, -0.03, 0))), (0.6, 0.01, 0.05), rot=(0, 0, D(a)))
    V.finish(root, G, close=((1.8, -2.0, 2.0), (0, 0, 2.0)))


def BK_rot(a):
    import big_kit as BK
    return BK.rotm((0, 0, D(a)))


def water_tank():
    """Kil su küpü kulesi: kerpiç kaide üstünde büyük küp, borular kubbe evlere iner (plan: su borusu ağı)."""
    root, G = V.begin(VIL, "suna_water_tank")
    P = V.pal(VIL, "ochre")
    G.lathe(P["wall"], 0, 0, [(0, 0), (1.3, 0), (1.1, 2.2), (1.25, 2.4), (0, 2.4)], 20, col=True)
    G.lathe(P["roof2"], 0, 0, [(0, 2.4), (0.9, 2.4), (1.35, 3.3), (1.2, 4.3), (0.55, 4.8), (0.6, 4.95), (0, 4.95)], 20, col=True)
    G.lathe(P["wood"], 0, 0, [(0, 4.95), (0.68, 4.95), (0.64, 5.05), (0, 5.08)], 14)
    for z in (3.0, 3.9):
        G.lathe(P["rope"], 0, 0, [(1.3, z - 0.04), (1.38, z - 0.04), (1.38, z + 0.04), (1.3, z + 0.04)], 20)
    G.tube(P["metal"], [(1.2, 0, 3.0), (1.7, 0, 3.0), (1.9, 0, 2.6), (1.9, 0, 0.6), (2.5, 0, 0.4), (3.6, 0, 0.4)], 0.08, segs=8)
    G.cyl(P["iron"], (1.9, 0, 1.4), 0.12, 0.16, segs=8)
    V.finish(root, G, close=((3.5, -3.5, 3.0), (0.6, 0, 2.5)))


def bench():
    root, G = V.begin(VIL, "suna_bench")
    P = V.pal(VIL, "sand")
    # yarım daire kerpiç oturak + minderler (kubbe ev dibindeki sekiler gibi)
    G.lathe(P["wall"], 0, 1.6, [(1.2, 0), (1.75, 0), (1.75, 0.45), (1.2, 0.45)], 16, D(200), D(340), col=True)
    G.lathe(P["wall"], 0, 1.6, [(1.65, 0), (1.95, 0), (1.95, 1.0), (1.65, 1.0)], 16, D(200), D(340), col=True)
    for k in range(3):
        a = D(225 + k * 45)
        G.box(P["c1"] if k != 1 else P["c3"], (1.48 * math.cos(a), 1.6 + 1.48 * math.sin(a), 0.52), (0.55, 0.5, 0.12), rot=(0, 0, a + D(90)))
    V.finish(root, G, close=((1.5, -1.5, 1.5), (0, 0.4, 0.5)))


def planter():
    root, G = V.begin(VIL, "suna_planter")
    P = V.pal(VIL, "apricot")
    G.lathe(P["wall"], 0, 0, [(0, 0), (1.0, 0), (1.05, 0.55), (0.9, 0.6), (0, 0.55)], 16, col=True)
    G.cyl(P["soil"], (0, 0, 0.56), 0.88, 0.04, segs=14)
    # hurma fidanı + sukulentler
    G.tube(P["wood"], [(0, 0, 0.55), (0.05, 0, 1.4), (0.12, 0.02, 2.2)], [0.1, 0.08, 0.06], segs=8)
    for k in range(7):
        a = k * 2 * math.pi / 7
        tip = Vector((0.12 + 1.0 * math.cos(a), 0.02 + 1.0 * math.sin(a), 1.75))
        G.seg_box(P["leaf"], (0.12, 0.02, 2.2), tuple(tip), 0.22, 0.02)
    for k in range(5):
        a = k * 1.3 + 0.4
        V.pot(G, P, 0.6 * math.cos(a), 0.6 * math.sin(a), r=0.0001, h=0.56, plant="succ", m=P["band"]) if False else \
            G.sphere(P["succ"], (0.6 * math.cos(a), 0.6 * math.sin(a), 0.7), 0.16, segs=8, rings=5, scale=(1, 1, 1.4))
    V.finish(root, G, close=((2.0, -2.0, 1.6), (0, 0, 1.0)))


ASSETS = {"player_home": player_home, "house_f": house_f, "house_g": house_g, "house_h": house_h,
          "eatery": eatery, "weapon_shop": weapon_shop, "tailor": tailor, "pharmacy": pharmacy, "inn": inn,
          "gamble": gamble, "mission_office": mission_office, "library": library, "police": police,
          "training_ground": training_ground, "cemetery": cemetery, "stall_a": stall_a, "stall_b": stall_b, "stall_c": stall_c,
          "stair_terrace": stair_terrace, "terrace_wall": terrace_wall, "rope_bridge": rope_bridge,
          "lamp": lamp, "signpost": signpost, "water_tank": water_tank, "bench": bench, "planter": planter}

if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in arg:
        ASSETS[a]()
