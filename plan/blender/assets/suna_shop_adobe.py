"""Kerpiç dükkân (ana cadde): tambur dükkân, önde geniş tezgâh açıklığı, duvara çakılı kirişten öndeki iki direğe gerili
bez tente (kabarır) + ön kirişten sarkan saçak bezi, yan duvarda çubuğa asılı kilim (dalgalanır), önde çömlekler ve
ağzı açık baharat çuvalları. Kaynak: refs/suna/Kazekage_Residence.jpg (tambur + yastık silme + kalın söve dili, duvara
asılı tabelalar), plan §3.3 (bez tente, kilim, çömlek, baharat). Kanonda Suna dükkânının yakın görseli yok.
Orijin = dükkân önü ortası (zemin); açıklık −Y'ye bakar.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_shop_adobe"
root, G = S.setup(NAME)
M = S.mats("honey")
W, B = M["wall"], M["band"]
m_pot = K.mat("M_terracotta", (0.72, 0.38, 0.22))
m_pot2 = K.mat("M_terracotta_glaze", (0.30, 0.45, 0.50), rough=0.4)
m_sack = K.mat("M_sack", (0.80, 0.70, 0.52), rough=1.0)
spice = [K.mat("M_spice_red", (0.72, 0.20, 0.10)), K.mat("M_spice_yellow", (0.90, 0.70, 0.12)),
         K.mat("M_spice_green", (0.45, 0.52, 0.20)), K.mat("M_spice_brown", (0.45, 0.25, 0.12))]
awn = [K.mat("M_cloth_suna_cream", (0.93, 0.88, 0.76), rough=0.95), K.mat("M_cloth_suna_red", (0.66, 0.20, 0.14), rough=0.95)]
kil = [K.mat("M_kilim_red", (0.62, 0.18, 0.12), rough=0.95), K.mat("M_kilim_ochre", (0.86, 0.62, 0.26), rough=0.95),
       K.mat("M_kilim_navy", (0.18, 0.20, 0.36), rough=0.95)]
D = math.radians

r, h = 3.4, 3.4
cx, cy = 0.0, r + 2.4          # önde 2,4 m tente gölgesi
OA = math.asin(1.5 / r)        # açıklık yarı açısı (3 m)
a0, a1 = D(-90) - OA, D(-90) + OA
# kabuk tambur: açıklık bölgesinde yalnız lento, içi oda (ışıksız koyu iç)
S.drum(G, W, cx, cy, r, 0, 2.45, r_in=r - 0.45, a0=a1, a1=a0 + 2 * math.pi)
S.drum(G, W, cx, cy, r, 2.45, h, r_in=r - 0.45)
S.drum(G, M["step"], cx, cy, r - 0.45, -0.1, 0.06)                   # iç döşeme
S.drum(G, W, cx, cy, r - 0.3, h - 0.35, h)                            # tavan / dam
S.drum(G, M["dark"], cx, cy, r - 0.47, 0.06, 0.1, segs=24)          # iç gölge (döşeme koyu halı)
S.cushion(G, B, cx, cy, r, 0.18, h=0.36, out=0.14, a0=a1, a1=a0 + 2 * math.pi)
S.cushion(G, B, cx, cy, r, h, h=0.45, out=0.3)
S.parapet_ring(G, W, cx, cy, r, h, h=0.6)                             # alçak dam kenarı (dama çıkılmaz: korkuluk değil)
zt = S.dome(G, W, cx, cy + 0.6, 1.5, h, 1.2, top_r=0.32)
S.vent(G, M, cx, cy + 0.6, zt, r=0.28, h=0.45)
# açıklık: iki yan söve + lento silmesi
for s in (-1, 1):
    a = D(-90) + s * OA
    S.lbox(G, W, S.wframe(cx, cy, r, a, 0), (0, 1.25, 0.1), (0.45, 2.5, 0.5), col=True)
S.lbox(G, B, S.wframe(cx, cy, r, D(-90), 0), (0, 2.55, 0.15), (3.4, 0.28, 0.4), col=True)
# iç tezgâh (açıklığın gerisinde, kerpiç) + iç raflar + çömlekler
G.box(W, (cx, cy - r + 0.9, 0.48), (2.6, 0.6, 0.96), col=True)
G.box(B, (cx, cy - r + 0.88, 0.99), (2.75, 0.72, 0.07), col=True)
for j in range(3):
    G.box(M["wood"], (cx, cy + r - 0.75, 0.9 + j * 0.62), (3.6, 0.5, 0.05))
    for q in range(6):
        x = cx - 1.5 + q * 0.6
        G.lathe(m_pot if (q + j) % 3 else m_pot2, x, cy + r - 0.75, [(0, 0), (0.1, 0.01), (0.15, 0.13), (0.07, 0.27), (0.09, 0.31), (0, 0.31)], 10, cz=0.93 + j * 0.62)
# tezgâh üstünde baharat tepsileri
for q in range(4):
    x = cx - 0.9 + q * 0.6
    G.lathe(M["wood"], x, cy - r + 0.88, [(0, 0), (0.24, 0), (0.25, 0.06), (0.22, 0.06), (0, 0.04)], 12, cz=1.03)
    G.lathe(spice[q], x, cy - r + 0.88, [(0, 0.04), (0.21, 0.04), (0, 0.16)], 12, cz=1.03)
# önde çömlekler + çuvallar
for k, (x, y, s) in enumerate(((-2.3, -0.2, 1.0), (-2.0, 0.35, 0.8), (-2.6, 0.5, 1.2), (2.4, 0.1, 1.1), (2.75, 0.6, 0.85))):
    G.lathe(m_pot, x, y + cy - r - 1.2, [(0, 0), (0.15 * s, 0.02), (0.26 * s, 0.25 * s), (0.14 * s, 0.55 * s), (0.17 * s, 0.6 * s), (0.13 * s, 0.6 * s), (0, 0.5 * s)], 12)
for k in range(4):
    x = cx - 0.95 + k * 0.63
    y = cy - r - 0.35
    G.lathe(m_sack, x, y, [(0, 0), (0.24, 0), (0.28, 0.2), (0.23, 0.45), (0.27, 0.5), (0.2, 0.48), (0, 0.42)], 10)
    G.lathe(spice[k], x, y, [(0, 0.42), (0.22, 0.42), (0.08, 0.55), (0, 0.57)], 10)
# tente taşıyıcıları: duvara çakılı kiriş (uçlarında ahşap konsol), öndeki iki direk + ön kiriş
YW = cy - r - 0.1
ZW, ZF = 2.85, 2.25
YF = cy - r - 2.2
P.beam(root, "nb_awn_wall", (-1.9, YW, ZW), (1.9, YW, ZW), 0.12, 0.14, M["wood"])
for s in (-1, 1):
    x = s * 1.85
    yw = cy - math.sqrt(r * r - x * x)
    P.beam(root, "nb_awn_corbel_%d" % s, (x, yw, ZW + 0.05), (x, YW - 0.06, ZW + 0.05), 0.12, 0.18, M["wood"])
    P.pipe(root, "nb_awn_post_%d" % s, (s * 1.85, YF, 0.0), (s * 1.85, YF, ZF + 0.05), 0.06, M["wood"], segs=8, col=True)
    K.cyl(root, "nb_awn_foot_%d" % s, (s * 1.85, YF, 0.08), 0.12, 0.16, W, segs=10)   # kerpiç ayak taşı
P.beam(root, "nb_awn_front", (-2.0, YF, ZF + 0.08), (2.0, YF, ZF + 0.08), 0.1, 0.12, M["wood"])
# kilim çubuğu (sol yan duvarda, iki demir dirsek)
ka = D(-145)
kx, ky = cx + (r + 0.18) * math.cos(ka), cy + (r + 0.18) * math.sin(ka)
tx, ty = -math.sin(ka), math.cos(ka)
P.pipe(root, "nb_kilim_rod", (kx - tx * 0.85, ky - ty * 0.85, 2.3), (kx + tx * 0.85, ky + ty * 0.85, 2.3), 0.025, M["wood"], segs=6)
for s in (-1, 1):
    wx, wy = cx + r * math.cos(ka + s * 0.24), cy + r * math.sin(ka + s * 0.24)
    P.pipe(root, "nb_kilim_br_%d" % s, (wx, wy, 2.3), (kx + s * tx * 0.8, ky + s * ty * 0.8, 2.3), 0.015, M["iron"], segs=4)
G.flush()

an = S.Anim(root, NAME)
an.billow("awning", -2.0, 2.0, YW, YF, ZW + 0.1, 0.12, awn, lift=0.1, n=3, cyc=2, z_end=ZF + 0.16,
          mat_fn=lambda u, v: int(u * 8) % 2, nu=16, nv=8)
an.hang("valance", (0, YF - 0.07, ZF + 0.12), 4.0, 0.32, awn, mat_fn=lambda u, v: int(u * 8) % 2, axis='X', ncol=4, nb=2, amp=10, cyc=3, nu=16, nv=3)
# kilim: yan duvara paralel (teğet yönünde), çubuktan sarkar
o = an.hang("kilim", (0, 0, 0), 1.5, 1.7, kil, mat_fn=lambda u, v: 2 if (v < 0.08 or v > 0.92 or u < 0.07 or u > 0.93) else
            (1 if abs(((v * 5) % 1) - 0.5) < 0.2 and 0.2 < u < 0.8 else 0), axis='X', ncol=3, nb=4, amp=6, cyc=2, nu=10, nv=14)
# kilimi çubuğa taşı: hang() bezi ve kemik zincirlerini (0,0,0) etrafında kurdu → döndür + taşı (kemikler edit modunda)
import bpy
from mathutils import Matrix, Vector
rot = Matrix.Rotation(math.atan2(ty, tx), 4, 'Z')
mv = Matrix.Translation((kx + math.cos(ka) * 0.03, ky + math.sin(ka) * 0.03, 2.28)) @ rot
o.data.transform(mv)
kb = [(eb, (mv @ eb.head).copy(), (mv @ eb.tail).copy()) for eb in an.rig.eb if eb.name.startswith("kilim_")]
for eb, hd, tl in kb:          # önce hepsini hesapla (bağlı kemiklerde baş = ebeveynin kuyruğu, iki kez taşınmasın)
    eb.use_connect = False
for eb, hd, tl in kb:
    eb.head = hd; eb.tail = tl
    eb.align_roll(rot.to_3x3() @ Vector((0, 1, 0)))
fn_old = an.binds[-1][3]
an.binds[-1] = ("grid", o, an.binds[-1][2], lambda p, f=fn_old, inv=mv.inverted(): f(inv @ p))
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(25, 12), zoom=0.6)
S.extra_shot(NAME, "front", (0.6, -5.5, 1.5), (0.0, cy - r + 0.5, 1.2), lens=20)
