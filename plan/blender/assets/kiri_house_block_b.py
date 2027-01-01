"""Kiri ev bloğu B (B-Ki1 varyantı): 2 katlı geniş gri-mavi sıva tambur, damında ince uzun tuğla silindir kule yükselir;
kulenin yanına demir payandalarla asılı kutu oda (çıkma) yığılmış. Tambur damı korkuluklu teras: yeşil kiremit harpuşta,
çatı bahçesi, su deposu, çamaşır ipi. Depodan çıkan 30 cm boru kule duvarına girer (iki ucu bağlı). Çıkmanın gider borusu
tambur dışından iner, dipte ızgara üstünde açık ağızdan damlar; kule tacının yağmur borusu terastaki ızgaraya damlar.
Kaynak: köyler/Current_Kirigakure.webp + refs/kiri/Kirigakure.png (alçak geniş tambur + arkasında yüksek silindir,
taç halkası, çatı bahçesi), DUNYA_PLANI §4.4 B-Ki1. Orijin = ön kapı önü, cephe -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_house_block_b"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)

FH = 3.2
DX, DY, DR, DZ = 0.0, 4.5, 4.5, 2 * FH          # alçak tambur
TX, TY, TR, TZ = 1.3, 5.7, 2.4, 17.6             # yüksek kule
# ---------------- tambur
KK.drum(root, "drum", DX, DY, DR, 0.0, DZ, p["plaster"])
KK.ring(root, "d_plinth", DX, DY, DR - 0.05, DR + 0.12, 0.0, 0.4, p["stone_dk"], col=True)
KK.ring(root, "d_band", DX, DY, DR - 0.05, DR + 0.1, FH - 0.08, FH + 0.1, p["plaster_dk"])
KK.ring(root, "d_par", DX, DY, DR - 0.25, DR, DZ, DZ + 0.75, p["plaster_dk"], col=True)
KK.ring(root, "d_cope", DX, DY, DR - 0.32, DR + 0.14, DZ + 0.75, DZ + 0.87, p["roof"])
def dskip(a):
    return abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) < 0.32
KK.slit_windows(root, "d_win", DX, DY, DR, (1.8, FH + 1.7), 16, 1.0, 0.55, p, a0=0.1, skip=dskip)
KK.door(root, "door", DX, DY - DR, 0.0, 0.0, p, w=1.2)
# ---------------- kule (tamburun damından yükselir)
KK.drum(root, "tower", TX, TY, TR, DZ - 0.2, TZ, p["brick"])
crown, fz = KK.tile_crown(root, "t_crown", TX, TY, TR, TZ, p, over=0.45, inner=0.4)
KK.bushes(root, "t_garden", TX, TY, fz, 1.1, 6, 11, p, size=(0.7, 1.2))
def tskip(a):
    return abs((a - math.pi * 0.75 + math.pi) % (2 * math.pi) - math.pi) < 0.6 or abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.25
KK.slit_windows(root, "t_win", TX, TY, TR, [DZ + 1.6 + 1.6 * i for i in range(7)], 10, 0.7, 0.3, p, a0=0.2, skip=tskip)
KK.door(root, "tdoor", TX + TR * math.cos(-1.9), TY + TR * math.sin(-1.9), DZ, -1.9 + math.pi / 2, p, w=0.9, h=2.1)
# ---------------- asılı çıkma oda (kulenin sol-arka yanına, demir payandalı)
ang = math.pi * 0.75
ux, uy = math.cos(ang), math.sin(ang)
cx, cy = TX + (TR + 1.3) * ux, TY + (TR + 1.3) * uy
AZ0, AZ1 = 10.0, 12.8
K.box(root, "annex", (cx, cy, (AZ0 + AZ1) / 2), (3.2, 3.0, AZ1 - AZ0), p["plaster"], col=True, rot=(0, 0, ang))
K.box(root, "annex_cope", (cx, cy, AZ1 + 0.06), (3.5, 3.3, 0.12), p["roof"], col=True, rot=(0, 0, ang))
K.box(root, "annex_floor", (cx, cy, AZ0 - 0.08), (3.4, 3.2, 0.16), p["plaster_dk"], rot=(0, 0, ang))
tx_, ty_ = -uy, ux
for s in (-1, 1):
    top = Vector((cx + ux * 1.3 + tx_ * s * 1.2, cy + uy * 1.3 + ty_ * s * 1.2, AZ0 - 0.1))
    bot = Vector((TX + ux * TR * 0.98 + tx_ * s * 1.0, TY + uy * TR * 0.98 + ty_ * s * 1.0, AZ0 - 2.6))
    PH.beam(root, "strut%d" % s, bot, top, 0.12, 0.12, p["iron"])
    PH.beam(root, "joist%d" % s, Vector((TX + ux * TR * 0.98 + tx_ * s * 1.0, TY + uy * TR * 0.98 + ty_ * s * 1.0, AZ0 - 0.2)), top + Vector((0, 0, -0.1)), 0.12, 0.14, p["iron"])
# çıkma pencereleri (dış yüz)
wo = []
for s in (-0.8, 0.8):
    c = Vector((cx + ux * 1.5 + tx_ * s, cy + uy * 1.5 + ty_ * s, (AZ0 + AZ1) / 2 + 0.2))
    wo.append(K.box(root, "aw%d" % int(s * 10), c, (0.14, 0.9, 0.8), p["glass"], rot=(0, 0, ang)))
KK.merge(root, "annex_win", wo)
# çıkma gideri: alt döşemeden tambur dışına, yere iner
gp0 = Vector((cx + tx_ * 1.0, cy + ty_ * 1.0, AZ0 - 0.15))
ga = math.atan2(gp0.y - DY, gp0.x - DX)
gr = DR + 0.35
g1 = Vector((DX + gr * math.cos(ga), DY + gr * math.sin(ga), 0))
drain = [(gp0.x, gp0.y, AZ0 - 0.15), (gp0.x, gp0.y, AZ0 - 0.8), (g1.x, g1.y, AZ0 - 0.8), (g1.x, g1.y, 0.7)]
KK.elbow_pipe(root, "pipe_drain", drain, 0.09, p, bend=0.3)
for z in (2.0, 4.5):
    KK.wall_bracket(root, "pd_br%d" % int(z * 10), (DX + DR * math.cos(ga), DY + DR * math.sin(ga), z), (math.cos(ga), math.sin(ga), 0), 0.09, p)
K.box(root, "grate_d", (g1.x, g1.y, 0.02), (0.5, 0.5, 0.04), p["iron"])
dr.add((g1.x, g1.y, 0.68), 0.04, n=2, k=3, phase=0.0)
# ---------------- teras: depo + ana boru (depodan kule duvarına) + bahçe + çamaşır
WX, WY = -2.4, 2.2
zb, zt = KK.tank(root, "tank", WX, WY, DZ, 0.75, 1.3, p, legs=0.6)
pz = zb + 0.35
ea = math.atan2(WY + 0.0 - TY, WX + 1.6 - TX)
main = [(WX + 0.75, WY, pz), (WX + 1.8, WY, pz), (WX + 1.8, WY, DZ + 2.2), (TX + (TR + 0.05) * math.cos(-2.2), TY + (TR + 0.05) * math.sin(-2.2), DZ + 2.2)]
KK.elbow_pipe(root, "pipe_main", main, 0.15, p)
mp = Vector(main[-1])
PH.pipe(root, "pm_collar", mp - Vector((math.cos(-2.2), math.sin(-2.2), 0)) * 0.15, mp + Vector((math.cos(-2.2), math.sin(-2.2), 0)) * 0.12, 0.22, p["stone_dk"], segs=12)
PH.pipe(root, "pm_leg", (WX + 1.8, WY, DZ), (WX + 1.8, WY, DZ + 2.0), 0.05, p["iron"], segs=6)
# depoya su: kule tacının yağmur borusu terastaki ızgaraya damlar (depoya doldurma hunisi yanında)
ra = -1.2
rx, ry = TX + (TR + 0.22) * math.cos(ra), TY + (TR + 0.22) * math.sin(ra)
rain = [(rx, ry, TZ - 0.05), (rx, ry, DZ + 0.8), (rx + 0.3 * math.cos(ra), ry + 0.3 * math.sin(ra), DZ + 0.6)]
KK.elbow_pipe(root, "pipe_rain", rain, 0.08, p, bend=0.25)
for z in (9.0, 12.0, 15.0):
    KK.wall_bracket(root, "pr_br%d" % int(z), (TX + TR * math.cos(ra), TY + TR * math.sin(ra), z), (math.cos(ra), math.sin(ra), 0), 0.08, p)
mx, my = rx + 0.38 * math.cos(ra), ry + 0.38 * math.sin(ra)
K.box(root, "grate_t", (mx, my, DZ + 0.02), (0.45, 0.45, 0.04), p["iron"])
dr.add((mx, my, DZ + 0.53), DZ + 0.04, n=2, k=3, phase=0.5)
KK.bushes(root, "d_garden", -2.0, 5.6, DZ, 1.2, 6, 5, p, size=(0.7, 1.1))
# çamaşır ipi: parapet direği -> kule duvarı kancası
la = Vector((-3.4, 3.6, DZ + 2.0)); lb = Vector((TX + (TR + 0.05) * math.cos(3.6), TY + (TR + 0.05) * math.sin(3.6), DZ + 2.0))
PH.pipe(root, "lpole", (la.x, la.y, DZ), la, 0.03, p["iron"], segs=6)
rope, rpts = A.sag_rope(root, "lrope", la, lb, 0.1, 0.008, p["rope"], n=16, segs=5)
d = (lb - la)
for i, (t, w, h, m) in enumerate(((0.3, 0.8, 0.7, p["cloth_w"]), (0.62, 0.6, 0.9, p["cloth_teal"]))):
    c = la + d * t
    c.z -= 0.1 * 4 * t * (1 - t) + 0.01
    u = d.normalized()
    cl = A.cloth(root, "laundry%d" % i, w, h, 6, 6, [m], origin=(0, 0, 0), thick=0.008)
    cl.rotation_euler = (0, 0, math.atan2(u.y, u.x)); cl.location = c
    bpy.context.view_layer.update()
    an.sheet("ln%d" % i, cl, c - u * w / 2, c + u * w / 2, h, cols=2, nseg=3, amp=9.0, k=1 + i, lag=0.7)
# kapı feneri
hook = PH.bracket(root, "lbr", (0.95, DY - DR + 0.12, 2.75), (0, -1, 0), p["iron"], reach=0.5)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.2)
# ---------------- yosun
KK.moss_skirt(root, "moss_d", DX, DY, DR + 0.12, 0.0, 1.5, 5, p["moss"])
KK.moss_skirt(root, "moss_t", TX, TY, TR, DZ - 0.05, 0.7, 8, p["moss_dk"])

an.build()
KK.finish(root, NAME, an, view=(30, 15), zoom=0.75)
