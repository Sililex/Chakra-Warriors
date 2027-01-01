"""Kiri karst iğneleri (01_HARITA §4 Su/2 "Karst iğneleri"; 10_ASSET_LISTESI N "kaya iğnesi (Kiri kendi türü)").
Var olan kiri_rock_needle_a/b (köy içi, kat kat taş örgülü ince iğne) ile aynı değil: bu, köy dışı Su ülkesi ufkunun 30-80 m
kireçtaşı kuleleri (tower karst) - yuvarlak omuzlu, dikey oluklu, bel veren gövde, yatay yosunlu raflar, raf ve tepede cılız
çamlar, belinde sis kuşağı.
Kaynak: refs/cw04/flora/Land_of_Water__Land_of_Water.png (sisle yarıya kadar örtülü sivri koyu yeşil-gri kayalar, keskin
açık kenar, koyu gölge yüzü) + refs/kiri/Kirigakure.png; gerçek karst kuleleri (Guilin) biçimi.
Yapı: halka halka yükselen kesit; yarıçap = profil (dipte geniş, belde daralan, tepede yuvarlak omuz) x dikey oluk x gürültü;
2-4 yükseklikte içe basamak = yatay raf (üstü yosun). Yüz başına cel ton (CK.shade_facet) x doku (bio_rock_karst).
Raflarda / tepede CK.pine_small çamlar + yaprak kümeleri (sallanır). Sis modelde değil, atmosfer katmanında (aşağıda not).
Çarpışma = kaya mesh'in kendisi (-col, tırmanılır). LOD1 = aynı biçim az halka (_lod1).
rock_needle_karst_a: 45 m tek kule.  _b: 80 m ince yüksek, eğik tepe.  _c: 30 m ikiz (biri 22 m) tabanı birleşik.
Kullanım: blender -b --python rock_needle_karst.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _cliff_kit as CK
import _biome_kit as B
K._cam = CK._cam_fit

ROCK = (0.90, 0.93, 0.86); MOSS = (0.52, 0.70, 0.36); WET = (0.66, 0.72, 0.68)


def tower_bm(R, H, seed, segs, rings, ledges, lean=(0.0, 0.0), flutes=9, bury=3.0):
    """kule kesiti: profil(t) yarıçap; ledges = [(t, içe oran)] raf basamakları."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    rs = []
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    zs = []
    for i in range(rings + 1):
        zs.append(-bury + (H + bury) * (i / rings))
    for (t, k) in ledges:       # raf: aynı yükseklikte iki halka (dış - iç)
        zs += [t * H - 0.02, t * H + 0.02]
    zs.sort()

    def prof(z):
        t = max(0.0, z / H)
        base = 1.0 + 0.25 * math.exp(-max(0.0, z) / (H * 0.08))          # dipte etek
        waist = 1 - 0.18 * math.sin(math.pi * min(1.0, t / 0.8)) ** 2       # bel
        shoulder = (1 - t ** 4) ** 0.5 if t < 1 else 0.0                    # yuvarlak omuz
        k = 1.0
        for (lt, kk) in ledges:
            if z > lt * H:
                k *= kk
        return R * base * waist * shoulder * k
    for z in zs[:-1]:
        t = max(0.0, z / H)
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            fl = 1 + 0.05 * math.cos(flutes * a + ph[0] + 0.8 * math.sin(a * 2 + ph[1] + t * 3)) + 0.10 * math.sin(3 * a + ph[2] + t * 2.5)
            nz = 1 + 0.20 * noise.noise(V((math.cos(a) * 1.1, math.sin(a) * 1.1, z * 0.045 + seed))) + 0.07 * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, z * 0.15 + seed)))
            r = prof(z) * fl * nz
            off = V((lean[0] * t * t, lean[1] * t * t, 0))
            ring.append(bm.verts.new((off.x + r * math.cos(a), off.y + r * math.sin(a), z)))
        rs.append(ring)
    for i in range(len(rs) - 1):
        a_, b_ = rs[i], rs[i + 1]
        for s in range(segs):
            t2 = (s + 1) % segs
            bm.faces.new([a_[s], a_[t2], b_[t2], b_[s]])
    ap = bm.verts.new((lean[0], lean[1], H))
    for s in range(segs):
        bm.faces.new([rs[-1][s], rs[-1][(s + 1) % segs], ap])
    bm.faces.new(rs[0][::-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, prof


def rock_fn(top_z):
    def fn(c, n):
        tone = CK.shade_facet(n, up=1.10, down=0.62)
        if n.z > 0.55:                                   # raf / tepe: yosun
            col = MOSS
        elif c.z < 1.5:
            col = WET
        else:
            st = noise.noise(V((c.x * 0.08, c.y * 0.08, c.z * 0.015)))       # dikey ıslak akıntı izleri
            col = CK.mixc(ROCK, WET, max(0.0, min(1.0, st * 1.4 + 0.2)))
        return (0, CK.mul(col, tone))
    return fn


SPECS = {
    "a": dict(seed=1301, towers=[dict(R=9.0, H=45.0, ledges=[(0.35, 0.90), (0.62, 0.88)], lean=(1.5, -0.8), at=(0, 0))], mist=(0.30, 14.0)),
    "b": dict(seed=1311, towers=[dict(R=10.0, H=80.0, ledges=[(0.28, 0.9), (0.5, 0.9), (0.74, 0.86)], lean=(4.0, 2.0), at=(0, 0))],
              mist=(0.42, 16.0)),
    "c": dict(seed=1321, towers=[dict(R=7.0, H=30.0, ledges=[(0.45, 0.88)], lean=(-1.0, 0.5), at=(0, 0)),
                                 dict(R=5.0, H=22.0, ledges=[(0.5, 0.86)], lean=(1.2, 0.8), at=(8.0, 3.0))], mist=(0.38, 12.0)),
}


def build(v):
    sp = SPECS[v]
    name = "rock_needle_karst_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_rock = F.tex_vc_mat("M_rock_karst", "bio_rock_karst", (1, 1, 1))
    m_pine = N.vc_mat("M_karst_pine", (1, 1, 1), two_sided=False)
    m_leaf = F.leaf_mat("M_leaf_karst", "leaf_pine")
    lumps = []
    top_pts = []
    for ti, tw in enumerate(sp["towers"]):
        R, H = tw["R"], tw["H"]
        segs = 18 if H > 40 else 15
        bm, prof = tower_bm(R, H, sp["seed"] + ti, segs, int(H / 3.2), tw["ledges"], tw["lean"])
        o = F.bm_obj(P.root, "%s_t%d" % (name, ti), bm, [m_rock], rock_fn(H), tile=12.0, loc=(tw["at"][0], tw["at"][1], 0), suffix="-col")
        bm1, _ = tower_bm(R, H, sp["seed"] + ti, 12, max(6, int(H / 8)), tw["ledges"], tw["lean"])
        o1 = F.bm_obj(P.root, "%s_t%d_lod1" % (name, ti), bm1, [m_rock], rock_fn(H), tile=12.0, loc=(tw["at"][0], tw["at"][1], 0))
        o1.hide_render = True
        ax, ay = tw["at"]
        # raf ve tepe bitkileri
        spots = []
        for (lt, kk) in tw["ledges"]:
            z = lt * H
            rr = prof(z - 0.1) * 0.97
            for j in range(rnd.randint(5, 8)):
                a = rnd.uniform(0, 6.28)
                t = z / H
                spots.append((V((ax + tw["lean"][0] * t * t + math.cos(a) * rr * rnd.uniform(0.9, 0.97),
                                 ay + tw["lean"][1] * t * t + math.sin(a) * rr * rnd.uniform(0.9, 0.97), z - 0.3)), a))
        top = V((ax + tw["lean"][0], ay + tw["lean"][1], H))
        top_pts.append(top)
        for j in range(rnd.randint(6, 9)):
            a = rnd.uniform(0, 6.28); d = rnd.uniform(0.2, 0.5) * prof(H * 0.93)
            z = H * (1 - (d / R) ** 2 * 0.25) - 0.6
            spots.append((V((top.x + math.cos(a) * d, top.y + math.sin(a) * d, H * 0.955 - 0.4)), a))
        for k, (p, a) in enumerate(spots):
            h = rnd.uniform(4.5, 9.0)
            out = V((math.cos(a), math.sin(a), 0))
            if k % 2 == 0:
                CK.pine_small(P.root, "%s_pine%d_%d" % (name, ti, k), tuple(p), h, rnd, m_pine, lean=out * h * 0.35)
            else:      # yaprak kümesi (çalı / cılız çam tacı) - sallanır
                bn = "bush%d_%d" % (ti, k)
                P.bone(bn, p, p + V((0, 0, 2.0)), "root", "bush")
                rr = rnd.uniform(2.0, 3.2)
                lumps.append((p + out * rr * 0.4 + V((0, 0, rr * 0.45)), (rr, rr, rr * 0.6), bn))
    if lumps:
        B.leaves(P, lumps, 0, card=1.4, card_f=0.6, dens=1.2, tones=(1.0, 0.72, 0.48), dark_lo=0.85, flat_bottom=0.5)
    # sis kuşağı modelde YOK: modele gömülü sis şeridi sert halka gibi okundu (2026-12-15 denemesi); sis = atmosfer katmanı
    # (00_GENEL §4 "sis kuşağı", yerleştiricide kulenin beline konur).
    tw = sp["towers"][0]
    return P.finish([m_leaf, m_pine], {"bush": 1.2},
                    closeups=[(V((0, 0, tw["H"] * 0.62)), (tw["R"] * 2.2, -tw["R"] * 2.6, tw["H"] * 0.15), "ledge", 30)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c"]):
        build(v)
