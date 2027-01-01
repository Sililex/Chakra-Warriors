"""Iwa ahşap maden asansörü (A-M10): 8 m'lik tabakalı kaya basamağının önünde dört dikmeli ahşap kuyu kulesi (çapraz
payandalı), tepesinde başlık kirişleri üstünde makara (kasnak); halat makaradan kafesin tepe kancasına iner, makaranın
öbür yanından uçurum üstündeki el vincinin tamburuna gider. Kafes alt zemin ile üst sahanlık arasında yavaşça iner-çıkar
(16 sn döngü: altta bekle, çık, üstte bekle, in), makara ve vinç tamburu kafesin hareketiyle aynı oranda döner, halat boyu
kafesle uzar/kısalır. Üst sahanlık kaya üstünden kuleye uzanır. Kaynak: DUNYA_PLANI §6.2 (maden asansörü A-M10 ahşap,
K-1 iskele), refs/iwa/Iwagakure_no_Sato.png (kahverengi-gri kaya). Orijin = kule dibi önü zemin; kaya +Y'de."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import _iwa_kit as I
import _kiri_kit as KK
import _pass_helpers as PH
import _prop_anim as A

KK.N = 960
NAME = "iwa_mine_lift"
root, G = I.setup(NAME)
p = I.pal()
ZU = 8.0
I.rock_block(G, p, 16.0, ZU, 10.0, seed=61, y0=-0.6, rough=1.0)
SY = -2.5          # kuyu ekseni y
HX, HY = 1.35, 1.35
ZH = 11.0          # başlık kirişi kotu
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * HX, SY + sy * HY
        G.box(p["carve_dk"], (x, y, 0.15), (0.6, 0.6, 0.3), col=True)
        G.box(p["wood"], (x, y, ZH / 2 + 0.15), (0.26, 0.26, ZH - 0.3), col=True)
# çapraz payandalar (yan ve arka yüzler; ön yüz kapı için açık)
for zb in (0.4, 4.0, 7.6):
    zt = min(zb + 3.6, ZH - 0.3)
    for sx in (-1, 1):
        G.seg_box(p["wood"], (sx * HX, SY - HY, zb), (sx * HX, SY + HY, zt), 0.12, 0.12)
        G.seg_box(p["wood"], (sx * HX, SY + HY, zb), (sx * HX, SY - HY, zt), 0.12, 0.12)
    G.seg_box(p["wood"], (-HX, SY + HY, zb), (HX, SY + HY, zt), 0.12, 0.12)
for zz in (3.8, ZU - 0.2, ZH):
    for sy in (-1, 1):
        G.box(p["wood"], (0, SY + sy * HY, zz), (2 * HX + 0.3, 0.22, 0.22), col=True)
    for sx in (-1, 1):
        G.box(p["wood"], (sx * HX, SY, zz), (0.22, 2 * HY + 0.3, 0.22), col=True)
# başlık: makara yatakları
SZ = ZH + 0.95
SYc = SY + 0.6       # makara merkezi: ön teğet kuyu ekseninde
RS = 0.6
for sx in (-1, 1):
    G.box(p["wood"], (sx * 0.35, SYc, ZH + 0.5), (0.14, 0.4, 0.9), col=True)
G.box(p["iron"], (0, SYc, SZ), (0.86, 0.08, 0.08))
# üst sahanlık (kaya üstünden kuleye) + korkuluk
G.box(p["plank"], (0, (SY + HY + 1.2) / 2 + 0.0, ZU - 0.06), (2 * HX + 0.6, 1.2 - (SY + HY) + 0.4, 0.12), col=True)
G.box(p["plank"], (0, 0.9, ZU + 0.02), (3.6, 2.0, 0.08), col=True)
for sx in (-1, 1):
    I.arcade_rail(G, root, p, "lr%d" % (sx > 0), (sx * (HX + 0.2), SY + HY + 0.1, ZU), (sx * (HX + 0.2), 0.6, ZU), m=p["wood_lt"])
# alt sahanlık
G.box(p["plank"], (0, SY - HY - 1.0, 0.08), (3.0, 1.6, 0.16), col=True)
# vinç: kaya üstünde A ayaklar + tambur
DY, DZ, RD = 3.6, ZU + 1.0, 0.42
for sx in (-1, 1):
    G.seg_box(p["wood"], (sx * 0.85, DY - 0.7, ZU), (sx * 0.85, DY, DZ + 0.1), 0.16, 0.16)
    G.seg_box(p["wood"], (sx * 0.85, DY + 0.7, ZU), (sx * 0.85, DY, DZ + 0.1), 0.16, 0.16)
G.flush()

an = KK.Anim(root, NAME)
an.bone("fixed", (0, SY, 0.2), (0, SY + 0.3, 0.2))
# kafes
CZ0 = 0.2
gc = BK.Geo(root)
CW = 2.0; CH = 2.4
gc.box(p["plank"], (0, SY, CZ0 + 0.06), (CW, CW, 0.12))
for sx in (-1, 1):
    for sy in (-1, 1):
        gc.box(p["wood"], (sx * (CW / 2 - 0.06), SY + sy * (CW / 2 - 0.06), CZ0 + CH / 2), (0.1, 0.1, CH))
gc.box(p["wood"], (0, SY, CZ0 + CH), (CW, CW, 0.12))
for zz in (CZ0 + 1.0, CZ0 + 1.1 + 0.0):
    pass
for sy in (1,):
    for k in range(5):
        gc.box(p["wood_lt"], (-CW / 2 + 0.2 + k * (CW - 0.4) / 4, SY + sy * (CW / 2 - 0.04), CZ0 + 1.2), (0.06, 0.06, 2.1))
for sx in (-1, 1):
    for zz in (CZ0 + 0.55, CZ0 + 1.1):
        gc.box(p["wood_lt"], (sx * (CW / 2 - 0.04), SY, zz), (0.06, CW, 0.08))
gc.box(p["wood_lt"], (0, SY - CW / 2 + 0.04, CZ0 + 1.1), (CW, 0.06, 0.08))          # ön kapı çubuğu
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    gc.seg_box(p["iron"], (0, SY, CZ0 + CH + 0.75), (0.85 * math.cos(a), SY + 0.85 * math.sin(a), CZ0 + CH + 0.06), 0.03, 0.03)
gc.cyl(p["iron"], (0, SY, CZ0 + CH + 0.82), 0.08, 0.15, segs=8)
cage = gc.flush()
an.rigid("cage", (0, SY, CZ0), cage)
# halat: makara ön teğeti -> kafes kancası (uzar)
Z_ROPE_TOP = SZ
Z_ROPE_BOT = CZ0 + CH + 0.85
rope = A.tube(root, "rope_cage", [Vector((0, SY, Z_ROPE_TOP - t * (Z_ROPE_TOP - Z_ROPE_BOT))) for t in [i / 16 for i in range(17)]], 0.035, p["rope"], segs=6)
an.weights(rope, lambda co: {"cage": (Z_ROPE_TOP - co.z) / (Z_ROPE_TOP - Z_ROPE_BOT), "fixed": 1 - (Z_ROPE_TOP - co.z) / (Z_ROPE_TOP - Z_ROPE_BOT)})
# makara (kasnak + kollar)
gs = BK.Geo(root)
gs.lathe(p["iron"], 0, 0, [(RS - 0.12, -0.06), (RS + 0.05, -0.06), (RS - 0.02, 0.0), (RS + 0.05, 0.06), (RS - 0.12, 0.06)], 20)
for k in range(6):
    a = k * math.pi / 3
    gs.seg_box(p["wood"], (0, 0, 0), (RS * 0.9 * math.cos(a), RS * 0.9 * math.sin(a), 0), 0.06, 0.06)
gs.cyl(p["iron"], (0, 0, 0), 0.1, 0.2, segs=8)
sheave = gs.flush()
for o in sheave:
    o.data.transform(__import__("mathutils").Matrix.Rotation(math.pi / 2, 4, 'Y'))
    o.data.transform(__import__("mathutils").Matrix.Translation((0, SYc, SZ)))
an.rigid("sheave", (0, SYc, SZ), sheave)
# makaradan vince giden halat (makara tepesinden tambur tepesine, sabit)
A.tube(root, "rope_winch", [Vector((0, SYc, SZ + RS)), Vector((0, DY, DZ + RD))], 0.035, p["rope"], segs=6)
# tambur
gd = BK.Geo(root)
gd.cyl(p["wood_lt"], (0, 0, 0), RD, 1.3, segs=16, axis='X')
for sx in (-1, 1):
    gd.cyl(p["wood"], (sx * 0.66, 0, 0), RD + 0.15, 0.08, segs=16, axis='X')
gd.cyl(p["rope"], (0, 0, 0), RD + 0.05, 0.9, segs=16, axis='X')
gd.seg_box(p["iron"], (0.95, 0, 0), (0.95, 0, 0.55), 0.06, 0.06)
gd.seg_box(p["wood"], (0.95, 0, 0.55), (1.25, 0, 0.55), 0.07, 0.07)
gd.cyl(p["iron"], (0, 0, 0), 0.06, 2.0, segs=8, axis='X')
drum = gd.flush()
for o in drum:
    o.data.transform(__import__("mathutils").Matrix.Translation((0, DY, DZ)))
an.rigid("drum", (0, DY, DZ), drum)
TRAVEL = ZU - CZ0
def zpos(u):
    def ss(x):
        x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
    if u < 0.15: return 0.0
    if u < 0.5: return ss((u - 0.15) / 0.35)
    if u < 0.65: return 1.0
    return 1.0 - ss((u - 0.65) / 0.35)
def pose(f, ph, out):
    dz = TRAVEL * zpos(ph / (2 * math.pi))
    out["cage"] = {'loc': (0.0, 0.0, dz)}
    out["sheave"] = {'rot': (dz / RS, 0.0, 0.0)}
    out["drum"] = {'rot': (dz / RD, 0.0, 0.0)}
an.pose(pose)
I.wall_lantern(an, root, p, "lamp", (HX + 0.14, SY - HY, 2.6), (1, 0, 0), phase=0.3)
an.build()
I.bone_col(an, root, "lift_floor", "cage", (0, SY, CZ0 + 0.06), (CW, CW, 0.12), p["plank"])   # kafes tabanı: hareketli zemin
I.finish(root, NAME, an, view=(35, 14), zoom=0.85, check_frames=(0, 240, 480, 720))
