"""B-S4 Geçit kapısı: iki dik kaya duvar arası yarık (köyün tek girişi) + yarığın üstünde ahşap kafes köprü / nöbet yeri.
Kaynak: refs/suna/extra/Shira_s_departure.png (yarığın içi: iki yanda dimdik, dikey çatlaklı kaya duvar, aralarında düz
taban), refs/suna/Sunagakure.jpg (yukarıdan: çanağa açılan tek dar yarık). Plan §3.1 / §3.4: 25 m genişlik, üstünde
nöbetçiler. Köprü: iki kaya sırtına 3'er m oturan iki ana kiriş + yan kafes kirişler (açıklığı taşıyan + 1,1 m korkuluk
yerine geçen), ortada kulübeli nöbet sahanlığı, iki uçta rüzgâr bayrağı (+X'e dalgalanır).
Orijin = yarık tabanı ortası; geçit Y boyunca (köy +Y yönünde), duvarlar X = ±12,5'ten başlar.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P

NAME = "suna_gate_cleft"
root, G = S.setup(NAME)
RM = S.rock_mats()
m_wood = S.tmat("M_wood_suna", "M_wood", (0.42, 0.28, 0.17))
m_plank = S.tmat("M_wood_plank", "M_wood_light", (0.60, 0.45, 0.30))
m_rope = K.mat("M_rope", (0.62, 0.52, 0.36))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_cloth = K.mat("M_cloth_suna_tan", (0.80, 0.68, 0.48), rough=0.95)
m_flag = K.mat("M_cloth_suna_red", (0.66, 0.20, 0.14), rough=0.95)
m_flag2 = K.mat("M_cloth_suna_cream", (0.93, 0.88, 0.76), rough=0.95)

GAP = 25.0
LEN, H, DEPTH = 44.0, 42.0, 22.0


def inset(z):
    return 0.03 * z


cr = [(-14, 0, 42, 1.5), (-5, 6, 42, 1.1), (3, 0, 30, 1.6), (12, 10, 42, 1.2), (18, 0, 24, 0.9)]
for side, seed in ((-1, 3), (1, 11)):
    # yerel X = geçit boyu, yerel −Y = yarığa bakan yüz
    if side > 0:
        Mx = Matrix(((0, 1, 0, GAP / 2), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    else:
        Mx = Matrix(((0, -1, 0, -GAP / 2), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    hol = [(-9 * side, 2, 7, 3.0, 1.6), (8 * side, 20, 26, 3.5, 1.4)]
    S.strata(G, RM, LEN, H, DEPTH, inset, seed=seed, Mx=Mx, cracks=[(c[0] * side, c[1], c[2], c[3]) for c in cr],
             hollows=hol, periodic=False, rough=1.4)
    # taban kenarında düşmüş kaya blokları (kaynakta duvar dibinde)
    import random
    rnd = random.Random(seed)
    for k in range(5):
        y = rnd.uniform(-LEN / 2 + 3, LEN / 2 - 3)
        s = rnd.uniform(0.8, 1.8)
        c = (side * (GAP / 2 - 0.3 - s * 0.3), y, s * 0.4)
        pts = [Vector(c) + Vector((rnd.uniform(-s, s) * 0.8, rnd.uniform(-s, s), rnd.uniform(-s, s) * 0.5)) for _ in range(12)]
        pts = [Vector((p.x, p.y, max(0.0, p.z))) for p in pts]
        G.hull(RM[k % 3], pts, col=True)

# ---- köprü: sırtlara oturan ana kirişler
ZD = H + 0.45
XS = GAP / 2 + 2.5 + 3.0     # sırt kenarından 3 m içeri oturur
for y in (-1.45, 1.45):
    G.box(m_wood, (0, y, H + 0.22), (2 * XS, 0.38, 0.44), col=True)
    for sx in (-1, 1):      # kaya üstündeki oturma takozu (taş yatak)
        G.box(RM[2], (sx * (XS - 1.2), y, H + 0.05), (2.2, 0.7, 0.12), col=True)
# döşeme tahtaları
nb = int(2 * XS / 0.32)
for i in range(nb):
    x = -XS + (i + 0.5) * 2 * XS / nb
    G.box(m_plank, (x, 0, ZD + 0.04), (2 * XS / nb - 0.025, 3.3, 0.08), col=False)
G.box(m_plank, (0, 0, ZD + 0.03), (2 * XS, 3.3, 0.06), col=True)   # yürüme yüzü (tahtaların altında sürekli katı)
# yan kafes kirişler (Pratt): alt başlık = ana kiriş, üst başlık 1,6 m; dikmeler 2,5 m arayla, çaprazlar
TH = 1.6
for y in (-1.6, 1.6):
    P.beam(root, "nb_truss_top_%d" % (y > 0), (-XS + 2.0, y, ZD + TH), (XS - 2.0, y, ZD + TH), 0.18, 0.2, m_wood, col=True)
    n = int((2 * XS - 4.0) / 2.5)
    for i in range(n + 1):
        x = -XS + 2.0 + i * (2 * XS - 4.0) / n
        P.beam(root, "nb_truss_v_%d_%d" % (y > 0, i), (x, y, ZD), (x, y, ZD + TH), 0.14, 0.14, m_wood)
        if i < n:
            x2 = -XS + 2.0 + (i + 1) * (2 * XS - 4.0) / n
            a, b = ((x, y, ZD + TH), (x2, y, ZD)) if x < 0 else ((x, y, ZD), (x2, y, ZD + TH))
            P.beam(root, "nb_truss_d_%d_%d" % (y > 0, i), a, b, 0.1, 0.1, m_wood)
        for k in range(2):   # demir bağlantı plakası
            G.box(m_iron, (x, y + (0.08 if y > 0 else -0.08), ZD + (0.15 if k == 0 else TH - 0.1)), (0.3, 0.02, 0.3))
    P.rail_col(root, "truss_c_%d" % (y > 0), [(-XS + 2.0, y, ZD), (XS - 2.0, y, ZD)], h=TH, t=0.2)
    P.beam(root, "nb_midrail_%d" % (y > 0), (-XS + 2.0, y, ZD + 0.55), (XS - 2.0, y, ZD + 0.55), 0.08, 0.08, m_wood)

# orta nöbet kulübesi: 4 dikme + eğik tahta dam + yarım duvar; bez saçak (hareketli)
for sx in (-1, 1):
    for sy in (-1, 1):
        P.beam(root, "nb_hut_post_%d_%d" % (sx, sy), (sx * 1.5, sy * 1.45, ZD), (sx * 1.5, sy * 1.45, ZD + 2.7 + 0.25 * sy), 0.16, 0.16, m_wood, col=True)
for sy in (-1, 1):
    P.beam(root, "nb_hut_beam_%d" % sy, (-1.7, sy * 1.45, ZD + 2.7 + 0.25 * sy), (1.7, sy * 1.45, ZD + 2.7 + 0.25 * sy), 0.16, 0.18, m_wood)
roof = P.beam(root, "hut_roof", (0, -1.85, ZD + 2.5), (0, 1.85, ZD + 3.05), 3.8, 0.1, m_plank)
G.box(m_plank, (0, 1.45, ZD + 0.55), (3.0, 0.08, 1.1))   # köy tarafı yarım duvar (dış taraf kafesle açık)
G.box(m_wood, (0, 0.9, ZD + 0.9), (1.2, 0.5, 0.06))       # nöbet masası
for sx in (-0.45, 0.45):
    G.box(m_wood, (sx, 0.9, ZD + 0.45), (0.06, 0.4, 0.9))

G.flush()
an = S.Anim(root, NAME)
# saçak bezi: kulübe damının dış (−Y) kenarına çivili
an.hang("hut_valance", (0, -1.9, ZD + 2.47), 3.6, 0.45, [m_cloth], axis='X', ncol=3, nb=2, amp=9, cyc=2)
# iki uçta bayrak direği (kiriş ucuna bağlı) + bayrak
for sx in (-1, 1):
    px = sx * (XS - 1.0)
    P.pipe(root, "nb_pole_%d" % sx, (px, -1.75, ZD - 0.4), (px, -1.75, ZD + 6.0), 0.07, m_wood, segs=8)
    K.cyl(root, "nb_pole_cap_%d" % sx, (px, -1.75, ZD + 6.05), 0.1, 0.1, m_iron, segs=8)
    an.flag("flag_%d" % (sx > 0), (px + 0.07, -1.75, ZD + 5.85), 2.4, 1.5, [m_flag, m_flag2],
            mat_fn=lambda u, v: 1 if 0.38 < v < 0.62 else 0, phase=0.0 if sx < 0 else 1.3)
rig = an.done()
S.box_uv(root, scale=6.0)
S.report(root)
import _prop_anim as A
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180, 240), view=(30, 15), zoom=0.25,
              aim=(XS - 1.0, -1.75, ZD + 4.5))
