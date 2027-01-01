"""Dev granit kütleleri (10_ASSET_LISTESI N "kaya: dev granit kütle"; 01_HARITA §4 Toprak/1-2 granit iğne vadisi, kurak taşlık
yayla). Var olan flora_granit (insan boyu kaya) / iwa_rock_spire (sivri iğne) ile aynı değil: bu, 20-40 m'lik yuvarlak omuzlu
granit tepe kütleleri (tor / inselberg): birbirine yaslanmış dev bloklar, aralarında dikey eklem yarıkları, üstte kabuk gibi
soyulan yatay levhalar (exfoliation), yarıklarda cılız çam ve ot.
Kaynak: refs/cw04/flora/Land_of_Earth__*.png (Toprak ülkesi: açık gri-bej kaya kütleleri, geniş düz cel yüzler, net kenar)
+ gerçek granit tor biçimi.
Yapı: 4-6 parça F.rock_bm (az gürültü, geniş taban, kesik düz yüzler) üst üste / yan yana; tepede yassı soyulma levhası;
yüz başına cel ton (CK.shade_facet) x bio_rock_granite. Çarpışma = her blok kendi şekli (-col; üstüne tırmanılır).
LOD1 = aynı bloklar az alt bölümle (_lod1). Yarık çamları ve ot kümeleri (bush) sallanır.
granite_mass_a: 24 m yuvarlak tor, 5 blok.  granite_mass_b: 40 m geniş kütle, yarık ortasından iki tepe.
Kullanım: blender -b --python granite_mass.py -- [a b]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector as V, Matrix, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _cliff_kit as CK
import _biome_kit as B
K._cam = CK._cam_fit

GRANITE = (0.95, 0.90, 0.84); LICHEN = (0.78, 0.80, 0.60); DARK = (0.72, 0.66, 0.60)


def rock_fn(c, n):
    tone = CK.shade_facet(n, up=1.08, down=0.66)
    col = GRANITE
    if n.z > 0.7:
        col = CK.mixc(GRANITE, LICHEN, 0.45 + 0.3 * noise.noise(c * 0.1))
    elif c.z < 1.2:
        col = DARK
    return (0, CK.mul(col, tone))


SPECS = {
    "a": dict(seed=1401, blocks=[((0, 0, 0), (26, 22, 15), 0.0), ((-2, 1, 11), (17, 15, 11), 0.4), ((3, -2, 18), (10, 9, 7), 1.0),
                                 ((10, 6, 2), (11, 9, 7), 0.8), ((-11, -5, 1), (9, 8, 6), 2.0)],
              slab=((1, -1, 21.5), (8, 7, 1.6)), plants=10),
    "b": dict(seed=1411, blocks=[((0, 0, 0), (44, 30, 18), 0.0), ((-10, 2, 14), (20, 18, 18), 0.3), ((11, -2, 13), (18, 16, 22), 1.2),
                                 ((12, -1, 27.5), (11, 9, 10), 0.7), ((-11, 3, 25.5), (12, 10, 8), 2.4), ((22, 10, 1), (12, 10, 8), 1.6),
                                 ((-22, -8, 1), (13, 11, 7), 0.9)],
              slab=((-11, 3, 31.0), (8, 6, 1.4)), plants=14),
}


def build(v):
    sp = SPECS[v]
    name = "granite_mass_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_rock = F.tex_vc_mat("M_rock_granite", "bio_rock_granite", (1, 1, 1))
    m_pine = N.vc_mat("M_granite_pine", (1, 1, 1), two_sided=False)
    m_leaf = F.leaf_mat("M_leaf_granite", "flora_leaf_pine2")
    tops = []
    for bi, (loc, size, rz) in enumerate(sp["blocks"]):
        for lod in (0, 1):
            bm = F.rock_bm(size, sp["seed"] + bi * 7, cuts=8, sub=3 if lod == 0 else 1, amp=0.10, lip=0.04, flare=1.12, bury=0.10,
                           nscale=1.2, cut_lo=0.78, cut_hi=0.94)
            o = F.bm_obj(P.root, "%s_b%d%s" % (name, bi, "_lod1" if lod else ""), bm, [m_rock], rock_fn, tile=10.0, loc=loc, rot_z=rz,
                         suffix="-col" if lod == 0 else "")
            if lod:
                o.hide_render = True
        tops.append((V(loc), V(size), rz))
    # soyulma levhası (yassı kaya kabuğu)
    c, s = sp["slab"]
    bm = F.rock_bm(s, sp["seed"] + 99, cuts=6, sub=2, amp=0.06, lip=0.0, flare=1.0, bury=0.0, nscale=1.0)
    F.bm_obj(P.root, name + "_slab", bm, [m_rock], rock_fn, tile=10.0, loc=c, rot_z=0.3, suffix="-col")
    # bitkiler: blokların birleştiği yükseklikte (yarık ağzı) çam / ot kümesi
    lumps = []
    bvh = CK.bvh_of([o for o in P.root.children if o.type == 'MESH' and o.name.endswith("-col")])
    placed = 0; tries = 0
    lo = V((min(l.x - s_.x / 2 for l, s_, _ in tops), min(l.y - s_.y / 2 for l, s_, _ in tops), 0))
    hi = V((max(l.x + s_.x / 2 for l, s_, _ in tops), max(l.y + s_.y / 2 for l, s_, _ in tops), 0))
    while placed < sp["plants"] and tries < 400:
        tries += 1
        x = rnd.uniform(lo.x, hi.x); y = rnd.uniform(lo.y, hi.y)
        hit = CK.ray_down(bvh, x, y, 80.0)
        if not hit or hit[0] is None:
            continue
        p, n = hit[0], hit[1]
        if n.z < 0.75 or p.z < 3.0:
            continue
        h = rnd.uniform(3.0, 6.5)
        if placed % 2 == 0:
            CK.pine_small(P.root, "%s_pine%d" % (name, placed), tuple(p - V((0, 0, 0.3))), h, rnd, m_pine,
                          lean=V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * h * 0.2)
        else:
            bn = "bush%d" % placed
            P.bone(bn, p, p + V((0, 0, 1.5)), "root", "bush")
            rr = rnd.uniform(1.0, 1.8)
            lumps.append((p + V((0, 0, rr * 0.35)), (rr, rr, rr * 0.55), bn))
        placed += 1
    if lumps:
        B.leaves(P, lumps, 0, card=1.2, card_f=0.6, dens=1.2, tones=(1.0, 0.72, 0.5), dark_lo=0.85, flat_bottom=0.4,
                 tint=(0.85, 0.95, 0.75))
    big = sp["blocks"][0]
    return P.finish([m_leaf, m_pine], {"bush": 1.4},
                    closeups=[(V((0, 0, big[1][2] * 0.6)), (big[1][0] * 0.9, -big[1][1] * 1.2, -big[1][2] * 0.4), "foot", 28)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)
