"""Kukla atölyesi (Suna = kukla ustaları, batı mahallesi): kubbeli tambur atölye, geniş çift kanatlı kemerli kapı,
kapı önünde ayaklı sehpaya oturtulmuş iki ahşap kukla iskeleti (eklem topuzlu gövde, kafa, kol / bacak), iki direk +
kirişten iplerle asılı kukla uzuvları (kol, bacak, el; rüzgârda sallanır), tezgâh üstünde aletler.
Kaynak: refs/suna (kerpiç dil), plan §3.3 (kapı önünde ahşap kukla iskeletleri, asılı uzuvlar). Kanonda atölyenin yakın
görseli yok; kukla iskeleti Kankurō kuklalarının eklem topuzlu ahşap gövde dili (Karasu) üstünden, renksiz ahşap.
Orijin = kapı eşiği önü (zemin); kapı −Y'ye bakar.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_puppet_workshop"
root, G = S.setup(NAME)
M = S.mats("ochre")
W, B = M["wall"], M["band"]
m_pw = S.tmat("M_wood_puppet", "M_wood_light", (0.66, 0.50, 0.33))
m_pj = K.mat("M_wood_joint", (0.36, 0.24, 0.15), rough=0.7)
m_string = K.mat("M_string", (0.90, 0.88, 0.80))
D = math.radians

r, h = 4.0, 3.6
cx, cy = 0.0, r + 3.2
S.drum(G, W, cx, cy, r, 0, 1.4)
S.drum(G, W, cx, cy, r, 2.2, h)
S.cushion(G, B, cx, cy, r, 0.18, h=0.36, out=0.14)
S.cushion(G, B, cx, cy, r, h, h=0.5, out=0.35)
zt = S.dome(G, W, cx, cy, r - 0.1, h, 2.6, top_r=0.45)
S.vent(G, M, cx, cy, zt, r=0.38, h=0.6)
S.window_band(G, M, cx, cy, r, 1.4, 2.2, [D(a) for a in (-30, 0, 30, 150, 180, 210)], 0.1)
S.arch_door(G, M, S.wframe(cx, cy, r, D(-90), 0), w=1.8, h=2.6, depth=0.45, t=0.38)
G.box(M["dark"], (cx, cy - r - 0.02, 1.3), (0.03, 0.04, 2.4))   # çift kanat arası derz

# tezgâh (kapının sağında) + aletler
G.box(M["wood"], (2.4, 1.6, 0.85), (1.8, 0.8, 0.08), col=True)
for sx in (-0.8, 0.8):
    for sy in (-0.33, 0.33):
        G.box(M["wood"], (2.4 + sx, 1.6 + sy, 0.42), (0.08, 0.08, 0.84))
G.box(m_pw, (2.1, 1.6, 0.93), (0.5, 0.16, 0.08))           # yarım oyulmuş kol parçası
G.box(M["iron"], (2.8, 1.5, 0.9), (0.25, 0.04, 0.02))      # keski
G.cyl(m_pj, (2.95, 1.75, 0.92), 0.05, 0.08, segs=8)        # eklem topuzu


def seg(g, a, b, r_, m=m_pw):
    g.tube(m, [a, b], [r_, r_ * 0.85], segs=6)


def joint(g, p, r_):
    g.sphere(m_pj, p, r_, segs=8, rings=5)


def puppet(g, base, yaw):
    """Ayaklı sehpaya oturtulmuş kukla iskeleti (1,75 m)."""
    bx, by = base
    c, s = math.cos(yaw), math.sin(yaw)

    def T(x, y, z):
        return (bx + x * c - y * s, by + x * s + y * c, z)
    # sehpa: üç ayak + dikme (gövdeyi sırtından taşır)
    for k in range(3):
        a = 2 * math.pi * k / 3
        g.seg_box(M["wood"], T(0.45 * math.cos(a), 0.45 * math.sin(a) + 0.25, 0), T(0, 0.25, 0.35), 0.06, 0.06)
    g.seg_box(M["wood"], T(0, 0.25, 0.0), T(0, 0.25, 1.3), 0.07, 0.07)
    g.seg_box(M["wood"], T(0, 0.25, 1.3), T(0, 0.08, 1.3), 0.06, 0.06)
    # gövde: kalça, omurga halkaları, göğüs
    g.box(m_pw, T(0, 0, 0.98), (0.34, 0.2, 0.14), rot=(0, 0, yaw))
    for i, z in enumerate((1.1, 1.2, 1.3)):
        joint(g, T(0, 0, z), 0.05)
    g.box(m_pw, T(0, 0, 1.42), (0.42, 0.22, 0.26), rot=(0, 0, yaw))
    joint(g, T(0, 0, 1.6), 0.045)
    g.sphere(m_pw, T(0, 0, 1.74), 0.13, segs=10, rings=7)
    # kollar (biri öne kalkık)
    for sx, lift in ((-1, 0.0), (1, 0.6)):
        sh = Vector(T(0.27 * sx, 0, 1.5))
        joint(g, tuple(sh), 0.05)
        el = Vector(T(0.3 * sx, -0.22 * lift, 1.22 + 0.22 * lift))
        wr = Vector(T(0.32 * sx, -0.5 * lift, 0.96 + 0.32 * lift))
        seg(g, sh, el, 0.035); joint(g, tuple(el), 0.04); seg(g, el, wr, 0.03); joint(g, tuple(wr), 0.03)
        g.box(m_pw, tuple(wr + Vector((0, 0, -0.07))), (0.07, 0.03, 0.12), rot=(0, 0, yaw))
    # bacaklar
    for sx in (-1, 1):
        hp = Vector(T(0.12 * sx, 0, 0.9)); kn = Vector(T(0.13 * sx, -0.03, 0.5)); an = Vector(T(0.13 * sx, 0, 0.1))
        joint(g, tuple(hp), 0.05); seg(g, hp, kn, 0.045); joint(g, tuple(kn), 0.045); seg(g, kn, an, 0.04); joint(g, tuple(an), 0.035)
        g.box(m_pw, tuple(an + Vector(T(0, -0.06, 0.0)) - Vector(T(0, 0, 0)) + Vector((0, 0, -0.06))), (0.1, 0.22, 0.06), rot=(0, 0, yaw))


puppet(G, (-2.6, 1.0), D(15))
puppet(G, (-1.75, 1.35), D(-10))

# asılı uzuv rafı: iki direk + kiriş (kapının solunda, duvara yakın)
RX0, RX1, RY, RZ = -3.6, -0.9, 3.0, 2.55
for x in (RX0, RX1):
    P.pipe(root, "nb_rack_post_%d" % (x > -2), (x, RY, 0), (x, RY, RZ + 0.1), 0.06, M["wood"], segs=8, col=True)
    for sy in (-1, 1):
        P.beam(root, "nb_rack_foot_%d_%d" % (x > -2, sy), (x, RY + sy * 0.5, 0.05), (x, RY, 0.6), 0.06, 0.06, M["wood"])
P.beam(root, "nb_rack_beam", (RX0 - 0.15, RY, RZ + 0.06), (RX1 + 0.15, RY, RZ + 0.06), 0.1, 0.12, M["wood"])
G.flush()

an = S.Anim(root, NAME)
kinds = ["arm", "leg", "hand", "arm", "leg"]
for i, kind in enumerate(kinds):
    x = RX0 + 0.35 + i * (RX1 - RX0 - 0.7) / (len(kinds) - 1)
    top = Vector((x, RY, RZ))
    Gl = BK.Geo(P.empty(root, "limb%d_g" % i))
    L1 = {"arm": 0.65, "leg": 0.85, "hand": 0.3}[kind]
    p0 = top - Vector((0, 0, 0.35))
    Gl.tube(m_string, [top, p0], 0.006, segs=4)                 # askı ipi
    if kind == "hand":
        joint(Gl, tuple(p0 - Vector((0, 0, 0.03))), 0.03)
        Gl.box(m_pw, tuple(p0 - Vector((0, 0, 0.12))), (0.09, 0.03, 0.14))
        for f in range(4):
            Gl.box(m_pw, tuple(p0 - Vector((-0.033 + f * 0.022, 0, 0.24))), (0.015, 0.02, 0.1))
    else:
        mid = p0 - Vector((0, 0, L1 / 2)); end = p0 - Vector((0, 0, L1))
        rr = 0.045 if kind == "leg" else 0.035
        joint(Gl, tuple(p0), rr * 1.1); seg(Gl, p0, mid, rr); joint(Gl, tuple(mid), rr); seg(Gl, mid, end, rr * 0.9)
        if kind == "leg":
            Gl.box(m_pw, tuple(end + Vector((0, -0.06, -0.04))), (0.1, 0.22, 0.06))
        else:
            Gl.box(m_pw, tuple(end + Vector((0, 0, -0.07))), (0.07, 0.03, 0.12))
    objs = Gl.flush()
    an.rigid("limb%d" % i, tuple(top), objs, amp=(9.0 + 3 * (i % 2), 4.0), cyc=(2, 1), phase=i * 1.2)
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(-20, 10), zoom=0.5, aim=(-2.2, 2.0, 1.4))
