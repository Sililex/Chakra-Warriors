"""Ortak köprü ailesi (10_ASSET_LISTESI §K "Köprü ailesi"): 7 köprü, her biri gerçek bir boşluğun üstünde (00_GENEL §0),
iki ucu zemine oturan ayak / ankrajla; güverte çarpışması kesintisiz (-colonly şerit), korkuluklar ince katı.
Görüntüdeki kıyılar / su / uçurum yalnız bağlam (glb'ye girmez). Hepsinde orijin = köprü ortası, kıyı (güverte ucu) kotu z=0,
köprü X boyunca, güverte ucu x = ±L/2'de kıyı zeminine (z 0) bağlanır.

- bridge_stone_arch_m   L 20 (x ±10), güverte 3,0 + iki 0,35 korkuluk duvarı (toplam 3,7). Kemer açıklığı 10,8 (kıyı yüzleri x ±6),
                        kemer üzengisi z -1,6, kilit taşı z 0,2; güverte kamburu ortada +1,0 (eğim ≤ 9°). Kemer taşları iki yüzde gerçek blok.
- bridge_wood_beam      L 12 (x ±6), güverte 2,4, düz kısım z 0,35 (x ±5,2), uçta 0,8 m eğik kalas iniş; 3 kütük kiriş, orta ayak
                        (dere içinde iki kazık + başlık + çapraz), kıyıda kütük kafes ayak. Kıyılar x ±4,2.
- bridge_rope_suspension L 40 (x ±20), güverte 1,3; sehim 2,9 m; uçlarda iki direkli ahşap kapı + taş temel + arkada toprağa
                        çakılı kazıklara geri halatlar (x ±24). Yanal salınım döngüsü "<ad>_loop" (4 sn, uçlar sabit).
- bridge_iron_arch      L 30 (x ±15), Kumo: kemerli çelik köprü (iki kemer kirişi, üzengiler uçurum yüzünde x ±12,5, z -9),
                        düz güverte z 0, genişlik 3,0, beyaz boru korkuluk, uçlarda soğuk ışıklı fener direkleri. Uçurum kenarı x ±13.
- bridge_red_steel      L 25 (x ±12,5), Kiri / Ame: kırmızı boyalı Warren kafes (yarım kafes, üst başlık 2,2 m), güverte 3,4,
                        rıhtım kenarı x ±10,5; uçlarda beton oturma bloğu; içte 1,05 m boru tırabzan.
- bridge_pipe           L 15 (x ±7,5), Ame: üç büyük boru (r 0,45 / 0,45 / 0,3) iki beton ayak bloğu (x ±7,5..±10) arasında,
                        üstte semerli çelik ızgara yürüme yolu (1,4 m, z 0), ortada çelik portal ayak suya iner, boru korkuluk.
- bridge_root            L 15 (x ±7,5), Ateş ormanı yaşayan kök köprü: kıyıdan çıkan kalın kökler örülüp güverte (1,4 m, sehim 0,35)
                        ve iki el kökü (1,0 m) olur; güvertede yassı taşlar, yosun, altta sarkan kökçükler. Kıyılar x ±6.
Kullanım: blender -b --python bridge_fam.py -- [stone_arch_m rope_suspension ...]  (boş = 7'si)
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, noise
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH
import _fam_pass as F

UP = V((0, 0, 1))


def ctx_gap(name, gap, bed, water=None, ext=22.0, width=30.0, rock=False, quay=False):
    """Bağlam: iki kıyı (|x| > gap), taban, su. rock: uçurum (kaya rengi), quay: taş rıhtım."""
    c = PH.ctx_root(name)
    if rock:
        m = K.mat("_ctx_rock", (0.62, 0.60, 0.56)); g = K.mat("_ctx_grass", (0.44, 0.58, 0.30))
    elif quay:
        m = K.mat("_ctx_quay", (0.52, 0.53, 0.53)); g = K.mat("_ctx_pave", (0.60, 0.60, 0.58))
    else:
        m = K.mat("_ctx_earth", (0.50, 0.42, 0.31)); g = K.mat("_ctx_grass", (0.44, 0.58, 0.30))
    for s in (-1, 1):
        K.box(c, "bank%d" % s, (s * (gap + ext / 2), 0, (bed - 1) / 2), (ext, width, -(bed - 1)), m)
        K.box(c, "bankg%d" % s, (s * (gap + ext / 2), 0, 0.03), (ext + 0.02, width + 0.02, 0.06), g)
    K.box(c, "bed", (0, 0, bed - 0.5), (2 * gap + 1, width, 1.0), K.mat("_ctx_bed", (0.40, 0.36, 0.30)))
    if water is not None:
        K.box(c, "water", (0, 0, water - 0.05), (2 * gap + 0.2, width, 0.1), K.mat("_ctx_water", (0.30, 0.50, 0.62), rough=0.1))
    return c


def deck_col(root, name, xs, zf, hw, thick=0.3):
    F.col_strip(root, name, [(x, -hw, zf(x)) for x in xs], [(x, hw, zf(x)) for x in xs], thick=thick)


# ================================================================== 1. taş kemer
def stone_arch():
    nm = "bridge_stone_arch_m"
    K.reset(); root = K.root(nm); G = BK.Geo(root); p = F.pal("stone")
    L, Wd, pt = 20.0, 3.0, 0.35
    hw = Wd / 2; Wt = Wd + 2 * pt
    zd = lambda x: 1.0 * math.cos(math.pi * x / L)
    xs = [-L / 2 + L * i / 40 for i in range(41)]
    c, f = 5.4, 1.8
    Rr = (c * c + f * f) / (2 * f); zc = 0.2 - Rr
    a0 = math.asin(c / Rr)
    arc = [(Rr * math.sin(a), zc + Rr * math.cos(a)) for a in [a0 - 2 * a0 * i / 24 for i in range(25)]]
    prof = [(x, zd(x) - 0.12) for x in xs]
    prof += [(10.0, -0.6), (6.0, -0.6), (6.0, -2.5), (c, -2.5)]
    prof += arc
    prof += [(-c, -2.5), (-6.0, -2.5), (-6.0, -0.6), (-10.0, -0.6)]
    # yprism saat yönü sırası önemsiz (normaller yeniden hesaplanır)
    G.yprism(p["mass"], list(reversed(prof)), -Wt / 2, Wt / 2, col=True)
    # kemer taşları (iki yüzü ve alnı saran gerçek bloklar) + kilit taşı
    n = 23
    for i in range(n):
        a = a0 - 2 * a0 * (i + 0.5) / n
        tng = V((math.cos(a), 0, -math.sin(a)))
        rad = V((math.sin(a), 0, math.cos(a)))
        key = i == n // 2
        cc = V((0, 0, zc)) + rad * (Rr + (0.42 if key else 0.33))
        G.obox(p["step"] if i % 2 else p["dark"], cc, -tng, (0, 1, 0), (0.44 if not key else 0.6, Wt + 0.1, 0.8 if key else 0.7))
    # güverte taş döşemesi + korkuluk duvarları + harpuşta
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        G.seg_box(p["step"], V((a, 0, zd(a) - 0.06)), V((b, 0, zd(b) - 0.06)), Wd, 0.12)
        for s in (-1, 1):
            y = s * (hw + pt / 2)
            F.para(G, p["mass"], (a, y), (b, y), pt, zd(a) - 0.15, zd(a) + 0.85, zd(b) - 0.15, zd(b) + 0.85)
            G.seg_box(p["step"], V((a, y, zd(a) + 0.9)), V((b, y, zd(b) + 0.9)), pt + 0.12, 0.12)
    for s in (-1, 1):
        PH.rail_col(root, "par%d" % s, [(x, s * (hw + pt / 2), zd(x)) for x in xs], h=0.95, t=pt)
        for e in (-1, 1):   # uç dikmeleri + taş fener başı
            q = V((e * (L / 2 - 0.25), s * (hw + pt / 2), 0))
            G.box(p["mass"], (q.x, q.y, 0.6), (0.55, 0.55, 1.2), col=True)
            G.box(p["step"], (q.x, q.y, 1.26), (0.66, 0.66, 0.12))
            G.cyl(p["dark"], (q.x, q.y, 1.42), 0.26, 0.22, segs=8, r2=0.08, smooth=False)
    # kemer üzengisi su çizgisi: ıslak bant + yosun, korkuluktan sarkan sarmaşık
    for s in (-1, 1):
        for e in (-1, 1):
            F.para(G, p["wet"], (e * 5.4, s * (Wt / 2 + 0.01)), (e * 6.0, s * (Wt / 2 + 0.01)), 0.03, -2.5, -1.3)
    rnd = random.Random(4)
    ivy = K.mat("M_ivy_leaf_green", (0.28, 0.46, 0.20))
    for k in range(7):
        x = rnd.uniform(-4.5, 4.5); s = rnd.choice((-1, 1))
        z0 = zd(x) + 0.8
        ln = rnd.uniform(1.2, 2.6)
        pts = [V((x + 0.05 * math.sin(j), s * (Wt / 2 + 0.05), z0 - ln * j / 6)) for j in range(7)]
        G.tube(ivy, pts, [0.09 - 0.008 * j for j in range(7)], segs=5)
    deck_col(root, "deck", xs, zd, hw)
    ctx_gap(nm, 6.0, -2.6, water=-1.8)
    F.finish(root, G, nm, views=((30, 15), (-130, 12), (8, 55)), ground=-2.7)


# ================================================================== 2. ahşap kiriş
def wood_beam():
    nm = "bridge_wood_beam"
    K.reset(); root = K.root(nm); G = BK.Geo(root); p = F.pal("wood")
    Wd, zt = 2.4, 0.35
    hw = Wd / 2
    log = K.mat("M_wood_log", (0.48, 0.36, 0.25))
    for y in (-0.85, 0.0, 0.85):
        G.cyl(log, (0, y, zt - 0.06 - 0.17), 0.17, 11.2, segs=10, axis='X')
    # kalaslar (çaprazına), uçta eğik iniş
    x = -5.2
    rnd = random.Random(7)
    while x < 5.2 - 0.01:
        G.box(p["wood_lt"] if rnd.random() < 0.7 else p["wood"], (x + 0.16, rnd.uniform(-0.04, 0.04), zt - 0.03), (0.3, Wd + rnd.uniform(-0.05, 0.08), 0.06))
        x += 0.32
    for e in (-1, 1):
        for k in range(3):
            u = 0.13 + k * 0.27
            xx = e * (5.2 + u); z = zt - (u / 0.8) * (zt - 0.05)
            G.box(p["wood"], (xx, 0, z - 0.03), (0.25, Wd, 0.06), rot=(0, e * math.atan(zt / 0.8), 0))
        F.col_slab(root, "ramp%d" % e, [(e * 5.2, -hw, zt), (e * 5.2, hw, zt), (e * 6.0, hw, 0.0), (e * 6.0, -hw, 0.0)])
        # kıyı kütük kafes ayak (x 4,4..5,6)
        for lay in range(4):
            z = -1.0 + lay * 0.3
            if lay % 2 == 0:
                for y in (-1.1, 1.1):
                    G.cyl(log, (e * 5.0, y, z), 0.15, 1.6, segs=8, axis='X')
            else:
                for xx in (4.5, 5.5):
                    G.cyl(log, (e * xx, 0, z), 0.15, 2.6, segs=8, axis='Y')
        G.box(p["stone"], (e * 5.0, 0, -1.25), (1.8, 2.8, 0.4))
    F.col_box(root, "deck", (0, 0, zt - 0.15), (10.4, Wd, 0.3))
    # orta ayak (dere içinde)
    for y in (-1.0, 1.0):
        G.cyl(log, (0, y, -0.8), 0.15, 1.9, segs=8)
        G.cyl(p["stone"], (0, y, -1.55), 0.32, 0.3, segs=8, smooth=False)
    G.box(p["wood_dk"], (0, 0, -0.04), (0.3, 2.6, 0.22))
    G.seg_box(p["wood_dk"], V((0, -1.0, -1.4)), V((0, 1.0, -0.2)), 0.1, 0.1, up=(1, 0, 0))
    G.seg_box(p["wood_dk"], V((0, 1.0, -1.4)), V((0, -1.0, -0.2)), 0.1, 0.1, up=(1, 0, 0))
    for s in (-1, 1):
        F.rail(G, root, p, [V((-5.1, s * (hw - 0.07), zt)), V((5.1, s * (hw - 0.07), zt))], "r%d" % s, h=1.0, step=1.7, kind="wood")
    ctx_gap(nm, 4.2, -1.7, water=-1.2)
    F.finish(root, G, nm, views=((30, 18), (-130, 15), (8, 55)), ground=-1.8)


# ================================================================== 3. halat asma (salınır)
def rope_suspension():
    import _kiri_kit as KK
    nm = "bridge_rope_suspension"
    K.reset(); root = K.root(nm); p = F.pal("wood")
    GS = BK.Geo(root); GM = BK.Geo(root)
    an = KK.Anim(root, nm)
    L, SAG, Wf = 40.0, 2.9, 0.65
    rope = p["rope"]
    zdk = lambda x: -SAG * (1 - (2 * x / L) ** 2)
    stone = K.mat("M_stone_block", (0.56, 0.54, 0.50))
    # ankraj kapıları (x ±20,6) + geri halat kazıkları (x ±24)
    for e in (-1, 1):
        xg = e * 20.6
        GS.box(stone, (xg, 0, 0.1), (1.4, 2.8, 0.5), col=True)
        for s in (-1, 1):
            GS.box(p["wood_dk"], (xg, s * 0.95, 1.3), (0.3, 0.3, 2.6), col=True)
            GS.cyl(p["wood_dk"], (xg, s * 0.95, 2.66), 0.2, 0.1, segs=8, smooth=False)
        GS.box(p["wood_dk"], (xg, 0, 2.45), (0.34, 2.6, 0.26))
        GS.box(p["wood"], (xg, 0, 1.9), (0.22, 2.0, 0.16))
        # uç sahanlık kalasları (kıyıda)
        for k in range(4):
            GS.box(p["wood_lt"], (e * (20.0 + 0.32 * k + 0.16), 0, 0.03), (0.28, 2 * Wf + 0.2, 0.06))
        for s in (-1, 1):
            st = V((e * 24.0, s * 1.6, 0))
            GS.cyl(p["wood_dk"], (st.x, st.y, 0.35), 0.12, 0.9, segs=8, col=True)
            for zz in (0.12, 1.25):
                GS.tube(rope, [V((xg, s * 0.95, zz)), V((xg + e * 0.2, s * 1.0, zz - 0.05)), st + V((0, 0, 0.6))], 0.035, segs=6)
            GS.tube(rope, [st + V((0, 0, 0.55)) + V((0.13, 0, 0)), st + V((0, 0.13, 0.62)), st + V((-0.13, 0, 0.62)), st + V((0, -0.13, 0.55)), st + V((0.13, 0, 0.55))], 0.03, segs=5)
    # halatlar (taban + el), askılar, zikzak yan ipler — salınan
    n = 64
    xs = [-L / 2 + L * i / n for i in range(n + 1)]
    for s in (-1, 1):
        foot = [V((-20.6, s * 0.95, 0.12))] + [V((x, s * Wf, zdk(x) - 0.04)) for x in xs] + [V((20.6, s * 0.95, 0.12))]
        hand = [V((-20.6, s * 0.95, 1.25))] + [V((x, s * (Wf + 0.12), zdk(x) + 1.1)) for x in xs] + [V((20.6, s * 0.95, 1.25))]
        GM.tube(rope, foot, 0.04, segs=6)
        GM.tube(rope, hand, 0.035, segs=6)
        x = -L / 2 + 0.7
        k = 0
        while x < L / 2 - 0.5:
            z = zdk(x)
            GM.tube(rope, [V((x, s * (Wf + 0.12), z + 1.1)), V((x, s * Wf, z - 0.03))], 0.014, segs=4, cap=False)
            x2 = x + 0.68
            if x2 < L / 2 - 0.5:
                GM.tube(rope, [V((x, s * (Wf + 0.06), z + 0.06)), V((x2, s * (Wf + 0.1), zdk(x2) + 1.05))] if k % 2 == 0 else
                        [V((x, s * (Wf + 0.1), z + 1.05)), V((x2, s * (Wf + 0.06), zdk(x2) + 0.06))], 0.01, segs=4, cap=False)
            x += 0.68; k += 1
    rnd = random.Random(3)
    NP = int(L / 0.34)
    for i in range(NP):
        x = -L / 2 + (i + 0.5) * L / NP
        a = math.atan(-SAG * (-8 * x / (L * L)))
        miss = (i in (37, 81))     # iki eksik kalas (eski köprü)
        if not miss:
            GM.box(p["wood_lt"] if rnd.random() < 0.75 else p["wood"], (x, rnd.uniform(-0.03, 0.03), zdk(x) + 0.01),
                   (0.26, 2 * Wf + 0.2 + rnd.uniform(-0.06, 0.06), 0.05), rot=(0, -a, rnd.uniform(-0.04, 0.04)))
        if i % 8 == 0:
            GM.box(p["wood_dk"], (x, 0, zdk(x) - 0.06), (0.12, 2 * Wf + 0.35, 0.07), rot=(0, -a, 0))
    # çarpışma (sabit)
    deck_col(root, "deck", xs, lambda x: zdk(x) + 0.03, Wf + 0.05, thick=0.25)
    for s in (-1, 1):
        PH.rail_col(root, "side%d" % s, [(x, s * (Wf + 0.12), zdk(x)) for x in xs], h=1.1, t=0.08)
    GS.flush()
    moving = GM.flush()
    an.bone("swing", (-20.0, 0, 0.7), (20.0, 0, 0.7), roll=(0, 0, 1))
    def wfn(co):
        t = max(0.0, min(1.0, (co.x + 20.0) / 40.0))
        w = math.sin(math.pi * t) ** 0.8 if 0 < t < 1 else 0.0
        return {"swing": w}
    for o in moving:
        an.weights(o, wfn)
    def pose(f, ph, out):
        out["swing"] = (0.0, math.radians(3.0) * math.sin(ph) + math.radians(0.6) * math.sin(2 * ph + 1.0), 0.0)
    an.pose(pose)
    an.build()
    ctx_gap(nm, 20.0, -26.0, water=None, rock=True)
    F.finish(root, None, nm, ground=-26.5, anim=an)


# ================================================================== 4. demir kemer (Kumo)
def iron_arch():
    nm = "bridge_iron_arch"
    K.reset(); root = K.root(nm); G = BK.Geo(root)
    st = K.mat("M_kumo_steel", (0.28, 0.38, 0.52), rough=0.5, metal=0.5)
    st_dk = K.mat("M_kumo_steel_dark", (0.18, 0.22, 0.30), rough=0.5, metal=0.5)
    brass = K.mat("M_brass", (0.80, 0.64, 0.28), rough=0.4, metal=0.6)
    white = K.mat("M_kumo_rail_white", (0.88, 0.90, 0.90), rough=0.5, metal=0.2)
    conc = K.mat("M_kumo_concrete", (0.78, 0.77, 0.74))
    plate = K.mat("M_kumo_deck_plate", (0.46, 0.47, 0.48), rough=0.6, metal=0.4)
    lamp = K.mat("M_emissive_cool", (0.95, 0.97, 1.0), emit=(0.85, 0.92, 1.0))
    p = F.pal("metal"); p["rail"] = white; p["dark"] = st_dk
    L, Wd = 30.0, 3.0
    hw = Wd / 2
    xa, za, zk = 12.5, -9.0, -0.75
    za_ = lambda x: zk + (za - zk) * (x / xa) ** 2
    nseg = 24
    xs = [-xa + 2 * xa * i / nseg for i in range(nseg + 1)]
    for y in (-1.3, 1.3):
        for i in range(nseg):
            a, b = xs[i], xs[i + 1]
            G.seg_box(st, V((a, y, za_(a))), V((b, y, za_(b))), 0.34, 0.6)
            G.seg_box(st_dk, V((a, y, za_(a) - 0.31)), V((b, y, za_(b) - 0.31)), 0.5, 0.06)     # alt başlık
            G.seg_box(st_dk, V((a, y, za_(a) + 0.31)), V((b, y, za_(b) + 0.31)), 0.5, 0.06)     # üst başlık
    # kemerler arası çapraz bağlar
    for i in range(0, nseg, 2):
        a, b = xs[i], xs[i + 2]
        G.seg_box(st_dk, V((a, -1.3, za_(a))), V((b, 1.3, za_(b))), 0.12, 0.12)
        G.seg_box(st_dk, V((a, 1.3, za_(a))), V((b, -1.3, za_(b))), 0.12, 0.12)
        G.seg_box(st_dk, V((a, -1.3, za_(a))), V((a, 1.3, za_(a))), 0.18, 0.25, up=(1, 0, 0))
    # dikmeler (kemerden güverteye) + perçinli düğüm levhaları
    xx = -11.25
    while xx <= 11.26:
        if abs(za_(xx)) > 1.2:
            for y in (-1.3, 1.3):
                G.box(st, (xx, y, (za_(xx) + -0.45) / 2), (0.22, 0.3, -0.45 - za_(xx)))
                G.box(brass, (xx, y + (0.16 if y > 0 else -0.16), za_(xx) + 0.1), (0.42, 0.02, 0.36))
            if abs(za_(xx)) > 3:
                G.seg_box(st_dk, V((xx, -1.3, za_(xx) + 0.6)), V((xx, 1.3, -0.9)), 0.08, 0.08, up=(1, 0, 0))
        xx += 2.5
    # güverte: iki ana kiriş, enine kirişler, sac döşeme
    for y in (-1.3, 1.3):
        G.box(st, (0, y, -0.45), (L, 0.3, 0.7), col=True)
        G.box(st_dk, (0, y * 1.04, -0.1), (L, 0.36, 0.06))
    for i in range(int(L / 1.5) + 1):
        G.box(st_dk, (-L / 2 + i * 1.5, 0, -0.35), (0.16, 2.6, 0.3))
    G.box(plate, (0, 0, -0.04), (L, Wd, 0.08))
    for i in range(int(L / 1.0)):
        G.box(st_dk, (-L / 2 + 0.5 + i, 0, 0.005), (0.04, Wd - 0.1, 0.012))
    # üzengi blokları (uçurum yüzünde) + güverte oturma bloğu
    for e in (-1, 1):
        G.box(conc, (e * (xa + 0.6), 0, za - 0.2), (1.6, 3.6, 1.6), col=True)
        G.box(conc, (e * 14.0, 0, -0.95), (2.0, 3.8, 1.1), col=True)
        for y in (-1.3, 1.3):
            G.cyl(brass, (e * (xa + 0.1), y, za + 0.1), 0.22, 0.5, segs=10, axis='Y')
        # fener direkleri
        for s in (-1, 1):
            q = V((e * 14.6, s * (hw + 0.25), 0))
            G.cyl(white, (q.x, q.y, 1.6), 0.07, 3.2, segs=8)
            G.box(conc, (q.x, q.y, 0.15), (0.45, 0.45, 0.3))
            G.cyl(st_dk, (q.x, q.y, 3.25), 0.2, 0.08, segs=10)
            G.sphere(lamp, (q.x, q.y, 3.45), 0.2, segs=10, rings=6)
            G.cyl(st_dk, (q.x, q.y, 3.7), 0.22, 0.1, segs=10, r2=0.05, smooth=False)
    for s in (-1, 1):
        F.rail(G, root, p, [V((-L / 2 + 0.3, s * (hw - 0.05), 0)), V((L / 2 - 0.3, s * (hw - 0.05), 0))], "r%d" % s, h=1.1, step=1.5, kind="pipe")
        G.box(white, (0, s * (hw - 0.05), 0.08), (L - 0.6, 0.04, 0.16))
    F.col_box(root, "deck", (0, 0, -0.15), (L, Wd, 0.3))
    ctx_gap(nm, 13.0, -26.0, rock=True)
    F.finish(root, G, nm, views=((30, 12), (-130, 10), (8, 50)), ground=-26.5)


# ================================================================== 5. kırmızı çelik kafes
def red_steel():
    nm = "bridge_red_steel"
    K.reset(); root = K.root(nm); G = BK.Geo(root)
    red = K.mat("M_steel_red", (0.70, 0.20, 0.17), rough=0.55, metal=0.3)
    red_dk = K.mat("M_steel_red_dark", (0.48, 0.13, 0.11), rough=0.6, metal=0.3)
    rust = K.mat("M_ame_rust", (0.50, 0.31, 0.20), rough=0.85)
    deckm = K.mat("M_steel_deck", (0.38, 0.39, 0.40), rough=0.6, metal=0.4)
    conc = K.mat("M_concrete", (0.64, 0.64, 0.62))
    p = F.pal("metal"); p["rail"] = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
    L, Wd, Ht = 25.0, 3.4, 2.2
    hw = Wd / 2
    yt = hw + 0.2
    npan = 10
    xs = [-L / 2 + 0.5 + (L - 1.0) * i / npan for i in range(npan + 1)]
    for s in (-1, 1):
        y = s * yt
        G.box(red, (0, y, -0.15), (L - 1.0, 0.36, 0.45), col=True)                     # alt başlık
        G.box(red, (0, y, Ht), ((xs[-2] - xs[1]), 0.36, 0.36))                          # üst başlık
        G.seg_box(red, V((xs[0], y, -0.1)), V((xs[1], y, Ht)), 0.36, 0.36, up=(0, 1, 0))
        G.seg_box(red, V((xs[-1], y, -0.1)), V((xs[-2], y, Ht)), 0.36, 0.36, up=(0, 1, 0))
        for i in range(1, npan - 1):
            a, b = xs[i], xs[i + 1]
            if i % 2:
                G.seg_box(red, V((a, y, Ht)), V((b, y, 0.0)), 0.3, 0.26, up=(0, 1, 0))
            else:
                G.seg_box(red, V((a, y, 0.0)), V((b, y, Ht)), 0.3, 0.26, up=(0, 1, 0))
            G.box(red_dk, (a, y, Ht / 2), (0.16, 0.2, Ht))
        for i in range(npan + 1):     # düğüm levhaları
            for zz in ((0.05, Ht) if 0 < i < npan else (0.05,)):
                G.box(red_dk, (xs[i], y + s * 0.19, zz), (0.7, 0.03, 0.6))
        # pas lekeleri düğümlerden aşağı
        for i in range(1, npan, 3):
            F.para(G, rust, (xs[i] - 0.12, y + s * 0.2), (xs[i] + 0.12, y + s * 0.2), 0.02, -0.35, 0.0)
    for i in range(npan + 1):
        G.box(red_dk, (xs[i], 0, -0.32), (0.3, 2 * yt, 0.36))
    for y in (-0.9, 0.0, 0.9):
        G.box(red_dk, (0, y, -0.2), (L - 1.0, 0.18, 0.22))
    G.box(deckm, (0, 0, -0.04), (L, Wd, 0.08))
    for i in range(int(L / 0.6)):
        G.box(red_dk, (-L / 2 + 0.3 + i * 0.6, 0, 0.004), (0.05, Wd - 0.2, 0.01))
    for e in (-1, 1):
        G.box(conc, (e * 11.5, 0, -1.25), (2.0, 4.6, 2.3), col=True)
        G.box(K.mat("M_wet_band", (0.20, 0.21, 0.20), rough=0.4), (e * 11.5, 0, -2.2), (2.04, 4.64, 0.5))
        for s in (-1, 1):
            G.box(red_dk, (e * 12.0, s * yt, -0.47), (0.6, 0.5, 0.18))
    for s in (-1, 1):
        F.rail(G, root, p, [V((-L / 2 + 0.6, s * (hw - 0.06), 0)), V((L / 2 - 0.6, s * (hw - 0.06), 0))], "r%d" % s, h=1.05, step=2.4, kind="pipe")
        PH.rail_col(root, "truss%d" % s, [(-L / 2, s * yt, 0), (L / 2, s * yt, 0)], h=Ht, t=0.36)
    F.col_box(root, "deck", (0, 0, -0.15), (L, Wd, 0.3))
    ctx_gap(nm, 10.5, -3.0, water=-2.1, quay=True)
    F.finish(root, G, nm, views=((30, 18), (-130, 15), (8, 55)), ground=-3.1)


# ================================================================== 6. boru yürüme yolu (Ame)
def pipe():
    nm = "bridge_pipe"
    K.reset(); root = K.root(nm); G = BK.Geo(root); p = F.pal("metal")
    pm = K.mat("M_ame_pipe", (0.47, 0.55, 0.53), rough=0.45, metal=0.35)
    pd = K.mat("M_ame_pipe_dark", (0.36, 0.42, 0.42), rough=0.5, metal=0.35)
    pg = K.mat("M_ame_pipe_gray", (0.50, 0.52, 0.56), rough=0.45, metal=0.35)
    rust = K.mat("M_ame_rust", (0.50, 0.31, 0.20), rough=0.85)
    conc = K.mat("M_concrete_wall", (0.56, 0.57, 0.57))
    stain = K.mat("M_ame_rain_stain", (0.17, 0.18, 0.20), rough=0.35)
    red = K.mat("M_valve_red", (0.70, 0.18, 0.14), rough=0.5, metal=0.3)
    L = 15.0
    pipes = [(-0.55, -0.62, 0.45, pm), (0.55, -0.62, 0.45, pd), (0.0, -1.3, 0.3, pg)]
    for (y, z, r, m) in pipes:
        G.cyl(m, (0, y, z), r, L + 3.4, segs=16, axis='X', col=True)
        for xx in (-L / 2 - 0.3, -2.5, 2.5, L / 2 + 0.3):       # flanş bilezikleri
            G.cyl(pd if m is not pd else pg, (xx, y, z), r + 0.06, 0.12, segs=16, axis='X')
        for xx in (-5.0, 0.0, 5.0):
            F.para(G, rust, (xx - 0.3, y), (xx + 0.3, y), 0.05, z - r - 0.01, z - r + 0.04)
    # semerler + ızgara yolu
    gr = p["step"]
    for xx in [-6.5 + 1.3 * i for i in range(11)]:
        for y in (-0.55, 0.55):
            G.box(p["dark"], (xx, y, -0.12), (0.14, 0.5, 0.12))
        G.box(p["dark"], (xx, 0, -0.08), (0.14, 1.6, 0.08))
    G.box(gr, (0, 0, -0.025), (L, 1.4, 0.05))
    for i in range(int(L / 0.25)):
        G.box(p["dark"], (-L / 2 + 0.125 + i * 0.25, 0, 0.002), (0.03, 1.36, 0.01))
    for s in (-1, 1):
        G.box(p["dark"], (0, s * 0.72, -0.05), (L, 0.06, 0.16))
    # beton ayak blokları (x ±7,5..±10)
    for e in (-1, 1):
        G.box(conc, (e * 8.75, 0, -3.0), (2.5, 3.6, 6.0), col=True)
        G.box(p["dark"], (e * 8.75, 0, 0.06), (2.6, 3.7, 0.12))
        F.stains(G, {"stain": stain}, V((e * 7.5, -1.8, 0)), V((e * 7.5, 1.8, 0)), (-e, 0, 0), -0.1, 5 + e, n=4, z0=-4.5)
        F.para(G, K.mat("M_wet_band", (0.20, 0.21, 0.20), rough=0.4), (e * 7.49, -1.8), (e * 7.49, 1.8), 0.03, -6.0, -4.6)
    # orta portal ayak
    for y in (-1.2, 1.2):
        G.box(p["mass"], (0, y, -3.9), (0.3, 0.3, 4.4))
        G.box(p["dark"], (0, y, -6.0), (0.6, 0.6, 0.2))
    G.box(p["mass"], (0, 0, -1.75), (0.3, 2.7, 0.3))
    G.seg_box(p["dark"], V((0, -1.2, -5.8)), V((0, 1.2, -2.0)), 0.1, 0.1, up=(1, 0, 0))
    G.seg_box(p["dark"], V((0, 1.2, -5.8)), V((0, -1.2, -2.0)), 0.1, 0.1, up=(1, 0, 0))
    # vana çarkı + manometre
    G.cyl(pd, (-3.5, -0.55, -0.62 + 0.45 + 0.1), 0.1, 0.2, segs=10)
    G.tube(red, [V((-3.5 + 0.22 * math.cos(a), -0.55 + 0.22 * math.sin(a), -0.62 + 0.45 + 0.22)) for a in [2 * math.pi * k / 16 for k in range(17)]], 0.025, segs=5)
    G.cyl(pg, (3.0, 0.55, -0.62 + 0.45 + 0.08), 0.05, 0.16, segs=8)
    G.cyl(K.mat("M_gauge_face", (0.92, 0.92, 0.88)), (3.0, 0.55, -0.62 + 0.45 + 0.22), 0.1, 0.04, segs=12, axis='Y')
    for s in (-1, 1):
        F.rail(G, root, p, [V((-L / 2 - 1.5, s * 0.68, 0)), V((L / 2 + 1.5, s * 0.68, 0))], "r%d" % s, h=1.05, step=1.3, kind="pipe")
    F.col_box(root, "deck", (0, 0, -0.15), (L + 5.0, 1.4, 0.3))
    ctx_gap(nm, 7.5, -6.6, water=-6.0, quay=True)
    F.finish(root, G, nm, views=((30, 18), (-130, 15), (8, 55)), ground=-6.7)


# ================================================================== 7. yaşayan kök köprü
def root_bridge():
    nm = "bridge_root"
    K.reset(); root = K.root(nm); G = BK.Geo(root)
    p = F.pal("wood")
    rm = K.mat("M_root_living", (0.44, 0.35, 0.26))
    rm2 = K.mat("M_root_dark", (0.32, 0.25, 0.19))
    moss = p["moss"]
    slab = K.mat("M_stone_slab_river", (0.47, 0.47, 0.43))
    L, gap = 15.0, 6.0
    zd = lambda x: -0.35 * (1 - (2 * x / L) ** 2) if abs(x) < L / 2 else 0.0
    rnd = random.Random(11)
    def strand(y0, dz, r0, r1, seed, m, x0=-10.0, x1=10.0, ny=0.07, nz=0.05, n=46, ends_down=True):
        pts, rad = [], []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            t = i / n
            yy = y0 + ny * noise.noise(V((x * 0.35, seed, 0.3))) * 2
            zz = zd(x) + dz + nz * noise.noise(V((x * 0.5, seed, 1.7))) * 2
            if ends_down and abs(x) > L / 2:
                zz -= (abs(x) - L / 2) * 0.25          # kıyıda toprağa dalar
            pts.append(V((x, yy, zz)))
            rad.append(r0 + (r1 - r0) * (1 - abs(2 * t - 1)) ** 0.5 if r1 != r0 else r0)
        G.tube(m, pts, rad, segs=7)
    # güverte kökleri (örgü) + kenar kalın kökler
    for k in range(11):
        y = -0.62 + 1.24 * k / 10
        strand(y, -0.14 - 0.05 * (k % 2), 0.12, 0.085, k * 3.1, rm if k % 3 else rm2, ny=0.05)
    for s in (-1, 1):
        strand(s * 0.8, -0.05, 0.3, 0.2, 40 + s, rm)                  # kenar ana kök
        # el kökü: iki kökün birbirine sarıldığı örgü
        for ph in (0.0, math.pi):
            pts, rad = [], []
            n = 90
            for i in range(n + 1):
                x = -9.0 + 18.0 * i / n
                a = x * 2.2 + ph
                zz = zd(x) + 1.0 + 0.06 * math.sin(a) + 0.06 * noise.noise(V((x * 0.4, s, ph)))
                if abs(x) > L / 2:
                    zz -= (abs(x) - L / 2) * 0.55
                pts.append(V((x, s * (0.88 + 0.06 * math.cos(a)), zz)))
                rad.append(0.075 if abs(x) < L / 2 else 0.075 + (abs(x) - L / 2) * 0.05)
            G.tube(rm if ph == 0 else rm2, pts, rad, segs=6)
    # enine bağ kökleri + el köküne çıkan dikmeler (kıvrık)
    x = -L / 2 + 0.3
    while x < L / 2 - 0.2:
        G.tube(rm2, [V((x, -0.85, zd(x) - 0.14)), V((x + 0.06, 0, zd(x) - 0.24)), V((x, 0.85, zd(x) - 0.14))], 0.06, segs=5)
        x += 0.45
    x = -L / 2 + 0.5
    while x < L / 2 - 0.3:
        for s in (-1, 1):
            o = rnd.uniform(-0.2, 0.2)
            G.tube(rm, [V((x, s * 0.8, zd(x) - 0.02)), V((x + 0.2 + o, s * 0.84, zd(x) + 0.35)), V((x - 0.1, s * 0.9, zd(x) + 0.7)),
                        V((x + 0.1 + o, s * 0.88, zd(x) + 1.0))], [0.08, 0.06, 0.055, 0.06], segs=5)
            if rnd.random() < 0.5:     # çapraz kök
                G.tube(rm2, [V((x, s * 0.82, zd(x) + 0.05)), V((x + 0.45, s * 0.86, zd(x) + 0.5)), V((x + 0.9, s * 0.88, zd(x) + 0.98))],
                       [0.045, 0.04, 0.035], segs=4)
        x += 0.95
    # kıyı: köprü kökleri toprağa dalan kalın kök demetleri
    for e in (-1, 1):
        for k, (yy, rr) in enumerate(((-1.0, 0.34), (-0.4, 0.26), (0.3, 0.42), (1.0, 0.3))):
            pts = [V((e * (L / 2 - 0.8), yy * 0.7, zd(e * (L / 2 - 0.8)) - 0.25)), V((e * (L / 2 + 0.6), yy, -0.1)),
                   V((e * (L / 2 + 1.9), yy * 1.5, -0.05)), V((e * (L / 2 + 3.4), yy * 2.0, -0.6))]
            G.tube(rm if k % 2 else rm2, pts, [rr * 0.7, rr, rr * 0.85, rr * 0.4], segs=8)
            G.sphere(moss, (e * (L / 2 + 1.2), yy * 1.25, rr * 0.75), 1.0, segs=8, rings=4, scale=(0.5, 0.25, 0.08))
    # güverte taşları + yosun
    x = -L / 2 + 0.5
    while x < L / 2 - 0.4:
        w = rnd.uniform(0.45, 0.7)
        if rnd.random() < 0.8:
            G.box(slab, (x + w / 2, rnd.uniform(-0.15, 0.15), zd(x + w / 2) + 0.02), (w - 0.06, rnd.uniform(0.7, 1.0), 0.07),
                  rot=(0, -math.atan(-0.35 * (-8 * (x + w / 2) / (L * L))), rnd.uniform(-0.15, 0.15)))
        x += w
    for k in range(40):
        x = rnd.uniform(-L / 2, L / 2); s = rnd.choice((-1, 1))
        on_rail = rnd.random() < 0.5
        G.sphere(moss if k % 3 else p["moss_dk"], (x, s * (0.88 if on_rail else 0.8), zd(x) + (1.07 if on_rail else 0.22)), 1.0, segs=7, rings=4,
                 scale=(rnd.uniform(0.25, 0.6), 0.14, 0.07))
    # sarkan kökçükler
    for k in range(16):
        x = rnd.uniform(-L / 2 + 1, L / 2 - 1); y = rnd.uniform(-0.6, 0.6)
        ln = rnd.uniform(0.5, 1.6)
        G.tube(rm2, [V((x, y, zd(x) - 0.15)), V((x + 0.05, y + 0.03, zd(x) - 0.15 - ln * 0.5)), V((x, y, zd(x) - 0.15 - ln))],
               [0.025, 0.018, 0.008], segs=4)
    xs = [-L / 2 + L * i / 30 for i in range(31)]
    deck_col(root, "deck", xs, lambda x: zd(x) + 0.05, 0.75, thick=0.3)
    for s in (-1, 1):
        PH.rail_col(root, "side%d" % s, [(x, s * 0.86, zd(x)) for x in xs], h=1.05, t=0.12)
    ctx_gap(nm, gap, -2.2, water=-1.6)
    F.finish(root, G, nm, views=((30, 15), (-130, 12), (8, 55)), ground=-2.3)


ALL = {"stone_arch_m": stone_arch, "wood_beam": wood_beam, "rope_suspension": rope_suspension, "iron_arch": iron_arch,
       "red_steel": red_steel, "pipe": pipe, "root": root_bridge}
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for k, fn in ALL.items():
    if not args or k in args:
        fn()
