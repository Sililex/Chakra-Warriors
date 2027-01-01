"""Yamaca oturan tek kayalar (kaya_<biyom>_a/b/c): a iri blok, b yatik ana kaya cikintisi (3-4 ic ice blok), c kucuk kume.
talus_* yar dibindeki DUZ yere yigilir (orijini onde, alti sig), yamacta havada kaliyordu; bunlarin govdesinin yarisindan
cogu topragin altinda, orijin tam ortada: 40 derece yamacta bile alti gorunmez.
Kullanim: blender -b --python kaya_tek.py -- [kumtasi kanyon granit crag bazalt orman buz volkan deniz]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C

KO, YU = dict(cuts=9, sub=1, amp=.10), dict(cuts=4, sub=2, amp=.16)   # koseli, yuvarlak
BIY = {
    "kumtasi": dict(g=(.86, .70, .48), cols=[(.95, .78, .56), (.90, .70, .48), (.98, .85, .66)], r=KO, duz=.55),
    "kanyon": dict(g=(.74, .60, .44), cols=[(.94, .76, .62), (1., .84, .70), (.88, .70, .58)], r=KO, duz=.6),
    "granit": dict(g=(.50, .50, .44), cols=[(.86, .86, .87), (.78, .79, .82), (.92, .91, .89)], r=KO, duz=.9, ust=(.60, .66, .46)),
    "crag": dict(g=(.52, .58, .42), cols=[(.95, .91, .84), (.90, .85, .77)], r=YU, duz=.75, ust=(.60, .72, .44), smooth=True),
    "bazalt": dict(g=(.32, .42, .30), cols=[(.80, .80, .84), (.70, .71, .76)], r=KO, duz=1., ust=(.46, .60, .34)),
    "orman": dict(g=(.36, .48, .28), cols=[(.84, .86, .79), (.76, .79, .73)], r=YU, duz=.7, ust=(.42, .58, .30), smooth=True),
    "buz": dict(g=(.86, .90, .94), cols=[(.80, .88, .95), (.72, .82, .90)], r=KO, duz=.85, ust=(.97, .98, 1.)),
    "volkan": dict(g=(.30, .28, .27), cols=[(.72, .68, .67), (.62, .59, .59)], r=KO, duz=.75),
    "deniz": dict(g=(.62, .60, .52), cols=[(.84, .85, .84), (.76, .78, .79)], r=YU, duz=.6, smooth=True),
}


def blok(dims, R, yuvarlak, katman):   # kutuya yakin kure -> duzlem kesikleri -> yassi tepe; alt kisim asagi uzatilir (gomulu kok)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); se = R.uniform(0, 99); us = .78 if yuvarlak else .5
    for v in bm.verts:
        n = v.co.normalized(); q = Vector([math.copysign(abs(t) ** us, t) for t in n]); v.co = q * (1 + (.2 if yuvarlak else .12) * noise.noise(n * 1.6 + Vector((se, 0, 0))) + .05 * noise.noise(n * 4.5 + Vector((0, se, 0))))
    kes = [(Vector((R.uniform(-.14, .14), R.uniform(-.14, .14), 1)), R.uniform(.74, .86))] + [(Vector((math.cos(t), math.sin(t), R.uniform(-.05, .75))), R.uniform(.72, .98)) for t in [R.uniform(0, 1.) + k * 6.28 / 7 for k in range(3 if yuvarlak else 7)]]
    for d, u in kes:
        d = d.normalized(); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=d * u, plane_no=d, clear_outer=True); e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
        if e: bmesh.ops.holes_fill(bm, edges=e)
    for v in bm.verts:
        if katman: v.co.xy *= 1 - .07 * (math.sin(v.co.z * 9. + se) > .2)   # tortul katman girintisi
        z = v.co.z; g = 1 + .22 * max(0., .35 - z); v.co.x *= g; v.co.y *= g; v.co.x *= dims[0] / 2; v.co.y *= dims[1] / 2; v.co.z = z * dims[2] * .95 if z > -.1 else -.095 * dims[2] + (z + .1) * dims[2] * 1.9
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.dissolve_limit(bm, angle_limit=.09 if not yuvarlak else .03, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def yap(b, tur):
    B = BIY[b]; name = "kaya_%s_%s" % (b, tur); K.reset(); K.mat("_ground", B["g"]); root = K.root(name); R = random.Random(name)
    m = F.tex_vc_mat("M_" + name, "flora_rock" if B.get("smooth") else "flora_rock_streak", (1., 1., 1.), normal=False); yon = R.uniform(-.35, .35)
    if tur == "a": L = [(0, 0, 6.2, 0)]
    elif tur == "b": L = [(0, 0, 7.5, 0), (4.2, 1.0, 5.6, .12), (-4.4, .6, 5.0, -.1), (1.2, -3.0, 3.6, .2)]
    else: L = [(0, 0, 3.4, 0), (2.5, .7, 2.3, .5), (-1.9, 1.5, 1.8, .9), (.4, -2.2, 1.4, 1.6)]
    for i, (x, y, s, d) in enumerate(L):
        col = B["cols"][i % len(B["cols"])]; ust = B.get("ust")

        def fn(c, n, col=col):
            cc = ust if ust is not None and n.z > .7 and noise.noise(c * .55) > -.12 else col
            return (0, C.mul(cc, C.shade_soft(n) if B.get("smooth") else C.shade(n)))
        dz = s * B["duz"] * R.uniform(.62, .8); dims = (s * R.uniform(1.0, 1.35), s * R.uniform(.75, 1.), dz)
        bm = blok(dims, R, B.get("smooth", False), b in ("kumtasi", "kanyon"))
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(yon + d, 3, 'Z') @ Matrix.Rotation(R.uniform(-.16, .16), 3, 'X') @ Matrix.Rotation(R.uniform(-.12, .12), 3, 'Y'), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(x, y, 0), verts=bm.verts)
        F.bm_obj(root, "%s_%d" % (name, i), bm, [m], fn, tile=3.2, smooth=B.get("smooth", False), suffix="-col")
    C.finish(root, name, views=((20, 18), (-60, 25)))


ar = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (ar or list(BIY)):
    for t in "abc": yap(v, t)
print("KAYA_OK")
