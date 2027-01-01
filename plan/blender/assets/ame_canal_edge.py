"""K-1/K0 kanal kenarı modülü (8 m): kanal suyu z=-1,2; rıhtım üstü z=0 (2,4 m yürüme şeridi).
Kaynak: refs/ame/Hidden_Doorway_Technique.png (kaba beton duvar, çatlak, dikey ince borular), Kakashi_at_Amegakure.png
(ıslak taş döşeme), Jiraiya_infiltrates.png (suyla iç içe kent). Plan §7 K-1 "kanallar".
Mantık: kanal duvarı iri beton bloklardan, kanal tabanından (-3) rıhtıma çıkar; üstte kenar taşı; kenarda 0,9 m dikmeler
arasında sarkan zincir (ince çarpışma levhası, merdiven ağzında boşluk); suya inen demir merdiven (dikmeler arası açıklıkta);
bağlama babası + duvardaki halka; duvardan çıkan yağmur suyu borusu kanala döker (köpük halkası); su çizgisinde ıslak
bant + yosun; rıhtım döşemesinde yağmur ızgarası (oluk yolu). Hareket: zincirler sallanır, borudan su akar, ızgara
kapağı yanındaki birikintiye damla. Orijin: modül ortası, rıhtım kenarı y=0, rıhtım üstü z=0 (kanal -Y'de)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

NAME = "ame_canal_edge"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
rnd = random.Random(4)
L = 8.0
ZW = -1.2
BED = -3.0
# ---- duvar: iri beton blok örgü (ön yüz y=0)
K.courses(root, "wall", (0, 0.4, (BED + 0.0) / 2 - 0.15), (L, 0.8, -BED - 0.3), p["conc"], p["conc_dk"], block=(1.6, 0.75), axis='X', jitter=0.03, seed=3)
K.box(root, "wall_col", (0, 0.4, (BED + 0.0) / 2 - 0.15), (L, 0.8, -BED - 0.3), p["conc"]).name = "wall_col-colonly"
det = []
det.append(K.box(root, "cope", (0, 0.45, -0.15), (L, 1.0, 0.3), p["stone_dk"]))
det.append(K.box(root, "wetband", (0, -0.04, ZW + 0.2), (L, 0.04, 0.9), p["wet"]))
KK.moss_strip(root, "moss", (-L / 2, -0.06), (L / 2, -0.06), (0, -1, 0), ZW - 0.3, 0.7, 7, p["moss_dk"], n=16)
# çatlaklar (ince koyu kabarık şeritler)
for k in range(5):
    x = rnd.uniform(-3.5, 3.5); z = rnd.uniform(-2.4, -0.6)
    for j in range(3):
        det.append(K.box(root, "crack%d_%d" % (k, j), (x + j * 0.12, -0.04, z - j * 0.25), (0.03, 0.03, 0.3), p["stain"], rot=(0, rnd.uniform(-0.5, 0.5), 0)))
# ---- rıhtım döşemesi (taşlar) + çarpışma
st = []
for i in range(14):
    for j in range(4):
        x = -L / 2 + (i + 0.5 + (0.5 if j % 2 else 0)) * L / 14
        if x > L / 2 - 0.2:
            continue
        st.append(K.box(root, "pv%d_%d" % (i, j), (x, 1.0 + j * 0.45, -0.04 + rnd.uniform(-0.01, 0.01)), (L / 14 - 0.03, 0.42, 0.08), p["stone_old"]))
K.box(root, "deck_base", (0, 1.8, -0.35), (L, 2.2, 0.55), p["stone_dk"])
K.box(root, "deck_walk", (0, 1.2, -0.05), (L, 2.4, 0.1), p["stone_old"]).name = "deck_walk-colonly"
# yağmur ızgarası (döşemede, oluk kanala çıkar)
GX = 1.6
st.append(K.box(root, "grate_frame", (GX, 1.3, -0.02), (0.7, 0.5, 0.04), p["iron"]))
for k in range(6):
    st.append(K.box(root, "grate_bar%d" % k, (GX - 0.28 + k * 0.112, 1.3, 0.0), (0.04, 0.44, 0.03), p["grate"]))
KK.merge(root, "paving", st)
# ---- dikmeler + sarkan zincirler (merdiven ağzında boşluk: x 2,5..3,7)
posts = [-3.8, -2.2, -0.6, 1.0, 2.5, 3.8]
for k, x in enumerate(posts):
    det.append(K.cyl(root, "post%d" % k, (x, 0.25, 0.45), 0.07, 0.9, p["iron"], segs=8))
    det.append(K.cyl(root, "postcap%d" % k, (x, 0.25, 0.93), 0.1, 0.06, p["iron"], segs=8))
for k in range(len(posts) - 1):
    a, b = posts[k], posts[k + 1]
    if a == 2.5:
        continue
    pa = Vector((a, 0.25, 0.82)); pb = Vector((b, 0.25, 0.82))
    ch = A.chain_links(root, "chain%d" % k, pa, (pa + pb) / 2 + Vector((0, 0, -0.25)), p["iron"])
    ch2 = A.chain_links(root, "chainb%d" % k, (pa + pb) / 2 + Vector((0, 0, -0.25)), pb, p["iron"])
    o = A.merge(root, "chainm%d" % k, [ch, ch2])
    an.sway("chs%d" % k, ((a + b) / 2, 0.25, 0.82), [o], amp=(6.0, 1.0), k=(1, 1), phase=(k * 0.9, 0.0), length=0.3)
    PH.rail_col(root, "chc%d" % k, [(a, 0.25, 0.0), (b, 0.25, 0.0)], h=0.9)
# ---- demir merdiven: kanal suyuna iner (x=3,1), duvara kelepçeli, üstte tutamak kavisleri
LX = 3.15
lad = []
for s in (-0.22, 0.22):
    lad.append(PH.pipe(root, "lr%d" % int(s * 100), (LX + s, -0.12, BED + 0.5), (LX + s, -0.12, 0.0), 0.025, p["iron"], segs=6))
    lad.append(A.tube(root, "lh%d" % int(s * 100), [Vector((LX + s, -0.12, 0.0)), Vector((LX + s, -0.12, 0.6)), Vector((LX + s, 0.2, 1.0)), Vector((LX + s, 0.5, 0.9)), Vector((LX + s, 0.5, 0.0))], 0.025, p["iron"], segs=6))
for k in range(int((-BED - 0.5) / 0.3)):
    z = BED + 0.6 + k * 0.3
    lad.append(PH.pipe(root, "lrung%d" % k, (LX - 0.22, -0.12, z), (LX + 0.22, -0.12, z), 0.018, p["iron"], segs=5))
for z in (-2.2, -0.8):
    for s in (-0.22, 0.22):
        lad.append(PH.beam(root, "lclip%d_%d" % (int(z * 10), int(s * 100)), (LX + s, 0.0, z), (LX + s, -0.12, z), 0.03, 0.03, p["iron"]))
KK.merge(root, "ladder", lad)
# ---- bağlama babası + duvar halkası
det.append(K.cyl(root, "bollard", (-1.4, 0.55, 0.3), 0.16, 0.6, p["iron"], segs=10, r2=0.13))
det.append(K.cyl(root, "bollard_cap", (-1.4, 0.55, 0.64), 0.21, 0.1, p["iron"], segs=10))
PH.pipe(root, "bollc", (-1.4, 0.55, 0.0), (-1.4, 0.55, 0.65), 0.18, p["iron"], segs=6).name = "bollc-colonly"
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.02, major_segments=12, minor_segments=5, location=(-2.9, -0.05, -0.6), rotation=(0, math.pi / 2, 0))
t = bpy.context.object
for c_ in t.users_collection:
    c_.objects.unlink(t)
t.name = "moor_ring"; t.data.materials.append(p["iron"]); K._link(t, root)
det.append(t)
det.append(K.box(root, "moor_plate", (-2.9, -0.02, -0.48), (0.18, 0.04, 0.12), p["iron"]))
# ---- duvardan çıkan yağmur borusu: döşeme ızgarasından gelir, kanala döker
F = AK.Face((0, 0), (0, -1))
AK.elbow(root, "outfall", [(GX, 1.3, -0.3), (GX, 1.3, -0.55), (GX, -0.05, -0.55), (GX, -0.35, -0.55)], 0.13, p, mat=p["apipe_dk"], bend=0.25, segs=10)
det.append(K.box(root, "outfall_stain", (GX, -0.03, -0.95), (0.3, 0.03, 0.7), p["stain"]))
mouth = Vector((GX, -0.4, -0.6))
pts = AK.arc_pts(mouth, (0, -1), 1.0, ZW, n=8)
AK.pour(an, root, "outfall_w", pts, 0.16, 0.05, p, side=(1, 0, 0), nb=3, per_lane=3, k=5, slen=0.18, swid=0.025, lanes=[(-0.04, 1.0), (0.04, 0.9)])
AK.splash(an, root, "outfall_s", (pts[-1].x, pts[-1].y, ZW + 0.012), p, n=3, k=2, r=0.18)
KK.merge(root, "details", det)
KK.water_ctx(NAME, -6, 6, -6, 0.0, z=ZW, bed=BED)
c = PH.ctx_root(NAME)
K.box(c, "_ctx_land", (0, 6.5, -1.5), (14.0, 8.4, 3.0), K.mat("_ctx_land_m", (0.50, 0.50, 0.48)))
_of = K.finish
K.finish = lambda r, n, video=True, views=((35, 22), (-35, 30), (10, 62)), res=(1280, 720): _of(r, n, video=video, views=views, res=res)
an.build()
KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(25, 20), zoom=0.75, aim=(1.0, 0.0, -0.8))
