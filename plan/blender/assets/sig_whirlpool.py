"""İmza modülü: GİRDAP • Çatlak halka — 12×4×5 spiral duvar dilimi, kırmızı örgü, iç taş katmanı ve açık kemer. Kırık ucun
arkasında sağlam iniş. Kaynak: _tmp/cw04/x imza.csv / bolge.csv ("avludan dönen basamaklarla halka üstüne çık", "eksik son
parçayı atlamak zorunlu değil; iç taraftan iniş var") / Atlas s.19 kesiti (kütle + kemerli geçit). U=16 (kırık halka),
L=3 (tuz göleti), fark 13 m; kesişim 83°.
Mantık: Uzushio'nun spiral sur halkasından 12 m'lik eğri dilim (yarıçap 14 m, 4 m kalın): alt yol açık kemerden halkanın
içinden geçer. Dış yüzün üst 5 m'si kırmızı örgü (balık sırtı taş örgü kuşakları), iç yüzde ayrı açık renkli iç taş katmanı.
Üst yol halka sırtında (kırık parapet kalıntıları 1,05 m). +X ucu kırık: kopuk parçaya atlamak gerekmez — kırık ucun
arkasında (halkanın iç tarafında) masif taş iniş sahanlığı ve 12 rıhtlı merdiven. Kemerin üstünden sarkan incir kökleri
rüzgârla salınır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("whirlpool", 13.0, 83.0)
H = S.H; G = S.G
m_st = K.mat("M_sig_uzu_stone", (0.62, 0.58, 0.54))
m_core = K.mat("M_sig_uzu_core", (0.46, 0.43, 0.41))
m_inner = K.mat("M_sig_uzu_inner", (0.78, 0.74, 0.66))
m_red = K.mat("M_sig_uzu_red", (0.70, 0.16, 0.14))
m_red2 = K.mat("M_sig_uzu_red_dark", (0.48, 0.10, 0.10))
m_root = K.mat("M_sig_fig_root", (0.48, 0.40, 0.32))
m_salt = K.mat("M_sig_salt_crust", (0.92, 0.92, 0.88))
mc = mats_common()

RC = Vector((0.0, -14.0, 0.0))       # halka merkezi
R0, R1 = 12.0, 16.0                  # iç / dış yarıçap
ANG = 12.0 / 14.0                    # 12 m yay
A0, A1 = math.pi / 2 - ANG / 2, math.pi / 2 + ANG / 2
def at(r, a, z=0.0):
    return Vector((RC.x + r * math.cos(a), RC.y + r * math.sin(a), z))

HW, HS = 2.6, 3.2
arc = [(HW * math.cos(math.pi * k / 12), HS + HW * math.sin(math.pi * k / 12)) for k in range(13)]
prof = [(-HW, -1.0), (HW, -1.0)] + arc
def wall(g):
    g.lathe(m_core, RC.x, RC.y, [(R0, -0.2), (R1, -0.2), (R1, H), (R0, H)], segs=24, a0=A0, a1=A1, smooth=False)
def skins(g):
    """kaplamalar kesmeye girmez: kemer bölgesi ve kırık uç açılı aralıkla dışarıda bırakılır"""
    AK = A0 + 0.14                           # kırık basamakların gerisi
    ZA = HS + HW + 0.35                      # kemer tepesi üstü
    def band(m, ra, rb, z0, z1, a0, a1):
        if a1 > a0:
            g.lathe(m, RC.x, RC.y, [(ra, z0), (rb, z0), (rb, z1), (ra, z1)], segs=max(3, int((a1 - a0) * 30)), a0=a0, a1=a1, smooth=False)
    for ra, rb, m, gap in ((R1, R1 + 0.25, m_st, 0.20), (R0 - 0.25, R0, m_inner, 0.25)):
        band(m, ra, rb, -0.2, ZA, A0, math.pi / 2 - gap)
        band(m, ra, rb, -0.2, ZA, math.pi / 2 + gap, A1)
    band(m_st, R1, R1 + 0.25, ZA, H - 5.0, AK, A1)
    band(m_red2, R1, R1 + 0.25, H - 5.0, H, AK, A1)
    band(m_inner, R0 - 0.25, R0, ZA, H - 3.6, A0, A1)
    band(m_inner, R0 - 0.25, R0, H - 3.6, H, AK, A1)
    for row in range(4):
        z = H - 4.4 + row * 1.15
        n = 18
        for k in range(n):
            a = AK + 0.03 + (A1 - AK - 0.06) * (k + 0.5) / n
            p = at(R1 + 0.3, a, z)
            t = Vector((-math.sin(a), math.cos(a), 0))
            tilt = 0.6 if (k + row) % 2 else -0.6
            xa = (t * math.cos(tilt) + Vector((0, 0, math.sin(tilt)))).normalized()
            g.obox(m_red, p, xa, t.cross(Vector((0, 0, 1))).cross(xa) * -1, (0.85, 0.22, 0.12))
body = S.part("wall", wall)
# kırık +X ucu (A0 tarafı): basamaklı kopuk + alt yol kemeri
cuts = [S.bore(prof)]
for i, (da, zc, s) in enumerate(((0.02, H, 3.0), (0.06, H - 1.6, 2.2), (0.0, H - 3.4, 1.6))):
    p = at((R0 + R1) / 2, A0 + da, zc)
    cuts.append(S.boxcut(p, (s, 5.0, 2.4), xa=(math.cos(A0), math.sin(A0), 0), ya=(-math.sin(A0), math.cos(A0), 0)))
S.carve(body, cuts)
S.col_from(body, "W", "wall", top_clip=H - 0.25)
S.part("skins", skins)
for fy in (2.0, -2.0):
    S.voussoirs(G, m_st, arc, fy, w=0.6, depth=0.3)

# üst yol (yay boyunca eğik olmayan 6 parça) + kırık parapet kalıntıları
segA = [A0 + 0.14 + (A1 - A0 - 0.14) * i / 6 for i in range(7)]
for i in range(6):
    S.deck("ring%d" % i, at(14.0, segA[i], H), at(14.0, segA[i + 1], H), 3.2)
S.deck("ring_out", at(14.0, A1, H), at(14.0, A1 + 0.12, H), 3.2)
for r, tag in ((R1 - 0.25, "parO"), (R0 + 0.25, "parI")):
    for i in range(6):
        if tag == "parO" and i == 0:
            continue                                    # merdiven ağzı (dış kenarda açıklık)
        a, b = at(r, segA[i], H), at(r, segA[i + 1], H)
        d = b - a
        G.obox(m_st, (a + b) / 2 + Vector((0, 0, RAIL_H / 2)), d.normalized(), Vector((0, 0, 1)).cross(d.normalized()), (d.length - 0.1, 0.45, RAIL_H))
        S.col("U", "%s%d" % (tag, i), (a + b) / 2 + Vector((0, 0, RAIL_H / 2)), (d.length, 0.45, RAIL_H), d.normalized(), Vector((0, 0, 1)).cross(d.normalized()))
S.notes.append("parapet kalıntısı h=1.05 (dış kenarda merdiven ağzı açıklığı)")

# kırık ucun arkasında sağlam iniş: kırık uca bitişik masif taş sahanlık (halkanın dışında, alt yoldan >3 m uzak)
# + 12 rıht (radyal, sırttaki parapet açıklığından iner)
aS = A0 + 0.17
out = Vector((math.cos(aS), math.sin(aS), 0))
top_edge = at(R1, aS, H)
LZ = H - 12 * RISE
p0 = top_edge + out * (12 * TREAD) + Vector((0, 0, -12 * RISE))       # merdiven dibi (sahanlık kenarı)
land_c = p0 + out * 1.3
side = Vector((0, 0, 1)).cross(out)
G.obox(m_st, Vector((land_c.x, land_c.y, LZ / 2 - 0.1)), out, side, (2.6, 3.8, LZ + 0.2))
S.col("U", "landing", Vector((land_c.x, land_c.y, LZ - 0.15)), (2.6, 3.8, 0.3), out, side)
S.col("W", "landing_mass", Vector((land_c.x, land_c.y, LZ / 2 - 0.3)), (2.6, 3.8, LZ - 0.6), out, side)
S.stair("U", p0, (-out.x, -out.y), 12, 3.6, m_inner, m_st, m_st, tag="stairOut", solid_to=0.0)
# tuz izleri (iç yüz dibinde)
for sa0, sa1 in ((A0 + 0.05, math.pi / 2 - 0.3), (math.pi / 2 + 0.3, A1)):
    G.lathe(m_salt, RC.x, RC.y, [(R0 - 0.28, 0.0), (R0 - 0.24, 0.0), (R0 - 0.24, 0.5), (R0 - 0.28, 0.5)], segs=6, a0=sa0, a1=sa1, smooth=False)
S.lower_path(18.0, mc["path"], mc["edge"])
G.flush()

# incir kökleri: kemerin dış yüzü üstünden sarkar
hangs = []
rnd = random.Random(6)
for i in range(5):
    a = math.pi / 2 + rnd.uniform(-0.25, 0.25)
    top = at(R1 + 0.15, a, H - 0.2)
    L = rnd.uniform(2.5, 4.5)
    def mk(g, top=top, L=L, i=i):
        pts = [top + Vector((0.1 * math.sin(k + i), 0.12 * k / 5, -L * k / 5)) for k in range(6)]
        g.tube(m_root, pts, [0.1, 0.08, 0.07, 0.05, 0.04, 0.02], segs=5)
    hangs.append(("fig%d" % i, top, L, S.part("fig%d" % i, mk)))
S.measure()
S.figure(S.P(0, 3.0, 0)); S.figure(at(14.0, math.pi / 2, H)); S.figure(land_c + Vector((0, 0, LZ))); S.C.flush()

rig = S.rig_begin()
for nm, top, L, o in hangs:
    rig.bone(nm, top, top + Vector((0, 0, -L)), roll_z=(0, 1, 0))
rig.done()
for nm, top, L, o in hangs:
    rig.bind_rigid(o, nm)
def pose(f, p):
    return {nm: (math.radians(5) * math.sin(p + i), 0, math.radians(3) * math.sin(2 * p + i * 1.3)) for i, (nm, top, L, o) in enumerate(hangs)}
S.finish(pose)
