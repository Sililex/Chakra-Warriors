"""Yağmur oluğu + iniş borusu modülü (6 m saçak): yarım yuvarlak sac oluk saçak tahtasına askılarla asılı, %1 eğimle
x=+6 ucundaki çıkış ağzına akar, iniş borusu duvara kelepçeli iner, alttaki dirsek ağzından (pabuç) su döşemedeki yağmur
ızgarasına dökülür. Bir ek yerinden damla sızar.
Kaynak: refs/ame/Hidden_Doorway_Technique.png + Amegakure.png (duvar boyunca inen ince borular), Team_25 (sürekli yağmur).
Plan §7 Atmosfer (durmayan yağmur), görev "kanal kenarı + yağmur olukları — oluktan su akar". Mantık: oluk -> çıkış ağzı ->
iniş borusu -> pabuç -> ızgara; oluk çatı saçağının altında (bağlam: duvar + çatı kenarı, glb dışı). Hareket: oluk içinde
akan su çizgileri, pabuçtan dökülen su + halka, ek yerinden damla. Orijin: duvar dibi (y=0 duvar yüzü), x=0 oluk başı."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

NAME = "ame_rain_gutter"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
L = 6.0
ZG0 = 3.1                 # oluk başı (x=0) üst kenarı
SL = 0.01
YG = -0.28                # oluk ekseni (duvardan dışarı)
RG = 0.09


def zg(x):
    return ZG0 - SL * x


# ---- yarım yuvarlak oluk (sac kalınlıklı kabuk) + uç kapak + kıvrık ağız kenarı
bm = bmesh.new()
nseg, nx = 10, 12
rings = []
for i in range(nx + 1):
    x = L * i / nx
    ring = []
    for k in range(nseg + 1):
        a = math.pi * k / nseg       # 0..pi: alt yarım çember
        for rr in (RG, RG - 0.006):
            ring.append(None)
    rings.append(ring)
rows_o, rows_i = [], []
for i in range(nx + 1):
    x = L * i / nx; zc = zg(x)
    rows_o.append([bm.verts.new((x, YG + RG * math.cos(math.pi * k / nseg), zc - RG * math.sin(math.pi * k / nseg))) for k in range(nseg + 1)])
    rows_i.append([bm.verts.new((x, YG + (RG - 0.006) * math.cos(math.pi * k / nseg), zc - (RG - 0.006) * math.sin(math.pi * k / nseg))) for k in range(nseg + 1)])
for i in range(nx):
    for k in range(nseg):
        bm.faces.new([rows_o[i][k], rows_o[i + 1][k], rows_o[i + 1][k + 1], rows_o[i][k + 1]])
        bm.faces.new([rows_i[i][k + 1], rows_i[i + 1][k + 1], rows_i[i + 1][k], rows_i[i][k]])
    for k in (0, nseg):
        bm.faces.new([rows_o[i][k], rows_i[i][k], rows_i[i + 1][k], rows_o[i + 1][k]])
for i in (0, nx):
    bm.faces.new(rows_o[i] + rows_i[i][::-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
K.mesh_obj(root, "gutter", bm, p["apipe_gray"], smooth=True)
det = []
det.append(PH.pipe(root, "bead", (0, YG - RG, zg(0)), (L, YG - RG, zg(L)), 0.012, p["apipe_gray"], segs=6))
# ek yeri bileziği (x=3) + askılar (her 0,75 m: saçak tahtasından oluğu saran lama)
det.append(PH.pipe(root, "joint", (2.95, YG, zg(2.95) - 0.01), (3.05, YG, zg(3.05) - 0.01), RG + 0.01, p["apipe_dk"], segs=12))
for k in range(9):
    x = 0.2 + k * 0.7
    pts = [Vector((x, -0.06, zg(x) + 0.02)), Vector((x, YG + RG + 0.02, zg(x) + 0.02))] + \
          [Vector((x, YG + (RG + 0.012) * math.cos(math.pi * j / 6), zg(x) - (RG + 0.012) * math.sin(math.pi * j / 6))) for j in range(7)]
    det.append(A.tube(root, "hanger%d" % k, pts, 0.008, p["iron"], segs=4))
# saçak tahtası (askıların vidalandığı alın tahtası; çatı kenarının altında)
det.append(K.box(root, "fascia", (L / 2, -0.04, ZG0 + 0.06), (L + 0.3, 0.06, 0.3), p["wood_wet"]))
# ---- çıkış ağzı + iniş borusu (duvara kelepçeli) + pabuç
XD = L - 0.25
RD = 0.055
det.append(K.cyl(root, "outlet", (XD, YG, zg(XD) - RG - 0.04), RD + 0.015, 0.12, p["apipe_gray"], segs=10))
AK.elbow(root, "downpipe", [(XD, YG, zg(XD) - RG - 0.08), (XD, YG, zg(XD) - 0.45), (XD, -0.09, zg(XD) - 0.75), (XD, -0.09, 0.45), (XD, -0.4, 0.22)],
         RD, p, mat=p["apipe_gray"], bend=0.12, segs=10)
for z in (0.9, 1.7, 2.4):
    det.append(PH.pipe(root, "dclip%d" % int(z * 10), (XD, -0.09, z - 0.03), (XD, -0.09, z + 0.03), RD + 0.015, p["iron"], segs=10))
    det.append(K.box(root, "dclipw%d" % int(z * 10), (XD, -0.02, z), (0.12, 0.05, 0.05), p["iron"]))
# ---- döşemedeki yağmur ızgarası (pabucun önünde) + birikinti
GX, GY = XD, -0.75
det.append(K.box(root, "gframe", (GX, GY, 0.0), (0.55, 0.55, 0.04), p["iron"]))
for k in range(5):
    det.append(K.box(root, "gbar%d" % k, (GX - 0.2 + k * 0.1, GY, 0.02), (0.035, 0.48, 0.025), p["grate"]))
det.append(K.box(root, "gpit", (GX, GY, -0.1), (0.48, 0.48, 0.18), p["win_dark"]))
KK.merge(root, "details", det)
# ---- su: oluk içinde ince su şeridi + akış çizgileri; pabuçtan dökülen su; ek yerinden damla
wb = bmesh.new()
wv = []
for i in range(nx + 1):
    x = L * i / nx
    wv.append((wb.verts.new((x, YG - RG * 0.62, zg(x) - RG * 0.78)), wb.verts.new((x, YG + RG * 0.62, zg(x) - RG * 0.78))))
for i in range(nx):
    wb.faces.new([wv[i][0], wv[i + 1][0], wv[i + 1][1], wv[i][1]])
K.mesh_obj(root, "gutter_water", wb, p["water"])
AK.flow_on(an, root, "gflow", [(0.2, YG, zg(0.2) - RG * 0.78), (XD, YG, zg(XD) - RG * 0.78)], p, [(-0.03, 1.0), (0.03, 0.8)],
           per_lane=4, k=3, slen=0.2, swid=0.02, lift=0.003, side=(0, 1, 0))
mouth = Vector((XD, -0.44, 0.2))
pts = AK.arc_pts(mouth, (0, -1), 0.9, 0.02, n=7)
AK.pour(an, root, "shoe_w", pts, 0.08, 0.03, p, side=(1, 0, 0), nb=3, per_lane=3, k=6, slen=0.1, swid=0.018, lanes=[(-0.015, 1.0), (0.015, 0.9)])
AK.splash(an, root, "shoe_s", (pts[-1].x, pts[-1].y, 0.03), p, n=3, k=3, r=0.09)
dr = KK.Drips(an, p)
dr.add((3.0, YG, zg(3.0) - RG - 0.03), 0.0, n=2, k=2, r=0.022)
# bağlam: duvar + çatı kenarı + zemin döşemesi (glb dışı)
c = PH.ctx_root(NAME)
K.box(c, "_ctx_wall", (L / 2, 0.6, 1.7), (L + 1.0, 1.2, 3.4), p["conc"])
K.box(c, "_ctx_roof", (L / 2, 0.3, ZG0 + 0.35), (L + 1.0, 1.4, 0.12), p["tin"], rot=(-0.25, 0, 0))
K.box(c, "_ctx_ground", (L / 2, -1.2, -0.06), (L + 2.0, 2.6, 0.1), p["stone_old"])
_of = K.finish
K.finish = lambda r, n, video=True, views=((-30, 15), (30, 28), (5, 65)), res=(1280, 720): _of(r, n, video=video, views=views, res=res)
an.build()
KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(-30, 12), zoom=0.55, aim=(XD - 0.3, -0.4, 0.8))
