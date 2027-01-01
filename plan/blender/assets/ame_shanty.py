"""B-A3 Ame göl kıyısı gecekonduları (K0) — üç glb: ame_shanty_a / _b / _c.
Kaynak: refs/ame/Jiraiya_infiltrates.png (kulelerin dibinde göl kıyısına yığılmış alçak, sık, eğreti yapılar), Team_25 (ıslak
duvar, yağmur), Amegakure.png (endüstriyel gri-yeşil metal). Plan §7 K0 "göl kıyısı gecekondu (teneke çatı)", B-A3.
Ortak: göl dibine çakılı kazıklar üstünde tahta döşeme (yürünür), köşe dikmeli oda, renkleri farklı yamalı oluklu sac duvarlar,
tahta kapı, ışıklı pencere + sac kepenk, öne eğimli oluklu sac çatı (taş + lastik ağırlıklı), soba borusu. Çatı saçağından
gerçek 3B damlalar döşemeye düşer (sıçrama halkası). Çarpışma: döşeme / duvar / çatı ayrı ince kutular.
a: tek oda + ön sundurma + çamaşır ipi (sallanan çamaşır) + kafes lamba + suya inen merdiven-iskele.
b: iki oda yan yana (farklı boy / eğim), ortak döşeme, aralarında geçit, uzun çamaşır ipi, iki lamba.
c: yüksek kazıklı oda (1,6 m) + kıyıdaki beton sahanlığa inen 10 rıhtlı çelik merdiven + saçak damlasını toplayan yağmur
   varili (damla varilin suyuna düşer). Orijin: döşeme altında göl yüzü z=0."""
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


def laundry(an, root, p, x0, x1, y, z, rnd, name, n=3):
    """İki direk arası sarkan ip + mandallı çamaşırlar (ızgara kemikli bez, rüzgârda dalgalanır)."""
    objs = []
    for x in (x0, x1):
        objs.append(PH.pipe(root, "%s_pole%d" % (name, int(x * 10)), (x, y, z - 2.0), (x, y, z + 0.1), 0.04, p["wood"], segs=6))
    o, pts = A.sag_rope(root, name + "_rope", (x0, y, z), (x1, y, z), 0.12, 0.008, p["rope"], n=12, segs=4)
    KK.merge(root, name + "_poles", objs)
    cols = [p["cloth_blue"], p["cloth_w"], p["cloth_teal"], p["red"], p["tarp"]]
    L = x1 - x0
    for i in range(n):
        t = (i + 0.6) / (n + 0.2)
        xc = x0 + L * t
        w = rnd.uniform(0.45, 0.7); h = rnd.uniform(0.5, 0.85)
        zt = z - 0.12 * 4 * t * (1 - t) - 0.01
        c = A.cloth(root, "%s_c%d" % (name, i), w, h, 3, 3, [cols[(i + rnd.randrange(5)) % 5]], thick=0.006, origin=(xc, y, zt))
        an.sheet("%s_s%d" % (name, i), c, (xc - w / 2, y, zt), (xc + w / 2, y, zt), h, cols=3, nseg=2, amp=9.0, k=1, lag=0.7, side=0.3)
        for s in (-1, 1):
            K.box(root, "%s_peg%d_%d" % (name, i, s), (xc + s * (w / 2 - 0.05), y, zt + 0.02), (0.02, 0.03, 0.07), p["wood_lt"])


def ladder(root, p, x, y0, y1, z0, z1, name):
    objs = []
    for s in (-0.22, 0.22):
        objs.append(PH.pipe(root, "%s_rail%d" % (name, int(s * 100)), (x + s, y0, z0), (x + s, y1, z1), 0.03, p["iron"], segs=6))
    n = int((z1 - z0) / 0.3)
    for k in range(1, n + 1):
        t = k / (n + 1)
        objs.append(PH.pipe(root, "%s_r%d" % (name, k), (x - 0.22, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t), (x + 0.22, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t), 0.018, p["iron"], segs=5))
    return KK.merge(root, name, objs)


def barrel(root, p, x, y, z, name, h=0.9, r=0.3, water=True):
    objs = [K.cyl(root, name, (x, y, z + h / 2), r, h, p["tin_blue"], segs=14, cap=False)]
    objs.append(K.cyl(root, name + "_bot", (x, y, z + 0.02), r, 0.04, p["tin_blue"], segs=14))
    for zz in (0.2, 0.7):
        objs.append(K.cyl(root, "%s_hoop%d" % (name, int(zz * 10)), (x, y, z + h * zz), r + 0.012, 0.04, p["iron"], segs=14, cap=False))
    if water:
        objs.append(K.cyl(root, name + "_w", (x, y, z + h - 0.12), r - 0.01, 0.02, p["water"], segs=14))
    return KK.merge(root, name + "_m", objs)


def build(v):
    NAME = "ame_shanty_" + v
    K.reset()
    root = K.root(NAME)
    p = AK.pal()
    an = KK.Anim(root, NAME)
    rnd = random.Random(ord(v) * 7)
    if v == "a":
        Z = 0.9
        AK.stilt_deck(root, p, -2.6, 2.6, -2.5, 2.1, Z, rnd=rnd)
        info = AK.hut(root, p, an, 0.0, 0.5, 3.6, 2.8, Z, 2.3, 2.9, rnd, name="hut", door_a=-0.6, lit_mat=p["warm"])
        AK.eave_drips(an, p, info, Z, [-1.6, -0.3, 1.1, 1.9], "drip")
        laundry(an, root, p, -2.45, 2.45, -2.35, Z + 1.9, rnd, "line", n=3)
        hook = PH.bracket(root, "lbr", (info["door"][0] + 0.75, info["y0"] - 0.03, Z + 2.15), (0, -1, 0), p["iron"], reach=0.4)
        AK.cage_lamp(an, root, "lamp", hook, p, cord=0.2)
        ladder(root, p, 2.35, -2.6, -2.75, -1.0, Z, "ladder")
        for k, (x, y) in enumerate(((-2.2, -1.3), (2.2, -1.2))):
            barrel(root, p, x, y, Z, "bar%d" % k, water=(k == 1))
        aim = (0.0, -1.2, 1.8)
    elif v == "b":
        Z = 0.8
        AK.stilt_deck(root, p, -4.6, 4.6, -2.7, 2.2, Z, rnd=rnd)
        i1 = AK.hut(root, p, an, -2.4, 0.45, 3.6, 2.9, Z, 2.3, 2.9, rnd, name="hut1", door_a=0.6, lit_mat=p["warm"])
        i2 = AK.hut(root, p, an, 2.3, 0.6, 3.2, 3.1, Z, 2.5, 3.3, rnd, name="hut2", door_a=-0.4, win_a=0.6, lit_mat=p["win_cold"],
                    mats=[p["tin_rust"], p["tin"], p["tin_green"], p["tin_rust"]])
        AK.eave_drips(an, p, i1, Z, [-3.8, -2.6, -1.1], "dripa")
        AK.eave_drips(an, p, i2, Z, [1.2, 2.5, 3.6], "dripb", k=2)
        laundry(an, root, p, -4.45, 4.45, -2.55, Z + 1.95, rnd, "line", n=5)
        for k, info in enumerate((i1, i2)):
            hook = PH.bracket(root, "lbr%d" % k, (info["door"][0] - 0.75, info["y0"] - 0.03, Z + 2.15), (0, -1, 0), p["iron"], reach=0.4)
            AK.cage_lamp(an, root, "lamp%d" % k, hook, p, cord=0.2, phase=k * 2.0)
        # geçitteki sandık + çatıdan çatıya atılmış tahta (kendi ağırlığıyla oturur)
        K.box(root, "crate", (0.1, 1.4, Z + 0.3), (0.6, 0.6, 0.6), p["wood_lt"], col=True)
        K.box(root, "crate2", (0.05, 1.45, Z + 0.82), (0.45, 0.45, 0.44), p["wood"], col=True)
        ladder(root, p, -4.45, -2.8, -2.95, -1.0, Z, "ladder")
        barrel(root, p, 4.2, -1.3, Z, "bar0")
        aim = (0.0, -1.2, 1.8)
    else:
        Z = 1.6
        AK.stilt_deck(root, p, -2.4, 2.4, -2.4, 2.2, Z, rnd=rnd, bed=-1.6)
        info = AK.hut(root, p, an, 0.0, 0.55, 3.4, 3.0, Z, 2.3, 3.0, rnd, name="hut", door_a=0.5, win_a=0.5, lit_mat=p["win_cold"],
                      mats=[p["tin_green"], p["tin"], p["tin_rust"], p["tin_blue"]])
        # 8 rıhtlı çelik merdiven: döşeme ön kenarından (1,6) kıyıdaki beton sahanlığa (0,32)
        ZL = 0.32
        YB = -2.4 - 8 * 0.34
        e, ztop, ytop = KK.stair_run(root, "stair", -0.5, 0.5, 0.0, ZL, 8, p, R=0.16, T=0.34, mat=p["grate"], origin=(1.4, YB, 0.0), solid=False)
        for s in (-0.55, 0.55):
            PH.beam(root, "stringer%d" % int(s * 10), (1.4 + s, YB, ZL - 0.05), (1.4 + s, -2.4, Z - 0.1), 0.06, 0.22, p["iron"])
            AK.rails_path(root, "srail%d" % int(s * 10), [(1.4 + s, YB + 0.1, ZL), (1.4 + s, -2.45, Z)], p, spacing=1.0)
        K.box(root, "landing", (1.4, YB - 0.8, ZL - 0.3), (2.4, 1.6, 0.6), p["conc"], col=True)
        K.box(root, "landing_wet", (1.4, YB - 0.8, ZL - 0.55), (2.44, 1.64, 0.1), p["wet"])
        # merdiven kolu döşeme kenarında: korkuluk yalnız diğer kenarlarda
        AK.rails_path(root, "drail", [(0.85, -2.35, Z), (-2.35, -2.35, Z), (-2.35, -0.95, Z)], p)
        # saçak damlasını toplayan yağmur varili (damlalar varil suyuna düşer)
        bx = -1.25
        barrel(root, p, bx, info["eave_y"] + 0.02, Z, "rainbarrel", h=0.9, r=0.32)
        dr = KK.Drips(an, p, name="dripbar")
        dr.add((bx, info["eave_y"] + 0.02, info["eave_z"] - 0.04), Z + 0.9 - 0.12, n=3, k=2, r=0.03)
        AK.eave_drips(an, p, info, Z, [0.2, 1.4], "drip")
        hook = PH.bracket(root, "lbr", (info["door"][0] - 0.75, info["y0"] - 0.03, Z + 2.15), (0, -1, 0), p["iron"], reach=0.4)
        AK.cage_lamp(an, root, "lamp", hook, p, cord=0.2)
        laundry(an, root, p, -2.25, -0.2, 2.05, Z + 1.0, rnd, "line", n=2) if False else None
        # kıyı: sahanlığın oturduğu taşlık (bağlam, glb dışı)
        c = PH.ctx_root(NAME)
        K.box(c, "_ctx_shore", (1.4, -9.4, -0.35), (8.0, 6.0, 1.3), p["stone_dk"])
        aim = (0.6, -2.6, 1.4)
    KK.water_ctx(NAME, -10, 10, -10, 10, z=0.0, bed=-1.6)
    an.build()
    KK.finish(root, NAME, an, check_frames=(0, 30, 60, 90), view=(25, 14), zoom=0.5, aim=aim)


_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in ([a for a in _args if not a.startswith("--")] or ["a", "b", "c"]):
    build(v)
