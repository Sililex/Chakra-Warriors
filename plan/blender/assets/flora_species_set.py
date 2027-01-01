"""Kartlı tür ağaçları: eski topak / küre taçlı ağaçların (momiji_big, willow_river, birch_tundra, pine_coast_wind, pine_snow,
mangrove_swamp, konoha_tree_neighbourhood) yerine AYNI ADLA, aynı boy / taban izi / orijinle kartlı sürümler (_flora_species
= onaylı _flora_cards kuralları: gövde -> dal -> sürgün -> alfa yaprak kartı, küre / topak / çekirdek yok, FLORA_CHECK).
Eski betikler dokunulmadı; bu betik onların çıktılarının yerine geçer.
Kaynaklar: refs/flora_real/maple_* (Acer palmatum), _tmp/vegfix/refs/<tür> (Wikimedia Commons: Salix babylonica, Betula,
Pinus thunbergii kıyı, karlı ladin, Rhizophora payanda kökleri).
Kullanım: blender -b --python flora_species_set.py -- <ad>   (ad: momiji_big_a ... mangrove_b, konoha_tree_neighbourhood)"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC
import _flora_species as FS

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME = argv[0] if argv else "willow_a"
ctx = KN.Ctx(NAME, "dark")
R = ctx.root
SP = FS.SPECIES
out = []


def mod(kind, **kw):
    s = dict(SP[kind]); s.update(kw); return s


def T(name, kind, seed, **kw):
    r = FS.tree2(R, name, kind, seed, **kw)
    out.append((name, r["tris"], r["joints"], r["worst"]))
    return r


v = NAME
if v == "momiji_big_a":          # 13 m, dik gövde, kat kat kubbe, koyu kızıl
    T(v, mod("momiji_big", trunk_h=3.0, elev=(42, 66), main_len=(3.6, 4.6)), 701, h=13.2, yaw=0.4)
elif v == "momiji_big_b":        # 9 m alçak geniş şemsiye bahçe momijisi
    T(v, mod("momiji_big", trunk_h=1.5, trunk_r=0.42, n_main=8, elev=(10, 28), main_len=(8.0, 9.8), frm=(0.45, 1.0), card=1.3, n2=4,
             tints=[(1.0, 1.0, 0.95), (1.0, 0.90, 0.82), (1.0, 1.0, 0.9), (0.94, 0.80, 0.74)], floor_f=0.3), 711, h=8.9, yaw=1.1)
elif v == "momiji_big_c":        # 16,6 m uzun çatallı gövde, altın-turuncu
    T(v, mod("momiji_big", trunk_h=4.4, trunk_r=0.44, n_main=8, elev=(38, 62), main_len=(3.8, 4.8), frm=(0.45, 1.0),
             tex="bio_leaf_momiji_gold", tints=[(1.0, 1.0, 0.95), (1.0, 0.92, 0.84), (1.0, 1.0, 1.0), (0.92, 0.84, 0.74)]),
      721, h=16.6, yaw=2.2, trunk=[(0, 0, 0), (0.0, 0.1, 1.6), (-0.3, 0.3, 3.2), (-0.2, 0.4, 4.4)])
elif v == "konoha_tree_neighbourhood":       # mahalle meydanı ağacı (Zelkova) + taş oturma halkası
    T(v, "broadleaf", 17, h=9.4, yaw=0.7)
    G = BK.Geo(R)
    stone = K.mat("M_stone", (0.56, 0.53, 0.48)); cap = K.mat("M_stone_cap", (0.66, 0.63, 0.58))
    soil = K.mat("M_soil", (0.36, 0.28, 0.20), rough=1.0)
    R0, R1, H = 2.3, 2.75, 0.45
    G.lathe(stone, 0, 0, [(R0, 0.0), (R1, 0.0), (R1, H), (R0, H)], segs=32, col=True)
    G.lathe(cap, 0, 0, [(R0 - 0.05, H), (R1 + 0.08, H), (R1 + 0.08, H + 0.07), (R0 - 0.05, H + 0.07)], segs=32)
    G.lathe(soil, 0, 0, [(0.0, 0.0), (R0, 0.0), (R0, H - 0.12), (0.0, H - 0.05)], segs=32)
    for k in range(16):
        a = 2 * math.pi * k / 16
        G.seg_box(K.mat("M_stone_dark", (0.42, 0.40, 0.37)), (R1 * math.cos(a), R1 * math.sin(a), 0.02),
                  (R1 * math.cos(a), R1 * math.sin(a), H - 0.02), 0.03, 0.02, up=(math.cos(a), math.sin(a), 0))
elif v in ("willow_a", "willow_b"):          # Salix babylonica: kollar yukarı-dışa, uçlardan yere sarkan perde
    hang = dict(tex="flora_leaf_willow", len=(4.5, 9.0), seg=2.8, width=1.0, p_twig=0.4, along1=1, along2=1, clear=0.5)
    if v == "willow_a":
        T(v, "willow", 1301, h=16.9, yaw=0.3, hang=hang, amp=0.03)
    else:
        T(v, mod("willow", trunk_h=2.4, trunk_r=0.62, elev=(40, 62), main_len=(6.2, 8.0), n_main=8), 1311, h=13.4, yaw=1.7,
          hang=dict(hang, len=(3.5, 8.0)), amp=0.03)
elif v in ("birch_tundra_a", "birch_tundra_b"):   # Sibirya huşu: ince beyaz gövdeler, seyrek tepe, sarkık sürgün
    if v == "birch_tundra_a":
        for k, (bx, by, hh, lx, ly) in enumerate(((0.0, 0.0, 7.6, -0.6, 0.2), (0.35, 0.25, 6.8, 1.4, 0.9), (-0.2, 0.4, 5.9, -0.8, 1.6))):
            T("%s_s%d" % (v, k), "birch", 1401 + k, base=(bx, by, 0), h=hh, yaw=0.6 + 2.1 * k,
              trunk=[(0, 0, 0), (lx * 0.15, ly * 0.15, 2.0), (lx * 0.45, ly * 0.45, 4.2), (lx * 0.8, ly * 0.8, 6.0), (lx, ly, 6.9)])
    else:
        T(v + "_s0", "birch", 1411, h=6.1, yaw=2.0, trunk=[(0, 0, 0), (0.1, 0.0, 2.2), (0.5, 0.1, 4.4), (0.9, 0.2, 6.9)])
        # kurumuş, kırık ikinci gövde (yapraksız; kabuğu soyulmuş huş kütüğü) - çarpışmalı
        mb = FC._Group(Vector((0, 0, 0))).mb
        pts = FC._smooth([Vector((-0.35, 0.3, -0.2)), Vector((-0.5, 0.45, 1.4)), Vector((-0.9, 0.6, 2.8)), Vector((-1.2, 0.8, 3.6))], 3)
        rr = [0.11 * (1 - 0.45 * i / (len(pts) - 1)) for i in range(len(pts))]
        FC._tube(mb, pts, 0, 0, 8, 0, Vector((0, 0, 0)), col=(0.82, 0.80, 0.76), radii=rr)
        sp, _ = FC._at(pts, 0.6)
        br = FC._path(sp, Vector((0.6, -0.3, 0.5)), 0.9, 3, random.Random(3), 0.2, 0.0)
        FC._tube(mb, br, 0.035, 0.012, 4, 0, Vector((0, 0, 0)), col=(0.7, 0.68, 0.64))
        FS.check_joins(v + "_dead", "dead_birch", [("dead.b0", br[0], pts, rr)])
        mb.build(R, v + "_dead-col", [FC.bark_mat("bio_bark_birch", (0.78, 0.76, 0.72))], smooth=True)
        out.append((v + "_dead", mb.tris(), 1, 0))
elif v in ("pine_coast_wind_a", "pine_coast_wind_b"):   # kıyı kuromatsusu: yay gövde +X'e, dallar rüzgâraltında (+X)
    if v == "pine_coast_wind_a":
        T(v, "pine_coast", 1501, h=16.6, yaw=0.0, az_bias=(0.0, 75),
          trunk=[(0, 0, 0), (0.2, 0, 3.0), (1.2, 0.2, 6.6), (3.4, 0.3, 9.8), (6.6, 0.1, 12.2), (9.6, -0.2, 13.4), (11.6, -0.3, 13.6)])
    else:
        T(v + "_s0", mod("pine_coast", per_tip=5), 1511, h=13.8, yaw=0.0, az_bias=(0.15, 70),
          trunk=[(0, 0, 0), (0.3, 0, 2.6), (1.6, 0.3, 5.8), (4.0, 0.6, 8.6), (7.2, 0.6, 10.6), (10.2, 0.4, 11.4)])
        T(v + "_s1", mod("pine_coast", n_main=6, per_tip=5), 1512, base=(0.4, -0.5, 0), h=8.6, yaw=0.0, az_bias=(-0.3, 70),
          trunk=[(0, 0, 0), (0.4, -0.2, 2.4), (1.8, -0.8, 5.0), (4.0, -1.6, 6.8), (6.2, -2.2, 7.6)])
elif v in ("pine_snow_a", "pine_snow_b", "pine_snow_c"):    # karlı ladin: dar koni, sarkık dal katları, üstlerinde kar
    hh, seed, ml, nmain = dict(pine_snow_a=(12.6, 1601, (2.8, 3.6), 28), pine_snow_b=(18.5, 1611, (2.7, 3.4), 30),
                               pine_snow_c=(7.7, 1621, (2.6, 3.2), 22))[v]
    snow = dict(p=0.95, per=2, size=1.0)
    T(v, mod("spruce_snow", main_len=ml, n_main=nmain), seed, h=hh, yaw=0.5, snow=snow, max_groups=6)
elif v in ("mangrove_a", "mangrove_b"):      # Rhizophora: payanda kökler + dallardan inen hava kökleri, geniş koyu taç
    if v == "mangrove_a":
        T(v, mod("mangrove", wet_line=0.4), 1701, h=11.0, yaw=0.9, prop_roots=dict(n=9, **{"from": (0.22, 0.6)}, reach=(2.8, 4.4),
                                                                r=(0.08, 0.13), ground=-1.0, split=0.4),
          drop_roots=dict(per=1, ground=-1.0))
    else:
        T(v, mod("mangrove", wet_line=0.4, trunk_h=2.8, main_len=(5.6, 7.4), elev=(18, 40), n_main=8), 1711, h=9.6, yaw=2.4,
          prop_roots=dict(n=12, **{"from": (0.2, 0.62)}, reach=(3.2, 5.2), r=(0.08, 0.14), ground=-1.0, split=0.5),
          drop_roots=dict(per=2, ground=-1.0))
else:
    raise SystemExit("bilinmeyen ad " + v)

tot = sum(o[1] for o in out)
for o in out:
    print("SPECIES_RESULT part=%s tris=%d joints=%d worst=%.4f" % o)
print("SPECIES_TOTAL %s tris=%d" % (v, tot))
lo, hi = K._bounds(R)
hgt = hi.z
big = hgt > 3
L.finish(ctx, anim=True, views=((20, 8), (110, 8), (0, 70)),
         closeups=[((0, 0, hgt * 0.55), hgt * 1.0, 30, 8), ((0, 0, hgt * 0.15), hgt * 0.6, -40, 20)])
