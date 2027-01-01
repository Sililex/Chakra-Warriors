"""Moloz / talus setleri (talus_<biyom>): yar dibine yığılan 7 kopmuş blok, büyükten küçüğe yelpaze. Her blok ayrı nesne
(talus_<biyom>_<n>-col; yerleştirici tek tek de alabilir), çarpışma = kendi şekli, üstlerine çıkılır.
Biyom: yar / mağara modülleriyle aynı kaya dili ve renkleri:
canyon (kızıl-okr katmanlı, katman çizgili köşeli blok), granite (keskin köşeli gri levha blok), crag (yuvarlak aşınmış
açık bej), basalt (kırık altıgen sütun parçaları, yosunlu), forest (yuvarlak yosun sırtlı gri-yeşil), ice (köşeli mavi
buz parçaları), volcanic (siyah gözenekli köşeli lav taşı), sea (yuvarlak ıslak koyu kıyı taşı, midye bandı).
Orijin: yar dibi (y=0 yar yüzü, yığın -Y'ye, yani yarın önüne yayılır).
Kullanım: blender -b --python talus.py -- [canyon granite crag basalt forest ice volcanic sea]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

V = Vector
BIOMES = {
    "canyon": dict(ground=(0.80, 0.62, 0.42), cols=[(0.80, 0.44, 0.30), (0.92, 0.64, 0.44), (0.99, 0.82, 0.70)], rock=dict(cuts=8, sub=1, amp=0.10)),
    "granite": dict(ground=(0.50, 0.50, 0.44), cols=[(0.92, 0.92, 0.94), (0.84, 0.87, 0.95)], rock=dict(cuts=10, sub=1, amp=0.06)),
    "crag": dict(ground=(0.52, 0.58, 0.42), cols=[(0.97, 0.93, 0.86), (0.94, 0.88, 0.79)], rock=dict(cuts=2, sub=3, amp=0.14), smooth=True),
    "basalt": dict(ground=(0.32, 0.42, 0.30), cols=[(0.66, 0.68, 0.78), (0.60, 0.62, 0.72)]),
    "forest": dict(ground=(0.36, 0.48, 0.28), cols=[(0.66, 0.70, 0.64), (0.60, 0.64, 0.60)], rock=dict(cuts=4, sub=2, amp=0.16), smooth=True),
    "ice": dict(ground=(0.86, 0.90, 0.94), cols=[(0.80, 0.92, 1.0), (0.70, 0.86, 0.98)], rock=dict(cuts=9, sub=1, amp=0.05)),
    "volcanic": dict(ground=(0.30, 0.28, 0.27), cols=[(0.50, 0.47, 0.48), (0.42, 0.40, 0.42)], rock=dict(cuts=9, sub=2, amp=0.2)),
    "sea": dict(ground=(0.62, 0.60, 0.52), cols=[(0.66, 0.68, 0.70), (0.58, 0.62, 0.66)], rock=dict(cuts=4, sub=2, amp=0.15), smooth=True),
}
TOPS = {"forest": (0.42, 0.60, 0.30), "basalt": (0.46, 0.62, 0.32), "ice": (0.97, 0.98, 1.0), "crag": (0.62, 0.76, 0.46)}


def build(b):
    B = BIOMES[b]
    name = "talus_" + b
    K.reset()
    K.mat("_ground", B["ground"])
    root = K.root(name)
    rnd = random.Random(sum(map(ord, b)))
    if b == "ice":
        m = F.vc_only_mat("M_talus_ice", (1.0, 1.0, 1.0), rough=0.25)
    else:
        m = F.tex_vc_mat("M_talus_" + b, "flora_rock_streak" if b in ("canyon", "granite", "basalt", "volcanic") else "flora_rock",
                         (1.0, 1.0, 1.0), normal=False)
    sizes = [5.5, 4.2, 3.4, 2.6, 2.0, 1.5, 1.1]
    placed = []
    for i, s in enumerate(sizes):
        for _ in range(40):          # yelpaze: büyükler yar dibine yakın, küçükler önde dağınık
            x = rnd.uniform(-9, 9) * (0.5 + 0.5 * i / 6)
            y = -s * 0.5 - rnd.uniform(0.0, 2.0) - i * 0.9
            if all((V((x, y)) - V((px, py))).length > (s + ps) * 0.42 for px, py, ps in placed):
                break
        placed.append((x, y, s))
        col = B["cols"][i % len(B["cols"])]
        top = TOPS.get(b)

        def fn(c, n, col=col, top=top, base_z=0.0, s=s):
            cc = col
            if top is not None and n.z > 0.62 and (b != "forest" or noise.noise(c * 0.8) > -0.3):
                cc = top
            if b == "sea" and c.z < s * 0.12:
                cc = C.mixc(cc, (0.30, 0.34, 0.32), 0.6)
            if b == "volcanic":
                cc = C.mul(cc, 0.85 if noise.noise(c * 2.2) > 0.3 else 1.0)
            sh = C.shade_soft(n) if B.get("smooth") else (C.shade(n, up=1.05, hi=1.0, mid=0.9, lo=0.8, down=0.78) if b == "ice" else C.shade(n))
            return (0, C.mul(cc, sh))
        nm = "%s_%d" % (name, i)
        if b == "basalt":
            bm = bmesh.new()
            r = s * 0.28; L = s * rnd.uniform(1.0, 1.6)
            C.hex_prism(bm, (0, 0), r, -L / 2, L / 2, top_tilt=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)))
            if i < 3:   # büyük olanlar dik / yarı dik, yanında kırık ikinci parça
                C.hex_prism(bm, (r * 1.75, 0.2), r * 0.95, -L / 2, L / 2 - rnd.uniform(0.5, 1.5), rot=0.1)
            ang = rnd.uniform(0.2, 1.4) if i >= 2 else rnd.uniform(0.0, 0.35)
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'), verts=bm.verts)
            zmin = min(v.co.z for v in bm.verts)
            bmesh.ops.translate(bm, vec=(0, 0, -zmin - r * 0.3), verts=bm.verts)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            F.bm_obj(root, nm, bm, [m], fn, tile=3.0, suffix="-col", loc=(x, y, 0), rot_z=rnd.uniform(0, 6.3))
        elif b in ("granite", "ice"):
            gr = b == "granite"
            bm = C.spire_bm(s * 0.62, s * (rnd.uniform(0.45, 0.7) if gr else rnd.uniform(0.7, 1.1)), rnd.randrange(999),
                            segs=rnd.choice((4, 5)) if gr else rnd.choice((4, 5, 6)), rings=2 if not gr else 3,
                            bury=s * 0.15, chips=2, flat_top=1.0 if (gr or rnd.random() < 0.5) else 0.0,
                            apex_off=(rnd.uniform(-0.3, 0.3) * s, rnd.uniform(-0.3, 0.3) * s))
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(-0.35, 0.35), 3, 'X'), verts=bm.verts)
            F.bm_obj(root, nm, bm, [m], fn, tile=3.0, suffix="-col", loc=(x, y, 0), rot_z=rnd.uniform(0, 6.3))
        else:
            r = B["rock"]
            dims = (s * rnd.uniform(1.0, 1.4), s * rnd.uniform(0.8, 1.1), s * rnd.uniform(0.55, 0.85))
            C.rock_piece(root, nm, dims, rnd.randrange(999), (x, y, 0), rnd.uniform(0, 6.3), m, fn, cuts=r["cuts"], sub=r["sub"],
                         amp=r["amp"], flare=1.15, bury=0.15, smooth=B.get("smooth", False), tile=3.0)
    C.finish(root, name, views=((20, 18), (-60, 25), (5, 60)))


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or list(BIOMES)):
    build(v)
