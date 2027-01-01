"""K-1 Rüzgâr altı çarşı modülü: yere 3,84 m gömülü sokak, iki yanda kerpiç istinat duvarı + duvara oyulmuş dükkân
nişleri ve kerpiç tezgâhlar, girişte iki kollu iniş merdiveni (12 + 2,4 m sahanlık + 12 rıht), sokağın üstü kirişlere
gerili bez örtü (rüzgârda kabarır), kirişlerden asılı fener (salınır, emissive).
Kaynak: plan §3.2 K-1 (gölge, serin kapalı çarşı); refs/suna (kerpiç tonu, yastık silme, kalın söveler). Kanonda çarşının
yakın görseli yok: kerpiç dili Kazekage_Residence.jpg'den alındı.
Orijin = merdiven başı (zemin kotu, sokak ortası); sokak +Y yönünde iner ve devam eder (ucu açık: modül eklenir).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_covered_bazaar"
root, G = S.setup(NAME)
M = S.mats("honey")
W, B = M["wall"], M["band"]
m_floor = S.tmat("M_sand_floor", "ground_paving", (0.69, 0.50, 0.30))
m_pot = K.mat("M_terracotta", (0.72, 0.38, 0.22))
m_sack = K.mat("M_sack", (0.80, 0.70, 0.52), rough=1.0)
spice = [K.mat("M_spice_red", (0.72, 0.20, 0.10)), K.mat("M_spice_yellow", (0.90, 0.70, 0.12)), K.mat("M_spice_green", (0.45, 0.52, 0.20))]
cloth = [K.mat("M_cloth_suna_cream", (0.93, 0.88, 0.76), rough=0.95), K.mat("M_cloth_suna_red", (0.66, 0.20, 0.14), rough=0.95),
         K.mat("M_cloth_suna_ochre", (0.82, 0.60, 0.28), rough=0.95)]
m_paper = K.mat("M_lantern_paper", (0.98, 0.86, 0.62), emit=(1.0, 0.70, 0.35))
m_black = K.mat("M_lantern_black", (0.12, 0.10, 0.10))

N_R = 24
DEPTH = 3.84
R = DEPTH / N_R
T = S.TREAD
SW = 4.0                 # sokak / merdiven genişliği
NICHE = 1.4              # dükkân nişi derinliği
XI = SW / 2 + NICHE      # istinat duvarı iç yüzü
WT = 0.7
L1 = 12 * T
Y_LAND = L1
Y_ST = L1 + S.LAND + L1  # sokak tabanı başlangıcı
LEN = Y_ST + 12.0

# ---- iniş merdiveni (dolu kütle, altı sokak tabanına kadar), basamak burnu bandı
for fl, (y0, z0) in enumerate(((0.0, 0.0), (L1 + S.LAND, -12 * R))):
    for i in range(12):
        zt = z0 - (i + 1) * R
        y = y0 + i * T
        G.box(M["step"], (0, y + T / 2, (zt - DEPTH) / 2), (SW, T, zt + DEPTH))
        G.box(B, (0, y + 0.03, zt - 0.02), (SW, 0.06, 0.04))
    K.ramp_col(root, "ramp%d" % fl, -SW / 2, SW / 2, y0 + 12 * T, y0, z0 - 12 * R, z0)
G.box(M["step"], (0, Y_LAND + S.LAND / 2, (-12 * R - DEPTH) / 2), (SW, S.LAND, DEPTH - 12 * R), col=True)
# sokak tabanı
G.box(m_floor, (0, (Y_ST + LEN) / 2, -DEPTH - 0.15), (2 * XI + 2 * WT, LEN - Y_ST + 0.2, 0.3), col=True)
G.box(m_floor, (0, Y_ST / 2, -DEPTH - 0.15), (2 * XI, Y_ST, 0.3), col=True)

# ---- istinat duvarları: merdiven boyunca düz (sokak genişliğinde), sokakta nişli
for sx in (-1, 1):
    # merdiven yanı duvarı (x = ±SW/2'den dışa)
    G.box(W, (sx * (SW / 2 + 0.4), Y_ST / 2, -DEPTH / 2), (0.8, Y_ST, DEPTH), col=True)
    # sokak duvarı: nişler arası payeler + niş arka duvarı
    ny = int((LEN - Y_ST) / 3.0)
    for k in range(ny + 1):
        y = Y_ST + k * 3.0
        G.box(W, (sx * (SW / 2 + NICHE / 2), y, -DEPTH / 2), (NICHE, 0.6, DEPTH), col=True)   # paye
    G.box(W, (sx * (XI + WT / 2), (Y_ST + LEN) / 2, -DEPTH / 2), (WT, LEN - Y_ST, DEPTH), col=True)
    G.box(W, (sx * (SW / 2 + NICHE / 2), (Y_ST + LEN) / 2, -0.4), (NICHE + 0.02, LEN - Y_ST, 0.8), col=True)   # niş üstü lento
    G.box(B, (sx * (SW / 2 + 0.05), (Y_ST + LEN) / 2, -0.85), (0.24, LEN - Y_ST, 0.18))                      # lento silmesi
    for k in range(ny):
        yc = Y_ST + (k + 0.5) * 3.0
        # kerpiç tezgâh (nişin önünde), üstünde mal
        G.box(W, (sx * (SW / 2 + 0.35), yc, -DEPTH + 0.45), (0.7, 2.2, 0.9), col=True)
        G.box(B, (sx * (SW / 2 + 0.33), yc, -DEPTH + 0.93), (0.8, 2.3, 0.08), col=True)
        for j in range(2):   # niş arkasında raf
            G.box(M["wood"], (sx * (XI - 0.25), yc, -DEPTH + 1.3 + j * 0.7), (0.5, 2.3, 0.05))
            for q in range(4):
                G.lathe(m_pot, sx * (XI - 0.25), yc - 0.85 + q * 0.57, [(0, 0), (0.12, 0.02), (0.15, 0.14), (0.08, 0.28), (0.09, 0.32), (0, 0.32)],
                        10, cz=-DEPTH + 1.33 + j * 0.7)
        if k % 2 == 0:   # baharat çuvalları (ağzı açık, içinde tepe)
            for q in range(3):
                cx_, cy_ = sx * (SW / 2 + 0.35), yc - 0.7 + q * 0.7
                z0 = -DEPTH + 0.97
                G.lathe(m_sack, cx_, cy_, [(0, 0), (0.2, 0), (0.24, 0.15), (0.2, 0.32), (0.23, 0.36), (0.17, 0.34), (0, 0.3)], 10, cz=z0)
                G.lathe(spice[q], cx_, cy_, [(0, 0.3), (0.18, 0.3), (0, 0.42)], 10, cz=z0)
        else:            # çömlek sırası
            for q in range(3):
                G.lathe(m_pot, sx * (SW / 2 + 0.35), yc - 0.6 + q * 0.6, [(0, 0), (0.14, 0.02), (0.2, 0.2), (0.12, 0.4), (0.14, 0.45), (0, 0.45)],
                        12, cz=-DEPTH + 0.97)

# ---- zemin kotunda bordür + korkuluk duvarı (düşmeyi önler), örtü dikmeleri
XO = SW / 2 + 0.8
for sx in (-1, 1):
    # merdiven boyunca korkuluk x=±(SW/2+0.4), sokakta ±(XI+WT/2)
    G.box(W, (sx * (SW / 2 + 0.4), Y_ST / 2, 0.55), (0.5, Y_ST, 1.1), col=True)
    G.box(W, (sx * (XI + WT / 2), (Y_ST + LEN) / 2, 0.55), (0.5, LEN - Y_ST, 1.1), col=True)
    G.box(W, (sx * ((SW / 2 + 0.4 + XI + WT / 2) / 2), Y_ST, 0.55), (XI + WT / 2 - SW / 2 - 0.4 + 0.5, 0.5, 1.1), col=True)
    G.box(B, (sx * (SW / 2 + 0.4), Y_ST / 2, 1.13), (0.6, Y_ST, 0.08))
    G.box(B, (sx * (XI + WT / 2), (Y_ST + LEN) / 2, 1.13), (0.6, LEN - Y_ST, 0.08))
    # merdiven kenarı ile niş duvarı arasındaki zemin kotu dolgusu
    G.box(M["step"], (sx * ((SW / 2 + 0.65 + XI + WT) / 2), Y_ST / 2, -DEPTH / 2), (XI + WT - SW / 2 - 0.65 + 0.1, Y_ST, DEPTH), col=True)

# kiriş + dikme: sokak boyunca 3 m arayla, örtü bunlara gerili
beam_y = [k * 3.0 for k in range(int(LEN / 3.0) + 1)]
ZB = 2.7
beam_x = {}
for y in beam_y:
    x = (SW / 2 + 0.4) if y <= Y_ST else (XI + WT / 2)
    beam_x[y] = x
    for sx in (-1, 1):
        P.pipe(root, "nb_post_%d_%d" % (sx, int(y)), (sx * x, y, 1.1), (sx * x, y, ZB + 0.1), 0.09, M["wood"], segs=8)
    P.beam(root, "nb_beam_%d" % int(y), (-x - 0.15, y, ZB + 0.12), (x + 0.15, y, ZB + 0.12), 0.14, 0.18, M["wood"])
G.flush()

an = S.Anim(root, NAME)
for i in range(len(beam_y) - 1):
    y0, y1 = beam_y[i], beam_y[i + 1]
    x = max(beam_x[y0], beam_x[y1]) + 0.1
    an.billow("canopy%d" % i, -x, x, y0, y1, ZB + 0.2, 0.38, [cloth[i % 3]], lift=0.14, n=3, cyc=2, phase=i * 1.1)
# kirişlerden asılı fenerler (dirsekte değil, kiriş altındaki kancada)
for i, y in enumerate(beam_y[4::2]):
    top = (0.0, y, ZB + 0.03)
    objs = P.lantern(root, "lan%d" % i, top, m_paper, m_black, M["iron"], r=0.18, h=0.44, cord=0.35)
    an.rigid("lan%d_b" % i, top, objs, amp=(5.0, 3.0), cyc=(2, 1), phase=i * 1.3)
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
P.ground_at(-DEPTH - 0.6)   # görüntüde kum zemin sokak tabanının altına (gömülü kısım görünsün; glb'yi etkilemez)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(180, 8), zoom=0.3, aim=(0.0, 15.0, -2.6))
