"""Taki kahraman ağacı (01_HARITA §4 Şelale/2 "Dev ağaç gölü"; 10_ASSET_LISTESI N "kahraman ağacı (Taki)").
Kaynak: refs/villages_small/taki/Takigakure.png (anime: gölün ortasında tek dev ağaç; oluklu, açık zeytin-gri gövde dipte
geniş bir kök yığınına açılır, kökler birbirine dolanarak suya iner; gövdeden neredeyse yatay, çok uzun, hafif kıvrık dallar;
taç = koyu yeşil, çok geniş şemsiye, altından ışık sızan boşluklu kütleler).
Ölçü: 60 m boy, ~80 m taç; orijin = su yüzeyi, gövde ekseni. Kök adası 22 m yarıçap, suyun 2 m altına iner.
Çarpışma: gövde + ninja dalları (yürünür) + kalın kökler + kök adası (-colonly). Aksiyon tree_hero_taki_loop (3 sn).
Kullanım: blender -b --python tree_hero_taki.py"""
import sys, os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import _giant as Gt
import _biome_kit as B

SP = dict(key="taki", bark="flora_bark_smooth", btint=(0.80, 0.78, 0.62), leaf="leaf_broadleaf", ltone=(0.62, 0.84, 0.72),
          moss=(0.46, 0.58, 0.32), moss_amt=0.35, moss_hi=14.0, moss_rgb=(1.0, 1.0, 1.0), flat=0.5, dens=0.95, card=6.0,
          card_f=0.55, tones=(1.0, 0.68, 0.44), dark_lo=0.62, root_col=True, streak=0.24, tile=4.0,
          seed=311, tr=4.6, flare=2.9, ridges=(12, 0.20, 0.3), taper=0.62, tsegs=28,
          trunk=[(0, 0, -2.5), (0, 0, 8), (0.8, 0.4, 18), (0.4, 0.9, 28), (0.9, 0.5, 38), (0.6, 0.2, 44)],
          roots=[(17, 7.0, 0.6), (20, 8.0, 0.6), (15, 6.0, 0.6), (21, 8.5, 0.6), (16, 6.5, 0.6), (19, 7.5, 0.6),
                 (18, 7.2, 0.6), (21, 8.0, 0.6), (15, 6.0, 0.6), (20, 7.8, 0.6), (17, 6.8, 0.6), (19, 7.4, 0.6)],
          surf_roots=7, col_top=36,
          branches=[dict(z=21, az=0.2, L=30, r=2.0, rise=0.24, droop=0.10, wig=0.10, tip=9.5, segs=14, lumps=4,
                         side=[(0.45, 0.9, 4.0, 7.5), (0.72, -0.8, 3.5, 7.0)]),
                    dict(z=23, az=3.3, L=31, r=2.0, rise=0.22, droop=0.10, wig=0.12, tip=9.5, segs=14, lumps=4,
                         side=[(0.5, -0.9, 4.0, 7.5), (0.75, 0.8, 3.5, 7.0)]),
                    dict(z=26, az=1.7, L=26, r=1.7, rise=0.30, droop=0.08, tip=9.0, segs=12, lumps=4, side=[(0.55, 0.8, 3.5, 7.0)]),
                    dict(z=27, az=4.9, L=27, r=1.7, rise=0.28, droop=0.08, tip=9.0, segs=12, lumps=4, side=[(0.55, -0.8, 3.5, 7.0)])],
          leaders=[dict(z=34, to=(15.0, 8.0, 46.0), r=1.5, R=10.0, lumps=4), dict(z=35, to=(-15.0, 6.0, 47.0), r=1.5, R=10.0, lumps=4),
                   dict(z=36, to=(3.0, -16.0, 46.0), r=1.4, R=10.0, lumps=4), dict(z=37, to=(-6.0, 15.0, 47.0), r=1.4, R=9.5, lumps=4),
                   dict(z=38, to=(10.0, -9.0, 49.0), r=1.4, R=9.5, lumps=3), dict(z=40, to=(0.5, 0.8, 52.0), r=1.5, R=10.5, lumps=4)])


def build():
    name = "tree_hero_taki"
    t = Gt.Tree(name, SP)
    rnd = random.Random(SP["seed"] + 3)
    t.trunk(); t.roots()
    # kök adası: kökler arasını dolduran yosunlu toprak yığını (suya iner)
    def isle_col(p, n):
        m = 0.5 + 0.5 * noise.noise(p * 0.15)
        wet = 0.72 if p.z < 0.3 else 1.0
        c = tuple(a * (1 - m) + b * m for a, b in zip((0.46, 0.46, 0.32), (0.34, 0.46, 0.24)))
        return tuple(x * wet * (0.85 + 0.15 * max(0.0, n.z)) for x in c)
    B.mound(t.g.m0, (0, 0, 0), 21.0, 2.4, 2, {"root": 1.0}, isle_col, rings=6, segs=24, seed=3, z0=-2.0)
    B.mound(t.g.m1, (0, 0, 0), 21.0, 2.4, 2, {"root": 1.0}, isle_col, rings=3, segs=12, seed=3, z0=-2.0)
    B.mound_col(t.root, name + "_isle", (0, 0, 0), 21.0, 3.0, z0=-2.0)
    # dolanan ince yüzey kökleri: adanın üstünde, gövdeden kıyıya kıvrılarak suya girer
    for k in range(10):
        az = rnd.uniform(0, 6.28); d = V((math.cos(az), math.sin(az), 0)); side = V((-d.y, d.x, 0))
        pts = []
        for j in range(8):
            u = j / 7
            r = 4.2 + 18.5 * u
            hz = 2.4 * (1 - (r / 21.0) ** 2.2) if r < 21 else -2.0
            pts.append(d * r + side * math.sin(u * 4 + k) * 1.6 + V((0, 0, max(-1.5, hz + 0.45 - 0.6 * u))))
        t.g.tube(pts, lambda i, tt, o: 0.75 * (1 - 0.6 * tt) + 0.12, 0, 7, 4, lambda i, tt, p: {"root": 1.0}, t.colf, 1, t.v_len, lod1=k % 2 == 0)
    anchors = []
    for bi, b in enumerate(SP["branches"]):
        pts = t.branch(bi, b)
        for j in range(2):     # dallardan sarkan ince sarmaşık / hava kökü (ref: ince sarkan çizgiler)
            kk = rnd.randint(3, 8)
            p = pts[kk] - V((0, 0, b["r"] * (1 - 0.62 * kk / 9) * 0.85))
            anchors.append((p, "b%d" % bi, min(p.z - 4.0, rnd.uniform(6, 12))))
    for li, l in enumerate(SP["leaders"]):
        t.leader(li, l)
    t.vines(anchors, rnd)
    return t.finish()


if __name__ == "__main__":
    build()
