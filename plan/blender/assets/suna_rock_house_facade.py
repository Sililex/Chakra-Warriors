"""B-S2 Krater kaya-evi cephesi: kayaya oyulmuş oda, önü sıvalı cephe (kemerli kapı + 2 yuvarlak pencere) + 2 m seki.
Kaynak: refs/suna/Sunagakure.jpg / extra/Sunagakure_2.png (çanak duvarı kumtaşı tabakaları), refs/suna/Kazekage_Residence.jpg
(kerpiç sıva, kalın çerçeveli pencere, ahşap kapı); plan §3.2 K2: kapılar kayaya açılmış, önlerinde 2 m seki, halat korkuluk.
Krater duvarı modülünün (suna_crater_wall) sekilerine dizilir. Orijin = seki yüzü kotu, cephe düzleminin ortası (y=0);
seki −Y yönünde 2,2 m çıkar. Halat korkuluk: dikmeler arası iki sarkık halat (rüzgârda hafif salınır) + kurusun diye
halata asılmış kilim (dalgalanır).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_rock_house_facade"
root, G = S.setup(NAME)
RM = S.rock_mats()
M = S.mats("sand")
m_rope = K.mat("M_rope", (0.62, 0.52, 0.36))
m_kilim = [K.mat("M_kilim_red", (0.62, 0.18, 0.12), rough=0.95), K.mat("M_kilim_ochre", (0.86, 0.62, 0.26), rough=0.95),
           K.mat("M_kilim_navy", (0.18, 0.20, 0.36), rough=0.95)]
WD, HT, DP = 10.0, 7.2, 4.0
FW, FH = 7.0, 5.0            # sıvalı cephe açıklığı
FY = 0.0                     # cephe düzlemi


def ins(z):
    return 0.0


def tr(x, y, z):
    return Matrix.Translation((x, y, z))


# kaya çerçeve: iki yan ayak + üst lento (tabakalı), arkada dolu kütle
S.strata(G, RM, (WD - FW) / 2, FH, DP + 0.9, ins, seed=5, Mx=tr(-(WD + FW) / 4, -0.9, 0), periodic=False,
         shared_amp=0.2, amp_scale=0.45, step=0.5)
S.strata(G, RM, (WD - FW) / 2, FH, DP + 0.9, ins, seed=6, Mx=tr((WD + FW) / 4, -0.9, 0), periodic=False,
         shared_amp=0.2, amp_scale=0.45, step=0.5)
S.strata(G, RM, WD, HT - FH, DP + 0.9, ins, seed=8, Mx=tr(0, -0.9, FH), periodic=False,
         hollows=[(2.5, 0, 3, 1.6, 0.5)], shared_amp=0.45, amp_scale=0.6)
G.box(RM[1], (0, FY + DP / 2 + 0.2, FH / 2), (FW + 0.2, DP, FH), col=True)   # oyulmuş odanın arka kütlesi (dolu)

# sıvalı cephe duvarı (kaya ayaklar arasında, 0,9 m içeride)
Mf = S.pframe((0, FY, 0), (0, -1, 0))
door_w, door_h = 1.15, 2.3
pts_l = [(-FW / 2, 0), (-door_w / 2 - 0.35, 0), (-door_w / 2 - 0.35, FH), (-FW / 2, FH)]
pts_r = [(door_w / 2 + 0.35, 0), (FW / 2, 0), (FW / 2, FH), (door_w / 2 + 0.35, FH)]
S.oprism(G, M["wall"], Mf, pts_l, -0.4, 0.0, col=True)
S.oprism(G, M["wall"], Mf, pts_r, -0.4, 0.0, col=True)
S.oprism(G, M["wall"], Mf, [(-door_w / 2 - 0.35, door_h + 0.4), (door_w / 2 + 0.35, door_h + 0.4),
                            (door_w / 2 + 0.35, FH), (-door_w / 2 - 0.35, FH)], -0.4, 0.0, col=True)
S.oprism(G, M["dark"], Mf, [(-door_w / 2 - 0.35, 0), (door_w / 2 + 0.35, 0), (door_w / 2 + 0.35, door_h + 0.4),
                            (-door_w / 2 - 0.35, door_h + 0.4)], -0.6, -0.4, col=True)
S.arch_door(G, M, Mf, w=door_w, h=door_h, depth=0.3, t=0.35)
for u in (-2.2, 2.2):
    S.round_window(G, M, S.pframe((u, FY, 1.75), (0, -1, 0)), ri=0.36)
S.round_window(G, M, S.pframe((0, FY, 3.75), (0, -1, 0)), ri=0.22)
# sıva ile kaya arasında kalın kerpiç kenar bandı (kaynaktaki yastık silme düzlemde)
S.oprism(G, M["band"], Mf, [(-FW / 2 - 0.05, FH - 0.35), (FW / 2 + 0.05, FH - 0.35), (FW / 2 + 0.05, FH), (-FW / 2 - 0.05, FH)], -0.2, 0.25)
S.oprism(G, M["band"], Mf, [(-FW / 2, 0), (FW / 2, 0), (FW / 2, 0.3), (-FW / 2, 0.3)], -0.2, 0.12)

# seki: kayadan çıkan döşeli platform (2,2 m), dış kenar kerpiç bordür + halat korkuluk
SEK = 2.2
G.box(M["step"], (0, -SEK / 2 - 0.45, -0.25), (WD, SEK + 0.9, 0.5), col=True)
G.box(M["band"], (0, -SEK - 0.9 + 0.12, 0.08), (WD, 0.24, 0.16), col=True)
posts = [-4.6, -2.3, 0.0, 2.3, 4.6]
yr = -SEK - 0.9 + 0.12
for i, x in enumerate(posts):
    P.pipe(root, "nb_post%d" % i, (x, yr, 0.0), (x, yr, 1.2), 0.06, M["wood"], segs=8)
    K.cyl(root, "nb_postcap%d" % i, (x, yr, 1.22), 0.08, 0.06, M["wood"], segs=8)
P.rail_col(root, "rail_c", [(posts[0], yr, 0), (posts[-1], yr, 0)], h=1.1)
G.flush()

an = S.Anim(root, NAME)
for i in range(len(posts) - 1):
    for j, zr in enumerate((1.1, 0.6)):
        a = (posts[i], yr, zr); b = (posts[i + 1], yr, zr)
        rope, pts = A.sag_rope(root, "rope%d_%d" % (i, j), a, b, 0.12, 0.018, m_rope, n=10)
        an.rigid("rope%d_%d_b" % (i, j), ((a[0] + b[0]) / 2, yr, zr), [rope], amp=(10.0, 0.0), cyc=(2, 1), phase=i * 0.8 + j * 0.4)
# üst halata asılı kilim (halata katlanmış: üst kenar halat hizasında)
an.hang("kilim", ((posts[1] + posts[2]) / 2, yr - 0.03, 1.1 - 0.1), 1.5, 0.95, m_kilim,
        mat_fn=lambda u, v: 2 if (v < 0.12 or v > 0.88) else (1 if abs(((u * 6) % 1) - 0.5) < 0.18 and 0.3 < v < 0.7 else 0),
        axis='X', ncol=3, nb=3, amp=8, cyc=2, nu=12, nv=10)
rig = an.done()
S.box_uv(root, scale=3.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(20, 10), zoom=0.55)
