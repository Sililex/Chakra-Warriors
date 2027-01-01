"""Sarkan sarmaşık perdesi (01_HARITA §4 Ateş/4 yağmur ormanı, Kuma vahası kaya duvarı, Taki şelale yamacı;
10_ASSET_LISTESI "vine_wall_hang"). Var olan Tree.vines (dal ucundan tek sarkan halat) ile aynı değil: bu, bir kaya / duvar
kenarından (üst kenar z=D, kök = perdenin dibi / duvar ayağı, model kenar boyunca X'e uzanır, duvar yüzü -Y tarafında) aşağı dökülen geniş sarmaşık örtüsü.
Kaynak: gerçek sarkan sarmaşık / Ficus pumila perdesi + anime orman sahnelerindeki (Ölüm Ormanı, Takigakure) koyu yeşil,
kenarı tırtıklı, yer yer seyrek dikey yaprak şeritleri.
Yapı: üst kenarda yatay yaprak sırtı (taşma kütlesi, bio_ivy_strand kartları yatık) + kenar boyunca 2,2-3,5 m arayla kemik
zinciri (3 kemik, kind vine0-2) + her zincire bağlı 6-9 dikey yaprak kartı şeridi (hang_card, boyları farklı -> tırtıklı alt
kenar), duvara (−Y) yaslı, alt uçları hafif dışa kıvrık. Çarpışma yok (duvarın kendisi çarpışır; perde içinden geçilir).
vine_wall_hang_a: 6 m genişlik, 4 m sarkma.  vine_wall_hang_b: 10 m genişlik, 8 m sarkma, ortada seyrek boşluk.
Kullanım: blender -b --python vine_wall_hang.py -- [a b]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _biome_kit as B

SPECS = {
    "a": dict(seed=1601, W=6.0, D=4.0, gap=None),
    "b": dict(seed=1611, W=10.0, D=8.0, gap=(0.5, 0.12)),
}


def build(v):
    sp = SPECS[v]
    name = "vine_wall_hang_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_ivy = F.leaf_mat("M_ivy_hang", "bio_ivy_strand")
    m_ivy_top = F.leaf_mat("M_ivy_top", "bio_leaf_mangrove", (0.8, 0.95, 0.75))
    W, D = sp["W"], sp["D"]
    Z = D + 0.2
    nch = max(2, int(W / 2.6))
    lumps = []
    for ci in range(nch):
        x = -W / 2 + W * (ci + 0.5) / nch
        top = V((x, 0.25, Z - 0.1))
        names = B.strand_bones(P, "c%d" % ci, top, D, "root", 3, "vine")
        seg_w = W / nch
        ns = rnd.randint(14, 19)
        for k in range(ns):
            xx = x - seg_w / 2 + seg_w * (k + rnd.uniform(0.2, 0.8)) / ns
            f = (xx + W / 2) / W
            if sp["gap"] and abs(f - sp["gap"][0]) < sp["gap"][1] and rnd.random() < 0.7:
                continue
            edge = 1 - abs(f - 0.5) * 2
            L = D * rnd.uniform(0.45, 1.0) * (0.55 + 0.45 * edge ** 0.5)
            wid = rnd.uniform(0.45, 0.7)
            p = V((xx, rnd.uniform(0.10, 0.45), Z + 0.15))
            tone = rnd.uniform(0.72, 1.0)
            ct = (0.55 * tone, 0.70 * tone, 0.40 * tone); cb = (0.78 * tone, 0.92 * tone, 0.52 * tone)
            bend = V((0, rnd.uniform(0.2, 0.6), 0))
            wf = lambda t, names=names, L=L: B.chain_w(names, t * L / D)
            B.hang_card(P.g.m0, p, L, wid, V((0, 1, 0)), 0, wf, ct, cb, segs=5, bend=bend)
            if k % 2 == 0:
                B.hang_card(P.g.m1, p, L, wid * 1.6, V((0, 1, 0)), 0, wf, ct, cb, segs=2, bend=bend)
        # üst kenarda taşan yaprak sırtı
        lumps.append((V((x, 0.45, Z + 0.25)), (seg_w * 0.6, 0.6, 0.45), names[0]))
    B.leaves(P, lumps, 1, card=0.9, card_f=0.7, dens=1.0, tones=(1.0, 0.75, 0.5), dark_lo=0.8, flat_bottom=0.5)
    return P.finish([m_ivy, m_ivy_top], {"vine0": 1.0, "vine1": 2.0, "vine2": 3.0},
                    closeups=[((0, 0, D * 0.6), (2.0, 4.5, 0.0), "front", 30)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)
