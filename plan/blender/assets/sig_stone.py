"""İmza modülü: TAŞ SINIRI • Yarık han — 10×5×4 kesme tüf nişi, dörtgen taş sedir, aşınarak incelen dış dudak, üstte
2 m'lik doğal güneş kırıcı. Kaynak: _tmp/cw04/x imza.csv / bolge.csv / Atlas s.08 kesiti (kütle içinden geçit).
U=174 (kırık sırt), L=156 (gölge tabanı), fark 18 m; kesişim 119°.
Mantık: "yolun ortasına bina yok, barınak yan duvara gömülü": üst kervan yolu tüf sırtının içine oyulmuş 10 m'lik yarı
açık nişten geçer (iç duvar dibinde taş sedir, dışta incelen taş dudak = korkuluk, tepede 2 m kalınlıkta doğal saçak).
Nişin iki ucunda yol açık sırt üstüne çıkar. Alt yol aynı kütlenin altından doğal tüf ağzından (verev) geçer.
Hareket: niş tavanındaki kancada asılı yağ feneri hafif sallanır (ışık emissive).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _sig_kit import *

S = Sig("stone", 18.0, 119.0)
H = S.H; G = S.G
m_tuff = K.mat("M_sig_tuff", (0.80, 0.63, 0.52))
m_tuff2 = K.mat("M_sig_tuff_cut", (0.88, 0.74, 0.62))
m_vein = K.mat("M_sig_tuff_redvein", (0.50, 0.18, 0.14))
m_dark = K.mat("M_sig_tuff_shadow", (0.55, 0.42, 0.36))
m_iron = K.mat("M_sig_iron_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_wood = K.mat("M_sig_wood_post", (0.52, 0.38, 0.25))
m_glow = K.mat("M_sig_lantern_glow", (1.0, 0.78, 0.45), emit=(1.0, 0.72, 0.38))
mc = mats_common()

HW, HS = 3.0, 3.6
arc = [(HW * math.cos(math.pi * k / 10) * (1 - 0.08 * math.sin(3.0 * k)), HS + 2.9 * math.sin(math.pi * k / 10)) for k in range(11)]
prof = [(-HW, -1.0), (HW, -1.0)] + arc

def solid(g):
    # alt kütle (0..H) üç tüf bloğu; üst sırt (H..H+6) nişi taşır
    for i, (x, w) in enumerate(((-6.0, 6.5), (0.0, 7.0), (6.0, 6.5))):
        S.lump(g, m_tuff, (x, 0, H / 2), (w, 8.4, H + 0.2), seed=10 + i, rough=0.12, cuts=3, flat_top=H, flat_bot=-0.3)
    S.lump(g, m_tuff, (0, -0.2, H + 3.0), (11.6, 8.0, 6.0), seed=21, rough=0.16, cuts=2, flat_bot=H - 0.2)
    # koyu kırmızı damarlar (iki portal yüzünde, dalgalı yatay şeritler)
    rnd = random.Random(9)
    for sy in (-1, 1):
        for z in (2.0, 7.5, 11.0, 15.2):
            for k in range(7):
                x = -8.5 + k * 2.5
                g.box(m_vein, (x, sy * 3.95, z + rnd.uniform(-0.4, 0.4)), (2.6, 0.9, 0.16), rot=(0, rnd.uniform(-0.2, 0.2), 0))
body = S.part("body", solid)
S.carve(body, [S.bore(prof),
               S.boxcut((0, 1.9, H + 2.0), (10.0, 7.0, 4.0))])          # niş: x -5..5, y -1,6..5,4, z H..H+4
S.col_from(body, "W", "body", floor_z=H)

# kesme yüzler: niş arka duvarı + tavan kesme taş kaplama, dörtgen taş sedir
G.box(m_tuff2, (0, -1.55, H + 2.0), (10.0, 0.1, 4.0))
G.box(m_tuff2, (0, -1.05, H + 0.23), (7.0, 0.9, 0.46))       # taş sedir (oturak)
G.box(m_tuff2, (0, -1.45, H + 0.75), (7.0, 0.2, 0.6))        # sırt dayama
for x in (-3.6, 3.6):
    G.box(m_tuff2, (x, -1.05, H + 0.35), (0.25, 0.9, 0.7))
S.col("W", "bench", (0, -1.05, H + 0.23), (7.0, 0.9, 0.46))
# geçit ağzı kemer taşları (iki yüz)
for fy in (4.2, -4.2):
    S.voussoirs(G, m_dark, arc, fy, w=0.6, depth=0.3)
S.deck("caravan", (-11.0, 1.2, H), (11.0, 1.2, H), 3.6)
S.col("U", "lip", (0, 3.6, H + RAIL_H / 2), (10.0, 0.4, RAIL_H))
S.notes.append("dış dudak korkuluğu h=1.05 (0,55'ten 0,23 m'ye incelir)")
# dış dudak: aşınarak incelen taş korkuluk (1,05 m), nişin dış kenarında
for k in range(10):
    G.box(m_tuff2, (-4.5 + k, 3.75 - 0.03 * k, H + RAIL_H / 2), (1.02, 0.55 - 0.035 * k, RAIL_H))
# fener kancası (tavanda)
HOOK = Vector((2.5, -0.6, H + 4.0 - 0.02))
G.box(m_iron, HOOK + Vector((0, 0, -0.05)), (0.06, 0.06, 0.12))
S.lower_path(22.0, mc["path"], mc["edge"])
G.flush()

def mk_lantern(g):
    g.tube(m_iron, [HOOK, HOOK + Vector((0, 0, -0.9))], 0.012, segs=4)
    c = HOOK + Vector((0, 0, -1.15))
    g.cyl(m_iron, c + Vector((0, 0, 0.2)), 0.14, 0.06, segs=8)
    g.cyl(m_glow, c, 0.12, 0.32, segs=8)
    g.cyl(m_iron, c + Vector((0, 0, -0.18)), 0.14, 0.05, segs=8)
lantern = S.part("lantern", mk_lantern)
S.measure()

m_slope = K.mat("_ctx_rock", (0.70, 0.55, 0.45))
S.figure(S.P(0.5, 0, 0)); S.figure((-2.0, 1.2, H)); S.figure((0.0, -0.9, H + 0.46)); S.C.flush()

rig = S.rig_begin()
rig.bone("lantern", HOOK, HOOK + Vector((0, 0, -0.5)), roll_z=(0, 1, 0))
rig.done()
rig.bind_rigid(lantern, "lantern")
def pose(f, p):
    return {"lantern": (math.radians(6) * math.sin(p), 0, math.radians(4) * math.sin(2 * p + 0.7))}
S.finish(pose)
